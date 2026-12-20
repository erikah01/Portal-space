"""Creates the RocketPy motor from the thrust curve and mass flow CSV files.

The thrust curve and mass flow come from the propulsion project as CSV files:

    thrust curve:  time [s], thrust [N]
    mass flow:     time [s], oxidizer (LOX) flow [kg/s], fuel (ethanol) flow [kg/s]
               or: time [s], total flow [kg/s]  (split with mixture_ratio in propulsion.yaml)

If a mass flow file is given, the motor is a RocketPy LiquidMotor with one LOX
tank and one ethanol tank emptied by those flows. If not, it is a GenericMotor
where the propellant mass drops in step with the thrust.

All positions are in metres from the tail of the rocket, like everywhere else.
"""

import numpy as np
from rocketpy import CylindricalTank, Fluid, Function, GenericMotor, LiquidMotor, MassFlowRateBasedTank

from simulator import constants as c
from simulator import inputs


def thrust_curve(p):
    """Read the thrust curve CSV. Returns an array with columns time [s], thrust [N]."""
    data = inputs.read_csv(p["propulsion"]["thrust_curve_file"], n_columns=2, name="Thrust curve")
    if np.any(data[:, 1] < 0):
        raise ValueError("Thrust curve has negative thrust")
    return data


def mass_flow(p):
    """Read the mass flow CSV. Returns columns time [s], oxidizer [kg/s], fuel [kg/s].

    The file may have separate oxidizer and fuel columns, or one total column.
    With one total column, it is split using mixture_ratio (O/F) from propulsion.yaml.
    """
    prop = p["propulsion"]
    data = inputs.read_csv(prop["mass_flow_file"], n_columns=(2, 3), name="Mass flow")
    if np.any(data[:, 1:] < 0):
        raise ValueError("Mass flow has negative values")
    if data.shape[1] == 2:
        of = prop.get("mixture_ratio")
        if not of:
            raise ValueError(
                "The mass flow file has one total column, so propulsion.yaml needs "
                "mixture_ratio (oxidizer mass flow / fuel mass flow)"
            )
        total = data[:, 1]
        data = np.column_stack([data[:, 0], total * of / (1 + of), total / (1 + of)])
    return data


def burn_time(p):
    return float(thrust_curve(p)[-1, 0])


def propellant_masses(p):
    """Oxidizer and fuel burned during the thrust curve [kg], from the mass flow file."""
    flow = mass_flow(p)
    t_end = burn_time(p)
    t = np.clip(flow[:, 0], 0, t_end)
    return float(np.trapezoid(flow[:, 1], t)), float(np.trapezoid(flow[:, 2], t))


def build_motor(p):
    if p["propulsion"].get("mass_flow_file"):
        return _liquid_motor(p)
    return _generic_motor(p)


def _liquid_motor(p):
    prop = p["propulsion"]
    nozzle = prop["position_m"]  # nozzle exit, from the rocket tail
    thrust = thrust_curve(p)
    flow = mass_flow(p)
    t_end = float(thrust[-1, 0])

    motor = LiquidMotor(
        thrust_source=thrust.tolist(),
        dry_mass=prop["dry_mass_kg"],
        dry_inertia=tuple(prop["dry_inertia_kg_m2"]),
        nozzle_radius=prop["nozzle_radius_m"],
        center_of_dry_mass_position=prop["dry_center_of_mass_m"] - nozzle,
        nozzle_position=0,
        burn_time=t_end,
        coordinate_system_orientation="nozzle_to_combustion_chamber",
    )

    ox_burned, fuel_burned = propellant_masses(p)
    tanks = prop["tanks"]
    for key, column, burned, density in (
        ("oxidizer", 1, ox_burned, c.RHO_LOX),
        ("fuel", 2, fuel_burned, c.RHO_ETHANOL),
    ):
        tank = tanks[key]
        flow_out = Function(
            np.column_stack([flow[:, 0], flow[:, column]]).tolist(),
            interpolation="linear",
            extrapolation="zero",
        )
        motor.add_tank(
            MassFlowRateBasedTank(
                name=f"{key} tank",
                geometry=CylindricalTank(
                    radius_function=tank["radius_m"], height=tank["height_m"], spherical_caps=False
                ),
                flux_time=(0, t_end),
                liquid=Fluid(name=key, density=density),
                gas=Fluid(name="pressurant", density=tank.get("pressurant_density_kg_m3", 1.0)),
                initial_liquid_mass=burned + tank.get("residual_kg", 0.0),
                initial_gas_mass=tank.get("pressurant_mass_kg", 0.0),
                liquid_mass_flow_rate_in=0,
                gas_mass_flow_rate_in=0,
                liquid_mass_flow_rate_out=flow_out,
                gas_mass_flow_rate_out=0,
            ),
            position=tank["position_m"] - nozzle,  # centre of the tank
        )
    return motor


def _generic_motor(p):
    prop = p["propulsion"]
    nozzle = prop["position_m"]
    thrust = thrust_curve(p)
    chamber = prop["generic"]
    return GenericMotor(
        thrust_source=thrust.tolist(),
        burn_time=float(thrust[-1, 0]),
        chamber_radius=chamber["chamber_radius_m"],
        chamber_height=chamber["chamber_height_m"],
        chamber_position=chamber["chamber_position_m"] - nozzle,
        propellant_initial_mass=chamber["propellant_mass_kg"],
        nozzle_radius=prop["nozzle_radius_m"],
        dry_mass=prop["dry_mass_kg"],
        center_of_dry_mass_position=prop["dry_center_of_mass_m"] - nozzle,
        dry_inertia=tuple(prop["dry_inertia_kg_m2"]),
        nozzle_position=0,
        coordinate_system_orientation="nozzle_to_combustion_chamber",
    )
