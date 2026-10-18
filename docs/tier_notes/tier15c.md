# Tier 15c: light

## Trigger

The deflection of starlight at the limb is the preset [SUN_BENDS_LIGHT](preset:SUN_BENDS_LIGHT).

Tier 15b's geodesics have no null orbit. The only value the engine could state for a ray grazing
the Sun was Soldner's (1801): a massive particle at speed c under Newton's law, 2GM/(c² b) =
0.8756 arcseconds at b = R_sun = 6.957 × 10^8 m. Measured values: Sobral 1.98 and Príncipe 1.61
arcseconds, with probable errors of 0.12 and 0.30, standard uncertainties 0.178 and 0.445 by σ = PE/0.6745
(Dyson, Eddington and Davidson, Phil. Trans. R. Soc. A 220, 291, 1920, section 39, p. 331, read 2026-10-18;
DOI 10.1098/rsta.1920.0009); VLBI, γ = 0.99983 ± 0.00045 (Lambert and
Le Poncin-Lafitte, A&A 499, 331, 2009, DOI 10.1051/0004-6361/200911714). Soldner disagrees with
Sobral (6.2σ) and VLBI beyond 5σ; it agrees with Príncipe at 1.7σ, so that plate alone does not exclude it.

## The null orbit

With L = bc, u = 1/r obeys d²u/dφ² + u = 3GM u²/c² (Einstein 1915; Weinberg 1972, §8.7), with the
first integral (du/dφ)² = 1/b² − u² + r_s u³. With v = b u, the equation is d²v/dφ² + v = ε v²,
ε = 3GM/(c² b), v(0) = 0, v'(0) = 1. The ray comes in along v = sin φ and leaves at φ = π + δ.
The engine integrates it with Tier 15b's Runge–Kutta step (`engine/tier15b_geodesics/orbit.rk4_step`,
with k = 0) and places the crossing by the cubic Hermite interpolant of v with the step's end slopes.

Results at b = R_sun (IAU 2015 nominal R_sun; GM_sun is Tier 5's `SUN_GM`, 1.32712440041 × 10^20 m³/s², from the
IERS Conventions 2010). Every figure below is computed in floats and is an estimate:

- the run, at h/2 of 4000 steps per radian: δ = 1.751201 arcseconds;
- the step-doubling estimate of its error: 1.8 × 10⁻¹¹ arcseconds (an estimate, A15b.4);
- the first-order closed form 4GM/(c² b): 1.751190 arcseconds;
- the second-order term (15π/4)(GM/c²b)²: 1.09 × 10⁻⁵ arcseconds.

The run is the closed form plus the second-order term, to 2.5 × 10⁻¹⁰ arcseconds, the size of the third-order
term. The angle is counted as the step's index times h, so its rounding is one rounding of the product. Summed
step by step, as the branch first had it, the angle carried the rounding of some 25 000 additions, about 10⁻¹² rad,
ten times the step-doubling estimate and above it at every b (audit D1). The run's error is stated as the larger of
the step-doubling estimate and the gap to the series, 2.5 × 10⁻¹⁰ arcseconds, an estimate.

## VLBI: γ, like with like

VLBI measures γ, the factor in δ = (1 + γ)/2 × 4GM/(c² b) to first order. The run is set beside it
through its own γ, 2(δ − δ₂)/δ₁ − 1 (`deflection.ppn_gamma`), with δ₁ and δ₂ the first- and
second-order terms at the run's radius, so no radius enters: the run's γ is 1 − 2.9 × 10⁻¹⁰, an estimate,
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

A radar signal passing the Sun returns late. Shapiro (1964, Phys. Rev. Lett. 13, 789–791, DOI 10.1103/PhysRevLett.13.789, "Fourth Test of General Relativity", 28 December 1964) proposed the test; Shapiro, Ash, Ingalls et al. (1971, Phys. Rev. Lett. 26, 1132–1135, DOI 10.1103/PhysRevLett.26.1132, "Fourth Test of General Relativity: New Radar Result", 3 May 1971) reported the echoes. Crossref confirms the titles, volumes, pages and dates; the APS text is closed to us, so the content of both, the proposal and the echoes from Venus and Mercury, is unverified. To first order, at superior conjunction, the round trip is

