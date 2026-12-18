//! Functions of the original file `index.js`.
//!
//! * `hasKey`: dynamic
//! * `isNumber`: typed (Rust name `is_number`)
//! * `isConstructorOrProto`: dynamic
//! * `module.exports`: none

/// Original JS `hasKey` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::has_key as has_key_dyn;
mod is_number;
/// Original JS `isConstructorOrProto` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_constructor_or_proto as is_constructor_or_proto_dyn;
pub use is_number::is_number;
// `module.exports`: not migrated (typed: method concat; translator: refuted; translator replay refuted (1 of 943 differ))
