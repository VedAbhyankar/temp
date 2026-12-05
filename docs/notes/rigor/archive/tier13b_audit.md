# Tier 13b's special relativity: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 13b). It audits `physics/relativity/special/` on `main` at 6fef1932: `spacetime.py`, `lorentz.py`,
`functions.py`, `closed_form.py`, `dynamics.py`, `collisions.py`, `limits.py`, `light_clock.py`, `gravity.py` and
`assumptions.py`, with the simulation code that enforces Tier 13b's assumptions: `simulation/relativity.py`, the
`TIER13B_ASSUMPTIONS` of `simulation/assumptions.py` and the lines of `simulation/scene.py` that cite A13 ids.
`simulation/frames.py` holds the Galilean frames of the earlier tiers and cites no A13 id; the relativistic frame
lives in `relativity.py` (`Relativity.boost`, `event`), audited here. The dataset `simulation/datasets/relativity.py`
is read for the figures 13b's presets compare against; the presets themselves go to the presets layer, and the
figures they write in code are listed in D13 for it. `Quantity` belongs to the Tier 0 audit and `Vector` to the Tier 1
audit. 13b's `functions.py` belongs to `elementary_functions_audit.md` (S6 merged: exp's slope and floor without
libm; S13 later: the functions taken from Tier 0), cited here; D1 below is a defect that audit's table marked as
holding.

Line numbers are those of 6fef1932. The runs are scratch scripts that compare every result with the same quantity
worked to 60 digits in `decimal` (√, exp and ln from `decimal`, asinh and atanh from ln), at the ends and midpoint of
each input range as the range is stored (value ± radius; the floats `lower` and `upper` are outward hulls of it).

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check and go through one named `enforce` (owner items 81 and 88, `docs/project/plans/creative_mode.md` section 1); whether
each comparison decides by the ranges (item 76) and what it does with an undecided branch (item 89); whether it is
written in vector notation with dimensions; whether the law it computes is a named function; whether a truncated
model carries its model error (`docs/guides/data.md`, "A model's own error", item 72); and whether each tolerance names its
derivation.

The runs:

- exp, sinh, cosh, tanh and asinh at 400 arguments in [−30, 30] with radii 0, 1e-12, 1e-6 and 1e-3, each at three
  points of its range: 1200 checks a function, 0 failures. atanh at 400 arguments in (−0.999999, 0.999999): 1200
  checks, 0 failures. atanh at the float 1 − 2⁻⁵³ with radii 1e-20, 1e-19, 5e-18 and 2e-17: 4 checks, 4 failures
  (D1).
- γ by `gamma_of_speed` at 300 speeds, half of them at β = 1 − 10⁻ᵏ for k in (0.1, 15.5), with radii up to 10⁻³ of
  c − v, at the range's ends and midpoint: 900 checks, 0 failures; at exact float speeds, 300 checks, 0 failures. At
  β = 1 − 10⁻¹² written as a float, γ = 707075 ± 250: the float's own rounding of v, 3 × 10⁻⁸ m/s against
  c − v = 3 × 10⁻⁴ m/s, and no loss in the formula.
- `Boost.four_vector` on 300 events with |components| up to 10⁹ m, boosts in three axes up to β = 0.9999999: 292
  boosts made (8 random velocities above c refused, correctly), each image holding the 60-digit image, each
  interval's range holding the input's exact interval, each inverse returning a range holding the input: 3 × 292
  checks, 0 failures. At β² = 0.9999998 the interval's range is 15 % of its size wide (G2).
- `add_velocities`, `relative_velocity` and `rapidity` along a line, 200 pairs of β in (−0.999, 0.999), against
  (β₁ + β₂)/(1 + β₁β₂), (β₂ − β₁)/(1 − β₁β₂) and atanh β: 600 checks, 0 failures.
- `limits.momentum_error`, `kinetic_energy_error` and `clock_error` at 200 speeds in (10⁻⁶, 0.999) c against
  1 − 1/γ, (2γ + 1)(γ − 1)/(2γ²) and γ − 1: 600 checks, 0 failures.
- `ConstantForce` at 200 starts, u along and across the force up to 10 c, t up to 3 × 10⁷ s, against
  τ = (c/α)(asinh(u∥/√R) − asinh(u∥0/√R)), x∥ = (c/α)(W − W₀) and x⊥ = τ u⊥: 600 checks, 0 failures. At γ₀ ≈ 1000
  along the force, τ's range is 6 × 10⁻⁹ of itself wide (G3).
- `LightClock.tick` at 200 clocks with mirrors at any angle and β up to 0.999999, against γ 2L₀/c with
  L₀ = √((γ dₓ)² + d_y²): 0 failures.
- `LightClock.flash` over a range of t that spans the flash's turn at the second mirror, mirrors at five angles and
  β = 0.3, 0.6 and 0.9, t = 0.9999 t₁ ± 0.05 t₁, the true place at 101 moments of the range: in all 15 clocks, 9 to
  48 moments lie outside the returned range (D2). With the mirrors along or across the motion the returned range
  holds, by a symmetry of those two cases alone.
