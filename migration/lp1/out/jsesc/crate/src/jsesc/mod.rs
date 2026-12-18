//! Functions of the original file `jsesc.js`.
//!
//! * `forOwn`: dynamic
//! * `extend`: dynamic
//! * `forEach`: dynamic
//! * `fourHexEscape`: typed (Rust name `four_hex_escape`)
//! * `hexadecimal`: dynamic
//! * `isBuffer`: dynamic
//! * `isObject`: dynamic
//! * `isString`: typed (Rust name `is_string`)
//! * `isNumber`: typed (Rust name `is_number`)
//! * `isBigInt`: dynamic
//! * `isFunction`: dynamic
//! * `isMap`: dynamic
//! * `isSet`: dynamic
//! * `jsesc`: dynamic

/// Original JS `extend` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::extend as extend_dyn;
/// Original JS `forEach` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::for_each as for_each_dyn;
/// Original JS `forOwn` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::for_own as for_own_dyn;
mod four_hex_escape;
/// Original JS `hexadecimal` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::hexadecimal as hexadecimal_dyn;
/// Original JS `isBuffer` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_buffer as is_buffer_dyn;
/// Original JS `isObject` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_object as is_object_dyn;
pub use four_hex_escape::four_hex_escape;
mod is_string;
pub use is_string::is_string;
mod is_number;
/// Original JS `isBigInt` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_big_int as is_big_int_dyn;
/// Original JS `isFunction` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_function as is_function_dyn;
/// Original JS `isMap` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_map as is_map_dyn;
/// Original JS `isSet` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_set as is_set_dyn;
/// Original JS `jsesc` (file `jsesc.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): js.opts_combo, e.g. input `{"v":289165.4116101563,"o":{"es6":false,"lowercaseHex":true,"escapeEverything":t`.
pub use crate::dynamic::u0::jsesc as jsesc_dyn;
pub use is_number::is_number;
