# Tier 15c: light

## Trigger

Tier 15b's geodesics have no null orbit. The only value the engine could state for a ray grazing
the Sun was Soldner's (1801): a massive particle at speed c under Newton's law, 2GM/(c² b) =
0.8756 arcseconds at b = R_sun = 6.957 × 10^8 m. Measured values: Sobral 1.98 ± 0.12 and Príncipe
1.61 ± 0.30 arcseconds (Dyson, Eddington and Davidson, Phil. Trans. R. Soc. A 220, 291, 1920,
DOI 10.1098/rsta.1920.0009); VLBI, γ = 0.99983 ± 0.00045 (Lambert and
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
- the step-doubling estimate of its error: 1.9 × 10⁻⁸ arcseconds (an estimate, A15b.4);
- the first-order closed form 4GM/(c² b): 1.751190 arcseconds;
- the second-order term (15π/4)(GM/c²b)²: 1.09 × 10⁻⁵ arcseconds.

The run is the closed form plus the second-order term, to 2.0 × 10⁻⁷ arcseconds. The third-order
term is of order 10⁻¹⁰ arcseconds, so the gap is the floating-point floor (some 25 000 steps, each
rounded near 10⁻¹⁶ of π), ten times the step-doubling estimate: the run's error is stated as 2 × 10⁻⁷
arcseconds, an estimate.

## VLBI: γ, like with like

VLBI measures γ, the factor in δ = (1 + γ)/2 × 4GM/(c² b) to first order. The run is set beside it
through its own γ, 2(δ − δ₂)/δ₁ − 1 (`deflection.ppn_gamma`), with δ₁ and δ₂ the first- and
second-order terms at the run's radius, so no radius enters: the run's γ is 1.0000002 ± 0.0000002,
0.4σ above 0.99983 ± 0.00045; Soldner's γ is 0, 2222σ below. As a deflection at the IAU radius the
same comparison reads (1 + γ)/2 × 1.751190 + 0.000011 = 1.75105 ± 0.00039 arcseconds, with the run
at 1.75120, 0.4σ above. The earlier 2.2σ came from setting the run at 6.957 × 10^8 m against
(1 + γ)/2 × 1.7505, a value for a radius near 6.960 × 10^8 m.

## Assumptions

Tier 15b's hold. The ray is a test body in the static, spherical Sun's field (A15b.1, A15b.2); the
run's error is the step-doubling estimate, labelled as such (A15b.4), with the floating-point floor
above it stated in the results.

## Not yet checked

The γ value and the 1919 figures are as the brief gives them, unverified: the DOIs resolve
(Crossref), the titles, volumes and pages match, but the numbers were not read in the papers' text.
