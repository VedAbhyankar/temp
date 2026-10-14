# Tier 9's oscillation: the rigour audit

Written 2026-10-14 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 9). It audits `engine/tier9_oscillation/` on `main` at 757af9c2: `units.py`, `functions.py`, `elliptic.py`,
`closed_form.py`, `spring.py`, `driving.py`, `system.py`, `stepping.py`, `linear.py`, `chain.py`, `string.py`,
`rigid_limit.py`, `air_drag.py` and `assumptions.py`, with the simulation code that enforces Tier 9's assumptions
(`simulation/oscillator.py`, `simulation/oscillation.py`, and the A9 lines of `simulation/scene.py`). `Quantity`
belongs to the Tier 0 audit, vectors to the Tier 1 audit, the integrators to `tier5_calculus_audit.md`; Tier 9's exp
and log belong to `elementary_functions_audit.md` (its D5 and D6, sprints S5 and S11), cited here and audited there.

Line numbers are those of `main` at 757af9c2. The runs are two scratch scripts; every closed form was set against
the same formula worked to 50 digits in `decimal` (exp, cos and sin summed from their series), the rational constants
against `fractions.Fraction`.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether one range enters twice and widens the result (the dependency
problem: Moore, Kearfott and Cloud, *Introduction to Interval Analysis*, SIAM 2009, section 4.1); whether its
refusals raise with an assumption id on the line of the check (owner item 81); whether each comparison decides by the
ranges or refuses (item 76); whether it is written in vector notation; whether the law it computes is a named
function; whether a truncated model carries its model error (`docs/DATA.md`, "A model's own error"), the passage from
the chain to the string above all (item 86, `docs/plans/discrete_to_continuous.md`); and whether each tolerance names
its derivation.

The runs:

- `damped` against x = e^(−γt)(x₀ C + (v₀ + γx₀) S) and its velocity, worked to 50 digits, at random exact inputs,
  500 under-damped, 500 over-damped and 500 within one part in 10⁶ of critical: 0 failures in 3000 checks. With
  γ − ω₀ = 2⁻⁴⁰ the series about critical damping gives x(3 s) 3.3e-16 m wide.
- `damped` with γ = −2 s⁻¹ (a damping fed by an outside source, which A9.3 admits) and ω₀ = 1 s⁻¹: `regime` says
  "under", and the call raises "has no real square root" at t = 2 s (D1).
- `LineBound` beside its own run, 600 steps of 0.01 s at ω₀ = 2 s⁻¹, γ = 0.1 s⁻¹, against the 50-digit closed form:
  0 failures under each of the three integrators. The bound is sharp: forward and symplectic Euler's errors reach
  0.994 of their bounds, Verlet's 0.416.
- `arithmetic_geometric_mean` at 2000 random pairs with relative radius 0, 1e-12 and 1e-6, against the 50-digit mean
  at both corners: 0 failures. At M(1, b) for b from 0.5 to 1e-12 the stop at line 26 never fires: all twelve steps
  run, and the range is 4.3e-14 to 6.3e-14 of the mean wide (D3).
- `steady_push_bound`, Hertz's push and Hertz's energy against 2/3, 4/3 and 8/15 exactly: 2000 failures in 2000 at
  powers of two; at E = R = d = 1 the push is the point 1.3333333333333333 N of radius 0, which excludes 4/3 (D2).
- `spring_with_mass` at 300 random m_s/m from 0.01 to 20 against a 50-digit bisection: 0 failures, 1.6e-15 wide at
  m_s = m. At m_s/m = −0.5 it returns |x| ≤ 2e-18 s⁻¹, a root of β tan β = m_s/m on (0, π/2) that does not exist
  (D11).
- `String` at r = 0.5, 50 cells, plucked 1 cm high, 200 steps, against d'Alembert's solution of the continuous
  string from the same nodes: 1.1e-3 m apart, beside a declared radius of 7.6e-14 m (D5).
- The string's radius sum n Σe − Σ m e in floats against `Fraction`: 7.2e-16 relative at 10³ steps, 1.4e-14 at 10⁵,
  inside the margin 1e-12 in these runs; the margin is underived (D4).
