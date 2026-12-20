"""Check 3: Nansen's flight (3 August 2026, Utsira).

Nansen's parameters are in cases/nansen/. Only the powered phase is compared,
because the nosecone separated about 2 s after burnout and nothing after that
can be checked. The target numbers and their ranges (16th-84th percentile) are
from Table 6 of the Nansen post-flight analysis (Seibt).

Several of Nansen's inputs are guesses (mass positions, fin size, thrust curve
shape), so this test says "our setup reproduces the reconstruction", not
"the simulator is proven correct".
"""

import pytest

from simulator import analytic, inputs, results, simulate

NANSEN_DIR = inputs.ROOT / "cases" / "nansen"


@pytest.fixture(scope="module")
def nansen():
    p = inputs.load_all(NANSEN_DIR)
    return p, results.summary(simulate.simulate(p))


def test_total_impulse(nansen):
    p, _ = nansen
    assert 68_000 <= analytic.total_impulse(p) <= 73_000


def test_burnout_altitude(nansen):
    _, s = nansen
    assert 1410 <= s["burnout_altitude_m"] <= 1560  # reconstruction: 1480 m


def test_burnout_speed(nansen):
    _, s = nansen
    assert 259 <= s["burnout_speed_m_s"] <= 284  # reconstruction: 272 m/s


def test_max_dynamic_pressure(nansen):
    _, s = nansen
    assert s["max_dynamic_pressure_pa"] == pytest.approx(40_000, rel=0.10)  # reconstruction: 40 kPa


def test_rail_exit_speed(nansen):
    _, s = nansen
    # video: 29.8 m/s. Loose limit, because the thrust ramp-up and the rail
    # button positions are guesses.
    assert s["rail_exit_speed_m_s"] == pytest.approx(29.8, rel=0.10)
