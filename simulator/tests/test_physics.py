"""Check 1: our own atmosphere and aerodynamics formulas against RocketPy.

Our formulas are evaluated along the RocketPy trajectory and compared point
by point. Limit: 1 % deviation.
"""

import numpy as np
import pytest

from simulator import aerodynamics, atmosphere

LIMIT = 0.01


def _powered_and_coast_times(flight):
    # sample the way up, where the rocket moves fast enough for drag to matter
    return np.linspace(0.5, flight.apogee_time, 200)


def _max_deviation(ours, theirs):
    ours, theirs = np.asarray(ours), np.asarray(theirs)
    return float(np.max(np.abs(ours - theirs) / np.abs(theirs)))


@pytest.mark.parametrize(
    "ours, attribute",
    [
        (atmosphere.pressure, "pressure"),
        (atmosphere.density, "density"),
        (atmosphere.speed_of_sound, "speed_of_sound"),
    ],
)
def test_atmosphere_matches_rocketpy(flight, ours, attribute):
    t = _powered_and_coast_times(flight)
    heights = flight.z(t)  # above sea level
    expected = getattr(flight, attribute)(t)
    assert _max_deviation([ours(h) for h in heights], expected) < LIMIT


def test_temperature_matches_rocketpy(flight):
    t = _powered_and_coast_times(flight)
    heights = flight.z(t)
    expected = [flight.env.temperature(h) for h in heights]
    assert _max_deviation([atmosphere.temperature(h) for h in heights], expected) < LIMIT


def test_mach_and_dynamic_pressure_match_rocketpy(flight):
    t = _powered_and_coast_times(flight)
    speed = flight.free_stream_speed(t)
    heights = flight.z(t)
    mach = [aerodynamics.mach_number(v, atmosphere.speed_of_sound(h)) for v, h in zip(speed, heights)]
    q = [aerodynamics.dynamic_pressure(atmosphere.density(h), v) for v, h in zip(speed, heights)]
    assert _max_deviation(mach, flight.mach_number(t)) < LIMIT
    assert _max_deviation(q, flight.dynamic_pressure(t)) < LIMIT


def test_drag_matches_rocketpy(flight, params):
    t = _powered_and_coast_times(flight)
    burnout = flight.rocket.motor.burn_out_time
    t = t[np.abs(t - burnout) > 0.2]  # skip the switch between the two Cd curves
    rocket = flight.rocket
    area = aerodynamics.reference_area(params["structures"]["radius_m"])
    ours = []
    for ti in t:
        cd_curve = rocket.power_on_drag if ti < burnout else rocket.power_off_drag
        h, v = flight.z(ti), flight.free_stream_speed(ti)
        mach = aerodynamics.mach_number(v, atmosphere.speed_of_sound(h))
        q = aerodynamics.dynamic_pressure(atmosphere.density(h), v)
        ours.append(aerodynamics.drag_force(q, cd_curve(mach), area))
    assert _max_deviation(ours, np.abs(flight.aerodynamic_drag(t))) < LIMIT
