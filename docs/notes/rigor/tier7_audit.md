# Tier 7's contacts: the rigour audit

Written 2026-10-14 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 7). It audits `physics/collision/` on `main` at 757af9c2: `outline.py`, `broad.py`, `narrow.py`,
`impulse.py`, `solver.py`, `declared.py`, `restitution.py`, `rounding.py`, `static.py` and `assumptions.py`, with the
simulation code that enforces Tier 7's assumptions (`simulation/contacts.py`, `simulation/rigidity.py`, the A7.12 to
A7.22 rows of `simulation/assumptions.py` and their checks in `simulation/scene.py`) and the dataset the engine's
restitution law reads (`simulation/datasets/ice_restitution.py`). `Quantity` belongs to the Tier 0 audit, vectors
and the angle functions to the Tier 1 audit and `elementary_functions_audit.md`; this audit cites them where Tier 7
leans on them.

Line numbers are those of `main` at 757af9c2. Every check below was run in a scratch session against exact
`fractions.Fraction` arithmetic. A `Quantity` stands for the real interval [value − radius, value + radius]; its
`lower` and `upper` are floats rounded outward from those ends, so the checks compare against the exact ends
value ± radius, the narrower and stricter test (a first run against `lower` and `upper` passed `square`, which the
exact ends fail).

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked: whether a geometric predicate (the side of an axis, an overlap, a
point kept by a clip) is decided by the ranges, flagged, or taken on the midpoint unflagged (item 76); how an
undecided contact meets item 78's rule (subdivide, then refuse naming the id; item 89 has since amended it: after the
subdivision the run carries every outcome under a range that covers them all, and refuses naming the id only where no
covering range has meaning); whether its refusals raise with an
assumption id on the line of the check (item 81); whether a truncated or idealised model carries its model error
(`docs/guides/data.md`, "A model's own error"; item 72); whether each passage from the discrete to the continuous is
named with its criterion (item 86); whether the law it computes is a named function in vector notation; and whether
each tolerance names its derivation (rule 8).

The runs:

- `impulse(u, K, e)` against (1 + e) max(−u, 0)/K at the 12 corner and midpoint combinations of random u, K and e
  ranges: 0 failures in 600000 checks.
- `square(q)` against [near², far²]: 600 failures in 50000 random ranges; on ranges of radius below 1e-9 of the
  value, 782 lower ends above near² in 50000, no upper end below far² (D1).
- `length(gap)` against the least and greatest length over the gap's box: 0 failures in 30000.
- `contact(floor, box)` (D3): one point and nothing undecided where a second corner may touch.
- `contact(box, disc)`: a 2 m box at rest and a 0.5 m disc whose centre lies at x = 0.97 ± 0.05 m, y = 1.45 m. The
  manifold's normal is (−0, 1) with no radius and nothing undecided; the member x = 1.02 m touches the corner (1, 1)
  with the normal (0.0444, 0.9990), outside that range (D2).
