//! Functions of the original file `main.js`.
//!
//! * `encode`: dynamic
//! * `encode_int`: typed (Rust name `encode_int`)
//! * `decode_bbox`: typed (Rust name `decode_bbox`)
//! * `decode_bbox_int`: typed (Rust name `decode_bbox_int`)
//! * `get_bit`: typed (Rust name `get_bit`)
//! * `decode`: typed (Rust name `decode`)
//! * `decode_int`: typed (Rust name `decode_int`)
//! * `neighbor`: none
//! * `neighbor_int`: typed (Rust name `neighbor_int`)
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
pub use encode_int::encode_int;
mod decode_bbox;
pub use decode_bbox::decode_bbox;
mod decode_bbox_int;
pub use decode_bbox_int::decode_bbox_int;
mod get_bit;
pub use get_bit::get_bit;
mod decode;
pub use decode::decode;
mod decode_int;
pub use decode_int::decode_int;
// `neighbor`: not migrated (typed: type not determined; translator: refuted; translator replay refuted (1 of 834 differ))
mod neighbor_int;
/// Original JS `bboxes` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::bboxes as bboxes_dyn;
/// Original JS `bboxes_int` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::bboxes_int as bboxes_int_dyn;
/// Original JS `neighbors` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): gh.pole_neighbors, e.g. input `hash czbzu (lat 89.99)`.
pub use crate::dynamic::u0::neighbors as neighbors_dyn;
/// Original JS `neighbors_int` (file `main.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::neighbors_int as neighbors_int_dyn;
pub use neighbor_int::neighbor_int;
mod ensure_valid_lon;
pub use ensure_valid_lon::ensure_valid_lon;
mod ensure_valid_lat;
pub use ensure_valid_lat::ensure_valid_lat;
