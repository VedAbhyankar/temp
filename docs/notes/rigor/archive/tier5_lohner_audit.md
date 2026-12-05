# Tier 5's Lohner machinery, audited (rigour sweep, stage "calculus and analysis")

Written 2026-10-13 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 1), as the Opus sprint section 4
of `docs/notes/rigor/tier5_calculus_audit.md` names. The audit reads `main` at 57fba9e0: `physics/gravitation/
sensitivity.py`, `enclosure.py` and `slopes.py`, under A5.23 to A5.25, with R10 and R11 of the calculus audit. No
engine code changes here. The dual numbers themselves (`calculus.py`, A5.18) are that audit's C1 to C7; findings that
reach them are named and handed to its sprints.

Verdicts as in the calculus audit: holds (a proven bound, or a labelled estimate, its tolerances derived on their
lines); defect (a claim that fails, with a run or a derivation that shows it, or a rule of the sweep broken); gap (a
claim that may hold, whose proof or check is missing). Scratch runs: Python 3 from the worktree, exact arithmetic by
`fractions.Fraction`, the 50-digit runs by the `decimal` integrator `verlet_in_decimals` of
`tests/test_tier5_world_error.py`; each figure is the run's own output.

## 0. What the machinery is, and how it stands to Lohner

The World makes one nominal run from the middles of its inputs and carries the distance to the true inputs' run in
four parts: first-order columns u_i (A5.23), second-order columns w_ij (A5.24), a third-order remainder bounded over a
box (A5.24), and the rounding (A5.25). The map carried is the integrator's own step, an explicit map of the state, and
the World claims the distance between two runs of that map. Lohner's first stage, the a priori enclosure of the flow
over a step (Lohner 1987, section 3), has no counterpart here, since no truncation of a flow is claimed; it returns
with the calculus audit's S8 to S10.

What A5.25 takes from Lohner is his second stage, the control of wrapping: the deviation set is a parallelepiped
C [-w, w] whose matrix C is replaced after each step by an orthogonal Q from the image J C (Lohner 1987, section 4,
the QR method; Nedialkov, Jackson and Corliss 1999, the comparison of the parallelepiped and QR methods, as a review of
the same). The code departs from Lohner's form in two places, both sound (F3, F4):

- Q^-1 is not enclosed by an interval inverse. The float Q from Gram-Schmidt run twice is checked near orthonormal,
  E = Q^T Q - I bounded in the row-sum norm, and Q^-1 = (I + E)^-1 Q^T with ||(I + E)^-1 - I|| <= ||E|| / (1 - ||E||)
  (the Neumann series), the norm the row-sum norm, which E's symmetry makes the column-sum norm as well.
