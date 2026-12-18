//! Functions of the original file `lib/esm/validate.js`.
//!
//! * `validate`: dynamic
//! * `validateStrict`: typed (Rust name `validate_strict`)

/// Original JS `validate` (file `lib/esm/validate.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::validate as validate_dyn;
mod validate_strict;
pub use validate_strict::validate_strict;
