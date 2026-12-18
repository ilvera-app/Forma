//! Functions of the original file `index.js`.
//!
//! * `fromJulian`: typed (Rust name `from_julian`)
//! * `toDays`: typed (Rust name `to_days`)
//! * `deltaT`: typed (Rust name `delta_t`)
//! * `toDaysTT`: typed (Rust name `to_days_tt`)
//! * `azimuth`: typed (Rust name `azimuth`)
//! * `altitude`: typed (Rust name `altitude`)
//! * `siderealTime`: typed (Rust name `sidereal_time`)
//! * `astroRefraction`: typed (Rust name `astro_refraction`)
//! * `sunCoords`: typed (Rust name `sun_coords`)
//! * `getPosition`: typed (Rust name `get_position`)
//! * `addTime`: dynamic
//! * `observerAngle`: typed (Rust name `observer_angle`)
//! * `wrapPi`: typed (Rust name `wrap_pi`)
//! * `solarTransit`: typed (Rust name `solar_transit`)
//! * `getSetJ`: typed (Rust name `get_set_j`)
//! * `civilMidnight`: typed (Rust name `civil_midnight`)
//! * `solarDayTransit`: dynamic
//! * `getTimes`: dynamic
//! * `nutationObliquity`: typed (Rust name `nutation_obliquity`)
//! * `moonCoords`: typed (Rust name `moon_coords`)
//! * `getMoonPosition`: typed (Rust name `get_moon_position`)
//! * `getMoonIllumination`: typed (Rust name `get_moon_illumination`)
//! * `hoursLater`: typed (Rust name `hours_later`)
//! * `moonHeight`: typed (Rust name `moon_height`)
//! * `refineMoonCross`: typed (Rust name `refine_moon_cross`)
//! * `moonHourAngle`: typed (Rust name `moon_hour_angle`)
//! * `moonTransit`: dynamic
//! * `getMoonTimes`: dynamic

mod from_julian;
pub use from_julian::from_julian;
mod to_days;
pub use to_days::to_days;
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
pub use astro_refraction::astro_refraction;
mod sun_coords;
pub use sun_coords::sun_coords;
mod get_position;
/// Original JS `addTime` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::add_time as add_time_dyn;
pub use get_position::get_position;
mod observer_angle;
pub use observer_angle::observer_angle;
mod wrap_pi;
pub use wrap_pi::wrap_pi;
mod solar_transit;
pub use solar_transit::solar_transit;
mod get_set_j;
pub use get_set_j::get_set_j;
mod civil_midnight;
/// Original JS `getTimes` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
///
/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): sc.polar, e.g. input `{"d":"2020-11-24T12:42:54.543Z","lat":-68.38760616257787,"lng":-70.8699331898242`.
pub use crate::dynamic::u0::get_times as get_times_dyn;
/// Original JS `solarDayTransit` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::solar_day_transit as solar_day_transit_dyn;
pub use civil_midnight::civil_midnight;
mod nutation_obliquity;
pub use nutation_obliquity::nutation_obliquity;
mod moon_coords;
pub use moon_coords::moon_coords;
mod get_moon_position;
pub use get_moon_position::get_moon_position;
mod get_moon_illumination;
pub use get_moon_illumination::get_moon_illumination;
mod hours_later;
pub use hours_later::hours_later;
mod moon_height;
pub use moon_height::moon_height;
mod refine_moon_cross;
pub use refine_moon_cross::refine_moon_cross;
mod moon_hour_angle;
/// Original JS `getMoonTimes` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::get_moon_times as get_moon_times_dyn;
/// Original JS `moonTransit` (file `index.js`). Dynamic form: arguments and result are `jsrt::Value`.
pub use crate::dynamic::u0::moon_transit as moon_transit_dyn;
pub use moon_hour_angle::moon_hour_angle;
