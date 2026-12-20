"""Reads the outputs from a finished flight (PID version 1 outputs).

Heights are above the launch site unless the name says otherwise.
"""

import csv
import datetime as dt
import re

import numpy as np
import yaml

from simulator import inputs

RUNS_DIR = inputs.ROOT / "runs"


def summary(flight):
    """The single numbers from a flight, as a plain dictionary."""
    ground = flight.env.elevation
    burnout_t = flight.rocket.motor.burn_out_time
    return {
        "apogee_m": float(flight.apogee - ground),
        "apogee_time_s": float(flight.apogee_time),
        "flight_time_s": float(flight.t_final),
        "burnout_time_s": float(burnout_t),
        "burnout_altitude_m": float(flight.z(burnout_t) - ground),
        "burnout_speed_m_s": float(flight.speed(burnout_t)),
        "rail_exit_speed_m_s": float(flight.out_of_rail_velocity),
        "max_speed_m_s": float(flight.max_speed),
        "max_mach": float(flight.max_mach_number),
        "max_dynamic_pressure_pa": float(flight.max_dynamic_pressure),
        "max_acceleration_m_s2": float(flight.max_acceleration),
        "stability_margin_at_rail_exit_cal": float(flight.out_of_rail_stability_margin),
        "min_stability_margin_cal": float(flight.min_stability_margin),
        "max_stability_margin_cal": float(flight.max_stability_margin),
        "landing_distance_m": float(np.hypot(flight.x(flight.t_final), flight.y(flight.t_final))),
    }


def time_series(flight, step_s=0.1):
    """Curves over time, for plots: trajectory, speed, Mach, q and stability margin."""
    t = np.arange(0.0, flight.t_final, step_s)
    t = np.append(t, flight.t_final)
    burnout = flight.rocket.motor.burn_out_time
    return {
        "time_s": t,
        "x_east_m": flight.x(t),
        "y_north_m": flight.y(t),
        "altitude_m": flight.z(t) - flight.env.elevation,
        "speed_m_s": flight.speed(t),
        "mach": flight.mach_number(t),
        "dynamic_pressure_pa": flight.dynamic_pressure(t),
        # the margin is only meaningful while the rocket flies nose first
        "stability_margin_cal": np.where(
            t <= flight.apogee_time, flight.stability_margin(t), np.nan
        ),
        "engine_on": t <= burnout,
    }


def print_summary(s, p=None):
    labels = [
        ("apogee_m", "Apogee", "m"),
        ("apogee_time_s", "Time to apogee", "s"),
        ("flight_time_s", "Flight time (until landing or stop)", "s"),
        ("burnout_time_s", "Burnout time", "s"),
        ("burnout_altitude_m", "Burnout altitude", "m"),
        ("burnout_speed_m_s", "Burnout speed", "m/s"),
        ("rail_exit_speed_m_s", "Rail exit speed", "m/s"),
        ("max_speed_m_s", "Max speed", "m/s"),
        ("max_mach", "Max Mach", ""),
        ("max_dynamic_pressure_pa", "Max dynamic pressure (max q)", "Pa"),
        ("max_acceleration_m_s2", "Max acceleration", "m/s^2"),
        ("stability_margin_at_rail_exit_cal", "Stability margin at rail exit", "cal"),
        ("min_stability_margin_cal", "Min stability margin", "cal"),
        ("landing_distance_m", "Landing distance from pad", "m"),
    ]
    if p and "_sources" in p:
        print("Parameter files: " + ", ".join(f"{k} ({v})" for k, v in p["_sources"].items()))
    for key, label, unit in labels:
        print(f"{label:<38}{s[key]:>12.2f} {unit}")


def save_run(name, p, flight):
    """Save parameters, results and curves in runs/<date>_<name>/."""
    safe = re.sub(r"[^A-Za-z0-9_-]+", "-", name).strip("-") or "run"
    folder = RUNS_DIR / f"{dt.datetime.now():%Y-%m-%d_%H%M}_{safe}"
    folder.mkdir(parents=True, exist_ok=False)
    with open(folder / "parameters.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(p, f, sort_keys=False, allow_unicode=True)
    with open(folder / "results.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(summary(flight), f, sort_keys=False)
    series = time_series(flight)
    with open(folder / "curves.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(series.keys())
        writer.writerows(zip(*series.values()))
    return folder
