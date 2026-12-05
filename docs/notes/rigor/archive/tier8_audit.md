# Tier 8's constraints: the rigour audit

Written 2026-10-14 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 8). It audits `physics/constraints/` on `main` at 757af9c2: `rows.py`, `friction.py`, `contact.py`,
`joints.py`, `constraint.py`, `declared.py`, `within.py`, `budget.py`, `correction.py`, `lohner.py`, `elliptic.py`,
`pendulum.py` and `assumptions.py`, with the simulation code that enforces Tier 8's assumptions
(`simulation/constraints.py`, `simulation/constraint_assumptions.py`, and the `A8.` lines of `simulation/contacts.py`).
`Quantity` belongs to the Tier 0 audit, vectors to the Tier 1 audit, the elementary functions to
`elementary_functions_audit.md`, Tier 7's contact and its rounding helpers (`tier7_collision/rounding.py`) to the
Tier 7 audit; this audit cites them where Tier 8 leans on them. Tier 8's datasets (`simulation/datasets/friction.py`,
`coulomb_repose.py`) belong to the datasets sweep; this audit says where the engine reads them.

Line numbers are those of `main` at 757af9c2. Every check below was run in a scratch session against exact
arithmetic: the inputs' float ends as `fractions.Fraction`, the functions evaluated in 60-digit `decimal` (the
logarithm and the exponential by `Decimal.ln` and `Decimal.exp`, the arctangent and the cosine by their series, the
mean by 60 steps).

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked: whether a decision on a comparison is made by the ranges (owner item
76: true when every member stands in the relation, false when none does, refused otherwise, or a named and labelled
estimate); whether its refusals raise with an assumption id on the line of the check (item 81); whether it is written
in vector notation; whether the law it computes is a named function; whether a truncated model carries its model
error (`docs/guides/data.md`, "A model's own error", item 72); whether each passage from the discrete to the continuous is
named with its criterion and its model error (item 86, `docs/project/plans/discrete_to_continuous.md`); and whether each
tolerance names its derivation (rule 8).

The runs:

- `SaturatingRepose.static_at` against μ∞ − (μ∞ − μ₀) e^(−t/τ) at 3000 random inputs: 1226 failures; with μ₀ = 0,
  1131 of 1583 (D1).
