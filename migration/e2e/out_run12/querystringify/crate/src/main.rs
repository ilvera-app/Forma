use jsrt::harness::{run, Fun};
use querystringify_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("index.js::decode", u0::decode as Fun),
        ("index.js::encode", u0::encode as Fun),
        ("index.js::querystring", u0::querystring as Fun),
        ("index.js::querystringify", u0::querystringify as Fun),
    ];
    run(&path, &fns, init_all);
}
