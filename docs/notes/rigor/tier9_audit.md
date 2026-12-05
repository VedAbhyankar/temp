# Tier 9's oscillation: the rigour audit

Written 2026-10-14 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 9). It audits `physics/oscillation/` on `main` at 757af9c2: `units.py`, `functions.py`, `elliptic.py`,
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
function; whether a truncated model carries its model error (`docs/guides/data.md`, "A model's own error"), the passage from
the chain to the string above all (item 86, `docs/project/plans/discrete_to_continuous.md`); and whether each tolerance names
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
| D9 | driving.py:28; elliptic.py:22; air_drag.py:146; spring.py:36; chain.py:49; string.py:66; closed_form.py:214; oscillator.py:78; oscillation.py:435, 437, 480; scene.py:1521, 1523 | each refusal names its assumption (item 81) | defect | these raise with no id in the message; `cubic_period` with c < 0 reaches `sqrt` of a negative and raises from Tier 0 with no Tier 9 id |
| D10 | assumptions.py:42, 72, 88, 221 | the registry says where each assumption is checked, or why it cannot be | defect | A9.2 (no check possible: a `Spring` has no mass parameter) and A9.6 (the bound is computed; nothing to refuse) say neither; A9.4's one check, Ω ≥ 0, raises without the id; A9.16's raise at chain.py:47 names it, and its `if` line at 46 does not |
| D11 | closed_form.py:168-186, 207-215 | ω of a load on a massive spring; the cubic spring's period | defect | m_s/m ≤ 0 (A2.2 bent) returns a range about 0 for a root that does not exist (run); c < 0 is refused with Tier 0's message |
| D12 | air_drag.py:47-51; simulation/presets/bounce_drag.py:58-70 | C_d held constant between Re = 10³ and 2 × 10⁵; Morrison's correlation | defect | the span's figures are literature figures in code with no dataset record, source or uncertainty (rule 3); Morrison's correlation sits in a preset module and its fit's own error is not carried (rule 7) |
| D13 | stepping.py:95-118 | every other spring system's error from a half-step shadow, times 2^p/(2^p − 1) + 1 (A9.6, estimated) | defect | the estimate enters `widened_by` and comes out as a `Quantity` that reads as an enclosure; no label marks it (rule 1). The start's radius and each step's rounding are added flat, the flow does not carry them (the Tier 6 audit's D2). The "+ 1" rests on one measured system |
| D14 | system.py:162-174; stepping.py:123-148 | masses meet when their spring turns past its start's direction; the lag declared (A9.13) | defect | the meeting is read on the nominal places, a midpoint decision with no A0.27 label (item 76); the lag \|Δa\|h and \|Δa\|h² is an estimate written as a bound |
| D15 | oscillator.py:70-85, 105 | the pull beyond two terms over the step just taken | defect | `pull_beyond` reads the body's place at the step's start alone; a turning point inside the step lies farther from c. The growth of H17 is proven for γ ≥ 0; a scene with a planet and a fed damping runs it unchanged |
| D16 | oscillator.py:195-206, 220 | the line a body is held on; the side of each anchor | defect | decided on nominal values (`.value != 0.0`, `p.value > here.value`): a velocity whose range leaves the line, or an anchor whose range holds the body, is taken as decided (item 76) |
| D17 | rigid_limit.py:55-59 | whether a body is rigid within the step | defect | returns False where the range is undecided; item 76 asks for true, false or a refusal |
| D18 | closed_form.py:189-191 | Rayleigh's ω = √(k/(m + m_s/3)) | defect | a truncated model without its model error: the next term is μ²/90 of ω, μ = m_s/m (section 4.3) |
| D19 | linear.py:54-62; chain.py:37-39; simulation/oscillation.py:236-262 | a step at or past ω dt = 2 is refused for a chain, ω its highest frequency (A9.7) | defect | `checked_step` is called for a body with a closed form alone (oscillator.py:125); a chain or any other system stepped by `SpringWorld` runs past the limit unrefused, though the registry names `chain.highest_frequency` as A9.7's enforcing function |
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

`docs/notes/RIGOR_AUDIT.md` lists 110 findings for `physics/oscillation`. Ruled: 36 defects, 3 gaps, 71 false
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

## 3. Dimensions, vector notation and named laws

Dimensions. Every Tier 9 unit is built from Tier 0's and Tier 2's (`units.py`), and every sum checks its dimension.
The constructors require theirs (`Spring`, `Dashpot`, `ContactSpring`, `DrivingForce`, `AirDrag`, `String`); most
closed forms and the chain's and the rigid limit's functions do not (G4). An angular frequency and a frequency share
`PER_SECOND`, as the SI writes rad/s and Hz alike.

Vector notation. Every force is a scalar times a vector: Hooke's pull `separation * (tension / length)`, the
dashpot's `separation * (b rate / length)`, linear drag `velocity * (−b)`, air drag `velocity * (−κ|v|)`, the drive
`amplitude * cos(...)`, the lump's centre `place * (1/M)`. The closed forms take quantities or vectors alike. The
oscillator's calculator projects with a dot product on a unit axis vector and returns `base + along * s`. The
string's nodes are floats by design (A9.8), a field on a grid.

Named laws. Hooke's law is `Spring.tension`, its energy `Spring.energy`; the dashpot's and the drag's are
`Dashpot.pull` and `drag`; Hertz's push and energy are the private `ContactSpring._push` and `_energy`, to be named
`hertz_push` and `hertz_energy` when sprint 2 touches them. The oscillator's motion (`harmonic`, `damped`, `driven`),
resonance (`driven_response`, `resonant_growth`, `beat_bound`), the periods (`pendulum_period_ratio`,
`twist_period_ratio`, `cubic_period`), the chain's (`normal_modes`, `dispersion`, `group_speed`, `impedance`,
`reflected_share`) and the rigid limit's (`steady_push_bound`, `blow_bound`) are named functions. The passage from the
chain to the string has no function (D6).

## 4. The proofs the sprints rest on

### 4.1 The damped oscillator in every regime (H1, H2, D1)

