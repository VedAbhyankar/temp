# Tier 1's mathematics: the rigour audit

Written 2026-10-13 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 1), the step above the real
line. It audits `engine/tier1_vectors/` on `main` at 30788ca4: `vector.py`, `metric.py`, `curvilinear.py`,
`handedness.py`, `helix.py`, `closed_form.py`, `particle.py` and `assumptions.py`. The elementary functions
(`angles.py`, sin, cos, atan2, acos) belong to `wip/rigor-functions`, and `Quantity` itself to `wip/rigor-tier0`; this
audit cites them where a vector operation leans on them and proposes no change to them.

Line numbers are those of `main` at 30788ca4. Every counterexample below was run in a scratch session against exact
`fractions.Fraction` arithmetic: corner points and random rational points of each input box were evaluated exactly
and compared with the computed range's `lower` and `upper`.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Three further questions were put to each operation: whether one range enters twice and so widens
the result (the dependency problem, the wrapping effect of interval arithmetic: Moore, Kearfott and Cloud,
*Introduction to Interval Analysis*, SIAM 2009, section 4.1); whether its refusals raise with an assumption id on the
line of the check; and whether it is written in vector notation.

The soundness run took 2000 random boxes in three axes, components spread over sixteen decades with radii from
1e-20 to 1, and 22 exact points in each box. The dot product, the flat and the solid cross product, the Euclidean
length (checked through its square), the Manhattan length and the Chebyshev length each held at every point: 0
failures in 44 000 checks for each operation.

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the
theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | vector.py:33-43 | a vector is one or more quantities of one dimension (A1.4) | holds | each component checked to be a `Quantity` and of the first one's dimension |
| H2 | vector.py:94-107 | v + w, v − w and −v, axis by axis (A1.1) | holds | each component is Quantity's proven sum; `v - v` is exactly zero through A0.20's identity |
| H3 | vector.py:109-118 | s v for a number or a quantity s (A1.1) | holds | each component is Quantity's proven product; a vector as s is refused (A1.6) |
| H4 | vector.py:120-139 | a · b = Σ a_i b_i | holds | 0 failures in the soundness run; each a_i, b_i enters once |
| H5 | vector.py:160-165 | a × b, flat and in space | holds | 0 failures in the soundness run; each component's inputs are distinct ranges |
| H6 | metric.py:19-36 | `largest` encloses the largest of several ranges | holds | a decided candidate is returned whole; the undecided case gives [max of lowers, max of uppers], which holds the true largest, its radius rounded up by `_up` |
| H7 | curvilinear.py:229-255 | T = v/\|v\|, dv/dt = a · T, v²/ρ = \|v × a\|/\|v\|, κ = \|v × a\|/\|v\|³ | holds | each formula follows from v × a = \|v\| (a − (a·T)T) × T, section 4.2 |
| H8 | curvilinear.py:264-283 | ṙ, θ̇, r̈, θ̈ and a_r, a_θ about a pole | holds | derived in section 4.3; the ranges are sound and wide (G1) |
| H9 | curvilinear.py:292-316 | central differences widened by M₃h²/6 and M₄h²/12 per axis (A1.24) | holds | Taylor with Lagrange's remainder, section 4.1; \|x_i'''\| ≤ \|r'''\| makes a bound on the vector a bound on each axis |
| H10 | curvilinear.py:124-130 | the circle's jerk and snap bounds | holds for R > 0 | jerk = −3Rαω ê_r − Rω³ ê_θ, snap = (Rω⁴ − 3Rα²) ê_r − 6Rαω² ê_θ; the triangle inequality gives R(ω³ + 3ω\|α\|) and R(ω⁴ + 6ω²\|α\| + 3α²) |
| H11 | particle.py:81-92 | forward Euler widened by ½\|a_i\|dt² per axis (A1.7) | holds | with a held over the step, x(t + dt) = x + v dt + ½ a dt² exactly, so the widening is the whole truncation |
| H12 | handedness.py:37-60 | the triple product's sign is the frame's handedness (A1.27) | holds | a proven sign or a refusal where the range holds zero |
| D1 | vector.py:175-177 | \|v\| = √(Σ v_i²) with a tight range | defect | `c * c` multiplies one range by itself as two independent ranges: for c = 2 ± 1 m the square comes out [−1.00, 9.00] m² against the exact [1, 9]; the length of (2 ± 1, 0) m comes out [0, 3.0000000000000018] m against the exact [1, 3]. A speed surely between 1 and 3 m/s then reads "may be zero" and `intrinsic` refuses T (curvilinear.py:236, A1.21); `polar_split` refuses at a distance surely above 1 m (curvilinear.py:274, A1.23). The lower end is low by 2r² wherever \|v_i\| ≥ r_i |
| D2 | curvilinear.py:129, 130, 173, 202 | the third and fourth derivative bounds of the circle, the cycloid and the sine road | defect | each bound multiplies by a signed length: the sine road with amplitude −0.5 m (a road mirrored about its axis, a valid path) gives the bound −6.7e-5 m/s, and `sampled_velocity` refuses with "an error bound cannot be negative"; the circle with R = −2 m fails the same way. `helix.py:60` takes `abs(radius)` and holds |
| D3 | vector.py:128-139, 154-165 | the dot and cross products keep A1.1's kinds apart and return the operands' kind | defect | `cross` in space returns `Vector(...)`: two vectors of a subclass give a plain `Vector`, against re-opening 5's rule at vector.py:97. Neither `dot` nor `cross` checks the kind: a subclass vector dotted with a plain `Vector` returned 1 m². `FourVector` overrides `dot` and is safe today; the base class enforces nothing |
| D4 | assumptions.py:18-253 | Tier 1's registry holds every Tier 1 assumption the engine cites | defect | A1.14 (tier5 calculus.py:258), A1.25, A1.26 (tier3 energy.py:51) and A1.27 (handedness.py:19-74) are cited on engine lines and registered only in `simulation/bends.py`. A1.2's text says "two or three" axes and no line checks it: `Vector(q)` with one axis and with seven axes were both accepted. A1.6's text says "A vector has no normalize", and `Metric.direction` (metric.py:70-75, from Tier 5) is the normalisation |
| D5 | listed in the evidence | every refusal raises with an assumption id on the line of its check | defect | no id on the line or in the message: vector.py:34-35, 36-38, 85-88 (A1.2), 89-92 (A1.4), 128-129, 154-155; metric.py:30-33 (A1.3 in the docstring only), 53-54, 63-64; closed_form.py:66-67 (raises `ValueError` where A1.2's `AxisCountError` belongs); particle.py:88-89; handedness.py:29-30; curvilinear.py:84-85. `Metric.direction` of a vector whose length may be zero is refused by Quantity's division under A0.11 (metric.py:75), and the message names a divisor; Tier 1 has no id for the unit vector of a range that holds zero |
| D6 | helix.py:44, 48, 53-54, 74-78 | the helix in vector notation | defect | r, v, a and j are built component by component and cast to `Vector3`; the vector forms are r = R ê(θ) + (c t) ẑ, v = Rω ê(θ + π/2) + c ẑ, a = −Rω² ê(θ), j = −Rω³ ê(θ + π/2), with ê(θ) = cos θ x̂ + sin θ ŷ. `circle` (curvilinear.py:112-122) is written this way already |
| D7 | vector.py:198-203 | `nominal()` returns a vector of exact quantities | defect | each component's range is dropped and the result carries radius 0, so a midpoint passes as an exact value across a function boundary (rule 1 of the sweep). 57 call sites in `engine/` and `simulation/`; the integrators' declared errors are added elsewhere, and each call site needs reading before a fix |
| G1 | curvilinear.py:282-283 | a_r = r̈ − r θ̇², a_θ = r θ̈ + 2 ṙ θ̇ | gap | the identities \|v\|² = ṙ² + r²θ̇² and the derivation in section 4.3 give a_r = (d · a)/r and a_θ = (d × a)/r, where each input enters once. On the circle R = 2 ± 0.001 m, θ₀ = 0.3, ω = 1.5 ± 0.001 rad/s, α = 0.2 rad/s², t = 0.7 s, the code's a_r is 0.297 m/s² wide and (d · a)/r 0.0710 wide (4.19 times); a_θ 0.128 against 0.0296 (4.34 times) |
| G2 | metric.py:70-75, curvilinear.py:240 | the unit vector v/\|v\| | gap | v enters twice. The direction of (1 ± 0.1, 0) has x-part [0.608, 1.392] against the exact 1; the tangent on the circle above has \|T\| up to 1.0116. Every component of a unit vector under all three metrics lies in [−1, 1], and the Euclidean one has an exact hull by monotonicity (section 4.4) |
| G3 | metric.py:57-63 | Manhattan and Chebyshev lengths | gap | `abs(0 ± 1)` is [−1, 1] (Quantity's `__abs__`, `wip/rigor-tier0`), so the Manhattan length of (0 ± 1, 0 ± 1) m reaches −2 m and the Chebyshev length −1 m; A1.3 says a length is nonnegative, and `magnitude` cuts its range at zero (vector.py:178-183) while these two do nothing of the kind |
| G4 | metric.py:56 | the Euclidean length through Tier 5's `root` | gap | `root(v.dot(v))` carries D1's dependency and refuses a sum of squares whose range reaches below zero, where `magnitude` returns [0, U]; Tier 5's slope-carrying numbers pass through here, so its fix needs Tier 5's dual numbers read first |
| G5 | none in Tier 1 | the angle between two vectors | gap | Tier 1 has no `angle_between`; 11d computes acos(ratio) (interference.py:214) and acos(√square) (deviation.py:43), and atan2 is written twice (11a functions.py:137, 11d functions.py:206). acos of a·b/(\|a\|\|b\|) loses every digit near 0 and π, and wrapping can carry the ratio's range past 1; atan2(\|a × b\|, a · b) is well conditioned at every angle |
| G6 | handedness.py:73 | reflect needs a unit normal (A1.27) | gap | the check is that \|n\|'s range overlaps 1: a normal of length 1.2 ± 0.3 was accepted and the mirror image of (1, 0) came out x ∈ [−3.50, −0.26] against −1. The result encloses the image for the unit normals in the box; taking n through `direction` first gives the tight image |
| G7 | closed_form.py:27 | x0 + v0 t + ½ a t² | holds, wide | t enters three times; the range is sound, and Horner's form x0 + t (v0 + ½ a t) enters it twice |
| G8 | none | matrices, linear maps, tensors | gap | section 5 |

## 3. Dimensions and bare floats

Every vector operation checks or forms its dimension: the constructor and `_match` refuse mixed dimensions (A1.4),
the products multiply dimensions through `Quantity`, the length takes `Dimension.root()`, the direction is
dimensionless, and `Path.state`, `circle`, `sine`, `cycloid`, `helix` and `closed_form` check their inputs with
`require`. No bare float leaves a Tier 1 function as a result: the floats inside `largest`, `magnitude` and the
circle's `bound` are bounds taken from `lower` and `upper`, rebuilt as quantities, and `__format__` writes text.
`nominal()` is the one result whose range is dropped (D7).

## 4. The proofs the sprints rest on

### 4.1 Central differences (A1.24, H9)

On one axis let x have a continuous fourth derivative on [t − h, t + h]. Taylor's theorem with Lagrange's remainder
gives x(t ± h) = x ± h x' + ½h² x'' ± ⅙h³ x'''(ξ±) with ξ± in the interval, so
(x(t + h) − x(t − h))/2h − x'(t) = h²/12 (x'''(ξ+) + x'''(ξ−)), at most M₃h²/6 in size. To fourth order,
x(t + h) − 2x(t) + x(t − h) = h² x'' + h⁴/24 (x''''(η+) + x''''(η−)), and the intermediate value theorem puts the
mean of the two fourth derivatives at some η, so the second difference over h² misses x'' by h²/12 x''''(η), at most
M₄h²/12. A bound M on \|r⁽ⁿ⁾\| bounds each \|x_i⁽ⁿ⁾\|, since a component is at most the Euclidean length.

