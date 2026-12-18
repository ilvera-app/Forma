use jsrt::harness::{run, Fun};
use word_wrap_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("index.js::trimEnd", u0::trim_end as Fun),
        ("index.js::trimTabAndSpaces", u0::trim_tab_and_spaces as Fun),
        ("index.js::identity", u0::identity as Fun),
        ("index.js::module.exports", u0::module_exports as Fun),
    ];
    run(&path, &fns, init_all);
}
