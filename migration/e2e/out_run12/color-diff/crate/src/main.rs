use color_diff_rs::dynamic::*;
use jsrt::harness::{run, Fun};

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("lib/diff.js::ciede2000", u0::ciede2000 as Fun),
        ("lib/diff.js::degrees", u0::degrees as Fun),
        ("lib/diff.js::radians", u0::radians as Fun),
        ("lib/diff.js::hpF", u0::hp_f as Fun),
        ("lib/diff.js::dhpF", u0::dhp_f as Fun),
        ("lib/diff.js::aHpF", u0::a_hp_f as Fun),
        ("lib/convert.js::rgbaToLab", u0::rgba_to_lab as Fun),
        ("lib/convert.js::rgbToXyz", u0::rgb_to_xyz as Fun),
        ("lib/convert.js::xyzToLab", u0::xyz_to_lab as Fun),
        ("lib/convert.js::normalize", u0::normalize as Fun),
    ];
    run(&path, &fns, init_all);
}
