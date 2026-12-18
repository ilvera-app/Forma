use jsrt::harness::{run, Fun};
use minimist_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("index.js::hasKey", u0::has_key as Fun),
        ("index.js::isNumber", u0::is_number as Fun),
        (
            "index.js::isConstructorOrProto",
            u0::is_constructor_or_proto as Fun,
        ),
        ("index.js::module.exports", u0::module_exports as Fun),
    ];
    run(&path, &fns, init_all);
}
