use jsrt::harness::{run, Fun};
use markdown_table_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        (
            "index.js::defaultStringLength",
            u0::default_string_length as Fun,
        ),
        ("index.js::markdownTable", u0::markdown_table as Fun),
        ("index.js::serialize", u0::serialize as Fun),
        ("index.js::toAlignment", u0::to_alignment as Fun),
    ];
    run(&path, &fns, init_all);
}
