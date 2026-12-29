//! PROTOTYPE, throwaway. Question: can a Rust/egui app read a card with a small YOLO model, and is it fast enough?
//!
//!     cargo run                          the one-shot test photos
//!     cargo run -- <folder>              your own .jpg files
//!     cargo run -- --check [<folder>]    no window: print every reading, beside the expected score if there is one

mod detect;
mod rings;

use detect::Reading;
use image::ImageDecoder;
use eframe::egui::{self, Align2, Color32, FontId, Pos2, Stroke, pos2, vec2};
use ort::session::Session;
use std::{collections::HashMap, path::{Path, PathBuf}, sync::mpsc};

const PROJECT: &str = env!("CARGO_MANIFEST_DIR");
const PHOTOS: &str = "../testdata/one-shot";
const LIBRARY: &str = if cfg!(windows) { "onnxruntime.dll" } else { "libonnxruntime.so" };
const GREEN: Color32 = Color32::from_rgb(60, 220, 110);
const AMBER: Color32 = Color32::from_rgb(255, 180, 40);

/// A file next to the program (as made by package.sh), or else in the project folder (cargo run).
fn find(beside: &str, in_project: &str) -> String {
    let near = std::env::current_exe().unwrap().with_file_name(beside);
    if near.exists() { near } else { Path::new(PROJECT).join(in_project) }.display().to_string()
}

struct Photo {
    name: String,
    expected: Option<(u8, bool, String)>, // value, flagged, note
    reading: Reading,
    picture: egui::ColorImage,
    size: [f32; 2],
}

impl Photo {
    fn flagged(&self) -> bool {
        self.reading.problem.is_some() || self.reading.holes.first().is_some_and(|h| !h.flags.is_empty())
    }
    fn score(&self) -> String {
        match self.reading.holes.first() {
            None => "-".into(),
            Some(h) if h.inner_ten => "X".into(),
            Some(h) => h.value.map_or("?".into(), |v| v.to_string()),
        }
    }
}

/// Expected values, if the folder has a README.md with a table like the one of the test photos.
fn expected(dir: &Path) -> HashMap<String, (u8, bool, String)> {
    let text = std::fs::read_to_string(dir.join("README.md")).unwrap_or_default();
    text.lines().filter_map(|l| {
        let c: Vec<_> = l.split('|').map(str::trim).collect();
        let name = c.get(1)?.strip_prefix('`')?.strip_suffix('`')?;
        let review = ["flag", "review"].iter().any(|w| c[4].contains(w));
        Some((name.into(), (c.get(3)?.parse().ok()?, review, c[4].into())))
    }).collect()
}

fn files(dir: &Path) -> Vec<PathBuf> {
    let mut out: Vec<_> = std::fs::read_dir(dir).into_iter().flatten().flatten().flat_map(|e| {
        let p = e.path();
        if p.is_dir() { files(&p) } else if p.extension().is_some_and(|x| x.eq_ignore_ascii_case("jpg") || x.eq_ignore_ascii_case("jpeg")) { vec![p] } else { vec![] }
    }).collect();
    out.sort();
    out
}

fn load(model: &mut Session, dir: &Path, path: &Path, expected: &HashMap<String, (u8, bool, String)>) -> Option<Photo> {
    let mut file = image::ImageReader::open(path).ok()?.into_decoder().ok()?;
    let turned = file.orientation().ok()?; // phones store upright photos sideways
    let mut img = image::DynamicImage::from_decoder(file).ok()?;
    img.apply_orientation(turned);
    let img = img.to_rgb8();
    let reading = detect::read(model, &img).expect("the model failed to run");
    let name = path.strip_prefix(dir).unwrap_or(path).display().to_string().replace('\\', "/");
    let size = [img.width() as f32, img.height() as f32];
    let small = if img.width().max(img.height()) > 1600 { image::imageops::thumbnail(&img, 1600 * img.width() / img.width().max(img.height()), 1600 * img.height() / img.width().max(img.height())) } else { img };
    let picture = egui::ColorImage::from_rgb([small.width() as usize, small.height() as usize], &small);
    Some(Photo { expected: expected.get(&name).cloned(), name, reading, picture, size })
}

