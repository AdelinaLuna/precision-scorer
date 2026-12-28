//! Score a hole by geometry: fit an ellipse to each printed line, then measure how far the pellet's edge is from it.

pub type P = [f64; 2];
const PELLET: f64 = 2.25;
/// Printed line radii in mm, and the value a pellet touching them scores. Nominal, so only used to know where to look.
pub const LINES: [(&str, f64); 9] =
    [("X", 2.5), ("10", 5.2), ("9", 13.2), ("8", 21.2), ("7", 29.2), ("6", 37.2), ("5", 45.2), ("4", 53.2), ("3", 61.2)];
const NINE: f64 = 13.2;

pub struct Gray {
    pub w: usize,
    pub h: usize,
    pub px: Vec<f32>,
}

impl Gray {
    fn at(&self, p: P) -> f32 {
        let (x, y) = (p[0].clamp(0., self.w as f64 - 1.001), p[1].clamp(0., self.h as f64 - 1.001));
        let (i, j) = (x as usize, y as usize);
        let (u, v) = ((x - i as f64) as f32, (y - j as f64) as f32);
        let g = |a: usize, b: usize| self.px[b * self.w + a];
        (g(i, j) * (1. - u) + g(i + 1, j) * u) * (1. - v) + (g(i, j + 1) * (1. - u) + g(i + 1, j + 1) * u) * v
    }
}

/// Points p with (p-c)' [[a,b],[b,d]] (p-c) = 1.
#[derive(Clone, Copy)]
pub struct Ellipse {
    pub c: P,
    m: [f64; 3],
}

impl Ellipse {
    pub fn circle(c: P, r: f64) -> Self {
        Self { c, m: [1. / (r * r), 0., 1. / (r * r)] }
    }
    fn grown(self, f: f64) -> Self {
        Self { c: self.c, m: self.m.map(|v| v / (f * f)) }
    }
    /// Distance from `o` to the ellipse along `d`.
    pub fn radius(&self, o: P, d: P) -> f64 {
        let [a, b, e] = self.m;
        let s = [o[0] - self.c[0], o[1] - self.c[1]];
        let dot = |p: P, q: P| a * p[0] * q[0] + b * (p[0] * q[1] + p[1] * q[0]) + e * p[1] * q[1];
        let (q, h, k) = (dot(d, d), dot(s, d), dot(s, s) - 1.);
        (-h + (h * h - q * k).max(0.).sqrt()) / q
    }
    /// Least squares on ax2 + bxy + cy2 + dx + ey = 1, in coordinates centred and scaled to about 1.
    fn through(pts: &[P]) -> Option<Self> {
        let n = pts.len() as f64;
        let mid = [pts.iter().map(|p| p[0]).sum::<f64>() / n, pts.iter().map(|p| p[1]).sum::<f64>() / n];
        let s = pts.iter().map(|p| (p[0] - mid[0]).hypot(p[1] - mid[1])).sum::<f64>() / n;
        let mut m = [[0f64; 6]; 5];
        for p in pts {
            let (x, y) = ((p[0] - mid[0]) / s, (p[1] - mid[1]) / s);
            let row = [x * x, x * y, y * y, x, y, 1.];
            for i in 0..5 {
                for j in 0..6 {
                    m[i][j] += row[i] * row[j];
                }
            }
        }
        for i in 0..5 {
            let pivot = (i..5).max_by(|&a, &b| m[a][i].abs().total_cmp(&m[b][i].abs()))?;
            m.swap(i, pivot);
            if m[i][i].abs() < 1e-12 {
                return None;
            }
            for r in 0..5 {
                if r != i {
                    let f = m[r][i] / m[i][i];
                    for k in i..6 {
                        m[r][k] -= f * m[i][k];
                    }
                }
            }
        }
        let v: Vec<f64> = (0..5).map(|i| m[i][5] / m[i][i]).collect();
        let (a, b, d) = (v[0], v[1] / 2., v[2]);
        let det = a * d - b * b;
        if det <= 0. || a <= 0. {
            return None; // not an ellipse
        }
        let c = [-(d * v[3] - b * v[4]) / (2. * det), -(a * v[4] - b * v[3]) / (2. * det)];
        let k = (1. + a * c[0] * c[0] + 2. * b * c[0] * c[1] + d * c[1] * c[1]) * s * s;
        Some(Self { c: [c[0] * s + mid[0], c[1] * s + mid[1]], m: [a / k, b / k, d / k] })
    }
}

fn unit(deg: f64) -> P {
    [deg.to_radians().cos(), deg.to_radians().sin()]
}

/// The ellipse through the brightest points near `e`, or None if too little of the line is visible.
fn fit(g: &Gray, mut e: Ellipse, scale: f64, reaches: &[f64]) -> Option<Ellipse> {
    for reach in reaches {
        let mut pts = vec![];
        for i in 0..180 {
            let d = unit(i as f64 * 2.);
            let r = e.radius(e.c, d);
            let at = |k: usize| {
                let q = r - reach * scale + k as f64 * 0.5;
                [e.c[0] + q * d[0], e.c[1] + q * d[1]]
            };
            let n = (2. * reach * scale / 0.5) as usize;
            let v: Vec<f32> = (0..n).map(|k| g.at(at(k))).collect();
            let best = (0..n).max_by(|&a, &b| v[a].total_cmp(&v[b]))?;
            let mut sorted = v.clone();
            sorted.sort_by(f32::total_cmp);
            if best > 0 && best < n - 1 && v[best] - sorted[n / 2] > 12. {
                pts.push(at(best));
            }
        }
        for _ in 0..4 {
            if pts.len() < 60 {
                return None;
            }
            e = Ellipse::through(&pts)?;
            let off = |p: &P| {
                let (x, y) = (p[0] - e.c[0], p[1] - e.c[1]);
                let l = x.hypot(y);
                (l - e.radius(e.c, [x / l, y / l])).abs()
            };
            let mut all: Vec<f64> = pts.iter().map(off).collect();
            all.sort_by(f64::total_cmp);
            let limit = (0.3 * scale).max(2. * all[all.len() / 2]);
            pts.retain(|p| off(p) <= limit);
        }
    }
    Some(e)
}

/// Every printed line, from a rough centre and scale (px per mm). None if the 9 ring cannot be fitted.
pub fn find(g: &Gray, bull: P, scale: f64) -> Option<Vec<Ellipse>> {
    let nine = fit(g, Ellipse::circle(bull, NINE * scale), scale, &[2.0, 0.8])?;
    let mut last = (nine, NINE);
    Some(LINES.iter().map(|&(name, r)| {
        let base = if r < NINE { (nine, NINE) } else { last };
        let guess = base.0.grown(r / base.1);
        // The 3 line is black on white, so it is placed one ring beyond the 4 line.
        let e = match name {
            "9" => nine,
            "3" => guess,
            _ => fit(g, guess, scale, &[0.9]).unwrap_or(guess),
        };
        if r >= NINE {
            last = (e, r);
        }
        e
    }).collect())
}

/// mm from each line to the pellet's nearest edge, negative once the pellet touches it.
pub fn gaps(rings: &[Ellipse], hole: P) -> Vec<f64> {
    let nine = rings[2];
    let (x, y) = (hole[0] - nine.c[0], hole[1] - nine.c[1]);
    let l = x.hypot(y).max(1e-9);
    let d = [x / l, y / l];
    let px_per_mm = nine.radius(nine.c, d) / NINE;
    rings.iter().map(|r| (l - r.radius(nine.c, d)) / px_per_mm - PELLET).collect()
}
