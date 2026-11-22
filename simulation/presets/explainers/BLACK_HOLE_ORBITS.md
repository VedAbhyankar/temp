# A black hole's orbits

A black hole of 10 solar masses has a Schwarzschild radius r_s = 2GM/c², 29.5 km. Three radii
mark its orbits.

- The photon sphere, at 1.5 r_s = 44.3 km: the largest radius at which light goes round in a circle.
- The innermost stable circular orbit (ISCO), at 3 r_s = 88.6 km: the smallest radius at which a
  massive body keeps a circle. Inside it, no circle is stable, and the orbit plunges.
- The orbit in this preset has its periapsis at 4 r_s = 118 km, outside the ISCO.

The proofs of the two radii are exact (physics/relativity/general/radii.py). The ISCO is the minimum of
λ(x) = x²/(2x − 3), the angular momentum that makes x a circular orbit: its derivative changes sign
from negative to positive at x = 3, and λ(3) = 3. The photon sphere is the maximum of (1 − 1/x)/x²,
where its derivative changes sign from positive to negative at x = 3/2.

The start is at periapsis, 4 r_s from the hole and moving at right angles to the radius, with Newton's
speed for an ellipse of eccentricity 0.7: semi-major axis 4 r_s / 0.3 = 13.3 r_s, apoapsis 22.7 r_s.
The eccentricity and the semi-major axis are those of Newton's ellipse through this state; they fix the
angular momentum per unit mass, L² = GM a(1 − e²), so λ = L²/(c² r_s²) = a(1 − e²)/(2 r_s) = 3.4, just
above the ISCO's 3. Newton's ellipse precesses by nothing. The Schwarzschild orbit, integrated from the
same state with Runge–Kutta of order 4, is not that ellipse: with Ê² = V(4) = 0.909 it swings between
4 r_s and 5.25 r_s, the second root of V(x) = Ê². Its periapsis advances by 259.09° a revolution, that
is, the angle swept from one periapsis to the next is 360° + 259.09°, the same at 2000 and at 4000 steps
a revolution. The first-order
formula 6πGM/(c² a(1 − e²)) gives 79.41°: at 4 r_s the higher orders dominate.

The scene integrates Newton's law, so its orbit is the ellipse; the precession is the engine's run.

## The plunge

A particle released at 2.9 r_s with no radial speed and λ = L²/(c² r_s²) = 2.99, just below the ISCO's 3
(L = 1.729 c r_s per unit mass, so it moves at first sideways only), has no barrier between it
and the horizon: V(x) rises everywhere, so the fall is open. Its energy is Ê² = V(2.9) = 0.888, Ê = 0.942.
In units of r_s/c, the run (physics/relativity/general/plunge.py, RK4 in σ = cτ/r_s, step 10⁻⁴) gives:

- To x = 1.1 r_s: proper time 55.025, coordinate time 86.77, 2.33 turns.
- To x = 1.01 r_s: proper time 55.133, coordinate time 89.39, 2.35 turns.
- To x = 1.001 r_s: proper time 55.143, coordinate time 91.72, 2.36 turns.
- To the horizon, x = 1: proper time 55.144 (Simpson's rule after x = x0 − s², 2000 panels). Its error
  is about 5 × 10⁻⁸, from the rounding of Ê² − V(x) near the start, where the two nearly cancel; the
  estimate from 1000 panels, 3 × 10⁻⁹, counts Simpson's truncation alone and is no bound. Every figure
  here is an estimate computed in floats.

The proper time stays finite and the particle reaches the horizon in 55.14 r_s/c, about 5.4 ms for a
10 solar-mass hole (r_s/c = 98 μs). A radial fall from rest at 2.9 r_s, with λ = 0, takes in closed
form σ = x0^{3/2}[√(y(1 − y)) + arccos √y], y = 1/x0, that is 7.01 r_s/c to the horizon. The plunge takes
eight times longer: at 2.9 r_s, V'(2.9) = 5.4 × 10⁻⁴, so the particle creeps off the nearly flat top of
the potential before it falls, and it winds 2.36 turns meanwhile. The coordinate time does not: dt/dx = 1/(1 − 1/x) near the horizon,
so t ≈ −ln(x − 1) and each decade of x − 1 adds about 2.3 to t, the run's 2.33. The run stops at x_stop
and reports the divergence in its stop reason.
