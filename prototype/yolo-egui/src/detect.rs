//! Run the YOLO model on a photo, then score every hole it finds.

use crate::rings::{self, Ellipse, Gray, P};
use image::{RgbImage, imageops};
use ort::{session::Session, value::Tensor};
use std::time::Instant;

const SIZE: usize = 960;
const MAYBE: f32 = 0.25; // shown and flagged
const SURE: f32 = 0.5; // counted without a flag, if nothing else is wrong
const NEAR_MM: f64 = 1.0;

pub struct Hole {
    pub at: P,
    pub confidence: f32,
    pub value: Option<u8>,
    pub inner_ten: bool,
    pub gaps: Vec<f64>,
    pub flags: Vec<String>,
}

#[derive(Default)]
pub struct Reading {
    pub holes: Vec<Hole>,
    pub rings: Vec<Ellipse>,
    pub problem: Option<&'static str>,
    pub model_ms: f64,
    pub rings_ms: f64,
}

struct Found {
    class: usize,
    confidence: f32,
    b: [f64; 4],
}

fn look(model: &mut Session, img: &RgbImage) -> ort::Result<Vec<Found>> {
    let f = SIZE as f64 / img.width().max(img.height()) as f64;
    let (w, h) = ((img.width() as f64 * f) as u32, (img.height() as f64 * f) as u32);
    let small = imageops::resize(img, w, h, imageops::FilterType::Triangle);
    let (ox, oy) = ((SIZE - w as usize) / 2, (SIZE - h as usize) / 2);
    let mut x = vec![114. / 255.; 3 * SIZE * SIZE];
    for (i, j, p) in small.enumerate_pixels() {
        for c in 0..3 {
            x[(c * SIZE + j as usize + oy) * SIZE + i as usize + ox] = p[c] as f32 / 255.;
        }
    }
    let out = model.run(ort::inputs![Tensor::from_array(([1, 3, SIZE, SIZE], x))?])?;
    // One column per candidate box: centre x, centre y, width, height, then a confidence per class.
    let (shape, v) = out[0].try_extract_tensor::<f32>()?;
    let n = shape[2] as usize;
    let mut all = vec![];
    for i in 0..n {
        let at = |row: usize| v[row * n + i];
        for class in 0..shape[1] as usize - 4 {
            if at(4 + class) >= MAYBE {
                let (x, y) = ((at(0) as f64 - ox as f64) / f, (at(1) as f64 - oy as f64) / f);
                let (w, h) = (at(2) as f64 / f / 2., at(3) as f64 / f / 2.);
                all.push(Found { class, confidence: at(4 + class), b: [x - w, y - h, x + w, y + h] });
            }
        }
    }
    // Several candidates cover one object: keep the surest.
    all.sort_by(|a, b| b.confidence.total_cmp(&a.confidence));
    let mut kept: Vec<Found> = vec![];
    for x in all {
        if !kept.iter().any(|k| k.class == x.class && overlap(&k.b, &x.b) > 0.7) {
            kept.push(x);
        }
    }
    Ok(kept)
}

/// Shared area over total area.
fn overlap(a: &[f64; 4], b: &[f64; 4]) -> f64 {
    let area = |r: &[f64; 4]| (r[2] - r[0]).max(0.) * (r[3] - r[1]).max(0.);
    let both = area(&[a[0].max(b[0]), a[1].max(b[1]), a[2].min(b[2]), a[3].min(b[3])]);
    both / (area(a) + area(b) - both)
}

/// The surest hole comes first; with one shot per picture, that is the shot.
pub fn read(model: &mut Session, img: &RgbImage) -> ort::Result<Reading> {
    let t = Instant::now();
    let found = look(model, img)?;
    let mut out = Reading { model_ms: t.elapsed().as_secs_f64() * 1e3, ..Default::default() };
    let t = Instant::now();
    if let Some(Found { b, .. }) = found.iter().find(|f| f.class == 2) {
        let scale = (b[2] - b[0]).max(b[3] - b[1]) / 26.4;
        let blurred = imageops::blur(&imageops::grayscale(img), 0.1 * scale as f32);
        let gray = Gray {
            w: img.width() as usize,
            h: img.height() as usize,
            px: blurred.into_raw().into_iter().map(f32::from).collect(),
        };
        out.rings = rings::find(&gray, [(b[0] + b[2]) / 2., (b[1] + b[3]) / 2.], scale).unwrap_or_default();
    }
    if out.rings.is_empty() {
        out.problem = Some("Rings not found: check the card");
    }
    let holes: Vec<_> = found.iter().filter(|f| f.class == 0).collect();
    for f in &holes {
        let at = [(f.b[0] + f.b[2]) / 2., (f.b[1] + f.b[3]) / 2.];
        let mut hole = Hole { at, confidence: f.confidence, value: None, inner_ten: false, gaps: vec![], flags: vec![] };
        if f.confidence < SURE {
            hole.flags.push("Unsure this is a hole".into());
        }
        if !out.rings.is_empty() {
            hole.gaps = rings::gaps(&out.rings, at);
            if hole.gaps[8] > 17. {
                continue; // beyond the 1 ring: a mark on the board, not on the card
            }
            let line = hole.gaps.iter().position(|&g| g <= 0.);
            hole.inner_ten = line == Some(0);
            hole.value = Some(line.map_or(0, |i| rings::LINES[i].0.parse().unwrap_or(10)));
            for (g, (name, _)) in hole.gaps.iter().zip(rings::LINES) {
                if g.abs() < NEAR_MM {
                    hole.flags.push(format!("Near the {name} line ({g:+.1} mm)"));
                }
            }
        }
        out.holes.push(hole);
    }
    if out.problem.is_none() && out.holes.len() != 1 {
        out.problem = Some(if out.holes.is_empty() { "No hole found" } else { "Possible second hole" });
    }
    out.rings_ms = t.elapsed().as_secs_f64() * 1e3;
    Ok(out)
}
