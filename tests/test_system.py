"""Tests for the physics of the oscillator."""

import math

import pytest

from oscylab.system import free_response

# small time step used to compute velocity and acceleration
STEP = 1e-4


def test_free_response_starts_at_amplitude():
    """
    Given an oscillator displaced by a known amplitude,

    When the position is computed at the time of the release,

    Then it should be equal to the amplitude
    """
    position = free_response(0, frequency=1, damping=0.1, amplitude=2)
    assert position == pytest.approx(2)


def test_free_response_starts_at_rest():
    """
    Given an oscillator released without a push,

    When the velocity is computed at the time of the release,

    Then it should be zero
    """
    before = free_response(-STEP, frequency=1, damping=0.1, amplitude=2)
    after = free_response(STEP, frequency=1, damping=0.1, amplitude=2)
    velocity = (after - before) / (2 * STEP)
    assert velocity == pytest.approx(0, abs=1e-4)


@pytest.mark.parametrize("damping", [0.1, 0.5, 0.9])
def test_free_response_solves_equation_of_motion(damping):
    """
    Given an underdamped oscillator,

    When velocity and acceleration are computed during the motion,

    Then they should satisfy the equation of the damped oscillator
    """
    omega = 2 * math.pi
    time = 0.7
    before = free_response(time - STEP, 1, damping, 2)
    position = free_response(time, 1, damping, 2)
    after = free_response(time + STEP, 1, damping, 2)
    velocity = (after - before) / (2 * STEP)
    acceleration = (after - 2 * position + before) / STEP**2
    expected = -2 * damping * omega * velocity - omega**2 * position
    assert acceleration == pytest.approx(expected, abs=1e-4)


@pytest.mark.parametrize(
    "frequency, damping, amplitude",
    [(1, 0, 2), (1, 1, 2), (0, 0.1, 2), (1, 0.1, 0)],
)
def test_free_response_rejects_invalid_parameters(
    frequency, damping, amplitude
):
    """
    Given one parameter outside its valid range,

    When the position is computed,

    Then a ValueError should be raised
    """
    with pytest.raises(ValueError):
        free_response(1, frequency, damping, amplitude)
