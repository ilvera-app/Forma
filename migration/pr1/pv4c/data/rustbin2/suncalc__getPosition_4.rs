#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub azimuth: f64,
    pub altitude: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub ra: f64,
    pub dec: f64,
    pub lon: f64,
}

pub fn get_position(date: JsDate, lat: f64, lng: f64) -> Rec1 {
    let lw: f64 = c_rad() * (-lng);
    let phi: f64 = c_rad() * lat;
    let d: f64 = to_days(date);
    let c: Rec2 = sun_coords(to_days_tt(d));
    let h: f64 = sidereal_time(d, lw) - c.ra;
    let h_c2: f64 = altitude(h, phi, c.dec);
    Rec1 {
        azimuth: azimuth(h, phi, c.dec),
        altitude: ((h_c2 + astro_refraction(h_c2)) / c_rad()),
    }
}

pub fn to_days(date: JsDate) -> f64 {
    (((date.0 / c_day_ms()) - 0.5_f64) + C_J1970) - C_J2000
}

pub fn sun_coords(d: f64) -> Rec2 {
    let t: f64 = d / 36525.0_f64;
    let l0: f64 = c_rad() * (280.46646_f64 + (t * (36000.76983_f64 + (t * 0.0003032_f64))));
    let m: f64 = c_rad() * (357.52911_f64 + (t * (35999.05029_f64 - (t * 0.0001537_f64))));
    let sin_m: f64 = js_sin(m);
    let cos_m: f64 = js_cos(m);
    let c: f64 = c_rad()
        * ((((1.914602_f64 - (t * (0.004817_f64 + (t * 0.000014_f64)))) * sin_m)
            + ((((0.019993_f64 - (0.000101_f64 * t)) * 2.0_f64) * sin_m) * cos_m))
            + ((0.000289_f64 * sin_m) * (3.0_f64 - ((4.0_f64 * sin_m) * sin_m))));
    let om: f64 = c_rad() * (125.04_f64 - (1934.136_f64 * t));
    let l: f64 = (l0 + c) - (c_rad() * (0.00569_f64 + (0.00478_f64 * js_sin(om))));
    let e: f64 = (c_rad()
        * (23.439291_f64 - (t * (0.0130042_f64 + (t * (1.6e-7_f64 - (t * 5.04e-7_f64)))))))
        + ((c_rad() * 0.00256_f64) * js_cos(om));
    Rec2 {
        ra: js_atan2(js_cos(e) * js_sin(l), js_cos(l)),
        dec: js_asin(js_sin(e) * js_sin(l)),
        lon: l,
    }
}

pub fn to_days_tt(d: f64) -> f64 {
    d + (delta_t(d) / 86400.0_f64)
}

pub fn delta_t(d: f64) -> f64 {
    let y: f64 = 2000.5_f64 + (d / 365.2425_f64);
    let t: f64;
    if y < 1920.0_f64 {
        {
            t = y - 1900.0_f64;
            return (-2.79_f64)
                + (t * (1.494119_f64
                    + (t * ((-0.0598939_f64) + (t * (0.0061966_f64 - (t * 0.000197_f64)))))));
        }
    }
    if y < 1941.0_f64 {
        {
            t = y - 1920.0_f64;
            return 21.2_f64 + (t * (0.84493_f64 + (t * ((-0.0761_f64) + (t * 0.0020936_f64)))));
        }
    }
    if y < 1961.0_f64 {
        {
            t = y - 1950.0_f64;
            return 29.07_f64
                + (t * (0.407_f64 + (t * (((-1.0_f64) / 233.0_f64) + (t / 2547.0_f64)))));
        }
    }
    if y < 1986.0_f64 {
        {
            t = y - 1975.0_f64;
            return 45.45_f64
                + (t * (1.067_f64 + (t * (((-1.0_f64) / 260.0_f64) - (t / 718.0_f64)))));
        }
    }
    if y < 2005.0_f64 {
        {
            t = y - 2000.0_f64;
            return 63.86_f64
                + (t * (0.3345_f64
                    + (t * ((-0.060374_f64)
                        + (t * (0.0017275_f64
                            + (t * (0.000651814_f64 + (t * 0.00002373599_f64)))))))));
        }
    }
    if y < 2050.0_f64 {
        {
            t = y - 2000.0_f64;
            return 62.92_f64 + (t * (0.32217_f64 + (t * 0.005589_f64)));
        }
    }
    t = (y - 1820.0_f64) / 100.0_f64;
    ((-20.0_f64) + ((32.0_f64 * t) * t)) - (0.5628_f64 * (2150.0_f64 - y))
}

pub fn sidereal_time(d: f64, lw: f64) -> f64 {
    (c_rad() * (280.46061837_f64 + (360.98564736629_f64 * d))) - lw
}

pub fn altitude(h: f64, phi: f64, dec: f64) -> f64 {
    js_asin((js_sin(phi) * js_sin(dec)) + ((js_cos(phi) * js_cos(dec)) * js_cos(h)))
}

