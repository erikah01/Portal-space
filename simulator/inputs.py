"""Loads, checks and saves parameter files, and reads CSV data files.

All user inputs live in parameters/, one YAML file per subsystem, in one of
three folders depending on how certain the numbers are:

    parameters/decided/     numbers the team has agreed on
    parameters/testing/     numbers being tried out
    parameters/undecided/   placeholders and guesses

Each subsystem file must exist in exactly one of those folders, so it is
always clear which numbers a run used.
"""

from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
PARAMETER_DIR = ROOT / "parameters"
STATUS_FOLDERS = ("decided", "testing", "undecided")
SUBSYSTEMS = ("structures", "aerodynamics", "propulsion", "recovery", "launch")


# --- Loading -----------------------------------------------------------------


def load(path):
    """Read one YAML file into a Python dictionary."""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def find_files(parameter_dir=PARAMETER_DIR):
    """Find the file for each subsystem. Returns {subsystem: path}."""
    parameter_dir = Path(parameter_dir)
    found, problems = {}, []
    for name in SUBSYSTEMS:
        hits = [
            parameter_dir / status / f"{name}.yaml"
            for status in STATUS_FOLDERS
            if (parameter_dir / status / f"{name}.yaml").exists()
        ]
        if not hits:
            problems.append(f"{name}.yaml is missing from {', '.join(STATUS_FOLDERS)}")
        elif len(hits) > 1:
            where = ", ".join(h.parent.name for h in hits)
            problems.append(f"{name}.yaml is in more than one folder ({where}); keep only one")
        else:
            found[name] = hits[0]
    if problems:
        raise ValueError("Parameter files:\n  " + "\n  ".join(problems))
    return found


def load_all(parameter_dir=PARAMETER_DIR):
    """Load every subsystem file, check it, and return one dictionary.

    The result looks like {"structures": {...}, "propulsion": {...}, ...}.
    "_sources" records which folder each file came from.
    """
    files = find_files(parameter_dir)
    p = {name: load(path) for name, path in files.items()}
    p["_sources"] = {name: path.parent.name for name, path in files.items()}
    check(p)
    return p


def save(subsystem, data, status="testing", parameter_dir=PARAMETER_DIR):
    """Save one subsystem file. Used by the website later."""
    if subsystem not in SUBSYSTEMS:
        raise ValueError(f"Unknown subsystem {subsystem!r}")
    if status not in STATUS_FOLDERS:
        raise ValueError(f"Status must be one of {STATUS_FOLDERS}")
    path = Path(parameter_dir) / status / f"{subsystem}.yaml"
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)
    return path


# --- Checking ----------------------------------------------------------------

# Values that must be present and greater than zero. The unit is in the name.
POSITIVE = [
    "structures.radius_m",
    "structures.length_m",
    "structures.nose.length_m",
    "structures.fins.count",
    "structures.fins.root_chord_m",
    "structures.fins.span_m",
    "propulsion.thrust_curve_file",
    "propulsion.nozzle_radius_m",
    "launch.rail.length_m",
]
NON_NEGATIVE = [
    "structures.fins.tip_chord_m",
    "structures.fins.position_m",
    "propulsion.dry_mass_kg",
    "propulsion.position_m",
    "launch.site.elevation_m",
]
RANGES = {
    "launch.rail.angle_deg": (0, 90),  # 90 = straight up
    "launch.rail.heading_deg": (0, 360),
    "launch.site.latitude_deg": (-90, 90),
    "launch.site.longitude_deg": (-180, 180),
}


def _get(p, dotted):
    value = p
    for key in dotted.split("."):
        if not isinstance(value, dict) or key not in value:
            return None
        value = value[key]
    return value


def check(p):
    """Raise ValueError listing every problem found, so they can all be fixed at once."""
    problems = []
    for key in POSITIVE:
        v = _get(p, key)
        if v is None:
            problems.append(f"{key} is missing")
        elif not isinstance(v, str) and v <= 0:
            problems.append(f"{key} must be greater than 0 (got {v})")
    for key in NON_NEGATIVE:
        v = _get(p, key)
        if v is None:
            problems.append(f"{key} is missing")
        elif v < 0:
            problems.append(f"{key} cannot be negative (got {v})")
    for key, (lo, hi) in RANGES.items():
        v = _get(p, key)
        if v is None:
            problems.append(f"{key} is missing")
        elif not lo <= v <= hi:
            problems.append(f"{key} must be between {lo} and {hi} (got {v})")

    components = _get(p, "structures.components") or []
    if not components:
        problems.append("structures.components is empty")
    length = _get(p, "structures.length_m") or 0
    for comp in components:
        name = comp.get("name", "?")
        if comp.get("mass_kg", 0) <= 0:
            problems.append(f"component {name}: mass_kg must be greater than 0")
        pos = comp.get("position_m")
        if pos is None or not 0 <= pos <= length:
            problems.append(f"component {name}: position_m must be between 0 and the rocket length")

    for key in ("thrust_curve_file", "mass_flow_file"):
        f = _get(p, f"propulsion.{key}")
        if f and not resolve(f).exists():
            problems.append(f"propulsion.{key}: file not found: {f}")

    if problems:
        raise ValueError("Problems in the parameter files:\n  " + "\n  ".join(problems))


# --- CSV files ---------------------------------------------------------------


def resolve(path):
    """Paths in parameter files are relative to the repository folder."""
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def read_csv(path, n_columns, name="CSV file"):
    """Read a CSV file of numbers. A header line is allowed and skipped.

    Columns are used by position, not by header name, so files from other
    projects work as long as the columns are in the right order.
    n_columns is the number of columns to use, or a tuple of allowed numbers
    such as (2, 3); extra columns in the file are ignored.
    Returns a numpy array with one row per line.
    """
    path = resolve(path)
    allowed = (n_columns,) if isinstance(n_columns, int) else tuple(n_columns)
    with open(path, encoding="utf-8-sig") as f:
        lines = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    delimiter = ";" if ";" in lines[0] and "," not in lines[0] else ","
    rows = []
    for i, line in enumerate(lines):
        cells = [cell.strip() for cell in line.split(delimiter) if cell.strip()]
        try:
            rows.append([float(cell) for cell in cells[: max(allowed)]])
        except ValueError:
            if i == 0:
                continue  # header line
            raise ValueError(f"{name} {path.name}: line {i + 1} is not numbers: {line!r}")
        if len(rows[-1]) not in allowed or len(rows[-1]) != len(rows[0]):
            wanted = " or ".join(str(n) for n in allowed)
            raise ValueError(f"{name} {path.name}: line {i + 1} needs {wanted} columns")
    data = np.array(rows)
    if len(data) < 2:
        raise ValueError(f"{name} {path.name}: needs at least two rows of data")
    if np.any(np.diff(data[:, 0]) <= 0):
        raise ValueError(f"{name} {path.name}: first column must increase on every line")
    return data