Δt = (1 + γ)(2GM/c³) ln(4 r_E r_P/b²),

with r_E and r_P the Sun-centred radii of Earth and the probe and b the impact parameter (Weinberg 1972, §8.7;
Will 2014, §4.4.1). One way it is half that, (1 + γ)(GM/c³) ln(4 r_E r_P/b²). At Viking's geometry (r_P = 1.52
AU, b = R_sun) the round trip is 247 μs, the 250 μs order of the Viking record (Reasenberg, Shapiro, MacNeil et al. 1979, Astrophys. J. 234, L219, DOI 10.1086/183144, "Viking relativity experiment: verification of signal retardation by solar gravity"; Crossref confirms the title and volume; the 250 μs figure is unverified, the text being closed to us).

### The integral

The ray is a test body (A15b.1) in a static, spherical Sun's field (A15b.2). Along its null geodesic, in
Schwarzschild's areal radius r,

c dt/dr = 1/[(1 − r_s/r) sqrt(1 − b²(1 − r_s/r)/r²)],   dφ/dr = (b/r²)/sqrt(1 − b²(1 − r_s/r)/r²),

from the turning point r0 (the root of r0³ − b² r0 + b² r_s = 0, r0 ≈ b − r_s/2) out to each endpoint
(`engine/tier15c_light/shapiro.py`). The root at r0 is removed by r = r0 + X²t², which leaves both integrands
smooth on [0, 1]; Simpson's rule with 4000 intervals, within 2 × 10⁻¹¹ s of 2000 or 8000 intervals on the round
trip.

### The baseline

The delay is the light time less the light time of a straight baseline, and the baseline is a choice of
coordinates. To first order in r_s:

- Against the areal straight lines sqrt(r² − b²), one leg is r_s [ln((r + sqrt(r² − b²))/b) + 1/2]
  (Weinberg 1972, §8.7; the run agrees to 0.06 m at 1 AU, 0.03 m at 6 AU). The round trip is the log above
  plus 2r_s/c = 4GM/c³ = 19.70 μs.
- Against the Euclidean chord |EP| between the endpoints in isotropic coordinates ρ, with
  r = ρ(1 + r_s/4ρ)², there is no constant. Each endpoint's r exceeds its ρ by r_s/2, so the areal lines are
  Σ sqrt(ρ² − b²) + r_s. The ray is bent by δ = 2r_s/b, so the chord passes nearer the Sun than b, by
  h = r_E r_P δ/(r_E + r_P) (680 km here), and |EP| = Σ sqrt(ρ² − (b − h)²) = Σ sqrt(ρ² − b²) + bδ =
  Σ sqrt(ρ² − b²) + 2r_s. The chord exceeds the areal lines by r_s one way, which takes off the 1/2 of each leg.

Harmonic coordinates agree with isotropic ones to this order. The planetary ephemerides that reduce ranging data
use them, so the chord is the baseline the measured delays are set against. The engine's delay is the chord one:
`integrated_round_trip` takes |EP| from the endpoints' ρ and the swept angle φ_E + φ_P; `areal_round_trip`
keeps the other.

### Results

Earth at 1 AU, the probe at 6 AU, b = 1.6 R_sun (the geometry from the brief, unverified):

- the run against the isotropic chord: 255.7360 μs;
- the first-order closed form: 255.7240 μs;
- the second-order term at b, 2 × 8(GM/c²)² r_E r_P/(b²(r_E + r_P))/c: 0.0120 μs (1.8 m one way). It is the run's
  difference from the first-order closed form at b; it is not Klioner and Zschocke's enhanced term, whose sign is
  opposite (the reconciliation follows the results);
