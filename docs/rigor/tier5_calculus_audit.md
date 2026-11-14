# Tier 5's calculus, audited (rigour sweep, stage "calculus and analysis")

Written 2026-10-13 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 1). The audit reads `main` at
30788ca4: `engine/tier5_gravitation/` (the dual numbers, the World's integrators, the long run, every stated
truncation or remainder) and `tools/turn_radius.py`. No engine code changes here. The elementary functions
(`calculus.sqrt`, `sin`, `cos`, and `_series`) belong to wip/rigor-functions, Quantity to wip/rigor-tier0, Tier 1 to
wip/rigor-tier1, the copies of each operation across tiers to wip/rigor-operators; findings that touch them are
named and handed over.

Verdicts: holds (a proven bound, or a labelled estimate labelled everywhere it is shown, its tolerances derived on
their lines); defect (a claim that fails, with a run or a derivation that shows it, or a rule of the sweep broken);
gap (a claim that may hold, whose proof or check is missing). Scratch runs: Python 3, from the worktree, the scripts
quoted in the evidence column; each figure is the run's own output.

RK4 lives in Tiers 6 and 10 (`engine/tier6_rotation/space.py`, `engine/tier10_analytical/integrators.py`), outside
this audit; the ODE-step operator below covers it when those tiers are swept.

## 1. Findings

### 1.1 The dual numbers (`calculus.py`, A5.18)

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| C1 | `calculus.py:1`, `:198-206`, `assumptions.py:244-253` | "each derivative exact within its range"; a value that is no dual of the seed "does not depend on the seed's axis, so its slope is zero" | defect, the most severe | A function that leaves the dual algebra returns a slope of exact zero with no warning. `gradient(lambda p: q.sqrt(p.dot(p)), (3, 4) m)` gives `(0, 0)`, the truth `(0.6, 0.8)`; through `calculus.sqrt` it gives `(0.6, 0.8) ± 5.6e-17`. A value rebuilt from `.value`, `Quantity(p[0].value ** 3, m^3)`, gives `(0, 0)` against `(27, 0)`. Where the escaped part multiplies a dual (`x * q.sqrt(x)`), `Dual.__mul__` takes it as a constant (`:96`) and the slope loses the escaped factor's derivative, again without warning. Every Tier 0 function a dual reaches (`q.sqrt`, and each function wip/rigor-functions adds) is such an exit. |
| C2 | `calculus.py:83-114` | the sum, product and quotient rules, each slope rounded outward by Quantity's arithmetic | holds | The slope is worked in Quantity arithmetic, so it is an interval extension of the derivative's expression. d(1/r)/dx at (0.1, 0.7) m: the exact value (60 digits, `decimal`) lies inside each component's range (radii 1.5e-16 and 9.0e-16). Over a wide input, d(x x)/dx on 1 ± 0.1 m reads 2 ± 0.2, the hull of 2x over the whole range: the slope encloses f' over the input's range, a stronger statement than A5.18 makes. |
| C3 | `calculus.py:28-56`, `:181-184` | nested seeds give second derivatives; seeds never mix | holds | The laplacian of 1/r at (0.3, -0.2, 0.9) m reads 0 ± 4.7e-15 1/m^3, holding 0. |
| C4 | `calculus.py:116-123`; any caller | a derivative where none exists is refused | gap | `abs` of a dual whose range holds 0 raises `IndeterminateError`, as it should. A function that branches on a value (`p if p.value >= 0 else -p`) at the kink 0 returns the slope 1 with no warning: the derivative of one branch of the code, where |x| has none. A5.18 states neither the rule a field's code must keep (stay in the dual algebra, branch on no value) nor a check. |
| C5 | `calculus.py:116-123` | Python's `**` on a dual | holds | `x ** 2` runs `Quantity.__pow__`, whose products dispatch to `Dual.__rmul__` (a subclass's reflected method runs first); d(x^2)/dx at 1.5 m reads 3. |
| C6 | `calculus.py:161-178` | `_series` caches by (name, value, radius) | gap, handed to wip/rigor-functions | The key holds no dimension: an angle and a length with one value and radius share an entry, so a later call with a length may return the angle's cached sine where Tier 1 would refuse it. |
| C7 | `calculus.py:209-220` | `partial` of f at x | gap | One seed per call is right; the interface takes a vector place only. There is no named derivative of a function of one quantity, and `slopes.hessian` (A5.24) is a second home for second derivatives beside nested duals. |

