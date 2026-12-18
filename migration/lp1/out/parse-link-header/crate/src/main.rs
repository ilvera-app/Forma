use jsrt::harness::{run, Fun};
use parse_link_header_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("index.js::hasRel", u0::has_rel as Fun),
        ("index.js::createObjects", u0::create_objects as Fun),
        ("index.js::checkHeader", u0::check_header as Fun),
    ];
    run(&path, &fns, init_all);
}
