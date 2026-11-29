# Tier 15c's light in gravity: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 7's row for Tiers 15a to 15d). It audits
what `wip/tier15c` adds beyond `wip/tier15b`, at e618a24c: `physics/relativity/general/` (`deflection.py`, `shapiro.py`),
the datasets `simulation/datasets/light_deflection.py` and `shapiro_delay.py`, the presets in
`simulation/presets/tier15c.py` with their two explainers, the three test modules and `docs/notes/tier_notes/tier15c.md`.
Tier 15b's `orbit.rk4_step`, which 15c calls, belongs to the audit of Tier 15b; `Quantity` to the Tier 0 audit.

Line numbers are those of e618a24c. The runs are scratch scripts that compare each result with the same quantity
worked to 60 digits in `decimal` (π to 60 digits, ln and √ from `decimal`).

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check (items 81 and 88); whether its comparisons decide by the ranges (item 76) and what an undecided branch does
(item 89); whether it carries dimensions; whether the law it computes is a named function; whether a truncated model
carries its model error (`docs/guides/data.md`, "A model's own error", item 72); and whether each tolerance names its
derivation. The brief's scope was read against the branch: the deflection with its next order and the PPN γ, the
Shapiro delay with its geometry, a simple lens, and the data of 1919, VLBI and Cassini.

The runs:

- The closed forms at 200 random inputs each (GM from 10¹⁴ to 10²¹ m³/s², b from 10 to 10⁹ GM/c², r_E and r_P from
  3 to 10⁴ b): `first_order_deflection`, `second_order_term`, `soldner_deflection`, `closed_form_round_trip`,
  `second_order_round_trip`, `schwarzschild_constant_round_trip`, `isotropic_radius`, `metric_gamma` and
  `turning_radius` (against one Newton step from its result in 60 digits). 1800 checks; the worst relative error is
  5.3 × 10⁻¹⁶, a few units in the last place. Every result is a bare float with no range, so none is an enclosure.