- `Quantity` products and quotients at the four corners of positive ranges, the check on which the impulse rests:
  0 failures in 200000 of each.

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the
theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | broad.py:9-30; outline.py:51-53, 81-107 | the broad phase passes on every pair not surely apart (A7.2); a box has an inside when its height is surely positive (A7.1) | holds | `apart` is true only when an upper end lies below a lower end, so a pair it drops is apart for every member; `least` and `greatest` take the least and greatest of the ends, an enclosure of min and max |
| H2 | outline.py:56-73 | the corners and normals of a box turned by θ hold the true ones for every θ in its range (A7.1) | holds | each corner is x ± (w/2) û ± (h/2) v̂ with û = (cos θ, sin θ) enclosed by Tier 1's angle functions and 0.5 exact; the true box is one member of the product of the ranges |
| H3 | narrow.py:26-39 | `length` holds \|g\| for every g in the gap's box | holds | 0 failures in 30000 on exact ends; the least length takes each component at its end nearest zero, the greatest at its farthest end. The margin 2^-50 past `math.hypot` names no derivation (D7) |
| H4 | narrow.py:223-232, 127-135 | the separating axis test: two convex polygons in the plane are apart when, and only when, a face normal of one of them separates them (A7.3) | holds | section 4.1; `separations` encloses min over q's corners of n · (w − v), and a pair is dropped only when the separation's lower end is above zero |
| H5 | narrow.py:143-163; impulse.py:124-136 | two discs: n = (c_b − c_a)/\|c_b − c_a\|, a refusal where the centres may coincide (A7.3); a disc's lever arm is zero (A7.5) | holds | the interval quotient holds the unit vector for every gap in the box; section 4.2 proves r × n = 0 for a disc's point in both the disc–disc and the disc–polygon routines |
| H6 | impulse.py:73-95, 139-154 | j = (1 + e) max(−u, 0)/K, K = 1/m_a + 1/m_b + (r_a × n)²/I_a + (r_b × n)²/I_b (A7.5, A7.6) | holds | 0 failures in 600000; `push` returns [−ε, top] with top = −u.lower for a range across zero, 0.5 exact. The formula is the kinematics of section 4.3 |
| H7 | restitution.py:34-155 | e(v) = min(1, C (v/u)^(−p)), its range from v's ends and the corners of C, p, u's box; outside the stated speeds, the monotone bounds (A7.23) | holds | e increases with C and with u, and is monotone in p at each v (decreasing for v > u, increasing below), so the extremes lie at corners; `_range` keeps the ends in [0, 1], which every true e lies in. REL names no derivation (D7) |
| H8 | static.py:25-101 | a static body's velocity and acceleration are exactly zero; 1/m = 1/I = 0 (A7.8) | holds | `_still` refuses any component with a nonzero value or radius, naming A7.8 |
| H9 | declared.py:43-82 | one fresh point: the declared widths hold the outcome of the impulse made at the moment of first touch, for every velocity in the ranges, every geometry the step allows and every e in its range (A7.9, A7.10) | holds | section 4.3: the outcome map is continuous and piecewise linear, and its difference from the nominal outcome is a convex combination of δ and S δ, so max(r_i, Σ \|S_ij\| r_j) bounds it on both sides of the clamp. The lag carries tier2_4_audit's D12 (a contact resolved at the step's end) as a proven width here |
| H10 | declared.py:277-346 | the normal turns by at most 2δ/L in a step, δ the motion of the line's ends and L its least length (A7.10) | holds | section 4.4, including δ ≥ L, where the widening of each component by at least 2 already holds every unit vector. The growth 2^-48 covers the 20 roundings counted there; the line names no count (D7) |
| H11 | solver.py:139-160 | islands by union-find; a static body joins none (A7.8) | holds | a static body takes no impulse (H8), so contacts through it do not couple the moving bodies' velocities in one solve |
| D1 | impulse.py:98-109 | `square(q)` holds q² for every q in the range | defect | the lower end middle − radius exceeds near² where the range is narrow: 782 in 50000 at radius below 1e-9 of the value. Quantity(1.4809472672281716, radius 3.98978832320273e-10) gives a lower end 2.5e-17 of itself above the exact near². Section 4.5: the rounding of 0.5 near² + 0.5 far² is doubled in 2 middle − far², and the one ulp `up` adds to the radius is far smaller where the radius is small |
| D2 | narrow.py:177-198, 211-220 | the face a disc meets, and whether it meets the face or its corner, decided on the midpoints, unflagged (A7.3, A7.4) | defect | the counterexample of section 1: a disc centre's range across the line between the face's region and the corner's gives the face normal with no radius and an empty `undecided`; a fresh single point is then declared proven with a normal that excludes the true one. With the centre inside the polygon the face of greatest `beyond` is picked by `.value` at line 178, also unflagged |
| D3 | narrow.py:305-314, 326-335 | the points of two polygons: an incident corner kept where n · (p − v1) ≤ 0 and clipped where side · p ≤ offset, both on the midpoint | defect | a 1 m box at 0.002 ± 0.0005 rad, centre at y = 0.49915 m, over a floor whose top is y = 0: its bottom corners lie at y ∈ [−0.00235, −0.00135] and [−0.00035, 0.00065] m; `contact` returns one point and nothing undecided, while the second corner may touch. A corner whose depth's range crosses zero and whose midpoint lies outside is dropped with nothing flagged (line 310); `_clip` keeps or drops an end by `d.value` (327) and adds a crossing only when the midpoints differ in sign (331), dropping it silently where the gap's range holds zero (333). Line 274 flags the kept points only |
| D4 | narrow.py:154, 181, 188, 258, 266-276, 286-289; solver.py:180-187 | a contact the ranges cannot decide (item 78) | defect | TOUCHING, REFERENCE and INCIDENT are decided on the midpoints and the island is labelled estimated. Item 78 asks for the step subdivided and the contact decided again on the narrower ranges, then a refusal naming the id; item 89 amends the last step: every outcome the ranges allow is carried under a covering range, and a refusal remains only where no covering range has meaning. No subdivision exists, nothing covers and nothing refuses. Sprint 10 builds item 89's rule (For the owner, 1) |
| D5 | solver.py:296-312, 100-110; declared.py:85-113 | an estimated island's result carries its label (rule 1, item 76's A0.27 form) | defect | the label lives in the island's record alone (`proven`, `reasons`); the velocities and places written to the bodies are `Quantity` ranges like any proven one, and every later step reads them as proven |
| D6 | declared.py:30-433; rounding.py:13-44; declared.py:332, 346 | the widths, reaches, lags and drifts are floats rounded upward | defect | sound as arithmetic (each `up`, `mul_up`, `sum_up` keeps the float at or above the exact value), and outside the types: floats standing for m/s, rad/s, m and rad cross function boundaries with no dimension (rules 1 and 2). `_turn` and `line_length` return floats (R1) |
| D7 | solver.py:44; declared.py:96, 199, 272, 298, 423; narrow.py:36-37; restitution.py:31; impulse.py:113 | every tolerance derived (rule 8) | defect | ITERATIONS = 10 is box2d-lite's count; 16 (n + 1) size u and 64 (n + 1)³ u are growth factors with no count; 1e-12 is a pivot threshold; 1 + 8 · 2^-52 and 1 + 2^-48 name no count (the second holds by section 4.8); 2^-50 past hypot names no bound of hypot's error; REL = 2^-40 names no bound of `**`'s error; LINES = 0.1 m bounds a universe's bend with no reason given |
| D8 | solver.py:273-293; declared.py:85-200 | several points: the solve's error stated (A7.7, A7.9) | defect | ten passes of projected Gauss–Seidel stop at a count; the residual is measured and `unfinished` adds a Newton step from floats, an estimate whose own error is unbounded where the matrix is near singular. Section 4.6 gives the proven alternative: Cryer's convergence for a positive definite matrix and Mathias and Pang's bound on the impulses from the natural residual |
| D9 | simulation/contacts.py:569-587; simulation/rigidity.py:55-68; A7.21 | the rigid body as the limit of an infinite speed of sound, a passage from the discrete to the continuous (item 86) | defect | the criterion τ/dt and the band Δv τ are recorded beside the contact for a body with a material, and are carried by no range and checked by no line; a body with no material carries the flag RIGID and no criterion. Item 86 asks for the number computed, the model error carried and a refusal where it passes the run's tolerance |
| D10 | restitution.py:41-63; simulation/datasets/ice_restitution.py:12-17, 94-111 | the fitted law carries its model error (item 72) | defect | e = 0.32 u^(−0.24) is a fit; its scatter about the data is described by Hatzes et al. (1988) and printed as no number, and `SpeedLaw` has no slot for a model error, so a comparison with an ice measurement combines no fit scatter. HIGHEST = 2 cm/s is Paper II's greatest speed, labelled an estimate in the dataset and unlabelled in the law |
| D11 | restitution.py:58, 60; static.py:32; simulation/assumptions.py rows A7.2, A7.11 | every refusal cites its id on its line; the registry says why where no check is possible (item 81, rule 6) | defect | the two `SpeedLaw` refusals carry A7.23 in the message and not on the `if` line; static.py:32 cites A6.5 and its message names A7.8 alone; A7.2 (every pair tried) and A7.11 (the penetration kept) have no check possible and their rows give no reason |
| D12 | restitution.py:65-91 | a physical result is a typed range (rules 1 and 2) | defect | `critical_speed` returns a bare float speed from the nominal constants; `value(speed)` and `least()` take and return plain floats (R1, R6) |
| D13 | declared.py:244-274; solver.py:188-189 | the reaction's spread where a universe gives λ a range (A4.3) | defect | the spread is worked from the nominal impulse and K (`point.impulse.value`, `point.k.value`) and added to a proven island's widths with `proven` still true: an estimate inside a range labelled proven. The monotony in λ′ that it rests on holds (b's share j K/(K_b + λ′ K_a) falls, a's share λ′ times it rises) |
| G1 | solver.py:263, 315-326 | CLOSING, a closing speed whose range holds zero, makes a single point estimated | gap | section 4.3 proves the one-point width across the clamp, so a fresh single point stays proven when only CLOSING is open |
| G2 | narrow.py:205-208, 313 | a point's depth is −s | gap | `abs(s)` holds \|s\|; where s's range crosses zero the members with s > 0 (a gap) get a positive depth. Tier 7 reads the depth only to flag TOUCHING (line 274), which still fires; Tier 8 reads it for its push-out |
| G3 | declared.py:43-82; simulation/contacts.py:206 | the feature found at the step's end is the one that touched first | gap | the proven width follows one feature's normal and offsets back over the lag. A pair surely apart at the step before (A7.16) and touching at one point now can, under a fast turn, have first touched with another corner that has left contact by the step's end. The proven path needs a check that every other feature stays surely apart over the step (section 4.3, last paragraph) |
| G4 | solver.py:113-205; simulation/contacts.py:422-437 | the rigid model at several simultaneous contacts | gap | the outcome of simultaneous impacts in the rigid limit depends on the stiffnesses and the order in which the waves arrive (Newton's cradle: Ceanga and Hurmuzlu, J. Appl. Mech. 68, 575, 2001; Stronge, Impact Mechanics, 2000, chapter 7). Sequential impulses give one of the possible answers; the idealisation is not named with its limit. A7.17's energy check at e = 1 can fail a step on this model limit and name A7.17 for it |
| G5 | solver.py:100-110 (A7.11) | the penetration left as it is | gap | at rest under an acceleration a the overlap grows by up to ½ \|a\| dt² a step (a box at rest on the Earth at dt = 1 ms sinks 4.9 mm in a second); the registry states no limit and the run carries none |
| G6 | declared.py:141-172, 410-433; impulse.py:98-109 | each operation a named function, used everywhere it applies (rule 4) | gap | `derivative` is the Jacobian of the solve along its run, `_solve` Gaussian elimination, `square` the proven square; Tier 8 holds its own `derivative` and Tier 6 needs `square` and cannot import it (tier6_audit D14). They belong below both tiers (`mathematics_advanced.md` 2.2) |

### The tool's 76 findings

`docs/notes/RIGOR_AUDIT.md` lists 76 findings for `physics/collision`. Ruled: 20 defects, 4 gaps, 52 false positives.

R1, bare floats (15): 4 defects, 11 false positives.

- Defects: declared.py:332 and 346 (`_turn` and `line_length` return floats for an angle and a length, D6);
  rounding.py:33 (`mul_up`'s float product, D6); restitution.py:68 (`critical_speed`, D12).
- False positives: impulse.py:81, 93, 135, 136, outline.py:102 and static.py:63 return `Quantity` arithmetic (a
  float factor such as 1.0 or 0.0 times a quantity or a dimension is a quantity); narrow.py:34 and 35 are the ends of
  the range `length` returns, rounded outward (H3); restitution.py:37, 113 and 123 return the exact bounds 1 and 0 of
  e inside private helpers whose results `_range` turns into a dimensionless range.

R2, tolerances (1): declared.py:423, the pivot threshold 1e-12, a defect (D7).

R3, figures (2): declared.py:96 and 199, 16.0 and 64.0. They are no physical figures and need no dataset record; each
is the factor of an underived rounding allowance, so both are defects under rule 8 (D7).

R4, assumptions (55): 12 defects, 2 gaps, 41 false positives.

- Defects: the A7.4 row (assumptions.py:64), whose undecided ties are flagged where items 78 and 89 ask for a decision or
  a covering range (D4); the A7.9 row (166), whose estimate's label does not reach the result (D5); narrow.py:154, 181, 188
  and 258, apart or touching decided on the midpoint (D4); narrow.py:266, 274 and 286, ties and TOUCHING flagged with
  no decision (D4); narrow.py:310, a point kept on the midpoint (D3); the A7.23 row (223), whose two refusals name
  the id in the message and lack it on the `if` line (D11); static.py:32, which cites A6.5 and names A7.8 alone in
  its message (D11).
- Gaps: the A7.2 row (31) and the A7.11 row (215). No check is possible for either (every pair tried is a property of
  the loop; a penetration kept is a thing the code does not do), and the registry must give that reason (D11).
- False positives, 41. Lines that cite the law or the bent law they compute, with the check elsewhere on its own line:
  declared.py:56, 126, 153, 187, 215, 218, 232 and 257 (A4.3 and A7.5, checked by `checked_reaction`,
  collisions.py:34-35, and `checked_line`, impulse.py:119-120); impulse.py:130, 134, 136 and 148; solver.py:188, 242,
  246, 250, 255, 257, 312 and 360. Lines whose call is the check and raises with the id: impulse.py:57 (the raise at
  59-62 names A7.6 and A7.23), solver.py:127 (A4.3) and 234 (A7.6). Definitions: impulse.py:31, 32, 112 and 113 (the
  figure 0.1 m is D7), restitution.py:31 (D7) and 164, solver.py:44 (D7) and 45. Decisions with no failing state:
  broad.py:26 and 28, narrow.py:133 (surely apart, decided by the ranges), solver.py:154 (a static body joins no
  island). Decisions inside the nominal solve whose outcome the declared widths enclose or the island's label
  carries: solver.py:258, 263, 286 and 326. A record of the bend: solver.py:109 (A7.11). Tier 8's hook, for Tier 8's
  audit: narrow.py:195 (A8.25).

R5, operators (2): declared.py:141 as `derivative` and as `matrix_product`, gaps (G6). Its pairing with
tier12's `exponential.derivative`, a derivative of a function of one variable, is a false match of names; the
pairing with tier8's `declared.derivative` is a true duplicate.

R6, units (1): restitution.py:77, `value(speed)` with a float speed, a defect (D12).

## 3. Dimensions, vector notation and named laws

Every quantity the engine's contact functions return is a `Quantity` or a `Vector` of them, and each operation
checks its dimensions, except the declared widths and reaches, which are floats (D6), and `SpeedLaw.value` and
`critical_speed` (D12). The closing speed, the impulse, the lever arm and the kicks are written in vector notation:
n · v, r × n, scalar times vector (`(sign * change * im) * point.normal`). The declared ranges work on lists of
components, a matrix and its columns, which is the right object (the island's velocities are one vector of 3N
components) held without a type; the Matrix of Tier 1's G8 and `mathematics_advanced.md` 2.2 would carry it. The
laws are named functions: `impulse`, `closing_speed`, `inverse_effective_mass`, `lever_arm`, `apply_impulse`,
`SpeedLaw.restitution`. The rotational kinetic energy in `_totals` (solver.py:378, contacts.py:416) is written out as
½ I ω² beside `energy.kinetic` for the translation; a named function for it belongs to Tier 6.

## 4. The proofs the sprints rest on

### 4.1 The separating axis test in the plane (H4)

Two compact convex sets in the plane are disjoint exactly when a line separates them (the separating hyperplane
theorem). For two convex polygons the separating line can be taken parallel to an edge of one of them: the
Minkowski difference A − B is a convex polygon whose edges are parallel to edges of A or B, and 0 lies outside it
exactly when some edge's outward normal n has min over A − B of n · x > 0 (Ericson, Real-Time Collision Detection,
2005, section 5.2.1). For face i of p with corner v and normal n, min over q's corners w of n · (w − v) is that
quantity for the edge. With n, v and w in their ranges and the true n inside n's range, `least` of the enclosures
holds the true minimum, and its lower end above zero proves separation.

### 4.2 A disc's lever arm is zero (H5)

Two discs: n = g/|g| with g = c_b − c_a, and the point p = ½(c_a + r_a n + c_b − r_b n). Then
p − c_a = ½(g + (r_a − r_b) n) = ½(|g| + r_a − r_b) n, parallel to n, so (p − c_a) × n = 0; likewise p − c_b.
A polygon and a disc: p = c − (r + ½ s) n, so p − c is parallel to n. The zero is exact for the true geometry, so
`lever_arm`'s exact zero holds the true value whatever the ranges of n and p.

### 4.3 One point's outcome, and the lag (H6, H9, G1, G3)

Let w be the island's velocities, c the row with u = c · w, M the masses and moments, d = M⁻¹ cᵀ/K with
K = c M⁻¹ cᵀ. An impulse j along the normal changes w by j M⁻¹ cᵀ and u by j K, so the closing speed after is
u + j K, and j = (1 + e) max(−u, 0)/K makes it −e u at an approaching point and leaves a separating one alone. The
outcome is f(w) = w + (1 + e) max(−c · w, 0) d.

Take w_t = w_n + δ, |δ_i| ≤ r_i. Write m(x) = max(−x, 0). Since m is monotone and 1-Lipschitz,
m(c · w_t) − m(c · w_n) = −θ c · δ for some θ in [0, 1]. Then f(w_t) − f(w_n) = δ − θ (1 + e) d (c · δ)
= (1 − θ) δ + θ S δ, S = I − (1 + e) d cᵀ: a convex combination of δ and S δ. Each component is at most
max(|δ_i|, |(S δ)_i|) ≤ max(r_i, Σ_j |S_ij| r_j), the `carried` width of declared.py:72, on either side of the clamp
and across it. A closing speed whose range holds zero (CLOSING) is therefore covered, which G1 rests on.

The contact begins at t_c within [t − dt, t] (A4.9). Each velocity at t_c differs from its value at t by at most
|a_i| dt, so the impulse's argument differs by at most Σ_j |c_j| |a_j| dt, the `lagged` width. After the impulse the
bodies keep accelerating for t − t_c, and that change is already in w(t): w_true(t) = w(t) + Δ(w(t_c)), so only the
impulse's argument lags. The places at t differ from those the scene keeps by Δv (t − t_c) ≤ |Δv| dt, the place
widening of solver.py:309-312. The geometry at t_c differs from the step's end by the turn and shift of section 4.4,
covered by `geometric`, and e's radius by `uncertain_e`. The sum of the four parts bounds the difference by the
triangle inequality, the first term with g and e fixed at their true values and the rest at w_n.

The argument follows one feature (the face or the corner the manifold names) back over the lag. Where another
feature could have touched first and left by t, the impulse at t_c acted elsewhere. A sufficient check: every other
feature's separation at t, less the motion section 4.4 bounds for it over the step, stays surely above zero (G3).

### 4.4 How far the normal turns in a step (H10)

A face's normal turns with its body: θ ≤ |ω| dt + ½ |α| dt². A line between two points (two centres, or a corner and a
centre) of length at least L at the step's end, whose ends move by at most δ in total: if δ < L, the angle between
g and g + Δ with |Δ| ≤ δ and |g| ≥ L has sin θ ≤ δ/L, so θ ≤ arcsin(δ/L) ≤ (π/2) δ/L < 2δ/L. If δ ≥ L the bound
2δ/L is at least 2, and widening each component of a unit vector by at least 2 holds every unit vector, so the
widened normal holds the true one whatever the turn. A unit vector turned by θ moves each component by at most the
chord 2 sin(θ/2) ≤ θ, which is the widening `geometry` applies. A disc's surface point moves by r θ along the arc and
by at most that along the chord, the `_shifts` term.