### 4.2 The intrinsic split (H7)

With T = v/\|v\|, a = (a · T) T + a⊥ and a⊥ · T = 0. Then v × a = \|v\| T × a⊥, of size \|v\| \|a⊥\|, so
\|a⊥\| = \|v × a\|/\|v\|. With a⊥ = (v²/ρ) N, ρ = \|v\|²/\|a⊥\| and κ = 1/ρ = \|v × a\|/\|v\|³.

### 4.3 The polar split (H8, G1)

With d = r − pole and r = \|d\|: ṙ = d · v / r, from d(r²)/dt = 2 d · v. θ̇ = (d × v)/r², from d × v = r² θ̇ in a
plane. Differentiating ṙ r = d · v gives r̈ r + ṙ² = v · v + d · a, so r̈ = (v · v + d · a − ṙ²)/r. Differentiating
r² θ̇ = d × v gives 2 r ṙ θ̇ + r² θ̈ = v × v + d × a = d × a, so θ̈ = (d × a)/r² − 2 ṙ θ̇ / r. In the plane
v · v = ṙ² + r² θ̇² (v = ṙ r̂ + r θ̇ θ̂), hence a_r = r̈ − r θ̇² = (d · a)/r and a_θ = r θ̈ + 2 ṙ θ̇ = (d × a)/r.
Both sides enclose one real number; the intersection of two enclosures of one number is an enclosure of it.