### 1.2 The World's integrators (`integrators.py`, A5.5, A5.6, A5.32)

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| I1 | `integrators.py:405-428`, `:496-531`, `assumptions.py:100-122` | under a position-dependent pull, each step widens the bodies' ranges by Richardson's estimate | defect (rule 1: the label is on the World, the number carries none) | Forward Euler on the 10 m circle about 10^12 kg, 50 steps a period: at step 402 the place is 34.85 m from the truth on y with a radius of 33.24 m, and `body.x` reads `(|x| ≤ 79, |x| ≤ 66) m`, a range with no mark that it is an estimate. The World flags it (`estimate_left` 40, `left_by` "remainder", worst share 1.59), and the sandbox shows the flag (`simulation.readings._untrusted_ranges`); any engine caller that reads `body.x` sees an enclosure. The registry (A5.6) and the notes (`tier5.md:188`) label it an estimate. The truncation is unproven where a proof is within reach (sprint S7 to S10). |
| I2 | `integrators.py:589-596` | under a uniform field the truncation is known exactly | holds | Explicit Euler leaves out a h^2/2 on the place, symplectic Euler adds it, velocity Verlet is exact, and every velocity is exact, since v(t + h) = v + a h. `widened_by` grows the radius by the bound's upper end (`quantity.py:314-323`), so the ranges of a and dt are covered; the step is linear in x and v, so interval arithmetic adds no wrapping. |
| I3 | `integrators.py:38-49` | orders p; global expansions (1, 2), (2, 4); third powers 3 and 6 | holds | Asymptotic statements (Hairer, Norsett and Wanner, II.8; Verlet's even expansion from its symmetry, Theorem 8.10 there). They size Richardson's table and claim no bound. |
| I4 | `integrators.py:51-55` | REMAINDER_SHARE = 0.5 covers the third column falling short by a factor of 2 | defect (rule 8) | The derivation on the line is a reading of runs, and the same runs exceed it: the factor reaches 2.07 (e = 0.8 at 300 steps), as the comment states. A tolerance whose own derivation shows a miss. Proving the truncation (S7 to S10) retires it; until then it stays a labelled estimate whose label must carry the 2.07. |
| I5 | `integrators.py:73-75`, `:559` | a third column under 2^-40 of the place's length is the runs' rounding | defect (rule 8) | The share is taken of the place vector's length, which depends on where the origin sits. The same 10 m circle translated 10^13 m from the origin skips every remainder under 2^-40 × 10^13 m = 9.1 m, while the runs' rounding there is ulp(10^13 m) = 2.0e-3 m a step. The rounding floor has a derivation available: each shadow run's own rounding range (S5). |
| I6 | `integrators.py:57-63`, `tools/turn_radius.py` | kappa rho ≥ 0.7591 on every ellipse and hyperbola served, so h kappa < 0.379 gives h < rho / 2 | holds, with two gaps | The proof's chain checks: rho ≥ sqrt(dist(M, 2 pi Z)^2 + s^2) from the critical values of Kepler's equation, kappa read conservatively (pull_rate adds a third term, which only raises it), boxes rounded outward. Gap I6a: the step from "h < rho / 2" to "Richardson's expansion converges" is an assumption, labelled one in A5.32 ("is assumed to converge as the motion's Taylor series in time does"); the Taylor series of x(t) and the expansion of the global error in h are different series. Gap I6b: `LIBM = 4` (`turn_radius.py:69`) allows 4 ulps to each `cos`, `sin`, `acosh`, `tanh`, `cosh`, `sinh`, `acos`, from glibc's measured table; on macOS's libm the figure has no source, and a measured table is no proof for either. |
| I7 | `integrators.py:241-285`, `:419` | the turn h kappa compared with TURN_LIMIT | defect (rule 1), minor | kappa is a bare float from `math.sqrt` and `math.hypot` on the slopes' middles. The 1.4e-3 margin under the proven 0.37955 dwarfs its rounding, so the verdict holds; the number crosses the function boundary with no range. |
| I8 | `integrators.py:288-330` | a body whose pull depends on no other body is one body about one point mass | gap | The code reads the hypothesis and checks it nowhere. Under `fixed_masses` with two equal sources at (±1, 0) m, a body at (0, 0.5) m reads a distance of 0.768 m to "its" mass against 1.118 m to either source, and `unproven_orbit` returns None. A5.32 says such a pull is read "by the same rate without a derived radius"; the World does not flag those steps, so its ranges there rest on an unproven radius (S12). |
| I9 | `integrators.py:471-478` | the shadows at h/2, h/4, h/8 | gap | They are stored at their middles, their rounding dropped (`p.nominal()`), so |a - T2| and the trust check carry no rounding range. Small beside the truncation at the steps used; uncounted. |

### 1.3 Other stated truncations and remainders in Tier 5

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| R1 | `gravity.py:126-134` | |remainder| ≤ g h^2 / R between the uniform potential g h and Newton's | holds | Newton's per kilogram: G M / R - G M / (R + h) = g R h / (R + h). Less g h: g h^2 / (R + h) ≤ g h^2 / R for h ≥ 0, which `_surface_height` enforces. Computed in Quantity arithmetic, the bound's upper end is used. |
| R2 | `tides.py:85-98` | |a_tide - a_1| ≤ n (n + 1) k r^2 / (2 (d - r)^(n + 2)) | holds | For a = -k x / |x|^(n + 1) and a unit u at angle cos^-1 c to x, |x| = rho: |D^2 a[u, u]|^2 rho^(2n + 4) / k^2 = m^2 (1 + (4 - 2m) c^2 + (m + 2)(m - 2) c^4), m = n + 1. For m ≥ 2 the quadratic in c^2 is greatest at an end: m^2 at c = 0 and m^2 (m - 1)^2 = n^2 (n + 1)^2 at c^2 = 1. So |D^2 a[u, u]| ≤ n (n + 1) k / rho^(n + 2), and Taylor's remainder with rho ≥ d - r on the segment gives the bound. `checked_power` admits n in {2, 3, 4} only, where m ≥ 3. |
| R3 | `oblate.py:66-82` | asin by its series for |s| ≤ 1/2, its range holding the exact value | holds; defect (rule 8) on two literals | The ratio (2k + 1)^2 / ((2k + 2)(2k + 3)) ≤ s^2 bounds the tail by the first term left out over (1 - s^2). Checked against a 60-digit sum at s = ±0.5, 0.49999999999999994, 0.4999, 0.3, 0.123456789, 1e-9: every range holds, the nearest edge 2.7e-17 inside. Underived: the stop `1e-18` (`:78`; harmless, the tail bound covers any stop) and the margin `math.ulp(abs(total.value))` (`:82`), which covers the float ratio's rounding (derivation in S11). |
| R4 | `oblate.py:39`, `:44-54` | the nodal rate's first-order truncation, TRUNCATION = 8 J2 (a_E / p)^2 of itself | gap (rule 7) | The 8 has no derivation or source on its line or in A5.46's text. A model error is the first omitted term or a sourced estimate of it (`docs/guides/data.md`); the J2^2 secular term of the node is printed in Brouwer (1959) and Kozai (1959). |
| R5 | `long_run.py:13-22`, `:193-197` | the long run's truncation \|r_h - r_(h/2)\| / 3, its rounding uncounted | holds (labelled estimate) | Labelled an estimate in the module, A5.29 and the notes (`tier5.md:597`). |
| R6 | `long_run.py:132` | a duration is a whole number of steps within `1e-9 * abs(duration) + 1e-9` | defect (rule 8), minor | Underived; a float product count h of decimal inputs differs from the duration by at most a few units of 2^-53 of it (S13). |
| R7 | `fields.py:42`, `:388` | MIDPOINT_SHARE = 1e-3 | holds | A stated limit, enforced by refusal on its line (A5.2). |
| R8 | `fields.py:54` | a rate's rounding within 2.3e-16 of it | holds | ulp(x) / |x| ≤ 2^-52 = 2.22e-16, so 2.3e-16 covers one ulp; `math.ulp(rate.value)` would say it on the line. |
| R9 | `fields.py:398` | `math.exp(rate t)` for G's scale | gap, handed to wip/rigor-functions | A bare float from an elementary function. |
| R10 | `enclosure.py:18` | UP = 1 + 2^-40 makes a float sum of at most 4096 nonnegative terms a bound | holds as arithmetic; defect (rule 6) | With n - 1 ≤ 4096 additions, gamma = 4096 u / (1 - 4096 u) < 2^-41 (1 + 2^-40), and UP (1 - u)(1 - gamma) > 1, so fl(s UP) ≥ the true sum. The hypothesis n ≤ 4096 is checked nowhere (S6). |
| R11 | `enclosure.py:21`, `:108`; `sensitivity.py:25`, `:196`; `slopes.py:95` | `_PARALLEL = 2^-26`, the factor 1.01, END_BOX = 1.0625, 3.01 gamma, the kink probe 2^-30 | gap | Each a constant without a derivation on its line inside machinery A5.24 and A5.25 call proven. A full audit of `sensitivity.py` and `enclosure.py` (A5.23 to A5.25) is left to its own Opus sprint (section 4). |

## 2. The operators the sweep builds

Each is a named function, used everywhere its operation occurs once it exists, landed in the lowest tier that needs
it by a logged re-opening, with a failing test first. Each returns a proven enclosure, or an `Estimate` that says why.

### 2.0 `Estimate` (Tier 0, re-opened; with wip/rigor-tier0)

`class Estimate(Quantity)`: a Quantity whose range is estimated, with `basis` (text naming the method and the
assumption id, as "Richardson's table to its second column, A5.6") and `trusted` (False once a trust check fails).
Arithmetic with a Quantity or an Estimate gives an Estimate whose basis joins both; `widened_by(estimate)` gives an
Estimate; `repr` ends "(estimate: <basis>)". Rule 1 needs it before any estimate can leave a function labelled.

### 2.1 `derivative`, `partial`, `gradient`, `divergence`, `curl`, `laplacian`, `hessian` (Tier 5)

- `derivative(f, x: Quantity) -> Quantity`: df/dx over x's whole range; the scalar case of `partial`.
- `partial(f, x: Vector, axis) -> Quantity | Vector`, `gradient(f, x) -> Vector`, `divergence(F, x) -> Quantity`,
  `curl(F, x)`, as now; `laplacian(f, x) = divergence(gradient(f, .), x)`; `hessian(f, x)` by nested seeds, and
  `slopes.hessian` built on it.
- Theorem (to be proven in full in the sprint and the book): for f composed of the dual algebra's operations, each
  with its derivative rule and Tier 0's outward-rounded arithmetic, the slope's range holds f'(xi) for every xi in x's
  range. Proof by induction on the expression: each rule maps enclosures of (u, u') to an enclosure of the result
  and its derivative (inclusion isotonicity of interval arithmetic, Moore 1966, ch. 3).
- Refusals: a function with no derivative on the range (abs at 0, sqrt at 0, a branch inside the range); a slope
  that escaped the algebra (C1).

### 2.2 `integral(f, a: Quantity, b: Quantity, panels: int) -> Quantity` (Tier 5, unless the inventory finds a lower need)

Composite midpoint rule with its proven remainder: on a panel of width w about m,
integral = w f(m) + (w^3 / 24) f''(xi), xi in the panel (Taylor's theorem with f'' continuous). The result is
sum of w f(m_i) + sum of (w^3 / 24) f''([panel_i]), every term an interval, f'' from nested duals (2.1). Vector
integrands componentwise. First users: the work round A5.19's loop, a pull's work along a path.

### 2.3 `series(first, ratio, bound, stop) -> Quantity` (Tier 1, re-opened; with wip/rigor-tier1 and wip/rigor-functions)

first: the first term; ratio(k): t_(k+1) / t_k as a Quantity or an exact float; bound: a proven q < 1 with
|ratio(k)| ≤ q for every k from the stop on; stop(k, t): when to stop summing. Returns the partial sum widened by
|t_K| / (1 - q), the geometric tail. An alternating variant takes Leibniz's bound |t_K|. First users: Tier 1's
sin and cos (A1.8, A1.9), `oblate.asin`, the elementary functions wip/rigor-functions adds.

### 2.4 `root(f, low: Quantity, high: Quantity, width: Quantity) -> Quantity` (Tier 5; Kepler's equation, unless the inventory finds a lower need)

A sign change proven on the ranges, f(low).upper < 0 < f(high).lower or the reverse, proves a root between them for
a continuous f (intermediate value theorem); bisection keeps the proof at each halving until the bracket is under
`width`; the result is the bracket. With `derivative` (2.1), an interval Newton step N(X) = m - f(m) / f'(X) with
N(X) inside X proves the root unique there (Moore 1966, ch. 7). Refused: no sign change proven at the ends. First
users: the eccentric anomaly of the closed-form ellipse A5.6 is checked against, `tools/turn_radius.py`.

### 2.5 `ode_step(method, law, state, h) -> (state, StepError)` (Tier 0 for constant acceleration; Tier 5 for a pull that depends on place)

StepError is an enclosure of exact minus computed, proven: under a constant acceleration, I2's; under a pull a(x),
from an a priori box B that holds x(s) for s in [t, t + h] (Lohner 1987; Nedialkov, Jackson and Corliss 1999), the
local errors derived in S7. Where the box cannot be verified (a body reaches a mass, the pull has no slope), the
step's error is an `Estimate` with its basis. Richardson's table stays beside it, an `Estimate`, for comparison.
The World's global range is the local errors carried by the existing Lohner enclosure (A5.25) as fresh
deviations. RK4 in Tiers 6 and 10 gets its own local bound when those tiers are swept.

## 3. The fix sprints, in order

Each sprint is one change for a Haiku worker, 5 to 10 minutes, failing test first, reviewed by Opus with the proof
read line by line. Sprints S1 and S4 wait for wip/rigor-tier0 to merge; S2, S3, S5, S6, S11 to S13 can start now.

S1. A dual passes through Tier 0's functions by its own rule (A5.18; Tier 0 and Tier 5 re-opened).
- Change: each Tier 0 function of one quantity (`sqrt` now, each new one as it lands) begins
  `through = getattr(x, "_through", None)` and returns `through(name)` where present; `Dual._through("sqrt")` applies
  d sqrt(u) = du / (2 sqrt u). Tier 0 names no later tier.
- Failing test first: `gradient(lambda p: q.sqrt(p.dot(p)), (3, 4) m)` holds (0.6, 0.8); today it reads (0, 0).
- Proof: the chain rule, (g o u)' = g'(u) u'; the slope's range is g'([u]) times [u'], an enclosure by inclusion
  isotonicity.
- Review checks: no import of Tier 5 in Tier 0; every function wip/rigor-functions adds has its `_through` rule.

S2. A constant verdict is checked (A5.18).
- Change: where `partial` finds a value that is no dual of its seed, it evaluates f once more at the place with the
  seeded component moved by one ulp and widened by one ulp; a changed middle or a wider range raises
  `IndeterminateError` naming A5.18 ("the slope left the dual algebra").
- Failing test first: `gradient(lambda p: Quantity(p[0].value ** 3, m^3), (3, 4) m)` raises; today (0, 0).
- Proof: if f's code never reads the seeded component, its value and range at the moved place equal those at x
  exactly (the same operations on the same numbers); a difference shows the component reached the result outside
  the dual algebra. The check refuses; it never supplies a slope.
- Review checks: no false refusal on a field that ignores an axis (test one); the cost, one evaluation per constant.

S3. A branch inside the range is refused (A5.18).
- Change: a comparison with a dual whose base's range holds the comparand at an end or inside raises
  `IndeterminateError` naming A5.18; A5.18's text states the rule (a field's code stays in the dual algebra and
  branches on no value inside the range).
- Failing test first: `gradient(lambda p: p[0] if p[0] >= 0 * METRE else -p[0], (0) m)` raises; today 1.
- Proof: a function defined by cases has a derivative at a point where the cases meet only if both one-sided
  derivatives agree; the dual sees one branch, so a range touching the switch gives no proof.
- Review checks: reads of `.value` stay outside this check and are S2's.

S4. The World's estimated ranges are `Estimate`s (A5.6; needs 2.0).
- Change: `_declared`'s errors become `Estimate`s with basis "Richardson's table to its second column, A5.6", and
  `trusted` False from `estimate_left` on.
- Failing test first: after one step of the 10 m circle under fixed_masses, `isinstance(body.x[0], Estimate)` and
  "A5.6" in its basis; under uniform_field it stays a Quantity.
- Proof: none needed beyond the label; the review checks that no proven range is marked an estimate and no estimated
  range escapes unmarked (energy, readings).

S5. The rounding floor of the trust check, derived (A5.6).
- Change: the shadows keep their radii (`_substeps` stores them); the remainder is skipped when it is under
  sum_k |c_k| radius_k, c_k the table's weights on the four runs (`_remainder_share`), and ROUNDING_SHARE goes.
- Failing test first: the forward-Euler circle translated by D sets `estimate_left` at the same step as at the
  origin; pick D with 2^-40 D above the remainder at that step and ulp(D) times the step count below it, and show the
  test fails today.
- Proof: T2 - T3 is a fixed linear combination of a, b, c, d with weights c_k; each run's computed value lies within
  its radius of its exact-arithmetic value, so rounding moves T2 - T3 by at most sum |c_k| radius_k.
- Review checks: the weights, worked for each method's (p, q, r); translation invariance.

S6. The 4096-term hypothesis of UP enforced (A5.25).
- Change: `sizes` and every sum made safe by UP raise naming A5.25 past 4096 terms.
- Failing test first: a sum of 4097 terms through the guarded function raises.
- Proof: R10's, written on the line.

S7. Explicit Euler's local error proven (A5.6 re-opened; derivation only, in `docs/tier_notes/tier5.md`).
- Exact: x(t + h) = x + h v + integral over [t, t + h] of (t + h - s) a(x(s)) ds; the weight is nonnegative with
  integral h^2 / 2, so the integral lies in (h^2 / 2) hull a(B) componentwise. Euler's x' = x + h v misses that term:
  x error in (h^2 / 2) a(B). Velocity: v(t + h) = v + integral of a(x(s)) ds, in v + h a(B); Euler's v + h a(x)
  misses h (a(B) - a(x)).
- Symplectic Euler: x' = x + h v + h^2 a(x), so the x error lies in (h^2 / 2) a(B) - h^2 a(x); v as forward Euler's.
- Velocity Verlet: x error = integral of (t + h - s)(a(x(s)) - a(x)) ds, and a(x(s)) - a(x) lies in
  (s - t) J(B) V componentwise, V a box holding v on the step, so the x error lies in (h^3 / 6) J(B) V. Velocity:
  the trapezoid's error on g(s) = a(x(s)) is -(h^3 / 12) g''(xi), g'' = H(B)[V, V] + J(B) A, A = a(B), and a(x') uses
  Verlet's x' for x(t + h), adding (h / 2) J(B) (x error).
