use fast_diff_rs::dynamic::*;
use jsrt::harness::{run, Fun};

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("diff.js::diff_main", u0::diff_main as Fun),
        ("diff.js::diff_compute_", u0::diff_compute as Fun),
        ("diff.js::diff_bisect_", u0::diff_bisect as Fun),
        ("diff.js::diff_bisectSplit_", u0::diff_bisect_split as Fun),
        ("diff.js::diff_commonPrefix", u0::diff_common_prefix as Fun),
        (
            "diff.js::diff_commonOverlap_",
            u0::diff_common_overlap as Fun,
        ),
        ("diff.js::diff_commonSuffix", u0::diff_common_suffix as Fun),
        ("diff.js::diff_halfMatch_", u0::diff_half_match as Fun),
        (
            "diff.js::diff_cleanupSemantic",
            u0::diff_cleanup_semantic as Fun,
        ),
        (
            "diff.js::diff_cleanupSemanticLossless",
            u0::diff_cleanup_semantic_lossless as Fun,
        ),
        ("diff.js::diff_cleanupMerge", u0::diff_cleanup_merge as Fun),
        (
            "diff.js::is_surrogate_pair_start",
            u0::is_surrogate_pair_start as Fun,
        ),
        (
            "diff.js::is_surrogate_pair_end",
            u0::is_surrogate_pair_end as Fun,
        ),
        (
            "diff.js::starts_with_pair_end",
            u0::starts_with_pair_end as Fun,
        ),
        (
            "diff.js::ends_with_pair_start",
            u0::ends_with_pair_start as Fun,
        ),
        (
            "diff.js::remove_empty_tuples",
            u0::remove_empty_tuples as Fun,
        ),
        ("diff.js::make_edit_splice", u0::make_edit_splice as Fun),
        (
            "diff.js::find_cursor_edit_diff",
            u0::find_cursor_edit_diff as Fun,
        ),
        ("diff.js::diff", u0::diff as Fun),
    ];
    run(&path, &fns, init_all);
}
