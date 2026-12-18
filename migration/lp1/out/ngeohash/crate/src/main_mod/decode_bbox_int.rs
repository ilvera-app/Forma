#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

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
        'l0: while i < lon_bits {
            {
                lon_bit = get_bit(hash_int, (bit_depth - 1.0_f64) - (i * 2.0_f64));
                if lon_bit == 0.0_f64 {
                    {
                        max_lon = ((max_lon + min_lon) / 2.0_f64);
                    }
                } else {
                    {
                        min_lon = ((max_lon + min_lon) / 2.0_f64);
                    }
                }
            }
            i += 1.0;
        }
    }
    {
        j = 0.0_f64;
        'l1: while j < lat_bits {
            {
                lat_bit = get_bit(hash_int, (bit_depth - 2.0_f64) - (j * 2.0_f64));
                if lat_bit == 0.0_f64 {
                    {
                        max_lat = ((max_lat + min_lat) / 2.0_f64);
                    }
                } else {
                    {
                        min_lat = ((max_lat + min_lat) / 2.0_f64);
                    }
                }
            }
            j += 1.0;
        }
    }
    vec![min_lat, min_lon, max_lat, max_lon]
}

pub fn get_bit(bits: f64, position: f64) -> f64 {
    js_band((bits / js_pow(2.0_f64, position)), 1.0_f64)
}

const C_MAX_LAT: f64 = 90.0_f64;

const C_MIN_LAT: f64 = (-90.0_f64);

const C_MAX_LON: f64 = 180.0_f64;

const C_MIN_LON: f64 = (-180.0_f64);