- `ReposeLaw.static_at` (Dieterich's law) against μ₀ + b ln(1 + t/c) at 3000 random inputs, t from 1e-6 to 1e6 s:
  0 failures; the margin of two units in the last place is underived (G7).
- `angle_of_slip` against arctan at both ends of 2000 random coefficients: 0 failures in 4000.
- `direction_range` against g/|g| at the four corners and four random points of 1500 random gap boxes, reaches
  from 1e-15 to 0.69 of the gap: 0 failures in 24000 component checks (H2).
- `simple_period`'s mean M(1, cos(θ₀/2)) and `small_angle_error`'s bounds against the exact mean at 400 random
  amplitudes from 0.01 to 3 rad: 0 failures in 800; the mean's relative width reaches 2.5e-14 (G1).
- `sliding_state(0.5 ± 1 m/s)` returns "sticks" (D2).
- `DistanceJoint.power()`'s dimension: an impulse times a residual is kg m²/s², a work (D10).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the
theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | rows.py:69-136 | u = d · v_b + (r_b × d) ω_b − d · v_a − (r_a × d) ω_a; K = Σ (1/m + (r × d)²/I); K's off-diagonal entry Σ s₁ s₂ (d₁ · d₂/m + (r × d₁)(r × d₂)/I) (A8.4) | holds | the row is one line of J, its impulse acts along Jᵀ, and K = J M⁻¹ Jᵀ entry by entry; the rate and the impulse are written as a dot product and a scalar times a vector, on Quantities |
| H2 | joints.py:461-492 | `direction_range`: \|d_i − d0_i\| ≤ s² \|d0_i\| + s \|t0_i\|, s = T/(\|g0\| − R) (A8.8) | holds | section 4.1; 0 failures in 24000 checks. The rounding of `size − along` is counted relative to the room alone (line 482); where the room is small beside the gap, the subtraction's error is larger than 2^-50 of it. No run reached it (G9) |
| H3 | joints.py:498-512 | det K ≥ (1/m_a + 1/m_b)² for a revolute pair; K⁻¹ by Cramer's rule (A8.14) | holds | each body's term (1/m) 1 + (1/I)(r⊥)(r⊥)ᵀ is positive semidefinite with its smallest eigenvalue at least 1/m, so both eigenvalues of K are at least Σ 1/m; the refusal names A8.14. k12 enters det twice: sound and wider |
| H4 | joints.py:245-299 | the massive pulley's rows n₁ · v₁ − R ω = 0, n₂ · v₂ + R ω = 0, and K₁₂ = −R²/I (A8.27) | holds | section 4.2: with ω counterclockwise, the rim at −R x moves down at R ω and the rim at +R x moves up; row 1 holds the wheel as its body b (+1), row 2 as its body a (−1), each with the arm −R, so K₁₂ = (+1)(−1)(−R)(−R)/I |
| H5 | elliptic.py:15-34; pendulum.py:15-30 | M(a, b) lies in [min b_n, max a_n]; T = 2π √(L/g)/M(1, cos(θ₀/2)) (A8.11) | holds | M is increasing in both arguments and M(a_n, b_n) = M(a, b), so the hull of the iterates' ranges holds M for every input in the box; the loop stops when the bracket stops narrowing, a stopping rule with no tolerance. 0 failures in 400 |
| H6 | pendulum.py:33-43 | T/T₀ − 1 lies between k²/4 and k²/(4(1 − k²)) (A8.11) | holds | T/T₀ = Σ c_n² k^(2n), c_n = C(2n, n)/4ⁿ, c₁² = 1/4 and c_n² decreasing (section 4.3); 0 failures in 400 |
| H7 | within.py:119-125, 128-153; lohner.py:311-354 | \|g/\|g\| − h/\|h\|\| ≤ 2 \|g − h\|/(\|g\| + \|h\|), the line's turn within the step 2 shift/(2 span − reach) | holds as the bound it states | the inequality is Dunkl and Williams's (*Amer. Math. Monthly* 71 (1964), 53-54); \|g\| ≥ span and \|h\| ≥ span − reach give the denominator. The use of the bound rests on the mean pull over the step, a first-order estimate, which A8.8 and A8.21 name |
| H8 | declared.py:490-497 | Euler's stated widening ½ \|a\| dt² rounded down | holds | 0.5 is exact; three multiplications and the factor (1 − 2^-50) give at most (1 + u)⁴ (1 − 2^-50) < 1 |
| H9 | friction.py:146-178; constraint.py:79-87 | the coefficients' checks under each rule of A8.3; the settings' checks | holds, with D11 | each refusal names its id but friction.py:158 and constraint.py:84 (D11). The static coefficient is refused where it may be below zero, the kinetic above the static only where surely above (G10) |
| H10 | lohner.py:1-465 | the QR method: the frame turned by a Householder factorisation of [D Q, generators], columns ordered by reach; the error split into the part along the joints and the part across | holds as the labelled estimate A8.21 states | Lohner's method (Lohner 1987; Nedialkov and Jackson) with D at the nominal state; A8.21 says D is nominal and the pull is taken at its mean. The private float linear algebra duplicates Tier 5's proven enclosure (D13) |
| H11 | simulation/constraints.py:521-526 | friction's heat −P_t (u_start + u_after)/2 (A8.17) | holds where the sliding speed is linear over the step | under a force constant over the step the mean speed is the trapezoid's; a pull that turns within the step leaves an error of the order of the turn, unlabelled (G11) |
| D1 | friction.py:91-103 | the saturating law's static coefficient, its ends two units in the last place outward (A8.24) | defect | μ∞ − (μ∞ − μ₀) e^(−t/τ) cancels for small t/τ: at μ₀ = 0, μ∞ = 0.38267, τ = 0.75112 s, t = 7.15e-5 s it returns [3.6424525187095e-05, 3.6424525187095e-05] against the exact 3.6424525187103e-05. 1226 failures in 3000; 1131 in 1583 with μ₀ = 0. Section 4.4 |
| D2 | friction.py:181-184; contact.py:103-104; declared.py:150-160; simulation/constraints.py:298 | stick or slip decided by the ranges (A8.2) | defect | a range that holds zero decides "sticks": `sliding_state(0.5 ± 1 m/s)` returns "sticks". The stuck row's derivative absorbs the tangent's input spread (declared.py:158: change = −du/K), so the declared range holds rest while a member of the input range that slides at up to 1.5 m/s keeps sliding after the step. The rest counter of A8.24 counts the undecided step as rest. Item 76 asks for a decision by the ranges or a refusal; section 4.6 gives the sound union of both branches |
| D3 | constraint.py:246-276; declared.py:130-162 | the clamps of the passes (A7.6, A8.1) | defect | each clamp (a normal row's total below zero, a friction row's total beyond μ P_n) is decided on nominal values, and the derivative replays that pattern over the whole input box. The pattern holds only where every member of the box clamps alike; no margin is checked. A midpoint decision with no label |
| D4 | constraint.py:26, 279-292 | a sticking point at its ceiling breaks loose (A8.2) | defect | decided on nominal values with LOOSE = 1e-6 m/s and the factor 1 − 1e-12, neither derived (rule 8); item 76 |
| D5 | assumptions.py:92-114; declared.py:35-83 | A8.8, "the ranges a solve declares, estimated" | defect | the label names why the ranges are estimates (the derivative along the nominal run, the mean pull over the step) and leaves out how large the omitted terms can be (rule 1). A proven bound can replace parts of it: the passes' residual on the equality rows by the perturbation lemma (section 4.5), the derivative by an interval Jacobian where the clamp pattern is decided (D3). The turn within the step needs a Taylor model of the step and stays an estimate until one exists. Section 4.5 and "For the owner" |
| D6 | declared.py:55, 215, 309-310, 314-319, 322-332, 439 | the floats' rounding in the estimate; the rows that repeat one another | defect | the growth factors 1 + 16 (P + 1) n u and 1 + 64 (n + 1)³ u, the factors 1 + 2^-45 and 1.0000001, and the pivot threshold 1e-12 name no derivation (rule 8). `_regularised` adds δ = 1e-9 of A's largest diagonal entry and takes the solution of A + δI for that of A, a change of order δ that is counted nowhere |
| D7 | constraint.py:364-381 | `_without_applied` narrows each velocity's declared range by the last force's range times dt over m (A8.8, A8.10) | defect | a narrowing of a range needs a proof that the part removed was added by exactly that term; the docstring argues it, the code assumes it, and the shares 2 dt_r/dt + 2^-40 and 1 − 2^-40 are underived. Proven or removed |
| D8 | constraint.py:260-271, 287; declared.py:155, 195-197, 228-230, 362, 439, 452-453; contact.py:60 | Coulomb's law of friction and Amontons's laws as named functions with their data (rule 5) | defect | the ceiling \|P_t\| ≤ μ P_n is written inline at eleven places. Amontons's independence of the area carries no model error, while Coulomb's own figures give one: art. 44's 74-livre sled slid at 13 livres where 1/9.5 gives 7.8, a cohesion of 1 2/3 livres per square foot (`coulomb_repose.py`, "13 of 74"), read by no code. Rolling is lossless (A8.23) and the idealisation is unnamed; Coulomb's memoir of 1785 measured rolling friction as well |
| D9 | joints.py:173-243, 351-354; correction.py:86-100 | A8.26, "a string over a wheel is inextensible and held taut" | defect | the row is an equality with no clamp, so the string may push: nothing checks the tension. For each leg, Δv = P m⁻¹ u_i with u_i from the tangent point to the body, so a tension is P < 0 (section 4.8). A check is possible: refuse where the impulse's range is surely above zero, naming A8.26 |
| D10 | joints.py:132-139, 356-362, 455-458; assumptions.py:62-69 | A8.5: the joint's power, impulse times residual over the step | defect | `power()` returns P r, of dimension kg m²/s², a work; the registry's bound \|P\| \|r\|/dt is a power. No code calls `power()`; A8.5 has no check |
| D11 | listed in the evidence | every refusal raises with an assumption id on the line of its check | defect | no id in the message: friction.py:158; constraint.py:84 (A8.7 in the comment alone); joints.py:37, 75, 89-91 (A0.11 in the comment alone), 194, 196, 223, 484-486; within.py:147; elliptic.py:22 (A8.11 in the comment alone); pendulum.py:42, 49 (the same); simulation/constraints.py:731, 743 |
| D12 | assumptions.py:20-274; simulation/constraint_assumptions.py:1-85 | each assumption enforced where a check is possible, the registry saying why where none is | defect | A8.1, A8.4, A8.5, A8.6, A8.7, A8.10, A8.13, A8.23, A8.25, A8.28 and A8.29 are kept by construction or are the model itself, and the registry says neither which line keeps them nor "No check is possible:" with the reason. A8.9 is named in the docstring and has no row. The simulation registry's docstring reads "A8.1 to A8.14"; the engine's says A8.25 is the simulation's while its row is the engine's |
| D13 | lohner.py:31-32, 242-462 | a joint island's error in Lohner's turned frame (A8.21) | defect | a private Lohner method in floats beside Tier 5's (`enclosure.py`), which the Tier 5 audit finds proven where D J C is enclosed (its L3). `_mul`, `_matvec`, `_inverse`, `_householder`, `_skew` duplicate linear algebra; GAMMA = 2^-30 holds "for n ≤ 64" and the island's size is checked nowhere; CONDITION = 1e6 and the pivot threshold 1e-12 are underived (rule 8). Tier 8 imports nothing from Tier 5 |
| D14 | joints.py:173-363; pendulum.py:28-30; constraint.py:28; simulation/constraints.py:494 | truncated models carry their model error (item 72); passages from the discrete to the continuous named (item 86) | defect | the massless string (A8.28), the frictionless axle (A8.29), the fixed tangent points (A8.26), the small-angle period returned alone while `small_angle_error` sits beside it, the slop's 10 µm overlap left in every resting contact, and the force P/dt standing for a force that changes within the step (A8.10) carry no model error. Section 5 lists the passages |
| D15 | constraint.py:308; within.py:33-44, 114, 125; declared.py:165-169; joints.py:384-387 | no bare float crosses a function boundary as a physical result (rule 1) | defect | the estimate's machinery passes speeds, lengths, slopes and turns as plain floats with no dimension, under no stated exception (Tier 5's L16 states one for its lists) |
| D16 | constraint.py:246-276; contact.py:93-109 | the rigid body with Coulomb's friction has a solution | defect | Painlevé's paradox (P. Painlevé, *C. R. Acad. Sci.* 121 (1895) 112-115; D. E. Stewart, *SIAM Review* 42 (2000) 3-39): where a sliding point's normal rate answers its own impulse with K_nn − s μ K_nt ≤ 0, the problem has no solution or two. The passes return a result there all the same. A check is possible on the ranges (section 4.7); no assumption names it |
| D17 | simulation/constraints.py:39-40, 662-670 | a body held at rest (A8.19) | defect | STILL = 1e-9 m/s and rad/s is underived (rule 8): `_still` asks the ranges to hold zero and the values to lie within STILL, a second test with a bare tolerance |
| G1 | elliptic.py:15-34 | the mean's width | gap | 2.5e-14 of M at most where a few units in the last place are reachable: each step adds the full ranges of a and b. The same mean is Tier 6's (closed_form_space.py:16-28, Tier 6 D3); one named function belongs below both (operators_inventory.md, line 294) |
| G2 | pendulum.py:22-25 | `physical_period` checks its dimensions at entry | gap | I, m and d enter with no `require`; a wrong dimension surfaces as a result in other units |
| G3 | constraint.py:25-28; correction.py:22; tier7 solver.py:44 | Baumgarte's β = 0.2, the slop 1e-5 m, 4 projection passes, 10 velocity passes | gap | choices taken from box2d-lite with no derivation on their lines. For a linear constraint Baumgarte's step multiplies C by 1 − β, so 0 < β < 2 is stable and β = 1 closes C in one step; the pass counts are free choices whose effect is the residual, declared. The slop is a model error of the place (D14) |
| G4 | lohner.py:218-221 | the frame refused where its skew reaches 0.5 | gap | the factor skew/(1 − skew) is the Neumann series' bound on (QᵀQ)⁻¹ − 1 and holds for every skew below 1; 0.5 keeps it at most 1. The derivation belongs on the line |
| G5 | joints.py:245-285; assumptions.py:219-230 | A8.27, the string does not slip on the wheel | gap | the capstan law T₁/T₂ ≤ e^(μ θ) (Euler 1762, Eytelwein) gives the check with a string-on-wheel coefficient; without one the registry names the limit, a string that grips with any tension ratio |
| G6 | rows.py:139-163; declared.py; lohner.py | vector notation | gap | the derivative, the Newton step and Lohner's frame work on the island's coordinates flattened into float lists, by component; the theory's objects are a matrix over the island's velocities and its products (Tier 1 G8, `mathematics_advanced.md` 2.2) |
| G7 | friction.py:47-61, 187-198 | the repose laws' and the slip angle's margins of two units in the last place | gap | 0 failures in 3000 and 4000, and the worst case of Dieterich's law is about 6 u of the value (section 4.4), above two units in the last place where the value lies just above a power of two. The arctangent rests on the platform's `atan`, whose accuracy no proof covers (the elementary functions audit) |
| G8 | declared.py:130, 237 | the solve's derivative and the geometric spread as named operators | gap | a Jacobian of the solve by forward replay and a projector I − P: named operations of the linear algebra the sweep builds |
| G9 | joints.py:482 | `room = (size − along)(1 − 2^-50)` | gap | the subtraction's rounding is up to an ulp of size, larger than 2^-50 of the room where the room is small; an outward subtraction (`Quantity`) closes it |
| G10 | friction.py:159, 173 | one convention for an assumption's check on overlapping ranges | gap | the static coefficient is refused where it may be below zero, the kinetic above the static only where surely above; Coulomb's oak (μ₀ = μ_k = 0.108) sits on the boundary of the second |
| G11 | simulation/constraints.py:521-526 | friction's heat | gap | the trapezoid's error, of the order of the pull's turn within the step, is unlabelled |

