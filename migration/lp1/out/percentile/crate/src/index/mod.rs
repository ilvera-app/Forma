//! Functions of the original file `lib/index.js`.
//!
//! * `lessThanZeroError`: typed (Rust name `less_than_zero_error`)
//! * `greaterThanHundredError`: typed (Rust name `greater_than_hundred_error`)
//! * `nanError`: typed (Rust name `nan_error`)
//! * `validateInput`: dynamic
//! * `getPsValue`: typed (Rust name `get_ps_value`)
//! * `percentile`: dynamic

mod less_than_zero_error;
pub use less_than_zero_error::less_than_zero_error;
mod greater_than_hundred_error;
pub use greater_than_hundred_error::greater_than_hundred_error;
mod nan_error;
/// Original JS `validateInput` (file `lib/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::validate_input as validate_input_dyn;
pub use nan_error::nan_error;
mod get_ps_value;
/// Original JS `percentile` (file `lib/index.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): pc.empty, e.g. input `percentile(50,[])`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): pc.null_p, e.g. input `null on [3,1,2]`.
pub use crate::dynamic::u0::percentile as percentile_dyn;
pub use get_ps_value::get_ps_value;
