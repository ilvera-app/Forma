//! Functions of the original file `dist/index.js`.
//!
//! * `format`: dynamic
//! * `parse`: typed (Rust name `parse`)
//! * `parsePos`: typed (Rust name `parse_pos`)
//! * `combineRanges`: dynamic

/// Original JS `format` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::format as format_dyn;
mod parse;
pub use parse::parse;
mod parse_pos;
/// Original JS `combineRanges` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::combine_ranges as combine_ranges_dyn;
pub use parse_pos::parse_pos;
