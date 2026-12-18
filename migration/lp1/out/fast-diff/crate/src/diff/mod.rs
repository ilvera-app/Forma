//! Functions of the original file `diff.js`.
//!
//! * `diff_main`: dynamic
//! * `diff_compute_`: dynamic
//! * `diff_bisect_`: dynamic
//! * `diff_bisectSplit_`: dynamic
//! * `diff_commonPrefix`: typed (Rust name `diff_common_prefix`)
//! * `diff_commonOverlap_`: dynamic
//! * `diff_commonSuffix`: typed (Rust name `diff_common_suffix`)
//! * `diff_halfMatch_`: dynamic
//! * `diff_cleanupSemantic`: dynamic
//! * `diff_cleanupSemanticLossless`: dynamic
//! * `diff_cleanupMerge`: dynamic
//! * `is_surrogate_pair_start`: typed (Rust name `is_surrogate_pair_start`)
//! * `is_surrogate_pair_end`: typed (Rust name `is_surrogate_pair_end`)
//! * `starts_with_pair_end`: typed (Rust name `starts_with_pair_end`)
//! * `ends_with_pair_start`: typed (Rust name `ends_with_pair_start`)
//! * `remove_empty_tuples`: dynamic
//! * `make_edit_splice`: dynamic
//! * `find_cursor_edit_diff`: dynamic
//! * `diff`: dynamic

/// Original JS `diff_bisect_` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_bisect as diff_bisect_dyn;
/// Original JS `diff_bisectSplit_` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_bisect_split as diff_bisect_split_dyn;
/// Original JS `diff_compute_` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_compute as diff_compute_dyn;
/// Original JS `diff_main` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_main as diff_main_dyn;
mod diff_common_prefix;
/// Original JS `diff_commonOverlap_` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_common_overlap as diff_common_overlap_dyn;
pub use diff_common_prefix::diff_common_prefix;
mod diff_common_suffix;
/// Original JS `diff_cleanupMerge` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_cleanup_merge as diff_cleanup_merge_dyn;
/// Original JS `diff_cleanupSemantic` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_cleanup_semantic as diff_cleanup_semantic_dyn;
/// Original JS `diff_cleanupSemanticLossless` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_cleanup_semantic_lossless as diff_cleanup_semantic_lossless_dyn;
/// Original JS `diff_halfMatch_` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::diff_half_match as diff_half_match_dyn;
pub use diff_common_suffix::diff_common_suffix;
mod is_surrogate_pair_start;
pub use is_surrogate_pair_start::is_surrogate_pair_start;
mod is_surrogate_pair_end;
pub use is_surrogate_pair_end::is_surrogate_pair_end;
mod starts_with_pair_end;
pub use starts_with_pair_end::starts_with_pair_end;
mod ends_with_pair_start;
/// Original JS `diff` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): fd.reconstruct, e.g. input `["b😀 😀c\ude00b\ud83d","\nca\n\n\ud83db \ud83d"]`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): fd.normalform, e.g. input `["😀\nb\ude00\ud83dé\ud83da","\ud83d \ude00\n\nc"]`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): fd.cursor, e.g. input `["\ud83dé\ude00\nc\ude00\n😀","😀😀  ",6]`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): fd.prefix, e.g. input `["ab","acbcab"]`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): fd.lone_nocrash, e.g. input `["\ude00😀\ud83d\ud83dé\ud83d","😀\ud83d"]`.
pub use crate::dynamic::u0::diff as diff_dyn;
/// Original JS `find_cursor_edit_diff` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::find_cursor_edit_diff as find_cursor_edit_diff_dyn;
/// Original JS `make_edit_splice` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::make_edit_splice as make_edit_splice_dyn;
/// Original JS `remove_empty_tuples` (file `diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::remove_empty_tuples as remove_empty_tuples_dyn;
pub use ends_with_pair_start::ends_with_pair_start;