The equation x'' + 2γx' + ω₀²x = 0 has characteristic roots λ = −γ ± μ, μ² = γ² − ω₀². With C(t) = cosh μt and
S(t) = sinh(μt)/μ, both even in μ and so entire functions of μ², every solution is

    x = e^(−γt) (x₀ C + (v₀ + γx₀) S),   v = −γx + e^(−γt) (x₀ μ² S + (v₀ + γx₀) C),

since C' = μ²S, S' = C, C(0) = 1, S(0) = 0. For μ² < 0, C = cos ω_d t and S = sin(ω_d t)/ω_d with ω_d = √(−μ²).
The regime is the sign of μ² = (|γ| − ω₀)(|γ| + ω₀), the sign of |γ| − ω₀, for either sign of γ. The code decides on
γ − ω₀, which agrees for γ ≥ 0 and for γ < 0 says "under" where |γ| > ω₀ and μ² > 0.

Near μ² = 0 the series C = Σ dⁿ/(2n)!, S/t = Σ dⁿ/(2n + 1)!, d = μ²t², is summed with ranges. After the last term
kept, each further term of C is the one before times |d|/((2j + 1)(2j + 2)), so the tail is at most the first term
left out over 1 − |d|/((2n + 1)(2n + 2)), a geometric bound; S's ratios are smaller still. The bound holds at every
point of d's range, so the widened sum holds C and S over the range.

### 4.2 The driven oscillator and resonance (H3, G1)

With x_p = P cos θ + Q sin θ, θ = Ωt + φ: x_p'' + 2γx_p' + ω₀²x_p = ((ω₀² − Ω²)P + 2γΩQ) cos θ + ((ω₀² − Ω²)Q −
2γΩP) sin θ. Setting it to f cos θ gives P = f(ω₀² − Ω²)/D², Q = 2fγΩ/D², D² = (ω₀² − Ω²)² + (2γΩ)². At γ = 0,
Ω = ω₀, x_p = (f/2ω₀) t sin θ gives x_p'' + ω₀²x_p = f cos θ.

For γ = 0 the response from rest is f(cos Ωt − cos ω₀t)/(ω₀² − Ω²) (φ = 0). With σ = (ω₀ + Ω)/2 and
δ = (ω₀ − Ω)/2, cos Ωt − cos ω₀t = 2 sin(σt) sin(δt) and ω₀² − Ω² = 4σδ, so the response is
f t sin(σt) sinc(δt)/(2σ), sinc y = sin y / y = Σ (−y²)ⁿ/(2n + 1)!. The series in δ²t² is summed with ranges as 4.1's,
its tail bounded the same way, and holds through δ = 0, where it gives the resonant (f/2ω₀) t sin ω₀t.

### 4.3 The periods and the spring's mass (H4, D18)

The pendulum's period is 4K(k)/ω₀ with k = sin(θ₀/2), and K(k) = π/(2M(1, k′)), k′ = cos(θ₀/2), so T/T₀ = 1/M(1,
cos(θ₀/2)). The deck turned by θ against two edge springs that stay vertical stores k b² sin²θ = ½k b²(1 − cos 2θ),
a pendulum's potential in 2θ, so its amplitude in the pendulum's angle is 2θ₀ and T/T₀ = 1/M(1, cos θ₀). The cubic
spring m x'' = −kx − cx³ with c > 0 has the energy integral and, by x = A cn(Ωt, κ), Ω² = ω₀² + (c/m)A² and κ² =
(c/m)A²/(2Ω²), so T = 4K(κ)/Ω. For c < 0, κ² < 0, and K(iκ) = K(κ/√(1 + κ²))/√(1 + κ²) gives the period while
A² < −k/c (G8).

The load on a massive spring: β tan β = μ, μ = m_s/m, ω² = β² k/m_s. With b = β², tan β = β + β³/3 + 2β⁵/15 + …
gives b + b²/3 + 2b³/15 + … = μ, so b = μ − μ²/3 + 4μ³/45 + O(μ⁴) and ω² = (k/m)(1 − μ/3 + 4μ²/45 + …). Rayleigh's
k/(m(1 + μ/3)) = (k/m)(1 − μ/3 + μ²/9 − …) exceeds it by μ²/45 in ω², μ²/90 in ω, the first omitted term. The run
set Rayleigh's ω against `spring_with_mass`: 1.105e-6 at μ = 0.01 against μ²/90 = 1.111e-6; 1.05e-4 at μ = 0.1
against 1.11e-4; 6.6e-3 at μ = 1 against 1.1e-2.

### 4.4 The proven bound of a linear run (H6, H17, D15)

Write y = (u, w), the exact flow over h of the free motion φ, one integrator step on the free motion Φ, and the step
with the forcing S(y) = Φy + g, affine. The exact motion is ŷ(t) = y_p(t) + (free motion of ŷ − y_p), so ŷ_(n+1) =
φ(ŷ_n − y_p(t_n)) + y_p(t_(n+1)), and the run's y_(n+1) = S(y_n) + r_n = Φ(y_n − y_p(t_n)) + S(y_p(t_n)) + r_n.
Subtracting, e_(n+1) = φe_n + (Φ − φ)(y_n − y_p(t_n)) + (S(y_p(t_n)) − y_p(t_(n+1))) + r_n.

In the norm ‖y‖² = ω₀²u² + w², the free motion's d‖y‖²/dt = −4γw², so ‖φ‖ ≤ 1 for γ ≥ 0, and for γ < 0,
d‖y‖²/dt ≤ 4|γ|‖y‖² gives ‖φ‖ ≤ e^(2|γ|h). The error in u is at most ‖e‖/ω₀, in w at most ‖e‖.

A forcing error δ(t) of size at most B acting on the model from rest gives e(T) = ∫G(T − s)δ(s) ds, G the response
to a unit kick: G(0) = 0, G'(0) = 1. In the norm above, (ω₀G, G') starts at size 1 and does not grow for γ ≥ 0, so
|G'| ≤ 1, and then |G(t)| ≤ t. So |e(T)| ≤ BT²/2 and |e'(T)| ≤ BT, the growth `advance` adds. For γ < 0 the same
argument carries the factor e^(2|γ|T).

