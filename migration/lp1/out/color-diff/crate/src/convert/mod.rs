//! Functions of the original file `lib/convert.js`.
//!
//! * `rgbaToLab`: none
//! * `rgbToXyz`: none
//! * `xyzToLab`: dynamic
//! * `normalize`: dynamic

// `rgbaToLab`: not migrated (typed: binary in; translator: refuted; translator replay refuted (1 of 731 differ))
// `rgbToXyz`: not migrated (typed: TYPED-MISMATCH; translator: refuted; translator replay refuted (2 of 555 differ))
/// Original JS `normalize` (file `lib/convert.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::normalize as normalize_dyn;
/// Original JS `xyzToLab` (file `lib/convert.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::xyz_to_lab as xyz_to_lab_dyn;
