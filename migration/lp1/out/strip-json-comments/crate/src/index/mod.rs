//! Functions of the original file `index.js`.
//!
//! * `stripWithoutWhitespace`: typed (Rust name `strip_without_whitespace`)
//! * `stripWithWhitespace`: dynamic
//! * `isEscaped`: dynamic
//! * `stripJsonComments`: dynamic

mod strip_without_whitespace;
/// Original JS `isEscaped` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::is_escaped as is_escaped_dyn;
/// Original JS `stripJsonComments` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::strip_json_comments as strip_json_comments_dyn;
/// Original JS `stripWithWhitespace` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::strip_with_whitespace as strip_with_whitespace_dyn;
pub use strip_without_whitespace::strip_without_whitespace;