`pull_beyond` needs the largest |s − c| over the step. For γ ≥ 0 and no drive, the model's state about its balance
has a non-increasing norm, so over the step |s − s_eq| ≤ ‖y(t_n)‖/ω₀ plus the run's declared error, and |s − c| ≤
|s_eq − c| + that. With a drive, add the steady swing's √(P² + Q²) to the bound and the free part's norm about it.

### 4.5 The chain's modes and the passage to the string (H7, H8, D6)

The fixed chain's matrix K/m = (k/m) tridiag(−1, 2, −1) of order N has the eigenvectors sin(njπ/(N + 1)) and the
eigenvalues (k/m)(2 − 2 cos(nπ/(N + 1))) = 4(k/m) sin²(nπ/(2(N + 1))), by the identity sin((j − 1)α) + sin((j + 1)α) =
2 cos α sin jα, with sin(0) = sin((N + 1)α) = 0 at the walls. The free chain's ends have 1 on the diagonal; cos(n(2j −
1)π/(2N)) satisfies the same identity and the mirror conditions u_0 = u_1, u_(N+1) = u_N. The fixed-free chain takes
sin((2n − 1)jπ/(2N + 1)) with u_0 = 0 and u_(N+1) = u_N. Each matrix is symmetric, so its eigenvectors are orthogonal.

The string of the same length L = (N + 1)a, tension ka and mass per length m/a carries waves at c = a√(k/m), and its
n-th mode at cq, q = nπ/L. The chain's n-th mode is 2√(k/m) sin(qa/2). With x = qa/2, the ratio is sin x / x, and
0 ≤ 1 − sin x / x ≤ x²/6 for every real x, since x − x³/6 ≤ sin x ≤ x for x ≥ 0. So the chain's frequency falls
short of the string's by at most (qa)²/24 of itself, the criterion qa and the model error of the passage. The group
speed falls short by at most (qa)²/8, since 1 − cos x ≤ x²/2. Neither bound needs a refusal: each holds at every qa,
and a comparison combines it with the measured σ (`docs/guides/data.md`).

### 4.6 The rigid limit (H9)

A uniform bar of length L, cross-section A, density ρ and sound speed c, pushed at s = 0 by F, M = ρAL, a = F/M.
Write u = ½at² + φ(s) + w. The wave equation gives φ'' = a/c²; the pushed end's stress EAu_s = −F gives φ'(0) = −aL/c²
and the free end φ'(L) = 0; so φ' = (a/c²)(s − L) and, with mean zero, φ = (a/c²)(s²/2 − Ls + L²/3), whose largest
size is aL²/(3c²) at s = 0. The rest w solves the wave equation with free ends from −φ at rest; reflected evenly at
both ends, d'Alembert's formula gives |w| ≤ max|φ| and |w_t| ≤ c max|φ'| = aτ. So |u − ½at²| ≤ (2/3)aτ².

### 4.7 The string's rounding, its continuum error and its slope (H12, D4, D5, A9.11)

Rounding. A leapfrog mode with sin(θ/2) = r sin(x/2) carries a perturbation δ put into u^(m+1) to step n as
δ sin(kθ)/sin θ, k = n − m, and |sin kθ| ≤ k|sin θ|. The node vector's Euclidean norm is at most √(N + 1) times its
largest entry; the modes are orthonormal in the inner product with weight ½ at a free end, which costs √2 more; and
the largest entry is at most the norm. So each step's worst rounding e_m reaches step n at most √(2(N + 1)) k e_m.

The radius's own arithmetic. Σe and Σme summed in floats carry a relative error up to (n − 1)u each (u = 2⁻⁵³), and
n Σe − Σme cancels about half, so the result's relative error reaches about 3nu. Held as `Fraction`s, both sums are
exact (each e_m is a float, a dyadic rational), the difference is exact, and one `float` conversion, one correctly
rounded `math.sqrt` and one product, each followed by `math.nextafter` toward infinity, bound the radius from above.

The continuum. At r < 1 the run is the chain stepped in time. For a string fixed at both ends, let F be the start,
linear between nodes, with slope jumps J_i. Its sine coefficients are b_n = (2/L)∫F sin(nπs/L) ds; integrating by parts
twice, F'' = Σ J_i δ(s − s_i), so |b_n| ≤ 2LΣ|J_i|/(nπ)². On the nodes, sin(nπj/N) for n ≥ N equals ± a lower mode's
(aliasing), so the nodes' coefficients b̂_n (n < N) differ from b_n by the aliased tail. The continuum at the nodes is
Σ_n b_n sin(nπj/N) cos(ω_n t), the run Σ_(n<N) b̂_n sin(nπj/N) cos(kθ_n), ω_n dt = r nπ/N. Their gap at a node is at
most

    Σ_(n<N) |b̂_n| min(2, k |θ_n − r nπ/N|) + 2 Σ_(n≥N) |b_n|,

