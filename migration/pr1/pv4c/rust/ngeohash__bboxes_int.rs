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

pub fn bboxes_int(
    min_lat: f64,
    min_lon: f64,
    max_lat: f64,
    max_lon: f64,
    mut bit_depth: f64,
) -> Vec<f64> {
    let mut lat: f64;
    let mut lon: f64;
    bit_depth = {
        let v = bit_depth;
        if truthy_num(v) {
            v
        } else {
            52.0_f64
        }
    };
    let hash_south_west: f64 = encode_int(min_lat, min_lon, bit_depth);
    let hash_north_east: f64 = encode_int(max_lat, max_lon, bit_depth);
    let latlon: Rec2 = decode_int(hash_south_west, bit_depth);
    let per_lat: f64 = (latlon.error.clone()).latitude * 2.0_f64;
    let per_lon: f64 = (latlon.error.clone()).longitude * 2.0_f64;
    let box_south_west: Vec<f64> = decode_bbox_int(hash_south_west, bit_depth);
    let box_north_east: Vec<f64> = decode_bbox_int(hash_north_east, bit_depth);
    let lat_step: f64 = js_round(
        (v_index(&box_north_east, 0.0_f64).unwrap_or(f64::NAN)
            - v_index(&box_south_west, 0.0_f64).unwrap_or(f64::NAN))
            / per_lat,
    );
    let lon_step: f64 = js_round(
        (v_index(&box_north_east, 1.0_f64).unwrap_or(f64::NAN)
            - v_index(&box_south_west, 1.0_f64).unwrap_or(f64::NAN))
            / per_lon,
    );
    let mut hash_list: Vec<f64> = vec![];
    {
        lat = 0.0_f64;
        while lat <= lat_step {
            {
                {
                    lon = 0.0_f64;
                    while lon <= lon_step {
                        {
                            hash_list.push(neighbor_int(hash_south_west, &[lat, lon], bit_depth));
                        }
                        lon += 1.0;
                    }
                }
            }
            lat += 1.0;
        }
    }
    hash_list.clone()
}

