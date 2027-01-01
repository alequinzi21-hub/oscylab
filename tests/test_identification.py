"""Tests for the estimate of the oscillator parameters."""

import math
import statistics

import pytest

from oscylab.identification import fit_oscillator
from oscylab.simulation import sample_times, simulate_measurement


@pytest.mark.parametrize("damping", [0.01, 0.1, 0.9])
def test_fit_oscillator_recovers_exact_parameters_without_noise(damping):
    """With perfect data, the fit has no reason to be wrong.

    Given a measurement without noise, with small, typical or large damping,

    When the oscillator is fitted,

    Then the parameters should be the ones used in the simulation
    """
    times = sample_times(duration=2, sampling_rate=100)
    positions = simulate_measurement(
        times, frequency=5, damping=damping, amplitude=3, noise=0, seed=1
    )
    result = fit_oscillator(times, positions, initial_frequency=6)
    assert result.frequency == pytest.approx(5)
    assert result.damping == pytest.approx(damping)
    assert result.amplitude == pytest.approx(3)


def test_fit_oscillator_uncertainty_matches_repeated_measurements():
    """The uncertainty must tell how much a repeated result would change.

    Given 200 measurements that differ only in their random errors,

    When each one is fitted,

    Then the spread of the results should be close to the uncertainty
    """
    times = sample_times(duration=2, sampling_rate=20)
    frequencies = []
    dampings = []
    amplitudes = []
    for seed in range(200):
        positions = simulate_measurement(
            times, frequency=3, damping=0.1, amplitude=1, noise=0.05, seed=seed
        )
        result = fit_oscillator(times, positions, initial_frequency=3.5)
        frequencies.append(result.frequency)
        dampings.append(result.damping)
        amplitudes.append(result.amplitude)

    # the spread and the uncertainty are both estimates from noisy data, so
    # they are never identical: a difference of 30% is accepted
    spread = statistics.stdev(frequencies)
    assert result.frequency_error == pytest.approx(spread, rel=0.3)
    spread = statistics.stdev(dampings)
    assert result.damping_error == pytest.approx(spread, rel=0.3)
    spread = statistics.stdev(amplitudes)
    assert result.amplitude_error == pytest.approx(spread, rel=0.3)


@pytest.mark.parametrize("growth", [0, 1])
def test_fit_oscillator_rejects_oscillation_without_damping(growth):
    """A damped oscillator must lose amplitude.

    Given an oscillation with an amplitude that is constant or grows,

    When the oscillator is fitted,

    Then a ValueError should say that the damping cannot be estimated
    """
    times = sample_times(duration=2, sampling_rate=20)
    positions = []
    for time in times:
        # growth 0 keeps the amplitude constant, growth 1 makes it increase
        amplitude = 1 + growth * time
        positions.append(amplitude * math.cos(2 * math.pi * time))
    with pytest.raises(ValueError, match="damping cannot be estimated"):
        fit_oscillator(times, positions, initial_frequency=1)


def test_fit_oscillator_rejects_critically_damped_motion():
    """The model is valid only for a system that oscillates.

    Given a critically damped motion, which never oscillates,

    When the oscillator is fitted,

    Then a ValueError should say that the damping cannot be estimated
    """
    times = sample_times(duration=2, sampling_rate=20)
    omega = 2 * math.pi
    positions = []
    for time in times:
        positions.append((1 + omega * time) * math.exp(-omega * time))
    with pytest.raises(ValueError, match="damping cannot be estimated"):
        fit_oscillator(times, positions, initial_frequency=1)


@pytest.mark.parametrize(
    "times, positions, initial_frequency, message",
    [
        ([0, 0.1, 0.2, 0.3], [1, 0.8, 0.3], 1, "same length"),
        ([0, 0.1, 0.2], [1, 0.8, 0.3], 1, "at least 4 points"),
        ([0, 0.1, 0.2, 0.3], [1, 0.8, 0.3, -0.3], 0, "must be positive"),
        ([0, 0.1, 0.2, 0.3], [1, 0.8, 0.3, -0.3], -1, "must be positive"),
    ],
)
def test_fit_oscillator_rejects_invalid_input(
    times, positions, initial_frequency, message
):
    """Wrong data must stop the fit instead of giving a false result.

    Given one wrong input and the other ones valid,

    When the oscillator is fitted,

    Then a ValueError should explain which input is wrong
    """
    with pytest.raises(ValueError, match=message):
        fit_oscillator(times, positions, initial_frequency)