- `LightClock.ticks` for a clock at 10⁸ m/s, at the float nearest k × (tick's upper end) and the next float up, for
  k up to 10⁵: 145 540 counts decided, 2560 of them wrong (D3).
- `collisions.rest_mass` of one electron: γ = 10³ and 10⁶ give 9.109384 × 10⁻³¹ kg ± 1.8 × 10⁻³⁹ and
  9.110228 × 10⁻³¹ ± 1.8 × 10⁻³³; γ = 10⁸ and 10⁹ are refused, E/c − |p| lying under the components' rounding (G3).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken), gap (the result holds and is wider than it need be, or a piece the theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | spacetime.py:22-24 | c = 299 792 458 m/s exactly (A13.1) | holds | `decimal("299792458", ...)`, an integer below 2⁵³, radius zero; every frame reads the one constant, a what-if c passes through `checked_speed_of_light` |
| H2 | spacetime.py:28-64, 80-97 | a 4-vector is a `Vector` of one dimension measured by the Minkowski product, signature (−, +, +, +) (A13.2) | holds | `FourVector` subclasses `Vector`; its Euclidean `magnitude` and `dot` raise naming A13.2; `minkowski` refuses a non-4-vector and is quantity arithmetic, outward rounded; 292 boosted intervals hold the exact one |
| H3 | spacetime.py:100-111 | the separation's kind decided on the interval's range (A13.3, item 76) | holds | timelike when the range lies below zero, spacelike above, "undecided" otherwise: the undecided outcome is returned to the caller (item 89), and `Relativity.order` shows it as such |
| H4 | lorentz.py:44-51 | γ = 1/√((1 − β)(1 + β)), β ≥ 1 refused by the range (A13.4, A13.5) | holds | no subtraction of nearly equal numbers beyond 1 − β, which is exact for β in [1/2, 1] (Sterbenz) and carried as a range; 900 checks on ranges, 300 at points, 0 failures; the refusal's message lacks the id (D4) |
| H5 | lorentz.py:62-75 | γ = √(1 + u · u/c²) and γ − 1 = (u · u/c²)/(γ + 1) from the proper velocity | holds | each term positive, no cancellation at any speed; 600 checks through `limits`, 0 failures |
| H6 | lorentz.py:97-107 | the boost x' = x + ((w · x)/(γ + 1)) w − a₀ w, a₀' = γ a₀ − w · x, w = u/c | holds | derived in section 4.1 from x' = x + (γ − 1)(n · x)n − γβ ct; 292 images, 292 intervals and 292 inverses, 0 failures; written in vector operations with no division by \|v\| |
| H7 | lorentz.py:119-160 | velocities composed through the 4-velocity, rapidity asinh(\|u\|/c), speed tanh φ c (A13.11) | holds | 600 checks against the collinear closed forms, 0 failures; composition in proper velocities keeps the ranges narrow near c |
| H8 | functions.py:79-216 | exp, log, sinh, cosh, tanh, asinh with proven ranges (A13.5) | holds | 1200 checks a function, 0 failures; S6's slope from the series at its exact point, no libm |
| H9 | limits.py:14-42 | Newton's speed, momentum, kinetic energy and clock errors as exact shares of γ − 1 (A13.13) | holds | each share derived in section 4.3; 600 checks, 0 failures; the model error of Newton's mechanics is exact here, its whole size |
| H10 | closed_form.py:36-95 | the motion under a constant du/dt in closed form | holds | x∥, x⊥ and τ derived in section 4.2; 600 checks, 0 failures; the cancellation at high γ along the force is G3 |
| H11 | light_clock.py:64-81 | one round trip 2√Δ/(c² − v²) = γ 2L₀/c at any angle (A13.28) | holds | derived in the module's docstring and checked: 200 clocks, 0 failures |
| H12 | collisions.py:25-74 | rest mass √((E/c − \|p\|)(E/c + \|p\|))/c; sticking, emission, an elastic bounce reflected in the centre-of-momentum frame (A13.8, A13.9) | holds | the bounce keeps each momentum's size in the CM frame where p₁ = −p₂, so the total and the energies are kept; the refusal's message lacks the id (D4); the single fast body is G3 |
| H13 | gravity.py:60-97 | the retarded moment a proven range (A13.30) | holds | the gap g(t) falls with slope at most −(c − \|v_s\|), so one root; the bracket keeps a moment where g is surely positive and one where it is surely negative, each decided by the range; the refusals name A13.30 |
| H14 | relativity.py:205-212 | dv/dt = (α − ((α · v)/c²) v)/γ, α = du/dt | holds | from du/dt = γ a + γ³ (v · a) v/c² and 1 − v²/c² = 1/γ², section 4.4; the name "proper acceleration" for α is D10 |
| D1 | functions.py:226-236 | atanh's range near ±1 | defect | `reach = abs(x.value) + x.radius` is rounded to nearest and the slope 1/((1 − reach)(1 + reach)) taken at it; where the radius is under half a unit in the last place, reach rounds down to the midpoint and 1 − reach is too large by up to half of itself. atanh(1 − 2⁻⁵³ ± 10⁻²⁰) returns an upper end 18.715018911114807 against 18.715018913143159 at the range's end; at radius 2 × 10⁻¹⁷ the shortfall is 0.009. 4 of 4 checks fail |
| D2 | light_clock.py:100-126 | the flash's place and velocity over a range of t | defect | `_leg` picks the round trip and the leg from t's midpoint and evaluates that leg's line over the whole range; the docstring's claim that continuity at the turn gives a proven range is false: the line of the out leg read past t₁ is not the path of the way back. 15 oblique clocks, 9 to 48 moments of 101 outside. `flash_velocity` jumps at each turn and returns one leg's velocity (items 76, 89) |
| D3 | light_clock.py:128-136 | the count of round trips | defect | `floor(t.lower / tick.upper)` and `floor(t.upper / tick.lower)` take floats rounded to nearest, so a quotient just under an integer can round onto it: 2560 wrong counts in 145 540 decided. The undecided count raises without an id; item 89 asks for the counts the ranges allow |
| D4 | lorentz.py:49-50; functions.py:86-87, 121-124, 227-228; collisions.py:31-32; dynamics.py:41-42, 103-104, 148-149, 177-178, 192-193; light_clock.py:71-72, 89-90; closed_form.py:59-60; spacetime.py:117-118; relativity.py:564-565 | each refusal names its assumption and goes through one named check (items 81, 88) | defect | the id stands in a comment on the line of the test and not in the raised message; none goes through `enforce` (`enforcement.py` is not on main). `relativity.py:503`, `:554-556` and gravity.py's two refusals name their ids in the message |
| D5 | dynamics.py:4-7, 152-163; scene.py:2928-2938, 3736-3740, 4272-4274; assumptions.py:60 (A13.7) | "a force held through a step moves the body along its exact closed form, so the step adds rounding alone" | defect | true for a force constant in time. Gravity at light's speed sets each pull at the step's start and holds it; the true pull changes through the step (the bodies move, the retarded places move). The run is a first-order method in the force's change, its error uncounted, and the calculator check (A0.29, `Relativity.validate`) compares the particle with a stretch built on the same held force, so it cannot see the error (rule 7, item 72) |
| D6 | relativity.py:340-363 | a watched moment (a clock reading, a crossing) found in a step | defect | the early return at :345-346 decides "no crossing" on the nominal signs at the step's ends, so a range at either end that holds zero, or two crossings inside the step, are passed over (item 76). The calculator's closed forms take a range of t, so the absence of a root can be proven by the value's range over the whole step |
| D7 | dynamics.py:169-179, 188-194 | a direction of length one: a flash's (A13.18) and a kinetic energy's | defect | `agrees(length, ONE)` asks only that the ranges overlap; a direction whose range is wide passes, and the flash's 4-momentum (E/c, (E/c) n) is then lightlike within no stated bound. Item 79's rule for equality, or the direction built by normalising, n = d/\|d\| |
| D8 | spacetime.py:100-111 | a pair the scene states joined by light | defect | with `lightlike=True` a range surely below or above zero is still returned as timelike or spacelike; the scene's statement contradicts the ranges and is not refused (A13.1) |
| D9 | assumptions.py (engine), simulation/assumptions.py:1584-1700 | every id registered, enforced or stated unenforceable, tested | defect | A13.23 is cited at relativity.py:642 and readings.py:2270 and registered nowhere. A13.1 (a postulate), A13.6 (E² = (pc)² + (mc²)², a theorem of the construction) and A13.11 (a law) have no enforcing line and their entries do not say why. A13.9's post-check (`Collision.momentum_kept`, `energy_kept`, relativity.py:113-118) is recorded and enforced nowhere: A4.10's form, kind `EVENT`. A13.7's text claims D5's exactness |
| D10 | closed_form.py:3-4, 37-45; dynamics.py:6-7, 47-48, 96, 105; relativity.py:69-70, 208; simulation/assumptions.py:1664-1670 (A13.27) | α = F/m is "the proper acceleration, what an accelerometer reads" | defect | du/dt = F/m equals the proper acceleration only along the motion. In the momentary rest frame the accelerometer reads a₀, and γ du/dt = a₀ + (γ − 1)(a₀ · n) n (section 4.4): across the motion du/dt = a₀/γ. A body without a mass given an `a` with a part across its motion does not keep its accelerometer's reading. The physics is right for the 1-D presets (the twins, one g for a year); the name and A13.27's text are wrong in general |
| D11 | light_clock.py:86-90; closed_form.py:54-60 | a speed or a du/dt whose range holds zero | defect | refused with IndeterminateError (no id). Item 89: a covering range has meaning in both. L₀ = \|d + (γ − 1)(d · n) n\| lies in [\|d\|, γ\|d\|] for every direction n, so its hull covers the unknown direction; the motion under a du/dt whose range holds zero lies within the steady motion's place ± ½ \|α\|ᵤₚ t² on each axis, since \|dv/dt\| ≤ \|du/dt\| (section 4.4) |
| D12 | relativity.py:547-559; gravity.py:17-22; simulation/assumptions.py:1682-1700 (A13.30) | truncated models carry their model errors (item 72) | defect | `gravity_left_out` is general relativity's weak-field term to first order in G M/(r c²) and carries no next term; A13.30's pull keeps an aberration of order v/c against general relativity, declared in words and sized nowhere on the readings |
| D13 | simulation/datasets/relativity.py:87-92, 103-104, 120-136, 270-280; presets/tier13b.py:40-41, 249, 260-261, 370 | measured figures with source, least count and convention (`docs/guides/data.md`) | defect | Rossi and Hall's 2.4 ± 0.3 μs is "from search summaries", the paper unread. Bertozzi's v²/c² rows are `stated` with no uncertainty, though the flight time's 7 × 10⁻¹⁰ s maximum and the printed digits (0.001, and 0.1 for "1.0") give one. Michelson and Morley's readings carry no least count (printed to 0.1 division, means of six). NTS-2's rate has none ("Buisson et al. 1978, to read"). For the presets layer: `MUON_MASS` (CODATA 2018) and `MUON_LIFE` (MuLan 2013) written in code without uncertainty; 0.9952 c and Frisch and Smith's γ = 8.4 ± 2 written in code; 9.82022 m/s² for "one g" with no source |
| G1 | lorentz.py:78-116 | the Lorentz group as a type (`mathematics_advanced.md` 2.4) | gap | 13b has a boost as a typed object acting on `FourVector`, its inverse and the identity (zero velocity); it lacks the composition of two boosts (a boost times a rotation, the Thomas–Wigner rotation), rotations, a Lorentz transformation as a linear operator on 4-vectors with ΛᵀηΛ = η checked on ranges, and the generators (the rapidity is a scalar along a line) |
| G2 | lorentz.py:97-107; spacetime.py:93-97 | the interval kept by every boost | gap | it holds on every range (292 of 292), and is wide at high γ: at β² = 0.9999998 the range of −(a₀')² + \|a'\|² is 15 % of the interval, the cancellation of two terms of size γ² \|a\|², fed by a γ whose range is 9 × 10⁻⁷ of itself wide at β = 0.9999999,
some three orders above the input's rounding (Sprint 12 traces it). In light-cone coordinates a boost along n multiplies a₀ − a∥ by e^φ and a₀ + a∥ by e^−φ, and the interval −(a₀ − a∥)(a₀ + a∥) + \|a⊥\|² is kept to the rounding of e^φ e^−φ |
| G3 | closed_form.py:84; light_clock.py:76-79; collisions.py:29-33 | cancellations left | gap | τ's D = α t (W₀ − u∥0 (u∥ + u∥0)/(W + W₀)) cancels when u∥0 ≫ √R: at γ₀ ≈ 1000, 6 × 10⁻⁹ relative width (section 4.2 gives a form without it). The light clock's back = (√Δ − d · v)/(c² − v²) cancels when the mirrors lie along a fast motion, and c² − v · v near c. A single body's rest mass from E/c − \|p\| is refused at γ ≥ 10⁸ for an electron; a body's rest mass is its own `mass`, and a system's M² c² = Σ mᵢ² c² + 2 Σᵢ<ⱼ mᵢ mⱼ c² γᵢⱼ with γᵢⱼ − 1 from the relative proper velocity has no cancellation |
| G4 | dynamics.py:111-133; collisions.py:25-33 | E² = (pc)² + (mc²)² as a named law | gap | it holds by construction of `four_momentum` (γ² m² c² − m² u² = m² c²) and `rest_mass` solves it for M, but the law has no function of its own (`energy_of_momentum(p, m)`) and no post-check that −P · P = (mc)² within the ranges |
| G5 | lorentz.py:163-171 | the Doppler factor | gap | the cosine's range is not checked within [−1, 1]; at θ = 0 and β near 1, 1 − β cos θ cancels: γ(1 − β) = e^−φ gives the head-on factor without it |
| G6 | functions.py:109-111, 173-175 | one-sided bounds as floats | gap | `exp_upper` and `cosh_upper` return floats that are proven upper bounds (rule 1 asks for a type that marks a bound; Tier 11c's G8) |
| G7 | functions.py:23, 86 | e^x refused above 700 | gap | `elementary_functions_audit.md` D6: e^709 is a binary64 number; the unification (S13) takes Tier 0's limit |
| G8 | relativity.py:427-447 | Newton's model error in a Newtonian scene (A13.13, A13.19) | gap | each body's γ − 1 is read from its trace and flagged where it surely passes the scene's model tolerance (Q14); the comparisons of Tiers 2 to 10 do not yet combine it with the measured σ (item 72), though at 10 km/s it is 5.6 × 10⁻¹⁰ and below every σ of their data |
| G9 | dynamics.py:111-133; collisions.py | dimensions at entry | gap | `RelativisticParticle.u` given directly is checked as a vector of m/s; `elastic`'s `line` is unchecked (its dimension cancels, its zero length divides by a range holding zero and raises from Tier 0 without an id) |

### The tool's 77 findings

`docs/notes/RIGOR_AUDIT.md` lists 77 findings for `physics/relativity/special`, made before S6 (some line numbers moved:
`functions.py:89` is now 91, `:94` now 105, `:115` now 126, `:164` now 175, `:216` now 227). Ruled: 36 defects, 2
gaps, 39 false positives.

R1, bare floats (16): 2 defects, 1 gap, 13 false positives.

- Defects: light_clock.py:125 and 126, `flash_velocity`'s leg chosen from the midpoint (D2).
- Gap: functions.py:164 now 175, `cosh_upper` returns a float bound (G6).
- False positives: collisions.py:38, 46, 74 and dynamics.py:99 (a quantity's reciprocal times a vector, outward
  rounded); functions.py:89 and 94 (S6 replaced both with `exp_upper` and the series at its exact point); functions.py:115
  (`math.sqrt(0.5)` chooses the branch alone: any m in a few units in the last place of 1/√2 keeps \|ratio\| under
  0.172, within the slope bound's 0.18); gravity.py:57 (a float moment inside the bisection, joined into a range by
  `between` at :97); limits.py:37, lorentz.py:51, 70, 75 and 171 (quantity arithmetic; 600, 900 and 600 checks, 0
  failures).

R2, tolerances (6): 6 false positives. functions.py:115 (the branch above) and the five `abs(x.value) <= 0.5` of
sinh, cosh, tanh, asinh and atanh choose a method and are no tolerance: the series is summed at the exact midpoint, and
each tail bound (2\|t\| for x²/6 ≤ 1/2, the first omitted term of an alternating series whose ratio x²(2k + 1)²/((2k +
2)(2k + 3)) is under one, \|t\|/(1 − z²)) holds at any threshold under one. Sprint 1 writes that derivation on the
lines.

R3, figures in code (2): 1 gap, 1 false positive. Gap: `LARGEST_EXPONENT = 700.0` (G7). False positive: 0.18 at
functions.py:119 now 130, a bound of \|ratio\| ≤ (√2 − 1)/(√2 + 1) = 0.1716, written beside it.

R4, assumption citations (40): 21 defects, 19 false positives.

- The registry's rows (12): defects A13.1, A13.6, A13.11 (no check and no statement why, D9), A13.4, A13.5, A13.8,
  A13.18 (the enforcing raises lack the id in their messages, D4), A13.7 (D5, D9), A13.9 (the post-check enforced
  nowhere, D9). False positives: A13.3 (decided by the range at spacetime.py:107-111, the undecided outcome returned,
  item 89), A13.10 (enforced by `Relativity.validate`, raised at scene.py:4404-4405), A13.13 (flagged on the ranges at
  relativity.py:443; a reading with no refusal).
- Lines (28): defects closed_form.py:59, collisions.py:31, dynamics.py:41, 103, 148, 192, functions.py:86, 112 now
  123, 216 now 227, light_clock.py:71, 89, lorentz.py:49 (the raise below each lacks the id, D4; light_clock.py:89 and
  closed_form.py:59 are D11 as well). False positives: dynamics.py:65 (a proper velocity of any finite size is a
  speed below c: no check is needed, and the comment should state it), dynamics.py:92, light_clock.py:74, limits.py:27, 35,
  42, lorentz.py:91, 126, 127, 170 (calls of `proper_velocity` or `gamma_of_speed`, which raise at lorentz.py:50),
  light_clock.py:76, 78 (derivations, c² − v² positive by the check at :74), spacetime.py:24 (the constant's
  definition), spacetime.py:107, 109, 111 (decisions by the range with their outcomes).

R5, duplicated operations (13): 13 defects. exp, exp_upper, `_exp_series`, log, sinh, cosh, cosh_upper, tanh,
atanh and `_atanh_series` belong to the unification of the elementary functions (`elementary_functions_audit.md`, S13
for exp and log, the hyperbolic module after it); `gamma_of_speed`, `gamma` and `gamma_minus_one` are the one γ of
relativity, defined again in four other tiers' modules (Tier 11c's retarded fields, Tier 12, and the κ of Tier 11c's
grid rounding, which is another function under the same name): Sprint 19.

R6, units (0).

## 3. Dimensions, vector notation and named laws

Every input is checked at entry: events in seconds and metres, velocities and proper velocities as vectors of m/s,
proper accelerations of m/s², forces of newtons, rest masses of kilograms, energies of joules, a 4-vector of one
dimension (A1.4). The exceptions are G9's. The code is in vector notation throughout: the boost, the composition,
the closed form and the elastic bounce are scalar-times-vector expressions with no component cast to a vector, and a
4-vector's Euclidean length is refused.

The named laws: the Lorentz transformation (`Boost`), γ (three forms), the proper velocity, the composition of
velocities and of proper velocities, the rapidity, the Doppler factor, the Minkowski product and the interval, the
proper time between events, the closed-form motion under a constant du/dt, the rest mass of a 4-momentum, the
collisions, Newton's four model errors, the light clock's tick, the retarded moment and the retarded pull, and the
weak-field clock term. Missing: E² = (pc)² + (mc²)² by name (G4); the Lorentz group (G1). The 4-acceleration and the
proper acceleration have no function, and D10's confusion of du/dt with the proper acceleration follows from that.

## 4. The proofs the sprints rest on

### 4.1 The boost (H6, G2)

With n = v/\|v\|, β = \|v\|/c, the standard boost is ct' = γ(ct − β n · x), x' = x + (γ − 1)(n · x) n − γβ ct n. With
w = γβ n = u/c: γβ ct n = a₀ w, γβ n · x = w · x, and (γ − 1)(n · x) n = ((γ − 1)/(γ²β²))(w · x) w = (w · x) w/(γ + 1),
since γ²β² = γ² − 1 = (γ − 1)(γ + 1). No division by \|v\| remains. In light-cone coordinates a± = a₀ ± n · a, the
boost along n gives a₊' = e^−φ a₊, a₋' = e^φ a₋, a⊥' = a⊥, with e^φ = γ(1 + β) = γ + \|w\|; the interval
−a₊ a₋ + \|a⊥\|² is then kept up to the two products' roundings, which is G2's fix.

### 4.2 The constant du/dt (H10, G3)

With u∥ = u∥0 + αt, R = c² + u⊥ · u⊥, W = √(R + u∥²): dx∥/dt = c u∥/W gives x∥ − x∥0 = (c/α)(W − W₀) = c t (u∥ + u∥0)/(W
+ W₀), from W² − W₀² = αt (u∥ + u∥0). dτ = c dt/W gives x⊥ = τ u⊥ and τ = (c/α)(asinh(u∥/√R) − asinh(u∥0/√R)) =
(c/α) asinh(D/R), D = u∥ W₀ − u∥0 W = αt (W₀ − u∥0 (u∥ + u∥0)/(W + W₀)), from asinh a − asinh b = asinh(a√(1 + b²) −
b√(1 + a²)). The bracket cancels when u∥0 is large and positive. Writing W₀ − u∥0 s with s = (u∥ + u∥0)/(W + W₀) over
the common denominator: W₀(W + W₀) − u∥0(u∥ + u∥0) = W₀ W − u∥0 u∥ + R, and W₀W − u∥0u∥ = (R² + R(u∥0² + u∥²))/(W₀W +
u∥0u∥), so D/R = αt (1 + (W₀² + u∥²)/(W₀W + u∥0u∥))/(W + W₀), every term positive where u∥0 u∥ ≥ 0; where the signs
differ the present form has no cancellation. Sprint 13 takes each form on its side.

### 4.3 Newton's model errors (H9)

Newton's velocity after an impulse J is J/m = u: \|u\|/\|v\| − 1 = γ − 1. His momentum m v leaves out 1 − 1/γ of γ m v.
His ½ m v² against (γ − 1) m c², with v² = c²(γ² − 1)/γ², leaves out 1 − (γ + 1)/(2γ²) = (2γ + 1)(γ − 1)/(2γ²). His one
clock runs ahead by t/τ − 1 = γ − 1. Each is exact and computed from γ − 1 without cancellation: the model error of
item 72 is here the whole difference, with β²/2 its leading term.

### 4.4 du/dt, dv/dt and the proper acceleration (H14, D10, D11)

From u = γ v, du/dt = γ a + γ³ (v · a) v/c². With a = (α − ((α · v)/c²) v)/γ: γ a = α − ((α · v)/c²) v, and v · a =
(α · v)(1 − v²/c²)/γ = (α · v)/γ³, so du/dt = α. In the momentary rest frame the accelerometer reads a₀; the
4-acceleration's space part in the scene's frame is γ du/dt, and the boost back gives γ du/dt = a₀ + (γ − 1)(a₀ · n)
n. Along the motion du/dt = a₀; across it, du/dt = a₀/γ. For D11: \|dv/dt\| = \|α − ((α · v)/c²) v\|/γ ≤ \|α\|, since
the bracket's size squared is \|α\|² − (α · v)²(2 − v²/c²)/c² ≤ \|α\|² for v < c; so each component of x(t) lies
within ½ \|α\|ᵤₚ t² of the steady motion's.

### 4.5 atanh's slope (D1)

For x in [m − ρ, m + ρ] with m + ρ < 1, \|atanh(x) − atanh(m)\| ≤ ρ/(1 − r²), r = \|m\| + ρ exactly. The code's r is
the float nearest \|m\| + ρ, which can lie below it by half a unit in the last place, 2⁻⁵⁴ in [1/2, 1), while 1 − r can
be as small as 2⁻⁵³. Rounding r up (`math.nextafter(abs(m) + ρ, inf)`) gives r̂ ≥ r; for r̂ in [1/2, 1], 1 − r̂ is
exact (Sterbenz); 1 + r̂ and the product rounded down and the quotient rounded up are three roundings, inside the
factor 1 + 2⁻⁴⁸. sinh's and cosh's `reach` gain the same rounding up; their slopes vary slowly, so no failure was
found there, but the proof needs it.

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A13.14 | relativity.py:172-173; scene.py:935 | a rigid body refused in a relativistic scene, the message naming the chain | holds |
| A13.15 | relativity.py:174-175; scene.py:2443-2459, 2619-2629 | springs, dashpots and chains refused through `_refuse_at_once` | holds |
| A13.16 | relativity.py:170-171; scene.py:1871, 2904-2908 | gravitation at once refused, gravity at c named | holds |
| A13.19 | scene.py:2877-2886; relativity.py:427-447 | the mechanics chosen before a run; Newton's model error flagged where it surely passes the tolerance | holds; G8 |
| A13.20 | relativity.py:100-103, 236-244; scene.py:4404-4405 | each body's clock checked against its calculator every step | holds for a held force; under D5 the check cannot see the step's error |
| A13.21 | relativity.py:303-316, 496-503 | events carried by `Boost`; a moving body's clock refused on a line of simultaneity, naming A13.21 | holds |
| A13.22 | relativity.py:318-326 | the order from `separation_kind`, "undecided" shown | holds |
| A13.23 | relativity.py:642; readings.py:2270 | world lines drawn from nominal values | unregistered (D9) |
| A13.25 | relativity.py:561-566 | a what-if c surely above zero | holds; the message lacks the id (D4) |
| A13.27 | scene.py:878; dynamics.py:148-149 | a body without a mass moved by its given a | D10's text; D4 |
| A13.28 | relativity.py:600-612 | a clock its mirrors no longer make shown as a refused row | holds; D2, D3 inside the clock |
| A13.29 | relativity.py:547-559 | the height's term declared beside each clock | holds; its model error is D12 |
| A13.30 | relativity.py:378-414; scene.py:2911-2938; gravity.py | the retarded moment a proven range, the pull toward the retarded place, uniform motion before the start | the moment holds (H13); the step under the changing pull is D5; the aberration's size is D12 |
| A13.9 | relativity.py:105-125, 271-301 | the 4-momentum kept, recorded as `momentum_kept` and `energy_kept` | recorded, enforced nowhere (D9) |
| — | relativity.py:340-375 | watched moments bracketed by bisection on the calculator's ranges | D6 |

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
6fef1932. Each refusal is written in the form `enforce("A13.n", holds, message, Error, lift=KIND)` of
`creative_mode.md` section 1. Until `enforcement.py` lands, a sprint writes the same check as a raise naming the id
in its message, with a `# enforce: KIND` comment, so the routing sprint (Sprint 4b) converts it line for line. None
touches `quantity.py` or the shared registries beyond Tier 13b's rows, so the sprints run beside other tiers'.

### Sprint 1: atanh's slope from a reach rounded up (D1)

In `functions.py`, `atanh`: `reach = math.nextafter(abs(x.value) + x.radius, math.inf)`; the slope
`math.nextafter(1.0 / (math.nextafter((1.0 - reach) * math.nextafter(1.0 + reach, 0.0), 0.0)), math.inf)`, the proof
of section 4.5 in a comment. `sinh` and `cosh`: `reach` rounded up the same way. Write the series' tail derivations
on the five `<= 0.5` lines (R2). Test, in `tests/test_tier13b_functions.py`: `atanh(Quantity(1.0 - 2.0**-53,
radius=1e-20))` holds atanh(1 − 2⁻⁵³ + 10⁻²⁰) worked to 60 digits in `decimal`; the same at radii 10⁻¹⁹, 5 × 10⁻¹⁸,
2 × 10⁻¹⁷.

### Sprint 2: the flash over a range, leg by leg (D2, items 76 and 89)

In `light_clock.py`, `_legs(t)` returns every (n, outward, part of t) whose leg's closed interval [n tick, n tick + t₁]
or [n tick + t₁, (n + 1) tick] meets t's range, each part as a `between` of its ends (the ends of each leg as ranges
of `self.out` and `self.tick`). `flash` evaluates each leg's line on its part and returns the hull (Tier 1's vector
`between`, component by component); `flash_velocity` returns the hull of the legs' velocities. Each leg's formula is
exact on its closed interval and the hull of the parts holds their union. Test: a clock with mirrors at 0.3 rad,
β = 0.9, t = 0.9999 t₁ ± 0.05 t₁: the place at 101 moments, worked to 60 digits, lies in the returned range;
`flash_velocity` over the same range holds both legs' velocities.

