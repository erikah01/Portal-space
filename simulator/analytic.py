"""Hand formulas to sanity-check the simulation results.

These ignore drag, so they give an upper limit: the simulated burnout speed
and altitude should be somewhat lower than these numbers, never higher.
"""

import math

import numpy as np

from simulator import constants as c
from simulator import mass, propulsion


def total_impulse(p):
    """Area under the thrust curve [N s]."""
    curve = propulsion.thrust_curve(p)
    return float(np.trapezoid(curve[:, 1], curve[:, 0]))


def propellant_mass(p):
    """Propellant burned [kg], from the mass flow file or the generic motor settings."""
    if p["propulsion"].get("mass_flow_file"):
        return sum(propulsion.propellant_masses(p))
    return p["propulsion"]["generic"]["propellant_mass_kg"]


def specific_impulse(p):
    """Average Isp [s]. For ethanol/LOX expect roughly 180-260 s at sea level."""
    return total_impulse(p) / (propellant_mass(p) * c.G0)


def liftoff_mass(p):
    """Rocket + motor + all propellant (including what is left in the tanks) [kg]."""
    prop = p["propulsion"]
    residual = sum(t.get("residual_kg", 0.0) for t in (prop.get("tanks") or {}).values())
    return mass.dry_mass(p["structures"]["components"]) + prop["dry_mass_kg"] + propellant_mass(p) + residual


def ideal_burnout_speed(p):
    """Rocket equation minus gravity losses, straight up, no drag [m/s]."""
    m0 = liftoff_mass(p)
    m1 = m0 - propellant_mass(p)
    v_exhaust = specific_impulse(p) * c.G0
    return v_exhaust * math.log(m0 / m1) - c.G0 * propulsion.burn_time(p)


def thrust_to_weight(p):
    """Average thrust divided by lift-off weight. Should be well above 1 (5 or more is common)."""
    average_thrust = total_impulse(p) / propulsion.burn_time(p)
    return average_thrust / (liftoff_mass(p) * c.G0)
