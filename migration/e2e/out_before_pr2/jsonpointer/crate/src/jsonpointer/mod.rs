//! Functions of the original file `jsonpointer.js`.
//!
//! * `escapeReplacer`: typed (Rust name `escape_replacer`)
//! * `untilde`: typed (Rust name `untilde`)
//! * `setter`: dynamic
//! * `compilePointer`: dynamic
//! * `get`: dynamic
//! * `set`: dynamic
//! * `compile`: dynamic

mod escape_replacer;
pub use escape_replacer::escape_replacer;
mod untilde;
/// Original JS `compile` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::compile as compile_dyn;
/// Original JS `compilePointer` (file `jsonpointer.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::compile_pointer as compile_pointer_dyn;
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
pub use untilde::untilde;