### Sprint 3: the count of round trips by outward quotients (D3, item 89)

`ticks_range(t)` returns (low, high): low = floor of the lower end of `Quantity(t.lower) / Quantity(tick.upper)` (an
outward-rounded quotient), high = floor of the upper end of `Quantity(t.upper) / Quantity(tick.lower)`, both clamped
at zero; `ticks(t)` returns low where low = high, else `raise IndeterminateError("... (A13.28)")  # enforce:
INPUT`. Test: the clock at 10⁸ m/s of section 1, k up to 10⁴: every decided count equals floor(t/T) for both ends of
the tick's range, worked in `decimal`.

### Sprint 4a: the ids in the messages (D4)

Add the id to each raised message listed under D4, and a `# enforce: KIND` comment: lorentz.py:50 A13.4 `HELD` (the
root of a negative range has no meaning); functions.py:87 A0.2 `HELD`, :122 and :124 A0.11 `HELD`, :228 A13.4
`HELD`; collisions.py:32 A13.8 `HELD`; dynamics.py:42 A13.8 `HELD` (1/m follows), :104 A13.7 `INPUT`, :149 A13.27
`INPUT`, :178 and :193 A13.18 `INPUT`; light_clock.py:72 A13.28 `INPUT`; spacetime.py:118 A13.3 `HELD` (√ of a range
holding positive values); relativity.py:565 A13.25 `HELD`. Test: each raise's message names its id.

