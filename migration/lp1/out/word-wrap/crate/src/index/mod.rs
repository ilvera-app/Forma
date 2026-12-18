//! Functions of the original file `index.js`.
//!
//! * `trimEnd`: typed (Rust name `trim_end`)
//! * `trimTabAndSpaces`: dynamic
//! * `identity`: typed (Rust name `identity`)
//! * `module.exports`: dynamic

mod trim_end;
/// Original JS `trimTabAndSpaces` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::trim_tab_and_spaces as trim_tab_and_spaces_dyn;
pub use trim_end::trim_end;
mod identity;
/// Original JS `module.exports` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::module_exports as module_exports_dyn;
pub use identity::identity;
