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

## The Shapiro delay

The signal's round trip past the Sun is delayed (Shapiro 1964, Phys. Rev. Lett. 13, 789; the citation is UNVERIFIED, the Crossref lookup failed).
The first-order form, from Weinberg (1972, §8.7) and Will (2014, §3.4), is
Δt = (1 + γ)(2GM/c³) ln(4 r_E r_P/b²) for the round trip, with r_E and r_P the Sun-centred radii of Earth and
the probe at superior conjunction, and b the impact parameter.

The integral, engine/tier15c_light/shapiro.py: the null geodesic's coordinate time, c dt/dr =
1/[(1 − r_s/r) sqrt(1 − b²(1 − r_s/r)/r²)], from the turning point r0 (the root of r0³ − b² r0 + b² r_s = 0,
r0 ≈ b − r_s/2) out to the radius, less the flat straight line sqrt(R² − b²) for the same b and R. The root at
r0 is removed by r = r0 + X²t², which leaves the integrand smooth on [0, 1]: the polynomial factor r − r0 is
exact, so the integrand is 2X r^{3/2}/[(1 − r_s/r) sqrt(Q)], Q = r² + r r0 + r0² − b². Simpson's rule, 4000
intervals; the value changes by under 10⁻⁶ m from 2000 intervals to 4000.

Per leg, the integral agrees with r_s [ln((R + sqrt(R² − b²))/b) + 1/2] to 0.06 m at 1 AU and 0.03 m at 6 AU.
The 1/2 is the constant: the integral's delay is the first-order log plus 2r_s/c = 4GM/c³ = 1.97 × 10⁻⁵ s for
the round trip, 7.7 % of the delay at Cassini's geometry. This constant is a convention of the flat reference:
the integral compares against a straight line at the same Schwarzschild (areal) radii, and the first-order
closed form does not. It is not yet derived as the coordinate change to the harmonic radii; the owner should decide
which reference the Shapiro comparison is to use. Until then the run is reported under both conventions.

Results at superior conjunction, Earth at 1 AU, the probe at 6 AU (taken from the brief, unverified), b = 1.6 R_sun:

- the integrated round trip: 275.426 μs;
- the first-order closed form: 255.724 μs; with the constant, 275.426 μs;
- the test's declared error: 1 × 10⁻⁹ s; the residual against the analytic per-leg form, 6 × 10⁻¹⁰ s.

## Cassini

Bertotti, Iess and Tortora (2003), Nature 425, 374, Crossref-verified (title, volume 425, pages 374–376). The value
γ − 1 = (2.1 ± 2.3) × 10⁻⁵ is taken from the brief; the paper's text was not read, so it is UNVERIFIED.

The run's γ − 1, with the constant convention: 2.3 × 10⁻⁶, which is −0.8σ from Cassini. With the first-order
closed form alone: γ − 1 = 0.154, about 6700σ off. The comparison therefore depends on the convention in the
line above, and the constant convention is the one that reproduces GR at all; the first-order alone is shown to
make the point, not as a verdict on GR.

The preset SHAPIRO_DELAY_CASSINI is a data record in engine/tier15c_light/shapiro.py (the geometry, the
reference value and its σ); it is not yet a Scene preset in simulation/presets/, and the sandbox controls for it
are not built.

## Not yet checked

The Cassini value, the probe's distance (6 AU) and the ray's grazing radius (1.6 R_sun) are from the brief.
The constant's derivation as a coordinate change is open. The Cassini γ comparison is at σ = 2.3 × 10⁻⁵, and the
run's residual of 2 × 10⁻⁶ in γ is inside it.
