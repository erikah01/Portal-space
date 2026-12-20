# Launch simulator

Simulates the launch of our ethanol/LOX rocket with [RocketPy](https://docs.rocketpy.org).
Everyone can change the numbers in `parameters/` and run a simulation to see what changes.
The website comes later; for now the simulation runs from the command line.

## Running it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m simulator.simulate                 # run with the files in parameters/
python -m simulator.simulate --save my-test  # also save parameters + results in runs/
python -m simulator.simulate --parameters cases/nansen   # run Nansen as flown
pytest                                       # run the checks
```

## Where things are

| Folder | What it holds |
| --- | --- |
| `parameters/` | All numbers a user can change, one YAML file per subsystem: structures, aerodynamics, propulsion, recovery, launch. Each file sits in `decided/`, `testing/` or `undecided/` depending on how certain the numbers are, and must be in only one of them. |
| `cases/` | Fixed test cases with the same layout as `parameters/`. `cases/nansen/` is Nansen as flown, from the post-flight analysis. |
| `data/` | CSV files: thrust curve and mass flow from the propulsion project, Cd curves from RASAero. |
| `simulator/` | The code. One file per part of the rocket (see below). |
| `runs/` | Saved runs. Not committed unless you add one on purpose. |

**All numbers in `parameters/undecided/` and all files in `data/` are made-up examples.**
Replace them with real numbers and move each file to `testing/` or `decided/` when it is ready.

## Units and positions

* SI units everywhere. The unit is part of each name: `_m`, `_kg`, `_s`, `_deg`, `_m_s`.
* All positions are in metres **from the tail (bottom) of the rocket, upwards**.

## CSV files from the propulsion project

Columns are read by position, not by header name. A header line, `#` comment lines and
`;` separators are all fine.

| File | Columns |
| --- | --- |
| Thrust curve | time [s], thrust [N] |
| Mass flow | time [s], oxidizer (LOX) [kg/s], fuel (ethanol) [kg/s], **or** time [s], total [kg/s] (split with `mixture_ratio` in `propulsion.yaml`) |
| Cd curve | Mach, Cd |

With a mass flow file, the motor is a RocketPy `LiquidMotor` with a LOX tank and an ethanol tank.
Without one (`mass_flow_file: null`), it is a simpler `GenericMotor`.

## The files in `simulator/`

| File | What it does |
| --- | --- |
| `constants.py` | Fixed values: g₀, propellant densities, air constants |
| `inputs.py` | Loads, checks and saves parameter files; reads CSV files |
| `atmosphere.py` | Creates the RocketPy environment; our ISA formulas for checks |
| `aerodynamics.py` | Reads the Cd curves; our Mach, q and drag formulas for checks |
| `mass.py` | Sums component masses, centre of mass and inertia; creates the rocket body |
| `propulsion.py` | Creates the motor from the thrust curve and mass flow files |
| `stability.py` | Adds nose cone, fins and tail |
| `recovery.py` | Adds the parachutes |
| `rail.py` | Rail buttons, rail length and angle |
| `simulate.py` | Puts the parts together and runs the flight |
| `results.py` | Reads the outputs: apogee, burnout, rail exit speed, Mach, max q, stability margin; saves runs |
| `analytic.py` | Hand formulas for sanity checks (impulse, Isp, burnout speed without drag) |
| `tests/` | Checks RocketPy against our formulas, the assembled rocket against hand sums, and Nansen's flight |
