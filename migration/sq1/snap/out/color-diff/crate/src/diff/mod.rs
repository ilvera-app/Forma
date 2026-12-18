//! Functions of the original file `lib/diff.js`.
//!
//! * `ciede2000`: dynamic
//! * `degrees`: typed (Rust name `degrees`)
//! * `radians`: typed (Rust name `radians`)
//! * `hpF`: typed (Rust name `hp_f`)
//! * `dhpF`: typed (Rust name `dhp_f`)
//! * `aHpF`: typed (Rust name `a_hp_f`)

/// Original JS `ciede2000` (file `lib/diff.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::ciede2000 as ciede2000_dyn;
mod degrees;
pub use degrees::degrees;
mod radians;
pub use radians::radians;
mod hp_f;
pub use hp_f::hp_f;
mod dhp_f;
pub use dhp_f::dhp_f;
mod a_hp_f;
pub use a_hp_f::a_hp_f;
