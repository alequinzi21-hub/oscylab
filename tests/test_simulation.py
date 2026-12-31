"""Tests for the simulated measurements."""

import statistics

import pytest

from oscylab.simulation import add_noise, sample_times, simulate_measurement
from oscylab.system import free_response


def test_sample_times_starts_at_zero():
    """The measurement must begin when the oscillator is released.

    Given a duration and a sampling rate,

    When the sample times are computed,

    Then the first one should be zero
    """
    times = sample_times(duration=1, sampling_rate=4)
    assert times[0] == 0


def test_sample_times_has_expected_number_of_points():
    """A rounding error must not make the measurement lose a point.

    Given a duration and a rate whose product is 28.999999999999996,

    When the sample times are computed,

    Then there should be 29 of them
    """
    times = sample_times(duration=0.29, sampling_rate=100)
    assert len(times) == 29


def test_sample_times_has_constant_step():
    """The sensor must measure at the rate that the user requested.

    Given a sampling rate of 4 points per second,

    When the sample times are computed,

    Then each one should be 0.25 seconds after the previous one
    """
    times = sample_times(duration=1, sampling_rate=4)
    for i in range(1, len(times)):
        assert times[i] - times[i - 1] == pytest.approx(0.25)


@pytest.mark.parametrize(
    "duration, sampling_rate",
    [(0, 4), (-1, 4), (1, 0), (1, -4)],
)
def test_sample_times_rejects_invalid_parameters(duration, sampling_rate):
    """A measurement needs a positive duration and a positive rate.

    Given a duration or a sampling rate that is not positive,

    When the sample times are computed,

    Then a ValueError should be raised
    """
    with pytest.raises(ValueError):
        sample_times(duration, sampling_rate)


def test_add_noise_is_repeatable_with_same_seed():
    """Other people must be able to reproduce the same simulation.

    Given the same positions, noise and seed,

    When the noise is added twice,

    Then the two results should be equal
    """
    first = add_noise([1, 2, 3], noise=0.05, seed=42)
    second = add_noise([1, 2, 3], noise=0.05, seed=42)
    assert first == second


def test_add_noise_keeps_positions_if_noise_is_zero():
    """A perfect sensor must read the true positions.

    Given a noise equal to zero,

    When the noise is added,

    Then the positions should not change
    """
    noisy_positions = add_noise([1, 2, 3], noise=0, seed=42)
    assert noisy_positions == pytest.approx([1, 2, 3])


def test_add_noise_has_requested_standard_deviation():
    """A wrong noise size would make every predicted precision wrong.

    Given many positions equal to zero, so that only the noise is left,

    When the noise is added,

    Then its standard deviation should be the requested one
    """
    noisy_positions = add_noise([0] * 10000, noise=0.05, seed=42)

    # with 10000 points the estimate has an uncertainty of about 0.7%
    assert statistics.stdev(noisy_positions) == pytest.approx(0.05, rel=0.05)


def test_add_noise_rejects_negative_noise():
    """A standard deviation cannot be negative.

    Given a negative noise,

    When the noise is added,

    Then a ValueError should be raised
    """
    with pytest.raises(ValueError):
        add_noise([1, 2, 3], noise=-0.05, seed=42)


def test_simulate_measurement_is_free_response_if_noise_is_zero():
    """The simulation must follow the physics of the oscillator.

    Given a noise equal to zero,

    When the measurement is simulated,

    Then each position should be the ideal one
    """
    times = [0, 0.3, 0.6]
    positions = simulate_measurement(
        times, frequency=2, damping=0.1, amplitude=3, noise=0, seed=42
    )
    expected = []
    for time in times:
        expected.append(
            free_response(time, frequency=2, damping=0.1, amplitude=3)
        )
    assert positions == pytest.approx(expected)


def test_simulate_measurement_changes_with_seed():
    """The noise must really be added to the ideal motion.

    Given two different seeds,

    When the same oscillator is measured with each of them,

    Then the two measurements should be different
    """
    times = [0, 0.3, 0.6]
    first = simulate_measurement(
        times, frequency=2, damping=0.1, amplitude=3, noise=0.05, seed=1
    )
    second = simulate_measurement(
        times, frequency=2, damping=0.1, amplitude=3, noise=0.05, seed=2
    )
    assert first != second