### 4.4 The unit vector (G2)

For each of the three norms, \|u_i\| ≤ ‖u‖: for Euclid's, u_i² ≤ Σ u_j²; for Manhattan's, \|u_i\| ≤ Σ \|u_j\|;
for Chebyshev's, \|u_i\| ≤ max \|u_j\|. So every component of a unit vector lies in [−1, 1].

For Euclid's norm, write u_i = f(v_i, s) = v_i / √(v_i² + s) with s = Σ_{j≠i} v_j² ≥ 0. Then
∂f/∂v_i = s/(v_i² + s)^{3/2} ≥ 0, so f rises with v_i; and ∂f/∂s = −v_i / (2 (v_i² + s)^{3/2}), so f falls with s
where v_i > 0 and rises with s where v_i < 0. Over the box v_i ∈ [p, q], s ∈ [s₀, s₁] the least value is
f(p, s₁) when p ≥ 0 and f(p, s₀) when p < 0, and the largest is f(q, s₀) when q ≥ 0 and f(q, s₁) when q < 0. Each
corner value evaluated in Quantity arithmetic from exact inputs is an enclosure, and its `lower` (for the least) or
`upper` (for the largest) bounds the hull. Where p ≤ 0 ≤ q and s₀ = 0 the box holds the zero vector, and the
direction is refused.

### 4.5 The square of a range (D1)

For x ∈ [v − r, v + r], the triangle inequality gives \|\|x\| − \|v\|\| ≤ \|x − v\| ≤ r, so
\|x\| ∈ [max(0, \|v\| − r), \|v\| + r]; t ↦ t² rises on t ≥ 0, so x² ∈ [max(0, \|v\| − r)², (\|v\| + r)²]. With H
an enclosure of \|v\| + r and L an enclosure of \|v\| − r whose lower end is above zero, Quantity's proven product
gives (H·H).upper ≥ (\|v\| + r)² and (L·L).lower ≤ (\|v\| − r)².

Since F12b a range may be lopsided about its nominal value, and r is its larger side; the form above is then loose (x ∈ [0.5, 3] with nominal 1 has r = 2 and gives [0, 9] against [0.25, 9]). The code reads the ends l and u: t ↦ t² falls on t ≤ 0 and rises on t ≥ 0, so x² ∈ [l², u²] for l ≥ 0, [u², l²] for u ≤ 0 and [0, max(l², u²)] otherwise, the exact hull, each end squared by Quantity's product of two exact quantities (review of sprints 1 to 4, 2026-10-15).

## 5. What the later linear algebra needs (mathematics_advanced.md 2.2)

Tier 1 has vectors and two products; the theory's other linear objects are written as lists of lists or as floats in
the tiers that met them:

- `engine/tier10_analytical/linear.py`: `cholesky`, `solve`, `determinant`, `general_solve`, `inverse` over lists of
  lists of quantities;
- `engine/tier6_rotation/space.py`: `InertiaTensor` (a symmetric rank-2 tensor), `Quaternion`, and float twins
  `_floats`, `turn_floats`, `_quaternion_product` and `_rk4`, which carry bare floats;
- `engine/tier8_constraints/lohner.py` and `engine/tier5_gravitation/sensitivity.py`: Jacobians and Lohner's
  matrices;
- Tier 13b's boosts, acting on `FourVector`s.

Each piece belongs where the theory first meets it, as a logged re-opening:

1. A `Matrix` of quantities, a linear map of `Vector`s, first lives in Tier 1. Its first use is in Tier 1 itself:
   `reflect` is the map I − 2 n ⊗ n, of determinant −1, and the triple product e1 · (e2 × e3) is the determinant of
   the matrix whose columns are e1, e2, e3. Its operations: apply, written in vector notation as M v = Σ v_j m_j
   (the columns scaled and summed), compose, transpose, identity, determinant with its range, and the outer
   product a ⊗ b.
2. The rank-2 tensor first lives in Tier 6: the inertia tensor I = Σ m (r² 1 − r ⊗ r) as a symmetric `Matrix` with
   dimension kg m², its principal axes the spectrum of a symmetric matrix with Weyl's bound on each eigenvalue
   (Weyl 1912; Horn and Johnson, *Matrix Analysis*, 2nd ed., theorem 4.3.1). The float twins become a labelled
   fast path checked against it, or go.
