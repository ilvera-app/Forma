#![allow(
    unused_assignments,
    unused_mut,
    unused_parens,
    unused_labels,
    non_snake_case
)]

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
