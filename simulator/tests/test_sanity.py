"""Simulation results against hand formulas that ignore drag (upper limits)."""

from simulator import analytic, results


def test_isp_is_realistic_for_ethanol_lox(params):
    assert 150 < analytic.specific_impulse(params) < 300


def test_thrust_to_weight(params):
    assert analytic.thrust_to_weight(params) > 2


def test_burnout_speed_below_no_drag_limit(flight, params):
    s = results.summary(flight)
    ideal = analytic.ideal_burnout_speed(params)
    assert 0.5 * ideal < s["burnout_speed_m_s"] < ideal


def test_summary_is_sensible(flight):
    s = results.summary(flight)
    assert s["apogee_m"] > s["burnout_altitude_m"] > 0
    assert s["rail_exit_speed_m_s"] > 0
    assert s["apogee_time_s"] > s["burnout_time_s"]