- the run less both: 1.1 × 10⁻⁴ μs, the size of the unenhanced second-order terms, (15π/4)(GM/c²)²/b ≈ 2 cm
  one way; declared as 3 × 10⁻¹⁰ s, an estimate;
- the run against the areal lines: 275.426 μs, the chord's value plus 19.70 μs to first order.

Klioner and Zschocke (2010, Class. Quantum Grav. 27, 075015, DOI 10.1088/0264-9381/27/7/075015; arXiv:1001.2133,
read in full) write the coordinate time of one leg, with R the chord between the endpoints, x1 and x0 their distances
from the Sun and d = |x1 × x0|/R the chord's distance from the Sun, as cτ = R + (1 + γ) m log[(x1 + x0 + R)/(x1 + x0 − R)]
− ½(1 + γ)² m² R(R² − (x1 − x0)²)/|x1 × x0|² + O(m³), m = GM/c² (their eq. 72). Their enhanced term is negative:
−0.012058 μs in the round trip at d = 1.112 × 10⁹ m, which lies 680 km inside b. The first-order log at d exceeds
the one at b by +0.024093 μs. The two sum to +0.012035 μs, the run's second-order term at b (0.012042 μs) to 8 ps.
Their eq. 72 with the chord's d gives 255.735793 μs against the run's 255.735969 μs, 0.18 ns apart. The sign of
the enhanced term is the sign of their eq. 72 in d; the engine's second-order term is a difference against the
b-form, and stays positive.

## Cassini

Cassini measured γ − 1 = (2.1 ± 2.3) × 10⁻⁵ (Bertotti, Iess and Tortora 2003, Nature 425, 374–376, DOI 10.1038/nature01997). The abstract, open on nature.com, prints γ = 1 + (2.1 ± 2.3) × 10⁻⁵, confirmed; the body is closed to us. Figure 1's caption names the 2002 Cassini solar conjunction; the day (June 2002), the probe's distance (6 AU) and the closest approach (1.6 R_sun) are unverified. The observable was the Doppler shift of the carrier, the rate of change of the delay,
y = d(Δt)/dt = −(1 + γ)(4GM/c³)(1/b)(db/dt) at conjunction. A constant in the delay does not enter it.

The engine's γ is derived from its metric. In isotropic coordinates Schwarzschild's spatial factor is
(1 + r_s/4ρ)⁴ = 1 + 2γ GM/(c²ρ) + O(ρ⁻²) with γ = 1 exactly (`metric_gamma`: the ratio is
1 + (3/8)(r_s/ρ) + ..., 1.0000016 at R_sun, 1 in the limit). The prediction γ − 1 = 0 is 0.91σ below Cassini's
2.1 × 10⁻⁵: it agrees.

No γ is fitted from the run's delay. The run is general relativity with γ = 1 by construction, so a fitted value
measures only what the fitting form leaves out: against the first-order log alone, the enhanced term reads as
γ − 1 = 9.3 × 10⁻⁵, four of Cassini's σ; against the areal baseline, the constant reads as γ − 1 = 0.154.

The preset [SHAPIRO_DELAY_CASSINI](preset:SHAPIRO_DELAY_CASSINI) sets the ray and the Sun in the Scene, and the
γ comparison beside it, with the run's numbers in its explainer; the record is `SHAPIRO_DELAY_CASSINI` in
`engine/tier15c_light/shapiro.py` (the geometry, the reference value and its σ). It has no sandbox controls: the
deflection preset has none to copy, so the geometry is Cassini's.

## Not yet checked

The probe's distance (6 AU), the ray's grazing radius (1.6 R_sun) and the 250 μs Viking figure are unverified. The Shapiro 1964 and 1971 and Viking 1979 texts are closed to us (APS, ADS); their metadata are confirmed. Klioner and Zschocke 2010 is read in full, and the sign of their enhanced term is settled above.
