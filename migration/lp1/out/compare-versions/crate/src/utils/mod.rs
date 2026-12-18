//! Functions of the original file `lib/esm/utils.js`.
//!
//! * `validateAndParse`: dynamic
//! * `isWildcard`: typed (Rust name `is_wildcard`)
//! * `tryParse`: dynamic
//! * `forceType`: typed (Rust name `force_type`)
//! * `compareStrings`: dynamic
//! * `compareSegments`: dynamic

/// Original JS `validateAndParse` (file `lib/esm/utils.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::validate_and_parse as validate_and_parse_dyn;
mod is_wildcard;
/// Original JS `tryParse` (file `lib/esm/utils.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::try_parse as try_parse_dyn;
pub use is_wildcard::is_wildcard;
mod force_type;
/// Original JS `compareSegments` (file `lib/esm/utils.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::compare_segments as compare_segments_dyn;
/// Original JS `compareStrings` (file `lib/esm/utils.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::compare_strings as compare_strings_dyn;
pub use force_type::force_type;