struct App {
    photos: Vec<Photo>,
    incoming: mpsc::Receiver<Photo>,
    done: bool,
    current: usize,
    texture: Option<(usize, egui::TextureHandle)>,
}

impl eframe::App for App {
    fn ui(&mut self, ui: &mut egui::Ui, _: &mut eframe::Frame) {
        loop {
            match self.incoming.try_recv() {
                Ok(p) => self.photos.push(p),
                Err(e) => break self.done = e == mpsc::TryRecvError::Disconnected,
            }
        }
        if !self.done {
            ui.ctx().request_repaint_after(std::time::Duration::from_millis(100));
        }
        let step = ui.input(|i| i.key_pressed(egui::Key::ArrowDown) as i32 - i.key_pressed(egui::Key::ArrowUp) as i32);
        self.current = (self.current as i32 + step).clamp(0, self.photos.len().max(1) as i32 - 1) as usize;

        egui::Panel::left("photos").default_size(390.0).show(ui, |ui| {
            ui.heading("PROTOTYPE");
            ui.label(if self.done { "Up/down keys change photo".into() } else { format!("Reading... {} done", self.photos.len()) });
            ui.separator();
            egui::ScrollArea::vertical().auto_shrink(false).show(ui, |ui| {
                for (i, p) in self.photos.iter().enumerate() {
                    let short = p.name.rsplit('/').next().unwrap().trim_end_matches(".jpg");
                    let text = egui::RichText::new(format!("{:>3}  {short}", p.score())).color(if p.flagged() { AMBER } else { GREEN });
                    let row = ui.selectable_label(i == self.current, text);
                    if row.clicked() {
                        self.current = i;
                    }
                    if step != 0 && i == self.current {
                        row.scroll_to_me(None);
                    }
                }
            });
        });

        let Some(p) = self.photos.get(self.current) else { return };
        egui::Panel::right("reading").default_size(300.0).show(ui, |ui| side(ui, p));
        if self.texture.as_ref().is_none_or(|t| t.0 != self.current) {
            self.texture = Some((self.current, ui.ctx().load_texture("photo", p.picture.clone(), Default::default())));
        }
        let texture = self.texture.as_ref().unwrap().1.id();
        egui::CentralPanel::default().show(ui, |ui| picture(ui, p, texture));
    }
}

fn side(ui: &mut egui::Ui, p: &Photo) {
    let (word, colour) = if p.flagged() { ("CHECK THE CARD", AMBER) } else { ("CLEAN", GREEN) };
    ui.label(egui::RichText::new(p.score()).size(90.0).strong().color(colour));
    ui.label(egui::RichText::new(word).size(22.0).color(colour));
    if let Some(problem) = p.reading.problem {
        ui.label(problem);
    }
    for (i, h) in p.reading.holes.iter().enumerate() {
        ui.separator();
        ui.label(format!("{} {}: {}, model {:.0} % sure", if i == 0 { "Shot, hole" } else { "Other candidate" }, i + 1, h.value.map_or("?".into(), |v| v.to_string()), h.confidence * 100.0));
        for f in &h.flags {
            ui.colored_label(AMBER, f);
        }
        ui.push_id(i, |ui| ui.collapsing("Distance to each line", |ui| {
            for (g, (name, _)) in h.gaps.iter().zip(rings::LINES) {
                ui.monospace(format!("{name:>2} line {g:+6.1} mm"));
            }
        }));
    }
    ui.separator();
    if let Some((v, flag, note)) = &p.expected {
        ui.label(format!("Expected: {v}{}", if *flag { ", check the card" } else { ", clean" }));
        ui.weak(note);
        ui.separator();
    }
    ui.weak(format!("Model {:.0} ms, rings {:.0} ms", p.reading.model_ms, p.reading.rings_ms));
}