- `null_deflection` at b = 1, 1.6, 2, 5, 10, 100, 10³ and 10⁴ R_sun against the series 4x + (15π/4)x² + (128/3)x³ +
  (3465π/64)x⁴, x = GM/(c²b), in 60 digits (the series' fifth term is under 10⁻²⁴ of the first at b = R_sun). At
  every b the run exceeds the exact value by 9.65 × 10⁻¹³ rad = 1.99 × 10⁻⁷ arcseconds, against a step-doubling
  estimate of 1.85 × 10⁻⁸ arcseconds: 8 of 8 outside the declared estimate. The relative error grows with b: 1.1 ×
  10⁻⁷ at R_sun, 1.1 × 10⁻³ at 10⁴ R_sun. The same sweep with φ = n h in place of the accumulated `phi + h`: 1.6 ×
  10⁻¹⁵ rad at R_sun, 1.6 × 10⁻¹⁶ rad at 10⁴ R_sun, 6.6 × 10⁻¹⁵ rad at 10⁸ R_sun (D1).
- `null_deflection` near capture, b = 3, 2, 1.2 and 1.05 b_c (b_c = (3√3/2) r_s): δ = 0.320, 0.557, 1.519 and 2.695
  rad, step-doubling estimates under 3 × 10⁻¹³; no reference was worked for the strong field.
- `integrated_round_trip` at Cassini's stated geometry (r_E = 1 AU, r_P = 6 AU, b = 1.6 R_sun): 255.735969328 μs.
  At 2000, 8000 and 16 000 Simpson intervals it moves by −2.1 × 10⁻¹¹, −2.0 × 10⁻¹¹ and −7.3 × 10⁻¹² s from the
  4000-interval value, with no h⁴ pattern: the summation's rounding, and no part of the rule's truncation (D6).
- The same geometry in 60 digits, from the run's endpoints ρ_E, ρ_P and swept angle ψ: the chord R and its distance
  from the Sun d = ρ_E ρ_P sin ψ/R = 1.112440 × 10⁹ m, 680.4 km inside b. Klioner and Zschocke's eq. (72) with this
  chord gives 255.735792831 μs, 1.765 × 10⁻¹⁰ s below the run; the unenhanced second-order size 2(15π/4)m²/(bc),
  m = GM/c², is 1.540 × 10⁻¹⁰ s. The first-order log at the chord exceeds ln(4 r_E r_P/b²) by 2.4093 × 10⁻⁸ s at d,
  and the exact first-order log ln((ρ_E + ρ_P + R)/(ρ_E + ρ_P − R)) is 2.799 × 10⁻¹⁰ s below its form
  ln(4ρ_Eρ_P/d²) (D5).
- The two presets loaded, stepped three times, and their evidence passed through `simulation.data.compare`: the
  run agrees with Sobral, Príncipe and VLBI; Soldner disagrees with Sobral and VLBI and agrees with Príncipe; the
  metric's γ − 1 = 0 agrees with Cassini. 7 rows, each the verdict the notes state.

## 2. The findings

The verdict is one of three: holds (the result is right and the operation is clean), defect (a rule of the sweep is
broken or the result is wrong), gap (the result holds and a piece the theory or the brief uses is missing or wider than
it need be).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | deflection.py:30-44 | δ₁ = 4GM/(c²b), δ₂ = (15π/4)(GM/(c²b))², Soldner's 2GM/(c²b) | holds | the coefficients are the expansion in GM/(c²b) of the null orbit (section 4.1); 600 checks within 3.7 × 10⁻¹⁶ relative; bare floats (D2) |
| H2 | deflection.py:1-21, 80-93 | the null orbit v'' + v = εv², v = bu, ε = 3GM/(c²b), v(0) = 0, v'(0) = 1 | holds | from (du/dφ)² = 1/b² − u² + r_s u³ by differentiation; the scaling keeps v of order one; the incoming asymptote is v = sin φ at ε = 0 |
| H3 | deflection.py:47-62 | the crossing placed by the cubic Hermite interpolant with the step's end slopes | holds | the interpolant's error over a step is h⁴ max\|v''''\|/384 ≈ 10⁻¹⁷ at h = 1/8000; 80 bisections reach 2⁻⁸⁰ of the step |
| H4 | shapiro.py:1-15, 87-114 | c dt/dr and dφ/dr along the null geodesic, the root at r0 removed by r = r0 + X²t² | holds | r³ − b²r + b²r_s = (r − r0)(r² + r r0 + r0² − b²) by r0's cubic (section 4.2); each kernel derived; the integrands smooth on [0, 1] |
| H5 | shapiro.py:117-121 | ρ = (√r + √(r − r_s))²/4, the inverse of r = ρ(1 + r_s/4ρ)² | holds | √r = √ρ + r_s/(4√ρ) is a quadratic in √ρ, the larger root taken; 200 checks within 3.8 × 10⁻¹⁶ |
| H6 | shapiro.py:47-59, notes "The baseline" | the round trip against the isotropic chord has no constant; the second-order term against the b-form is +2 × 8 m² r_E r_P/(b²(r_E + r_P))/c; against the areal lines the constant is 2r_s/c | holds | derived in section 4.2 from Klioner and Zschocke's eq. (72): the log's shift from b to d, +16 m² r_E r_P/(b²(r_E + r_P)) one way, and the enhanced term −8 m² r_E r_P/(d²R) sum to +8; the run's numbers match to 10⁻¹⁵ s; the constant 4GM/c³ = 19.702 μs |
| H7 | shapiro.py:134-142 | the chord \|EP\| with 1 + cos ψ written as 2cos²(ψ/2) | holds | no cancellation at ψ near π; cos(ψ/2) = 4.34 × 10⁻³ carries 2.5 × 10⁻¹⁴ relative rounding |
| H8 | shapiro.py:151-157 | (1 + r_s/4ρ)⁴ − 1 by expm1 and log1p | holds | no cancellation; 200 checks within 2.8 × 10⁻¹⁶; the name is G2 |
| H9 | presets/tier15c.py:57-79; notes "VLBI: γ, like with like" | VLBI's γ set beside the run's γ, with no radius in the comparison | holds | VLBI measures γ, a dimensionless coefficient, so the reduction compares like with like; 7 verdicts through `compare` as the notes state them; the run's γ − 1 = 2.3 × 10⁻⁷ is D1's error |
| D1 | deflection.py:72-78 | the run's error is RK4's, of order h⁴, estimated by step doubling (A15b.4) | defect | `phi + h` accumulates the rounding of 25 000 additions: 9.65 × 10⁻¹³ rad at every b, ten times the estimate, 8 of 8 outside it. The notes' "floating-point floor", the declared 2 × 10⁻⁷ arcseconds and the run's γ = 1.0000002 in the notes, the explainer and the preset's summary are this error; with φ = n h the error is 1.6 × 10⁻¹⁵ rad and γ − 1 falls to 4 × 10⁻¹⁰. At b = 10⁴ R_sun the run is off by 0.11 % of itself |
| D2 | deflection.py:30-101; shapiro.py:39-187 | rule 1: every result a proven enclosure or a labelled estimate | defect | every function returns a bare float with no dimension; the run's error is an estimate that does not cover (D1); the preset's declared error at presets/tier15c.py:51-53 takes the gap to the series as its size, which only the series' own proof could make a bound |
| D3 | shapiro.py:66-84 | the turning point r0 by bisection on [b − r_s, b] | defect | g(b − r_s) = r_s(−b² + 3b r_s − r_s²), positive for (3√3/2) r_s < b < ((3 + √5)/2) r_s = 2.618 r_s: there the bracket holds no sign change and the bisection returns b − r_s, which is no root (at b = 2.61 r_s the root is 1.589 r_s, the return 1.61 r_s). The proven bracket is [b/√3, b], since g' = 3r² − b² vanishes at b/√3 and g(b/√3) ≤ 0 exactly when b ≥ b_c. The branches are decided on float signs (item 76) |
| D4 | deflection.py:42-43, 78, 89-90; shapiro.py:39-40, 48-49, 70-72, 89-90 | each refusal names its assumption and goes through one named check (items 81, 88) | defect | no refusal names a 15c id; capture cites A15b.1 (the test particle), a different condition; `null_orbit_sweep` refuses a ray with δ ≥ π (a loop around the photon sphere, real physics) with no id, and `null_deflection` has no capture check, so b < b_c runs 2π of φ and raises the same message |
| D5 | shapiro.py:34-37, 47-50; notes "Results"; test_tier15c_shapiro.py:24 | DECLARED_ROUND_TRIP_ERROR = 3 × 10⁻¹⁰ s, "the size of the unenhanced second-order terms" | defect | the run less (first-order closed form + second-order term) is −1.110 × 10⁻¹⁰ s, the sum of the closed form's own geometric truncation, −2.799 × 10⁻¹⁰ s (ln(4r_E r_P/b²) drops terms of order b²/r_E²), the unenhanced second order, +1.540 × 10⁻¹⁰ s, and Simpson's rounding, about 2 × 10⁻¹¹ s; the two large terms cancel in part. `closed_form_round_trip` carries no model error (item 72), and the declared figure is not derived: the geometric term grows as b², 9.8 × 10⁻¹⁰ s at b = 3 R_sun, above the declared bound |
| D6 | shapiro.py:86-103, 123-148 | Simpson's rule with 4000 intervals, "within 2 × 10⁻¹¹ s of 2000 or 8000 intervals" | defect | the delay is a difference of a light distance near 10¹² m and the chord; the summation's rounding sets a floor near 2 × 10⁻¹¹ s, seen as the non-converging changes with the interval count; no bound on Simpson's truncation is derived (rule 8) |
| D7 | shapiro.py:31-33, 160-187; presets/tier15c.py:23-25 | rule 3: measured figures in dataset records, read by the code | defect | GM_SUN = 1.32712440018 × 10²⁰ is labelled "IAU 2015 nominal"; IAU 2015 B3's nominal value is 1.3271244 × 10²⁰ exactly, and the Tier 5 record `SUN_GM` (1.32712440041 × 10²⁰ ± 3 × 10¹⁰), which the other preset reads, differs. Cassini's γ − 1 and σ are written in the engine and the σ separation is computed there (`cassini_evidence`), beside the dataset that holds the same row. R_SUN is written in three files (and in test_tier15c_trigger.py:23) |
| D8 | shapiro.py:162-171; notes "Cassini" | Cassini's geometry, r_P = 6 AU and b = 1.6 R_sun | defect | "from the brief; unverified"; the run's delay is quoted to nine digits at a geometry nobody read. Cassini's heliocentric distance in June 2002 is an ephemeris figure (JPL Horizons) and b changes through the conjunction |
| D9 | datasets/light_deflection.py:4-7, 31-36 | Sobral 1.98 ± 0.12 and Príncipe 1.61 ± 0.30, standard uncertainties | defect | the figures were not read in the paper; the convention of the ± was not read (Dyson, Eddington and Davidson wrote in the era of probable errors; if these are probable errors, `docs/guides/data.md` gives σ = 0.18 and 0.44, the run 1.3σ and 0.3σ, Soldner 6.2σ and 1.6σ: the verdicts stand, the numbers in the notes change); no least count (the measuring micrometer, the plate scale); the Sobral astrographic plates' result, which the paper reports and sets aside, is not recorded, so the record selects |
| D10 | notes "Trigger"; explainers | the history told candidly, the 1919 error budget (brief) | defect | the notes give two figures and no history: the three instrument sets, the astrographic plates set aside for a change of focus, the systematic terms (scale, temperature, the comparison plates taken months apart), the 1979 re-measurement of the Sobral plates, and the dispute over selection (Earman and Glymour 1980; Kennefick 2009) are absent |
| D11 | datasets/light_deflection.py:9-12, 37-38 | VLBI's γ = 0.99983 ± 0.00045 | defect | "the value was not read in the text"; one measurement where the brief asks VLBI's measurements; the later geodetic-VLBI determinations (Lambert and Le Poncin-Lafitte 2011; Fomalont et al. 2009) are absent; the ±'s convention unread |
| D12 | datasets/shapiro_delay.py:4-6, 18, 26-27 | Cassini's γ − 1 = (2.1 ± 2.3) × 10⁻⁵, a standard uncertainty | defect | the abstract prints the figure without its convention; the paper's body is unread, so kind "standard" is assumed. The 250 μs of Viking and the echoes of Shapiro (1971) are cited and unread; no measured delay meets the run anywhere |
| D13 | physics/relativity/general/ | a simple lens: the lens equation, its images as roots decided by ranges (brief) | defect | absent: no lens equation, no Einstein radius, no images, magnifications or ring, no preset, no data, no notes section |
| D14 | physics/relativity/general/, simulation/assumptions.py | every assumption registered, enforced on its line, tested (rule 6) | defect | 15c registers no id. Unregistered: the ray is a null geodesic in the geometric-optics limit, its own energy neglected; the ray escapes (b > b_c, δ < π for the sweep); the endpoints are held still through the round trip; the solar corona's dispersive delay and bending are neglected (Cassini's multi-frequency links remove them, the run never sees them); γ is read through first-order forms with general relativity's second-order term subtracted |
| D15 | datasets/light_deflection.py:31-38; presets/tier15c.py:62-75 | dimensions at every operation (rule 2) | defect | deflections in arcseconds enter as DIMENSIONLESS quantities and the engine's in radians as floats: the scale lives in variable names, so a radian prediction set beside an arcsecond record passes every check and is wrong by 206 265 |
| D16 | test_tier15c_shapiro.py:29, 32, 36, 37; test_tier15c_trigger.py:55-58; test_tier15c_shapiro_preset.py:32-36 | every tolerance derived (rule 8) | defect | 1 × 10⁻⁹ s, 10⁻¹⁵ s, 10⁻⁶ and 10⁻⁷ arcseconds and 10⁻⁶ μs carry no derivation. The trigger's "estimate below 10⁻⁷ arcseconds" passes while the error is 1.99 × 10⁻⁷ (D1). The test and module docstring call the second-order term "the enhanced term", which the module says it is not |
| D17 | deflection.py:9-17, 35-37; notes "The null orbit" | the null orbit and the 15π/4 term from Weinberg 1972, §8.7 | defect | §8.7 of Weinberg's Gravitation and Cosmology is the radar echo delay; the deflection is §8.5 (to confirm in the book); the second-order coefficient in b is given by Epstein and Shapiro (1980, Phys. Rev. D 22, 2947) and Keeton and Petters (2005, Phys. Rev. D 72, 104006), to be read and cited |
| D18 | presets/tier15c.py:30-42, 84-100, 113-129; notes "Cassini" | the simulation first class: Scene calls, controls, a family of presets (items 69, owner directives) | defect | two presets with no sandbox controls ("the deflection preset has none to copy"); γ is no Scene switch, and the deflection law has no γ (only `closed_form_round_trip` takes it), so Soldner's world (γ = 0) and a bent γ are not worlds; no sweep in b, no breakdown near capture, no historical apparatus. The scene's Newtonian particle at c, started 30 R_sun out, bends by a share of Soldner's value that is never computed, and its Newtonian model error at β = 1 (A13.13) is unbounded and not shown |
| G1 | deflection.py:96-101 | the γ a deflection implies | gap | `ppn_gamma` subtracts general relativity's δ₂; the PPN second-order coefficient is π(2 + 2γ − β + 3ε/4)/4 (Epstein and Shapiro 1980), so for Soldner's deflection it returns −1.25 × 10⁻⁵, not 0. The reduction's model error, of order \|γ − 1\| (GM/(c²b))², is negligible for VLBI and is to be stated |
| G2 | shapiro.py:151-157, 178 | the metric's γ | gap | `metric_gamma` returns (g_ρρ − 1)/(2GM/(c²ρ)), which is γ only as ρ grows; `gamma_minus_one = 0.0` is written by hand. γ is the linear coefficient of (1 + x/4)⁴ in x = r_s/ρ over one half: an exact `Fraction` from the expansion |
| G3 | shapiro.py:174-187; notes "Cassini" | Cassini's observable | gap | the measured quantity was the Doppler shift y = d(Δt)/dt through the conjunction, from b(t); the engine computes a delay at one geometry, so the comparison stands on the metric's γ alone, which tests the metric coefficient and not the run |
| G4 | deflection.py:65-79 | the strong field | gap | the sweep stops at φ = 2π, so δ ≥ π (rays that loop the photon sphere) is refused; the black-hole presets of 15b and a lens near a compact mass want it |
| G5 | deflection.py:30-32; shapiro.py:47-50 | first-order forms carry their first omitted term (item 72) | gap | `first_order_deflection` and `closed_form_round_trip` return no model error; δ₂ and the geometric and second-order terms of D5 are computed elsewhere and not attached |
| G6 | deflection.py:47; shapiro.py:87 | one named operation each (rule 4) | gap | the Hermite crossing is written again (15b perihelion.py:26) and Simpson's rule a third time (tier10 action.py:60, tier15a clocks.py:94) |
| G7 | deflection.py:25 | ARCSECONDS_PER_RADIAN = 206264.80624709636 | gap | correctly rounded (8.1 × 10⁻¹² from 648 000/π, under half a unit in the last place), and written as a figure; 648 000/π from π's range is the derived form |

### The tool's 51 findings

`tools/rigor_audit.py scan` (main's copy, run over the branch and removed) lists 47 findings for
`physics/relativity/general` and 4 for `simulation/presets/tier15c.py`; the datasets have none. Ruled: 38 defects, 1 gap, 12
false positives.

R1, bare floats (31): 27 defects, 4 false positives.

- Defects: deflection.py:32, 37, 44, 77, 101; shapiro.py:43, 50 (two), 59, 64, 71 (the capture threshold decided on a
  float, D3 and D4), 84, 103, 114, 120 (three), 125, 131 (three), 141 (two), 142, 148, 157 (two). Each returns or
  decides a physical result as a bare float (D2).
- False positives: deflection.py:62 (the Hermite fraction, an interpolation parameter inside the crossing) and
  shapiro.py:97 (three: the integrand sampled inside Simpson's sum, no result).

R2, tolerances (1): 1 false positive. deflection.py:75's 0.5π selects the outgoing crossing: v > 0 on (0, π + δ) for
an escaping ray, so any threshold in (0, π) picks the same crossing. Sprint 1 writes that on the line.

R3, figures in code (13): 8 defects, 1 gap, 4 false positives.

- Defects: shapiro.py:31 (GM, D7), 32 (R_sun, D7), 37 (the declared error, D5), 160 and 161 (Cassini's figures in the
  engine, D7), 165 and 169 (the unread geometry, D8); presets/tier15c.py:23 (R_sun again, D7).
- Gap: deflection.py:25 (G7).
- False positives: deflection.py:37 (15/4, an exact coefficient), shapiro.py:33 (the astronomical unit, exact by IAU
  2012 B2; it belongs in a record of defined constants with c, item 98 (7)), presets/tier15c.py:25 (c, exact, to be
  read from that record), presets/tier15c.py:27 (30 R_sun, a scene choice; its effect is D18).

R4, assumption citations (2): 1 defect, 1 false positive. Defect: presets/tier15c.py:51, the declared error under
A15b.4 with no check that it covers (D1, D2). False positive: deflection.py:76, a derivation note on the crossing's
order.

R5, duplicated operations (4): 2 defects, 2 false positives. Defects: `_hermite_crossing` and
`_simpson_from_turning_point` (G6). False positives: `ppn_gamma` and `metric_gamma` are the PPN coefficient, and neither the
gamma function nor Lorentz's γ; the names collide only in the tool's pattern.

## 3. The data

| record | as recorded | source read? | convention | least count | verdict in σ (as recorded) |
|---|---|---|---|---|---|
| Sobral, 4-inch lens | 1.98 ± 0.12″ | DOI and pages; figure unread | assumed standard; probable error likely | none | run −1.9σ, Soldner −9.2σ |
| Príncipe | 1.61 ± 0.30″ | as above | as above | none | run +0.5σ, Soldner −2.5σ |
| Sobral, astrographic | absent | | | | |
| Sobral re-measured, 1979 | absent | | | | |
| VLBI γ | 0.99983 ± 0.00045 | metadata; value unread | assumed standard | none | run +0.4σ, Soldner −2222σ |
| Cassini γ − 1 | (2.1 ± 2.3) × 10⁻⁵ | abstract read | assumed standard | none | metric −0.91σ |

The verdicts are those of `compare` on the rows as recorded. Read as probable errors, the 1919 rows give Sobral σ =
0.18″ and Príncipe σ = 0.44″: the run at −1.3σ and +0.3σ, Soldner at −6.2σ and −1.6σ. No verdict changes; every
quoted separation does.

## 4. The derivations

### 4.1 The deflection

With u = 1/r and L = bc, the null geodesic of Schwarzschild's metric has (du/dφ)² = 1/b² − u² + r_s u³, r_s = 2m, m =
GM/c². Differentiating and dividing by 2 du/dφ gives u'' + u = 3m u². With v = bu, v'' + v = εv², ε = 3m/b, and the
first integral (v')² = 1 − v² + (2ε/3)v³. The incoming ray at infinity is v = 0, v' = 1. The turning point v₀ is the
root of 1 − v² + (2ε/3)v³ near 1, and π + δ = 2∫₀^{v₀} dv/√(1 − v² + (2ε/3)v³). Expanded in x = m/b,
δ = 4x + (15π/4)x² + (128/3)x³ + O(x⁴); at b = R_sun, x = 2.1225 × 10⁻⁶ and the third term is 8.4 × 10⁻¹¹ arcseconds.

The run computes π + δ and subtracts π: δ/π = 2.7 × 10⁻⁶, so binary64 can give δ to about 10⁻¹⁰ of itself at best.
The accumulated φ loses three more orders (D1). Two forms keep δ's relative precision: the perturbation y = v − sin φ,
y'' + y = ε(sin φ + y)², whose crossing shift is O(ε) and computed as such; or the quadrature with the flat part
subtracted under the integral. The quadrature form admits a proven enclosure by Tier 5's interval quadrature; the
series admits one with a proven remainder.

### 4.2 The Shapiro delay

Along the null geodesic, c dt/dr = r^{3/2}/((1 − r_s/r)√(r³ − b²r + b²r_s)) and dφ/dr = b/(√r √(r³ − b²r + b²r_s)).
Since r0³ − b²r0 + b²r_s = 0, the cubic factors as (r − r0)(r² + r r0 + r0² − b²), and r = r0 + X²t² gives
dr/√(r − r0) = 2X dt: both integrands are smooth on [0, 1].

Klioner and Zschocke's one-way time, to second order, is cτ = R + 2m ln((x₁ + x₀ + R)/(x₁ + x₀ − R)) − ½(2m)² R(R² −
(x₁ − x₀)²)/|x₁ × x₀|² + O(m³) at γ = 1, with x₀, x₁ the endpoints' isotropic radii, R the chord and |x₁ × x₀| = dR. At
conjunction R² − (x₁ − x₀)² ≈ 4 r_E r_P, so the enhanced term is −8m² r_E r_P/(d²R). The chord passes the Sun at
d = b − h, h = r_E r_P δ/(r_E + r_P), δ = 4m/b, and the log's argument 4r_E r_P/d² exceeds 4r_E r_P/b² by the factor
1 + 2h/b: one way +16m² r_E r_P/(b²(r_E + r_P)). The sum is +8m² r_E r_P/(b²(r_E + r_P)) one way, the engine's
`second_order_round_trip` halved. Its round trip is 1.2043 × 10⁻⁸ s.

The form ln(4r_E r_P/b²) replaces the exact first-order argument (x₁ + x₀ + R)/(x₁ + x₀ − R). With R the straight
line at distance d, x₁ + x₀ − R = Σ d²/(xᵢ + √(xᵢ² − d²)) = (d²(r_E + r_P)/(2r_E r_P))(1 + O(d²/r_E²)) and x₁ + x₀ + R =
2(r_E + r_P)(1 − O(d²/(r_E r_P))). The relative change of the argument is about −(d²/(4r_E²)) r_P/(r_E + r_P) −
d²/(4r_E r_P), −1.42 × 10⁻⁵ here, and 4m/c times it is −2.8 × 10⁻¹⁰ s, the 60-digit run's −2.799 × 10⁻¹⁰ s. This term
is the closed form's model error of first order in m, beside the second-order terms of order m²/b.

### 4.3 The lens to be built

For a point mass at distance D_L, a source at D_S and D_LS between them, in the thin-lens and small-angle limits,
the lens equation is β = θ − θ_E²/θ, θ_E² = 4GM D_LS/(c² D_L D_S), from the deflection 4GM/(c²ξ) at impact parameter
ξ = D_L θ. Its images are the two roots θ± = (β ± √(β² + 4θ_E²))/2, one on each side of the lens; each is a closed form
with a range, and the sign of each decided on its range. At β = 0 the images merge into the ring θ = θ_E, a typed
outcome where β's range holds zero. The magnifications are μ± = ±(u² + 2)/(2u√(u² + 4)) + 1/2, u = β/θ_E. The thin
lens's model error is the deflection's second order and the extent of the lens along the line of sight.

## 5. The assumptions

15c cites A15b.1, A15b.2, A15b.4 and A0.40, and registers none. The ids to register, with their checks:

| id | statement | check |
|---|---|---|
| A15c.1 | light is a null geodesic: geometric optics, wavelength far below b, the light's energy neglected | none possible from the inputs the functions take; the registry says why, and a lens of wavelength comparable to its Einstein radius is refused where the wavelength is given |
| A15c.2 | the ray escapes: b above (3√3/2) r_s | `turning_radius`, `null_deflection`, the lens, `INPUT` |
| A15c.3 | the endpoints are held still through the round trip | none; the model error is the endpoints' motion over 2(r_E + r_P)/c, stated |
| A15c.4 | the solar corona's dispersive delay and bending are neglected | none; comparisons go through γ, which the measurements give with the corona removed |
| A15c.5 | γ is read through first-order forms with general relativity's second-order term taken off | `ppn_gamma`, its model error attached (G1) |
| A15c.6 | the thin lens: a point mass, small angles, distances along one line | the lens; small angles checked on θ_E's range |

## 6. The fix sprints

Each lands on `wip/tier15c`, 5 to 10 minutes, one checkable result, committed and pushed. Refusals take the form
`raise ValueError("... (A15c.n)")  # enforce: INPUT` until `enforce` is on main.

### Sprint 1: the angle by index (D1, R2)

In `null_orbit_sweep`, φ = n h from an integer step count; the 0.5π threshold's derivation on its line. Re-run and
rewrite the figures that carried the error: the notes' results and "VLBI" section, the explainer, the preset summary's
"1.0000002". Test: ε = 0 returns π within 10⁻¹⁴; at b = R_sun the run is within its step-doubling estimate plus
2 × 10⁻¹⁴ rad of the 60-digit series written in the test as a decimal string.

### Sprint 2: the turning point's bracket (D3)

`turning_radius` bisects on [b/√3, b], each branch decided by `g`'s range from Tier 0 arithmetic; capture refused
below (3√3/2) r_s naming A15c.2. Test: at b = 2.61 r_s the returned r0 holds g = 0 within its range (r0 ≈ 1.589 r_s);
b = 2.59 r_s raises naming A15c.2.

### Sprint 3: the 15c registry (D4, D14)

`physics/assumptions/tier15c.py` registers A15c.1 to A15c.5 (A15c.6 with the lens), each with its enforcing
functions or the reason none exists, and the tests named. Each refusal of deflection.py and shapiro.py names its id;
`null_deflection` refuses b ≤ b_c with A15c.2 before integrating. Test: each registered id has an enforcing line or a
stated reason; b = 2 r_s raises naming A15c.2 at once.

### Sprint 4: the Shapiro closed form's model error (D5, G5)

`first_order_round_trip(gm, x_e, x_p, chord, c, gamma)` with the exact log; `closed_form_round_trip` returns its value
with its model error, the geometric term of section 4.2 plus the second-order term; DECLARED_ROUND_TRIP_ERROR replaced
by the derived sum |geometric| + 2(15π/4)m²/(bc) + Simpson's floor; the notes' attribution corrected. Test: at Cassini's
geometry the run less (exact log at the chord + the enhanced term) lies within 2(15π/4)m²/(bc) + 3 × 10⁻¹¹ s.

### Sprint 5: the delay without the large cancellation (D6)

Integrate the excess kernel, c dt/dr less the flat line's r/√(r² − b²), so the integrand is the delay's density;
sum by Neumaier's compensated sum; bound Simpson's truncation from a fourth-derivative bound on [0, 1]. Test: 2000, 4000
and 8000 intervals change by ratios within 20 % of 16.

### Sprint 6: the data out of the engine (D7, D8)

GM from `SUN_GM` (one value for 15c), R_sun and the AU from a record of defined constants (IAU 2015 B3, IAU 2012 B2),
Cassini's γ read from `SHAPIRO_DELAY_DATA` by the preset alone, `cassini_evidence`'s σ removed from the engine, the
geometry (1.6 R_sun, 6 AU) a dataset record marked unverified. Test: `physics/relativity/general` holds no measured figure
(a scan of its constants), and the presets' verdicts are unchanged.

### Sprint 7: reading 1919 (D9, D10; web access)

Read Dyson, Eddington and Davidson (1920) for each instrument's figure, the convention of its ±, the plate scale and
the measuring micrometer's least count, and the reason the astrographic plates were set aside; read Harvey's 1979
re-measurement (The Observatory 99, 195). Record all of them with `kind` as read (a probable error converted by
`docs/guides/data.md`). Until read, each row labelled as quoted from the brief.

### Sprint 8: the 1919 history in the notes (D10)

The notes' trigger section tells the expeditions, the three instrument sets with their figures, the astrographic set
aside and why, the systematic terms, the 1979 re-measurement, and the dispute over selection (Earman and Glymour 1980;
Kennefick 2009), each from its source; the explainer's σ figures from the records. Test: `tools/style.py scan` 0 hits
and every figure in the section from a record.

### Sprint 9: reading VLBI and Cassini (D11, D12; web access)

Read Lambert and Le Poncin-Lafitte (2009, 2011) and Fomalont et al. (2009) for γ and its convention; Bertotti, Iess and
Tortora (2003) in full for the convention, the date, b and the probe's distance; Cassini's heliocentric distance on the
day from JPL Horizons as a record. Each VLBI row a record; the preset compares each.

### Sprint 10: the lens, engine (D13, section 4.3)

`physics/relativity/general/lens.py`: `einstein_radius`, `image_positions` (both roots with ranges, β = 0 the ring as a
typed outcome where β's range holds zero, item 89), `magnifications`; A15c.6 registered. Test: θ± satisfy the lens
equation within their ranges; θ₊θ₋ = −θ_E² within the ranges; μ₊ + μ₋ = 1 and \|μ₊\| + \|μ₋\| = (u² + 2)/(u√(u² + 4)) within the
ranges for u from 0.01 to 10.

### Sprint 11: the lens, preset and data (D13)

A lens preset with a measured system (an Einstein ring's radius, or the double quasar Q0957+561's image separation,
Walsh, Carswell and Weymann 1979, read), its lens mass and distances from records; notes section with Einstein's 1936
note. Test: the preset's prediction set beside the record through `compare`.

### Sprint 12: angles with their unit (D15)

The engine works in radians; each record states its unit, and arcseconds enter through 648 000/π with π's range
(G7); `compare` refuses a prediction and a record whose stated angle units differ. Test: a radian prediction beside an
arcsecond record raises.

### Sprint 13: typed results (D2, R1)

The closed forms return `Quantity` with dimensions through Tier 0's outward-rounded arithmetic; the run's δ and the
delay return a `Quantity` whose radius is the labelled estimate (Sprints 1, 4 and 5) until Sprint 18's proof. Test:
each closed form's range holds the 60-digit value at 200 inputs.

### Sprint 14: the tolerances and names of the tests (D16)

Each tolerance derived on its line from the declared errors of Sprints 1, 4 and 5; "the enhanced term" renamed "the
second-order term at b". Test: the modules pass and `tools/rigor_audit.py` reports no R2 in them.

### Sprint 15: the citations (D17)

Read Weinberg (1972) for the sections of the deflection and the echo delay, Epstein and Shapiro (1980) and Keeton and
Petters (2005) for the 15π/4 coefficient and the PPN second order; correct the docstrings and notes. Test: each
citation names a section read.

### Sprint 16: γ as a Scene switch, and the worlds (D18, G1)

The deflection law with γ, its second order with β, γ and ε (Epstein and Shapiro), and the null orbit's γ bend;
`scene.set_ppn(gamma=...)` and sandbox controls for b, GM, γ and the baseline; presets for Soldner's world (γ = 0), a
sweep in b, a ray near capture, the Sobral apparatus. Test: γ = 0 gives Soldner's value plus its own second order; the
sweep's run matches the series at every b within its declared error.

### Sprint 17: the metric's γ exactly, and Cassini's observable (G2, G3)

γ from the linear coefficient of (1 + x/4)⁴ as a `Fraction`; `metric_gamma` renamed to say what it returns at finite ρ.
Later, y(t) = d(Δt)/dt from b(t) through the 2002 conjunction with the Horizons record. Test: the coefficient is
exactly 1; y at the stated geometry against the closed form −(1 + γ)(4GM/c³)(1/b)(db/dt).

### Sprint 18: the proven deflection (D2, after Tier 5's L-sprints)

δ from the cancellation-free quadrature of section 4.1 by Tier 5's interval quadrature, or the series with its proven
remainder; the strong field to δ ≥ π (G4); the Hermite crossing and Simpson's rule from their single named modules
(G6). Test: the enclosure holds the 60-digit value at b = 1, 10 and 10⁴ R_sun and is under 10⁻¹² of δ wide.

## 7. For the owner

The physics of 15c is right where it is built: the null orbit and its scaling, the deflection's first and second order
and Soldner's half, the Shapiro integrals with the turning point's root removed, the isotropic chord and the
reconciliation with Klioner and Zschocke's second order (checked here to 10⁻¹⁵ s), and VLBI compared through γ, like
with like. The closed forms agree with 60-digit values to a few units in the last place at 1800 inputs. The defects:
the run's angle accumulates its rounding, so the declared error is a tenth of the true one and the run's γ − 1 = 2.3 ×
10⁻⁷ is an artifact (D1); no result is typed (D2); the turning point's bracket is wrong near capture (D3); no 15c id
exists (D4, D14); the Shapiro closed form's error is misattributed and underived (D5, D6); figures sit in the engine
and the geometry is unread (D7, D8); the data are unread, the 1919 history is untold (D9 to D12); the lens is absent
(D13); angles carry no unit (D15); tolerances and citations (D16, D17); the simulation is two presets with no controls
(D18).

The recommended decisions, for the coordinator under item 94:

1. The lens. Build it on this branch (Sprints 10 and 11) before 15c merges, since the brief names it and lensing is
   the deflection's main use; the alternative, moving it to 15d, splits one law across two tiers.
2. The 1919 record. Read Dyson, Eddington and Davidson (1920) and record all three instrument sets, the astrographic
   one with the paper's reason for setting it aside; convert probable errors by `docs/guides/data.md`; tell the error budget
   and the 1979 re-measurement in the notes. The precedent is item 95's readings (Boyle, Coulomb, Rosa and Grover).
3. The deflection's proof. A labelled estimate after Sprint 1 now (the error then 10⁻¹⁵ rad); the proven enclosure of
   Sprint 18 after Tier 5's L-sprints, as item 95 decided for Tier 13b's step.
4. The merge. Hold 15c's merge, after 15a and 15b, until Sprints 1 to 6 and 10 land; the reading sprints (7, 9) follow
   with their rows labelled until read, as items 96 to 98 did.
5. Cassini. Keep the comparison on the metric's γ, labelled as a test of the metric coefficient, now; the Doppler world
   with the Horizons geometry later (Sprint 17).
6. Angles. Radians in the engine and the angle unit stated in each record, converted at the boundary through 648 000/π
   (Sprint 12), in place of a new angle dimension; the SI treats the radian as one.
7. The corona. Registered now as a stated model assumption (A15c.4); a world with the radio frequency as a Scene
   control, the plasma's 1/f² delay set beside general relativity's, later.

## 8. The merge into `main` (2026-10-17, owner item 110)

`prep/tier15c` (88020c64: `wip/tier15c`, this partial audit, D3's bracket and the A15c.1 to A15c.4 registry by the
foundations lane) merged by the branch gate of item 110, reviewed by the merge lane. Done at the merge: D1, the null
orbit's angle is the step's index times h (Sprint 1), so the run's gap to the series falls from 2.0 × 10⁻⁷ to
2.5 × 10⁻¹⁰ arcseconds, near the third-order term, and the run's γ − 1 from 2 × 10⁻⁷ to −2.9 × 10⁻¹⁰, with the notes,
the explainer and the preset's text rerun; D5, `DECLARED_ROUND_TRIP_ERROR` labelled an estimate with no derived bound;
D7, the engine's `GM_SUN` named as DE405's figure where it was labelled IAU 2015's, and the preset's comment names Tier 5's record;
D8, the Cassini preset names its geometry assumed and unverified and its delay an estimate; each evidence row names
its width an estimate; the two records joined the datasets' catalogue.

Open, as sprints on `main`: Sprints 2 to 18 of section 6 (2 and 3 done by the foundations lane), D7's figures out of
the engine, D8's geometry from an ephemeris, D9 to D13 and the lens, D15 to D18.

