//! Functions of the original file `index.js`.
//!
//! * `stripWithoutWhitespace`: typed (Rust name `strip_without_whitespace`)
//! * `stripWithWhitespace`: typed (Rust name `strip_with_whitespace`)
//! * `isEscaped`: typed (Rust name `is_escaped`)
//! * `stripJsonComments`: dynamic

mod strip_without_whitespace;
pub use strip_without_whitespace::strip_without_whitespace;
mod strip_with_whitespace;
pub use strip_with_whitespace::strip_with_whitespace;
mod is_escaped;
/// Original JS `stripJsonComments` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::strip_json_comments as strip_json_comments_dyn;
pub use is_escaped::is_escaped;