### Sprint 4b: through `enforce`, once `enforcement.py` is on main (items 81, 88)

Each line of 4a becomes one `enforce` call with the kind written there. Test: in creative mode, `Boost` at 1.1 c
still raises (`HELD`); a massless body given a force is recorded and the run goes on (`INPUT`).

### Sprint 5: the step under a changing pull, a labelled estimate (D5, item 72)

In `scene._pull_at_light_speed`, after each step compute the retarded pulls again at the step's end and store for
each body the estimate ½ \|F_end − F_start\| dt/m on its proper velocity and ¼ \|F_end − F_start\| dt²/m on its place
(the first omitted term of a force held at the step's start, for a force linear in time through the step), widen the
particle's u and x by them as a labelled estimate (A13.30, `docs/guides/data.md`), and show it in the readings. Restate
A13.7 in the registry: exact for a force constant through the step; a changing force carries the estimate. The proven
enclosure waits for question 1. Test: the Sun's move preset at dt and dt/2: the run at dt/2 lies within the run at
dt's estimate.

### Sprint 6: watched moments decided by the ranges (D6, item 76)

In `relativity._crossing`, before the nominal test, evaluate f on `between(lo, hi)`: if its range surely excludes
zero, return None, proven; otherwise bisect as now, and where the end signs agree with a range holding zero, split the
step and decide each half the same way, to `BISECTIONS` levels, then return the step as the range. Delete the nominal
early return. Test: a proper-time watch whose target lies one rounding from a step's end is found.

### Sprint 7: directions of length one (D7, item 79)

`Flash` and `proper_velocity_of_kinetic_energy` take any nonzero dimensionless direction d and use n = (1/\|d\|) d,
refusing \|d\| whose range holds zero with A13.18 (`HELD`). Test: a flash built from (3, 4) moves at c, and its
4-momentum's Minkowski square holds zero with a range under 10⁻³⁰ of (E/c)².

### Sprint 8: the stated light pair checked (D8)

In `separation_kind`, with `lightlike=True` and the range surely away from zero, `raise ValueError("... (A13.1)")
# enforce: INPUT`. Test: a pair 1 m apart at the same moment, stated lightlike, raises naming A13.1.

### Sprint 9: the registry (D9)

Register A13.23 (world lines drawn from nominal values: a drawing, no check) or remove its two citations; A13.1's
entry says it is a postulate built into C and checked through A13.18's flashes; A13.6's says it is a theorem of
`four_momentum`, checked by Sprint 14's post-check; A13.11's says it is a law proven by the boost; A13.7's text per
Sprint 5. `Relativity.collide` enforces A13.9 on `momentum_kept` and `energy_kept`, kind `EVENT` (A4.10's form).
Test: each registered id has an enforcing line or a stated reason; a collision whose totals are forced apart raises
naming A13.9.

### Sprint 10: du/dt named and A13.27 restated (D10)

Rename "proper acceleration" to "the rate of proper velocity, du/dt = F/m" in closed_form.py, dynamics.py,
relativity.py:69-70 and :208 and the lesson's matching lines; add `proper_acceleration(u, du_dt, c)` returning a₀
from γ du/dt = a₀ + (γ − 1)(a₀ · n) n solved for a₀ (a₀∥ = du∥/dt, a₀⊥ = γ du⊥/dt); A13.27's text: a body without a
mass keeps its given du/dt, which its accelerometer reads along its motion and γ times across it. Test: at u = (0,
3c), du/dt = (9.8, 0) m/s², `proper_acceleration` returns (√10 × 9.8, 0) within its range.

### Sprint 11: covering ranges where the direction is unknown (D11, item 89)

`_proper_length`: where the speed's range holds zero, return `between(self.length, self.gamma * self.length)`.
`ConstantForce`: where \|α\|'s range holds zero, the state is the steady motion's widened by ½ \|α\|ᵤₚ t² on each axis
of x, u = u₀ + α t as now, and τ the steady τ widened by \|α\|ᵤₚ t²/c (from \|dτ/dt − 1/γ₀\| ≤ \|u − u₀\|/c, γ ≥ 1);
section 4.4. Test: a clock at speed 0 ± 1 m/s returns L₀ holding \|d\|; a body under du/dt = 0 ± 1e-3 m/s² for 10 s holds
the exact places at α = ±1e-3.

### Sprint 12: the boost in light-cone coordinates (G2)

`Boost.four_vector` splits a into a₀, a∥ = n · a and a⊥ and transforms a± by e^∓φ, e^φ = γ + \|w\| (section 4.1);
keep the present form where w's range holds zero. First trace why the boost's γ at β = 0.9999999 carries a relative
width of 9 × 10⁻⁷ (γ = 2236.07 ± 0.002, along an axis or in three) when the float speed's rounding accounts for 5 ×
10⁻¹⁰; the widening lies in the chain `gamma_of_speed`, `proper_velocity`, `gamma` or in Tier 0's operations, and a
Tier 0 cause goes to that audit. Test: at β² = 0.9999998 a random event's interval range is under 10⁻⁵ of itself.

### Sprint 13: the cancellations (G3)

`ConstantForce.proper_time`: D/R by section 4.2's form where u∥0 and u∥ share a sign. `LightClock`: back = d · d/(√Δ +
d · v) where d · v ≥ 0, out = d · d/(√Δ − d · v) where d · v < 0; c² − v² as (c − \|v\|)(c + \|v\|). Test: at γ₀ = 1000
along the force, τ's relative width is under 10⁻¹⁴; at β = 0.9999999 along the mirrors, the tick's relative width is
under 10⁻¹³.

### Sprint 14: E² = (pc)² + (mc²)² named, and the rest mass without cancellation (G3, G4)

`dynamics.energy_of_momentum(p, m, c)` returns √((pc)² + (mc²)²); `collisions.rest_mass` of a system of bodies takes
the bodies and sums mᵢ² + 2 Σ mᵢmⱼ (1 + (γᵢⱼ − 1)), γᵢⱼ − 1 from `gamma_minus_one` of the relative proper velocity;
the 4-momentum form stays for light. `RelativisticParticle.four_momentum`'s −P · P checked against (mc)² as a
post-check (A13.6, `EVENT`). Test: one electron at γ = 10⁹ has rest mass 9.1093837015 × 10⁻³¹ kg within its range.

### Sprint 15: the Doppler factor (G5)

Refuse a cosine whose range leaves [−1, 1] (`INPUT`, a new id A13.31 registered); compute 1 − β cos θ as (1 − β) + β(1
− cos θ) with 1 − β = 1/(γ²(1 + β)). Test: β = 1 − 10⁻¹², θ = 0 gives e^φ within 10⁻⁹ of itself.

### Sprint 16: the model errors of the weak field and of the retarded pull (D12, item 72)

`gravity_left_out` returns its term with the next term's size, (G M/(r c²))² × (the term's coefficient), as a
labelled model error; the retarded pull's rows carry the aberration's size \|v_s\|/c × \|F\| as a labelled model error
against general relativity. Test: at the Earth's surface the model error is under 10⁻¹⁸; the Sun's move preset shows
the aberration's size.