3. The linear solve with ranges first lives in Tier 10: Gaussian elimination and Cholesky on `Matrix`, the
   wrapping of elimination bounded by a verified solve (Krawczyk's operator; Neumaier, *Interval Methods for
   Systems of Equations*, Cambridge 1990, chapter 4) and the inverse proven through it.
4. The Lorentz boost is a `Matrix` acting on `FourVector`s with the Minkowski product as its bilinear form (Tier
   13b), and Tier 14a and 14c take the complex `Operator` of mathematics_advanced.md 2.2 over `Complex`.

## 6. The fix sprints, in order

Each sprint is one change of 5 to 10 minutes for a Haiku worker, a test that fails on `main` and passes after it,
and an Opus review of the proof. Sprints 1 to 4 touch `vector.py` and `metric.py` and go in order; 5 and 6 touch
`curvilinear.py`; 7 to 10 are independent of the rest.

### Sprint 1: the square of a range, used by the length (D1, A1.3)

The worker adds `_square(c)` to `engine/tier1_vectors/vector.py` and uses it in `magnitude` in place of
`component * component`. With a = abs(c.value) and r = c.radius, both floats: H = Quantity(a, d) + Quantity(r, d)
and its upper end hi = (H * H).upper; L = Quantity(a, d) − Quantity(r, d), and lo = (L * L).lower when L.lower > 0,
else 0.0; the result is `between(Quantity(lo, d * d), Quantity(hi, d * d))` from Tier 0. The two Quantity objects
in L are distinct, so A0.20's identity rule does not fire. The test, in `tests/test_tier1_vectors.py`: the length
of (2 ± 1, 0) m has its lower end at least 0.999 m and at most 1 m (on `main` it is 0). The proof is section 4.5.
The review checks the triangle inequality step, that every float enters through an outward-rounded Quantity
operation, and that the cut-at-zero branch at vector.py:178-183 stays for rounding below zero.

### Sprint 2: lengths cut at zero for every metric (G3, A1.3)

The worker moves the cut at vector.py:180-183 into a function `_nonnegative(q)` in `vector.py`, and `Metric.length`
applies it to the Manhattan sum and the Chebyshev `largest` when the result is a plain `Quantity` (Tier 5's slope
numbers pass unchanged). The test: the Manhattan length of (0 ± 1, 0 ± 1) m has lower end 0 (on `main`, about −2).
The proof: a sum of sizes and a largest size are at least zero, and the intersection of an enclosure with [0, ∞)
is an enclosure; [0, U] as U/2 ± U/2 is exact because both halvings are exact. The review checks the cut on a range
already above zero leaves it unchanged, bit for bit. Done (2026-10-15): the Manhattan case did not reproduce on `main`, since Tier 0's `abs` of a range holding zero has its lower end exactly 0; the Chebyshev length of (0 ± 1, 0 ± 1) m reached −5.6e-16 m, from `largest`'s first-order radius, and the test holds both.

### Sprint 3: unit vectors inside [−1, 1] (G2, A1.3)

The worker intersects each component of `Metric.direction`'s result with [−1, 1] when the components are plain
quantities, through a helper `_within_unit(q)` built on Tier 0's `between`. The test: the direction of
(1 ± 0.1, 0) m has x-part upper end at most 1 (on `main`, 1.392). The proof is section 4.4's first paragraph. The
review checks that an intersection which comes out empty raises with A1.3 named on the line (it signals a bug in
the enclosure), and that Tier 5's slope numbers are untouched. Done (2026-10-15): on `main` the x-part reached 1.392 by Euclid's norm and 1.222 by the other two; the test of the three norms fails on `main` by its assertion, and the refusal has a test of its own.

### Sprint 4: the Euclidean unit vector's exact hull (G2, A1.3)

The worker computes each component of the Euclidean direction from the four corner values of section 4.4, the sums
s₀ and s₁ from Sprint 1's `_square`, and refuses with a new id, A1.28 "a direction needs a vector surely away from
zero", registered in `assumptions.py`, where p ≤ 0 ≤ q and s₀ = 0. The test: the direction of (1 ± 0.1, 0) m has
x-part within 1e-15 of 1; the direction of (3 ± 0.01, 4 ± 0.01) m holds (0.6, 0.8) and each component's width is
below 0.005 (the exact hull is 0.0045 wide in x and 0.0034 in y). The proof is section 4.4. The review checks the monotonicity signs in each of the four cases and the
choice of `lower` or `upper` at each corner.

### Sprint 5: bounds with the size of a signed length (D2, A1.24)

The worker writes `abs(radius)` at curvilinear.py:129, 130 and 173 and `abs(amplitude)` at 202. The test, in
`tests/test_tier1_curvilinear.py`: the sine road with amplitude −0.5 m and the circle of radius −2 m give a sampled
velocity that holds the closed-form velocity at t = 1 s, h = 0.01 s (on `main`, both refused). The proof:
\|dⁿ/dtⁿ (A sin(kut))\| = \|A\| \|ku\|ⁿ \|sin or cos\| ≤ \|A\| \|ku\|ⁿ, and the circle's and cycloid's derivatives
scale with \|R\| in the same way (section 2, H10); `abs(q).upper` is at least \|x\| for every x in q's range. The
review checks the snap bound's three terms against H10.

### Sprint 6: the polar split by its direct forms (G1, A1.23)

The worker computes a_r also as (d · a)/r and a_θ as (d × a)/r and reports the intersection of each with the
present form, keeping r̈ and θ̈ as they are. The test: on section 2's circle (G1's figures) a_r is at most 1.01 times
as wide as (d · a)/r (on `main`, 4.19 times). The proof is section 4.3. The review checks each identity step and
that an empty intersection raises with A1.23.

### Sprint 7: the kind in dot and cross (D3, A1.1)

