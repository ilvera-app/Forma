#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

use rtlib::*;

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
    'l0: while bits_total < bit_depth {
        {
            combined_bits = (combined_bits * 2.0_f64);
            if (bits_total % 2.0_f64) == 0.0_f64 {
                {
                    mid = ((max_lon + min_lon) / 2.0_f64);
                    if longitude > mid {
                        {
                            combined_bits = (combined_bits + 1.0_f64);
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
                    mid = ((max_lat + min_lat) / 2.0_f64);
                    if latitude > mid {
                        {
                            combined_bits = (combined_bits + 1.0_f64);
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

const C_MAX_LAT: f64 = 90.0_f64;

const C_MIN_LAT: f64 = (-90.0_f64);

const C_MAX_LON: f64 = 180.0_f64;

const C_MIN_LON: f64 = (-180.0_f64);