- Review checks: every step of these, the hulls componentwise, the sign conventions.

S8. The a priori box (A5.6).
- Change: `a_priori_box(law, x, v, h)`: B0 = x + [0, h] (v + [0, h] A0), A0 = a(x widened by 2 h |v|), accept when
  a(B0) lies inside A0, else widen A0 twice and refuse (estimate) after three tries.
- Failing test first: on the 10 m circle the true arc over one step lies inside the box (closed form at 64 points).
- Proof: Picard's operator maps the set of paths with values in B0 and accelerations in A0 into itself when
  a(B0) lies in A0; Schauder's fixed point gives the solution inside (Lohner 1987, section 3).

S9. The local errors of S7 computed over the box (A5.6).
- Change: `local_error(method, law, x, v, h, box) -> (Vector, Vector)` from S7's formulas, J and H from 2.1.
- Failing test first: on the circle, exact minus computed after one step (closed form, 50 digits) lies in the
  returned ranges, for each method.

S10. The World's truncation proven (A5.6 re-opened; A5.32 then flags only).
- Change: the local errors enter the Lohner enclosure as fresh deviations (`sensitivity`, A5.25); Richardson's table
  stays as an `Estimate` beside them; where S8 refuses the step is an `Estimate`.
- Failing test first: the forward-Euler circle at step 402 holds the truth (today it misses by 1.6 m on y).
- Review checks: the run time per step; REMAINDER_SHARE's role (I4) reduced to a comparison.

