"""Estimate the parameters of an oscillator from a measurement."""

import math
from dataclasses import dataclass

from scipy.optimize import curve_fit

from oscylab.system import free_response


@dataclass(frozen=True)
class FitResult:
    """Collect the estimated parameters with their uncertainties.

    Attributes
        frequency : natural frequency (without damping), in hertz.
        damping : damping ratio, between 0 and 1.
        amplitude : position at the release, in the unit of the positions.
        frequency_error : standard uncertainty of frequency, in hertz.
        damping_error : standard uncertainty of damping.
        amplitude_error : standard uncertainty of amplitude.
    """

    frequency: float
    damping: float
    amplitude: float
    frequency_error: float
    damping_error: float
    amplitude_error: float


def _model(times, frequency, damping, amplitude):
    """Describe the curve that the fit looks for in the measured data.

    Parameters
        times : times of the measurement, in seconds.
        frequency : natural frequency (without damping), in hertz.
        damping : damping ratio, between 0 and 1.
        amplitude : position at the release.

    Returns
        The list of ideal positions, one for each time.
    """
    # curve_fit needs all the positions at once, free_response gives one
    positions = []
    for time in times:
        positions.append(free_response(time, frequency, damping, amplitude))
    return positions


def fit_oscillator(times, positions, initial_frequency):
    """Estimate frequency, damping and amplitude from noisy positions.

    The estimate is the curve closest to the data: the one with the smallest
    sum of squared distances from the measured positions (least squares).

    Parameters
        times : times of the measurement, in seconds from the release.
        positions : measured from the equilibrium, one for each time.
        initial_frequency : approximate frequency, in hertz.

    Returns
        A FitResult with the parameters and their uncertainties.

    Raises
        ValueError if times and positions have different lengths, if there
        are fewer than 4 points, if initial_frequency is not positive, or
        if the damping cannot be estimated.
        RuntimeError if the fit does not converge.
    """
    if len(times) != len(positions):
        raise ValueError(
            "times and positions must have the same length, "
            f"but are {len(times)} and {len(positions)}"
        )
    # 3 points are just enough to find 3 parameters: one more is needed to
    # see how far the data are from the curve, and so estimate the errors
    if len(times) < 4:
        raise ValueError(f"at least 4 points are needed, but are {len(times)}")
    if initial_frequency <= 0:
        raise ValueError(
            f"initial_frequency must be positive, but is {initial_frequency}"
        )

    # the order is frequency, damping, amplitude, as in _model; the search
    # starts from a small damping and from the highest measured position
    initial_values = [initial_frequency, 0.1, max(positions)]

    # the limits are the values that free_response accepts
    lower_limits = [0, 0, 0]
    upper_limits = [math.inf, 1, math.inf]
    values, covariance = curve_fit(
        _model,
        times,
        positions,
        p0=initial_values,
        bounds=(lower_limits, upper_limits),
    )
    frequency, damping, amplitude = values.tolist()

    # the fit searches the damping only between 0 and 1: if it stops close
    # to one of these limits, it was blocked and the value is not reliable
    if damping < 0.001 or damping > 0.999:
        raise ValueError("the damping cannot be estimated from these data")

    # the diagonal of the covariance matrix holds the squared uncertainties
    return FitResult(
        frequency=frequency,
        damping=damping,
        amplitude=amplitude,
        frequency_error=math.sqrt(covariance[0][0]),
        damping_error=math.sqrt(covariance[1][1]),
        amplitude_error=math.sqrt(covariance[2][2]),
    )