pub fn encode_int(latitude: f64, longitude: f64, mut bit_depth: f64) -> f64 {
    bit_depth = {
        let v = bit_depth;
        if truthy_num(v) {
            v
        } else {
            52.0_f64
        }
    };
    let mut bits_total: f64 = 0.0_f64;
    let mut max_lat: f64 = C_MAX_LAT;
    let mut min_lat: f64 = C_MIN_LAT;
    let mut max_lon: f64 = C_MAX_LON;
    let mut min_lon: f64 = C_MIN_LON;
    let mut mid: f64;
    let mut combined_bits: f64 = 0.0_f64;
    while bits_total < bit_depth {
        {
            combined_bits *= 2.0_f64;
            if (bits_total % 2.0_f64) == 0.0_f64 {
                {
                    mid = (max_lon + min_lon) / 2.0_f64;
                    if longitude > mid {
                        {
                            combined_bits += 1.0_f64;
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
                    if latitude > mid {
                        {
                            combined_bits += 1.0_f64;
                            min_lat = mid;
                        }
                    } else {
                        {
                            max_lat = mid;
                        }
                    }
                }
            }
            bits_total += 1.0;
        }
    }
    combined_bits
}

pub fn decode_int(hash_int: f64, bit_depth: f64) -> Rec2 {
    let bbox: Vec<f64> = decode_bbox_int(hash_int, bit_depth);
    let lat: f64 = (v_index(&bbox, 0.0_f64).unwrap_or(f64::NAN)
        + v_index(&bbox, 2.0_f64).unwrap_or(f64::NAN))
        / 2.0_f64;
    let lon: f64 = (v_index(&bbox, 1.0_f64).unwrap_or(f64::NAN)
        + v_index(&bbox, 3.0_f64).unwrap_or(f64::NAN))
        / 2.0_f64;
    let lat_err: f64 = v_index(&bbox, 2.0_f64).unwrap_or(f64::NAN) - lat;
    let lon_err: f64 = v_index(&bbox, 3.0_f64).unwrap_or(f64::NAN) - lon;
    Rec2 {
        latitude: lat,
        longitude: lon,
        error: Rec1 {
            latitude: lat_err,
            longitude: lon_err,
        },
    }
}

pub fn decode_bbox_int(hash_int: f64, mut bit_depth: f64) -> Vec<f64> {
    let mut i: f64;
    let mut lon_bit: f64;
    let mut j: f64;
    let mut lat_bit: f64;
    bit_depth = {
        let v = bit_depth;
        if truthy_num(v) {
            v
        } else {
            52.0_f64
        }
    };
    let mut max_lat: f64 = C_MAX_LAT;
    let mut min_lat: f64 = C_MIN_LAT;
    let mut max_lon: f64 = C_MAX_LON;
    let mut min_lon: f64 = C_MIN_LON;
    let lon_bits: f64 = (bit_depth / 2.0_f64).ceil();
    let lat_bits: f64 = (bit_depth / 2.0_f64).floor();
    {
        i = 0.0_f64;
        while i < lon_bits {
            {
                lon_bit = get_bit(hash_int, (bit_depth - 1.0_f64) - (i * 2.0_f64));
                if lon_bit == 0.0_f64 {
                    {
                        max_lon = (max_lon + min_lon) / 2.0_f64;
                    }
                } else {
                    {
                        min_lon = (max_lon + min_lon) / 2.0_f64;
                    }
                }
            }
            i += 1.0;
        }
    }
    {
        j = 0.0_f64;
        while j < lat_bits {
            {
                lat_bit = get_bit(hash_int, (bit_depth - 2.0_f64) - (j * 2.0_f64));
                if lat_bit == 0.0_f64 {
                    {
                        max_lat = (max_lat + min_lat) / 2.0_f64;
                    }
                } else {
                    {
                        min_lat = (max_lat + min_lat) / 2.0_f64;
                    }
                }
            }
            j += 1.0;
        }
    }
    vec![min_lat, min_lon, max_lat, max_lon]
}

pub fn get_bit(bits: f64, position: f64) -> f64 {
    js_band(bits / js_pow(2.0_f64, position), 1.0_f64)
}

pub fn neighbor_int(hash_int: f64, direction: &[f64], mut bit_depth: f64) -> f64 {
    bit_depth = {
        let v = bit_depth;
        if truthy_num(v) {
            v
        } else {
            52.0_f64
        }
    };
    let lonlat: Rec2 = decode_int(hash_int, bit_depth);
    let mut neighbor_lat: f64 = lonlat.latitude
        + ((v_index(direction, 0.0_f64).unwrap_or(f64::NAN) * (lonlat.error.clone()).latitude)
            * 2.0_f64);
    let mut neighbor_lon: f64 = lonlat.longitude
        + ((v_index(direction, 1.0_f64).unwrap_or(f64::NAN) * (lonlat.error.clone()).longitude)
            * 2.0_f64);
    neighbor_lon = ensure_valid_lon(neighbor_lon);
    neighbor_lat = ensure_valid_lat(neighbor_lat);
    encode_int(neighbor_lat, neighbor_lon, bit_depth)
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

const C_MAX_LAT: f64 = 90.0_f64;

const C_MIN_LAT: f64 = -90.0_f64;

const C_MAX_LON: f64 = 180.0_f64;

const C_MIN_LON: f64 = -180.0_f64;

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
fn enc_vec_f64_(x: &[f64]) -> String {
    format!("[{}]", x.iter().map(enc_f64).collect::<Vec<_>>().join(","))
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
        let a0 = dec_f64(&_args[0]);
        let a1 = dec_f64(&_args[1]);
        let a2 = dec_f64(&_args[2]);
        let a3 = dec_f64(&_args[3]);
        let a4 = dec_f64(&_args[4]);
        let v = bboxes_int(a0, a1, a2, a3, a4);
        println!("V {}", enc_vec_f64_(&v));
    }
}
