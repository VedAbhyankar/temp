# Tier 15c: light

## Trigger

Tier 15b's geodesics have no null orbit. The only value the engine could state for a ray grazing
the Sun was Soldner's (1801): a massive particle at speed c under Newton's law, 2GM/(c² b) =
0.8756 arcseconds at b = R_sun = 6.957 × 10^8 m. Measured values: Sobral 1.98 ± 0.12 and Príncipe
1.61 ± 0.30 arcseconds (Dyson, Eddington and Davidson, Phil. Trans. R. Soc. A 220, 291, 1920,
DOI 10.1098/rsta.1920.0009); VLBI, (1 + γ)/2 × 1.7505 with γ = 0.99983 ± 0.00045 (Lambert and
Le Poncin-Lafitte, A&A 499, 331, 2009, DOI 10.1051/0004-6361/200911714). Soldner disagrees with
Sobral and VLBI beyond 5σ; it agrees with Príncipe at 2.5σ, so that plate alone does not exclude it.

## The null orbit

With L = bc, u = 1/r obeys d²u/dφ² + u = 3GM u²/c² (Einstein 1915; Weinberg 1972, §8.7), with the
first integral (du/dφ)² = 1/b² − u² + r_s u³. With v = b u, the equation is d²v/dφ² + v = ε v²,
ε = 3GM/(c² b), v(0) = 0, v'(0) = 1. The ray comes in along v = sin φ and leaves at φ = π + δ.
The engine integrates it with Tier 15b's Runge–Kutta step (`engine/tier15b_geodesics/orbit.rk4_step`,
with k = 0) and places the crossing by the cubic Hermite interpolant of v with the step's end slopes.

Results at b = R_sun (IAU 2015 nominal R_sun, GM_sun = 1.32712440018 × 10^20 m³/s²):

- the run, at h/2 of 4000 steps per radian: δ = 1.751201 arcseconds;
- the step-doubling estimate of its error: 1.9 × 10⁻⁸ arcseconds (an estimate, A15c.2);
- the first-order closed form 4GM/(c² b): 1.751190 arcseconds;
- the second-order term (15π/4)(GM/c²b)²: 1.09 × 10⁻⁵ arcseconds.

The run is the closed form plus the second-order term, to 3 × 10⁻⁷ arcseconds.

## Open point

The brief gives the general-relativistic value as 1.7505 arcseconds. The closed form at the IAU
radius is 1.7512; 1.7505 corresponds to a radius of about 6.960 × 10^8 m. The VLBI value is taken as
the brief gives it, so the run sits 2.2σ above it. The radius is for the owner to choose.

## Not yet checked

The γ value and the 1919 figures are as the brief gives them: the DOIs resolve (Crossref), the
volumes and pages match, but the numbers were not read in the papers' text.
