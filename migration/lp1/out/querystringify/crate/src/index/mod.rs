//! Functions of the original file `index.js`.
//!
//! * `decode`: dynamic
//! * `encode`: dynamic
//! * `querystring`: none
//! * `querystringify`: dynamic

/// Original JS `decode` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::decode as decode_dyn;
/// Original JS `encode` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::encode as encode_dyn;
// `querystring`: not migrated (typed: regex method exec (flags unknown); translator: refuted; translator replay refuted (3 of 474 differ))
/// Original JS `querystringify` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::querystringify as querystringify_dyn;
