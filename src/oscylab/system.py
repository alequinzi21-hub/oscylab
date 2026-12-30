"""Physics of an underdamped harmonic oscillator."""

import math


def free_response(time, frequency, damping, amplitude):
    """Return the position of a damped oscillator released from rest.

    Parameters
        time : time after the release, in seconds.
        frequency : natural frequency (without damping), in hertz.
        damping : damping ratio, between 0 and 1.
        amplitude : position at the release.

    Returns
        The position at the given time, in the same unit as amplitude.

    Raises
        ValueError if frequency or amplitude is not positive, or if
        damping is not between 0 and 1.
    """
    if frequency <= 0:
        raise ValueError(f"frequency must be positive, but is {frequency}")
    if not 0 < damping < 1:
        raise ValueError(f"damping must be between 0 and 1, but is {damping}")
    if amplitude <= 0:
        raise ValueError(f"amplitude must be positive, but is {amplitude}")

    natural_omega = 2 * math.pi * frequency
    decay_rate = damping * natural_omega

    # damping makes the oscillation slower than the natural one
    damped_omega = natural_omega * math.sqrt(1 - damping**2)
    envelope = amplitude * math.exp(-decay_rate * time)
    phase = damped_omega * time

    # this weight gives zero velocity at the release
    sine_weight = decay_rate / damped_omega

    return envelope * (math.cos(phase) + sine_weight * math.sin(phase))