The worker makes `dot` and `cross` refuse two kinds of vector (`type(other) is not type(self)`, with `# A1.1` on
the line) and makes the solid cross product return `type(self)(...)`. The test: a subclass of `Vector` defined in the
test, dotted with a plain `Vector`, raises `TypeError` naming A1.1; two of the subclass crossed give the subclass.
No proof beyond the type rule. The review checks that `FourVector` and every Tier 6 and Tier 11a cross product still
pass their tests.

### Sprint 8: Tier 1's registry complete (D4)

The worker adds A1.14, A1.25, A1.26 and A1.27 to `engine/tier1_vectors/assumptions.py` with the statements of
`simulation/bends.py`, their enforcing lines and their tests; rewrites A1.2's statement as "the scene's number of
axes, two or three in this universe, a space of four axes being A1.14 bent"; and rewrites A1.6's first sentence to
name `Metric.direction` (Tier 5) as the normalisation. The test, in `tests/test_tier1_assumptions.py`: every `A1.n`
cited in `engine/` is registered. The review checks each statement against its enforcing line.

### Sprint 9: assumption ids on every refusal (D5)

Waits for `docs/plans/creative_mode.md` C1 and C2 (`enforce`, `decide`). Each refusal listed in D5 becomes one call
`enforce(id, holds, message, error, lift=kind)`, in the form of `creative_mode.md` section 5: `holds` is
`decide(...)` where a range decides the condition, and the plain boolean where a count, a setting or a type decides
it; the message keeps its words and `enforce` appends the id; `error` is the line's present class, with
closed_form.py:66-67 changed to `AxisCountError` under A1.2; the kind is the one the table names, by the criterion of
`creative_mode.md` section 2. Every A1.2 line is `HELD`. Lines are those of `main` at c9734071.

| Line | Id | Condition | Kind |
|---|---|---|---|
| vector.py:34-35 | A1.2 | at least one axis | `HELD`: the vector's shape |
| vector.py:36-42 | A1.4 | the components quantities of one dimension | `HELD`: a type and a dimension |
| vector.py:85-92 | A1.2, A1.4 | one axis count, one dimension | `HELD`: a shape (`AxisCountError`) and a dimension (`DimensionError`) |
| vector.py:128-136, 159-173 | A1.1, A1.2 | a dot or cross product of two vectors of one kind and one axis count; a cross product in two axes or three | `HELD`: a type, a shape, and a product with no meaning in other axis counts |
| metric.py:30-33 | A1.3 | the largest component decided | `HELD`: `holds` is `UNDECIDED` where the metric has no slope, and `enforce` raises naming A0.11 |
| metric.py:53-54, 63-64 | A1.3 | a vector; a metric by name | `HELD`: a type, a setting that names no rule |
| metric.py:75 | A0.11, or the Tier 1 id the review agrees | the length ≠ 0, by `decide` | `HELD`: a unit vector divides by the length |
| closed_form.py:66-67 | A1.2 | x0, v0 and a of one axis count | `HELD` |
| particle.py:88-89 | A0.17 | dt > 0, by `decide(dt, ">", ZERO_S)` | `INPUT`: the truncation ½ \|a_i\| dt² encloses the step for either sign of dt, the proof of `creative_mode.md` section 3's fourth example |
| handedness.py:29-30 | A1.27 | `handed` is +1 or −1 | `HELD`: a setting that names no frame |
| curvilinear.py:84-85 | A1.24 | n = 3 or 4 | `HELD`: no bound is written for other orders |

Each id's `liftable` slot is left to Tier 1's classification sprint, `creative_mode.md` C14. The test: one
parametrised test calls each refusal and checks that its message ends with the id in parentheses and that its
`assumption_ids` is that id; inside `lifting` with a stub ledger that lifts every id, each `HELD` call still raises
and the `INPUT` call returns False. The review checks each chosen id against the registry and each kind against the
criterion.

### Sprint 10: the helix in vector notation (D6, A1.20)

The worker rewrites helix.py:44-78 in the forms of D6 with three-axis unit vectors X̂, Ŷ, Ẑ, and ê(θ) = cos θ X̂ +
sin θ Ŷ. The test: at fifty moments the new r, v, a and j agree with the old component forms, and the triple
product v · (a × j) agrees with c R² ω⁵. The proof: j = (Rω³ sin θ, −Rω³ cos θ, 0) = −Rω³ (−sin θ, cos θ, 0) =
−Rω³ ê(θ + π/2), and likewise for r, v, a by reading each component. The review checks the four identities.

### Sprint 11: the angle between two vectors (G5), after `wip/rigor-functions` merges

The worker adds `angle_between(a, b)` to `vector.py`, atan2(\|a × b\|, a · b) through the shared atan2, and
re-opens A1.6 for it. The test: the angle between (1, 0) and (1, 1) holds π/4, and between (1, 0) and
(−1, 1e-9) holds π − 1e-9 with a range below 1e-15 wide. The proof: atan2 of (\|a\|\|b\| sin θ, \|a\|\|b\| cos θ)
is θ on [0, π], since \|a × b\| = \|a\|\|b\| sin θ ≥ 0. The review checks the conditioning claim and 11d's two acos
calls for replacement as a following sprint.

### Sprint 12 onward: the matrix (G8), and `nominal()` (D7)

The `Matrix` of section 5 starts with one sprint each for construction and apply (test: `reflect` through
I − 2 n ⊗ n agrees with the present `reflect`), the outer product, the determinant (test: it agrees with the
triple product), and transpose and compose. D7 starts with a scout's list of the 57 calls of `nominal()` and what
each does with the result; its fix is a decision for the coordinator: a labelled estimate type, or the ranges kept.

### D7: the scout's list of the 57 calls of `nominal()` (2026-10-15, item 101)

Coordinator's decision (item 101): `nominal()` keeps no change in this sprint; the next sprint makes it return a
labelled estimate that no proven-range consumer accepts. This list is the input. It is a scout's reading of each
call line and the line it feeds (grep of `.nominal()` in `engine/` and `simulation/`, on `wip/rigor-t1-lane`
after the merge of `main` at 7787b54a). The class of each call is the use on its line; the reading covers the
line and the next one, and the next sprint reads each function before it changes a call. Classes:

