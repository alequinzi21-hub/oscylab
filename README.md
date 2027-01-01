# oscylab

Python package to study a damped harmonic oscillator (underdamped second-order system) and plan its measurement before running the experiment. Project for the Software and Computing for Applied Physics course.



\## Installation



Requires Python 3.11 or newer.



```

git clone https://github.com/alequinzi21-hub/oscylab.git

cd oscylab

python -m pip install .

```

## The physical system

A damped harmonic oscillator is pulled back to its equilibrium by a force
proportional to the displacement, and slowed down by a friction proportional
to the velocity. A mass on a spring, a pendulum with small oscillations and
an RLC circuit all follow the same equation:

$$x'' + 2 \zeta \omega_0 x' + \omega_0^2 x = 0$$

Two quantities describe the system:

- the **natural frequency** $f$, with $\omega_0 = 2 \pi f$, is the frequency
  of the oscillation without friction;
- the **damping ratio** $\zeta$, a number without unit, tells how strong the
  friction is.

The damping ratio decides the kind of motion:

| Damping ratio | Name | Motion after the release |
|---|---|---|
| $0 < \zeta < 1$ | Underdamped | Oscillates while it fades out |
| $\zeta = 1$ | Critically damped | Returns to equilibrium without oscillating |
| $\zeta > 1$ | Overdamped | Returns more slowly, without oscillating |

### Model and assumptions

This package studies only the underdamped case. The model assumes that:

- the oscillator is released from rest at the position $A$;
- no external force acts after the release;
- the natural frequency and the damping ratio do not change with time.

The exact solution is then

$$x(t) = A e^{-\zeta \omega_0 t} \left( \cos \omega_d t + \frac{\zeta \omega_0}{\omega_d} \sin \omega_d t \right)$$

where $\omega_d = \omega_0 \sqrt{1 - \zeta^2}$ is the angular frequency of
the damped oscillation.

## Compute the ideal motion

The function `free_response` computes $x(t)$, the signal that a sensor
without noise would record:

```python
from oscylab.system import free_response

position = free_response(time=1, frequency=1, damping=0.1, amplitude=1)
print(round(position, 3))  # 0.532
```

After one second, about one oscillation, the position is 53% of the initial
one.

| Parameter | Meaning | Valid values |
|---|---|---|
| `time` | Time $t$ after the release, in seconds | Zero or more |
| `frequency` | Natural frequency $f$, in hertz | Positive |
| `damping` | Damping ratio $\zeta$ | Between 0 and 1, excluded |
| `amplitude` | Position $A$ at the release | Positive |

All the parameters are required: there are no default values. The result has
the same unit as `amplitude`. A `ValueError` is raised if `frequency`,
`damping` or `amplitude` is not valid.

## Simulate a measurement

A real sensor never reads the ideal motion: every reading has a small random
error. The module `oscylab.simulation` creates measurements of this kind, to
study how noise affects the results before doing a real experiment.

```python
from oscylab.simulation import sample_times, simulate_measurement

times = sample_times(duration=2, sampling_rate=20)
positions = simulate_measurement(
    times, frequency=1, damping=0.1, amplitude=1, noise=0.05, seed=42
)
print(len(positions))  # 40
print([round(position, 3) for position in positions[:4]])
# [0.993, 0.943, 0.811, 0.647]
```

The sensor reads 40 positions, one every 0.05 seconds. The first is 0.993
instead of 1 because of the noise.

| Function | What it does |
|---|---|
| `sample_times` | Chooses when to measure, from zero and at a constant rate |
| `add_noise` | Adds random errors to a list of positions |
| `simulate_measurement` | Computes the ideal motion and adds the noise to it |

These parameters are added to those of `free_response`:

| Parameter | Meaning | Valid values |
|---|---|---|
| `duration` | Length of the measurement, in seconds | Positive |
| `sampling_rate` | Number of points measured every second | Positive |
| `noise` | Standard deviation of the errors, in the unit of `amplitude` | Zero or more |
| `seed` | Number that selects the random errors | Any integer |

