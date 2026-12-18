use jsrt::harness::{run, Fun};
use percentile_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        (
            "lib/index.js::lessThanZeroError",
            u0::less_than_zero_error as Fun,
        ),
        (
            "lib/index.js::greaterThanHundredError",
            u0::greater_than_hundred_error as Fun,
        ),
        ("lib/index.js::nanError", u0::nan_error as Fun),
        ("lib/index.js::validateInput", u0::validate_input as Fun),
        ("lib/index.js::getPsValue", u0::get_ps_value as Fun),
        ("lib/index.js::percentile", u0::percentile as Fun),
    ];
    run(&path, &fns, init_all);
}
