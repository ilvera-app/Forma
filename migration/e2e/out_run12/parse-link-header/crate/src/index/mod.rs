//! Functions of the original file `index.js`.
//!
//! * `hasRel`: dynamic
//! * `intoRels`: none
//! * `createObjects`: dynamic
//! * `parseLink`: none
//! * `checkHeader`: typed (Rust name `check_header`)
//! * `module.exports`: none

/// Original JS `hasRel` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::has_rel as has_rel_dyn;
// `intoRels`: not migrated (typed: assignment to a member; translator: calls a dependency package (xtend))
/// Original JS `createObjects` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::create_objects as create_objects_dyn;
// `parseLink`: not migrated (typed: index of Option<Vec<Option<str>>>; translator: calls a dependency package (url.parse))
mod check_header;
pub use check_header::check_header;
// `module.exports`: not migrated (typed: index of Option<Vec<Option<str>>>; translator: calls parseLink, which cannot be printed (calls a dependency package (url.parse)))
