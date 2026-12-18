//! Functions of the original file `index.js`.
//!
//! * `decode`: typed (Rust name `decode`)
//! * `encode`: typed (Rust name `encode`)
//! * `querystring`: none
//! * `querystringify`: dynamic

mod decode;
pub use decode::decode;
mod encode;
pub use encode::encode;
// `querystring`: not migrated (typed: regex method exec (flags unknown); translator: refuted; translator replay refuted (3 of 474 differ))
/// Original JS `querystringify` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::querystringify as querystringify_dyn;
