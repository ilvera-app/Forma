use jsrt::harness::{run, Fun};
use range_parser_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("dist/index.js::format", u0::format as Fun),
        ("dist/index.js::parse", u0::parse as Fun),
        ("dist/index.js::parsePos", u0::parse_pos as Fun),
        ("dist/index.js::combineRanges", u0::combine_ranges as Fun),
    ];
    run(&path, &fns, init_all);
}
