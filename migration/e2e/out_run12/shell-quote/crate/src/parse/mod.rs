//! Functions of the original file `parse.js`.
//!
//! * `matchAll`: dynamic
//! * `getVar`: dynamic
//! * `expandAnsiCEscape`: dynamic
//! * `expandAnsiC`: dynamic
//! * `closesAnsiC`: none
//! * `parseInternal`: dynamic
//! * `module.exports`: dynamic

/// Original JS `expandAnsiC` (file `parse.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::expand_ansi_c as expand_ansi_c_dyn;
/// Original JS `expandAnsiCEscape` (file `parse.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::expand_ansi_cescape as expand_ansi_c_escape_dyn;
/// Original JS `getVar` (file `parse.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::get_var as get_var_dyn;
/// Original JS `matchAll` (file `parse.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::match_all as match_all_dyn;
// `closesAnsiC`: not migrated (typed: field assignment on a temporary; translator: refuted; translator replay refuted (14 of 727 differ))
/// Original JS `module.exports` (file `parse.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::module_exports as module_exports_dyn;
/// Original JS `parseInternal` (file `parse.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parse_internal as parse_internal_dyn;
