# Point charges in the field solver

Maxwell's action in the Lorenz gauge with point bodies on a flat background, axisymmetric (`tools/numrel_charges.py`). Heaviside-Lorentz units, c = 1. Every figure below is read from the run files beside this README; the closed forms are checks.

## The static pull (two bodies q = +-3, kernel radius R = 2, 8 apart)

| spacing h | outer face | force | Coulomb | ratio |
|---|---|---|---|---|
| 0.5 | 40.0 | 1.141047e-02 | 1.119058e-02 | 1.01965 |
| 0.25 | 40.0 | 1.119531e-02 | 1.119058e-02 | 1.00042 |
| 0.125 | 40.0 | 1.121324e-02 | 1.119058e-02 | 1.00202 |
| 0.25 | 80.0 | 1.116361e-02 | 1.119058e-02 | 0.99759 |

The spread over h = R/8 to R/16 and over the outer face at 40 and 80 (0.3 %) is the estimate of the grid's error; h = R/4 is too coarse for the kernel (2 %).

## The pull in time (q = +-3, m = 1, R = 2, h = R/8)

In the first quarter unit the momentum follows Coulomb's impulse on the bare mass (ratio 0.9950 at t = 0.25). Then the cloud's own field, which takes the light-crossing time 2R to answer, adds its inertia: the electromagnetic mass of a rigid charged cloud, 4U/3 = 0.4331 for this kernel (Lorentz 1904; U its electrostatic self-energy). From t = 3 to 10 the impulse over the momentum is 1.4844, against m + 4U/3 = 1.4331: 3.6 % more inertia than the slow-motion rigid cloud has (an estimate; the h = R/16 run decides how much is the grid's). See pull.svg.

## Radiation of the oscillating dipole (q = +-1, R = 2, released 1 apart)

Period 30.26, so omega = 0.2076 and omega R = 0.415. Larmor's power from the bodies' own d''(t) (d = q (z0 - z1)), times the clouds' form factor squared (0.9844), against the flux of E x B through spheres, both summed over whole half-periods at the retarded time t - r:

| radius | flux energy | Larmor x F^2 | ratio |
|---|---|---|---|
| 8 | 2.4788e-03 | 2.5493e-03 | 0.9723 |
| 12 | 1.9184e-03 | 1.9583e-03 | 0.9796 |
| 16 | 1.9244e-03 | 1.9583e-03 | 0.9827 |

The ratio rises toward 1 with the radius: the near zone's energy, which a decaying oscillation does not return in full over the window, is the shortfall at small r (an estimate). See larmor.svg.

