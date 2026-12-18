use jsesc_rs::dynamic::*;
use jsrt::harness::{run, Fun};

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("jsesc.js::forOwn", u0::for_own as Fun),
        ("jsesc.js::extend", u0::extend as Fun),
        ("jsesc.js::forEach", u0::for_each as Fun),
        ("jsesc.js::fourHexEscape", u0::four_hex_escape as Fun),
        ("jsesc.js::hexadecimal", u0::hexadecimal as Fun),
        ("jsesc.js::isBuffer", u0::is_buffer as Fun),
        ("jsesc.js::isObject", u0::is_object as Fun),
        ("jsesc.js::isString", u0::is_string as Fun),
        ("jsesc.js::isNumber", u0::is_number as Fun),
        ("jsesc.js::isBigInt", u0::is_big_int as Fun),
        ("jsesc.js::isFunction", u0::is_function as Fun),
        ("jsesc.js::isMap", u0::is_map as Fun),
        ("jsesc.js::isSet", u0::is_set as Fun),
        ("jsesc.js::jsesc", u0::jsesc as Fun),
    ];
    run(&path, &fns, init_all);
}
