//! Functions of the original file `dist/index.js`.
//!
//! * `isTypeValid`: typed (Rust name `is_type_valid`)
//! * `isTokenValid`: dynamic
//! * `isTokenCode`: typed (Rust name `is_token_code`)
//! * `parameterValue`: dynamic
//! * `format`: dynamic
//! * `parse`: dynamic
//! * `parseParameters`: dynamic
//! * `unescapeQuotedPairs`: typed (Rust name `unescape_quoted_pairs`)

mod is_type_valid;
/// Original JS `isTokenValid` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_token_valid as is_token_valid_dyn;
pub use is_type_valid::is_type_valid;
mod is_token_code;
/// Original JS `format` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::format as format_dyn;
/// Original JS `parameterValue` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parameter_value as parameter_value_dyn;
/// Original JS `parse` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parse as parse_dyn;
/// Original JS `parseParameters` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parse_parameters as parse_parameters_dyn;
pub use is_token_code::is_token_code;
mod unescape_quoted_pairs;
pub use unescape_quoted_pairs::unescape_quoted_pairs;
