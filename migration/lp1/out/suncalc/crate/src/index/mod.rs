//! Functions of the original file `index.js`.
//!
//! * `fromJulian`: dynamic
//! * `toDays`: dynamic
//! * `deltaT`: typed (Rust name `delta_t`)
//! * `toDaysTT`: typed (Rust name `to_days_tt`)
//! * `azimuth`: typed (Rust name `azimuth`)
//! * `altitude`: typed (Rust name `altitude`)
//! * `siderealTime`: typed (Rust name `sidereal_time`)
//! * `astroRefraction`: typed (Rust name `astro_refraction`)
//! * `sunCoords`: dynamic
//! * `getPosition`: dynamic
//! * `addTime`: dynamic
//! * `observerAngle`: typed (Rust name `observer_angle`)
//! * `wrapPi`: typed (Rust name `wrap_pi`)
//! * `solarTransit`: typed (Rust name `solar_transit`)
//! * `getSetJ`: dynamic
//! * `civilMidnight`: dynamic
//! * `solarDayTransit`: dynamic
//! * `getTimes`: dynamic
//! * `nutationObliquity`: dynamic
//! * `moonCoords`: dynamic
//! * `getMoonPosition`: dynamic
//! * `getMoonIllumination`: dynamic
//! * `hoursLater`: none
//! * `moonHeight`: none
//! * `refineMoonCross`: typed (Rust name `refine_moon_cross`)
//! * `moonHourAngle`: none
//! * `moonTransit`: dynamic
//! * `getMoonTimes`: dynamic

/// Original JS `fromJulian` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::from_julian as from_julian_dyn;
/// Original JS `toDays` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::to_days as to_days_dyn;
mod delta_t;
pub use delta_t::delta_t;
mod to_days_tt;
pub use to_days_tt::to_days_tt;
mod azimuth;
pub use azimuth::azimuth;
mod altitude;
pub use altitude::altitude;
mod sidereal_time;
pub use sidereal_time::sidereal_time;
mod astro_refraction;
/// Original JS `addTime` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::add_time as add_time_dyn;
/// Original JS `getPosition` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::get_position as get_position_dyn;
/// Original JS `sunCoords` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::sun_coords as sun_coords_dyn;
pub use astro_refraction::astro_refraction;
mod observer_angle;
pub use observer_angle::observer_angle;
mod wrap_pi;
pub use wrap_pi::wrap_pi;
mod solar_transit;
/// Original JS `civilMidnight` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::civil_midnight as civil_midnight_dyn;
/// Original JS `getMoonIllumination` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::get_moon_illumination as get_moon_illumination_dyn;
/// Original JS `getMoonPosition` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::get_moon_position as get_moon_position_dyn;
/// Original JS `getSetJ` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::get_set_j as get_set_j_dyn;
/// Original JS `getTimes` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): sc.polar, e.g. input `{"d":"2020-11-24T12:42:54.543Z","lat":-68.38760616257787,"lng":-70.8699331898242`.
pub use crate::dynamic::u0::get_times as get_times_dyn;
/// Original JS `moonCoords` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::moon_coords as moon_coords_dyn;
/// Original JS `nutationObliquity` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::nutation_obliquity as nutation_obliquity_dyn;
/// Original JS `solarDayTransit` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::solar_day_transit as solar_day_transit_dyn;
pub use solar_transit::solar_transit;
// `hoursLater`: not migrated (translator: refuted; typed replay no-cases (0 of 0 differ); translator replay refuted (11 of 741 differ))
// `moonHeight`: not migrated (translator: policy skipped translator form; typed replay no-cases (0 of 0 differ))
mod refine_moon_cross;
pub use refine_moon_cross::refine_moon_cross;
// `moonHourAngle`: not migrated (translator: policy skipped translator form; typed replay no-cases (0 of 0 differ))
/// Original JS `getMoonTimes` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::get_moon_times as get_moon_times_dyn;
/// Original JS `moonTransit` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::moon_transit as moon_transit_dyn;
