#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]
extern crate rtlib;
use rtlib::*;


#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec1 {
    pub latitude: f64,
    pub longitude: f64,
}

#[derive(Debug, Clone, PartialEq, Default)]
pub struct Rec2 {
    pub latitude: f64,
    pub longitude: f64,
    pub error: Rec1,
}

pub fn neighbors(hash_string: &[u16]) -> Result<Vec<S>, JsErr> {
    let hashstring_length: f64 = s_len(hash_string);
    let lonlat: Rec2 = decode(hash_string)?;
    let lat: f64 = lonlat.latitude;
    let lon: f64 = lonlat.longitude;
    let lat_err: f64 = (lonlat.error.clone()).latitude * 2.0_f64;
    let lon_err: f64 = (lonlat.error.clone()).longitude * 2.0_f64;
    let encode_neighbor = |neighbor_lat_dir: f64, neighbor_lon_dir: f64| -> Result<S, JsErr> {
        let mut neighbor_lat: f64;
        let mut neighbor_lon: f64;
        neighbor_lat = lat + (neighbor_lat_dir * lat_err);
        neighbor_lon = lon + (neighbor_lon_dir * lon_err);
        neighbor_lon = ensure_valid_lon(neighbor_lon);
        neighbor_lat = ensure_valid_lat(neighbor_lat);
        encode_spec2(neighbor_lat, neighbor_lon, hashstring_length)
    };
    let neighbor_hash_list: Vec<S> = vec![
        encode_neighbor(1.0_f64, 0.0_f64)?,
        encode_neighbor(1.0_f64, 1.0_f64)?,
        encode_neighbor(0.0_f64, 1.0_f64)?,
        encode_neighbor(-1.0_f64, 1.0_f64)?,
        encode_neighbor(-1.0_f64, 0.0_f64)?,
        encode_neighbor(-1.0_f64, -1.0_f64)?,
        encode_neighbor(0.0_f64, -1.0_f64)?,
        encode_neighbor(1.0_f64, -1.0_f64)?,
    ];
    Ok(neighbor_hash_list.clone())
}

pub fn decode(hash_string: &[u16]) -> Result<Rec2, JsErr> {
    let bbox: Vec<f64> = decode_bbox(hash_string)?;
    let lat: f64 = (v_index(&bbox, 0.0_f64).unwrap_or(f64::NAN)
        + v_index(&bbox, 2.0_f64).unwrap_or(f64::NAN))
        / 2.0_f64;
    let lon: f64 = (v_index(&bbox, 1.0_f64).unwrap_or(f64::NAN)
        + v_index(&bbox, 3.0_f64).unwrap_or(f64::NAN))
        / 2.0_f64;
    let lat_err: f64 = v_index(&bbox, 2.0_f64).unwrap_or(f64::NAN) - lat;
    let lon_err: f64 = v_index(&bbox, 3.0_f64).unwrap_or(f64::NAN) - lon;
    Ok(Rec2 {
        latitude: lat,
        longitude: lon,
        error: Rec1 {
            latitude: lat_err,
            longitude: lon_err,
        },
    })
}

