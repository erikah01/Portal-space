"""Drag coefficient (Cd) curves from RASAero, plus our own drag formulas.

RocketPy needs two Cd curves: one with the engine on and one with it off.
The plain formulas at the bottom (E-formulas) are only used by the tests.
"""

import math

from simulator import inputs


def drag_curves(p):
    """Return (power_off, power_on) Cd curves for RocketPy.

    Each one is either a fixed number from the YAML file or a Mach-vs-Cd
    table read from a CSV file (first column Mach, second column Cd).
    """
    aero = p["aerodynamics"]
    return _curve(aero["cd_power_off"]), _curve(aero["cd_power_on"])


def _curve(value):
    if isinstance(value, (int, float)):
        return float(value)
    table = inputs.read_csv(value, n_columns=2, name="Cd curve")
    return [[float(m), float(cd)] for m, cd in table]


# --- Our own formulas, used only for verification ---------------------------


def reference_area(radius_m):
    """Frontal area of the body tube [m^2]."""
    return math.pi * radius_m**2


def mach_number(speed_m_s, speed_of_sound_m_s):
    return speed_m_s / speed_of_sound_m_s


def dynamic_pressure(density_kg_m3, speed_m_s):
    """q = 1/2 rho v^2 [Pa]."""
    return 0.5 * density_kg_m3 * speed_m_s**2


def drag_force(q_pa, cd, area_m2):
    """D = q Cd A [N]. Cd is an input (from RASAero), not calculated here."""
    return q_pa * cd * area_m2
