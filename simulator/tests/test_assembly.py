"""Check 2: the rocket built in RocketPy against hand calculations from the parameter files.

Errors in positions and coordinate systems give wrong numbers without any
error message, so these tests compare RocketPy's numbers with our own sums.
"""

import pytest

from simulator import analytic, mass, propulsion, simulate


@pytest.fixture(scope="module")
def rocket(params):
    return simulate.build_rocket(params)


def test_dry_mass_and_center_of_mass(rocket, params):
    components = params["structures"]["components"]
    assert rocket.mass == pytest.approx(mass.dry_mass(components))
    assert rocket.center_of_mass_without_motor == pytest.approx(mass.center_of_mass(components))


def test_liftoff_mass(rocket, params):
    assert rocket.total_mass(0) == pytest.approx(analytic.liftoff_mass(params), rel=1e-3)


def test_burnout_mass(rocket, params):
    t_burn = propulsion.burn_time(params)
    expected = analytic.liftoff_mass(params) - analytic.propellant_mass(params)
    assert rocket.total_mass(t_burn) == pytest.approx(expected, rel=1e-3)


def test_center_of_mass_moves_with_motor(rocket, params):
    # adding the motor near the tail must pull the centre of mass towards the tail
    assert rocket.center_of_mass(0) < rocket.center_of_mass_without_motor


def test_rocket_is_stable(rocket):
    margin = rocket.static_margin(0)
    assert margin > 1.0, f"static margin {margin:.2f} cal is too low"


def test_propellant_fits_in_tanks(params):
    from simulator import constants as c

    ox, fuel = propulsion.propellant_masses(params)
    tanks = params["propulsion"]["tanks"]
    for burned, density, tank in ((ox, c.RHO_LOX, tanks["oxidizer"]), (fuel, c.RHO_ETHANOL, tanks["fuel"])):
        volume = 3.14159 * tank["radius_m"] ** 2 * tank["height_m"]
        assert (burned + tank.get("residual_kg", 0)) / density < volume
