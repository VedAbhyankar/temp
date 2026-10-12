# A black hole's orbits

A black hole of 10 solar masses has a Schwarzschild radius r_s = 2GM/c², 29.5 km. Three radii
mark its orbits.

- The photon sphere, at 1.5 r_s = 44.3 km: the largest radius at which light goes round in a circle.
- The innermost stable circular orbit (ISCO), at 3 r_s = 88.6 km: the smallest radius at which a
  massive body keeps a circle. Inside it, no circle is stable, and the orbit plunges.
- The orbit in this preset has its perihelion at 4 r_s = 118 km, outside the ISCO.

The proofs of the two radii are exact (engine/tier15b_geodesics/radii.py). The ISCO is the minimum of
λ(x) = x²/(2x − 3), the angular momentum that makes x a circular orbit: its derivative changes sign
from negative to positive at x = 3, and λ(3) = 3. The photon sphere is the maximum of (1 − 1/x)/x²,
where its derivative changes sign from positive to negative at x = 3/2.

The orbit has eccentricity 0.7, so its semi-major axis is 4 r_s / 0.3 = 13.3 r_s, and its angular
momentum parameter is λ = 3.4, just above the ISCO's 3. Newton's ellipse of these elements precesses by
nothing. The Schwarzschild orbit, integrated from the same perihelion state with Runge–Kutta of order 4,
precesses by 259.09° a revolution, the same at 2000 and at 4000 steps a revolution. The first-order
formula 6πGM/(c² a(1 − e²)) gives 79.41°: at 4 r_s the higher orders dominate.

The scene integrates Newton's law, so its orbit is the ellipse; the precession is the engine's run.

## The plunge

A particle released at rest at 2.9 r_s with λ = 2.99, just below the ISCO's 3, has no barrier between it
and the horizon: V(x) rises everywhere, so the fall is open. Its energy is Ê² = V(2.9) = 0.888, Ê = 0.942.
In units of r_s/c, the run (engine/tier15b_geodesics/plunge.py, RK4 in σ = cτ/r_s, step 10⁻⁴) gives:

- To x = 1.1 r_s: proper time 55.025, coordinate time 86.77, 4.02 turns.
- To x = 1.01 r_s: proper time 55.133, coordinate time 89.39, 4.07 turns.
- To x = 1.001 r_s: proper time 55.143, coordinate time 91.72, 4.08 turns.
- To the horizon, x = 1: proper time 55.144 (Simpson's rule after x = x0 − s², 2000 panels, the
  estimate 3 × 10⁻⁹ from 1000 panels).

The proper time stays finite and the particle reaches the horizon in 55.14 r_s/c, about 5.4 ms for a
10 solar-mass hole (r_s/c = 98 μs). The coordinate time does not: dt/dx = 1/(1 − 1/x) near the horizon,
so t ≈ −ln(x − 1) and each decade of x − 1 adds about 2.3 to t, the run's 2.33. The run stops at x_stop
and reports the divergence in its stop reason.