and Σ_(n≥N) 1/n² ≤ 1/(N − 1) gives the tail at most 4LΣ|J_i|/(π²(N − 1)). At r = 1, θ_n = nπ/N, and the first sum
vanishes, and the gap itself is zero (H13); the bound serves r < 1. In the run of section 1 (L = 1 m, N = 50, the
pluck's three kinks with Σ|J_i| = 0.2) the tail bound is 1.65e-3 m, beside the 1.1e-3 m found.

The slope. A string of constant tension T moving sideways obeys ρu_tt = T ∂_s(u_s/√(1 + u_s²)) = T u_ss (1 +
u_s²)^(−3/2). The linear wave equation leaves out a relative 1 − (1 + u_s²)^(−3/2) ≤ (3/2)u_s², the first omitted
term, the model error of A9.11. An elastic string's tension also grows with its stretch, a term of the same order
(G. F. Carrier, "On the non-linear vibration problem of the elastic string", Quarterly of Applied Mathematics 3, 1945,
157-165), carried as a labelled estimate of the same size. The binomial series of (1 + y)^(−3/2) converges for
|y| < 1, so the expansion breaks down at |u_s| = 1, where the refusal belongs (`docs/guides/data.md`); the flag at 0.1 is a
fixed threshold in its place.

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A9.7 | oscillator.py:125; linear.py:58 | `checked_step` raises with the id for a body with a closed form | holds there; chains unrefused (D19) |
| A9.17 | scene.py:2418-2422; oscillation.py:244-252 | raises with the id: a shaped or static body, a body in a field | holds |
| A9.18 | oscillation.py:236-285, 345-410 | the heat and work by the trapezoid over the step, the stored energy read | holds as a reading; the trapezoid's error is undeclared (sprint 17) |
| A9.19 | oscillation.py, the string's reading | the string's energy beside its radius | stands on D7 |
| A9.20, A9.21 | scene.py:1513-1532; rigidity.py | a point body or an unknown material refused | the raises at 1521 and 1523 lack the ids (D9) |
| A9.24, A9.25 | oscillator.py:148-207; oscillation.py:332-343 | `why_no_form` returns its id; `check` raises with A9.25 when the closed form and the run's ranges do not overlap | holds; the line is decided on nominal values (D16); the pull is read at the step's start (D15) |
| A9.26 | oscillation.py:441-443, 603-616 | a chain whose sound reaches light refused with the id | holds |
| A9.28 | oscillation.py:287-304 | a body outside its drag's regime flagged with the span | holds as a flag; two-valued (G6) |
| A9.9 | oscillation.py:317-330 | at r = 1 the nodes against d'Alembert's within the radius, raised with the id | holds; d'Alembert's ½(F(j + n) + F(j − n)) is exact for a pluck on the 2⁻⁴⁰ m grid |

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
757af9c2. None touches `quantity.py` or the shared registries beyond Tier 9's rows, so the sprints run beside other
tiers' (`rigor_sweep.md`, section 7).

### Sprint 1: the regime on μ² (D1, A9.15)

In `closed_form.py`, `regime` decides on `gap = abs(gamma) - omega0`: "critical" where the gap is exactly zero, "under"
where `gap.upper < 0.0`, "over" where `gap.lower > 0.0`, else "undecided" (section 4.1: the sign of μ² is the sign of
|γ| − ω₀). Its docstring and A9.15's registry text say |γ|. `damped` needs no other change: "under" now implies μ² < 0
surely, and `_over` holds for either sign of γ. The test, in `tests/test_tier9_mathematics.py`:
`regime(Quantity(1.0, PER_SECOND), Quantity(-2.0, PER_SECOND)) == "over"`, and `damped(1 m, 0, 1 s⁻¹, −2 s⁻¹, 2 s)`
holds e⁴(cosh 2√3 − 2 sinh(2√3)/√3) = −133.0800 m (−133.07995789…), the value worked in the test with `decimal` to 30 digits.

### Sprint 2: 2/3, 4/3 and 8/15 exactly (D2, A9.12, A9.14)

`rigid_limit.py:41` becomes `abs(acceleration) * crossing * crossing * 2.0 / 3.0`; `spring.py:170` ends
`* compression * 4.0 / 3.0`; `spring.py:176` becomes `return found * 8.0 / 15.0`. `Quantity.__truediv__` counts the
quotient's rounding (quantity.py:379-400), where a product by `2.0 / 3.0` takes a binary64 number below 2/3 as exact.
Rename `_push` and `_energy` to `hertz_push` and `hertz_energy` with Hooke's branch kept. The tests: at E = R = d = 1,
the push holds `Fraction(4, 3)` and the energy `Fraction(8, 15)`; `steady_push_bound(1 m/s², 1 s).upper` is at least
`Fraction(2, 3)`.

### Sprint 3: the ids on every refusal, and the registry's reasons (D9, D10; A9.2, A9.4, A9.6, A9.16, A9.23)

Waits for `docs/project/plans/creative_mode.md` C1 and C2 (`enforce`, `decide`). Each refusal becomes one call
`enforce(id, holds, message, error, lift=kind)`, in the form of `creative_mode.md` section 5: `holds` is
`decide(...)` where a range decides the condition, and the plain boolean where a setting, a count or a type decides
it; the message keeps its words and `enforce` appends the id; `error` is the line's present class; the kind is the
one the table names, by the criterion of `creative_mode.md` section 2. Lines are those of `main` at c9734071.

| Line | Id | Condition | Kind |
|---|---|---|---|
| driving.py:27-28 | A9.4 | Ω ≥ 0, by `decide` | `INPUT`: F cos(−Ωt + φ) = F cos(Ωt − φ) is a drive of meaning, proven as any other |
| elliptic.py:21-22 | A9.23 | the arithmetic-geometric mean of two positive numbers | `HELD`: the mean's proof of convergence uses positivity |
| air_drag.py:145-146 | A9.27 | κ > 0, by `decide` | `HELD`: the corners' enclosure of the fall's time holds only on a range that excludes no drag |
| spring.py:35-36 | A9.1 | `signs` one of `SIGNS` | `HELD`: a setting that names no rule |
| chain.py:46-47, 48-49 | A9.16 | the ends by name; at least one mass | `HELD`: a setting that names no closed form; an empty chain has no modes |
| string.py:65-66 | A9.8 | the pluck's width above zero, by `decide` | `HELD`: the pluck's profile is a function of position over its width, with no meaning at zero width |
| simulation/oscillator.py:76-78 | A9.25 | the body on the side of each anchor its law holds on, by `decide` on (s − anchor) with that side's sign (the line tests an overlap today) | `PRECONDITION`: the one-sided law's domain; lifted, the closed form runs past the anchor with its model error unbounded. A range of s that straddles the anchor gives `UNDECIDED`, which raises |
| simulation/oscillation.py:434-437 | A9.16 | the ends by name; at least two masses | `HELD`, as chain.py |
| simulation/oscillation.py:479-480 | A9.13 | a pull for the slinky to hang in | `HELD`: no weights to compute the hang from |
| simulation/scene.py:1520-1521 | A9.20 | a body with a shape | `HELD`: a point has no length for sound to cross |
| simulation/scene.py:1522-1523 | A9.21 | a material from the dataset | `HELD`: no figures to compute with |

Put `# A9.16` on chain.py:46. In `assumptions.py`, A9.2's text adds "No check is possible: a `Spring` holds no mass;
a spring with mass is a chain." and A9.6's adds "The bound is computed on every step; nothing is refused." Each id's
`liftable` slot is left to Tier 9's classification sprint, `creative_mode.md` C14. The test: each of these refusals
raised in a loop, its message ending with the id in parentheses and its `assumption_ids` that id; inside `lifting`
with a stub ledger that lifts every id, each `HELD` call still raises and each `INPUT` or `PRECONDITION` call returns
False.

### Sprint 4: one arithmetic-geometric mean (D3, A9.23)

Delete `STEPS` and `arithmetic_geometric_mean` from `mathematics/elliptic_period.py` and import
`arithmetic_geometric_mean` from `mathematics/elliptic.py`, which stops at its narrowest bracket (Tier 9
may import Tier 8). Tier 9's `complete_elliptic_k(k)` and `period_ratio` stay, calling it; `closed_form.py` imports
the mean from Tier 8 as well. The test: `arithmetic_geometric_mean(Quantity(1.0), Quantity(0.5))` is at most 2.5e-15
wide (Tier 8's gives 2.0e-15, 18 ulps; Tier 9's gave 3.2e-14), and the existing period tests pass. The one home below
Tier 6, shared with Tier 6's `agm` (its audit's sprint 5), is the operators inventory's.