### 4.5 The square's lower end (D1)

`square` forms middle = fl(fl(near²)/2 + fl(far²)/2) and radius = up(up(fl(far²)) − middle). In reals the lower end
is middle − radius ≤ 2 middle − fl(far²) − ulp(far²). The rounding of near² and of the sum leaves middle up to
½ ulp(near²)/2 + ½ ulp(middle) above ½ near² + ½ far², so 2 middle − fl(far²) can exceed near² by up to
½ ulp(near²) + ulp(middle) − (the rounding of far²), and the single ulp of far² subtracted does not cover it when
far² and middle share a binade. The fix builds the range from its ends: lo = fl(near²) rounded down one step unless
TwoProduct shows it exact, hi = fl(far²) rounded up one step likewise, middle = ½(lo + hi), radius =
up(max(hi − middle, middle − lo)), as `restitution._range` does; then middle − radius ≤ lo ≤ near² and
middle + radius ≥ hi ≥ far². After Tier 0's F12 (both ends stored) the square is the range from lo to hi.

### 4.6 Several points: convergence and a proven bound (D8)

The several-point problem with Newton's targets is the linear complementarity problem: find j ≥ 0 with
y = A j + b ≥ 0 and jᵀ y = 0, A = J M⁻¹ Jᵀ, b the closing speeds less their targets. A is symmetric and positive
semidefinite, positive definite where the contact rows are independent. Projected Gauss–Seidel converges for a
symmetric positive definite A (Cryer, SIAM J. Control 9, 385, 1971, projected SOR with ω = 1). For a P-matrix, and so
for a positive definite A, the natural residual r(j) = min(j, A j + b) bounds the error (Mathias and Pang, Linear
Algebra Appl. 132, 123, 1990): ‖j − j*‖∞ ≤ (1 + ‖A‖∞)/c(A) · ‖r(j)‖∞, c(A) = min over ‖x‖∞ = 1 of max_i x_i (A x)_i.
For symmetric positive definite A, max_i x_i (A x)_i ≥ (1/n) xᵀ A x ≥ (1/n) λ_min ‖x‖₂² ≥ λ_min/n when ‖x‖∞ = 1, so
‖j − j*‖∞ ≤ n (1 + ‖A‖∞) ‖r‖∞/λ_min. A proven lower bound on λ_min comes from an interval Cholesky factorisation of
A − σ I with every pivot surely positive (σ then bounds λ_min from below). The impulses' error passes to the
velocities through M⁻¹ Jᵀ. With the passes run until the bound falls below the run's tolerance, the iteration count
follows from the tolerance, and a run that does not reach it within a stated cap refuses under A7.7.