- S: the midpoint is carried as the state of the next step or solve; the step's error is declared elsewhere.
- A: the midpoint enters arithmetic (a direction, a lever arm, a row of a constraint, a field's argument), and
  the result's range is then the midpoint's range, read where the enclosure belongs.
- K: the midpoint decides a branch (a comparison with zero, a crossing, a contact).
- O: the midpoint leaves as an output (a reading, a table, a label).

Counts: S 17, A 31, K 4 (`narrow.py:33`, `stepping.py:128`, `system.py:172`, `scene.py:380`), O 5; 57 in all.

| file:line | class | what the call feeds |
|---|---|---|
| engine/tier7_collision/solver.py:211 | S | the velocity and spin packed as the solver's starting state |
| engine/tier7_collision/solver.py:236 | A | the contact normal, a row direction |
| engine/tier7_collision/solver.py:243 | A | a contact point taken as a place |
| engine/tier7_collision/solver.py:245 | A | the lever arms r_a, r_b from the nominal places |
| engine/tier7_collision/solver.py:377 | A | the angular impulse, body place × impulse |
| engine/tier7_collision/narrow.py:33 | K | the gap's length, deciding the contact's distance |
| engine/tier8_constraints/constraint.py:165 | S | the packed state of the constraint solve |
| engine/tier8_constraints/constraint.py:215 | S | a velocity state updated by the impulse |
| engine/tier8_constraints/joints.py:52 | A | the joint's place, ranged or not by a flag |
| engine/tier8_constraints/joints.py:55 | A | the body's place and orientation for a joint row |
| engine/tier8_constraints/joints.py:92 | A | a row's unit normal, (1/d) × gap |
| engine/tier8_constraints/joints.py:224 | A | a unit leg direction u_1 |
| engine/tier8_constraints/joints.py:225 | A | a unit leg direction u_2 |
| engine/tier8_constraints/joints.py:255 | A | a unit normal n_1 from the leg's length |
| engine/tier8_constraints/joints.py:256 | A | a unit normal n_2 from the leg's length |
| engine/tier8_constraints/correction.py:80 | A | a row's unit normal |
| engine/tier8_constraints/correction.py:94 | A | a row's direction dir_a |
| engine/tier8_constraints/correction.py:95 | A | a row's direction dir_b |
| engine/tier8_constraints/correction.py:129 | S | a body's place, the corrected state |
| engine/tier8_constraints/correction.py:144 | S | the moved positions after a correction |
| engine/tier8_constraints/contact.py:55 | A | the contact normal |
| engine/tier8_constraints/contact.py:72 | A | the contact point |
| engine/tier8_constraints/contact.py:158 | A | the lever arm p − x |
| engine/tier12_thermodynamics/arithmetic.py:114 | O | the midpoint returned to the caller |
| engine/tier5_gravitation/integrators.py:361 | S | the main run's places and velocities (the error estimate's nominal run) |
| engine/tier5_gravitation/integrators.py:386 | A | the accelerations of the nominal places |
| engine/tier5_gravitation/integrators.py:399 | S | the nominal run's starting state |
| engine/tier5_gravitation/integrators.py:478 | S | the returned nominal state of a step |
| engine/tier5_gravitation/integrators.py:488 | S | the main run's state after a step |
| engine/tier9_oscillation/stepping.py:62 | S | the main run's positions and velocities |
| engine/tier9_oscillation/stepping.py:111 | S | the main run after a step |
| engine/tier9_oscillation/stepping.py:112 | S | the shadow run after a step |
| engine/tier9_oscillation/stepping.py:128 | K | the meetings of the nominal positions, which decide a crossing |
| engine/tier9_oscillation/system.py:172 | K | the sign of (there − here) · reference, a branch at A9.13 |
| simulation/charges.py:319 | S | the places passed to the charges' step |
| simulation/charges.py:320 | S | the velocities passed to the charges' step |
| simulation/charges.py:458 | O | the table's values for the readings |
| engine/tier6_rotation/turning.py:101 | S | the state tuple returned to the stepper |
| simulation/interactions.py:142 | A | the first body's place, for a distance and a force |
| simulation/interactions.py:145 | A | the second body's place, for a distance and a force |
| simulation/oscillation.py:204 | A | the relative start of a rope's end |
| engine/tier6_rotation/space.py:220 | A | a quaternion's vector part |
| simulation/contacts.py:413 | A | the place of a body in a contact's inertia set-up |
| simulation/constraints.py:165 | A | the lever from a body to a place |
| engine/tier4_momentum/collisions.py:89 | A | the collision's centre |
| simulation/oscillator.py:195 | O | the place and speed read out |
| simulation/scene.py:380 | K | the gap between two particles (a contact test) |
| simulation/scene.py:2089 | O | the snapshot's positions |
| simulation/scene.py:2572 | A | the constant pull at the nominal place |
| simulation/scene.py:2581 | A | the first pull at the nominal place |
| simulation/scene.py:3421 | A | the gravitation field at the body's nominal place |
| simulation/scene.py:3430 | A | another body's nominal place in the gravitation sum |
| simulation/scene.py:3446 | A | the gravitation field at the body's nominal place |
| simulation/scene.py:3455 | A | another body's nominal place in the gravitation sum |
| simulation/readings.py:1296 | S | the nominal places and velocities of a run's readings |
| simulation/readings.py:1443 | S | the nominal places and velocities of a run's readings, reassigned |
| simulation/presets/tier2_thought.py:123 | O | the field's nominal g, shown as a label |

