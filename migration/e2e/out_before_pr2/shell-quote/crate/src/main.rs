use jsrt::harness::{run, Fun};
use shell_quote_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
    let _ = u1::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("parse.js::matchAll", u0::match_all as Fun),
        ("parse.js::getVar", u0::get_var as Fun),
        (
            "parse.js::expandAnsiCEscape",
            u0::expand_ansi_cescape as Fun,
        ),
        ("parse.js::expandAnsiC", u0::expand_ansi_c as Fun),
        ("parse.js::closesAnsiC", u0::closes_ansi_c as Fun),
        ("parse.js::parseInternal", u0::parse_internal as Fun),
        ("parse.js::module.exports", u0::module_exports as Fun),
        ("quote.js::module.exports", u1::module_exports as Fun),
    ];
    run(&path, &fns, init_all);
}
