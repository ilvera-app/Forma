use jsrt::harness::{run, Fun};
use suncalc_rs::dynamic::*;

fn init_all() {
    jsrt::reset_random();
    let _ = u0::init();
}

fn main() {
    let path = std::env::args().nth(1).expect("cases file");
    let fns: Vec<(&str, Fun)> = vec![
        ("index.js::fromJulian", u0::from_julian as Fun),
        ("index.js::toDays", u0::to_days as Fun),
        ("index.js::deltaT", u0::delta_t as Fun),
        ("index.js::toDaysTT", u0::to_days_tt as Fun),
        ("index.js::azimuth", u0::azimuth as Fun),
        ("index.js::altitude", u0::altitude as Fun),
        ("index.js::siderealTime", u0::sidereal_time as Fun),
        ("index.js::astroRefraction", u0::astro_refraction as Fun),
        ("index.js::sunCoords", u0::sun_coords as Fun),
        ("index.js::getPosition", u0::get_position as Fun),
        ("index.js::observerAngle", u0::observer_angle as Fun),
        ("index.js::wrapPi", u0::wrap_pi as Fun),
        ("index.js::solarTransit", u0::solar_transit as Fun),
        ("index.js::getSetJ", u0::get_set_j as Fun),
        ("index.js::civilMidnight", u0::civil_midnight as Fun),
        ("index.js::solarDayTransit", u0::solar_day_transit as Fun),
        ("index.js::getTimes", u0::get_times as Fun),
        ("index.js::nutationObliquity", u0::nutation_obliquity as Fun),
        ("index.js::moonCoords", u0::moon_coords as Fun),
        ("index.js::getMoonPosition", u0::get_moon_position as Fun),
        (
            "index.js::getMoonIllumination",
            u0::get_moon_illumination as Fun,
        ),
        ("index.js::hoursLater", u0::hours_later as Fun),
        ("index.js::moonHeight", u0::moon_height as Fun),
        ("index.js::refineMoonCross", u0::refine_moon_cross as Fun),
        ("index.js::moonHourAngle", u0::moon_hour_angle as Fun),
        ("index.js::moonTransit", u0::moon_transit as Fun),
        ("index.js::getMoonTimes", u0::get_moon_times as Fun),
        ("index.js::addTime", u0::add_time as Fun),
    ];
    run(&path, &fns, init_all);
}
