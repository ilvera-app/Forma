//! Functions of the original file `lib/convert.js`.
//!
//! * `rgbaToLab`: none
//! * `rgbToXyz`: none
//! * `xyzToLab`: typed (Rust name `xyz_to_lab`)
//! * `normalize`: typed (Rust name `normalize`)

// `rgbaToLab`: not migrated (typed: type clash OptIn<?> vs num; translator: refuted; translator replay refuted (1 of 731 differ))
// `rgbToXyz`: not migrated (typed: TYPED-MISMATCH; translator: refuted; translator replay refuted (2 of 555 differ))
mod xyz_to_lab;
pub use xyz_to_lab::xyz_to_lab;
mod normalize;
pub use normalize::normalize;