All the parameters are required: there are no default values. A `ValueError`
is raised if a value is not valid.

### Noise model

The errors are drawn from a Gaussian distribution with mean zero and standard
deviation `noise`. This is a good choice when the error is the sum of many
small and independent disturbances. The model assumes that:

- the error of each point is independent of the others;
- the size of the noise is the same during the whole measurement;
- the sensor has no systematic error.

### Repeatable results

The errors come from the pseudorandom generator of Python: they behave
statistically like real noise, but they are fully determined by `seed`. The
same seed always gives the same measurement, so a result can be reproduced.
To simulate independent measurements, use a different seed for each one.

## Estimate the parameters from a measurement

In a real experiment the frequency and the damping are unknown: the sensor
measures only the positions. The function `fit_oscillator` estimates the
parameters of the oscillator from these positions, and tells how uncertain
each estimate is.

This example uses a simulated measurement, so the true values are known and
the result can be checked. With a real sensor, `times` and `positions` are the
lists of the measured values.

```python
from oscylab.identification import fit_oscillator
from oscylab.simulation import sample_times, simulate_measurement

times = sample_times(duration=2, sampling_rate=20)
positions = simulate_measurement(
    times, frequency=1, damping=0.1, amplitude=1, noise=0.05, seed=42
)

result = fit_oscillator(times, positions, initial_frequency=1.2)
print(round(result.frequency, 3), round(result.frequency_error, 3))
# 0.996 0.003
print(round(result.damping, 3), round(result.damping_error, 3))
# 0.094 0.004
```

The estimated damping is 0.094 ± 0.004, and the true value is 0.1. The
difference is less than 2 uncertainties, so the two values agree: with
Gaussian noise, 99.7% of the estimates are within 3 uncertainties of the true
value.

| Parameter | Meaning | Valid values |
|---|---|---|
| `times` | Times of the measurement, in seconds after the release | At least 4 |
| `positions` | Measured positions, from the equilibrium | One for each time |
| `initial_frequency` | Approximate frequency, in hertz | Positive |

All the parameters are required: there are no default values. A good
`initial_frequency` is 1 divided by the time between two peaks. It does not
need to be precise: in our trials, values from one third to three times the
true frequency gave the correct result.

The function returns a `FitResult` with these attributes:

| Attribute | Meaning | Uncertainty |
|---|---|---|
| `frequency` | Natural frequency $f$, in hertz | `frequency_error` |
| `damping` | Damping ratio $\zeta$ | `damping_error` |
| `amplitude` | Position $A$ at the release | `amplitude_error` |

The function stops with an error in these cases:

| Error | When |
|---|---|
| `ValueError` | A parameter is not valid |
| `ValueError` | The estimated damping is below 0.001 or above 0.999 |
| `RuntimeError` | The search does not find a solution |

The second case means that the data do not show a damped oscillation, or that
they are not enough to estimate the damping.

### How the fit works

The positions are enough because each parameter changes the curve $x(t)$ in a
different way: $A$ sets its starting point, $f$ sets how close the peaks are
and $\zeta$ sets how fast they become lower.

The fit tries many values of the three parameters and chooses the curve
closest to the data, the one with the smallest sum of squared distances from
the measured positions (least squares). The search is done by the function
`curve_fit` of SciPy.

The uncertainties are computed from the distances between the data and this
curve, so the size of the noise does not need to be known.

Velocity and acceleration are not used: computing them from noisy positions
would make the noise much larger.

### Limits of the estimate

The fit gives correct results only if the data follow the assumptions of the
model and of the noise described above. In some cases the result is wrong, but
no error is raised:

- **Shifted positions.** If the sensor does not read zero at the equilibrium,
  subtract that value from all the positions before the fit.
- **Constant signal.** If the oscillator does not move, the result has no
  meaning.

Two more limits:

- Four points are the minimum for the calculation, but they do not guarantee a
  good precision.
- The mass, the spring constant and the friction cannot be found separately,
  but only combined in $f$ and $\zeta$.

\## Status



Work in progress.