### Sprint 5: the string's radius summed exactly (D4, A9.8)

In `string.py`, `self._sum` and `self._weighted` start as `Fraction(0)` (in `__init__`, `pluck` and `restart`), and
`step` adds `Fraction(worst)` and `self.steps * Fraction(worst)`. Line 117 becomes: `excess = n * self._sum -
self._weighted`; `root = math.nextafter(math.sqrt(2.0 * (last + 1)), math.inf)`; `self.radius =
math.nextafter(math.nextafter(float(excess), math.inf) * root, math.inf)`, the comment citing section 4.7. The margin
`1 + 1e-12` goes. The test: a string at r = 0.5 with a pluck off the grid's exact values (height 0.0123 m), 50 steps;
the radius is at least the `Fraction` value of √(2(N + 1)) (n Σe − Σme) computed in the test from a copy of the step's
`worst` values, with √ bounded below by `Fraction(math.sqrt(...))` less one ulp.

### Sprint 6: the bent inputs refused (D11, A2.2, A9.23)

In `spring_with_mass`, after `mu = spring_mass / load`: `if mu.lower <= 0.0:  # A2.2 bent: β tan β = m_s/m has its
root on (0, π/2) only for m_s/m > 0`, raising "... (A2.2)". In `cubic_period`: `if cubic.lower < 0.0:  # A9.23: the
softening spring's period waits on the imaginary modulus`, raising "... (A9.23)". The tests: m_s/m = −0.5 and c = −0.4
N/m³ each raise with the id.

### Sprint 7: Rayleigh's model error (D18)

Add `rayleigh_model_error(load, spring_mass, frequency)` to `closed_form.py`: `frequency * mu * mu / 90.0`, μ =
m_s/m, its docstring the expansion of section 4.3 and the label "the first omitted term (docs/guides/data.md)". Callers that
set Rayleigh's frequency beside a run combine it in quadrature with the run's σ. The test: at μ = 0.01 and 0.1, the
gap between `rayleigh_frequency` and `spring_with_mass` lies within 1.1 times the model error and above 0.9 times it.

### Sprint 8: the chain as a string (D6, item 86)

Add to `chain.py` `continuum_frequency_error(wavenumber, spacing)`, returning `qa * qa / 24.0` with the proof of
section 4.5 in its docstring, and `string_frequency(n, count, mass, stiffness, ends)`, the string's c q_n for the
chain's length. Register A9.29, "A chain read as a string": the criterion qa, the frequency's model error (qa)²/24 and
the group speed's (qa)²/8, combined with σ in any comparison; no refusal, since each bound holds at every qa. The
enforcing functions are the two new ones and `long_wave_error`. The test: for a fixed chain of 10 masses, every mode's
`normal_modes` frequency lies below the string's by at most its `continuum_frequency_error` share, and the highest
mode's error is at least a quarter of that share (the bound is sharp in order).

### Sprint 9a: the string's continuum tail (D5, A9.8)

Add `String.continuum_tail()` for a string fixed at both ends: the slope jumps J_i of the start (differences of
successive slopes, worked with ranges from the node values), and 4LΣ|J_i|/(π²(N − 1)) with Tier 1's π (section 4.7).
For free or periodic ends it raises "the continuum bound is built for fixed ends (A9.10)". The test: the run of
section 1 (50 cells, r = 0.5, pluck at 0.3 m, width 0.2 m, height 0.01 m) has the tail bound 0.8/(49π²) m =
1.654e-3 m within its range.

### Sprint 9b: the string's continuum phase term (D5, A9.8)

Add `String.continuum_error()`: the nodes' sine coefficients b̂_n of the start (n < N) with ranges, θ_n from
sin(θ_n/2) = r sin(nπ/(2N)) by bisection with ranges (the way `spring_with_mass` finds β), and Σ|b̂_n| min(2,
k|θ_n − rnπ/N|) plus 9a's tail, at the string's step count k. Record its value beside `radius` on each step. A9.8's
text adds the passage and its criterion. The test: the gap of section 1's run (1.1e-3 m at 200 steps) lies within
`continuum_error()`, and at r = 1 the phase term is zero.

### Sprint 10: the string's readings as quantities, and the pluck's ranges (D7, D8, A9.11)