For the next sprint: the S and O calls may keep a labelled midpoint, since their step's error is declared elsewhere;
the A and K calls must keep the enclosure, or refuse, since the midpoint's range is then read as the enclosure's.
The calls `nominal(x)` of a free function (`tier6`'s `_nominal`, `nominal(bodies[k].omega)`) are not counted here.

## 7. For the owner

The soundness of every vector operation held under exact checking. The defects are a spurious refusal through the
dependency problem (D1), refused valid paths (D2), the kind rule unenforced in the products (D3), and the registry and
refusal hygiene (D4, D5). D7 crosses every integrator and wants the coordinator's decision before a sprint.

## Pass 1 (2026-10-15)

The window's pass over Tier 1 (`docs/plans/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `engine/tier1_vectors/` (eleven modules), `simulation/presets/tier1.py`, `tier1_curvilinear.py`,
`tier1_handedness.py` and `tier1_thought.py` (34 presets), `docs/tier_notes/tier1.md`, the guide pages
`tier1_curvature.html` and `tier1_sines_and_metrics.html`, `docs/plans/historical_presets.md` (rows 60 to 69) and this
audit, on `main` at 4ec57e21. Checks run: `tools/run_preset.py MOON_CENTRIPETAL` (the explainer's 2.72333 mm/s² and
1023.15 m/s hold); a count of literal figures and component-built vectors in the preset modules; a search of `viz/`
for each Tier 1 Scene call.

What this audit did not cover and the standard asks for:

- Historical figures in preset code: `tier1_curvilinear.py:86-87` sets the Moon's period 27.321661 d and distance
  384 399 000 m as literals (and multiplies by a bare `86400.0`), while `simulation/datasets/moon_test.py` holds
  Newton's own figures (`NEWTON_PERIOD`, `picard_radius`, `astronomers_distances`) and a modern record
  (`MOON_FACT_SHEET`). `HUYGENS_CENTRIFUGA` (`tier1_curvilinear.py:96`) uses g = 9.8 m/s² with no source.
- Historical apparatus missing: `SEMI_PARABOLA` is "approximate: 10 m/s level from 44.1 m"
  (`historical_presets.md:60`) while `simulation/datasets/galileo.py` holds folio 116v's landings; no preset drops a
  stone from a mast (row 64); Tartaglia's and Galileo's range tables are missing (row 69).
- Galilean addition (A1.13) is a truncated theory: the notes give its first omitted term, uv/c² = 1.3 × 10⁻¹⁵ for the
  train (`tier1.md:154`), and no run carries it as a model error (item 72; item 95, Tier 11a (5), is the precedent).
- The uniform field: 19 lines of `tier1.py` and 4 of `tier1_curvilinear.py` give a = −9.8 m/s² with no model error
  (Tier 0's Pass 1, P4).
- Newton's polygon (`tier1.md:291`, Principia I, Prop. 1) is a passage from impulses to a continuous force (item 86):
  it has no id, no criterion, no model error and no preset.
- Vector notation: 67 vectors in `tier1.py` are built from components (`Vector2(0.0 * ..., decimal("-9.8", ...))`);
  the one named basis vector is `curvilinear.UP` (`curvilinear.py:36`). The theory writes a = −g ŷ, a scalar times a
  vector.
- `add_path` (the prescribed path, A1.20) has no sandbox control (no hit in `viz/`).
- The families: the projectile lacks its coupled effect shown failing (the air, which the range tables measured)
  and its breakdown (a range at which the Earth's curvature and the field's turning matter).
- The notes' Measured rows quoting lengths and speeds predate sprints 1 to 4, which change a length's range.

### Sprint P1: the Moon's figures from the record (rule 3; DATA.md)

The worker makes `moon_centripetal` read the Moon's mean distance and sidereal period from
`simulation/datasets/moon_test.py`'s modern record (adding the two figures there with `MOON_FACT_SHEET` as source and
its uncertainty, or "the source prints none" with the printed digits stated), the day written as a unit of 86 400 s
by definition, and removes the bare `86400.0`. The test: `tier1_curvilinear.py` holds no `384399000` and no
`27.321661`; the run still gives 2.72333 mm/s² within its range. Ids: A0.40. The review checks the record's source
line and that the explainer's numbers still match the run.

### Sprint P2: the Moon as Newton had it (historical apparatus; item 69)

A preset `MOON_CENTRIPETAL_AS_NEWTON`: the circle of P1 at Newton's distance (60 Earth radii from Picard's radius,
`picard_radius()`) and period (`newton_period()`, 27 d 7 h 43 min), the normal acceleration computed by Tier 1 and
set beside the modern run. The comparison with g / 60² is Tier 5's Moon test, named in the explainer with its
preset. The test: the run's v²/ρ lies within 1 % of the modern run's, and the figure is read from the record. The
review checks the explainer tells Newton's figures as he printed them before their modern form (owner notes
2026-10-08, item 2).

### Sprint P3: Huygens's figures read (DATA.md)

A reading sprint with web access: *De vi centrifuga* (Oeuvres complètes XVI) for the fall in the first second Huygens
used and its unit. The worker records what he printed in a dataset record with its source and least count, and the
preset reads it; where he printed no figure, `historical_presets.md:65` records that he printed none, and the preset's g is the planet's
surface pull of Tier 0's P4, labelled. The checkable result: the record or the sentence. The review checks the page
reference.

### Sprint P4: folio 116v's flights at Tier 1 (the coupled effect shown failing)

A preset `GALILEOS_FOLIO_116V_FLIGHTS`: five bodies leaving a table at the speeds a sliding fall from Galileo's five
heights gives, √(2 g h), each landing beside the landing Galileo recorded (`galileo.folio_116v_landings`), with the
evidence rows of `docs/guides/data.md`. The semi-parabola's shape holds; the sliding speeds miss by 14 to 18σ
(`historical_presets.md:61`), and the explainer names the rolling ball of Tier 8 that repairs them. The test: each
evidence row "disagrees". The review checks the table height is labelled as Drake's reading, unverified.

### Sprint P5: the stone from the mast (historical, approximate by nature)

