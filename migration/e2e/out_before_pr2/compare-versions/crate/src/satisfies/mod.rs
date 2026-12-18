//! Functions of the original file `lib/esm/satisfies.js`.
//!
//! * `satisfies`: dynamic

/// Original JS `satisfies` (file `lib/esm/satisfies.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): cv.sat_self, e.g. input `"2.7.8"`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): cv.oracle_sat, e.g. input `["2.1.0","*"]`.
pub use crate::dynamic::u0::satisfies as satisfies_dyn;
