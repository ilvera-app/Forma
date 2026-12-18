//! Functions of the original file `dist/index.js`.
//!
//! * `format`: dynamic
//! * `parse`: dynamic
//! * `parsePos`: typed (Rust name `parse_pos`)
//! * `combineRanges`: dynamic

/// Original JS `format` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::format as format_dyn;
/// Original JS `parse` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parse as parse_dyn;
mod parse_pos;
/// Original JS `combineRanges` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::combine_ranges as combine_ranges_dyn;
pub use parse_pos::parse_pos;
