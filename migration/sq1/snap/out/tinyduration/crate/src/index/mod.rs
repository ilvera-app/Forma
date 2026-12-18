//! Functions of the original file `dist/index.js`.
//!
//! * `r`: typed (Rust name `r`)
//! * `parseNum`: dynamic
//! * `parse`: dynamic
//! * `s`: dynamic
//! * `serialize`: dynamic

mod r;
/// Original JS `parse` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): td.roundtrip, e.g. input `{"years":0,"negative":true}`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): td.reject_invalid, e.g. input `P1Dxyz`.
pub use crate::dynamic::u0::parse as parse_dyn;
/// Original JS `parseNum` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parse_num as parse_num_dyn;
/// Original JS `s` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::s as s_dyn;
/// Original JS `serialize` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): td.roundtrip, e.g. input `{"years":0,"negative":true}`.
pub use crate::dynamic::u0::serialize as serialize_dyn;
pub use r::r;