### The tool's 152 findings

`docs/notes/RIGOR_AUDIT.md` lists 152 findings for `physics/constraints`. Ruled: 64 defects, 7 gaps, 81 false
positives.

R1, bare floats (33): 20 defects, 1 gap, 12 false positives.

- The defects are constraint.py:308 (the largest residual, logged as a float; D15); within.py:36, 44, 114, 125,
  declared.py:168, 169 and joints.py:387 (the estimate's floats, D15); lohner.py:237, 343, 344, 345, 369, 370, 375,
  386, 391 (the private Lohner method, D13); friction.py:99 (D1); friction.py:194, 195 (`math.atan` outside the
  mathematics types, the elementary functions audit's).
- The gap is friction.py:57 (G7).
- The false positives: contact.py:157 (the nominal rim, by design; its range is `declared._rim`'s), contact.py:165
  (the spread chooses a warm start, which changes no declared result), correction.py:69 (the projection's nominal
  move, declared by the simulation), declared.py:492 (H8), elliptic.py:44 (π is Tier 1's enclosure, 2.0 exact),
  joints.py:474 (hypot's error lies inside the 4 u allowance of line 491; H2), joints.py:477, 489 (Quantity
  operations), pendulum.py:25, 30, 43, 50 (Quantity operations with exact constants).

R2, tolerances (3): declared.py:331 and lohner.py:431, defects (D6, D13); lohner.py:219, gap (G4).

R3, data (4): declared.py:55, 215, 309 and 439, defects of rule 8 (D6); none is a measured figure.

R4, assumptions (107): 35 defects, 3 gaps, 69 false positives.

- Defects, registry rows (15): A8.1, A8.4, A8.5, A8.6, A8.7, A8.10, A8.13, A8.23, A8.25, A8.28, A8.29 (kept by
  construction or the model itself, the registry silent, D12); A8.2 (D2); A8.11 (its raises lack the id, D11); A8.26
  (D9); A8.27 (G5's check unmade and the limit unnamed).
- Defects, lines (20): constraint.py:26 (D4), 28 (D14), 83 (D11), 183 and 289 (D4), 256 and 265 (D3); contact.py:104
  (D2); friction.py:99 (D1), 184 (D2); elliptic.py:21, pendulum.py:41, 48 (D11); joints.py:88, 222, 483 (D11), 354
  and correction.py:89 (D9); within.py:146 (D11); lohner.py:32 (D13).
- Gaps (3): constraint.py:27 (G3), friction.py:57 (G7), joints.py:273 (G5).
- False positives, registry rows (2): A8.8, whose refusal at declared.py:107 names it in its message, and A8.21,
  whose `LohnerError`s name it in theirs; the tool reads a comment on the check's line.
- False positives, lines (67): comments marking where an assumption acts, with no check to make on that line:
  constraint.py:101, 102, 179, 180, 230, 248, 252, 260, 353, 355, 358, 405; contact.py:41, 42 (the raise is inside
  `checked_restitution` and names A7.6), 44, 71, 74, 79, 80, 82, 84, 86, 106, 117, 135, 136, 156; declared.py:64, 104, 264, 276, 298, 307, 379, 381, 384, 385, 406, 480, 485; friction.py:14, 15, 16, 121
  (the refusal on lines 123-126 names A8.3 and A8.24), 138, 164, 171; joints.py:84, 100, 105, 150 (a slack rope gets
  no row, A8.13 by construction), 227, 228, 237, 279, 295, 416; lohner.py:195, 348 (the message names A8.21);
  rows.py:40, 44, 47, 48, 49; within.py:97, 123 (the message names A8.8), 150.

R5, duplicates (5): 3 defects, 2 gaps. declared.py:172 `_dot`, lohner.py:282 `_pushes` and 295 `_rates` are private
linear algebra (D13, G6), defects; declared.py:130 `derivative` and 237 `geometric` are the solve's Jacobian and a
projector, gaps (G8). The tool lists none of lohner.py's `_mul`, `_matvec`, `_inverse` or `_householder`, which
D13 counts.

## 3. Dimensions, vector notation and named laws

Dimensions are checked at every Quantity operation and at entry where `require` stands: the coefficients, the
anchors, the lengths and radii of the joints, the pendulum's length and pull, the mean's arguments. They are lost in
the estimate's float machinery (D15), in `lohner.py` (plain floats in SI units by comment), in `budget.py`
(`StepTerms`, plain floats in SI units by its docstring) and in `physical_period` (G2). A8.5's `power()` returns a
work (D10).

Vector notation holds in the solve: a row's rate is d · v + (r × d) ω, an impulse changes v by (s P/m) d, a rim is
(side R) n, the pulley's legs are differences of places and their directions a scalar times a vector. The estimate
leaves it: `kicks` and `coefficients` take components, and the derivative, the Newton step and Lohner's frame work on
float lists over the island's coordinates (G6). `direction_range` builds d0 and t0 from components and casts the
result to a `Vector`; d0 = g0/|g0| and t0 = k × d0 are the vector forms, and the radius s² |d0| + s |t0| is a
component-wise absolute value, a named operation the vector type lacks.

Named laws: the row's rate and K (`rows.rate`, `inverse_effective_mass`, `coupling`), Cramer's rule
(`block_inverse`), the pendulum's period and its small-angle limit (`simple_period`, `physical_period`,
`small_angle_period`, `small_angle_error`), the arithmetic-geometric mean, the repose laws (`ReposeLaw`,
`SaturatingRepose`), the slip angle (`angle_of_slip`), Baumgarte's bias (`correction.bias`, which `prepare` does not
call: each joint writes −β C/dt again). Coulomb's ceiling and Amontons's laws are absent as functions (D8).

## 4. The proofs the sprints rest on

### 4.1 The line's turn (H2)

Let g = g0 + Δ with |Δ_i| ≤ r_i, d0 = g0/|g0|, t0 = k × d0, R = Σ |d0_i| r_i, T = Σ |t0_i| r_i. Then
g · d0 = |g0| + Δ · d0 ≥ |g0| − R and |g · t0| = |Δ · t0| ≤ T. Where |g0| − R > 0, the angle a between g and g0
has tan a ≤ s = T/(|g0| − R). With d = g/|g| = cos a d0 + sin a t0 (sin a signed),
|d_i − d0_i| ≤ (1 − cos a) |d0_i| + |sin a| |t0_i|. For |a| < π/2, 1 − cos a = sin²a/(1 + cos a) ≤ sin²a ≤ tan²a,
so |d_i − d0_i| ≤ s² |d0_i| + s |t0_i|. The code refuses s ≥ 1 by falling back to the quotient's range.

### 4.2 The pulley's rows (H4)

Place the wheel's centre at the origin. With ω counterclockwise, the rim point −R x moves with ω k × (−R x) = −R ω y,
down; the rim point +R x moves up at R ω. The left leg runs from (−R, 0) down to body 1, so its length grows at
n₁ · v₁ and the string pays out from the left rim at R ω: n₁ · v₁ = R ω. The right leg shortens at R ω:
n₂ · v₂ = −R ω. Row 1 has body 1 as a with the direction −n₁ and the wheel as b with the arm −R:
−(−n₁ · v₁) + (−R) ω = n₁ · v₁ − R ω. Row 2 has the wheel as a with the arm −R and body 2 as b along n₂:
−(−R ω) + n₂ · v₂. The shared wheel gives K₁₂ = s₁ s₂ (r₁)(r₂)/I = (+1)(−1)(−R)(−R)/I = −R²/I. Eliminating the rows
for two hanging bodies gives a = (m₁ − m₂) g/(m₁ + m₂ + I/R²), Atwood's machine with a massive wheel.

### 4.3 The small-angle bounds (H6)

T = 4 √(L/g) K(k) and K(k) = (π/2) Σ c_n² k^(2n) with c_n = C(2n, n)/4ⁿ, so T/T₀ − 1 = Σ_{n≥1} c_n² k^(2n).
c_(n+1)/c_n = (2n + 1)/(2n + 2) < 1, so c_n² ≤ c₁² = 1/4 for n ≥ 1, and
k²/4 ≤ T/T₀ − 1 ≤ (1/4) Σ_{n≥1} k^(2n) = k²/(4 (1 − k²)).

### 4.4 The repose laws without cancellation (D1, G7)

Write the saturating law as μ_s(t) = μ₀ + (μ∞ − μ₀) E, E = −expm1(−t/τ) ∈ [0, 1). Every term is at least zero.
The rounding budget, u = 2^-53, to first order: t/τ, u; expm1 at −x has condition x e^(−x)/(1 − e^(−x)) ≤ 1, so the
quotient's error passes as at most u; the platform's expm1, at most one unit in the last place, 2u; the difference
μ∞ − μ₀, u; the product, u; the sum of two terms at least zero, u. The relative error is at most 6u of the value, and
6u v < 6 ulp(v) since ulp(v) > u v for a normal v. Eight units in the last place outward hold it with the second
order. Dieterich's law has the same budget with log1p in place of expm1 (condition x/((1 + x) ln(1 + x)) ≤ 1). The
margins hold while the platform's expm1 and log1p keep within one unit; the elementary functions audit's enclosures
replace that hypothesis when they land.

### 4.5 The passes' residual on the equality rows (D5)

For rows with no clamp (the joints'), the exact solution of the velocity problem at the solve's geometry is
w* = w + M⁻¹ Jᵀ λ with A λ = t − J w = −r, A = J M⁻¹ Jᵀ, r the residual after the passes. So
|w* − w| ≤ |M⁻¹ Jᵀ| |A⁻¹ r|. Let X be an approximate inverse of the nominal A (exact, in `Fraction`, for an island of a
few dozen rows) and E = 1 − X A over the ranges of A. If ‖E‖∞ < 1, then ‖A⁻¹‖∞ ≤ ‖X‖∞/(1 − ‖E‖∞) and
A⁻¹ r ∈ X r ± ‖X‖∞ ‖E‖∞ ‖r‖∞/(1 − ‖E‖∞) (the perturbation lemma; A. Neumaier, *Interval Methods for Systems of
Equations*, Cambridge 1990, section 4.1). This replaces `unfinished`'s float Newton step, its regularisation and its
growth factor for joint islands. For contacts and friction the same bound holds once the active set is decided by the
ranges (D3): a clamp whose range of totals lies on one side of its bound for every member of the box.

### 4.6 Stick or slip undecided (D2)

Under A8.3 in our universe, a point's friction impulse lies in [−μ_s P_n, μ_s P_n] whether it sticks or slides. Where
the sliding speed's range holds zero and reaches beyond it, the row is solved as now and its derivative column is
replayed as a clamped row (the change independent of the rate), so the tangent's input spread passes through the solve
unabsorbed; the branch gap (μ_s − μ_k) P_n along the row's kick is added, as `declared._broke_loose` adds it for a
point at its ceiling. Each branch's true velocity then lies in the declared range: a member that slides keeps a
tangential speed no larger than its input speed, which the carried spread holds; a member that sticks ends at the
nominal stuck rate, inside the range; the impulse's two values differ by at most the branch gap. The rest counter of
A8.24 counts a step as rest only where the range decides "sticks" surely (the speed's range within the rounding of
zero at both ends of the step).

### 4.7 Painlevé's condition (D16)

For one sliding point with sliding sign s, the friction impulse is −s μ_k P_n, and the normal rate's change per unit
of normal impulse is a = K_nn − s μ_k K_nt, K_nt = c_n · M⁻¹ c_tᵀ. The normal problem u + a P_n ≥ 0, P_n ≥ 0,
P_n (u + a P_n) = 0 has one solution where a > 0; where a < 0 and u < 0 it has none, and where a < 0 and u > 0 it has
two (Stewart 2000, section 5). The check: where a's range lies above zero the point is solvable; where it lies at or
below zero the step is refused naming the new assumption; where it straddles zero, refused (item 76). A disc on a
floor has K_nt = 0, its arm lying along n. A uniform rod sliding on its end has a = (1/m)(1 + 3 cos²θ − 3 μ_k sin θ
cos θ) in the sign that leans it further, zero where μ_k = (tan²θ + 4)/(3 tan θ), whose least value is 4/3 at
tan θ = 2: the classical example.

### 4.8 The pulley's tension (D9)

For leg i, the row moves body i by Δv_i = P m_i⁻¹ u_i, u_i the unit vector from the tangent point to the body. The
string's tension pulls the body toward the tangent point, along −u_i, so a tension is P < 0 in the row's sign and a
push is P > 0. With the massive wheel, both rows keep that sign. The check refuses where the impulse's range lies
above zero (the string surely pushes) and declares "slack" where it straddles zero.

## 5. The passages from the discrete to the continuous (item 86)

| Passage | Where | The criterion | The model error | State |
| --- | --- | --- | --- | --- |
| An impulse over a step standing for a force through the step (A8.10) | simulation/constraints.py:494 | dt against the time the force takes to change, \|F_n − F_(n−1)\|/\|F_n\| | the force's change over the step, read from two successive steps | unnamed, uncarried (D14) |
| Positions corrected toward the constraint manifold by a finite number of passes (A8.7) | correction.py:25-46 | the violation's range after the passes | the remaining \|C\|, declared by the simulation | named; the remainder declared |
| A rope of rigid links standing for a continuous chain or a slinky | tests/test_tier8_falling_chain.py | the link length against the chain's length (40 links); the links' rigidity against the wave's time | Tier 9's dispersion row ((ka)²/24) and A5's infinite speed of the push | the test fails as written, by design; the criterion is computed nowhere |
| A massless string standing for a light one (A8.28) | joints.py:228 | m_string/(m₁ + m₂) | the first omitted term of Atwood's acceleration: the string's mass in the denominator and the legs' unbalanced weight λ(ℓ₁ − ℓ₂) g in the numerator | uncarried (D14) |
| The pendulum's stepped run against its continuous period | pendulum.py; Tier 5's integrator | dt/T | the integrator's truncation (A5.6) | named in Tier 5 |
| A coefficient of friction as the average of many asperity junctions (Bowden and Tabor) | friction.py | the number of junctions in the contact | the coefficient's scatter, the datasets' σ | carried as data where the source prints σ |

## 6. The simulation's checks

`simulation/constraints.py` enforces A8.17 to A8.22 and A8.25 by its branches and records: the heat (H11, G11), the
held stretch (A8.19, with STILL, D17), the error frame and its fallback on `LohnerError` (A8.22, H10), the corner
release (A8.25). Its refusals at lines 731 and 743 lack ids (D11); line 207 names A7.5. The rest counter of A8.24
(line 298) counts an undecided step as rest (D2). The bend of A8.3 (lines 738-797) checks every pair of the friction
table under the new rule, its refusal carrying the pair's names and A8.3.

Where Tier 8 leans on Tier 5's Lohner machinery: nowhere in the code. `lohner.py` reimplements the QR method in
floats with D at the nominal state, while Tier 5's `enclosure.py` advances a set by an enclosed D J C and the Tier 5
audit finds its advance proven (L3), with open sprints L1s (the quotient rule), L2s (underflow), L3s (scales), L4s (a
refused advance), L5s (`_strayed`'s factor), L6s (the 4096-term hypothesis), L7s (derivations on the lines) and L8s
(the proof tested in exact arithmetic). Sprint 16 below moves Tier 8's frame onto that enclosure once L2s to L6s
land; the interval D for a joint island comes from the rows' ranges (`direction_range`, `wide`), which H2 proves.

## 7. The fix sprints, in order

Each sprint is one change of 5 to 10 minutes for a Haiku worker, a test that fails on `main` and passes after it, and
an Opus review of the proof. Sprints 1 to 8 are independent of the rest of the sweep; 9 to 15 touch the solve and run
in order; 16 to 18 wait on other tiers' sprints. Tests go in `tests/test_tier8_constraints.py` unless named.

### Sprint 1: assumption ids on every refusal (D11)

Waits for `docs/project/plans/creative_mode.md` C1 and C2 (`enforce`, `decide`). Each refusal D11 lists becomes one call
`enforce(id, holds, message, error, lift=kind)`, in the form of `creative_mode.md` section 5: `holds` is
`decide(...)` where a range decides the condition, and the plain boolean where a setting or a type decides it; the
message keeps its words and `enforce` appends the id; `error` is the line's present class; the kind is the one the
table names, by the criterion of `creative_mode.md` section 2. A line that tests two conditions becomes one call for
each. Lines are those of `main` at c9734071.

| Line | Id | Condition | Kind |
|---|---|---|---|
| friction.py:157-158 | A8.3 | a rule of friction by name | `HELD`: a setting that names no rule |
| constraint.py:83-84 | A8.7 | a position correction by name | `HELD`: a setting that names no method |
| joints.py:36-37 | A8.15, or the id the review agrees | an anchor on a body or at a place, one of the two | `HELD`: no anchor to compute from |
| joints.py:74-75 | A8.15, or the id the review agrees | a joint's length L ≥ 0 | `HELD`: \|d\| = L has no solution for L < 0, a law with no outcome |
| joints.py:88-91, 484-486 | A0.11 | the anchors apart, by `decide` | `HELD`: no line to pull along; `holds` is `UNDECIDED` where the range of the distance holds zero |
| joints.py:193-194 | A8.26 | a string's length at least zero | `HELD`, as joints.py:75 |
| joints.py:195-196 | A8.26 | a pulley's radius above zero | `HELD`: the legs are built from the tangent points of a circle of that radius; the review confirms against the construction |
| joints.py:222-223 | A0.11 | each end off its tangent point, by `decide` | `HELD`: the leg's direction divides by its length |
| within.py:146-147 | A8.8 | the normal's turn within the line's room | `HELD`: Dunkl and Williams's bound on the turn uses it |
| elliptic.py:21-22 | A8.11 | the arithmetic-geometric mean of two positive numbers | `HELD`: the mean's proof of convergence uses positivity |
| pendulum.py:41-42 | A8.11 | k² < 1 | `HELD`: K(k) diverges at 1 (`creative_mode.md` section 2) |
| pendulum.py:48-49 | A8.11 | 0 < θ₀ < π | `HELD`, as pendulum.py:42 |
| simulation/constraints.py:730-731 | A7.7 | a solver by name | `HELD`: a setting that names no method |
| simulation/constraints.py:742-743 | A8.3 | a rule of friction by name | `HELD`, as friction.py:158 |

Each id's `liftable` slot is left to Tier 8's classification sprint, `creative_mode.md` C14. The test: one
parametrised test calls each refusal and checks that its message ends with the id in parentheses and that its
`assumption_ids` is that id; inside `lifting` with a stub ledger that lifts every id, each call still raises. The
review checks each id against its registry statement and each kind against the criterion.

### Sprint 2: the registry says what keeps each assumption (D12)

In `physics/assumptions/tier8.py` the worker adds to A8.1, A8.4, A8.5, A8.6, A8.7, A8.10, A8.13, A8.23,
A8.25, A8.28 and A8.29 either "Kept by construction at <module.function>:" with the line's role, or "No check is
possible:" with the reason (A8.28: the string's mass is the model; A8.29: the axle's torque is the model). The
docstrings' id lists are made true (A8.25 is the engine registry's; the simulation's covers A8.12, A8.15 to A8.20 and
A8.22); A8.9 is removed from the docstring until its scene exists. The test: `tests/test_tier8_assumptions.py` asserts
every row's statement holds "Kept by construction" or "No check is possible" or names a function that raises with its
id.

### Sprint 3: the saturating law without cancellation (D1, G7)

At friction.py:99 the worker writes `self.mu0 + (self.mu_inf - self.mu0) * -math.expm1(-rest / self.tau)` and widens
both repose laws' ends by eight units in the last place, citing section 4.4 on the line. The test, in
`tests/test_tier8_repose.py`: `SaturatingRepose(0.0, 0.38266870996385716, 0.7511206692648157).static_at(7.1499224282227e-05)`
holds the exact value computed with `Decimal.exp` at 60 digits (on `main`, false), and 500 random inputs with μ₀ = 0
hold theirs. The review checks the budget of section 4.4.

### Sprint 4: a joint's power as a power (D10, A8.5)

`power(dt)` returns P r/dt in watts on all three joints (joints.py:132, 356, 455); the registry's A8.5 says "its
power, P r/dt, agrees with zero within |P| |r|/dt" and names the readings that compare it. The test: the power of a
disc on a distance joint has the dimension of a watt. The review checks the dimension.

### Sprint 5: the string held taut (D9, A8.26)

After the solve, `PulleyJoint` checks each leg's impulse (section 4.8): where its range lies above zero it raises
naming A8.26 ("the string would push"); where it straddles zero, the island record carries "slack undecided". The
test, in `tests/test_tier8_pulley.py`: a pulley whose two bodies are thrown toward the wheel faster than they fall
raises with A8.26. The review checks the sign against section 4.2.

### Sprint 6: stick or slip undecided carried as both branches (D2, A8.2, A8.24)

Item 89 answers For the owner, 2: the step is first subdivided and decided again on the narrower ranges (after Tiers
2 to 4's Sprint 13 lands the subdivision for contact); where the inputs' own ranges still leave stick or slip open,
both branches are carried as below, in every mode, and nothing refuses naming A8.2. `sliding_state` returns a third state, "undecided", where the speed's range holds zero and its value lies outside the
rounding of zero; `Friction.coefficient` gives μ_s for it; `declared.derivative` replays an undecided friction row as
clamped; `declared._broke_loose` adds the branch gap for it; the rest counter (simulation/constraints.py:298) counts
only a surely sticking step. The proof is section 4.6. The test: a block on a level steel floor with the velocity
0.005 ± 0.01 m/s declares, after one 1 ms step, a range that holds the step of the member at 0.015 m/s sliding under
μ_k = 0.57 (on `main`, false).

### Sprint 7: Painlevé's paradox refused (D16)

A new assumption, A8.30, "a sliding point's normal problem has one solution", registered with section 4.7's
statement, its source and its test. `ContactConstraint.prepare` computes a = K_nn − s μ_k K_nt for each sliding row on
the ranges and raises naming A8.30 where its range reaches zero or below. The test: Painlevé's rod (a uniform rod of
length 1 m at tan θ = 2 to a floor, its lower end sliding in the sense that leans it further, μ_k = 1.5) raises;
the same rod at μ_k = 0.3 runs. The review checks the sign of K_nt against section 4.7's convention.

The check, written through `enforce` (`rigor_sweep.md`, section 4), does not fit one kind, and waits on question 3.
Where a < 0 and u < 0 the normal problem has no solution: a law with no outcome, `HELD` by `creative_mode.md` section
2, so the refusal stands in creative mode as well, against question 3's "record it in creative mode". Where a < 0 and
u > 0 it has two: a branch, which item 89 covers by carrying both outcomes in place of the refusal. Where a's range
holds zero, a member may have no solution, so no covering range has meaning and `holds` is `UNDECIDED`.

### Sprint 8: the pendulum's entries (G2, D14)

`physical_period` requires I in kg m², m in kg, g in m/s², d in m, each refusal naming A8.11; `small_angle_period`
returns T₀ with its model error from `small_angle_error` at a stated amplitude, or is renamed the limit it is and
called only beside that error. The test: a wrong dimension raises; the small-angle period at 5° carries the bound of
`small_angle_error`.

### Sprint 9: the break loose decided by the ranges (D4, A8.2)

`_broke_loose` (constraint.py:279-292) decides "moving" where the rate's declared range excludes zero and "at its
ceiling" where the impulse's range reaches μ_s P_n's; LOOSE and 1 − 1e-12 go. The test: a block held at μ_s P_n by a
push 1e-9 N below the ceiling stays stuck; one 1e-9 N above breaks loose.

### Sprint 10: the estimate's rounding factors derived (D6)

The growth factors at declared.py:55, 215, 309 are replaced by Tier 5's `gamma(n)` (`enclosure.py:35`) with n the
length of the longest sum of products, rounded up (the Tier 5 audit's L6s); 1.0000001 and 2^-45 become `up(...)` calls;
the pivot threshold names its derivation or the rank is decided by an interval elimination. The test: a stack of
three boxes runs with the declared widths no narrower than before.

### Sprint 11: `_without_applied` proven or removed (D7, A8.8, A8.10)

The worker writes the proof (the integrator's widening term at tier5 that adds |F|'s range dt/m, read from its line)
in the docstring with the line it rests on, or removes the narrowing; the test runs the held-block test with and
without it, and the declared range holds the run at dt/2 in both.

### Sprint 12: Coulomb's ceiling named, Amontons's model error read (D8)

A function `coulomb_ceiling(mu, normal_impulse)` in friction.py returns μ P_n as a Quantity, used at every site D8
lists. The registry's A8.1 adds Amontons's independence of the area and its model error: the cohesion Coulomb
measured, read from `coulomb_repose.py`'s "13 of 74" record, carried as a labelled estimate beside μ_k for oak on oak.
A8.23 adds the named limit "rolling is lossless; rolling friction is absent". The test: the ceiling's dimension and
range; the oak's model error read from the dataset.

### Sprint 13: the model errors of the pulley and the slop (D14)

The registry's A8.28 carries the first omitted term of section 5's row (the string's mass and the legs' weight), as a
labelled estimate where a scene sets the string's mass and refused as unknown where it sets none; the slop's overlap
is added to each resting contact's declared place as its model error (A8.7). The test: Atwood's preset declares the
string's term where the scene sets 1 g of string.

### Sprint 14: A8.8's label sized (D5)

The registry's A8.8 and the island record name each estimated part and its size: the derivative's second order
estimated by the difference of the derivative at the box's two ends along each input, and the turn's from a re-run
at dt/2 (Richardson's estimate, A5.6). The test: the record of a swinging bob holds both numbers.

### Sprint 15: the passes' residual proven on the joints (D5, section 4.5)

`declared.unfinished` for an island of joint rows alone computes X = A⁻¹ in `Fraction`, E = 1 − X A over A's ranges,
and the bound of section 4.5, refusing (A8.8) where ‖E‖∞ ≥ 1. The test: a bar pinned at its end, run with 3 passes,
declares a residual part that holds the exact solution of its rows, computed in `Fraction`.

### Sprint 16: Lohner's frame on Tier 5's enclosure (D13, A8.21), after the Tier 5 audit's L2s to L6s

`lohner.py`'s private QR goes; a joint island's error is advanced by Tier 5's `enclosure` with D enclosed over the
set from the rows' ranges. A series of three sprints: the interval D; the call; the removal of the float copy and its
tests' re-baselining. A8.21 then states a proven range.

### Sprint 17: one arithmetic-geometric mean (G1), with the Tier 6 audit's Sprint 5

The mean moves to a mathematics module below Tiers 6 and 8, with Tier 8's stopping rule and the iterates' ranges
narrowed by Tier 0's square root; both tiers call it.

### Sprint 18: the matrix type (G6, G8, D15), after `mathematics_advanced.md` 2.2

The derivative, the Newton step and the projector are written on the matrix type, with dimensions; the float lists go.

## 8. What the review of each sprint checks

The proof cited on the changed line; a test that fails on `main`; the ids in every new message; `tools/style.py scan`
at 0 hits; no new bare tolerance.

## 9. For the owner

Tier 8's laws are derived correctly. The rows, K and its couplings, the revolute block's determinant, the pulley's
rows with and without a massive wheel, the line's turn, the pendulum's period by Gauss's mean and its small-angle
bounds all checked out against their derivations and against exact arithmetic (0 failures in 24800 checks). The
defects are a law whose range misses its value through cancellation (D1); stick or slip, and the clamps of the passes,
decided on values where item 76 asks for the ranges (D2 to D4); the solve's ranges labelled estimates without their
size (D5), with underived factors and an unproven narrowing (D6, D7); Coulomb's law unnamed and Amontons's model error
unread (D8); a pulley string that may push (D9); a power that is a work (D10); Painlevé's paradox unseen (D16); and
the hygiene of ids, registry, tolerances and floats (D11 to D15, D17).

Three questions:

1. The solve's ranges (D5). The proven route has three stages: (a) the label states each estimated part and its size
   (Sprint 14; cheap); (b) joint islands proven, by the perturbation lemma on the residual and an interval Jacobian of
   the solve, with contacts and friction labelled (Sprints 15 and 16; a sprint series); (c) contacts and friction
   proven as well, by certifying the active set on the ranges and a Taylor model of the step for the turn within it
   (large: a verified solver of the complementarity problem). The recommendation is (a) now and (b) after Tier 5's
   Lohner sprints; (c) waits for the restructuring.
2. Stick or slip undecided (D2). Three answers: carry both branches (Sprint 6: sound, wider ranges on the tangent);
   subdivide the step and decide again on the narrower ranges, as item 78 rules for contact; refuse naming A8.2. The
   recommendation is both branches as the default, the subdivision added after item 78's contact sprint lands.
   Answered by item 89: subdivide first, then carry both branches under the covering range; no refusal naming A8.2.
3. Painlevé's paradox (D16). Refuse naming A8.30 in our universe and record it in creative mode (item 81), with a
   preset of Painlevé's rod that shows the refusal; or resolve it by a compliant contact (Tier 9's springs), which
   changes the model. The recommendation is the refusal and the preset, with the compliant contact named as the
   model that resolves it.

## Pass 1 (2026-10-15)

The window's pass over Tier 8 (`docs/project/plans/archive/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `physics/constraints/`, `simulation/presets/tier8.py` and `tier8_history.py` (23 presets),
`docs/notes/tier_notes/tier8.md` (1176 lines), `docs/lab/walkthrough/tier8.md` (70 lines), the guide page
`tier8_constraints.html`, `simulation/datasets/galileo.py` and this audit, on `main` at cce0511e. Checks run: a script
over the 23 keys (every preset has an explainer and a link from the notes; 16 are absent from the walkthrough); counts
of evidence rows and `set_material` per preset module (`tier8.py` has no evidence row; neither module sets a
material); `tier8.md` searched for "model error" (no hit) and for Painlevé (no hit); a search of `viz/` for each
Tier 8 Scene call.

What this audit did not cover, or left open where an owner item has since decided:

- Item 91 (2) decides the solve's third stage: contacts and friction proven with Tier 7's solve of item 91 (1)
  (projected Gauss–Seidel, Cryer's convergence, Mathias and Pang's bound). Section 9, question 1, left stage (c) to
  the restructuring, and no sprint carries it. A friction row breaks the hypothesis the bound needs: a contact
  problem with Coulomb friction, written with a polyhedral cone, has a matrix that is no longer symmetric positive
  definite, so Cryer's theorem and Mathias and Pang's bound reach the frictionless rows alone.
- Item 91 (3) asks for a preset and its lesson beside Painlevé's refusal; sprint 7 builds the refusal, and `tier8.md`
  never names Painlevé. Section 4.7's case of two solutions (a < 0, u > 0) is a branch item 89 covers by carrying
  both outcomes, and no sprint builds it.
- Item 90 (1) gives every body in contact a material, and Tier 7's sprint 12 refuses contact to a body without one;
  no Tier 8 preset sets a material, so the blocks, ladders, discs and the cue ball of all 23 presets would be refused.
- Section 5's passages left uncarried: the impulse over a step standing for a force (A8.10, "unnamed, uncarried");
  the rope of links standing for a chain (Tier 9's (ka)²/24, uncarried at Tier 8).
- Model errors (item 72): `tier8.md` names none; Amontons's law and the constant coefficient are truncated models of
  the dependence of μ on speed, load and time at rest (Coulomb's own repose table shows the last).
- Data: the base presets of `tier8.py` compare with no measurement while `simulation/datasets/friction.py` holds
  measured coefficients; folio 116v's table height, 828 punti, is "Drake's reading, quoted and unverified"
  (`historical_presets.md:61`, `galileo.py:26-31`).
- The walkthrough covers 7 of the 23 presets.
- `add_contact_spring` has no sandbox control (no hit in `viz/`).

### Sprint P1: the materials of Tier 8's bodies (item 90 (1)), after Tier 7's P1 and P2, before Tier 7's sprint 12

The worker sets a material on every body in contact in the 23 presets, from the records Tier 7's P1 and P2 build
(steel, wood, rubber, phenolic resin; the cloth of a billiard table recorded beside them where a source gives its
properties). A body whose real material has no record is named so in a comment. The test: with Tier 7's sprint 12 in
place, every Tier 8 preset runs to its stop. The review spot-runs three presets.

### Sprint P2: friction's rows and the proof's hypothesis (item 91 (2)), after Tier 7's D8 series

The worker states in A8.8's registry entry and in section 4 of this audit which rows Tier 7's proven solve reaches: the
normal rows of frictionless contacts and the joints' equality rows, whose matrix is symmetric positive definite. The
friction rows are carried under A8.8's sized label (sprint 14) until a proof for the nonsymmetric problem is built. The
test: a frictionless stack of three boxes solved by Tier 7's solver reports a proven bound on every impulse, and the
same stack with friction reports the label. The review checks the hypothesis of Mathias and Pang's bound (a P-matrix)
against the rows.

### Sprint P3: the friction problem's proof, scoped (item 91 (2); a reading sprint for Opus)

An Opus sprint reads the literature on verified solutions of the frictional contact problem (Stewart, *SIAM Review* 42,
2000; the error bounds of Chen and Xiang for P-matrix linear complementarity problems, *Math. Program.* 106, 2006) and
writes in section 4 of this audit the conditions under which a proven bound on frictional impulses exists, with the
sprints that would build it, or the reason none applies. The checkable result: the section. The review checks each
citation.

### Sprint P4: Painlevé's two solutions carried (item 89), after sprint 7

Where section 4.7's a < 0 and u > 0, the normal problem has two solutions. The worker carries both, the sliding point's
normal impulse zero and positive, under the range that covers them (item 89), in every mode; the refusal of sprint 7
stays for a < 0, u < 0 and for a's range holding zero. The test: Painlevé's rod at a state with u > 0 declares a range
that holds both outcomes' next states. The review checks the sign of u against section 4.7.

### Sprint P5: Painlevé's rod as a world, with its lesson (item 91 (3)), after sprint 7

A preset `PAINLEVES_ROD`: a uniform 1 m rod leaning at tan θ = 2, its lower end sliding on a floor, run at μ_k = 0.3
(it slides and falls) and at μ_k = 1.5 (the step refused naming A8.30, the refusal shown in the sandbox with its
moment), and the compliant contact of Tier 9's springs named as the model that resolves it. A section of `tier8.md`
tells Painlevé (1895) as he posed it, the condition derived, the runs told stage by stage. The test: the μ_k = 1.5 run
stops with A8.30 at the moment the condition first holds. The review checks the condition's derivation.

### Sprint P6: the impulse over a step as a passage (A8.10; item 86)

The worker registers section 5's first row: the criterion dt against the time the force takes to change, computed each
step as |F_n − F_(n−1)| / |F_n|; the model error the force's change over the step, carried in the body's range. The
test: the stack of ten carries a model error that falls as dt falls. The review checks the criterion is read from two
successive steps.

### Sprint P7: Amontons's law's model error (item 72), with sprint 12

Beside sprint 12's reading of Amontons's model error, the worker carries in `BLOCK_SLIDES_DOWN_A_SLOPE` and
`SKATE_ON_AN_ICY_SLOPE` the constant coefficient's model error: the spread of μ_k over the run's range of speeds from a
source that measures μ against speed (a reading named, or "the source prints none"). The test: each run prints the
model error with its source. The review checks the source is other than the residual being judged.

### Sprint P8: the base presets against data

The worker adds evidence rows to `BLOCK_HOLDS_ON_A_SLOPE`, `BLOCK_SLIDES_DOWN_A_SLOPE` and `LADDER_SLIPS`: the angle of
slip and the ladder's critical angle predicted from the records' μ_s and μ_k, beside a measurement from
`simulation/datasets/friction.py`. The test: each row reads a verdict. The review checks the records.

### Sprint P9: folio 116v's table height read (a reading sprint with web access)

The worker reads folio 116v's height of the table (Drake, *Isis* 64, 1973, and Naylor's reading) and records it with
its source and least count, replacing "quoted and unverified" in `galileo.py`. The test: `GALILEOS_FOLIO_116V` reads the
height from the record. The review checks the readings agree or that the record keeps both.

### Sprint P10: `add_contact_spring` in the sandbox

The worker adds a control for `Scene.add_contact_spring` (its stiffness and damping), the compliant contact P5 names.
The test: a `viz` test adds one and reads it back. The review loads `PAINLEVES_ROD` and resolves it with a spring.

### Sprint P11: the families of Tier 8 in the notes (item 69)

The worker adds the table "Every topic and its family" (friction, the stack and the solve, joints, the pulley, rolling),
the six slots each, a preset key or "missing" with its sprint; Painlevé (P5) fills friction's breakdown. The checkable
result: every key loads. The review checks the slots.

### Sprint P12: Tier 8's classification (C14), after sprint 1

The worker sets each A8 id's `liftable` slot with its reason by sprint 1's kinds; A8.30 is `HELD` where a < 0 and
u < 0 (a law with no outcome, item 91 (3)). The test: Tier 8's C14 registry test. The review reads each reason.

### Sprints P13 and P14: the walkthrough's missing presets

The worker adds the 16 presets absent from `docs/lab/walkthrough/tier8.md`: P13 `FRICTION_THAT_PUSHES`,
`STATIC_BELOW_KINETIC`, `CHAIN_OF_JOINTS`, `STACK_OF_TEN`, `LADDER_STANDS`, `LADDER_SLIPS`, `ROLLING_RACE` and
`PENDULUM_FROM_LEVEL`; P14 `COULOMBS_REPOSE`, `AMONTONS_STRING_AND_WEIGHT`, `ATWOODS_MACHINE`,
`EULERS_SLOWLY_TILTED_PLANE`, `LEONARDOS_QUARTER`, `GALILEOS_FOLIO_116V`, `CUE_BALL_SLIDES_THEN_ROLLS` and
`FOLLOW_STUN_DRAW`. The checkable result: every Tier 8 key appears in the walkthrough. The review re-runs two presets
per sprint.

### Sprint P15: the explainers and the Measured rows read from runs, after P1

The worker runs the 23 presets and checks every figure in their explainers' moments and in `tier8.md`'s "Measured
results" against the output, fixing each that differs. The checkable result: the list of keys, each marked checked
with the count of figures read. The review re-runs three presets.

### Sprint P16: the presets in vector notation, after Tier 1's P8

As Tier 1's P9: `tier8.py` and `tier8_history.py` (45 component-built vectors). The test: every preset's readings
unchanged bit for bit. The review reads each changed line.
