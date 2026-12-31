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

\## Status



Work in progress.

