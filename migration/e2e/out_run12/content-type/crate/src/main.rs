use content_type_rs::dynamic::*;
use jsrt::harness::{run, Fun};

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("dist/index.js::isTypeValid", u0::is_type_valid as Fun),
        ("dist/index.js::isTokenValid", u0::is_token_valid as Fun),
        ("dist/index.js::isTokenCode", u0::is_token_code as Fun),
        ("dist/index.js::parameterValue", u0::parameter_value as Fun),
        ("dist/index.js::format", u0::format as Fun),
        ("dist/index.js::parse", u0::parse as Fun),
        (
            "dist/index.js::parseParameters",
            u0::parse_parameters as Fun,
        ),
        (
            "dist/index.js::unescapeQuotedPairs",
            u0::unescape_quoted_pairs as Fun,
        ),
    ];
    run(&path, &fns, init_all);
}
