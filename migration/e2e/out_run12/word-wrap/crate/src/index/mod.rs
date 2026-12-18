//! Functions of the original file `index.js`.
//!
//! * `trimEnd`: typed (Rust name `trim_end`)
//! * `trimTabAndSpaces`: typed (Rust name `trim_tab_and_spaces`)
//! * `identity`: typed (Rust name `identity`)
//! * `module.exports`: dynamic

mod trim_end;
pub use trim_end::trim_end;
mod trim_tab_and_spaces;
pub use trim_tab_and_spaces::trim_tab_and_spaces;
mod identity;
/// Original JS `module.exports` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::module_exports as module_exports_dyn;
pub use identity::identity;
