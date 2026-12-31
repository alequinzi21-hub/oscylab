"""Simulated measurements of an underdamped harmonic oscillator."""

import random

from oscylab.system import free_response


def sample_times(duration, sampling_rate):
    """Choose when the sensor measures, at a constant sampling rate.

    Parameters
        duration : length of the measurement, in seconds.
        sampling_rate : number of points measured every second.

    Returns
        The list of times, in seconds, starting from zero.

    Raises
        ValueError if duration or sampling_rate is not positive.
    """

    if duration <= 0:
        raise ValueError(f"duration must be positive, but is {duration}")
    if sampling_rate <= 0:
        raise ValueError(
            f"sampling_rate must be positive, but is {sampling_rate}"
        )

    # the number of points must be an integer: round and not int, because
    # int cuts 28.999999999999996 (the result of 0.29 * 100) to 28, not 29
    number_of_points = round(duration * sampling_rate)
    times = []
    for point in range(number_of_points):
        times.append(point / sampling_rate)

    return times


def add_noise(positions, noise, seed):
    """Add the random errors of a sensor to the ideal positions.

    Parameters
        positions : ideal positions, without noise.
        noise : standard deviation of the noise, in the unit of positions.
        seed : integer that makes the random noise repeatable.

    Returns
        The list of noisy positions, one for each ideal position.

    Raises
        ValueError if noise is negative.
    """

    if noise < 0:
        raise ValueError(f"noise must not be negative, but is {noise}")

    # a local generator keeps the result independent of other random numbers
    # drawn in the program, so the same seed always gives the same noise
    generator = random.Random(seed)
    noisy_positions = []
    for position in positions:
        noisy_positions.append(position + generator.gauss(0, noise))

    return noisy_positions


def simulate_measurement(times, frequency, damping, amplitude, noise, seed):
    """Simulate how a noisy sensor records the motion of the oscillator.

    Parameters
        times : times of the measurement, in seconds.
        frequency : natural frequency (without damping), in hertz.
        damping : damping ratio, between 0 and 1.
        amplitude : position at the release.
        noise : standard deviation of the noise, in the unit of amplitude.
        seed : integer that makes the random noise repeatable.

    Returns
        The list of measured positions, one for each time.

    Raises
        ValueError if noise is negative or an oscillator parameter is
        not valid.
    """

    # the ideal curve is computed first, so that only add_noise is random
    ideal_positions = []
    for time in times:
        ideal_positions.append(
            free_response(time, frequency, damping, amplitude)
        )

    return add_noise(ideal_positions, noise, seed)
