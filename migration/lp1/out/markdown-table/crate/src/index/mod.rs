//! Functions of the original file `index.js`.
//!
//! * `defaultStringLength`: typed (Rust name `default_string_length`)
//! * `markdownTable`: dynamic
//! * `serialize`: dynamic
//! * `toAlignment`: dynamic

mod default_string_length;
/// Original JS `markdownTable` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::markdown_table as markdown_table_dyn;
/// Original JS `serialize` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::serialize as serialize_dyn;
/// Original JS `toAlignment` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::to_alignment as to_alignment_dyn;
pub use default_string_length::default_string_length;