pub fn azimuth(h: f64, phi: f64, dec: f64) -> f64 {
    ((js_atan2(
        js_sin(h),
        (js_cos(h) * js_sin(phi)) - (js_tan(dec) * js_cos(phi)),
    ) / c_rad())
        + 540.0_f64)
        % 360.0_f64
}

pub fn astro_refraction(mut h: f64) -> f64 {
    if h < 0.0_f64 {
        h = 0.0_f64;
    }
    0.0002967_f64 / js_tan(h + (0.00312536_f64 / (h + 0.08901179_f64)))
}

fn c_rad() -> f64 {
    c_pi() / 180.0_f64
}

fn c_pi() -> f64 {
    std::f64::consts::PI
}

fn c_day_ms() -> f64 {
    ((1000.0_f64 * 60.0_f64) * 60.0_f64) * 24.0_f64
}

const C_J1970: f64 = 2440588.0_f64;

const C_J2000: f64 = 2451545.0_f64;

#[allow(dead_code)] #[derive(Debug, Clone)] enum J {
    Null,
    B(bool),
    N(f64),
    S(String),
    A(Vec<J>),
    O(Vec<(String, J)>),
}
struct P<'a> {
    b: &'a [u8],
    i: usize,
}
impl<'a> P<'a> {
    fn ws(&mut self) {
        while self.i < self.b.len() && (self.b[self.i] == b' ') {
            self.i += 1;
        }
    }
    fn val(&mut self) -> J {
        self.ws();
        match self.b[self.i] {
            b'n' => {
                self.i += 4;
                J::Null
            }
            b't' => {
                self.i += 4;
                J::B(true)
            }
            b'f' => {
                self.i += 5;
                J::B(false)
            }
            b'"' => {
                self.i += 1;
                let st = self.i;
                while self.b[self.i] != b'"' {
                    self.i += 1;
                }
                let s = std::str::from_utf8(&self.b[st..self.i])
                    .unwrap()
                    .to_string();
                self.i += 1;
                J::S(s)
            }
            b'[' => {
                self.i += 1;
                let mut v = vec![];
                loop {
                    self.ws();
                    if self.b[self.i] == b']' {
                        self.i += 1;
                        break;
                    }
                    v.push(self.val());
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::A(v)
            }
            b'{' => {
                self.i += 1;
                let mut v = vec![];
                loop {
                    self.ws();
                    if self.b[self.i] == b'}' {
                        self.i += 1;
                        break;
                    }
                    let k = match self.val() {
                        J::S(s) => s,
                        _ => panic!(),
                    };
                    self.ws();
                    self.i += 1;
                    let x = self.val();
                    v.push((k, x));
                    self.ws();
                    if self.b[self.i] == b',' {
                        self.i += 1;
                    }
                }
                J::O(v)
            }
            _ => {
                let st = self.i;
                while self.i < self.b.len()
                    && (self.b[self.i] == b'-' || self.b[self.i].is_ascii_digit())
                {
                    self.i += 1;
                }
                J::N(
                    std::str::from_utf8(&self.b[st..self.i])
                        .unwrap()
                        .parse()
                        .unwrap(),
                )
            }
        }
    }
}
#[allow(dead_code)]
fn dec_jsdate(j: &J) -> JsDate {
    match j {
        J::S(s) => JsDate(if s == "NaN" {
            f64::NAN
        } else {
            f64::from_bits(u64::from_str_radix(s, 16).unwrap())
        }),
        _ => panic!("date"),
    }
}
#[allow(dead_code)]
fn dec_f64(j: &J) -> f64 {
    match j {
        J::S(s) => {
            if s == "NaN" {
                f64::NAN
            } else {
                f64::from_bits(u64::from_str_radix(s, 16).unwrap())
            }
        }
        _ => panic!("num"),
    }
}
#[allow(dead_code)]
fn enc_f64(x: &f64) -> String {
    if x.is_nan() {
        "\"NaN\"".to_string()
    } else {
        format!("\"{:016x}\"", x.to_bits())
    }
}
#[allow(dead_code)]
fn enc_rec1(x: &Rec1) -> String {
    let mut parts: Vec<String> = vec![];
    parts.push(format!("{}:{}", "\"azimuth\"", enc_f64(&x.azimuth)));
    parts.push(format!("{}:{}", "\"altitude\"", enc_f64(&x.altitude)));
    format!("{{{}}}", parts.join(","))
}
#[allow(dead_code)]
fn enc_s(x: &S) -> String {
    format!(
        "[{}]",
        x.iter()
            .map(|u| u.to_string())
            .collect::<Vec<_>>()
            .join(",")
    )
}
fn main() {
    use std::io::BufRead;
    let stdin = std::io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let mut p = P {
            b: line.as_bytes(),
            i: 0,
        };
        let _args = match p.val() {
            J::A(a) => a,
            _ => panic!(),
        };
        let a0 = dec_jsdate(&_args[0]);
        let a1 = dec_f64(&_args[1]);
        let a2 = dec_f64(&_args[2]);
        let v = get_position(a0, a1, a2);
        println!("V {}", enc_rec1(&v));
    }
}