### Sprint 17: the data (D13)

Read Rossi and Hall (Physical Review 59, 223, 1941) for the mean life and its uncertainty as printed; derive each of
Bertozzi's v²/c² uncertainties from the flight time's 7 × 10⁻¹⁰ s maximum (σ = a/√3) and the path, and record the
printed digits' least count beside them; record the least count of Michelson and Morley's readings (0.1 division, a
mean of six). For the presets layer: `MUON_MASS` and `MUON_LIFE` as dataset records with CODATA's and MuLan's
uncertainties; 0.9952 c read from Frisch and Smith's record; "one g" as standard gravity, 9.806 65 m/s² exactly
(3rd CGPM, 1901), or 9.82022's source named. Test: each figure read by the presets has a source and an uncertainty or
the note that its source gives none.

### Sprint 18: toward the Lorentz group (G1, after `mathematics_advanced.md` 2.2 and 2.4)

A `LorentzTransformation` as a linear operator on `FourVector` (the matrix type of 2.2), with composition, inverse,
the identity, rotations, `Boost.as_transformation()`, and ΛᵀηΛ = η checked on ranges; the composition of two
non-collinear boosts decomposed into a boost and its Thomas–Wigner rotation. Test: two perpendicular boosts at 0.6 c
compose to a boost and a rotation by the angle worked to 60 digits.