### 4.7 The rigid limit's model error (D9, G4)

A body moved as one ignores the time τ = L/c a push takes to cross it. For a uniform bar after a blow Δv, every point
stays within Δv τ of the rigid motion (A9.14, `physics/oscillation/rigid_limit.py`); for a disc or a box the
bar's bound on the longest chord is an estimate. The number of item 86 is τ/dt: the rigid step is consistent where
τ is small beside dt and beside the time between contacts. At simultaneous contacts the rigid limit has no unique
answer: three equal steel balls in a row struck at one end end with the first two at rest for stiff contacts in
series and with a spread of speeds otherwise (Ceanga and Hurmuzlu, 2001). The model error there is the spread
between the sequential answer and the wave answer, which Tier 9's chains compute.

### 4.8 The rounding counts (H10, D7)

`drift` and `_turn` (declared.py:277-332) carry each bound through at most 20 roundings to nearest of nonnegative
terms: 4 for a body's turn |ω| dt + ½ |α| dt², 4 for its motion, 3 for the ends' sum with a corner's turn, 2 for the
line's length, 1 for the quotient, 1 for r θ and 5 for the slide. With u = 2^-53 the relative error is at most
(1 + u)^20 − 1 < 21 u, inside the growth 2^-48 = 32 u, which covers up to 31 roundings. `_lag` (declared.py:349-355)
rounds |a| dt to nearest, a deficit of at most u |a| dt, which the final `sum_up` covers since one ulp of a sum of
nonnegative terms is at least u times the sum. Both arguments belong on their lines (D7).

