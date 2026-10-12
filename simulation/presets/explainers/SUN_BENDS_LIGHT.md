# Starlight at the Sun's limb

A ray of light that passes the Sun at its radius, R_sun = 6.957 × 10^8 m, is bent. Two
calculations give two values, and the 1919 eclipse and VLBI measure which one the sky shows.

- Soldner's Newtonian value, 2GM/(c² b), 0.8756 arcseconds. Newton's law applied to a particle
  moving at c; the ray is treated as a massive body.
- The null orbit of the Schwarzschild metric, 4GM/(c² b) to first order, 1.7512 arcseconds. The
  ray's path obeys d²u/dφ² + u = 3GM u²/c², with u = 1/r. The engine integrates it by the Runge–Kutta
  step of Tier 15b, in v = b u, which keeps the numbers of order one.

The second-order term, (15π/4)(GM/c²b)², is 1.1 × 10⁻⁵ arcseconds: far below the others, and not
what the 1919 plates could see. The integrator's error, by step doubling, is 2 × 10⁻⁸ arcseconds,
an estimate labelled as such.

## The measurements, in standard uncertainties

- Sobral, 1919: 1.98 ± 0.12 arcseconds. The run is 1.9σ below it; Soldner is 9.2σ below.
- Príncipe, 1919: 1.61 ± 0.30 arcseconds. The run is 0.5σ above it; Soldner is 2.5σ below. This
  plate alone does not exclude Soldner at 3σ.
- VLBI, the deflection (1 + γ)/2 × 1.7505 with γ = 0.99983 ± 0.00045: 1.75035 ± 0.00039
  arcseconds. The run is 2.2σ above it; Soldner is 2243σ below.

Both theories' values sit beside each measurement in the preset's evidence. Agreement is within
3σ, disagreement beyond 5σ (A0.40).

## Where the numbers differ from the brief

The brief gives the general-relativistic value as 1.7505 arcseconds. At the IAU radius, 6.957 × 10^8 m,
the closed form gives 1.7512 arcseconds. The brief's figure corresponds to a radius of about
6.960 × 10^8 m, which is the older nominal value. The VLBI measurement is taken as the brief gives it,
so the run sits 2.2σ above it. The choice of radius is the one open point.
