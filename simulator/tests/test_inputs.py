"""Parameter files and CSV reading."""

import copy

import pytest

from simulator import inputs


def test_example_parameters_load(params):
    assert set(inputs.SUBSYSTEMS) <= set(params)


def test_bad_values_are_reported(params):
    bad = copy.deepcopy(params)
    bad["structures"]["radius_m"] = -1
    bad["launch"]["rail"]["angle_deg"] = 120
    with pytest.raises(ValueError) as err:
        inputs.check(bad)
    assert "structures.radius_m" in str(err.value)
    assert "launch.rail.angle_deg" in str(err.value)


def test_duplicate_subsystem_file_is_an_error(tmp_path):
    for status in inputs.STATUS_FOLDERS:
        (tmp_path / status).mkdir()
    for name in inputs.SUBSYSTEMS:
        (tmp_path / "testing" / f"{name}.yaml").write_text("{}")
    (tmp_path / "decided" / "propulsion.yaml").write_text("{}")
    with pytest.raises(ValueError, match="more than one folder"):
        inputs.find_files(tmp_path)


@pytest.mark.parametrize(
    "text",
    [
        "time_s,thrust_N\n0,0\n1,8000\n2,0\n",  # with header
        "0,0\n1,8000\n2,0\n",  # without header
        "# comment\ntime;thrust\n0;0\n1;8000\n2;0\n",  # semicolons, comment line
    ],
)
def test_read_csv_formats(tmp_path, text):
    f = tmp_path / "curve.csv"
    f.write_text(text)
    data = inputs.read_csv(f, n_columns=2)
    assert data.shape == (3, 2)
    assert data[1, 1] == 8000


def test_read_csv_rejects_time_going_backwards(tmp_path):
    f = tmp_path / "curve.csv"
    f.write_text("0,0\n2,8000\n1,0\n")
    with pytest.raises(ValueError, match="increase"):
        inputs.read_csv(f, n_columns=2)


def test_mass_flow_with_one_total_column_is_split(tmp_path, params):
    import copy

    from simulator import propulsion

    f = tmp_path / "flow.csv"
    f.write_text("time_s,total_kg_s\n0,3.3\n11.5,3.3\n")
    p = copy.deepcopy(params)
    p["propulsion"]["mass_flow_file"] = str(f)
    p["propulsion"]["mixture_ratio"] = 1.17
    flow = propulsion.mass_flow(p)
    assert flow[0, 1] == pytest.approx(3.3 * 1.17 / 2.17)
    assert flow[0, 2] == pytest.approx(3.3 / 2.17)
    del p["propulsion"]["mixture_ratio"]
    with pytest.raises(ValueError, match="mixture_ratio"):
        propulsion.mass_flow(p)
