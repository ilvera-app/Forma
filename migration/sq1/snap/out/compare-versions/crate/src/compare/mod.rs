//! Functions of the original file `lib/esm/compare.js`.
//!
//! * `compare`: dynamic
//! * `assertValidOperator`: typed (Rust name `assert_valid_operator`)

/// Original JS `compare` (file `lib/esm/compare.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::compare as compare_dyn;
mod assert_valid_operator;
pub use assert_valid_operator::assert_valid_operator;
