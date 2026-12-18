//! Functions of the original file `main.js`.
//!
//! * `encode`: dynamic
//! * `encode_int`: typed (Rust name `encode_int`)
//! * `decode_bbox`: dynamic
//! * `decode_bbox_int`: typed (Rust name `decode_bbox_int`)
//! * `get_bit`: typed (Rust name `get_bit`)
//! * `decode`: dynamic
//! * `decode_int`: dynamic
//! * `neighbor`: none
//! * `neighbor_int`: dynamic
//! * `neighbors`: dynamic
//! * `neighbors_int`: dynamic
//! * `bboxes`: dynamic
//! * `bboxes_int`: dynamic
//! * `ensure_valid_lon`: typed (Rust name `ensure_valid_lon`)
//! * `ensure_valid_lat`: typed (Rust name `ensure_valid_lat`)

/// Original JS `encode` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): gh.badinput, e.g. input `["100","0"]`.
pub use crate::dynamic::u0::encode as encode_dyn;
mod encode_int;
/// Original JS `decode_bbox` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::decode_bbox as decode_bbox_dyn;
pub use encode_int::encode_int;
mod decode_bbox_int;
pub use decode_bbox_int::decode_bbox_int;
mod get_bit;
/// Original JS `decode` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::decode as decode_dyn;
/// Original JS `decode_int` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::decode_int as decode_int_dyn;
pub use get_bit::get_bit;
// `neighbor`: not migrated (typed: .length on an undetermined type; translator: refuted; translator replay refuted (1 of 834 differ))
/// Original JS `bboxes` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::bboxes as bboxes_dyn;
/// Original JS `bboxes_int` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::bboxes_int as bboxes_int_dyn;
/// Original JS `neighbor_int` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::neighbor_int as neighbor_int_dyn;
/// Original JS `neighbors` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): gh.pole_neighbors, e.g. input `hash czbzu (lat 89.99)`.
pub use crate::dynamic::u0::neighbors as neighbors_dyn;
/// Original JS `neighbors_int` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::neighbors_int as neighbors_int_dyn;
mod ensure_valid_lon;
pub use ensure_valid_lon::ensure_valid_lon;
mod ensure_valid_lat;
pub use ensure_valid_lat::ensure_valid_lat;
