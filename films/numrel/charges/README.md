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

In the first quarter unit the momentum follows Coulomb's impulse on the bare mass (ratio 0.9950 at t = 0.25). Then two fields answer, each after its light-crossing time. The cloud's own field adds the electromagnetic mass of a rigid charged cloud, 4U/3 = 0.4331 for this kernel (Lorentz 1904; U its electrostatic self-energy), within 2R. The partner's induction field -q2 a2(t - d) / (4 pi d) arrives after d: the Darwin term, which adds q^2 / (4 pi d) = 0.100 to the inertia once established. From t = 5 to 10 the run gains momentum at 0.00852, the model of a rigid cloud with both terms at 0.00867 (-1.7 %; the model ramps the self-field linearly over 2R, an estimate of its transient). At h = R/16 the momentum at t = 10 is 0.08484 against 0.08473 at h = R/8: the grid's share is 0.13 %. See pull.svg.

## Radiation of the oscillating dipole (q = +-1, R = 2, released 1 apart)

Period 30.26, so omega = 0.2076 and omega R = 0.415. Larmor's power from the bodies' own d''(t) (d = q (z0 - z1)), times the clouds' form factor squared (0.9844), against the flux of E x B through spheres, both summed over whole half-periods at the retarded time t - r:

| radius | flux energy | Larmor x F^2 | ratio |
|---|---|---|---|
| 8 | 2.4788e-03 | 2.5493e-03 | 0.9723 |
| 12 | 1.9184e-03 | 1.9583e-03 | 0.9796 |
| 16 | 1.9244e-03 | 1.9583e-03 | 0.9827 |

The ratio rises toward 1 with the radius: the near zone's energy, which a decaying oscillation does not return in full over the window, is the shortfall at small r (an estimate). See larmor.svg.