`largest_slope` returns a `Quantity` (dimensionless) from the node differences over `self.spacing`; `energy` works in
quantities from `mass_per_length`, `self.spacing`, `self.speed` and `self.dt` with the nodes as `Quantity(u, METRE,
self.radius)`; `modes` uses Tier 1's `sin` and `PI`. `pluck` keeps its grid and raises "a pluck's at, width and height
are points; the start is the grid's shape (A9.8)" when any has a radius, and its docstring says the start is the
triangle rounded to the 2⁻⁴⁰ m grid. A9.11 becomes a model error: `slope_model_error()` returns 1.5 times the largest
slope squared (section 4.7), and `small_slopes` gives way to a refusal at a slope whose range reaches 1. The tests: the
energy's range holds the energy worked in `Fraction` from the same nodes; a pluck with a radius raises; a slope of 0.2
reports a model error of 0.06.

### Sprint 11: the pull over the whole step (D15, A9.25)

In `oscillator.py`, `pull_beyond` takes the reach |s − c| as |s_eq − c| + ‖y‖/ω₀ + the bound so far, ‖y‖ the norm of
the body's state about the balance at the step's start (section 4.4), with the drive's √(P² + Q²) added where there
is one; `advance` multiplies the model error's growth by `bound.growth(h)` where γ < 0. The test: a body on a spring
in Earth's pull, started 0.5 m from its balance, moving, with a step that straddles a turning point, has a pull bound
at least 3GM(s_turn − c)²/r⁴ at its turning point s_turn from the closed form.

### Sprint 12: decisions by the ranges (D16, D17, G6; A9.14, A9.25, A9.27)

In `oscillator._find_line`, an off-line component is zero only where its range is the point zero (`.lower == 0.0 ==
.upper`); a range that holds zero and more raises "... is undecided on the line (A9.25)". In `_calculator`, the
anchor's side is decided on `(p - here)`'s range, refused with A9.25 where it holds zero. `rigid_within_step` and
`AirDrag.inside` return True, False, or raise `IndeterminateError` citing A9.14 or A9.27 where the range is undecided;
`note_regimes` catches the latter and flags the span as undecided. The tests: one per decision, at a range that
straddles.

### Sprint 13: the stable step for every system (D19, A9.7)

Add `highest_frequency_bound(system)` to `system.py`: for zero-rest-length springs without a cubic term,
ω_max² ≤ max_i 2Σ_(springs at i) k/m_i, by Gershgorin's theorem on M⁻¹K, whose rows hold Σk/m_i on the diagonal and the
same sum off it; for a chain of equal masses this is 4k/m, the closed form's top. `Oscillation.step` calls
`linear.checked_step(scene.integrator, bound, dt)` for each system before stepping; a system with a rest length or a
cubic term takes the tangent stiffness k + 3c s² at the current stretch, labelled an estimate in the message. The test:
a chain of 5 masses of 1 kg on 100 N/m springs at dt = 0.11 s under Verlet raises with A9.7 (2√100 × 0.11 = 2.2).

### Sprint 14: the estimates labelled (D13, D14; A9.6, A9.13)

This waits on the Tier 5 audit's form for a labelled estimate (A0.27, A5.6). Then `SpringWorld.step` marks its widened
ranges with it, `meetings` decides by the ranges where they decide and by the midpoint under the A0.27 label where
they do not, and the lag's docstring calls it an estimate. The test: a chain's place after a step carries the label;
a meeting at an undecided step is logged as estimated.

### Sprint 15: the sphere's drag as data (D12, A9.27)

Move `SPHERE_REGIME` and the coefficients of Morrison's correlation (bounce_drag.py:58-70) into
`simulation/datasets/sphere_drag.py`, a record with Morrison's source as `ball_limits.py:21, 49` cites it, the
correlation's stated span (up to Re = 10⁶), and the regime's ends with their source; register it, and read it from
`air_drag.py` (the default regime) and both preset modules. The model error waits on the owner (question 2). The test:
the record's fields are present and the presets' C_d match their values before the move.

### Sprint 16: the drive through resonance (G1, A9.15)

Add `_through_resonance(f, omega0, drive, phase, t)` to `closed_form.py`, the response t sin(σt) sinc(δt)/(2σ) of
section 4.2 summed as a series in δ²t² with 4.1's tail, for γ exactly zero; `driven` calls it where Ω's range holds
ω₀. The test: Ω = ω₀ ± 1e-9 gives a range holding both the resonant form at Ω = ω₀ and the off-resonance form at
Ω = ω₀ + 1e-9.

### Sprint 17 onward: the widenings and the work of other audits

Named `square`, `cube` and `tanh` (from Tier 0 where the elementary functions audit puts them) at spring.py:52, 68-70,
air_drag.py:122-125, closed_form.py:212-214, elliptic.py:37 (G5); `require` at the entry of the chain's, the rigid
limit's and the closed forms' functions (G4); the trapezoid's error of A9.18's heat, |f''|dt³/12 per step with f the
dissipated power. From other audits: Tier 9's exp and log become Tier 0's (elementary functions S5, S11);
`richardson` becomes Tier 5's named function (operators inventory); `_cos_sin` moves to Tier 1's `angles` (G2); the
phasor becomes the complex type (G3) and unequal chains get proven spectra (G7) when `mathematics_advanced.md` 2.1 and
2.2 land.

## 7. For the owner

The code is sound over almost all of its range: every closed form, the proven bound of a linear run, the chain's
modes and the string's rounding enclose the exact values in every run made (7100 checks, 0 failures). The defects are
a regime decided on the wrong quantity for a fed damping (D1), three constants taken as exact (D2), a stopping rule
that never stops in a third copy of the mean (D3), an underived margin (D4), passages and truncations without their
model error (D5, D6, D18, A9.11), estimates that read as proofs (D13, D14), decisions on nominal values (D14, D16, D17),
the stable step unchecked for chains (D19), and refusals without their ids (D9, D10).

Five questions.

1. A chain of springs along a line is linear. Its run can carry the proven bound of the single oscillator, mode by
   mode (G9), where it now carries the half-step estimate. Recommended: build it, and keep the estimate for the
   nonlinear systems alone.
