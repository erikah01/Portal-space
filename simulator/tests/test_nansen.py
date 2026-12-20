"""Check 3: Nansen's flight.

With Nansen's input, the powered phase should match the post-flight analysis.
Apogee cannot be used, because the nose cone separated 2 s after burnout.

To turn this test on, put Nansen's parameter files in parameters_nansen/
(same layout as parameters/) and its curves in data/.
"""

import pytest

from simulator import inputs, results, simulate

NANSEN_DIR = inputs.ROOT / "parameters_nansen"
BURNOUT_ALTITUDE_M = 1480
BURNOUT_SPEED_M_S = 272
TOTAL_IMPULSE_NS = 71000
TOLERANCE = 0.05  # 5 %, to be agreed


@pytest.mark.skipif(not NANSEN_DIR.exists(), reason="Nansen's parameter files are not added yet")
def test_nansen_powered_phase():
    from simulator import analytic

    p = inputs.load_all(NANSEN_DIR)
    p["launch"].setdefault("simulation", {})["stop_at_apogee"] = True
    s = results.summary(simulate.simulate(p))
    assert analytic.total_impulse(p) == pytest.approx(TOTAL_IMPULSE_NS, rel=TOLERANCE)
    assert s["burnout_altitude_m"] == pytest.approx(BURNOUT_ALTITUDE_M, rel=TOLERANCE)
    assert s["burnout_speed_m_s"] == pytest.approx(BURNOUT_SPEED_M_S, rel=TOLERANCE)