S11. asin's two literals derived (A5.46).
- Proof for the line: the float ratio r_k = rho_k (1 + delta_k), |delta_k| ≤ u; term k carries k such factors, so
  its relative deviation is under k u (1 + k u). With |t_1| = |s|^3 / 6 and t_(k+1) ≤ s^2 t_k, the sum of k |t_k| is
  at most |t_1| / (1 - s^2)^2 ≤ (|s| / 24)(16 / 9) = 0.074 |s|, so the deviation is under 0.075 u |s|, below
  ulp(|asin s|) ≥ 2^-53 |s| by a factor of 13. The stop 1e-18 needs none: the tail bound covers any stop.
- Failing test first: none fails today (R3 holds); the test pins the range at s = 0.5 against a 60-digit sum, and
  the review checks the comment.

S12. The one-point-mass hypothesis checked (A5.32).
- Change: `unproven_orbit` checks J_ii against (G M / r^3)(3 r_hat r_hat - I) built from the read r and G M, within
  the slopes' radii and a stated rounding bound; a mismatch returns "body i: not one point mass".
- Failing test first: two sources at (±1, 0) m, a body at (0, 0.5) m: a reason string; today None.
- Proof: for one point mass, J = (G M / r^3)(3 r_hat r_hat - I) exactly; a block outside its range is no such field.

