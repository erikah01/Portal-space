"""Shared setup for the tests: one parameter set and one flight, reused by all tests."""

import pytest

from simulator import inputs, simulate


@pytest.fixture(scope="session")
def params():
    return inputs.load_all()


@pytest.fixture(scope="session")
def flight(params):
    return simulate.simulate(params)
