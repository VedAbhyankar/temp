# Tier 11a's charge: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 11a). It audits `physics/electromagnetism/charge/` on `main` at c9734071: `units.py`, `coulomb.py`, `electrostatics.py`,
`magnetic.py`, `dipole.py`, `lorentz.py`, `lagrangian.py`, `charged_world.py`, `closed_form.py`, `elliptic.py`,
`functions.py` and `assumptions.py`, with the simulation code that enforces Tier 11a's assumptions
(`simulation/charges.py`, `simulation/charge_readings.py`, `simulation/charge_drawing.py`) and the dataset records the
tier reads (`simulation/datasets/electrostatics.py`, `charges_history.py`, `electron.py`). `Quantity` belongs to the
Tier 0 audit, vectors to the Tier 1 audit, the dual numbers to `tier5_calculus_audit.md`. Tier 11a's exp, log, power,
atan, atan2, asin, sin and cos belong to `elementary_functions_audit.md` (its D1, sprints S1 merged, S12, S15 to
S17), and the arithmetic-geometric mean inside `elliptic.py` to that audit's D15 and sprint S25; they are cited here,
and one new defect in atan (D2 below) is handed to it.

Line numbers are those of `main` at c9734071. The runs are four scratch scripts. Each closed form was set against the
same quantity worked to 50 or more digits in `decimal`, and each range was tested as the exact interval
[value − radius, value + radius] with the float ends converted exactly, since `lower` and `upper` round outward by an
ulp and can hide a miss smaller than that ulp. Rational constants were checked with `fractions.Fraction`.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every rounding
counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the check
(owner items 81 and 88: one named `enforce`, `docs/project/plans/creative_mode.md` section 1); whether each comparison decides
by the ranges, and where the ranges leave it open, whether the step is subdivided and covered by a proven range
(items 76 and 89); whether it is written in vector notation; whether the law it computes is a named function; whether
a truncated model carries its model error (`docs/guides/data.md`, "A model's own error"; item 72), the passages from bodies
to points and from moving charges to present-place fields above all (item 86, `docs/project/plans/discrete_to_continuous.md`);
whether each measured figure comes from a dataset record with its source and uncertainty; and whether each tolerance
names its derivation.

The runs:

- The constants. ε₀μ₀c² holds 1; k holds μ₀c²/4π worked from the decimal μ₀ in 50 digits and CODATA 2018's printed k,
  8.9875517923(14) × 10⁹ N m²/C²; k's relative radius is 4.5 × 10⁻¹⁰, three times μ₀'s standard uncertainty. With
  `Fraction`: the float 1.25663706212e-6 differs from the decimal by 5.7 × 10⁻²³ N/A², and the radius
  `SIGMAS * 0.00000000019e-6` lies below 3 × 1.9 × 10⁻¹⁶ exactly (D1).
- `k_integral` and `e_integral` at 400 random m in [0, 0.999999) against a 60-step AGM in 50 digits: 0 failures in
  800 checks, widest relative radius 4.2 × 10⁻¹⁵. The fifteen series coefficients c_n = (C(2n, n)/4ⁿ)² and the
  thirteen weights n c_n/(1 − 2n) are exact binary64 numbers (`Fraction`, 28 of 28). K(0.99 ± 10⁻¹³),
  K(0.9999 ± 5 × 10⁻¹⁴) and K(1 − 10⁻⁶ ± 10⁻¹³) raise `ArithmeticError` "the AGM did not converge" (D3).
- `functions.atan` at 4000 random y in (10⁻⁶, 0.4), each range tested as an exact interval against the series in
  70 digits: 59 failures, the worst missing the exact value by 7.0 × 10⁻²¹ of it. `boris_phase_error` at 2000 random
  Ωdt in (10⁻⁶, 1): 26 failures; at Ωdt = 0.0011208696354541212 the range [−1.17350240706059240 × 10⁻¹⁰,
  −1.17350240565884 × 10⁻¹⁰] misses −1.173502407060592433 × 10⁻¹⁰ (D2). `boris_radius_factor`: 0 failures in 2000.
- `boris_orbit` after 100 steps (q/m = 1, B = 1, dt = 0.1) against 100 Boris steps worked in 50 digits: place and
  velocity held, width 4.0 × 10⁻¹⁵. With B = 0 it raises `ZeroDivisionError` (G5).
- `boris_phase_error` by subtraction: relative width 1.9 × 10⁻¹³ at Ωdt = 0.1, 1.4 × 10⁻⁹ at 10⁻³, 6.5 × 10⁻⁶ at 10⁻⁵
  (G2).
- A loop of radius 0.1 m and 1 A, on its axis at z = 0.05 m: B_z holds μ₀Ia²/(2(a² + z²)^(3/2)) worked in 50 digits
  from the decimal μ₀. At the same place with x ranged ± 10⁻⁹ m it raises `IndeterminateError` (G1). A loop in space
  made without an axis raises `AttributeError` (D16).
- The singularity at a source's own place. A point charge read at its own place, and `coulomb_force` with both charges
  at one place, raise `ZeroDivisionError` with no id; read at a ranged place that holds the charge, `IndeterminateError`
  from the square root (A0.11). The ranges decide; the refusal never names the point-charge model (D7).
- A shell under the bent law at δ = 1, the end of A11.3's range, read at r = 2 m outside R = 1 m: `ZeroDivisionError`
  (D4). `checked_excess(0.9 ± 0.2)` accepts a range reaching 1.1 (D5).
- `crossed_fields` with E along B (E = 10³ V/m, B = 0.1 T, an electron): returns the drift 0 and a cycloid 1.1 × 10⁻⁶ m
  high, where the electron gains speed along B without end (D12).
- `rutherford_angle` under the bent law δ = 0.5 returns 2.36 rad, the inverse square's value; `closest_approach` under
  the sign −1 returns 7.5 × 10⁻¹⁴ m, the repelled charge's distance, for an attracted one (D13).
- Millikan's e of 1913, 4.774 × 10⁻¹⁰ esu with his ± 0.009 read as a maximum (A0.40, σ = 0.0052), against CODATA's
  4.80320471257 × 10⁻¹⁰ esu: 5.62σ low, disagreeing; the explainer `MILLIKANS_DROP.md` prints 5.621σ (holds). Read as
  one standard uncertainty it would be 3.24σ.
- Coulomb's three trials of 1785 (separations 36°, 18°, 8.5°; torsions 36°, 144°, 575.5°) reduced through the balance's
  geometry, torsion ∝ cos(θ/2)/sin^(2+δ)(θ/2), by least squares: δ = −0.093. With the needle's rest "uncertain by 2 or 3
  degrees" (p. 574) read as a maximum of 3° on each separation, σ(δ) = 0.29 and δ/σ = −0.32: agrees (section 4.8). The
  record holds no such verdict (D18).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the
theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | units.py:32-58 | the ampere a base dimension; e and c exact (SI 2019) by `decimal`; μ₀ CODATA 2018 at 3σ; ε₀ = 1/(μ₀c²), k = μ₀c²/4π derived once (A11.2) | holds, except D1 | ε₀μ₀c² holds 1; k holds μ₀c²/4π and CODATA's printed k; every unit derived from Tier 0's and Tier 2's |
| H2 | coulomb.py:31-62, 89-105 | φ = sign k q r₀^δ/((1 + δ) r^(1+δ)), E_r = sign k q r₀^δ/r^(2+δ), F₁ = k q₁ q₂ (x₁ − x₂)/\|x₁ − x₂\|³ (A11.3, A11.81) | holds | −∂/∂r of r^(−1−δ)/(1 + δ) is r^(−2−δ); r₀ = 1 m makes the bent law agree with ours there; the force is a scalar times the metric's unit vector |
| H3 | coulomb.py:108-210 | the interaction's forces, potential and field, by the law or by −∇U with dual numbers (A11.1, A11.4, A11.5) | holds | the pair loop skips i = j; both formulations agree in Euclidean space (registered test) |
| H4 | electrostatics.py:42-72 | the shell's potential [(R + r)^(1−δ) − \|R − r\|^(1−δ)] r₀^δ k Q/(2Rr(1 + δ)(1 − δ)); k Q/R inside and k Q/r outside at δ = 0 | holds for δ < 1 | derived in section 4.1; the shell itself refused by the range of R − r; at δ = 1 it divides by zero (D4) |
| H5 | electrostatics.py:75-116 | the dipole's k p·d/r³; the uniform field's −E·(x − o); superposition (A11.4) | holds | E = −∇φ by dual numbers in every source but the uniform field, which returns E itself |
| H6 | magnetic.py:48-90 | a segment's B = (μ₀I/4π)(l₂/r₂ − l₁/r₁)(u × ρ)/ρ², A = (μ₀I/4π) ln((r₂ + l₂)/(r₁ + l₁)) u (A11.9) | holds | the Biot-Savart integral ∫dl/(ρ² + l²)^(3/2) = l/(ρ²r), and ∫dl/r = asinh(l/ρ); `_sum_clear` picks between two forms equal for every l by the midpoint, which changes the width alone; a place within the wire refused by the ranges |
| H7 | magnetic.py:93-143 | the loop's B_ρ and B_z by K(m) and E(m), m = 4aρ/β² (A11.9, A11.10) | holds | section 4.2; on the axis it holds μ₀Ia²/(2(a² + z²)^(3/2)) to 50 digits. A ranged place on the axis is refused (G1); a loop in space without an axis fails unrefused (D16) |
| H8 | magnetic.py:146-212 | a point dipole's B and A; a slow charge's B = (μ₀/4π) q v × r/r³ (A11.11, A11.8) | holds as formulas | in a plane m z · r = 0 and z × r = `perpendicular(r)`; the slow charge carries no model error (D14) |
| H9 | dipole.py:12-32 | U = −m·B, F = ∇(m·B) by dual numbers, τ = m × B (A11.11) | holds | for a fixed moment in a current-free region ∇(m·B) = (m·∇)B |
| H10 | lorentz.py:22-64 | F = q(E + v × B); in a plane v × (B z) = −B (z × v); Boris's half kick, turn and half kick (A11.6, A11.12) | holds | section 4.3: v′ = v⁻ + v⁻ × t, v⁺ = v⁻ + v′ × s, s = 2t/(1 + t²) turns v⁻ by 2 atan\|t\| about t exactly in exact arithmetic |
| H11 | lorentz.py:78-131 | Boris's angle −2 atan(qB dt/2m); the polygon's sums C_n, S_n; the radius factor √(1 + (Ωdt/2)²) | holds, except D2 | the sums of cos jφ and sin jφ in closed form (section 4.3); 100 steps against 50 digits held; the radius factor 2000 checks, 0 failures; the angle and the phase error stand on atan (D2) |
| H12 | lagrangian.py:22-53 | L = ½m v·v − qφ + q v·A gives m a = q(E + v × B); p = m v + qA (A11.6) | holds | section 4.5 |
| H13 | charged_world.py:30-105 | Boris leapfrog for several charges; each charge's field skips its own (A11.8, A11.12) | holds as a stepping | the run's error is unproven in fields that vary (D8) |
| H14 | elliptic.py:34-128 | M between the last b and a; E = K(1 − Σ2^(n−1)c_n²) with the rest at most twice the next term; slopes by the closed forms or by the series with the tail N x^(N−1)/(1 − x)² (A11.10) | holds, except D3 | section 4.4; 800 checks, 0 failures; the coefficients exact by `Fraction` |
| H15 | closed_form.py:27-77 | tan θ sin²θ = k q²/(4L²mg), bisected with ranges; the bracket's ends proven at each halving | holds for our law | the left side rises on (0, π/2); f(0) = 0 lies below a target surely above 0, and f(1.57) = 1255.8 is checked above the target on line 48. Under a bent law it is wrong (D13) |
| H16 | closed_form.py:80-117 | cyclotron r = mv/(\|q\|B), Ω = \|q\|B/m, T = 2πm/(\|q\|B); the helix; the drift E × B/B² and the cycloid's height 2m\|E\|/(\|q\|B²); B₀/sin²α₀; asin √(B_min/B_max) | holds as formulas | the drift and height hold for E ⟂ B alone (D12); the Newtonian forms and the adiabatic invariant carry no model error (D14) |
| H17 | closed_form.py:120-147 | tan(φ/2) = kqQ/(mv²b); d = (kqQ/(½mv²))(1 + 1/sin(φ/2))/2; F = μ₀I₁I₂(√(L² + d²) − d)/(2πd) | holds for a repelling inverse square and a fixed nucleus | the hyperbola's eccentricity gives both; the two segments' force is Grover's closed form. Bent laws give wrong values (D13); the recoil is unbounded (D14); the subtraction cancels for L ≪ d (G3) |
| H18 | functions.py:41-175 | exp, log, power, asin, sin, cos | holds | `elementary_functions_audit.md`, its rows for Tier 11a; atan and atan2 are D2 and that audit's D1 (S1 merged) |
| D1 | units.py:53-55, 62-65 | μ₀ and four masses at three standard uncertainties | defect | the float centres differ from the decimals uncounted (5.7 × 10⁻²³ N/A² for μ₀), and `SIGMAS * 0.00000000019e-6` rounds to nearest, below 3σ exactly (`Fraction`); the figures are literals in code where rule 3 asks for a dataset record (question 1) |
| D2 | functions.py:107-116 | atan's series y − y³/3 + y⁵/5 − ... with the alternating tail | defect | `term = power_ * (sign / n)` rounds 1/n to nearest and multiplies the quantity by the rounded float as if exact: 59 of 4000 atan ranges and 26 of 2000 `boris_phase_error` ranges miss the exact value (section 1). The elementary functions audit rules atan "holds"; its S16 copies this series into `inverse_circular.py` and must take the fix |
| D3 | elliptic.py:31, 51-64, 72, 83 | a range of m narrower than 10⁻¹³ is run through the AGM, whose c falls below 10⁻¹² | defect | c = (a − b)/2 of two ranges keeps their width, which starts at r/(2√(1 − m)) in b₀; near m = 1 it never falls below 10⁻¹², and K(0.99 ± 10⁻¹³) raises "did not converge" (a place near a loop's wire, with ranges). The raise carries no id |
| D4 | electrostatics.py:64-67; coulomb.py:65 | the shell's closed form over δ in [−0.5, 1] | defect | at δ = 1, which `checked_excess` admits, 1 − δ = 0 and the read raises `ZeroDivisionError`; the limit is k Q r₀ ln((R + r)/\|R − r\|)/(2Rr(1 + δ)), finite (section 4.1); a δ whose range holds 1 needs the split of section 4.1 |
| D5 | coulomb.py:68-78 | δ refused outside [−0.5, 1] | defect | decided on `delta.value`: 0.9 ± 0.2 passes (item 76) |
| D6 | coulomb.py:41, 74; electrostatics.py:58, 63; magnetic.py:72, 109, 126, 156; lorentz.py:27; elliptic.py:48, 64; closed_form.py:46, 49; coulomb.py:140; charges.py:331, 552 | refusals name their assumption | defect | each raise's message carries no id (items 81, 88); `require(..., COULOMB, ...)  # A11.1` at coulomb.py:123, electrostatics.py:35, 51 and charged_world.py:26 raises a `DimensionError` naming A0.5's role, without A11.1 |
| D7 | coulomb.py:53, 60, 100, 105; electrostatics.py:39, 85; magnetic.py:162-196; charged_world.py:60, 100 | a point source read at its own place | defect | the ranges decide soundly (a point divides by exactly zero, a range holding the place fails the square root), but the refusal is `ZeroDivisionError` or A0.11 with no word of the point-source model (A11.3). The self-field's exclusion (j ≠ i at coulomb.py:168, charged_world.py:57, charges.py:203) is registered nowhere |
| D8 | charged_world.py:70-105; simulation/charges.py:291-366 | the run's ranges | defect | Boris's error in fields that vary is unproven; the simulation widens each place and velocity by a half-step shadow's difference times 4/3 (A5.6), an estimate that reads as a range (rule 1). `_begin` and `step` take `.nominal()` of every state (charges.py:293-298, 349), so the start's ranges and those of q, m, μ₀, E and B reach one step's result and are dropped at the next |
| D9 | simulation/charges.py:279 | a charge of zero is not turned | defect | `q.value == 0.0` decides on the midpoint: q = 0 ± r skips a magnetic force of up to r\|v × B\| (item 76) |
| D10 | simulation/charges.py:256-259, 453-461 | the bend's share along v; `speed_of`'s fallback | defect | `speed.value > 0.0` decides on the midpoint; the fallback's top `sum(...) ** 0.5` rounds to nearest, so [0, top] can miss \|v\| by an ulp |
| D11 | simulation/charge_readings.py:186, 195 | Boris's phase lag a turn; the Newtonian phase a turn | defect | `2.0 * math.pi / omega_dt.value` and `2.0 * math.pi * ...` use a bare π and the midpoint of Ωdt, so the readings are ranges multiplied by unbounded floats |
| D12 | closed_form.py:98-106 | the drift E × B/B² and the cycloid | defect | E ⟂ B is assumed unchecked: E ∥ B returns drift 0 and a height of 1.1 × 10⁻⁶ m for a charge that accelerates along B. \|E\|/\|B\| < c is unchecked too |
| D13 | closed_form.py:33-77, 120-136 | the pith balls, Rutherford's angle and the closest approach | defect | each uses k and the inverse square whatever `law.delta`, and `closest_approach` ignores `law.sign`: under δ = 0.5 the angle is the inverse square's 2.36 rad, under the sign −1 the distance the repelled charge's 7.5 × 10⁻¹⁴ m |
| D14 | magnetic.py:179-196; charged_world.py:52-61; closed_form.py:80-136; simulation/charges.py:39, 434-440 | model errors (item 72) | defect | (a) the present-place fields of a moving charge (A11.8, `SlowCharge`, Coulomb's field of a moving charge) carry no model error; it is β² of the field for uniform motion, proven in section 4.6, with r\|a\|/c² for an accelerating source as a labelled estimate; (b) the cyclotron's period, the helix and the drift are Newtonian, their relative error γ − 1; (c) `mirror_turning_field` stands on the adiabatic invariant, its error of the order of r_L\|∇B\|/B unlabelled; (d) `rutherford_angle` holds the nucleus fixed, its first omitted term of the order m/M; (e) A11.14 flags β > 0.01 (FAST) where item 72 asks for the model error carried and a refusal at β ≥ 1 alone |
| D15 | assumptions.py:63-67, 94-110 | registry rows A11.8, A11.12, A11.13, A11.14 | defect | A11.8 states no model error; A11.12 claims proven errors, true for a uniform B alone; A11.13 is enforced by the whole module `charged_world`, no line; A11.14 a fixed threshold (D14e) |
| D16 | magnetic.py:103-109 | a loop in space | defect | with no axis the constructor fails at `axis.dot` with `AttributeError`; the radius's dimension is unchecked |
| D17 | magnetic.py:12-26; closed_form.py; units.py:62-65 | constants as data | defect | the electron, proton and alpha masses and the atomic mass unit are CODATA 2018 figures written in code (R3; question 1) |
| D18 | simulation/datasets/electrostatics.py:52-66, 82-87 | Coulomb's trials and Cavendish's bound | defect | `_balance` and `_fitted` work in `math` floats into quantities of radius 0; the needle's printed uncertainty (p. 574) is in the source's text and unused, and no verdict in σ on δ is drawn from the trials (section 4.8); `Quantity(1.0 / 50.0)` holds a rounded 1/50 with radius 0 |
| G1 | magnetic.py:135-138 | B at a ranged place on the loop's axis | gap | ρ's range holds 0, so ρ² divides and the read is refused; B is finite there, and B_ρ/ρ = C z ((a² + r²)E − α²K)/(2α²βρ²) is finite as ρ → 0, where B_ρ = 3μ₀Ia²zρ/(4(a² + z²)^(5/2)) + O(ρ³) (section 4.2) |
| G2 | lorentz.py:89-91 | the phase error 2 atan(x/2) − x | gap | by subtraction its relative width is 6.5 × 10⁻⁶ at x = 10⁻⁵; the alternating series −x³/12 + x⁵/80 − ... with its tail gives full precision |
| G3 | closed_form.py:146 | √(L² + d²) − d | gap | cancels for L ≪ d; L²/(√(L² + d²) + d) is the same number |
| G4 | closed_form.py:80-147; magnetic.py:103 | dimensions at the entry | gap | `cyclotron`, `helix`, `crossed_fields`, `mirror_turning_field`, `rutherford_angle`, `closest_approach`, `parallel_wires_force` and `Loop` do not `require` their inputs; dimensions are still checked at each operation |
| G5 | lorentz.py:109-121 | `boris_orbit` at B = 0 | gap | sin(φ/2) divides; the limit sin(nφ/2)/sin(φ/2) → n is the straight line |
| G6 | lorentz.py:100-121 | Boris in uniform E ⟂ B | gap | the drift u = E × B/B² is Boris's fixed point exactly (section 4.3), so `boris_orbit` extends to crossed fields in the drift's frame and gives the proven check the simulation's runs lack |

### The tool's 100 findings

`docs/notes/RIGOR_AUDIT.md` lists 100 findings for `physics/electromagnetism/charge`. Ruled: 46 defects, 1 gap, 53 false positives.

R1, bare floats (32): 6 defects, 26 false positives.

- Defects, each a range standing on atan's series (D2): functions.py:123, 145, 147; lorentz.py:86, 91 (also G2);
  closed_form.py:127 (also D13).
- False positives, every operand a `Quantity` or a `Vector`, every float an exact binary64 constant (0.5, 2.0, 1.0)
  or Tier 1's π: closed_form.py:86, 106, 136, 147 (their defects are D12, D13, D14, G3, each in physics);
  coulomb.py:55; electrostatics.py:61 (the branch is decided by the range: line 57 refuses a straddle), 67;
  elliptic.py:75, 86, 113, 121, 128; functions.py:66, 79, 99; lorentz.py:64, 121, 131; magnetic.py:44, 45, 115,
  118, 133, 136, 138, 166.

R2, tolerances (7): 1 defect, 6 false positives.

- Defect: functions.py:47, the refusal of a radius of ½ or more, which the result does not need (elementary
  functions D6, sprint S12 retires it with Tier 0's exp).
- False positives: closed_form.py:71, 73 (half the bracket, exact); functions.py:50 and 93 (reduction thresholds,
  any value serves since the series converges on both sides); functions.py:75 and 113 (the stop sets the width, and
  the tail bound on the next lines holds at any stop).

R3, data (14): 11 defects, 1 gap, 2 false positives.

- Defects: units.py:54 twice (μ₀ and its σ, D1); units.py:62 to 65, eight figures (four masses and their σ, D1,
  D17); functions.py:47 (709, elementary functions D6).
- Gap: functions.py:33, `_TAN_PI_8` labelled "rounded up" lies 1.43 × 10⁻¹⁷ below tan(π/8); the series converges on
  both sides, so the range is sound and the label wrong (elementary functions, row atan).
- False positives: closed_form.py:47 (1.57 is a bracket end, checked by evaluation on line 48; any float below π/2
  serves); functions.py:93 (√½, a reduction threshold).

R4, assumptions (35): 18 defects, 17 false positives.

- Defects, raises without the id (D6): closed_form.py:45; coulomb.py:40, 139; electrostatics.py:57, 62;
  elliptic.py:47; functions.py:90 (elementary functions S8); lorentz.py:26; magnetic.py:71, 108, 125, 155.
- Defects, a nominal decision as well (D5): coulomb.py:42, 73.
- Defects, `require` naming A0.5's role without A11.1 (D6): charged_world.py:26; coulomb.py:123;
  electrostatics.py:35, 51.
- False positives, lines with no check to make: coulomb.py:117 (a reading's kind), 169 (the pair law's mark);
  elliptic.py:30 (a constant's comment; its defect is D3), 61 (a proof step), 72, 83 (branches to a proven method;
  their threshold is D3); functions.py:60, 63, 78, 97, 116 (proof steps); units.py:51, 52 (exact by the SI's
  definitions), 55, 56, 57, 61 (declarations, checked by the registered test of A11.2; their data defect is R3's).

R5, duplicates (12): 10 defects, 2 false positives.

- Defects, each retired by the elementary functions audit: functions.py:41 `exp`, 69 `_log_series`, 85 `log` (S12);
  107 `_atan_series`, 119 `_atan_unit`, 126 `atan`, 137 `atan2`, 151 `asin` (S16, S17, with D2 fixed first); 158
  `sin`, 165 `cos` (S15).
- False positives: closed_form.py:27 `_tan_sin_squared`, the pith balls' own function sin³θ/cos θ; dipole.py:12
  `_dot`, a dispatch between a plane's number and a vector's dot product, which calls Tier 1's dot.

R6, units: none.

## 3. Dimensions, vector notation and named laws

Dimensions. The ampere is Tier 0's fourth base dimension; every 11a unit is a product of Tier 0's and Tier 2's
(`units.py`), and every sum checks its dimension. The constructors of charges and sources `require` their charge,
current, field or moment; the closed forms and `Loop`'s radius do not (G4). `ElectricDipole` and `PointDipole` check
the first component of a vector moment, and a `Vector`'s components share one dimension (Tier 1).

Vector notation. Every force and field is a scalar times a vector or a cross product: Coulomb's
`strength * q1 * direction`, the segment's `size * unit.cross(across)`, the loop's `along * axis + outward * across`,
the dipole's `(3 m·r/r⁵) r − m/r³`, the Lorentz force `q * (E + v × B)`, Boris's `v + v × t`. In a plane B is the number
B_z, and v × (B z) is written −B (z × v) with `perpendicular`. `charged_world.electric_at` writes
`(strength / r) * d`, a scalar times the separation.

Named laws. Coulomb's law is `coulomb_force` and `coulomb_potential_energy` (and `Law.strength`, `Law.potential`);
the fields are `PointCharge`, `Shell`, `ElectricDipole`, `UniformElectricField`, `WireSegment`, `Loop`,
`PointDipole`, `SlowCharge`, `UniformMagneticField`; superposition is `field_of`, `potential_of`,
`vector_potential_of`; the Lorentz force is `lorentz_force`; the dipole's laws `dipole_energy`, `force_on_dipole`,
`torque_on_dipole`; Boris's step `boris_velocity`, `boris_step`, `boris_orbit`; the Lagrangian `charged_lagrangian`.
Biot-Savart's law has no function of its own beyond its sources; the self-field's exclusion has none (D7).

## 4. The proofs the sprints rest on

### 4.1 The shell for any exponent, and δ = 1 (H4, D4)

A point charge's potential under the bent law is φ(s) = k q r₀^δ s^(−1−δ)/(1 + δ). On a shell of radius R carrying Q
evenly, at distance r from its centre, the ring at polar angle θ has area 2πR² sin θ dθ and lies at s with
s² = R² + r² − 2Rr cos θ, so s ds = Rr sin θ dθ. Then

    φ(r) = (Q/4πR²) ∫ φ₁(s) dA = k Q r₀^δ/(2Rr(1 + δ)) ∫ from |R − r| to R + r of s^(−δ) ds.

For δ ≠ 1 the integral is [(R + r)^(1−δ) − |R − r|^(1−δ)]/(1 − δ), the code's line 67 with `_bent_power` =
s^(1−δ) r₀^δ. For δ = 1 it is ln((R + r)/|R − r|), so φ = k Q r₀ ln((R + r)/|R − r|)/(4Rr). For a δ whose range
holds 1, write I(δ) = ∫ s^(−δ) ds over [b, a] in units of r₀ and split it at s = 1 where 1 lies in [b, a]: on s ≥ 1,
s^(−δ) falls as δ rises, and on s ≤ 1 it rises, so each part is monotone in δ and lies between its values at δ's two
ends, each worked by the closed form or the logarithm. The sum of the two parts' ranges encloses I over δ's range
(item 89).

### 4.2 The loop's field (H7, G1)

With α² = (a − ρ)² + z², β² = (a + ρ)² + z², m = 1 − α²/β² = 4aρ/β² and C = μ₀I/π, the Biot-Savart integral over the
loop gives (Smythe, Static and Dynamic Electricity, 3rd ed., 1968, section 7.10; Jackson, Classical Electrodynamics,
3rd ed., section 5.5)

    B_z = C [(a² − r²) E(m) + α² K(m)]/(2α²β),    B_ρ = C z [(a² + r²) E(m) − α² K(m)]/(2α²βρ).

On the axis m = 0, K = E = π/2 and B_z = μ₀Ia²/(2(a² + z²)^(3/2)), held to 50 digits. Near the axis the bracket
X = (a² + r²)E − α²K vanishes as ρ². With K = (π/2)(1 + m/4 + 9m²/64 + ...) and E = (π/2)(1 − m/4 − 3m²/64 − ...),
a² + r² − α² = 2aρ and a² + r² + α² = 2(a² + r²) − 2aρ, the first-order terms give
(π/2)(aρ/β²)(2β² − 2(a² + r²) + 2aρ) = (π/2)·6a²ρ²/β², and the m² terms, m² = 16a²ρ²/β⁴, give −(π/2)·3a²ρ²/s² + O(ρ³)
with s² = a² + z². So X = (3π/2)a²ρ²/s² + O(ρ³), and B_ρ = 3μ₀Ia²zρ/(4s⁵) + O(ρ³), which is −(ρ/2)∂B_z/∂z, as
div B = 0 requires. The sprint for G1 sums X/ρ² as a series in m with its tail bounded (the coefficients c_n of
`elliptic.py` serve), for m below 0.01.

### 4.3 Boris's turn, its polygon, and its fixed drift (H10, H11, G6)

The step v′ = v⁻ + v⁻ × t, v⁺ = v⁻ + v′ × s with s = 2t/(1 + t²) is the rotation of v⁻ about t by the angle θ with
tan(θ/2) = |t| (Boris 1970; Birdsall and Langdon, Plasma Physics via Computer Simulation, 1991, section 4-4): the
part along t is unchanged, and the part across turns by θ with |v⁺| = |v⁻|. With t = (qB/m)(dt/2) the turn is
2 atan(ΩΔt/2) against the exact ΩΔt, so the phase error a step is

    2 atan(x/2) − x = Σ from k ≥ 1 of (−1)^k x^(2k+1)/(4^k (2k + 1)) = −x³/12 + x⁵/80 − ...,

alternating with falling terms for x ≤ 2, so its tail is below its first omitted term (G2). In a uniform B and no E
the half-step velocities are v_(j+½) = v_∥ + v_⊥ cos jφ + (b × v_⊥) sin jφ, and x_n = x₀ + dt Σ from j = 0 to n − 1,
where Σ cos jφ = sin(nφ/2) cos((n − 1)φ/2)/sin(φ/2) and Σ sin jφ the same with sin((n − 1)φ/2). The places lie on a
circle of radius |v_⊥|dt/(2 sin(φ/2)); with sin(atan u) = u/√(1 + u²), u = Ωdt/2, this is (|v_⊥|/Ω)√(1 + u²), the
radius factor. With E ⟂ B uniform, put ε = (q/m)E dt/2 and u = E × B/B². Boris's step is v ↦ R(v + ε) + ε, R the turn.
The vectors u + ε and u − ε have one length, since u ⟂ ε, and the angle between them about b has
tan(θ/2) = |ε|/|u| = (qE dt/2m)/(E/B) = qB dt/2m = |t|, so R(u + ε) = u − ε and u is the step's fixed point exactly.
Then w = v − u obeys w ↦ R w, the step of B alone, and `boris_orbit` applies to w (G6).

Boris's error where E and B vary along the path is second order and has no proven bound in this code; the simulation's
4/3 times the half-step shadow's difference estimates it (A5.6, D8). A proven bound needs Tier 5's enclosure of a
flow (`tier5_lohner_audit.md`).

### 4.4 The AGM's tail, its stop, and the series' coefficients (H14, D3)

From a₀ = 1, b₀ = √(1 − m), c₀ = √m, the a's fall and the b's rise to M, so b_n ≤ M ≤ a_n and `between(b, a)` holds
M for every m in a point's range. K = π/(2M) and E = K(1 − Σ 2^(n−1) c_n²) (Abramowitz and Stegun 17.6.3-4). Since
c_(n+1) = c_n²/(4a_(n+1)) and a_(n+1) ≥ b₀, after the stop at c_N < 10⁻¹² the next term is
2^N c_(N+1)² ≤ 2^N (c_N²/4b₀)², and each later term is at most 2(c_(n+1)/4a)² < 10⁻²⁴ times its predecessor, so the
rest is below twice the next term; the code's 4·weight·following² is that, and the factor 2 covers the roundings of
the three float operations that compute it with room 10²⁴ to spare. The stop: for a range of m with radius r, the
interval b₀ has radius about r/(2√(1 − m)); a − b of two ranges keeps the sum of their radii, so c never falls below
that radius, and once r/(2√(1 − m)) exceeds 10⁻¹² the loop runs 40 times and raises (D3). The test of `_WIDE` must
be on b₀'s radius, or the loop must fall back to `_by_its_ends` when c stops shrinking; both are sound since K rises
and E falls on [0, 1).

The coefficients: c_n = (C(2n, n)/4ⁿ)², whose numerators C(2n, n)² stay below 2⁵³ for n ≤ 14 (C(28, 14)² =
1.6 × 10¹⁵), and n c_n/(2n − 1) = 2 C(2n − 2, n − 1) C(2n, n)/16ⁿ, an integer over a power of two. Every
product and quotient that forms them in `_coefficients` and `_series_slope` is therefore exact, as `Fraction`
confirms for all 28.

### 4.5 The charged Lagrangian (H12)

With L = ½m v·v − qφ(x) + q v·A(x) and static fields, ∂L/∂v = m v + qA, whose time derivative along the path is
m a + q (v·∇)A; ∂L/∂x = −q∇φ + q∇(v·A). The Euler-Lagrange equations give
m a = −q∇φ + q[∇(v·A) − (v·∇)A] = q(E + v × (∇ × A)) = q(E + v × B), by the identity
∇(v·A) − (v·∇)A = v × (∇ × A) for a constant v.

### 4.6 The model error of a moving charge's present-place field (D14a)

A charge moving uniformly at v = βc has, at the place R from its present position at angle ψ to v, the exact field
E = k q (1 − β²) R̂/(R² (1 − β² sin²ψ)^(3/2)) and B = v × E/c² (Heaviside 1888; Jackson, 3rd ed., section 11.10).
The present-place forms of A11.8, Coulomb's k q R̂/R² and `SlowCharge`'s (μ₀/4π) q v × R/R³, are these with the
factor f = (1 − β²)(1 − β² sin²ψ)^(−3/2) set to 1. Over ψ, f runs from 1 − β² (along v) to (1 − β²)^(−1/2) (across), so
|f − 1| ≤ max(β², (1 − β²)^(−1/2) − 1). The second is at most β² while (1 − β²)(1 + β²)² ≥ 1, that is for
β² ≤ (√5 − 1)/2, β ≤ 0.786. So for β ≤ 0.786 the present-place field's model error is at most β² of its size, proven;
beyond, the expansion is no guide and Tier 11c's retarded field takes over. A source that accelerates adds the
radiation part, whose ratio to the velocity part is of the order R|a|/c² (Jackson section 14.1), a labelled estimate.

### 4.7 A conducting ball read as a point (item 86)

ρ = q δ³(r − r₀) is an identity of distributions, with no model error (`discrete_to_continuous.md`, row "A point
charge as a density"). A body is a point only by a model. A uniform rigid sphere outside itself is a point exactly
(the shell theorem, 4.1 at δ = 0). A conducting ball of radius R carrying q, at distance d from a point charge Q, is a
point charge plus its images: −QR/d at R²/d from its centre, and +QR/d at its centre to keep its charge q
(Jackson section 2.3). The force on it is
k Q q/d² + k Q² (R/d)[1/d² − d²/(d² − R²)²] = k Q q/d² − 2k Q² R³/d⁵ + O(R⁵/d⁷). Two conducting balls each polarise
in the other's field, so at leading order the point model's relative error is 2((q₁² + q₂²)/(q₁q₂))(R/d)³, 4(R/d)³
for equal charges. This is the first omitted term for Coulomb's and the pith balls' presets, and for A11.89's touching
balls (charges.py:137-141).

### 4.8 Coulomb's balance of 1785 as a test of δ (D18)

The balls on an arm of length l, separated by the angle θ, lie 2l sin(θ/2) apart; the push along the chord has the
moment arm l cos(θ/2), so under F ∝ r^(−2−δ) the torsion is T = A cos(θ/2)/sin^(2+δ)(θ/2). Coulomb's three trials
(pp. 572-574: θ = 36°, 18°, 8.5°; T = 36°, 144°, 575.5° as recorded in `INVERSE_SQUARE`) give, by least squares on
ln T − ln cos(θ/2) = ln A − (2 + δ) ln sin(θ/2), the exponent 1.907, δ = −0.093. Coulomb states the needle's rest
uncertain by 2 or 3 degrees (p. 574). Read as a maximum of 3° on each separation (A0.40, σ = 3°/√3), propagated
through the fit, σ(δ) = 0.29, and δ/σ = −0.32: Coulomb's trials agree with the inverse square and bound |δ| below
about 0.96 at 3σ. The reduction is this audit's; the leak (a degree in three minutes at 30°, p. 575) and the balls'
polarisation (4.7) are systematic terms beside it. Cavendish's 1/50 (1773) and the later bounds are upper limits
with no stated confidence, held as such.

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A11.1 | charges.py:99-112, 594-596 | a charge requires its dimension and a mass; our universe refused while a charge leaks, with the id | holds; the `require` at 106 names no id (D6) |
| A11.3, A11.81 | charges.py:469-530 | the scene's law read from its rules and handed to every source | holds; the range check is D5 |
| A11.6 | charges.py:249-260, 549-552 | the bend's share along v, refused outside [−1, 1] | the raise at 552 lacks the id (D6); the share's direction decided on a midpoint (D10) |
| A11.8, A11.13 | charges.py:196-231, 420-433 | present-place fields; momentum withheld where moving charges' magnetic forces act | holds as declarations; no model error (D14a) |
| A11.12 | charges.py:262-366 | Boris's step with the shadow's estimate | an estimate read as a range, input ranges dropped (D8); q = 0 ± r unturned (D9) |
| A11.14 | charges.py:39, 434-440; charge_readings.py:146-201 | β read, flagged past 0.01; 1 − 1/γ shown beside | holds as a flag; the model error is shown beside the run and left out of its range (D14e); π bare (D11) |
| A11.15 | charges.py:325-336 | a charged body under a spring or in gravitation between bodies refused | the raise at 331 lacks the id (D6) |
| A11.16 | charge_readings.py:18-145; charge_drawing.py | ranges kept on grids of 16 cells or fewer; lines and contours are drawing, labelled | holds; charge_drawing.py:123's 10⁻³ m is a drawing margin, registered as such |
| A11.17, A11.18 | charges.py:166-185, 420-433 | the sources' momentum withheld; every bent law named in the readings | holds |
| A11.88, A11.89 | charges.py:113-145, 268-276, 326-328 | Stokes's drag and the touching balls, refused with the ids | holds as checks; the drop's relaxation is exact for a push constant over the step, which the run does not check, and the touching balls carry no model of their polarisation (4.7) |

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
c9734071. Refusals are written in the `enforce` form of `docs/project/plans/creative_mode.md` section 1; until
`mathematics/enforcement.py` lands, a sprint raises the same error with the id in its message, and
the creative mode's sprint converts it. New ids start at A11.90, the next free on `main`. None touches `quantity.py`,
so these run beside other tiers' sprints; sprints 1 and 7 touch `functions.py` and `elliptic.py`, which the
elementary functions audit's S12, S15 to S17 and S25 also touch, so they go first and those follow.

### Sprint 1: atan's coefficients counted (D2)

In `functions._atan_series` (functions.py:111) write `term = power_ / float(n)` and negate it where `sign` is −1, so
that Tier 0's division counts the rounding of 1/n (its exactness test p == a fails and it adds half an ulp). Proof:
the series' terms are then each enclosed; the alternating tail bound on line 116 is unchanged. The test: 4000 atan
ranges at y = 10^u, u uniform in (−6, −0.4), each tested as the exact interval [value − radius, value + radius]
against the series in 70 digits (`decimal`), with 0 failures; and `boris_phase_error(Quantity(0.0011208696354541212))`
holds −1.173502407060592433 × 10⁻¹⁰. Tell the elementary functions audit's S16 to copy the corrected series.

### Sprint 2: the constants from their decimals (D1)

In `units.py` build μ₀ as `decimal("1.25663706212e-6", NEWTON / (AMPERE * AMPERE))` widened by three times the decimal
`0.00000000019e-6` taken by its upper end, and the four masses likewise, so that each range holds the decimal centre
± 3σ exactly. The test, with `Fraction`: for each constant, value − radius ≤ centre − 3σ and value + radius ≥ centre +
3σ, with the printed centre and σ as fractions. Where the record lives is question 1; the sprint keeps the figures
in `units.py` and cites CODATA 2018 on each line until the owner answers.

### Sprint 3: δ checked on its range (D5, D6)

`checked_excess` takes a `Quantity` or a number and decides on the range:
`enforce("A11.3", decided(lower >= LEAST_EXCESS and upper <= MOST_EXCESS), "the exponent's excess delta lies within -0.5 and 1")`,
where a range partly outside is UNDECIDED. `Law.__init__`'s sign check becomes
`enforce("A11.81", sign in (1.0, -1.0), "Coulomb's law has the sign +1 or -1")`. The tests: 0.9 ± 0.2 raises
`IndeterminateError` naming A11.3; 1.5 raises naming A11.3; a sign of 0.5 raises naming A11.81.

### Sprint 4: the shell at δ = 1 and across it (D4)

In `Shell.potential_at`, where δ's range is the point 1, return k Q r₀ ln((R + r)/|R − r|)/(4Rr) with Tier 11a's log;
where δ's range holds 1 and more, use the split integral of section 4.1, each part between its values at δ's ends.
The tests: at δ = 1, R = 1 m, r = 2 m, the potential holds k Q ln 3/8 m⁻¹; at δ = 1 − 10⁻⁹ the closed form and the
log agree within their ranges; at δ = 1 ± 0.01 the range holds both ends' values.

### Sprint 5: every refusal names its id (D6)

Add the id to each raise in coulomb.py:41, 74, 140 (A11.81, A11.3, A11.1); electrostatics.py:58, 63 (A11.3 and
A0.11, the shell's surface and centre); magnetic.py:72, 126 (A11.9), 109, 156 (A11.7); lorentz.py:27 (A11.7);
elliptic.py:48, 64 (A11.10); closed_form.py:46, 49 (A11.81, A11.3); charges.py:331 (A11.15), 552 (A11.6). The
`require` lines citing A11.1 gain a following
`enforce("A11.1", charge.dimension == COULOMB, "a body's charge is in coulombs")` or pass the id into `require`'s role
text. The test: one call per line, each raising an error whose message holds its id.

### Sprint 6: a point source read at its own place (D7, item 86)

Register A11.90, "A point source is read away from its place": a point charge, dipole or slow charge has no finite
field or potential at its own place, and a charge feels no field of its own (the self-field excluded, j ≠ i). At the
entry of `coulomb_force`, `coulomb_potential_energy`, `PointCharge.potential_at`, `ElectricDipole.potential_at`,
`PointDipole.field_at` and `vector_potential_at`, `SlowCharge.field_at` and `vector_potential_at`, and
`charged_world.electric_at`, decide the squared distance by its range:
`enforce("A11.90", decided(d2.lower > 0.0, d2.upper > 0.0), "a point source's field is read away from its place")`,
true where the range is surely above zero, UNDECIDED where it holds zero and more, false where it is the point zero.
Cite A11.90 on the skip lines coulomb.py:168, charged_world.py:57, charges.py:203. The tests: the potential at the
charge's own place raises naming A11.90; at a ranged place holding it raises `IndeterminateError` naming A11.90 and
A0.11; 1 mm away it holds k q/(1 mm).

### Sprint 7: the AGM's stop for ranged m (D3)

In `k_integral` and `e_integral`, take the ends (`_by_its_ends`) where `m.radius > _WIDE` or
`m.radius > 2e-12 * sqrt(1 - m.upper)`, the second from section 4.4 (b₀'s radius r/(2√(1 − m)) must stay below the
stop 10⁻¹²), and write that derivation on the line. In `_agm`, the raise after 40 steps names A11.10. The tests:
K(0.99 ± 10⁻¹³), K(0.9999 ± 5 × 10⁻¹⁴) and K(1 − 10⁻⁶ ± 10⁻¹³) return ranges holding K at both ends of m, computed
at the points.

### Sprint 8: crossed fields at right angles (D12)

Register A11.91, "Crossed fields": the drift E × B/B² and the cycloid hold for E ⟂ B and |E| < c|B|. In
`crossed_fields`, `enforce("A11.91", decided(E·B's range is the point 0), "E lies across B")` with UNDECIDED where
E·B's range holds 0 and more, and `enforce("A11.91", |E|.upper < (c |B|).lower, "the drift is below light's speed")`.
The tests: E ∥ B raises naming A11.91; E ⟂ B returns E/B and 2m|E|/(|q|B²).

### Sprint 9: the inverse-square forms refuse a bent law (D13)

At the entry of `pith_ball_angle`, `rutherford_angle` and `closest_approach`,
`enforce("A11.3", law.delta == 0.0, "this closed form is the inverse square's")`; in `closest_approach`,
`enforce("A11.81", law.sign == 1.0, "the closest approach is a repelled charge's")`. The tests: δ = 0.5 raises naming
A11.3 in each; the sign −1 raises in `closest_approach`; our law gives the values of section 1.

### Sprint 10: a loop in space names its axis (D16, G4)

`Loop.__init__` requires the radius in metres, and in space
`enforce("A11.9", axis is not None, "a loop in space names its axis")`; `cyclotron`, `helix`, `crossed_fields`,
`mirror_turning_field`, `rutherford_angle`, `closest_approach` and `parallel_wires_force` `require` their inputs.
The tests: a loop in space without an axis raises naming A11.9; a radius in seconds raises `DimensionError`.

### Sprint 11: decisions by the ranges in the simulation (D9, D10, D11)

In `charges._turn`, skip the turn where q's range is the point zero (`q.lower == 0.0 == q.upper`). In `forces`, the
share along v decides on `speed.lower > 0.0` and, where the range holds zero, adds the share's range
±|along| |q| |v × B| in every direction (item 89: covered). `speed_of`'s fallback takes its top with Tier 0's `sqrt`
of the sum of the squared upper ends. In `charge_readings.cyclotron`, the turns a revolution are `2.0 * PI / omega_dt`
and the Newtonian phase `2.0 * PI * _short(beta)`, with Tier 1's PI. The tests: a charge 0 ± 10⁻²⁰ C in B = 1 T
moving at 1 m/s is turned; the cyclotron reading's phase lag holds the 50-digit value.

### Sprint 12: the moving charge's model error (D14a, D15)

Add `magnetic.present_place_error(beta)`, returning β² as a quantity and raising
`enforce("A11.8", beta.upper <= 0.786, "the present-place field is a guide below beta 0.786")` above, with section
4.6's proof in its docstring (0.786 rounded down from √((√5 − 1)/2) = 0.78615). `SlowCharge` and
`charges.magnetic_at`'s `between` branch report it beside the field; A11.8's text names the criterion and the model
error, and the acceleration's R|a|/c² as a labelled estimate. The tests: at β = 0.1 the error is 0.01 of the field;
the exact Heaviside field at ψ = 0 and π/2 lies within the present-place field ± β² of it, worked in `decimal`.

### Sprint 13: the Newtonian forms carry γ − 1 (D14b, D14e, D15)

`cyclotron`, `helix` and `crossed_fields` return beside each value its Newtonian model error, the period and the
radius's relative error γ − 1 = β²/(√(1 − β²)(1 + √(1 − β²))), worked without cancellation, β = v/c (or E/(Bc) for
the drift). A11.14 becomes a model error: `charges.betas` reports it, readings combine it with the run's range, and
FAST goes; `enforce("A11.14", beta.upper < 1.0, "a charge moves below light's speed")` is the refusal. The tests: a
proton at 10⁷ m/s has the cyclotron period's model error 5.6 × 10⁻⁴; β = 1 raises.

### Sprint 14: Rutherford's recoil (D14d)

`rutherford_angle` takes the nucleus's mass (optional, default none) and returns the lab-frame angle from
tan θ_lab = sin θ_cm/(cos θ_cm + m/M), θ_cm from the formula with the reduced mass; with no mass it returns the fixed
nucleus's angle and the model error m/M of tan(φ/2), labelled. Proof: the two-body problem reduces to one body of the
reduced mass μ = mM/(m + M) at the same separation, and the lab angle follows from the centre of mass's velocity
(Goldstein, Classical Mechanics, 3rd ed., section 3.11). The test: an alpha on gold at 2° in the frame of the mass
centre lies within the stated model error of the fixed nucleus's angle.

### Sprint 15: the conducting ball's model error (item 86)

Add `coulomb.conducting_ball_error(q1, q2, radius, distance)`, returning 2((q₁² + q₂²)/(q₁q₂))(R/d)³ with section
4.7's proof, and report it beside the force in the pith balls' and Coulomb's presets and A11.89's balls. Register the
passage in A11.3's text: a charged body read as a point, criterion R/d, model error as above. The test: two equal
balls of radius 1 cm at 10 cm carry 4 × 10⁻³ of the force; the exact two-sphere force (the image series to 20 images,
Smythe 5.08) lies within the point force ± that share plus the next order's.

### Sprint 16: the adiabatic mirror labelled (D14c)

`mirror_turning_field` and `loss_cone` return their values with the label of an estimate (the Tier 5 audit's form,
A0.27), its criterion r_L|∇B|/B named in A11.12's or a new A11.92's text, since μ's change has no closed bound for a
general bottle. The test: the label is present and names the criterion.

### Sprint 17: Coulomb's trials as a test of δ (D18)

In `simulation/datasets/electrostatics.py`, `_balance` and `_fitted` work in Tier 1's sin and cos and Tier 11a's
log and exp on quantities; add a derived entry "Coulomb's δ from his three trials", −0.093 with σ = 0.29 from the
needle's rest (p. 574) read as a maximum of 3° on each separation (A0.40), labelled as this audit's reduction; the
Cavendish and Maxwell bounds take `decimal("0.02")` and the fraction 1/21600 as a ratio of decimals. The preset
`COULOMBS_BALANCE` prints the verdict in σ. The test: the entry's value and σ match section 4.8's within 0.001.

### Sprint 18: Boris's run labelled, its inputs kept (D8)

This waits on the Tier 5 audit's form for a labelled estimate (A0.27, A5.6). Then `charges.step` marks the widened
places and velocities as estimates and keeps the main run's ranged state where `.nominal()` now drops it, and for a
charge in one uniform B, or uniform E ⟂ B, checks the run against `boris_orbit` (with sprint 20's drift frame) and
the exact orbit, both proven. The tests: a cyclotron run's place carries the estimate's label; its range holds
`boris_orbit`'s at every step; a 1 % range on the charge widens the place after 100 steps by more than after 1.

### Sprint 19: Boris's phase error by its series, and the loop near its axis (G1, G2)

`boris_phase_error` sums −x³/12 + x⁵/80 − ... to a term below 2⁻⁶⁰ of the first, its tail the next term (section 4.3),
for x ≤ 1, and keeps the subtraction above. `Loop.field_at` sums B_ρ/ρ by its series in m for m < 0.01 (section 4.2).
The tests: at x = 10⁻⁵ the relative width is below 10⁻¹⁵; the loop at x ranged ± 10⁻⁹ m on its axis returns B_z
holding μ₀Ia²/(2(a² + z²)^(3/2)) and B_ρ within 10⁻⁹ of 0.

### Sprint 20: Boris in crossed fields and at B = 0 (G5, G6, G3)

`boris_orbit` takes an optional uniform E ⟂ B and works in the drift's frame (section 4.3); where B's range is the
point zero it returns x₀ + n dt v. `parallel_wires_force` writes L²/(√(L² + d²) + d). The tests: 100 Boris steps in
crossed fields worked in 50 digits lie within `boris_orbit`'s range; B = 0 gives the straight line; at L = 10⁻⁶ d the
force holds μ₀I₁I₂L²/(4πd²) to 12 digits.

### Sprint 21 onward: the work of other audits

From the elementary functions audit: S8 (functions.py:90's id), S12 (exp, log, power from Tier 0; functions.py:47's
refusal goes), S15 (sin and cos through Tier 1's reduction), S16 and S17 (atan, atan2, asin from Tier 5's
`inverse_circular.py`, after sprint 1), S25 (the AGM's bracket from the one named mean, `_agm` keeping its sum of
c_n²). The datasets audit takes `charges_history.py`'s Millikan records, whose times, radius, density, temperature,
pressure and volts are held as plain numbers with the unit in a note (rule 2).

## 7. For the owner

The code is sound over almost all of its range: Coulomb's law, the fields, the loop's elliptic integrals, Boris's
step and its closed-form orbit, and the Lagrangian enclose the exact values in the runs made (800 elliptic checks,
2000 radius-factor checks, 100 Boris steps, the loop's axis, 0 failures). The defects are an uncounted rounding in
atan that misses the exact value by up to 7 × 10⁻²¹ of it (D2, handed to the elementary functions audit), constants
a hair narrower than their 3σ (D1), an AGM that never stops for ranged m near 1 (D3), the shell at δ = 1 (D4),
decisions on midpoints (D5, D9, D10), closed forms used outside their conditions (D12, D13), a run whose ranges are an
estimate with the inputs' ranges dropped (D8), the model errors of the present-place field, the Newtonian forms, the
mirror, the recoil and the conducting balls missing (D14, item 86), and refusals without their ids (D6, D7).

Six questions.

1. The measured constants (μ₀, the particle masses) are CODATA figures written in `units.py`. Rule 3 asks for a
   dataset record read by the code, and `engine/` never imports `simulation/`. Recommended: a record module on the
   engine's side (the `measured` and `Source` form of `simulation/data.py`, moved to Tier 0 in a logged re-opening),
   with `simulation/datasets/` re-exporting it, so one record serves both.
2. Boris's runs in fields that vary carry an estimate (D8). Recommended: label it now (sprint 18), keep the proven
   closed orbit as the check where the fields are uniform, and take a proven bound from Tier 5's flow enclosure once
   its L-sprints land.
3. The bent law reaches δ = 1, the inverse cube, where the shell's closed form becomes a logarithm (D4). Recommended:
   build the logarithm and the split across δ = 1 (sprint 4), so the inverse-cube universe runs; the alternative is
   to make the range [−0.5, 1).
4. Coulomb's 1785 trials give δ = −0.093 ± 0.29 with "2 or 3 degrees" (p. 574) read as a maximum of 3° on each
   separation (section 4.8). The reading is this audit's. Recommended: approve it as a labelled reduction beside the
   printed figures, with the leak and the polarisation named as systematic terms.
5. A11.14 flags β above 0.01, a fixed threshold. Recommended: carry γ − 1 as the Newtonian model error beside every
   charged run and closed form, combined with σ in comparisons, and refuse only at β ≥ 1 (item 72; sprint 13).
6. The present-place field of a moving charge has a proven model error β² up to β = 0.786 (section 4.6).
   Recommended: refuse beyond 0.786 in our universe, where Tier 11c's retarded field is the model, and carry β²
   below it (sprint 12).

## Pass 1 (2026-10-15)

The window's pass over Tier 11a (`docs/project/plans/archive/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `physics/electromagnetism/charge/`, `simulation/presets/tier11a.py` and `tier11a_history.py` (23 presets),
`docs/notes/tier_notes/tier11a.md` (307 lines), `docs/lab/walkthrough/tier11a.md`, the guide page `tier11a_boris.html` and this
audit, on `main` at 8b481708. Checks run: a script over the 23 keys (each has an explainer and a link from the notes;
`MILLIKANS_DROP_FALLING_AND_RISING` and `COULOMBS_BALANCE` are absent from the walkthrough); `tier11a.md` searched for
"model error" (no hit), for Du Fay and Franklin (no hit), for the inertia of charge (no hit), for carriers and dQ/dt (no
hit); the long literals of the presets; a search of `viz/` for each Tier 11a Scene call.

What this audit did not cover, or left open where an owner item has since decided:

- Item 95, Tier 11a (1), the engine-side record module in Tier 0 that `simulation/datasets/` re-exports, has no sprint;
  item 97 (1) puts CODATA 2022 in one record shared by μ₀, the dalton and the particle masses. Tier 5's Pass 1 (P5)
  waits on the same module.
- Item 95, Tier 11a (2): Boris's runs in varying fields proven after Tier 5's L-sprints; sprint 18 labels them, and the
  proof has no sprint.
- Discrete to continuous (item 86; `discrete_to_continuous.md` section 2, Tier 11a's rows and section 3, items 1 and 3):
  sprints 6 and 15 take the point source and the conducting ball; the current as dQ/dt from carriers, with its 1/√N
  fluctuation, and the charged shell from point charges have no id and no preset.
- The owner's item 52 (charge with the rigour given to mass and gravity) and notes of 2026-10-08, item 4 (the leap from
  gravitational mass to charge, "an electric mass" with no equivalence to inertia): the lesson tells no history of the
  two kinds of charge (Du Fay 1733, Franklin 1747) and no account of charge as a source against mass as inertia.
- Model errors (item 72): `tier11a.md` names none, though sprints 12, 13 and 15 add three.
- Step sizes and stops computed by hand: `tier11a.py:66-219` set dt and the stop as decimals worked from Ω = qB/m
  ("Omega dt = 0.01"), 1.04397e-10 s and the like, figures that change when a mass or a charge record changes.
- The sandbox: `add_point_charge`, `add_charge`, `add_wire`, `add_loop`, `add_uniform_electric_field`,
  `add_uniform_magnetic_field`, `add_plates`, `add_shell` and `add_monopole` have no control (no hit in `viz/`).

### Sprint P1: the record module in Tier 0 (item 95, Tier 11a (1); a logged re-opening of Tier 0)

The worker moves `Source`, `measured`, `stated`, `quoted`, `upper_limit` and their `Measurement` from
`simulation/data.py` into `physics/kinematics/records.py`, `simulation/data.py` importing them back so every
present import keeps working, and logs the re-opening in `tier0.md`. The test: `simulation.data.measured is
records.measured`; `tests/test_architecture.py` passes (Tier 0 imports nothing later). The review checks no engine
module imports `simulation/`.

### Sprint P2: CODATA 2022 in one record (item 97 (1)), after P1

The worker writes the CODATA 2022 constants the engine reads (e exact, h exact, c exact, μ₀ with its σ, m_e, m_p, the
dalton, α) as one record in the module of P1, with the CODATA 2022 adjustment's publication (Mohr, Newell, Taylor and Tiesinga) as source, read for its tables, and
`physics/electromagnetism/charge/units.py` reads them; CODATA 2018's μ₀ stays as a historical record where a preset cites it. The
test: μ₀'s σ equals CODATA 2022's; every Tier 11a test touching the constants passes. The review checks each figure
against the publication.

### Sprint P3: step sizes and stops from the records

The worker computes each preset's dt and stop in `tier11a.py` from the particle's record and the field, Ω = |q| B / m,
dt = 0.01 / Ω and the stop a count of turns, in place of the hand-worked decimals (lines 66 to 219). The test: no
`decimal("1.04397e-10"` and kin remain; each preset's run gives its explainer's figures within the ranges. The review
spot-runs `CYCLOTRON_ORBIT` and `MASS_SPECTROMETER`.

### Sprint P4: Boris's runs proven in varying fields (item 95, Tier 11a (2)), after Tier 5's L2s to L6s and sprint 18

The worker encloses Boris's run in a field that varies (`MAGNETIC_BOTTLE`, `AURORA`) by Tier 5's flow enclosure, the
label of sprint 18 lifted where the enclosure holds, the closed orbit staying the check in uniform fields. The test:
`MAGNETIC_BOTTLE`'s enclosure at its stop holds a 50-digit reference run from a point of the start's box. The review
checks the enclosure's hypotheses.

### Sprint P5: a current from electrons (item 86; discrete_to_continuous.md section 3, item 1)

The worker registers the passage (a new A11a id): the criterion N, the carriers crossing a section in the window the
run resolves; the model error the relative fluctuation 1/√N for independent carriers (Schottky 1918). A preset
`A_CURRENT_FROM_ELECTRONS`: carriers drifting through a wire's section, the current counted over windows of growing
length, its relative spread printed beside 1/√N and the steady I = dQ/dt it tends to. The test: the spread over 100
windows lies within its sampling range of 1/√N. The review checks the counting is of discrete crossings.

### Sprint P6: a shell from point charges (item 86; discrete_to_continuous.md section 3, item 3)

A preset `SHELL_FROM_POINT_CHARGES`: N equal charges spread over a sphere (N = 12, 42, 162 and 642 on the
subdivided icosahedron), the field at points inside printed beside Gauss's zero and its fall with N, the model error of
the continuous shell registered as a passage with its criterion (the spacing over the distance to the shell). The test:
the field at the centre is zero within its range by symmetry, and off centre it falls as N grows. The review checks
the passage's bound against the multipole expansion of the lattice.

### Sprint P7: the two kinds of charge, told (item 52; notes 2026-10-08, items 2 and 3)

The worker adds to `tier11a.md` the history of charge as the experiments found it: Gilbert's versorium (1600), Gray's
conduction (1729), Du Fay's two electricities (1733), Franklin's single fluid and its sign (1747), Watson's and
Franklin's conservation, each experiment told with its setup and what it showed, then the modern statement mapped term by
term, and a preset `DU_FAYS_TWO_ELECTRICITIES` (rubbed glass and amber, their attractions and repulsions). The
checkable result: the section with its sources; the preset's figures read from its run. The review checks each source.

### Sprint P8: charge beside mass (notes 2026-10-08, item 4)

The worker adds to `tier11a.md` the leap from gravitational mass to charge: charge is the source and receiver of the
electric force as gravitational mass is of gravity, and no law ties it to inertia; q/m varies from body to body, so a
uniform electric field accelerates bodies differently, while a uniform gravitational field does not. A preset
`CHARGE_IS_NO_INERTIA`: an electron, a proton and a charged drop in one uniform field beside the same three in a uniform
pull, their accelerations read from the run, set beside Thomson's e/m and Millikan's e (`electron.py`,
`charges_history.py`). The test: the electric accelerations differ by the q/m ratios and the gravitational ones agree.
The review checks the passage against Tier 2's "Three masses".

### Sprint P9: Maxwell's null test and its successors as records

The worker records the null tests of the inverse square that `tier11a.md` cites as upper limits (`upper_limit`,
`docs/guides/data.md`): Cavendish (1773, the 1/50 bound), Maxwell (1873, *Treatise*, art. 74), Plimpton and Lawton (1936) and
Williams, Faller and Hill (1971), each with its confidence as printed, and `CAVENDISHS_SHELL` sets δ beside each.
The checkable result: each record's page; the evidence rows read "allowed" for δ = 0. The review checks each bound's
form (on δ or on a photon mass).

### Sprint P10: the model errors in the lesson, after sprints 12, 13 and 15

The worker adds to `tier11a.md`'s "What the model leaves out" each model error the run carries: the present-place
field's β² up to β = 0.786 and the refusal beyond (sprint 12), γ − 1 for the Newtonian forms (sprint 13), the conducting
ball read as a point (sprint 15), each with the figure a preset's run prints. The checkable result: each figure appears
in its preset's output. The review re-runs one preset.

### Sprints P11 and P12: the sandbox's charges and fields

The worker adds controls, each with a tooltip: P11 `add_point_charge` and `add_charge` (a charge on a body with a mass),
`add_uniform_electric_field` and `add_uniform_magnetic_field`; P12 `add_wire`, `add_loop`, `add_plates`, `add_shell`
and `add_monopole`. The test of each: a `viz` test adds the object and reads it back. The review builds
`DRIFT_IN_CROSSED_FIELDS` by hand in the sandbox.

### Sprint P13: the families of Tier 11a in the notes, and the classification (item 69; C14 after sprint 5)

The worker adds the table "Every topic and its family" (Coulomb's law, the field and the potential, currents and the
magnetic field, motion in fields, the third law between moving charges), the six slots each, a preset key or "missing"
with its sprint, and sets each A11a id's `liftable` slot with its reason by sprint 5's kinds (the Lenz sign of item 95
is Tier 11b's). The checkable result: every key loads; the C14 registry test passes. The review checks the slots and
the reasons.

### Sprint P14: the walkthrough, the explainers and the Measured rows read from runs

The worker adds `MILLIKANS_DROP_FALLING_AND_RISING` and `COULOMBS_BALANCE` to the walkthrough, runs the 23 presets and
the new ones, and checks every figure of their explainers and of `tier11a.md`'s "Measured results and their verdicts"
against the output. The checkable result: the list of keys, each marked checked. The review re-runs three presets.

### Sprint P15: the presets in vector notation, after Tier 1's P8

As Tier 1's P9: `tier11a.py` and `tier11a_history.py` (12 component-built vectors; the plates' field written as a
scalar times `Y_HAT`). The test: every preset's readings unchanged bit for bit. The review reads each changed line.