## 5. The simulation's checks

A7.12 (scene.py:783-784, 1044-1045, 3784-3785), A7.14 (scene.py:1073-1074, 1083-1084, by the engine's A7.6),
A7.7 (scene.py:1190-1191), A7.13 (scene.py:1254, 2839) and A7.19 (contacts.py:268-276, 317-322, 333-337) raise with
their ids. A7.17's check fails a step when the momentum, the angular momentum or the energy before and after are
surely different (contacts.py:111-128, 422-437): a consistency check in the right direction, since equal ranges can
only be shown to overlap; its registry row should say that, and G4 names the case where the rigid model itself
breaks the energy at e = 1. A7.16's freshness (contacts.py:170-172, 206, 230) is bookkeeping with no failing state.
A7.20's lag acceleration widens a planet's pull by A5.28's bound (contacts.py:339-344). A7.21 records and does not
check (D9). A7.18 and A7.15 are a scene's laws table and its order of operations, with no failing state; their rows
should state it.

## 6. The fix sprints, in order

Each sprint is one change of 5 to 10 minutes for a Haiku worker, a test that fails on `main` and passes after it, and
an Opus review of the proof. Sprints 1 to 7 stand alone; 8 to 11 wait on Tier 0's F12 or on a decision of the
owner; 12 onward wait on the mathematics of `mathematics_advanced.md`. The tests go in `tests/test_tier7_contacts.py`
unless named.

### Sprint 1: ids on every refusal, and the registry says why (D11; A7.2, A7.11, A7.15, A7.18, A7.23, A6.5)

Waits for `docs/project/plans/creative_mode.md` C1 and C2 (`enforce`, `decide`). Each refusal D11 lists becomes one call
`enforce(id, holds, message, error, lift=kind)`, in the form of `creative_mode.md` section 5: `holds` is
`decide(...)` where a range decides the condition (restitution.py:60 decides on `.value` today, and goes to the
ranges), and the plain boolean where a count or a type decides it; the message keeps its words and `enforce` appends
the id; `error` is the line's present class; the kind is the one the table names, by the criterion of
`creative_mode.md` section 2. A line that tests several conditions becomes one call for each. Lines are those of
`main` at c9734071.

| Line | Id | Condition, in e = C (v/u)^(−p) | Kind |
|---|---|---|---|
| restitution.py:58-59 | A7.23 | C > 0 | `HELD`: the critical speed u C^(1/p) has no real value for C ≤ 0 |
| restitution.py:58-59 | A7.23 | u > 0 | `HELD`: (v/u)^(−p) of a negative ratio has no real value |
| restitution.py:58-59 | A7.23 | p ≠ 0 | `HELD`: C^(1/p) |
| restitution.py:58-59 | A7.23 | p > 0 | `INPUT`: a law that rises with speed is computed and proven as the fitted one is; the fit's sign is the model's |
| restitution.py:60-61 | A7.23 | lowest > 0 | `HELD`: the law diverges at v = 0 |
| restitution.py:60-61 | A7.23 | lowest ≤ highest | `HELD`: an empty range of speeds holds no law |
| static.py:32-33 | A7.8, the message naming A6.5 beside it | two axes | `HELD`: the vector's shape (A1.2) |

The worker appends to the statements of A7.2 and A7.11 (engine registry) and A7.15, A7.16 and A7.18 (simulation
registry) one sentence: "No check is possible: " and the reason section 5 or the R4 ruling gives. Each id's
`liftable` slot is left to Tier 7's classification sprint, `creative_mode.md` C14. The test: one parametrised test
calls each refusal and checks that its message ends with the id in parentheses and that its `assumption_ids` is that
id; inside `lifting` with a stub ledger that lifts every id, each `HELD` call still raises and the `INPUT` call
returns False. The review checks each sentence against the code it describes, and each kind against the criterion.

### Sprint 2: the square from its ends (D1, A7.5)

The worker rewrites `square` (impulse.py:98-109) as section 4.5 gives: lo and hi rounded outward one step, the range
built from them. The test: `square(Quantity(1.4809472672281716, DIMENSIONLESS, 3.98978832320273e-10))` has
`Fraction(s.value) - Fraction(s.radius) <= lo_exact ** 2`, lo_exact = Fraction(q.value) − Fraction(q.radius) (on
`main`, false), and the same for 2000 random narrow ranges. The proof is section 4.5. The review checks both ends
and that `square` of an exact quantity is still `q * q`.

### Sprint 3: a disc's face and corner decided by the ranges (D2, A7.3, A7.4)

In `_polygon_disc` (narrow.py:177-198) the worker appends REFERENCE to the manifold's `undecided` when another face's
`beyond` has an upper end at or above the chosen one's lower end, and when either dot product in `_nearer_corner`
has a range holding zero. The test: the box and disc of section 1 give `REFERENCE in m.undecided`, and through
`solver.resolve` an island with `proven` false. The review checks that a disc well inside a face's region stays
undecided-free.

### Sprint 4: two polygons' points decided by the ranges (D3, A7.4)

In `_clipped` (narrow.py:308-314) a corner with `s.value > margin` and `s.lower <= margin` appends TOUCHING to a list
the caller adds to `undecided`; in `_clip` (318-335) an end whose distance's range holds zero, or a crossing dropped
because the gap's range holds zero, appends INCIDENT. The test: D3's case, a 1 m box (`Box(1 m, 1 m)`) at
`Quantity(0.002, DIMENSIONLESS, 0.0005)` with its centre at (0, 0.49915 m), over a 10 m by 1 m floor centred at
(0, −0.5 m); on `main` one point and nothing undecided, after the fix TOUCHING in `undecided`. The review checks the box lying flat
(two surely deep corners) is unchanged.

### Sprint 5: CLOSING keeps one point proven (G1, A7.6, A7.9)

After Sprints 3 and 4, `_solve_island` leaves CLOSING out of `reasons` when the island has one point (solver.py:180).
The test: one disc against a static floor with v_y = 0 ± 0.01 m/s, e = 0.5; the declared range holds the outcome
computed in `Fraction` at v_y = −0.01, 0 and 0.01 m/s, and the island is proven. The proof is section 4.3, second
paragraph. The review checks the convex-combination argument against `proven`'s `carried` line.

### Sprint 6: the reaction's spread on the ranges (D13, A4.3)

The worker adds the reason "an uncertain reaction" to an island's `reasons` when λ has a radius and two moving bodies
touch (solver.py:180-182), so the nominal spread lives inside an estimate. The test: with λ = 1 ± 0.1 two discs meeting
head on give `proven` false. The review checks our universe's islands (λ exact) are unchanged.

### Sprint 7: the tolerances name their derivations (D7, part)

The worker writes on each line the count of section 4.8 (declared.py:298, 352), the hypot bound (narrow.py:36-37:
CPython's `vector_norm` keeps the error below one ulp, the margin covers four), and replaces `16.0 * (len(pattern) +
1) * size * ROUNDING` and `64.0 * (len(active) + 1) ** 3 * ROUNDING` with the factor the estimate's label names ("a
labelled allowance for rounding, no bound": the estimate path carries no proof, as the line states). `LINES` gets
its reason or goes to the owner (For the owner, 5). No test changes; `tools/rigor_audit.py` drops R2 and R3 for
Tier 7. The review checks each count.

### Sprint 8: an estimate's label reaches the bodies (D5, A7.9, A0.27), after Tier 0's labelled estimate type

The worker marks each velocity and place an estimated island writes with Tier 0's labelled-estimate form (the A0.27
form of item 76), naming the island's reasons. The test: a box resting flat on a floor (two points, SEVERAL) leaves
velocities whose label names SEVERAL; a fresh single bounce leaves none. The review checks that a comparison reading
a labelled velocity refuses as item 76 rules.

### Sprint 9: typed bounds (D6, D12), after Tier 0's F12

With both ends stored, `rounding.py`'s floats become `Quantity` upper bounds of their dimension (from 0 to the
bound), `declared.py`'s widths and reaches carry m/s, rad/s, m and rad, and `SpeedLaw.critical_speed` returns the
range over the constants' corners, `value` taking a speed quantity. The test: `declared.proven`'s widths have the
dimensions of their velocities; `critical_speed` of the ice law holds u C^(1/p) at the corners in `Fraction`
(through a 40-digit `decimal` power). The review checks no float crosses a function boundary in `declared.py`.

### Sprint 10: undecided contacts under items 78 and 89 (D4)

Item 89 answers For the owner, 1, as recommended, with item 78's subdivision kept as the first step. REFERENCE and
INCIDENT are solved once per alternative and the hull of the outcomes is declared, proven when each alternative's
solve is; TOUCHING is first decided again on the halves of the step, and where the inputs' own ranges still leave it
open it is solved both ways (no contact, contact) and the hull declared, in every mode. A refusal under A7.3 or A7.4
remains only where an alternative's own solve refuses, the one case with no covering range: that solve's own
`enforce` call raises, or `enforce(id, UNDECIDED, ...)` names the id and A0.11. The test: the cases of Sprints 3 and 4 give hulls that hold the exact outcome of every member
tried in `Fraction`. The review checks the hull of a contact and no contact is the union of the two ranges.

### Sprint 11: the first feature is the one that touched (G3, A7.10, A7.16)

`declared.proven` is reached only when every other corner or face of the pair has a separation at the step's end
above the motion section 4.4 bounds for it; otherwise the reason "another feature may have touched first" is added.
The test: a thin box spinning at 200 rad/s whose corner grazes a floor within one step. The review checks the bound
is the same `drift` the normal uses.

### Sprint 12: the rigid limit's criterion and model error (D9, A7.21), after the owner's decision

Waits for (the pass lane, 2026-10-15): Tier 7's P1 to P3 (the materials recorded and given to Tier 7's bodies), Tier 8's P1
and Tier 9's P8 (materials for their bodies); without them the refusal would stop every contact preset of Tiers 7 to 9.

Per For the owner, 2. With the recommended option: a body with a material carries Δv τ as a widening of each point's
place (proven for a bar, labelled for other shapes), and a contact whose τ/dt or band passes the run's tolerance
refuses under A7.21; a body without a material is refused contact in our universe, recorded in creative mode
(item 81). Item 90 (1) decides For the owner, 2, as recommended. Both refusals are written through `enforce("A7.21",
..., lift=PRECONDITION)` (`rigor_sweep.md`, section 4): lifted, the rigid model is applied outside its regime, its
ranges proven for the model as computed and its model error marked unbounded from that moment (`creative_mode.md`
section 3). The test: a steel disc at a 1 ms step bounces with the band in its place's range; a disc of no material
refuses naming A7.21. The review checks the band against `rigid_limit.blow_bound`.

### Sprint 13: the ice law's model error (D10, A7.23)

`SpeedLaw` gains `model_error`, a labelled standard uncertainty of e or the words "the source prints none"; the ice
law carries the words with the dataset's note, and its HIGHEST the label "an estimate: Paper II's greatest speed".
`restitution()` returns the range with the model error beside it, as `docs/guides/data.md` asks. The test: the ice law's
range names its model error's source. The review checks the dataset text matches the papers' sections cited.

### Sprint 14 onward: several points proven (D8), the passage at several contacts (G4), the operators (G6), A7.11's limit (G5)

D8: the passes run to section 4.6's bound below the run's tolerance, capped, with the interval Cholesky lower bound
on λ_min; this needs the linear algebra of `mathematics_advanced.md` 2.2 and runs as its own series (D8a the
stopping rule and cap, D8b the bound, D8c the label lifted from SEVERAL islands that reach it). G4: the registry names
the indeterminacy with its sources and a preset beside it (Newton's cradle by sequential impulses against Tier 9's
chain). G6: `square` moves to Tier 0, the Jacobian and the linear solve to the linear algebra both tiers import. G5:
A7.11's row states the overlap's growth ½ |a| dt² a step, and the run carries it in the depth it records.

## 7. For the owner

Tier 7's laws are derived correctly: the impulse at a point, the effective mass, the separating axis test, the
restitution law's monotone range, and the single fresh point's declared range, which carries the contact's moment
within the step as a proven width (the model error tier2_4_audit's D12 found missing in Tier 4). The defects are a
square that misses its lower end by a rounding (D1), geometric choices taken on midpoints with nothing flagged (D2,
D3), undecided contacts handled by labelling where items 78 and 89 ask for subdivision and a covering range (D4), an estimate's
label lost on the way to the bodies (D5), bounds held as bare floats (D6), underived allowances and a fixed count of
passes (D7, D8), the rigid limit recorded and not carried (D9), a fitted law without its scatter (D10), and hygiene
(D11 to D13).

Five questions:

1. Item 78 at Tier 7 (D4). Subdivision re-runs the pair's step on halves and helps where the contact's time is open
   (TOUCHING); it cannot narrow ranges that come from the bodies' own start. For the geometric ties (REFERENCE,
   INCIDENT, and TOUCHING itself) a proven answer exists without refusing: solve each alternative and declare the
   hull of the outcomes. The recommendation: the hull for the ties, subdivision then the hull for TOUCHING, a refusal
   naming the id only where an alternative's own solve refuses. Or item 78 as written: subdivide, then refuse.
   Answered by item 89: subdivide, then carry every outcome under the covering range; refuse only where no covering
   range has meaning (Sprint 10).
2. The rigid limit (D9). A body in contact with no material has no τ and so no criterion. Require a material (a
   dataset record of its sound speed) for every body that takes part in contact in our universe, refusing under
   A7.21 otherwise and recording it in creative mode; or keep "rigid by assumption" as a labelled idealisation with
   no number. The recommendation is the first.
3. Several points (D8, G4). Keep the linearised estimate, labelled; or prove the several-point result by section
   4.6 (Cryer's convergence, Mathias and Pang's bound, an interval Cholesky for λ_min), a series of three sprints
   on the linear algebra of 2.2. Separately, the rigid model's own indeterminacy at simultaneous contacts is a model
   error no solver removes; the recommendation is to name it in A7.7 and show it in a preset beside Tier 9's chain.
4. The ice law's scatter (D10). Hatzes, Bridges and Lin (1988) describe the scatter of the runs about the fit and
   print no number in the text read. Record "the source prints none" (section 1 of the sweep allows it, with the
   source), or read the scatter from their figures as a labelled estimate digitised from a figure?
5. The bend of A7.5 (D7). A universe's pushes' lines move by at most 0.1 m. Is that bound a choice of the sandbox's
   range (stated on the line), or should it scale with the bodies' size (a fraction of the largest chord)?

## Pass 1 (2026-10-15)

The window's pass over Tier 7 (`docs/project/plans/archive/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `physics/collision/` (eleven modules), `simulation/presets/tier7.py`, `tier7_billiards.py`, `tier7_ice.py`
and `tier7_universes.py` (22 presets), `docs/notes/tier_notes/tier7.md` (475 lines), `docs/lab/walkthrough/tier7.md` (91 lines),
the guide page `tier7_contacts.html`, `simulation/rigidity.py` and this audit, on `main` at ac5efa0a. Checks run: a
script over the 22 keys (every preset has an explainer and a link from the notes; 10 are absent from the
walkthrough); `Scene.materials()` (four metals: rolled aluminium, Armco iron, mild steel, stainless steel 347); a
count of `set_material` in the Tier 7 presets (none); a search of `viz/` for each Tier 7 Scene call.

What this audit did not cover and the standard asks for:

- Item 90's decisions (3) and (4) have no sprint: the ice law's scatter read off Hatzes, Bridges and Lin's figures as
  a labelled estimate beside "the source prints none" (sprint 13 carries the words alone), and A7.5's bound on how
  far a push's line may move derived from the contact model and the bodies' size in place of 0.1 m (section 7,
  question 5).
- Sprint 12 refuses contact to a body without a material in our universe, and no Tier 7 preset sets one: the
  materials the scene offers are four metals (`rigidity.py:25`), while the presets' bodies are billiard balls, a
  superball, ice spheres, glass and wool (Newton's pendulums), dominoes and the Moon's ground. Sprint 12 would leave
  all 22 presets refused.
- Data: `tier7_billiards.py:26-27` sets a pool ball's radius and mass as literals ("2 1/4 inches", "6 ounces") with
  no source or tolerance; the billiard presets compare nothing with a measurement (no evidence row), while ball–ball
  and ball–cushion restitutions are measured. Newton's restitution ratios enter `NEWTONS_PENDULUMS` with σ unknown
  (Tiers 2 to 4's Pass 1, P4).
- Historical apparatus missing: Coriolis's *Théorie mathématique des effets du jeu de billard* (1835), the theory
  `worlds.md` names for its benchmark world W3.
- The walkthrough covers 12 of the 22 presets.
- `set_material` has no sandbox control (no hit in `viz/`).
- The classification of Tier 7's ids (C14) has no sprint.

### Sprints P1 and P2: the materials the presets need, recorded (item 90 (1)), before sprint 12

P1: a clerk at high effort records, in the dataset `rigidity.py` reads, the density, Young's modulus and Poisson's ratio
(or the bar speed) with source and σ of phenolic resin (billiard balls), polybutadiene rubber (a superball), soda-lime
glass and water ice near 170 K (Hatzes, Bridges and Lin's spheres), each from a handbook or paper read and cited. P2:
the same for wood (the dominoes), lead and wool where Newton's pendulums need them, and lunar regolith for
`BALL_BOUNCES_ON_THE_MOON` where a source gives it ("the source prints none" otherwise). The checkable result: each
record with its page and σ; `Scene.materials()` lists them. The review checks two records against their sources.

### Sprint P3: every Tier 7 preset's bodies given a material, after P1 and P2

The worker sets each body's material in the 22 presets (`scene.set_material`), a body whose real material has no
record named as such in a comment and refused when sprint 12 lands, and each explainer gains the rigid limit's band
the run prints. The test: with sprint 12's check in place, every Tier 7 preset runs to its stop. The review spot-runs
three presets.

### Sprint P4: the ice law's scatter read off the figures (item 90 (3))

The worker reads the scatter of the runs about e = 0.32 u^(−0.24) from Hatzes, Bridges and Lin's (1988) figures,
digitised and labelled as digitised, with how it was read (the figure, the points, the tool), into
`simulation/datasets/ice_restitution.py` beside "the source prints none"; `SpeedLaw`'s model error carries it as a
labelled estimate. The test: `ICE_LAW_BESIDE_CONSTANT_E` prints the model error with its label. The review checks the
digitisation note.

### Sprint P5: A7.5's bound on a line's move, derived (item 90 (4))

The worker replaces the fixed 0.1 m by the bound the contact model gives: a contact point moves within a step by at
most the bodies' relative motion over the step plus the change of the touching feature, |Δv| dt + |ω| r dt for a body
of size r (the worker derives it from section 4.4's normal-turn bound), its derivation on the line, citing A7.5. The
test: `PUSHES_ON_TWO_LINES` runs, and a push whose line moves beyond the bound is refused naming A7.5. The review checks
the derivation against section 4.4.

### Sprint P6: the pool ball from a specification (rule 3)

The worker records the pool ball's diameter and mass from a published equipment specification (the World Pool-Billiard
Association's, 2 1/4 in with its stated tolerance; 5.5 to 6 oz), the tolerance read as a stated maximum, σ = a/√3, and
`tier7_billiards.py` reads them. The test: no literal radius or mass remains in `tier7_billiards.py`. The review checks
the specification's text.

### Sprint P7: billiard restitutions measured (a reading sprint with web access)

The worker records measured ball–ball and ball–cushion restitutions with their σ from a paper read (Mathavan, Jackson
and Parkin, *Proc. IMechE* Part P, 2010, or Marlow, *The Physics of Pocket Billiards*, 1995, with the reading named),
and `DISCS_MEET_OFF_CENTRE` and `THE_BREAK` gain evidence rows: Tier 7's constant e beside each measurement. The test:
each evidence row reads a verdict. The review checks the record's pages.

### Sprint P8: Coriolis's billiards (historical apparatus)

The worker reads Coriolis (1835) for his treatment of the ball's impact without spin, and adds `CORIOLIS_1835`: the
cue ball's straight-line rebound and the angle of the object ball as Tier 7 computes them, beside Coriolis's results in
his notation mapped term by term, the curve that spin adds named as Tier 8's (the coupled effect shown failing). The
test: the run's angles agree with Coriolis's within the ranges. The review checks the mapping.

### Sprint P9: `set_material` in the sandbox

The worker adds a control for `Scene.set_material` beside a body's mass and shape, its choices from
`Scene.materials()`, the rigid limit's band shown in the body's tooltip. The test: a `viz` test sets a material and
reads it back. The review loads `BALL_BOUNCES_BACK` and changes the ball's material live.

### Sprint P10: Tier 7's classification (C14), after sprint 1

The worker sets each A7 id's `liftable` slot with its reason by sprint 1's kinds; A7.21 is liftable as a precondition
(sprint 12) and A7.6's "a contact only pushes" is bent already (`BALL_BOUNCES_HIGHER`, `CRADLE_THAT_GAINS`). The test:
Tier 7's C14 registry test. The review reads each reason.

### Sprint P11: the families of Tier 7 in the notes (item 69)

The worker adds the table "Every topic and its family" (the bounce, contact between shapes, several points, the speed-
dependent restitution, billiards), the six slots each, a preset key or "missing" with its sprint. The checkable result:
every key loads. The review checks the slots.

### Sprints P12 and P13: the walkthrough's missing presets

The worker adds the 10 presets absent from `docs/lab/walkthrough/tier7.md` at the granularity of `EULER_ERROR_GROWS`: P12
`BLOCK_ON_A_FRICTIONLESS_SLOPE`, `NEWTONS_PENDULUMS`, `THREE_RESTITUTIONS`, `ICE_SPHERES_AND_SATURNS_RINGS` and
`ICE_LAW_BESIDE_CONSTANT_E`; P13 `THE_BREAK`, `PUSHES_ON_TWO_LINES`, `GLANCING_HIT_WITHOUT_THE_THIRD_LAW`,
`BALL_BOUNCES_HIGHER` and `CRADLE_THAT_GAINS`. The checkable result: every Tier 7 key appears in the walkthrough. The
review re-runs two presets per sprint against the walkthrough's figures.

### Sprint P14: the explainers and the Measured rows read from runs, after P3

The worker runs the 22 presets and checks every figure in their explainers' moments and in `tier7.md`'s "Measured and
logged" against the output (the materials of P3 change the ranges), fixing each that differs. The checkable result: the
list of keys, each marked checked with the count of figures read. The review re-runs three presets.

### Sprint P15: the presets in vector notation, after Tier 1's P8

As Tier 1's P9: `tier7.py` (49 component-built vectors), then the billiard, ice and universe modules. The test: every
preset's readings unchanged bit for bit. The review reads each changed line.