pub fn decode_bbox(hash_string: &[u16]) -> Result<Vec<f64>, JsErr> {
    let mut code: S;
    let mut bits: f64;
    let mut bit: f64;
    let mut is_lon: bool = true;
    let mut max_lat: f64 = C_MAX_LAT;
    let mut min_lat: f64 = C_MIN_LAT;
    let mut max_lon: f64 = C_MAX_LON;
    let mut min_lon: f64 = C_MIN_LON;
    let mut mid: f64;
    let mut hash_value: Option<f64>;
    {
        let mut i: f64 = 0.0_f64;
        let l: f64 = s_len(hash_string);
        while i < l {
            {
                code = s_to_lower(&req(s_index(hash_string, i), "toLowerCase")?);
                hash_value = dict_get(&c_base32_codes_dict(), &code);
                {
                    bits = 4.0_f64;
                    while bits >= 0.0_f64 {
                        {
                            bit = js_band(js_shr(hash_value.unwrap_or(f64::NAN), bits), 1.0_f64);
                            if is_lon {
                                {
                                    mid = (max_lon + min_lon) / 2.0_f64;
                                    if bit == 1.0_f64 {
                                        {
                                            min_lon = mid;
                                        }
                                    } else {
                                        {
                                            max_lon = mid;
                                        }
                                    }
                                }
                            } else {
                                {
                                    mid = (max_lat + min_lat) / 2.0_f64;
                                    if bit == 1.0_f64 {
                                        {
                                            min_lat = mid;
                                        }
                                    } else {
                                        {
                                            max_lat = mid;
                                        }
                                    }
                                }
                            }
                            is_lon = !(is_lon);
                        }
                        bits -= 1.0;
                    }
                }
            }
            i += 1.0;
        }
    }
    Ok(vec![min_lat, min_lon, max_lat, max_lon])
}

pub fn ensure_valid_lon(lon: f64) -> f64 {
    if lon > C_MAX_LON {
        return C_MIN_LON + (lon % C_MAX_LON);
    }
    if lon < C_MIN_LON {
        return C_MAX_LON + (lon % C_MAX_LON);
    }
    lon
}

pub fn ensure_valid_lat(lat: f64) -> f64 {
    if lat > C_MAX_LAT {
        return C_MAX_LAT;
    }
    if lat < C_MIN_LAT {
        return C_MIN_LAT;
    }
    lat
}

pub fn encode(latitude: f64, longitude: f64, mut number_of_chars: Option<f64>) -> Result<S, JsErr> {
    let mut code: Option<S>;
    {
        if number_of_chars.is_none() {
            {
                number_of_chars = Some(9.0_f64);
            }
        }
    }
    let mut chars: Vec<Option<S>> = vec![];
    let mut bits: f64 = 0.0_f64;
    let mut bits_total: f64 = 0.0_f64;
    let mut hash_value: f64 = 0.0_f64;
    let mut max_lat: f64 = C_MAX_LAT;
    let mut min_lat: f64 = C_MIN_LAT;
    let mut max_lon: f64 = C_MAX_LON;
    let mut min_lon: f64 = C_MIN_LON;
    let mut mid: f64;
    while (chars.len() as f64) < number_of_chars.unwrap_or(f64::NAN) {
        {
            if (bits_total % 2.0_f64) == 0.0_f64 {
                {
                    mid = (max_lon + min_lon) / 2.0_f64;
                    if longitude > mid {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 1.0_f64;
                            min_lon = mid;
                        }
                    } else {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 0.0_f64;
                            max_lon = mid;
                        }
                    }
                }
            } else {
                {
                    mid = (max_lat + min_lat) / 2.0_f64;
                    if latitude > mid {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 1.0_f64;
                            min_lat = mid;
                        }
                    } else {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 0.0_f64;
                            max_lat = mid;
                        }
                    }
                }
            }
            bits += 1.0;
            bits_total += 1.0;
            if bits == 5.0_f64 {
                {
                    code = s_index(&c_base32_codes(), hash_value);
                    chars.push(code.clone());
                    bits = 0.0_f64;
                    hash_value = 0.0_f64;
                }
            }
        }
    }
    Ok(s_join_opt(&chars, &s_lit("")))
}

