use jsonpointer_rs::dynamic::*;
use jsrt::harness::{run, Fun};

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("jsonpointer.js::escapeReplacer", u0::escape_replacer as Fun),
        ("jsonpointer.js::untilde", u0::untilde as Fun),
        ("jsonpointer.js::setter", u0::setter as Fun),
        ("jsonpointer.js::compilePointer", u0::compile_pointer as Fun),
        ("jsonpointer.js::get", u0::get_fn as Fun),
        ("jsonpointer.js::set", u0::set_fn as Fun),
        ("jsonpointer.js::compile", u0::compile as Fun),
    ];
    run(&path, &fns, init_all);
}