A preset `STONE_FROM_THE_MAST`: a ship at 5 m/s, a stone let go from a 20 m mast, landing at the mast's foot, beside
Simplicio's prediction 10.1 m behind (`tier1.md:145`); the deck's frame and the shore's frame side by side. Galileo
gives no figures (*Dialogue*, Second Day), and the explainer states that the figures are chosen. The test: the landing's horizontal range
relative to the mast holds 0 m. The review checks `historical_presets.md:64` is updated.

### Sprint P6: Galilean addition's model error (A1.13; item 72)

The worker adds `galilean_model_error(u, v, c)` to `engine/tier1_vectors/` (c passed in, exact by definition, from
the SI record): the first omitted term of Einstein's addition, |u||v|/c² of the sum, refused only at |u| or |v| ≥ c,
the check citing A1.13. `Scene` reads it wherever a frame's velocity adds (`RAIN_AND_CAR`, `CATCH_ON_A_TRAIN`,
`FIRED_BACKWARDS_FROM_A_TRAIN`, `ONE_BALL_TWO_TRAINS`), and the run prints it labelled. The test: the train's throw
gives 1.3e-15 of the sum; a frame at c raises naming A1.13. The review derives the term from (u + v)/(1 + uv/c²).

### Sprint P7: Newton's polygon, a passage from kicks to a force (item 86)

The worker registers the passage (a new A1 id) in the form of `discrete_to_continuous.md` section 1: the criterion
ωΔt, the angle turned between kicks; the model error the polygon's greatest distance from the circle, r(1 − cos(ωΔt/2))
≈ r(ωΔt)²/8, derived in the notes. A preset `NEWTONS_POLYGON`: a body without a mass on the Moon's circle of P1,
its velocity turned by a kick toward the centre at n equal intervals, for n = 6, 12, 24 and 48; the run prints each
polygon's greatest gap from the circle beside the model error and the areas swept per interval, equal (Kepler's
second law, Prop. 1). The test: each gap lies within the model error, and the gap falls as 1/n². The review checks
the derivation and that the kicks are written as vector operations.

### Sprint P8: the basis vectors (vector notation; a logged re-opening of Tier 1)

The worker adds `X_HAT`, `Y_HAT` and `Z_HAT` to `engine/tier1_vectors/vector.py` for two and three axes (one
function `basis(axis, axes)` with the constants as its values), moves `curvilinear.UP` onto `Y_HAT`, and logs the
re-opening in `tier1.md`. The test: `decimal("-9.8", METRE_PER_SECOND_SQUARED) * Y_HAT` equals the component-built
vector; `tests/test_architecture.py` passes. The review checks the names follow `docs/guides/project-style.md`, Code.

### Sprints P9 to P11: the presets in vector notation, after P8

The worker rewrites the component-built vectors as scalars times basis vectors or as `polar(length, angle)`: P9
`tier1.py` lines 1 to 290, P10 `tier1.py` lines 290 to 571, P11 `tier1_curvilinear.py`, `tier1_handedness.py` and
`tier1_thought.py`. A vector the theory gives by components (a place read from a table) stays a component list,
with a comment naming its source. The test: every preset's run is unchanged bit for bit (the readings compared before
and after). The review reads each changed line.

### Sprint P12: the uniform field's model error in Tier 1's falls, after Tier 0's P4

The worker applies Tier 0's P4 to the projectiles of `tier1.py` and `tier1_curvilinear.py` (23 lines), the model error
from the run's height span. A projectile's range adds a term of its own, the field's turning over a horizontal
distance d, of size g d/R across the path; the worker derives it, and the run carries both. The test: `LAUNCH_45`
prints both model-error rows, and no `decimal("-9.8"` remains for a fall on the Earth. The review checks the turning
term's derivation.

### Sprint P13: the projectile's breakdown and coupled effect (item 69)

Two presets. `CANNON_RANGE_TABLE`: a projectile at 45° and 300 m/s beside a dataset record of a historical range table
(Tartaglia, *Nova scientia*, 1537, or Robins's corrections, read by a reading sprint first), the Tier 1 parabola
failing against the table, with the air named as the cause and the drag presets of the later tier linked.
`LONG_SHOT`: a range of 1000 km, where P12's turning term passes the run's tolerance and the expansion in d/R is
refused where it breaks down. The test: each run's verdict against the record or the bound. The review checks the
table's record.

### Sprint P14: the prescribed path in the sandbox (A1.20)

The worker adds a control for `Scene.add_path`: a path chosen from the families the presets use (circle, spun-up
wheel, cycloid, S-bend, helix) with its parameters, and the T, N and osculating-circle toggles bound to it. The test: a
`viz` test adds a circle of radius 2 m and reads ρ = 2 m back. The review loads `UNIFORM_CIRCLE` and changes the
radius live.

### Sprint P15: the families of Tier 1 in the notes (item 69)

The worker adds to `tier1.md`, Reference, the table "Every topic and its family" (the projectile, relative motion,
curvilinear motion, handedness, the metric and the norm), the six slots each, a preset key or "missing" with its
sprint. The checkable result: every key loads under `tools/run_preset.py`. The review checks the slots.

### Sprint P16: the notes' Measured rows after sprints 1 to 4

The worker re-runs every preset named in `tier1.md`'s "Measured and logged" (lines 579 to 605) and rewrites each
figure from the run. The checkable result: each figure appears in its preset's output. The review re-runs two rows.

### Sprints P17 and P18: the explainers read from their runs

As Tier 0's P14, for the 34 Tier 1 presets: P17 `tier1.py`'s presets, P18 the curvilinear, handedness and thought
presets. The checkable result: the list of keys, each marked checked with the count of figures read. The review
re-runs three presets.

### Sprint P19: Tier 1's classification (C14), after sprint 9

The worker sets each A1 id's `liftable` slot with its reason, by sprint 9's table of kinds: A1.2, A1.4 and A1.28
`HELD`; A1.3, A1.14, A1.26 and A1.27, already bent, liftable with the bound each bend keeps stated by item 88 (4). The
test: Tier 1's C14 registry test. The review reads each reason.
