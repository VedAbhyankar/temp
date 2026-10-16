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