2. Morrison's correlation prints no residual (D12). Its model error can be (a) the residual of a fit to Schlichting's
   plotted points, digitised, as Tier 14e takes a fit's; (b) the spread of C_d over the regime, 0.39 to 0.48, as a
   labelled estimate; or (c) the note that the source gives no uncertainty. Recommended: (a), with (b) until it lands.
3. The string at r < 1 differs from the continuous string by 1.1e-3 m in a 1 cm pluck after 200 steps (D5). Its
   error can be proven (sprints 9a and 9b), or the scene can hold strings at r = 1, where the error is zero.
   Recommended: prove it, and keep r = 1 the default.
4. A9.11's flag at a slope of 0.1 is a fixed threshold. Recommended: carry the model error (3/2)(du/ds)² beside the
   run and refuse at a slope of 1, where the expansion breaks down (section 4.7).
5. A softening cubic spring (c < 0) has an exact period by the imaginary modulus (G8). Recommended: refuse it now
   (sprint 6) and build the period after sprint 4.

## Pass 1 (2026-10-15)

The window's pass over Tier 9 (`docs/project/plans/archive/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `physics/oscillation/`, `simulation/presets/tier9.py`, `tier9_collisions.py`, `tier9_drag.py` and
`bounce_drag.py` (25 presets), `docs/notes/tier_notes/tier9.md` (255 lines), `docs/lab/walkthrough/tier9.md` (92 lines), the guide
page `tier9_a_push_takes_time.html`, `simulation/datasets/oscillators.py` and this audit, on `main` at f9263eb3. Checks
run: a script over the 25 keys (every preset has an explainer and a link from the notes; 9 are absent from the
walkthrough); counts of long literals (37 in `tier9.py`, 23 in `tier9_collisions.py`); `tier9.md` searched for "model
error" (no hit); a search of `viz/` for each Tier 9 Scene call (only `add_spring` has a control).

What this audit did not cover, or left open where an owner item has since decided:

- Item 92 decided section 7's five questions as recommended. Sprints carry (3) (9a, 9b) and (4) (sprint 10); (1), the
  linear chain's proven bound mode by mode (G9), (2), Morrison's model error by Schlichting's digitised points with the
  0.39 to 0.48 spread labelled until then (sprint 15 leaves it "waiting on the owner"), and (5)'s exact softening
  period after sprint 4 have none.
- The Millennium Bridge, the owner's example of a preset that is a calculator (`worlds.md` section 1): the crowd is a
  dashpot of N × 300 N s/m on one mode, the deck's 500 t, 11 703 400 N/m and 48 381 N s/m are hand-set literals
  (`tier9.py:277-292`), the evidence divides by `2.0 * 3.141592653589793` (`tier9.py:293`), a bare float π, and
  Dallard's 0.80 Hz enters with σ unknown, so its row decides nothing.
- The lesson is 255 lines for 25 presets and ten topics; `tier9.md` names no model error, though Hooke's law, the
  small-angle period, the linear wave equation and the drag laws are truncated models (item 72).
- Item 90 (1): the colliding bodies of `tier9_collisions.py` (`STEEL_CRADLE`, `BALL_STACK`, `CRUMPLE_ZONE`) set no
  material, which Tier 7's sprint 12 will require.
- The sandbox: of Tier 9's Scene calls, `add_dashpot`, `add_chain`, `add_string`, `add_slinky`, `add_beam`,
  `set_driving_force`, `set_air_drag`, `set_stokes_drag` and `set_material` have no control (no hit in `viz/`).
- The walkthrough covers 16 of the 25 presets.

### Sprint P1: the linear chain's proven bound, mode by mode (item 92 (1); G9)

The worker makes a chain of equal masses and springs along a line, with or without equal dashpots, carry section 4.4's
proven bound in each normal mode: the modes are the closed forms of section 4.5 (sin(k j a), ω_k = 2√(K/m) sin(k a/2)),
each mode an exactly solvable oscillator, and the run's state is enclosed as the sum of the modes' enclosures with the
modal transform's rounding counted. A nonlinear system keeps the labelled half-step estimate. The test: `CHAIN_WAVE_SPEED`
at 1 s declares a proven range that holds a 50-digit modal solution, and its label reads proven. The review checks the
transform's rounding count. An unequal chain waits for `mathematics_advanced.md` 2.2 (G7).

### Sprint P2: Morrison's correlation with its labelled spread (item 92 (2)), after sprint 15

The worker gives the sphere-drag record of sprint 15 the model error item 92 sets for now: the measured C_d spread 0.39
to 0.48 over the subcritical range, as a labelled estimate with its source, carried by `air_drag.py` and combined in
the drag presets' evidence rows. The test: `NEWTONS_DROPS_FROM_ST_PAULS` prints the model error and its label. The
review checks the spread's source.

### Sprint P3: Schlichting's points digitised and Morrison's residual (item 92 (2); a reading sprint)

The worker digitises Schlichting's plotted C_d against Re for a sphere (*Boundary-Layer Theory*, the edition and figure
named), labelled as digitised with the method, into `sphere_drag.py`, and fits Morrison's correlation's residual
standard deviation over the points (`docs/guides/data.md`, a fitted model), which replaces P2's spread as the model error. The
test: the record holds the points and the residual; the drag presets read it. The review checks the digitisation note
and that no point is judged against a fit to itself.

### Sprint P4: the softening spring's exact period (item 92 (5)), after sprints 4 and 6

The worker builds the period of a cubic spring with c < 0 by the imaginary modulus, K(iκ) = K(κ/√(1 + κ²))/√(1 + κ²),
on sprint 4's one mean, and lifts sprint 6's refusal for amplitudes inside the potential's barrier, the refusal staying
beyond it (no oscillation). The test: c = −0.4 at a small amplitude gives a period whose range holds a 50-digit
quadrature. The review checks the modulus transformation.

### Sprint P5: the bridge's deck from Dallard's record