fn picture(ui: &mut egui::Ui, p: &Photo, texture: egui::TextureId) {
    let area = ui.available_rect_before_wrap();
    let scale = (area.width() / p.size[0]).min(area.height() / p.size[1]);
    let rect = egui::Rect::from_center_size(area.center(), vec2(p.size[0], p.size[1]) * scale);
    let paint = ui.painter_at(rect);
    paint.image(texture, rect, egui::Rect::from_min_max(pos2(0., 0.), pos2(1., 1.)), Color32::WHITE);
    let to = |q: [f64; 2]| -> Pos2 { rect.min + vec2(q[0] as f32, q[1] as f32) * scale };
    for e in &p.reading.rings {
        let line = (0..=120).map(|i| {
            let a = f64::from(i) * std::f64::consts::TAU / 120.;
            let d = [a.cos(), a.sin()];
            let r = e.radius(e.c, d);
            to([e.c[0] + r * d[0], e.c[1] + r * d[1]])
        }).collect();
        paint.line(line, Stroke::new(1.0, Color32::from_rgba_unmultiplied(0, 220, 255, 150)));
    }
    // A pellet is 4.5 mm across; the 9 ring is 26.4 mm.
    let r = p.reading.rings.get(2).map_or(12., |n| n.radius(n.c, [1., 0.]) * 2.25 / 13.2 * f64::from(scale)) as f32;
    for (i, h) in p.reading.holes.iter().enumerate() {
        let colour = if i > 0 { Color32::GRAY } else if h.flags.is_empty() { GREEN } else { AMBER };
        paint.circle_stroke(to(h.at), r, Stroke::new(2.0, colour));
        paint.text(to(h.at) + vec2(r + 4., -r - 4.), Align2::LEFT_BOTTOM, i + 1, FontId::proportional(18.), colour);
    }
}

fn check(photos: impl Iterator<Item = Photo>) {
    let (mut n, mut right, mut wrong_clean, mut missed, mut needless) = (0, 0, 0, 0, 0);
    let mut ms = vec![];
    for p in photos {
        ms.push((p.reading.model_ms, p.reading.rings_ms));
        let why: Vec<_> = p.reading.problem.into_iter().map(String::from).chain(p.reading.holes.iter().take(1).flat_map(|h| h.flags.clone())).collect();
        let Some((v, flag, _)) = &p.expected else {
            let all: Vec<_> = p.reading.holes.iter().map(|h| h.value.map_or("?".into(), |v| v.to_string())).collect();
            println!("      {:62} read {:2} holes [{}] | {}", p.name, p.score(), all.join(" "), why.join("; "));
            continue;
        };
        let ok = p.reading.holes.first().is_some_and(|h| h.value == Some(*v));
        n += 1;
        right += ok as i32;
        wrong_clean += (!ok && !p.flagged()) as i32;
        missed += (*flag && !p.flagged()) as i32;
        needless += (!*flag && p.flagged()) as i32;
        println!("{} {:62} read {:2} expected {v:2} {:5} | {}", if ok { "ok   " } else { "WRONG" }, p.name, p.score(), if *flag { "flag" } else { "clean" }, why.join("; "));
    }
    ms.sort_by(|a, b| a.0.total_cmp(&b.0));
    if ms.is_empty() {
        return println!("no .jpg files found");
    }
    println!("\n{right}/{n} right, {wrong_clean} wrong without a flag, {missed} flags missed, {needless} needless flags");
    println!("median model time {:.0} ms", ms[ms.len() / 2].0);
}

fn main() -> eframe::Result {
    let mut args = std::env::args().skip(1).peekable();
    let checking = args.next_if_eq("--check").is_some();
    let dir = PathBuf::from(args.next().unwrap_or(find("photos", PHOTOS)));
    let (send, incoming) = mpsc::channel();
    std::thread::spawn(move || {
        let ort = ort::init_from(find(LIBRARY, &format!("target/onnxruntime/{LIBRARY}"))).expect("no ONNX Runtime library: run ./package.sh first").build().expect("cannot start ONNX Runtime");
        let mut model = Session::builder(&ort).unwrap().commit_from_file(find("model.onnx", "model.onnx")).expect("cannot load model.onnx");
        let expected = expected(&dir);
        for f in files(&dir) {
            if let Some(p) = load(&mut model, &dir, &f, &expected) && send.send(p).is_err() {
                return;
            }
        }
    });
    if checking {
        check(incoming.iter());
        return Ok(());
    }
    let options = eframe::NativeOptions { viewport: egui::ViewportBuilder::default().with_inner_size([1500., 900.]), ..Default::default() };
    let app = App { photos: vec![], incoming, done: false, current: 0, texture: None };
    eframe::run_native("PROTOTYPE: YOLO + egui", options, Box::new(|_| Ok(Box::new(app))))
}
