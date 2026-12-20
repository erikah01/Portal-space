"""Puts the parts together and runs the flight in RocketPy.

Run from the repository folder:

    python -m simulator.simulate                  # run with the files in parameters/
    python -m simulator.simulate --save my-test   # also save the run in runs/
"""

import argparse

from rocketpy import Flight

from simulator import aerodynamics, atmosphere, inputs, mass, propulsion, rail, recovery, results, stability


def build_rocket(p):
    """Build the complete rocket (body, surfaces, rail buttons, parachutes and motor)."""
    motor = propulsion.build_motor(p)
    drag = aerodynamics.drag_curves(p)
    rocket = mass.build_body(p, drag)
    stability.add_surfaces(rocket, p)
    rail.add_rail_buttons(rocket, p)
    recovery.add_parachutes(rocket, p)
    rocket.add_motor(motor, position=p["propulsion"]["position_m"])
    return rocket


def simulate(p):
    """Run one flight. Returns the RocketPy Flight object."""
    env = atmosphere.build_environment(p)
    rocket = build_rocket(p)
    settings = p["launch"].get("simulation") or {}
    return Flight(
        rocket=rocket,
        environment=env,
        terminate_on_apogee=settings.get("stop_at_apogee", False),
        max_time=settings.get("max_time_s", 600),
        **rail.flight_settings(p),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run one launch simulation.")
    parser.add_argument("--parameters", default=str(inputs.PARAMETER_DIR), help="parameter folder")
    parser.add_argument("--save", metavar="NAME", help="save the run in runs/ under this name")
    args = parser.parse_args(argv)

    p = inputs.load_all(args.parameters)
    flight = simulate(p)
    summary = results.summary(flight)
    results.print_summary(summary, p)
    if args.save:
        folder = results.save_run(args.save, p, flight)
        print(f"\nSaved to {folder}")


if __name__ == "__main__":
    main()
