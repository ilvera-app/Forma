use jsrt::harness::{run, Fun};
use strip_json_comments_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        (
            "index.js::stripWithoutWhitespace",
            u0::strip_without_whitespace as Fun,
        ),
        (
            "index.js::stripWithWhitespace",
            u0::strip_with_whitespace as Fun,
        ),
        ("index.js::isEscaped", u0::is_escaped as Fun),
        (
            "index.js::stripJsonComments",
            u0::strip_json_comments as Fun,
        ),
    ];
    run(&path, &fns, init_all);
}