pub fn encode_spec2(latitude: f64, longitude: f64, number_of_chars: f64) -> Result<S, JsErr> {
    let mut code: Option<S>;
    {
        {}
    }
    let mut chars: Vec<Option<S>> = vec![];
    let mut bits: f64 = 0.0_f64;
    let mut bits_total: f64 = 0.0_f64;
    let mut hash_value: f64 = 0.0_f64;
    let mut max_lat: f64 = C_MAX_LAT;
    let mut min_lat: f64 = C_MIN_LAT;
    let mut max_lon: f64 = C_MAX_LON;
    let mut min_lon: f64 = C_MIN_LON;
    let mut mid: f64;
    while (chars.len() as f64) < number_of_chars {
        {
            if (bits_total % 2.0_f64) == 0.0_f64 {
                {
                    mid = (max_lon + min_lon) / 2.0_f64;
                    if longitude > mid {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 1.0_f64;
                            min_lon = mid;
                        }
                    } else {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 0.0_f64;
                            max_lon = mid;
                        }
                    }
                }
            } else {
                {
                    mid = (max_lat + min_lat) / 2.0_f64;
                    if latitude > mid {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 1.0_f64;
                            min_lat = mid;
                        }
                    } else {
                        {
                            hash_value = js_shl(hash_value, 1.0_f64) + 0.0_f64;
                            max_lat = mid;
                        }
                    }
                }
            }
            bits += 1.0;
            bits_total += 1.0;
            if bits == 5.0_f64 {
                {
                    code = s_index(&c_base32_codes(), hash_value);
                    chars.push(code.clone());
                    bits = 0.0_f64;
                    hash_value = 0.0_f64;
                }
            }
        }
    }
    Ok(s_join_opt(&chars, &s_lit("")))
}

const C_MAX_LAT: f64 = 90.0_f64;

const C_MIN_LAT: f64 = -90.0_f64;

const C_MAX_LON: f64 = 180.0_f64;

const C_MIN_LON: f64 = -180.0_f64;

fn c_base32_codes_dict() -> Vec<(S, f64)> {
    vec![
        (s_lit("0"), 0.0_f64),
        (s_lit("1"), 1.0_f64),
        (s_lit("2"), 2.0_f64),
        (s_lit("3"), 3.0_f64),
        (s_lit("4"), 4.0_f64),
        (s_lit("5"), 5.0_f64),
        (s_lit("6"), 6.0_f64),
        (s_lit("7"), 7.0_f64),
        (s_lit("8"), 8.0_f64),
        (s_lit("9"), 9.0_f64),
        (s_lit("b"), 10.0_f64),
        (s_lit("c"), 11.0_f64),
        (s_lit("d"), 12.0_f64),
        (s_lit("e"), 13.0_f64),
        (s_lit("f"), 14.0_f64),
        (s_lit("g"), 15.0_f64),
        (s_lit("h"), 16.0_f64),
        (s_lit("j"), 17.0_f64),
        (s_lit("k"), 18.0_f64),
        (s_lit("m"), 19.0_f64),
        (s_lit("n"), 20.0_f64),
        (s_lit("p"), 21.0_f64),
        (s_lit("q"), 22.0_f64),
        (s_lit("r"), 23.0_f64),
        (s_lit("s"), 24.0_f64),
        (s_lit("t"), 25.0_f64),
        (s_lit("u"), 26.0_f64),
        (s_lit("v"), 27.0_f64),
        (s_lit("w"), 28.0_f64),
        (s_lit("x"), 29.0_f64),
        (s_lit("y"), 30.0_f64),
        (s_lit("z"), 31.0_f64),
    ]
}

fn c_base32_codes() -> S {
    s_lit("0123456789bcdefghjkmnpqrstuvwxyz")
}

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
fn dec_s(j: &J) -> S {
    match j {
        J::A(a) => a
            .iter()
            .map(|x| match x {
                J::N(n) => *n as u16,
                _ => panic!(),
            })
            .collect(),
        _ => panic!("str"),
    }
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
#[allow(dead_code)]
fn enc_vec_s(x: &[S]) -> String {
    format!("[{}]", x.iter().map(enc_s).collect::<Vec<_>>().join(","))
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
        let a0 = dec_s(&_args[0]);
        match neighbors(&a0) {
            Ok(v) => println!("V {}", enc_vec_s(&v)),
            Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)),
        }
    }
}
