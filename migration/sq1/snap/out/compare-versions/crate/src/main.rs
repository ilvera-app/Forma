use compare_versions_rs::dynamic::*;
use jsrt::harness::{run, Fun};

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        (
            "lib/esm/utils.js::validateAndParse",
            u0::validate_and_parse as Fun,
        ),
        ("lib/esm/utils.js::isWildcard", u0::is_wildcard as Fun),
        ("lib/esm/utils.js::tryParse", u0::try_parse as Fun),
        ("lib/esm/utils.js::forceType", u0::force_type as Fun),
        (
            "lib/esm/utils.js::compareStrings",
            u0::compare_strings as Fun,
        ),
        (
            "lib/esm/utils.js::compareSegments",
            u0::compare_segments as Fun,
        ),
        ("lib/esm/compare.js::compare", u0::compare as Fun),
        (
            "lib/esm/compare.js::assertValidOperator",
            u0::assert_valid_operator as Fun,
        ),
        ("lib/esm/validate.js::validate", u0::validate as Fun),
        (
            "lib/esm/validate.js::validateStrict",
            u0::validate_strict as Fun,
        ),
        ("lib/esm/satisfies.js::satisfies", u0::satisfies as Fun),
    ];
    run(&path, &fns, init_all);
}