### Sprint 19: the functions and γ, one each (R5)

After the functions audit's S13 and the hyperbolic module: 13b imports exp, log, LN2, exp_upper and the five
hyperbolic functions; `gamma_of_speed`, `gamma` and `gamma_minus_one` become the one γ the other tiers import. Test:
the existing tests of the tiers that change pass; identity tests as S11.

### Sprint 20: the clocks' width narrow enough to discriminate (from the 15a merge, 2026-10-16)

In POUND_REBKA_1960 (Tier 15a) the flat row sets the scene's clocks, at rest 22.5 m apart with no weak field, beside
Pound and Rebka's (5.13 ± 0.51) × 10⁻¹⁵. The clocks' own bound is ± 4.5 × 10⁻¹⁵, wider than the shift: the range holds
zero and the weak field's 4.9169 × 10⁻¹⁵ alike, so the row prints "agrees" at 1.2σ and decides nothing (item 76). The
sprint finds where the width comes from (the proper time's sum over the steps, the ratio of two such sums) and
narrows it, by the step's own bound or a compensated sum, until it lies well below the shift; or, if it cannot,
the comparison reads "undecided" where a prediction's range holds a rival theory's prediction. Test: the flat row's
range excludes 4.9169 × 10⁻¹⁵, and the row disagrees with the measurement.

## 7. For the owner

The core of Tier 13b is sound: γ by (1 − β)(1 + β) and from the proper velocity without cancellation, the boost in
vector operations (292 events, the interval kept on every range), the composition of velocities and the rapidity, the
exact shares of Newton's model error, the closed-form motion under a constant force and the light clock at any angle,
each against 60-digit values with 0 failures in over 10 000 checks, and c exact. The defects are atanh's slope near 1
(D1), the light clock's flash and count over a range (D2, D3), refusals without ids or a single check (D4), the step
under a changing pull carrying an uncounted error (D5), events found on nominal signs (D6), the direction of a flash
accepted by overlap (D7, D8), the registry (D9), du/dt called the proper acceleration (D10), refusals where a
covering range has meaning (D11), model errors and data without their sizes (D12, D13).

Five questions.

1. The step under a changing pull (D5). Gravity at light's speed holds each pull through a step. Options: (a) the
   labelled estimate of Sprint 5, from the pull at the step's two ends; (b) a proven enclosure: the retarded pull makes
   the motion a delay differential equation, enclosed by Tier 5's Lohner machinery once its sprints land, the retarded
   moment's proven range as the delay. Recommended: (a) now, (b) after Tier 5's L2s to L6s.
2. du/dt and the accelerometer (D10). Options: (a) name du/dt for what it is, restate A13.27, and add the proper
   acceleration as a function (Sprint 10); (b) add as well a body that keeps a constant accelerometer reading in a
   direction fixed in its own frame, which has no closed form across the motion and needs the integrator with its
   bound. Recommended: (a) now; (b) as a world of its own if the book wants it (the rocket that steers).
3. Rossi and Hall's mean life (D13). The 2.4 ± 0.3 μs entered from search summaries. Recommended: read the 1941
   paper for their figure and its stated error, and until then mark the row a labelled estimate.
4. The retarded pull against general relativity (D12). The what-if keeps an aberration of order v/c that general
   relativity cancels. Options: (a) carry \|v_s\|/c × \|F\| as a model error on every reading of the pull; (b) refuse
   the pull where that error passes the scene's model tolerance. Recommended: (a), with creative mode showing the
   departure, since `docs/guides/data.md` refuses a model only where its expansion breaks down.
5. Speeds near c in presets. A speed written as a float β near 1 carries the float's rounding into γ (γ = 707075 ±
   250 at β = 1 − 10⁻¹²). Recommended: presets near c give γ, the rapidity or the proper velocity (or β as an exact
   decimal string), so the range is the physics's and not the float's.