- After a block of steps the young columns are frozen, each times its width, and carried exactly from then on, a
  generator matrix in [-1, 1] per column: a zonotope in the manner of Kühn (1998, "Rigorously computed orbits of
  dynamical systems without the wrapping effect", Computing 61, 47-67), whom the code does not cite.

## 1. Findings

### 1.1 The claims tested end to end

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| L1 | `slopes.py:76-83`, `calculus.py:107`, `:114`; `assumptions.py:372-381` | A5.24: "The bound is proven where the pull has a slope at every place of the box. Where it has none, at a body's centre or a kink of the metric, the remainder is estimated" | defect, the most severe | The 10 m circle about 1e12 kg (`circling()` of the tests) with the start's x = 10 +- 0.5 m and its speed +- 5 %: every one of 200 steps is counted estimated (`sensitivity.estimated` 200), though 1/r^2 has a slope at every place of [9.5, 10.5] m. The refusal `_along` catches is the dual's quotient rule (`calculus.py:107`, `:114`), dividing by `below * below`: "the divisor Quantity(1000000000000.0, m^12, radius=1182874588384.9746) may be zero within its error range". In midpoint-radius arithmetic (m +- r)^2 = m^2 +- (2 m r + r^2), whose lower end is negative once r > (sqrt 2 - 1) m = 0.414 m, while (m +- r) itself excludes zero for every r < m. At x +- 0.05 m none of 5 steps is estimated. The estimates still held: 32 runs in 50 digits (the 8 corners of x, speed and G, and 24 interior points) lie inside the declared bound at every step, the nearest at 0.9994 of it; what fails is the claim of proof, over boxes a few per cent of the distance wide. |
| L2 | `sensitivity.py:141-147`, `enclosure.py:150-175` | A5.23 to A5.25: the declared F + Q + \|C\| w holds the true inputs' run | holds on every run tried | The calculus audit's corner test passes; on the three wide worlds above (x +- 0.5 m, x +- 1.0 m with speed +- 10 %, and an ellipse at 0.45 of the circular speed with x +- 0.05 m over 300 steps of 400 a period) no sampled run leaves the bound, the nearest at 0.9994, 0.9989 and 1.0000 of it (a corner of a nearly linear map meets the first-order bound). Sampling proves nothing; the line-by-line findings below carry the proof. |

### 1.2 `enclosure.py` (A5.25)

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| L3 | `enclosure.py:150-175` | `advance`: w' = \|Q^-1 D J C\| w + \|Q^-1 D\| fresh, C' = D^-1 Q, the image set inside C' [-w', w'] | holds | For y in D J C [-w, w] + D [-fresh, fresh]: \|q_i . y\| <= sum_j \|q_i . D c_j\| w_j + \|q_i\| . D fresh, each float dot q_i . D c_j within gamma_m \|q_i\| . \|D c_j\| of the exact one (Higham 2002, section 3.1), so `_seen` bounds \|Q^T y\|_i; Q^-1 y = Q^T y + ((I + E)^-1 - I) Q^T y adds at most strayed / (1 - strayed) max seen (`:170`). C' = D^-1 Q is exact: the scales are powers of two (`scales_for`). Exact check: 60 random advances (m = 2 to 4, columns over six decades, half with two columns parallel to 2^-40, scales over ten decades), every vertex of the image solved in `Fraction`s against the float Q: none outside, the nearest at 0.9999999999982 of its width. |
| L4 | `enclosure.py:177-188` | `_freeze`: C [-w, w] inside sum_j fl(c_j w_j) [-1, 1] + [-rounding, rounding] | holds, away from underflow (L7) | \|fl(c w) - c w\| <= u \|fl(c w)\| / (1 - u), and 2 u fl(sizes(...)) bounds the sum of these. Exact check: 40 random freezes, every corner of the young box inside the frozen set plus the rounding box. |
| L5 | `enclosure.py:102-108` | `_strayed` bounds \|\|Q^T Q - I\|\|, the largest row sum | holds; gap (rule 8) on the factor 1.01 | Each float q_i . q_j is within gamma_m \|q_i\| \|q_j\| of the exact one (Cauchy-Schwarz on Higham's bound), and a row has m such terms, so the rounding is under m gamma_m max_i \|q_i\|^2. The code writes 1.01 for max \|q_i\|^2; nothing checks it, and the refusal at `:166` admits a basis with \|q_i\|^2 up to 1.5. Max \|q_i\|^2 <= 1 + worst (the diagonal of E), so `(1 + worst)` in place of 1.01 is the derived factor. Exact check: 200 bases from `_orthonormal` (m = 2, 4, 6, a third with two columns parallel to 1e-12), the returned bound never below the exact norm in `Fraction`s. |
| L6 | `enclosure.py:35-40`, `:54` | gamma_n = n u / (1 - n u), and the margin 1 + 2 gamma_(n+2) makes `sizes` a bound | holds; gap (rule 8): the float gamma is not rounded up | `gamma(n)` is a float quotient: for 2614 of n = 1 to 4999 it lies below the exact n u / (1 - n u). The margin survives: fl(1 + 2 fl(gamma_(n+2))) >= 1 + (2 n + 2) u, and with the final product's rounding the factor exceeds 1 / ((1 - gamma_n)(1 - u)) for every n with (n + 2) u < 1/2. The line says none of this. |
| L7 | `enclosure.py:43-55`, `:70-72`, `:182-183` | `sizes` "an upper bound in floats"; `_weighed` "times its scale, a power of two, so exactly"; `_freeze`'s rounding | defect (minor): underflow is outside every proof and checked nowhere | `sizes([[1e-300]], [1e-300])` returns `[0.0]`, the exact sum 1e-600. Higham's model fl(x op y) = (x op y)(1 + delta) holds only without underflow; a product carries an absolute error up to 2^-1075 besides (Higham 2002, section 2.1). A column entry times a scale of 2^-997 can fall subnormal, and then D^-1 (D c) is not c. The magnitudes are far below any figure the World shows; the claim "proven" is what fails. |
| L8 | `enclosure.py:58-67` | `scales_for`: a power of two near 1 / reach | defect (minor) | `scales_for([1e-310, 1e-310])` raises `OverflowError (34, 'Result too large')`: 2.0 ** 1030 has no float. A refusal with no assumption id, from a case the docstring does not exclude. |
| L9 | `enclosure.py:160`, `:166-167` | the refusal when Q strays: "A5.25: Q's inverse is bounded only while Q is near orthonormal" | defect (minor) | `self.frozen = image[m:]` runs before the check, so a refused advance leaves the frozen columns moved and the young ones not: an enclosure of no set. The message names no assumption id (the comment on the line does). |
| L10 | `enclosure.py:19-21`; `sensitivity.py:24-25`; `enclosure.py:58` (spread 2^-60) | BLOCK = 8, DOUBLING = 64, `_PARALLEL` = 2^-26, SEED_SHARE = 2^-40, END_BOX = 1.0625, the spread 2^-60 (R11 in part) | holds for soundness; gap (rule 8) on the lines | None of these enters a proof. Any invertible Q serves `advance` (L3), so `_PARALLEL` and the axis fallback choose tightness only; BLOCK and DOUBLING choose when columns freeze (L4 holds for any); a number not seeded rides in the enclosure (A5.25) whatever SEED_SHARE is; END_BOX widens a stored box that is reused only where it contains the next box (`sensitivity.py:231`), which is sound for any factor at least 1; any positive spread keeps the scales powers of two. The line of each should read "tightness only; the bound holds for any value". |

### 1.3 `sensitivity.py` (A5.23 to A5.25)

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| L11 | `sensitivity.py:241-267`, `:304-334`, `:451-478` | the kick's remainder: \|c h\| (E + X + P) + \|c\| r_h (...) bounds what the columns leave out | holds, its proof written nowhere on the lines | Write delta = F + Z, F = sum e_i u_i the first order, Z the second order and the rest. Per component r, a_r(x + F + Z) - a_r(x) = [a_r(x + F) - a_r(x)] + A_r(xi) Z, xi on the segment, inside the box (`:255`: reach plus rho). The second bracket: A_r(xi) = A_r + (A_r(xi) - A_r), its spread `loose` or, by the mean value theorem on each entry, sum_k H[k][c][r] reach_k plus `offset` (`:451-465`); X takes the smaller of two bounds, which is a bound. The first: A F + 1/2 D^2 a_r(xi')[F, F] = A F + sum_(i <= j) share e_i e_j (curvature middle +- radius), the middles carried in w_ij, the radii E. The slopes at the exact nominal place differ from the middles A by at most dA, hence P = dA F (and dB r for the parameters). Each range is a dual over the box (C2 of the calculus audit: a dual's slope encloses f' over its input's whole range), so the bound rests on C1: a law that leaves the dual algebra gives slope 0 silently through `_parts` (`slopes.py:65`). The laws of Tier 5 call `potential.sqrt`, which stays in the algebra; nothing checks it. |
| L12 | `sensitivity.py:196` | `self.gamma = 3.01 * gamma(nd + 4)`: "three shears, each a sum of nd + 4 terms" (R11) | holds; gap (rule 8): the derivation is not on the line | A kick's entry w + sum_c fl(c h A_rc) x_c + p rounds each product term at most nd + 3 times (fl(c h A), the product, nd - 1 additions, + w, + p) and p at most 5 times, both under nd + 4 for nd >= 1. A drift's x + c h w + p rounds each term at most 3 times. So each shear's fresh rounding is under gamma_(nd+4) times the sizes it adds, and the sizes are carried by the same shears (`_carry_velocities`, `drift`: s' = s + \|c h\| \|A\| s and s' = s + \|c h\| s), so after k shears the rounding is under k gamma_(nd+4) s, k <= 3 (velocity Verlet). The 0.01 covers the float gamma (L6) and the rounding's own rounding. |
| L13 | `sensitivity.py:314-334`, `:216`, `:254`, `:398` | sums of nonnegative floats made bounds by UP: "a float sum of at most 4096 nonnegative terms" | defect (rule 6), extends R10 | Besides the hypothesis being checked nowhere (R10, the calculus audit's S6), E and Qa are plain sums over every pair of inputs (`:314`, `:324`) and P over every input, carried into q with the UP of `_carry_velocities` as their only margin. With n inputs there are n (n + 1) / 2 pairs: a 3D World of 15 bodies with every start, mass and G seeded has 107 inputs and 5778 pairs. UP's margin 2^-40 covers about 8000 roundings (8192 u = 2^-40), so the bound fails past about 127 inputs, 21 bodies in 3D, and R10's stated 4096 past 90. `sizes` needs no such hypothesis: it carries gamma_(n+2). |
| L14 | `sensitivity.py:221-237` | the end's pull reused at the next start | holds | Reuse needs the same law, the same stored places, the same inputs and parameters (the key), and the new box inside the stored one (`:231`). The stored point slopes were taken over rho, the end's rounding, which holds the zero box at the start; the directions are the first-order place columns, the same before and after `finish`. Sound for any END_BOX >= 1 (L10). |
| L15 | `slopes.py:76-102`; `sensitivity.py:392` | where no slope is proven, the estimate: the slopes at the places, or 2^-30 either side, radius \|m\| + r | holds as an estimate, labelled by a count; defect (rule 1) as the calculus audit's I1 | `Sensitivity.estimated` counts the steps; the figures `declared()` returns carry no mark, so a caller of the World's ranges sees an enclosure. L1 makes this the common case for wide ranges. Hands to the calculus audit's S4 (`Estimate`). |
| L16 | `sensitivity.py:44-63`; `enclosure.py:24-32` | "Lists of floats: the numbers mix dimensions (A1.4)" | holds (stated exception) | Bare floats cross every function boundary of the three modules, under a comment on each list's dimensions; every SI magnitude is in a fixed order (places, then velocities, body by body). The `Quantity` boundary is `_flat` and `significant`, where the radii enter. Dimension check: E and X are in m/s^2 per unit e; reach in metres or m/s; H in 1/s^2 per metre, read with metre shifts (`slopes.py:202`). |

## 2. The fix sprints, in order

Each sprint is one change for a Haiku worker, 5 to 10 minutes, failing test first, reviewed by Opus with the proof
read line by line. Numbered L1 to L8 to sit beside the calculus audit's S1 to S15.

L1s. The quotient rule divides by b once at a time (A5.18, A5.24; `calculus.py`; after the calculus audit's S1 to S3,
which touch the same file).
- Change: in `Dual.__truediv__` (same tag) the slope is `(self.slope - (self.base / below) * other.slope) / below`;
  in `__rtruediv__`, `-((other / below) * self.slope) / below`. No `below * below`.
- Failing test first: `slopes.slopes(fixed_masses([(1e12 kg, origin)]), ..., places (10, 0) m, box (0.5, 0.5) m)`
  and `slopes.hessian` over the same box return `estimated` False; today True.
- Proof: (a / b)' = (a' - (a / b) b') / b, algebraically the quotient rule. Interval evaluation of it encloses the
  derivative's range over the box (inclusion isotonicity, Moore 1966, ch. 3) and needs only b's range to exclude 0;
  b b in midpoint-radius form excludes 0 only while r < 0.414 m (L1).
- Review checks: no proven range is narrower than before at a point (compare the radii at box 0); the World's
  `estimated` stays 0 on the wide circle of L1.

L2s. `sizes`, `_freeze` and `_weighed` carry underflow (A5.25).
- Change: `sizes` adds n 2^-1074 to each entry (one absolute error per product, Higham 2002, section 2.1);
  `_freeze`'s rounding adds the same per column; `_weighed` raises `ArithmeticError` naming A5.25 where a product is
  subnormal and nonzero.
- Failing test first: `sizes([[1e-300]], [1e-300])[0] > 0`; today 0.0.
- Proof: fl(x y) = x y (1 + delta) + eta, \|delta\| <= u, \|eta\| <= 2^-1075, delta eta = 0; summed over n terms the
  absolute parts are under n 2^-1075, and the doubled figure covers their own rounding into the sum.

L3s. `scales_for` keeps every scale and its inverse a normal float (A5.25).
- Change: the exponent clamped to [-1000, 1000].
- Failing test first: `scales_for([1e-310, 1e-310])` returns scales whose inverses are finite; today `OverflowError`.
- Proof: any power of two serves L3 (D need only be exact and invertible); the clamp keeps it exact both ways.

L4s. A refused advance leaves the enclosure as it was (A5.25).
- Change: `self.frozen = image[m:]` after the refusal at `:166`; the message begins "A5.25:".
- Failing test first: with `_strayed` patched to return 0.6, `advance` raises and `frozen` is unchanged.

L5s. `_strayed`'s factor derived (A5.25).
- Change: `1.01` replaced by `(1.0 + worst)`, the derivation of L5 on the line.
- Failing test first: a basis of two columns of length sqrt 1.4, orthogonal: the returned bound holds the exact
  \|\|Q^T Q - I\|\| plus m gamma_m 1.4 (today it allows only 1.01).
- Review checks: the exact `Fraction` check of L5 kept as the test.

L6s. The 4096-term hypothesis over pairs (A5.25; with the calculus audit's S6, after it).
- Change: E, Qa and P (`sensitivity.py:314`, `:315`, `:324`) are made bounds by `sizes`-style margins
  gamma_(n+2) on their own sums, so UP covers only the few terms of each line; S6's guard then holds.
- Failing test first: `_kick_remainder` on 91 inputs (4186 pairs) of equal terms: the result is at least the exact
  sum in `Fraction`s times (1 + 2^-40); today the margin is not carried.
- Proof: R10's for the short sums; Higham's gamma_n for the long ones, as `sizes`.

L7s. The derivations on the lines (A5.24, A5.25; comments only, R11 closed).
- Change: L6's margin argument at `enclosure.py:54`; L12's count at `sensitivity.py:196`; L10's "tightness only;
  the bound holds for any value" at each of BLOCK, DOUBLING, `_PARALLEL`, SEED_SHARE, END_BOX and the spread 2^-60;
  A5.25's text cites Lohner (1987, section 4) and Kühn (1998) for the frozen zonotope; `sensitivity.py` cites the
  remainder's split of L11.
- Test: none fails today; the review reads each derivation against this audit.

L8s. The enclosure's proof tested in exact arithmetic (A5.25).
- Change: `tests/test_tier5_world_error.py` gains
  `test_the_turned_box_holds_every_vertex_of_the_image_in_exact_arithmetic` and
  `test_a_frozen_block_holds_every_corner_of_the_young_box`, the `Fraction` checks of L3 and L4 with a fixed seed.
- These pass today; A5.25 is tested only end to end until they land.

### How they fit with the calculus audit's S4 to S10

- L1s lands after S1 to S3 (the same `Dual` class) and before S8 and S9: the a priori box of S8 and the Jacobian and
  Hessian over it in S9 are dual evaluations over boxes wider than the step's reach, where the quotient rule's b b
  refuses first.
- L15 is closed by S4: once `Estimate` exists, `declared()` returns `Estimate`s on any step `estimated` counts.
- L6s follows S6, which adds the guard; L6s removes the long sums from under it.
- S10 feeds the local truncation errors into `advance` as fresh deviations, far larger than the rounding the
  enclosure carries today: L2s to L5s should be in before it, so the box it widens is proven in every branch.
- L7s and L8s are independent and can run at once with any of these.

## 3. Left for the owner and the coordinator

- The section numbers cited by topic are to be read from the papers when L7s writes the citations: Lohner (1987,
  in Kaucher, Kulisch and Ullrich, eds., Computer Arithmetic, Teubner, pp. 255-286), sections 3 and 4 as given here,
  and the section of Nedialkov, Jackson and Corliss (1999, Applied Mathematics and Computation 105, 21-68) that compares
  the parallelepiped and QR methods.
- L1's threshold is a property of midpoint-radius arithmetic (Tier 0's Quantity): every product of a range with
  itself has it. The sweep of Tier 0 (wip/rigor-tier0) may prefer a square that knows its operands are one number,
  [min, max] of x^2 over the range, which removes the dependency at its source.