S13. The whole-steps tolerance derived (A5.29).
- Change: `abs(count * h - duration) <= 4 * count * ulp(h) + ulp(duration)` with its derivation on the line
  (each of h and duration within half an ulp of its decimal; count h rounded once).
- Failing test first: a duration of count h plus 1e-10 of itself, for count 10^3, is refused; today accepted.

S14. `TRUNCATION = 8` sourced or replaced (A5.46).
- Change: the J2^2 term of the nodal rate from Brouwer (1959) or Kozai (1959), cited with page and equation, as the
  model error; the factor 8 goes unless the source gives it.
- Review checks: the source's equation transcribed; the comparison with the measured node of a real satellite.

S15. `tools/turn_radius.py` without libm's measured accuracy (A5.32; after wip/rigor-functions).
- Change: every `math.cos`, `sin`, `acos`, `acosh`, `tanh`, `cosh`, `sinh` replaced by the engine's proven
  enclosures; LIBM goes; the proof rerun and RUN_RECORD updated.
- Review checks: the least box bound still clears 0.7591.

Fifteen sprints. S7 is derivation only, for an Opus proof review before S8 to S10 build on it.

## 4. Left for the owner and the coordinator

- An Opus audit of `sensitivity.py`, `enclosure.py` and `slopes.py` (A5.23 to A5.25, claimed proven), whose
  constants (R11) and Lohner machinery this audit did not read line by line.
- A5.32's bridge (I6a): with S10 the truncation is proven and the turn check becomes a flag for the a priori box's
  failure; the assumption may then be retired.
- RK4 (Tiers 6 and 10) and every integrator past Tier 5: the ODE-step operator's sweep, tier by tier.