The worker computes the deck's stiffness and damping in `millennium_bridge_crowd` and `millennium_evidence` from the
record (`oscillators.py`: the south span's 0.80 Hz, the modal mass, the damping Dallard gives), with `PI` in place of the
float, each chosen figure commented "chosen" with its reason, and reads Dallard's paper for the frequency's resolution
(its measurement section), so the row's σ is the source's or "the source prints none" with the reason. The test: no
literal 11703400 or 48381 and no float π remain; the evidence row reads a verdict or names the missing σ. The review
checks the pages.

### Sprints P6 and P7: the Millennium Bridge as a world (worlds.md, W1; item 69)

P6: the worker reads Strogatz, Abrams, McRobie, Eckhardt and Ott, *Nature* 438, 43 (2005), into a dataset record: the
walkers' phase model (each walker's phase Θ_i with natural frequency from a distribution, coupled to the deck's phase),
the deck's equation, and their parameters with sources. P7: a preset `MILLENNIUM_BRIDGE_SYNCHRONY`: the deck's lateral
mode and N walkers each a phase oscillator, run for N from 100 to 300, the sway's amplitude and the walkers' order
parameter against N, the onset of synchrony read from the run beside the paper's critical crowd; the present one-mode
dashpot kept inside as the minimal model, its prediction printed beside. The test of P7: below the paper's critical N
the order parameter stays near 1/√N, above it it grows. The review checks the equations against the paper.

### Sprint P8: materials for Tier 9's colliding bodies (item 90 (1)), after Tier 7's P1 and P2

The worker sets the material of each body in `STEEL_CRADLE`, `BALL_STACK`, `CRUMPLE_ZONE`, `SOFT_FLOOR` and
`SPRINGY_NEWTONS_CRADLE` from the records, the stiffnesses and moduli of `tier9.py:208-210` and `tier9_collisions.py`
read from them where they stand for a real material and commented "chosen" where they do not. The test: with Tier 7's
sprint 12 in place, every Tier 9 preset runs to its stop. The review spot-runs two presets.

### Sprints P9 to P12: the lesson told along its runs (docs/guides/project-style.md, "The tier notes"; worlds.md section 6)

The worker rewrites `tier9.md`'s lesson around its runs, each law with "Why it must be so", "What breaks without it",
"The numbers" read from its presets, its history told in full and its model error named: P9 the spring and Hooke's law
(Hooke, *De potentia restitutiva*, 1678, his table; the linear term and the material's nonlinearity as its model error)
with `SPRING_AND_MASS` and `NEGATIVE_STIFFNESS`; P10 damping, driving and resonance (`DAMPED_THREE_WAYS`, `RESONANCE`,
`TACOMA_TWIST`, the bridge of P5 to P7); P11 the pendulum's period and its amplitude (`GALILEO_AT_EIGHTY_DEGREES`, the
small-angle model error); P12 waves, the slinky and the push that takes time (`CHAIN_WAVE_SPEED`, `FALLING_SLINKY`,
`STEEL_ROD_PUSHED`, `A_MILLION_BEADS`, the chain's (ka)²/24). The checkable result: every figure in each section appears
in its preset's `tools/run_preset.py` output. The review re-runs one preset per section.

### Sprint P13: drag told along its runs

As P9 for the drag section: Newton's drops from St Paul's and his bladders from the lantern (1710 and 1719, the
*Principia*'s third edition, his tables), the skydiver, Morrison's correlation with P2's model error, told stage by stage
from `NEWTONS_DROPS_FROM_ST_PAULS`, `NEWTONS_BLADDERS_FROM_THE_LANTERN` and `SKYDIVER_REACHES_TERMINAL_SPEED`. The
checkable result: every figure appears in its preset's output. The review checks Newton's table against the record.

### Sprints P14 to P16: the sandbox's Tier 9 controls

The worker adds a control, with its tooltip, for each Tier 9 Scene call that has none: P14 `add_dashpot`,
`set_driving_force` and `set_material`; P15 `add_chain`, `add_string` (with its pluck) and `add_slinky`; P16 `add_beam`,
`set_air_drag` and `set_stokes_drag`. The test of each: a `viz` test drives each control and reads the scene back. The
review loads a preset per control and changes it live.

### Sprint P17: the families of Tier 9 in the notes (item 69)

The worker adds the table "Every topic and its family" (the oscillator, damping and driving, resonance, the pendulum,
waves and the push that takes time, the collision that takes time, drag), the six slots each, a preset key or "missing"
with its sprint. The checkable result: every key loads. The review checks the slots.

### Sprint P18: Tier 9's classification (C14), after sprint 3

The worker sets each A9 id's `liftable` slot with its reason by sprint 3's kinds; A9.11 becomes a precondition with its
model error (sprint 10), and A9.23's softening refusal is `HELD` beyond the barrier (P4). The test: Tier 9's C14 registry
test. The review reads each reason.

### Sprint P19: the walkthrough's missing presets

The worker adds the 9 presets absent from `docs/lab/walkthrough/tier9.md`: `MILLENNIUM_BRIDGE_AS_MEASURED`,
`RIGID_AGAINST_DEFORMABLE`, `STEEL_CRADLE`, `BALL_STACK`, `CRUMPLE_ZONE`, `NEWTONS_DROPS_FROM_ST_PAULS`,
`NEWTONS_BLADDERS_FROM_THE_LANTERN`, `SKYDIVER_REACHES_TERMINAL_SPEED` and `NEGATIVE_MASS_ON_A_SPRING`. The checkable
result: every Tier 9 key appears in the walkthrough. The review re-runs two presets.

### Sprint P20: the explainers and the Measured rows read from runs, after P8

The worker runs the 25 presets and checks every figure in their explainers' moments and in `tier9.md`'s "Measured and
logged" against the output, fixing each that differs. The checkable result: the list of keys, each marked checked with
the count of figures read. The review re-runs three presets.

### Sprint P21: the presets in vector notation, after Tier 1's P8

As Tier 1's P9: `tier9.py` (39 component-built vectors), `tier9_collisions.py` and `tier9_drag.py`. The test: every
preset's readings unchanged bit for bit. The review reads each changed line.
