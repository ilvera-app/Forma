use jsrt::harness::{run, Fun};
use tinyduration_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("dist/index.js::r", u0::r as Fun),
        ("dist/index.js::parseNum", u0::parse_num as Fun),
        ("dist/index.js::parse", u0::parse as Fun),
        ("dist/index.js::s", u0::s as Fun),
        ("dist/index.js::serialize", u0::serialize as Fun),
    ];
    run(&path, &fns, init_all);
}