- `driven` with γ = 0 and Ω = ω₀ ± 1e-9: refused by A0.11, the divisor D² holding zero (G1).
- The free chain's lowest mode: exactly 0 with radius 0, so `chain_state` takes its translation branch (H7).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the
theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | closed_form.py:53-108 | x = e^(−γt)(x₀C + (v₀ + γx₀)S), v likewise, C = cosh μt, S = sinh(μt)/μ, μ² = γ² − ω₀², in each regime (A9.15) | holds for γ ≥ 0 | 3000 checks, 0 failures; section 4.1. The near-critical tail at lines 90-94 is a float quotient rounded to nearest; `widened_by`'s `_up` multiplies by at least 1 + 2⁻⁵⁰ and covers its half ulp (quantity.py:235-240), unwritten on the line. The docstring at line 79 says "/ 12" where the code divides by (2n + 1)(2n + 2), the correct ratio |
| H2 | closed_form.py:40-50 | the regime decided on the range, the series where it is undecided (A9.15, item 76) | holds for γ ≥ 0 | an undecided range takes the series that is valid on both sides, so no refusal is needed. For γ < 0 the decision is wrong (D1) |
| H3 | closed_form.py:111-143 | P = f(ω₀² − Ω²)/D², Q = 2fγΩ/D²; undamped resonance (f/2ω₀) t sin(ω₀t + φ) | holds | substituted into x'' + 2γx' + ω₀²x = f cos(Ωt + φ), both match term by term (section 4.2); the start's matching (x₀ − P c₀ − Q s₀, v₀ − (Q c₀ − P s₀)Ω) checked at t = 0 |
| H4 | closed_form.py:146-165, 189-215 | F₀/(2mω₀); 2F₀/(m\|ω₀² − Ω²\|); √(g/L), √(g/L + 2k/m); √(M/3k); √(k/(m + m_s/3)); 1/M(1, cos θ₀/2); 1/M(1, cos θ₀); 4K(κ)/√(ω₀² + (c/m)A²) | holds | each derived (section 4.3); the slinky's √(M/3k) from momentum Mgt at the front and the front's place (Mg/k)(σ − σ²/2). Rayleigh's frequency lacks its model error (D18) |
| H5 | closed_form.py:168-186 | β tan β = m_s/m bisected on (0, π/2), the bracket kept where the sign is decided | holds for m_s/m > 0 | f(β) = β sin β − μ cos β rises on (0, π/2) for μ > 0, so a bracket whose two ends have surely opposite signs holds the root for every μ in its range; 300 checks, 0 failures |
| H6 | linear.py:1-146 | the global error of a linear oscillator's run, proven (A9.6) | holds | the recursion e_(n+1) = φe_n + (Φ − φ)(y_n − y_p) + (S(y_p) − y_p(t_(n+1))) + r_n follows from the step's being affine (section 4.4); ‖φ‖ ≤ 1 in the energy norm for γ ≥ 0 and ≤ e^(2\|γ\|h) below; 1800 checks, 0 failures, the bound sharp to 0.6 % under Euler |
| H7 | chain.py:42-97 | the three chains' modes in closed form; projections; the zero mode (A9.16) | holds | the matrices are symmetric tridiagonal with the sine and cosine eigenvectors of section 4.5, so the eigenvalues are proven by the closed form with Tier 1's ranges, and the shapes are orthogonal; a projection on shapes held as ranges encloses the projection on the exact shapes. The Tier 1 audit's G8 (no matrix type) leaves this sound; it waits on `mathematics_advanced.md` 2.2 for unequal chains (G7) |
| H8 | chain.py:100-132 | a√(k/m); 2√(k/m)\|sin(qa/2)\|; a√(k/m)cos(qa/2); (qa)²/8; √(km); (Z₁ − Z₂)/(Z₁ + Z₂) | holds | 1 − cos x ≤ x²/2 for every real x bounds the group speed's shortfall. The frequency's own shortfall, (qa)²/24, is missing (D6) |
| H9 | rigid_limit.py:1-65 | (2/3)aτ² and aτ under a steady push; Δv τ after a blow; τ < (√3/2)dt (A9.14) | holds, except D2 | section 4.6: φ'' = a/c², φ'(0) = −aL/c², φ'(L) = 0, mean zero, so max\|φ\| = aL²/(3c²) at the pushed end and \|u − rigid\| ≤ 2 max\|φ\| |
| H10 | elliptic.py:18-46 | M(a, b) between its iterates; K(k) = π/(2M(1, √(1 − k²))); T/T₀ = 1/M(1, cos θ₀/2) (A9.23) | holds, except D3 | M rises in both arguments, so the hull of the iterates' ranges holds M over the input box; 2000 checks, 0 failures; the final midpoint's subtraction is exact by Sterbenz's lemma and the (1 + 2⁻⁵⁰) covers the product |
| H11 | spring.py:22-189 | Hooke's k(l − l₀) + c(l − l₀)³ and ½k s² + ¼c s⁴; the dashpot's b((Δv·u)u); −bv; Hertz's (4/3)E√(Rd)d and (8/15)E√(Rd)d²; a touching range clamped from 0 (A9.1 to A9.3, A9.12) | holds, except D2 | each is a scalar times the separation vector; the clamp is sound since each law rises with d from 0; ∫(4/3)E√R d^(1/2) d dd = (8/15)E√R d^(5/2) |
| H12 | string.py:85-117 | the leapfrog's rounding found exactly; radius √(2(N + 1)) Σ(n − m)e_m (A9.8, A9.9) | holds, except D4 | two-sum and fma give each operation's error exactly; an error put into u^(m+1) reaches step n as δ sin(kθ)/sin θ in each mode, k = n − m, at most k\|δ\|; the √2 covers the free end's weight ½ in the norm (section 4.7) |
| H13 | string.py:119-128, 172-186 | at r = 1 the nodes are d'Alembert's solution of the continuous string, exactly (A9.10) | holds | s ± ct lands on nodes at every step, and the first step u¹ = (u_(j+1) + u_(j−1))/2 is d'Alembert's for a start at rest |
| H14 | air_drag.py:82-164 | κ = ½ρC_dA; F = −κ\|v\|v; v_t tanh s and (v_t²/a₀) ln cosh s; the fall's time from the corners (A9.27) | holds | the solution of m v' = W − κv² by separation; the corners are sound by the comparison of the two equations (lines 131-138); the force is a scalar times the velocity |
| H15 | stepping.py:76-93; linear.py:36-51 | the three integrators, Verlet's force at the end of the step from a predicted velocity corrected once | holds | the same arithmetic in both files; for the linear oscillator the correction is affine, so H6's Φ is a matrix |
| H16 | oscillator.py:247-261, 70-85 | the balance in a planet's pull from a chosen centre c; the remainder \|g − g(c) − g'(c)(s − c)\| ≤ 3GM(s − c)²/r⁴ (A9.25) | holds at a point | g'' = 6GM/r⁴ gives the Taylor remainder; the centre may be any float, since the model is exact about it. Where it is evaluated is D15 |
| H17 | oscillator.py:105; linear.py:54-62 | the model error grown as dx + dv dt + B dt²/2, dv + B dt; ωdt < 2 refused (A9.7) | holds for γ ≥ 0 | the response to a forcing error of size B is ∫G(t − s)δ(s)ds with \|G\| ≤ t and \|G'\| ≤ 1 for γ ≥ 0 (section 4.4); for γ < 0 it grows faster (D15) |
| D1 | closed_form.py:40-50, 60-70 | the regime decided on the range of γ − ω₀ (A9.15) | defect | the regime is the sign of μ² = γ² − ω₀²; for γ < −ω₀ the code says "under" while μ² > 0, and `sqrt(−mu2)` raises (run). `LineBound.matrices` calls `damped` and fails with it |
| D2 | rigid_limit.py:41; spring.py:170, 176 | (2/3)aτ², (4/3)E√(Rd)d, (8/15)E√(Rd)d² | defect | `2.0 / 3.0`, `4.0 / 3.0`, `8.0 / 15.0` are binary64 numbers below 2/3, 4/3 and 8/15, taken as exact by `Quantity.__mul__` (A0.10); 2000 of 2000 failures; the Tier 6 audit's D1 in three places |
| D3 | elliptic.py:15, 24-28 | the mean stopped when the bracket is below rounding | defect | `4e-16 * top` names no derivation. It does not fire: each step adds the ranges of both iterates, so the bracket stops shrinking near 4e-14 of M; all 12 steps run, the range 100 times wider than reachable. A third copy of the mean: Tier 6's `agm` (closed_form_space.py:19, the Tier 6 audit's D3) and Tier 8's `arithmetic_geometric_mean` (tier8 elliptic.py:15), which stops at its narrowest bracket. STEPS = 12 has no proof that it suffices; any stop is sound |
| D4 | string.py:57, 114-117 | the radius √(2(N + 1))(n Σe − Σme)(1 + 1e-12) | defect | the margin names no derivation (rule 8). The two float sums carry a relative error up to (n − 1)u each, and n Σe − Σme cancels about half of n Σe, so the result's relative error reaches about 3nu = 3.3e-12 at n = 10⁴, past the margin; the √ and the products add three roundings more |
| D5 | string.py:1-117 | the string's state against the continuous string at r < 1 (A9.8, item 86) | defect | the radius holds rounding alone; the leapfrog's dispersion and the grid's aliasing go undeclared: 1.1e-3 m against 7.6e-14 m in the run. At r < 1 the String is a chain stepped in time, and the passage to the string carries no criterion and no model error |
| D6 | chain.py:100-120 | the chain as a string (item 86, `discrete_to_continuous.md`, row "A chain of masses as a string") | defect | no named function gives the frequency's model error (qa)²/24, no assumption names the passage, and no comparison of a chain with the string's law carries the error |
| D7 | string.py:130-160 | the string's slope, energy and modes | defect | bare floats from `.value` and `math.sin`, `math.pi`; the energy drops the range of μ and of the step; the modes' sum is unbounded in rounding; A9.19's reading in the simulation stands on them |
| D8 | string.py:59-78 | a pluck of `height` at `at`, `width` either side | defect | the three ranges are dropped (`.value`); the triangle is rounded to the 2⁻⁴⁰ m grid without saying the start is the grid's shape |
| D9 | driving.py:28; elliptic.py:22; air_drag.py:146; spring.py:36; chain.py:49; string.py:66; closed_form.py:214; oscillator.py:78; oscillation.py:435, 437, 480 | each refusal names its assumption (item 81) | defect | these raise with no id in the message; `cubic_period` with c < 0 reaches `sqrt` of a negative and raises from Tier 0 with no Tier 9 id |
| D10 | assumptions.py:42, 72, 88, 221 | the registry says where each assumption is checked, or why it cannot be | defect | A9.2 (no check possible: a `Spring` has no mass parameter) and A9.6 (the bound is computed; nothing to refuse) say neither; A9.4's one check, Ω ≥ 0, raises without the id; A9.16's raise at chain.py:47 names it, and its `if` line at 46 does not |
| D11 | closed_form.py:168-186, 207-215 | ω of a load on a massive spring; the cubic spring's period | defect | m_s/m ≤ 0 (A2.2 bent) returns a range about 0 for a root that does not exist (run); c < 0 is refused with Tier 0's message |
| D12 | air_drag.py:47-51; simulation/presets/bounce_drag.py:58-70 | C_d held constant between Re = 10³ and 2 × 10⁵; Morrison's correlation | defect | the span's figures are literature figures in code with no dataset record, source or uncertainty (rule 3); Morrison's correlation sits in a preset module and its fit's own error is not carried (rule 7) |
| D13 | stepping.py:95-118 | every other spring system's error from a half-step shadow, times 2^p/(2^p − 1) + 1 (A9.6, estimated) | defect | the estimate enters `widened_by` and comes out as a `Quantity` that reads as an enclosure; no label marks it (rule 1). The start's radius and each step's rounding are added flat, the flow does not carry them (the Tier 6 audit's D2). The "+ 1" rests on one measured system |
| D14 | system.py:162-174; stepping.py:123-148 | masses meet when their spring turns past its start's direction; the lag declared (A9.13) | defect | the meeting is read on the nominal places, a midpoint decision with no A0.27 label (item 76); the lag \|Δa\|h and \|Δa\|h² is an estimate written as a bound |
| D15 | oscillator.py:70-85, 105 | the pull beyond two terms over the step just taken | defect | `pull_beyond` reads the body's place at the step's start alone; a turning point inside the step lies farther from c. The growth of H17 is proven for γ ≥ 0; a scene with a planet and a fed damping runs it unchanged |
| D16 | oscillator.py:195-206, 220 | the line a body is held on; the side of each anchor | defect | decided on nominal values (`.value != 0.0`, `p.value > here.value`): a velocity whose range leaves the line, or an anchor whose range holds the body, is taken as decided (item 76) |
| D17 | rigid_limit.py:55-59 | whether a body is rigid within the step | defect | returns False where the range is undecided; item 76 asks for true, false or a refusal |
| D18 | closed_form.py:189-191 | Rayleigh's ω = √(k/(m + m_s/3)) | defect | a truncated model without its model error: the next term is μ²/90 of ω, μ = m_s/m (section 4.3) |
| G1 | closed_form.py:111-133 | the drive near an undamped resonance | gap | where Ω's range holds ω₀ and γ = 0 the division by D² is refused (A0.11), conforming to item 76; the motion has a form valid across resonance, t sin(σt) sinc(δt)/(2σ), σ = (ω₀ + Ω)/2, δ = (ω₀ − Ω)/2, summed as a series in δ²t² as `_near_critical` sums μ²t² |
| G2 | closed_form.py:25; linear.py:82, 97 | cos and sin of a reduced angle | gap | `_cos_sin` is a private helper reached from another module; Tier 1's `angles` is its home |
| G3 | closed_form.py:31-143 | the steady and free motions as (P, Q) pairs and rotations | gap | the real form of a complex amplitude f/(ω₀² − Ω² + 2iγΩ); it becomes the complex type when `mathematics_advanced.md` 2.1 lands |
| G4 | chain.py; rigid_limit.py:38-65; closed_form.py:31-215 | dimensions at entry | gap | most functions take quantities without `require`; a wrong dimension gives a result of the wrong dimension, refused only where it meets a sum |
| G5 | spring.py:52, 68-70; air_drag.py:122-125; closed_form.py:212-214; elliptic.py:37 | one range entering twice | gap | s·s for s², s·s·s for s³, e^(−2s) twice in tanh, the cubic's A²c/m in both κ's numerator and denominator, k·k: sound and wider than a named square, cube or tanh gives |
| G6 | air_drag.py:99-103 | whether Re lies inside the regime | gap | two-valued: a range partly inside reads as outside; the flag is conservative, and item 76 asks for three values |
| G7 | chain.py:42-65 | a chain of unequal masses or springs | gap | no closed form exists; its modes need the matrix type and a proven eigen-enclosure (`mathematics_advanced.md` 2.2, the Tier 1 audit's G8) |
| G8 | closed_form.py:207-215 | a softening cubic spring, c < 0 | gap | its period is exact by the imaginary modulus, K(iκ) = K(κ/√(1 + κ²))/√(1 + κ²), while the swing stays below the hump at A² = −k/c |
| G9 | stepping.py:46-118 | a chain of springs along a line is linear | gap | its run can carry H6's proven bound mode by mode, the energy norm being non-increasing with dashpots; the estimate of D13 would remain for the nonlinear systems alone (a question for the owner) |

### The tool's 110 findings

`docs/RIGOR_AUDIT.md` lists 110 findings for `engine/tier9_oscillation`. Ruled: 36 defects, 3 gaps, 71 false
positives.

R1, bare floats (32): 7 defects, 1 gap, 24 false positives.

- Defects: rigid_limit.py:41, spring.py:170, 176 (D2); string.py:117 (D4), 150, 157 (D7); functions.py:44 (the
  elementary functions audit's D5, sprint S5).
- Gap: stepping.py:30, the Richardson factor with its measured margin, an estimate labelled in the registry and
  unlabelled in the value (D13).
- False positives, every operand a `Quantity` and every float an exact binary64 constant: air_drag.py:84 (0.5), 120
  (0.5), 125; chain.py:39 (2.0), 120 (0.125); closed_form.py:108, 119, 143, 148, 153, 197, 204, 215; elliptic.py:37
  (π is Tier 1's enclosure), 46; functions.py:20 (√½ is a reduction threshold, any float serves); linear.py:51, 85,
  119 (1.0 is the theorem ‖φ‖ ≤ 1, exact); spring.py:71, 161 (−1.0), 174 (0.5); system.py:160, 195.

R2, tolerances (1): elliptic.py:26, defect (D3).

R3, data (8): 3 defects, 5 false positives.

- Defects: air_drag.py:51 (D12); elliptic.py:26 (D3); functions.py:19, the bare limit 700 (elementary functions D6).
- False positives: chain.py:120 (the 1/8 of x²/2 with x = qa/2); functions.py:17 twice (ln 2 within one ulp, held as
  the elementary functions audit found); spring.py:176 (the 15 of 8/15, a constant of the law; its rounding is D2);
  units.py:21 (c is exact by the SI's definition of the metre, cited on its line).

R4, assumptions (56): 18 defects, 1 gap, 37 false positives.

- Defects, registry rows: A9.2, A9.6 (no reason given, D10); A9.4 (its raise lacks the id, D9, D10); A9.11 (a fixed
  slope in place of the model error, D5, section 4.7); A9.13 (a nominal decision, D14); A9.15 (the regime for γ < 0,
  D1); A9.23 (its raise lacks the id, D9).
- Defects, lines: air_drag.py:47 (D12), 145 (the raise at 146 lacks the id, D9); driving.py:27 and elliptic.py:21
  (the raises on the next line lack the id, D9); stepping.py:116 (D13), 142 (D14); string.py:24 and 138 (a fixed
  slope, section 4.7), 70 (D8), 116 (D4); system.py:172 (D14).
- Gap, line: air_drag.py:103 (G6).
- False positive, registry row: A9.16, whose raise at chain.py:47 names it; the tool reads the `if` line alone.
- False positives, lines that mark where a model acts, with no check to make: air_drag.py:109, 143 (branches to the
  law without drag); chain.py:53, 57, 60 (the three ends' formulas), 90 (the zero mode, decided on a point range);
  closed_form.py:50, 63 (the regime's dispatch); functions.py:34, 43, 72 (the proof steps of exp and log); linear.py:32
  (the constant whose check at line 58 raises with A9.7); spring.py:18, 19 (the universe's options), 60 (the
  zero-rest-length law), 186 (apart, no force); stepping.py:139, 157 and system.py:44, 135, 194 (A2.2, which
  `checked_signs`, `checked_total` and `energy.kinetic` raise under); string.py:23 (the grid, chosen), 53 (the step's
  definition), 57, 110 (the rounding's count); system.py:46, 47, 48 (declarations), 99, 100, 106, 120, 159 (law lines);
  units.py:22, 23, 24 (unit definitions).

R5, duplicates (9): 3 defects, 1 gap, 5 false positives.

- Defects: functions.py:24 `exp`, 49 `log` (the elementary functions audit's S11 makes them Tier 0's); stepping.py:23
  `richardson`, a third copy of the factor 2^p/(2^p − 1) beside Tier 5's and Tier 6's (`operators_inventory.md`, row
  "Richardson extrapolation").
- Gap: closed_form.py:25 `_cos_sin` (G2).
- False positives: closed_form.py:31, 53, 111, 122, 168 under "complex_multiply": real closed forms that multiply no
  complex numbers (G3 records their complex form for later).

R6, units (4): 4 defects. stepping.py:95 (the scene time's range is dropped where a drive reads it; the clock's
radius is kept for the place alone); string.py:59 twice (D8); string.py:140 (D7).
