use jsrt::harness::{run, Fun};
use kind_of_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("index.js::ctorName", u0::ctor_name as Fun),
        ("index.js::isArray", u0::is_array as Fun),
        ("index.js::isError", u0::is_error as Fun),
        ("index.js::isDate", u0::is_date as Fun),
        ("index.js::isRegexp", u0::is_regexp as Fun),
        ("index.js::isGeneratorFn", u0::is_generator_fn as Fun),
        ("index.js::isGeneratorObj", u0::is_generator_obj as Fun),
        ("index.js::isArguments", u0::is_arguments as Fun),
        ("index.js::isBuffer", u0::is_buffer as Fun),
        ("index.js::module.exports", u0::module_exports as Fun),
    ];
    run(&path, &fns, init_all);
}
