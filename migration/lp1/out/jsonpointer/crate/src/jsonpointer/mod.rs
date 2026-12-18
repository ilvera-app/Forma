//! Functions of the original file `jsonpointer.js`.
//!
//! * `escapeReplacer`: dynamic
//! * `untilde`: dynamic
//! * `setter`: dynamic
//! * `compilePointer`: dynamic
//! * `get`: dynamic
//! * `set`: dynamic
//! * `compile`: dynamic

/// Original JS `compile` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::compile as compile_dyn;
/// Original JS `compilePointer` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::compile_pointer as compile_pointer_dyn;
/// Original JS `escapeReplacer` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::escape_replacer as escape_replacer_dyn;
/// Original JS `get` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): jp.nulldoc, e.g. input `get(null,"/a")`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): jp.proto, e.g. input `get({}, "/constructor")`.
pub use crate::dynamic::u0::get_fn as get_dyn;
/// Original JS `set` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::set_fn as set_dyn;
/// Original JS `setter` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::setter as setter_dyn;
/// Original JS `untilde` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::untilde as untilde_dyn;
