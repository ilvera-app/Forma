use jsrt::harness::{run, Fun};
use ngeohash_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("main.js::encode", u0::encode as Fun),
        ("main.js::encode_int", u0::encode_int as Fun),
        ("main.js::decode_bbox", u0::decode_bbox as Fun),
        ("main.js::decode_bbox_int", u0::decode_bbox_int as Fun),
        ("main.js::get_bit", u0::get_bit as Fun),
        ("main.js::decode", u0::decode as Fun),
        ("main.js::decode_int", u0::decode_int as Fun),
        ("main.js::neighbor", u0::neighbor as Fun),
        ("main.js::neighbor_int", u0::neighbor_int as Fun),
        ("main.js::neighbors", u0::neighbors as Fun),
        ("main.js::neighbors_int", u0::neighbors_int as Fun),
        ("main.js::bboxes", u0::bboxes as Fun),
        ("main.js::bboxes_int", u0::bboxes_int as Fun),
        ("main.js::ensure_valid_lon", u0::ensure_valid_lon as Fun),
        ("main.js::ensure_valid_lat", u0::ensure_valid_lat as Fun),
    ];
    run(&path, &fns, init_all);
}
