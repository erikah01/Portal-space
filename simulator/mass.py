"""Adds up the component masses and creates the RocketPy Rocket body.

The masses here are the rocket WITHOUT the motor (the motor and its
propellant are added in simulate.py). Each component in
parameters/.../structures.yaml has a mass and a position, measured in metres
from the tail of the rocket. A component can also have a length; then it is
treated as a solid cylinder of the rocket's radius, otherwise as a point.
"""

from rocketpy import Rocket


def dry_mass(components):
    """Total mass of all components [kg]."""
    return sum(comp["mass_kg"] for comp in components)


def center_of_mass(components):
    """Centre of mass, in metres from the tail."""
    return sum(comp["mass_kg"] * comp["position_m"] for comp in components) / dry_mass(components)


def inertia(components, radius_m):
    """Moments of inertia about the centre of mass [kg m^2].

    Returns (I_long, I_long, I_axial): I_long is about a sideways axis (pitch
    and yaw), I_axial is about the rocket's long axis (roll).
    """
    cg = center_of_mass(components)
    i_long = i_axial = 0.0
    for comp in components:
        m, length = comp["mass_kg"], comp.get("length_m", 0.0)
        r = radius_m if length else 0.0
        # own inertia of a solid cylinder + parallel axis theorem
        i_long += m * (3 * r**2 + length**2) / 12 + m * (comp["position_m"] - cg) ** 2
        i_axial += m * r**2 / 2
    return i_long, i_long, i_axial


def build_body(p, drag):
    """Create the RocketPy Rocket body. drag is (power_off, power_on) from aerodynamics.py."""
    s = p["structures"]
    components = s["components"]
    power_off, power_on = drag
    return Rocket(
        radius=s["radius_m"],
        mass=dry_mass(components),
        inertia=inertia(components, s["radius_m"]),
        power_off_drag=power_off,
        power_on_drag=power_on,
        center_of_mass_without_motor=center_of_mass(components),
        coordinate_system_orientation="tail_to_nose",
    )
