//! Functions of the original file `dist/index.js`.
//!
//! * `isTypeValid`: typed (Rust name `is_type_valid`)
//! * `isTokenValid`: typed (Rust name `is_token_valid`)
//! * `isTokenCode`: typed (Rust name `is_token_code`)
//! * `parameterValue`: typed (Rust name `parameter_value`)
//! * `format`: dynamic
//! * `parse`: dynamic
//! * `parseParameters`: dynamic
//! * `unescapeQuotedPairs`: typed (Rust name `unescape_quoted_pairs`)

mod is_type_valid;
pub use is_type_valid::is_type_valid;
mod is_token_valid;
pub use is_token_valid::is_token_valid;
mod is_token_code;
pub use is_token_code::is_token_code;
mod parameter_value;
/// Original JS `format` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::format as format_dyn;
/// Original JS `parse` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parse as parse_dyn;
/// Original JS `parseParameters` (file `dist/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::parse_parameters as parse_parameters_dyn;
pub use parameter_value::parameter_value;
mod unescape_quoted_pairs;
pub use unescape_quoted_pairs::unescape_quoted_pairs;
