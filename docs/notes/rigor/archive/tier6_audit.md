# Tier 6's rotation: the rigour audit

Written 2026-10-13 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 6). It audits `physics/rotation/` on `main` at eaf5f804: `shapes.py`, `body.py`, `closed_form.py`,
`frames.py`, `turning.py`, `space.py`, `closed_form_space.py`, `planet_frame.py`, `nodes.py`, `units.py` and
`assumptions.py`, with the simulation code that enforces Tier 6's assumptions (`simulation/scene.py`,
`simulation/frames.py`, `simulation/bodies_in_space.py`, `simulation/assumptions.py`, A6.9 to A6.13 and A6.21) and
the figures of the Tier 6 presets the brief names. `Quantity` belongs to the Tier 0 audit, vectors to the Tier 1
audit, the elementary functions to `elementary_functions_audit.md`; this audit cites them where Tier 6 leans on them.

Line numbers are those of `main` at eaf5f804. Every counterexample below was run in a scratch session; the soundness
checks compared the computed range's `lower` and `upper` with exact `fractions.Fraction` arithmetic, or with a
40-digit `decimal` computation where a square root or a limit enters.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked: whether one range enters twice and so widens the result (the
dependency problem: Moore, Kearfott and Cloud, *Introduction to Interval Analysis*, SIAM 2009, section 4.1); whether
its refusals raise with an assumption id on the line of the check; whether it is written in vector notation; whether
the law it computes is a named function; whether a truncated model carries its model error (`docs/guides/data.md`, "A
model's own error"); and whether each tolerance names its derivation.

The runs:

- `Quaternion.rotate` against q v q* in exact arithmetic, q an exact rational unit quaternion (the inverse
  stereographic image of a random rational point) inside a box of radius 1e-15 to 1e-3, v a random rational vector:
  0 failures in 6000 component checks.
- `RigidBody.turn` by each of its three methods against θ₀ + ω₀ dt + ½ α dt² and ω₀ + α dt, exact, at random
  rational θ₀, ω₀, τ and dt: 0 failures in 900 steps.
- `Ball.inertia` against 2/5 m r²: 2000 failures in 2000 at exact powers of two, 2 in 2000 at random rationals (D1).
- `polhode_period` at the racket's figures against a 40-digit arithmetic-geometric mean: enclosed, the range
  3.7e-8 of the period wide (D3).
- `SpinningBody` (the racket, 1 ms steps, 1 s): its truncation estimate 2.54e-10 rad/s against an error of 2.52e-10
  measured on a run at 0.1 ms (H11); its start range not carried (D2).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the
theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | shapes.py:40-45, 85-90, 105-111, 129-134 | I = ½ m r², m r², m (w² + h²)/12, m L²/4 (A6.2) | holds | each factor 0.5, 12.0, 0.25 is exact in binary64 and Quantity counts every rounding; the moments are those of section 4.1. The square is wide (D14) |
| H2 | closed_form.py:20-78 | τ = r × F, α = τ/I, I + m d², θ(t), ω(t) under a constant torque (A6.3, A6.4) | holds | each a composition of Tier 0 and Tier 1 operations that hold; `torque` is the named law τ = r × F; t enters `orientation_at` three times, sound and wide |
| H3 | body.py:167-189 | explicit and symplectic Euler widened by ½\|α\| dt², Verlet exact, under a torque held over the step (A6.4) | holds | 0 failures in 900 exact steps; section 4.2. `abs` of a range that holds zero reaches below zero, and `widened_by` takes its upper end (quantity.py:316-325), so the widening is sound |
| H4 | space.py:204-214 | q v q* = v + 2 s (u × v) + 2 u × (u × v) (A6.17) | holds | 0 failures in 6000 checks; the formula is q v q* for a unit q (section 4.3), and the box's interval evaluation encloses its value at every unit q inside it |
| H5 | space.py:228-241, 369-382 | I ω̇ = τ − ω × (I ω); q̇ = ½ q (0, ω) (A6.16, A6.17) | holds | (ω × Iω)₁ = (I₃ − I₂) ω₂ ω₃ and its cyclic kin, as `_rates` writes them; ω is read along the body's axes, so it multiplies q on the right |
| H6 | closed_form_space.py:39-63 | the polhode's period 2π/(p M(1, k′)) (A6.20) | holds | section 4.4: k′² = 1 − k² from Landau and Lifshitz §37, the three combinations written as sums of one sign; the racket's period enclosed against 40 digits |
| H7 | closed_form_space.py:66-72 | λ = Ω √((I₂ − I₁)(I₃ − I₂)/(I₁ I₃)) | holds | the exponent of Euler's equations linearised about a spin on axis 2: ω̈₁ = Ω² (I₃ − I₂)(I₂ − I₁)/(I₁ I₃) ω₁. Its domain, a disturbance small beside Ω, is unstated (G6) |
| H8 | space.py:70-107, 125-131 | the triangle inequality of moments (A6.15); I in the scene's axes; C = J₂ M R²/H, A = C (1 − H) (A6.19) | holds | the refusal fires only where a moment surely exceeds the other two; column j of R diag(I) Rᵀ is Σ_k I_k (R e_k)_j R e_k |
| H9 | frames.py:26-73 | x′ = Rᵀ d and its two derivatives by the product rule; the four forces (A6.13) | holds | ċ = −s ω, ṡ = c ω, c̈ = −c ω² − s α, s̈ = −s ω² + c α; collected, a′ = Rᵀ(a − A) + ω² x′ − 2ω k × v′ − α k × x′, the plane form of −Ω × (Ω × x′) − 2Ω × v′ − Ω̇ × x′ |
| H10 | planet_frame.py:33-69 | Rodrigues's turn about the pole; the centrifugal and Coriolis terms of a steady turn (A5.45) | holds | every step a scalar times a vector, a cross or a dot product |
| H11 | space.py:31, turning.py:76 | Richardson's factors 16/15 for Runge-Kutta 4 and 4/3 for Verlet on the global error (A6.8, A6.18) | holds as an estimate | e_h ≈ C h^p gives y_h − y_{h/2} ≈ C h^p (1 − 2^−p); the racket's estimate 2.54e-10 against 2.52e-10 measured |
| H12 | nodes.py:49-53 | e = ((v² − GM/r) x − (x · v) v)/GM | holds | the Laplace-Runge-Lenz vector over GM, in vector notation |
| D1 | shapes.py:69 | a ball's I = 2/5 m r² | defect | `* 0.4` multiplies by the binary64 number 0.400000000000000022…, taken as exact (quantity.py:523-528, A0.10); Ball(1 m) of 1 kg returns 0.4 with radius 0, which excludes 2/5. 2000 of 2000 power-of-two inputs fail |
| D2 | space.py:280-282, 326, 335-341; turning.py:56, 78-81 | the run's declared ranges hold the motion from every start in the start's ranges (A6.18, A6.8) | defect | the start's ω radius is added flat at every step, and the motion does not carry it: the racket with ω₁ = 0.12566 ± 0.001 rad/s declares ±0.001 at t = 1 s while the runs from the two ends of ω₁ lie 0.0018 and 0.0021 rad/s from the nominal in ω₁ and ω₃. An orientation of radius 1e-9 comes out of one step with radius 8.2e-14 (the start's q range is dropped); the moments' ranges are dropped (space.py:326). `Tumbling` has the same construction (not run) |
| D3 | closed_form_space.py:16, 24-28 | the arithmetic-geometric mean between its iterates, the loop stopped when they meet | defect | the tolerance 1e-16 names no derivation (rule 8), and it never fires: the gap's upper end grows once the iterates meet (0.43, 3.2e-4, 1.7e-8, 8.2e-16, 1.3e-15, 2.0e-15, …), since each root step adds the full ranges of a and b. All 40 steps run and the radius grows by 1.5 a step: M(1, 0.5) comes out 2.75e-9 wide where a few units of rounding are reachable, and the racket's period 3.7e-8 of itself. Sound throughout. The 1e-12 in the comment at line 16 is unchecked: k′ = 1e-12 takes 8 steps, not 6 |
| D4 | space.py:30, 166-169, 192-197 | `about` gives a turn; `checked_unit` admits only turns | defect | `about` does not check its axis: an axis of length 1 + 4e-10 gives \|q\|² − 1 = 1.8e-10, inside UNIT_DRIFT = 1e-9, accepted; `rotate` with such a q differs from every rotation by up to 2\|δ\| \|v\| (section 4.3), outside its range. UNIT_DRIFT names no derivation (rule 8) |
| D5 | closed_form_space.py:75-98 | a moon's small swing; the averaged precession (A6.20) | defect | both are truncated models and carry no model error (rule 7). The swing is the linear limit; its first omitted term is T₀ φ₀²/4 at amplitude φ₀ (section 4.6). The precession puts each ring on a circle in the ecliptic; it returns −7.76783169e-12 ± 2.8e-24 rad/s, the Evidence panel reads "disagrees" with IERS, and the explainer counts four corrections by hand (PRECESSION_OF_THE_EQUINOXES.md), of which the Moon's (1 − e²)^−3/2 and 1 − (3/2) sin² i are near 0.5 and 1.2 percent of its share (section 4.7) |
| D6 | space.py:244-254, 400-411 | MacCullagh's torque, "the terms of order (size/r)³ left out" (A6.19) | defect | no bound is carried and no line refuses where the expansion breaks down. Section 4.5 proves \|τ − τ₂\| ≤ (G M m/r) x³ (3 − 2x)/(1 − x)², x = ρ_max/r < 1 |
| D7 | nodes.py:13, 28-46 | the node's short-period swing bounded to first order in J₂ and e (A5.46) | defect | f − M is taken as 2e, its first-order term; the first omitted term is (5/4) e² at each reading. (a_E/p)² is replaced by (a_E/r)², and p = r (1 + e cos f) can be r (1 − e), so the ratio can be low by (1 − e)^−2. 22.0/3.0 rounds 22/3 down (7.333…3037 < 22/3) where it multiplies an upper bound |
| D8 | space.py:257-411 | the run of a body in space in binary64: `_floats`, `_quaternion_product`, `turn_floats`, `_rates`, `_rk4`, `gravity_gradient_floats` | defect | bare floats cross function boundaries (rule 1): `turn_floats` and `gravity_gradient_floats` are public and called from `simulation/bodies_in_space.py`; the torque callback takes and returns tuples with no dimension (space.py:260-262, 375); the state is cast from components into `Quaternion` and `Vector3` (337-341). Four of them duplicate typed operations of the same file: `Quaternion.__mul__`, `Quaternion.rotate`, `euler_rates`, `gravity_gradient_torque`. A6.18 labels the result an estimate; the functions themselves carry no label |
| D9 | listed in the evidence | every refusal raises with an assumption id on the line of its check | defect | no id on the line or in the message: shapes.py:25-28 (A6.2); closed_form.py:42-43 (A6.2); body.py:62-63 (A6.2), 188 (A6.4); turning.py:46-47 (A6.8); space.py:51-52, 80-81 (A6.15), 154-157 (A6.17); closed_form_space.py:34-35, 61-62 (A6.20, the id in the comment alone); `sqrt` refusing γ < 0 in `small_swing_period` and a negative ratio in `growth_rate` under A0.11 with no Tier 6 id; simulation/scene.py:4416-4426 (A6.11's ValidationError) |
| D10 | assumptions.py:86-127, 128-142, 155-219; simulation/assumptions.py:1027-1033 | each assumption enforced where a check is possible, the registry saying why where none is | defect | A6.6, A6.7, A6.12 and A6.14 have no check and the registry does not say why. A6.16 has a possible check unmade (`euler_rates` takes any object as the tensor and any torque). A6.18's condition, "while the run's error is small beside the motion", is unchecked. A6.19's expansion is not refused where it breaks down (D6). A6.1's `require` lines do not cite it |
| D11 | simulation/presets/tier6.py:25-26, 136; tier6_3d.py:34, 147-150 | every measured figure read from a dataset record with its source and uncertainty (rule 3) | defect | the Blumenau latitude is a literal with a source comment, while `PENDULUMS` holds "Blumenau's latitude, deg south" with its source (pendulums.py:61-67); Ω = 7.292115e-5 rad/s is a literal in two presets, while Tier 5 holds it with its 1e-11 rad/s (`SIDEREAL_RATES`, tier5 units.py:37) and `earth_shape.py` cites IERS; Toutatis's spin is built from its dataset periods with the ranges dropped (`Quantity(x)`, tier6_3d.py:150), and its mass 5e13 kg has no source |
| D12 | nodes.py:21-25 | the node's turn by asin, "the turn below π/6" | defect | asin gives the angle only below π/2 in size and the condition is unchecked: a turn of 2 rad reads π − 2. atan2 of the two products holds at every angle (Tier 1 G5) |
| D13 | turning.py:73, space.py:333 | each step's rounding counted | defect | `Tumbling` drops each step's rounding at `_nominal_state` and adds none back; `SpinningBody`'s allowance 16 u \|a\| per step names no derivation (rule 8) and is zero for a component that is zero (ω₃ at the racket's start), where the update a + (h/6)(k₁ + 2k₂ + 2k₃ + k₄) still rounds |
| D14 | shapes.py:45, 69, 90, 111, 134; space.py:64, 252, 317; body.py:159; closed_form.py:56; closed_form_space.py:49 | the square of a range | defect | `x * x` takes one range as two: a disc of radius 1 ± 0.5 m and 1 kg gives I ∈ [−0.125, 1.125] against the exact [0.125, 1.125], and radius 1 ± 0.9 m gives a lower end below zero, which `RigidBody` then refuses (closed_form.py:42) for a moment surely above 0.005 kg m². I + m d² at d = 0 ± 0.1 m reaches 0.99 against the exact 1. Tier 1's D1; a proven `square` exists in Tier 7 (impulse.py:98), which Tier 6 may not import |
| G1 | space.py:70-134 | the inertia tensor as a type | gap | `InertiaTensor` holds three principal moments; `in_space` returns three column vectors; the theorem of parallel axes in three axes, I + m (d² 1 − d ⊗ d), is absent. Tier 1 G8: a symmetric `Matrix` of dimension kg m² |
| G2 | body.py:39-45, frames.py:26-32, 47 | one named turn of the plane | gap | R(θ) u is written three times: `turned`, `seen` (which is `turned` at −θ) and `motion`'s place |
| G3 | space.py:385-397 | Runge-Kutta 4 as a named operator | gap | it duplicates tier10 integrators.py:48, which Tier 6 may not import; the named integrator with its error bound belongs below both (operators_inventory.md, lines 127-128) |
| G4 | closed_form_space.py:66-98 | dimensions checked at entry | gap | `precession_rate` does not check its strengths (1/s²) or its tilt, nor `growth_rate` its spin: a dimensionless strength returns a rate in seconds, unrefused |
| G5 | closed_form_space.py:66-72 | the growth rate's domain | gap | exact for the linearised equations; the registry does not say it describes a disturbance small beside Ω, nor what a finite one adds |
| G6 | tier6_3d.py:47-49 | the racket | gap | a chosen ellipsoid, labelled as chosen; a measured racket's moments would put real data in the trigger (For the owner) |

### The tool's 75 findings

`docs/notes/RIGOR_AUDIT.md` lists 75 findings for `physics/rotation`. Ruled: 25 defects, 1 gap, 49 false positives.

R1, bare floats (20): 5 defects, 15 false positives.

- Defects: shapes.py:69 (D1, 0.4 is not 2/5); space.py:364, 379, 396, 407 (D8, the float twins).
- False positives, the float an exact binary64 constant and the operand a Quantity: body.py:159 (0.5),
  closed_form.py:68 (0.5), closed_form_space.py:63 (π is Tier 1's enclosure, 2.0 exact), 82, 98 (1.5 exact),
  frames.py:57 (2.0), planet_frame.py:38 (1.0), shapes.py:45 (0.5), 90, 111 (12.0), 134 (0.25), space.py:64 (5.0),
  210 (2.0), 317 (0.5), turning.py:95 (every name a Quantity).

R2, tolerances (1): closed_form_space.py:25, defect (D3).

R3, data (5): 1 defect, 4 false positives.

- Defect: space.py:333, the 16 units of rounding, no figure and no derivation (D13).
- False positives, constants of a formula, no measured figures: nodes.py:13 (2 (2 + 1 + 1/2 + 1/6); its
  rounding is D7's), shapes.py:111 (the 12 of m (w² + h²)/12), space.py:31 twice (2⁴ and 2⁴ − 1).

R4, assumptions (40): 15 defects, 25 false positives.

- Defects, registry rows: A6.1, A6.2, A6.3, A6.4, A6.8 (their checks raise without the id, D9); A6.6, A6.7, A6.14
  (no check and no reason, D10); A6.16, A6.18, A6.19 (a possible check unmade, D10, D6); A6.20 (the raises lack the
  id, D9).
- Defects, lines: closed_form_space.py:34 and 61 (the id in the comment alone, D9); space.py:30
  (UNIT_DRIFT underived, D4).
- False positive, registry row: A6.5, whose raises name it in their messages on the continuation line (body.py:31-35,
  64-68); the tool reads only the first line. The fix of D9 puts `# A6.5` on the `if` line as well.
- False positives, lines: the sixteen `checked_mass(...)  # A2.2` lines and the `NO_RIGID` and `NO_SPIN` messages
  (body.py:48, 69; closed_form.py:55; frames.py:67; shapes.py:45, 49, 69, 90, 111, 115, 134, 138; space.py:32, 62,
  104, 267): the raise is inside `checked_mass` and names A2.2 (tier2 closed_form.py:120, 122). Its first raise,
  line 118, names no id; that is the Tier 2 audit's to fix. body.py:132, 164 mark where A6.14 acts; the defect is the
  registry's (D10). closed_form_space.py:28 cites the theorem its result rests on. planet_frame.py:29 is a convention
  and :36 cites A1.9, counted inside `angles.reduced`. space.py:31 (a derivation), 201 (the call raises under A6.17),
  332 (a comment; its allowance is D13).

R5, duplicates (9): 3 defects, 1 gap, 5 false positives.

- Defects: space.py:350 `_quaternion_product`, 360 `turn_floats` and 400 `gravity_gradient_floats` under
  complex_multiply duplicate `Quaternion.__mul__`, `Quaternion.rotate` and `gravity_gradient_torque` (D8).
- Gap: space.py:385 `_rk4` (G3).
- False positives: closed_form_space.py:39 (an elliptic period, no complex product), frames.py:35 (the product rule;
  the repeated turn is G2's), frames.py:76 (calls `angles.cos`), space.py:244 and 400 under "gradient" (MacCullagh's
  torque, no numerical gradient).

## 3. Dimensions, vector notation and named laws

Dimensions are checked at every Quantity operation, and at entry by `require` in every public function but
`euler_rates`, `growth_rate` and `precession_rate` (G4) and the binary64 run (D8). The units module names the
torque's and the joule's shared dimension and says the algebra cannot tell them apart (units.py:9).

Vector notation holds outside the binary64 run: `Quaternion.__mul__` is (s₁ s₂ − u₁ · u₂, s₁ u₂ + s₂ u₁ + u₁ × u₂),
`rotate` uses two cross products, `InertiaTensor.apply` is Σ I_k u_k e_k, the frames and the planet's frame are
scalars times vectors. `perpendicular` builds (−y, x) from components; it is the named operation k × u of the plane,
and that is its definition. The run builds its state from components (D8).

Named laws: τ = r × F (`closed_form.torque`), α = τ/I (`angular_acceleration`), I + m d² (`parallel_axis`), Euler's
equations (`euler_rates`, which the run does not use: it calls `_rates`), q̇ = ½ q (0, ω) (`orientation_rate`),
MacCullagh's torque (`gravity_gradient_torque`), the closed forms of section 2. L = I ω is a method of each body
(`RigidBody.angular_momentum`, `SpinningBody.angular_momentum`, and `InertiaTensor.apply` in the body's frame); the
theorem of parallel axes in three axes is absent (G1).

## 4. The proofs the sprints rest on

### 4.1 The moments (H1, D1)

For a disc of surface density σ = m/(π r²), I = ∫₀^r σ ρ² 2πρ dρ = ½ m r². For a ring, every element at r: m r².
For a rectangle w by h about its centre, I = (m/(w h)) ∫∫ (x² + y²) dx dy = m (w² + h²)/12. For two lumps m/2 at
L/2: 2 (m/2)(L/2)² = m L²/4. For a ball, ρ = 3m/(4π r³) and I about a diameter = (2/3) ∫₀^r ρ s² 4π s² ds = 2/5 m r².
For a solid ellipsoid, the map (x, y, z) = (a X, b Y, c Z) from the unit ball gives ∫ y² dm = m b²/5, so
I₁ = m (b² + c²)/5. In binary64, 0.5, 0.25, 5.0 and 12.0 are exact, and Quantity's product and quotient count their
rounding (A0.8); 0.4 is not 2/5, and m r² · 2.0 / 5.0 is (the product by 2 is exact, the quotient by 5 counted).

### 4.2 Turning under a torque held over the step (H3)

With α constant on [t, t + dt], θ(t + dt) = θ + ω dt + ½ α dt² and ω(t + dt) = ω + α dt exactly. Explicit Euler
writes θ + ω dt, which misses ½ α dt²; symplectic Euler writes θ + (ω + α dt) dt, which overshoots by ½ α dt²; the
widening ½ |α| dt² covers both. Velocity Verlet as written is the exact formula. Where the torque changes within the
step, the model is the torque held, and its own error is A6.4's to state.

### 4.3 The rotation formula and a quaternion near a unit (H4, D4)

For q = (s, u), q v q* = (s² − u · u) v + 2 s u × v + 2 (u · v) u, and q v q* = |q|² R v with R the rotation by
q/|q|. The code's form, v + 2 s u × v + 2 u × (u × v), expands by u × (u × v) = (u · v) u − (u · u) v to
(1 − 2 u · u) v + 2 s u × v + 2 (u · v) u. Their difference is (1 − s² − u · u) v = −δ v, with δ = |q|² − 1. So
the code computes (1 + δ) R v − δ v, and its distance from R v is |δ| |R v − v| ≤ 2 |δ| |v|. At a unit q it is R v
exactly; a box of quaternions that holds the exact unit q yields a range that holds R v. An axis n whose length
range holds 1 gives, for the unit n in its box, the exact unit quaternion (cos ½θ, sin ½θ n), so `about` holds when
n · n agrees with 1, and needs no tolerance.

### 4.4 The polhode's period and the mean (H6, D3)

With 2E = Σ I_k ω_k² and L² = Σ I_k² ω_k², 2E I₃ − L² = I₁ (I₃ − I₁) ω₁² + I₂ (I₃ − I₂) ω₂², L² − 2E I₁ =
I₂ (I₂ − I₁) ω₂² + I₃ (I₃ − I₁) ω₃², 2E I₂ − L² = I₁ (I₂ − I₁) ω₁² − I₃ (I₃ − I₂) ω₃². For L² > 2E I₂ (Landau and
Lifshitz, *Mechanics*, §37) the motion is periodic in τ = p t with p² = (I₃ − I₂)(L² − 2E I₁)/(I₁ I₂ I₃) and
k² = (I₂ − I₁)(2E I₃ − L²)/((I₃ − I₂)(L² − 2E I₁)); the numerator of 1 − k² expands to (I₃ − I₁)(L² − 2E I₂), so
k′² = (I₃ − I₁)(L² − 2E I₂)/((I₃ − I₂)(L² − 2E I₁)), as the code writes it. The period of ω is 4K(k)/p, and
K(k) = π/(2 M(1, k′)) (Gauss), so T = 2π/(p M(1, k′)). The other case exchanges 1 and 3.

The mean: for 0 < b₀ ≤ a₀, a_{n+1} = (a_n + b_n)/2 ≥ √(a_n b_n) = b_{n+1}, and b_n ≤ b_{n+1} ≤ a_{n+1} ≤ a_n, so
b_n ≤ M ≤ a_n at every n and the hull [b_n, a_n] holds M at any stopping index. Interval iterates enclose the exact
iterates of every pair in the input box, and M rises in each argument, so [b_n.lower, a_n.upper] holds M for every
input in the box. Since any n is sound, the best n is the one whose hull is narrowest: stop at the first n where
a_n.upper − b_n.lower fails to fall, and return the hull of the step before. For inputs in either order, or boxes that overlap,
the step from n = 0 to 1 orders every pair (a₁ ≥ b₁, the arithmetic mean above the geometric), and at n = 0 M lies
between min(a₀, b₀) and max(a₀, b₀); the width compared is then that of the span from the lower of the two lower
ends to the higher of the two upper ends, the range `between` returns (review of sprint 5, 2026-10-14).

### 4.5 The remainder of MacCullagh's torque (D6)

For a point mass M at r from the body's centre of mass and an element dm at ρ with angle γ between them,
1/|r − ρ| = Σ_n ρⁿ P_n(cos γ)/r^{n+1} for ρ < r, and the body's energy is U = −G M ∫ Σ_n ρⁿ P_n(cos γ)/r^{n+1} dm.
The n = 0 term turns nothing, the n = 1 term vanishes about the centre of mass, and the n = 2 term gives
MacCullagh's torque τ₂ = (3 G M/r⁵) r × (I r). The torque's part along a unit axis ê is −dU/dφ for a turn φ of the
body about ê. Under that turn, d(cos γ)/dφ = r̂ · (ê × ρ̂), and ê × ρ̂ is perpendicular to ρ̂ with size at most 1,
so its part along r̂ is at most sin γ: |dγ/dφ| ≤ 1. And P_n(cos γ) = Σ_{k=0}^{n} c_k c_{n−k} cos((n − 2k) γ) with
c_k = (2k)!/(4^k (k!)²) > 0: the generating function (1 − 2t cos γ + t²)^−1/2 factors as
(1 − t e^{iγ})^−1/2 (1 − t e^{−iγ})^−1/2, each factor is Σ_k c_k t^k e^{±ikγ}, and the coefficient of tⁿ in the
product is the sum above. Its coefficients sum to P_n(1) = 1; so |dP_n(cos γ)/dγ| ≤ Σ c_k c_{n−k} |n − 2k| ≤ n. Hence the n-th term's torque is
at most G M m n ρ_maxⁿ/r^{n+1}, and with x = ρ_max/r < 1,

    |τ − τ₂| ≤ (G M m/r) Σ_{n≥3} n xⁿ = (G M m/r) x³ (3 − 2x)/(1 − x)²,

from Σ_{n≥1} n xⁿ = x/(1 − x)². Each component of the torque is within the same bound. For x ≥ 1 the series need
not converge, and the check refuses there (A6.19). For the ellipsoid ρ_max is its largest semi-axis.

### 4.6 The swing's amplitude (D5)

A moon turned by φ from the line to its planet on a circular orbit obeys C φ̈ = −(3/2) n² (B − A) sin 2φ. With
ψ = 2φ, ψ̈ = −3 n² γ sin ψ, a pendulum of small-swing period T₀ = 2π/(n √(3γ)), whose period at amplitude ψ₀ is
T₀ (2/π) K(sin(ψ₀/2)) = T₀ (1 + ψ₀²/16 + 11 ψ₀⁴/3072 + …). In φ, T = T₀ (1 + φ₀²/4 + 11 φ₀⁴/192 + …): the first
omitted term of the linear limit is T₀ φ₀²/4.

### 4.7 The precession's rings (D5)

A body on a Kepler orbit of semi-major axis a and eccentricity e has the time average ⟨(a/r)³⟩ = (1 − e²)^−3/2, and
a ring inclined by i to the ecliptic, its node turning, contributes on average the factor 1 − (3/2) sin² i to the
torque about the ecliptic's pole (Williams, "Contributions to the Earth's obliquity rate, precession, and nutation",
*Astronomical Journal* 108, 711-724, 1994). The code's rings are circles in the ecliptic: e = 0, i = 0.
For the Moon, e = 0.0549 and i = 5.145° give 1.0045 and 0.988; for the Sun, e = 0.0167 gives 1.0004 (figures for the
dataset record, NASA's fact sheets, as the explainer already cites them). The first omitted term of each ring is
its rate times the factor less one.

### 4.8 The node's swing (D7)

The equation of the centre is f − M = 2e sin M + (5/4) e² sin 2M + O(e³) (the equation of the centre; Brouwer and
Clemence, *Methods of Celestial Mechanics*, 1961, chapter 2); the bound 2e at each reading omits (5/4) e² as its first term.
With p = a (1 − e²) = r (1 + e cos f) ≥ r (1 − e), (a_E/p)² ≤ (a_E/(r (1 − e)))², a proven replacement for the
code's (a_E/r)². The constant 22/3 is enclosed by Quantity(22.0) / 3.0.

### 4.9 Carrying the start's range (D2)

Euler's equations for a free body are ω̇ = f(ω) = I⁻¹ ((I ω) × ω). Its derivative is Df(ω) δ = I⁻¹ (I δ × ω +
I ω × δ), so |Df| ≤ 2 (I₃/I₁) |ω| ≤ 2 I₃ |L|/I₁², and Grönwall's inequality gives |δω(t)| ≤ |δω(0)| e^{K t} with
K = 2 I₃ |L|/I₁². For the racket K is about 1000 /s: proven, and useless over a second. The first-order
alternative is the variational flow: the run's sensitivity to each start component, taken by the run itself from
the start box's ends (divided differences), multiplies each start radius; its error is of second order in the
radii, an estimate labelled as such. A third is Lohner's method (`docs/notes/rigor/tier5_lohner_audit.md`). The choice is
the owner's (section 7).

## 5. The simulation's checks

A6.9 (scene.py:781-782, 930-932), A6.13 (scene.py:3626-3628, simulation/frames.py:229-230) and A6.21
(bodies_in_space.py:84-89, 137-140) raise with their ids. A6.11's check compares the simulated angle and spin with
the closed form by overlap (scene.py:4416-4426); it holds under every method by section 4.2, and its message lacks
the id (D9). A6.21's check compares L and the energy with their start values, both carrying A6.18's estimate: the
check is consistency within an estimate, and its registry text should state it. A6.10 and A6.12 are a scene's
bookkeeping and its readings, with no check possible; their registry rows should say why (D10). The record of a
body in space stores nominal floats for plotting (bodies_in_space.py:143-151); the simulation audit takes it up.

## 6. The fix sprints, in order

Each sprint is one change of 5 to 10 minutes for a Haiku worker, a test that fails on `main` and passes after it,
and an Opus review of the proof. Sprints 1 to 7 are independent of the rest of the sweep; 8 and 9 touch `nodes.py`;
10 to 12 wait on a decision or on another tier's sprint. The tests go in `tests/test_tier6_rotation.py` (the plane)
and `tests/test_tier6_space.py` (three axes).

### Sprint 1: a ball's 2/5 exactly (D1, A6.2)

The worker writes `checked_mass(mass, signs) * self.radius * self.radius * 2.0 / 5.0` at shapes.py:69, and checks
by grep that no other factor in `physics/rotation/` is an inexact decimal (0.5, 0.25, 1.5, 5.0, 12.0 are
exact). The test: `Ball(Quantity(1.0, METRE)).inertia(Quantity(1.0, KILOGRAM))` has
`Fraction(I.lower) <= Fraction(2, 5) <= Fraction(I.upper)` (on `main`, false). The proof is section 4.1's last
sentence. The review checks the grep.

### Sprint 2: assumption ids on every refusal (D9; A6.2, A6.4, A6.5, A6.8, A6.11, A6.15, A6.17, A6.20)

Waits for `docs/project/plans/creative_mode.md` C1 and C2 (`enforce`, `decide`). Each refusal D9 lists becomes one call
`enforce(id, holds, message, error, lift=kind)`, in the form of `creative_mode.md` section 5: `holds` is
`decide(...)` where a range decides the condition (`agrees(...)` for A6.17's unit length, the overlap test that
line uses), and the plain boolean where a setting, a count or a type decides it; the message keeps its words and
`enforce` appends the id; `error` is the line's present class; the kind is the one the table names, by the criterion
of `creative_mode.md` section 2. A line that tests two conditions becomes one call for each. Lines are those of
`main` at c9734071.

| Line | Id | Condition | Kind |
|---|---|---|---|
| shapes.py:25-26 | A6.2 | a size at least zero, or above zero where zero is not allowed | `INPUT`: the moments use the sizes' squares, and a zero moment is refused below under `HELD` |
| closed_form.py:42-43 | A6.2 | I ≠ 0 | `HELD`: α = τ / I divides by I |
| closed_form.py:42-43 | A6.2 | I > 0 | `INPUT`: τ / I is proven for either sign, as A2.2's 1/m is (`creative_mode.md` section 3, example 1) |
| body.py:62-63 | A6.2 | a shape one of `SHAPES` | `HELD`: a type |
| body.py:31-32, 64-65 | A6.5 | two axes | `HELD`: the vector's shape (A1.2) |
| body.py:187-188 | A6.4 | an integrator by name | `HELD`: no method to run |
| turning.py:46-47 | A6.8 | a `RigidBody` | `HELD`: a type |
| space.py:52-53 | A6.15 | a semi-axis above zero | `INPUT`, as shapes.py:25 |
| space.py:81-82 | A6.15 | three principal moments | `HELD`: the tensor's shape |
| space.py:85-86 | A6.15 | the triangle inequality of the moments | `INPUT`: no mass distribution has such moments, and Euler's equations are proven for any three nonzero moments |
| space.py:155-158 | A6.17 | a quaternion's vector part of three axes and one dimension | `HELD`: a shape and a dimension |
| space.py:169-170, 197-198 | A6.17 | a unit axis, a unit quaternion | `HELD`: the turn's proof (q v q̄ keeps lengths, the inverse is the conjugate) uses the unit length |
| space.py:396-397 | A6.17 | the step's drift of \|q\|² within `UNIT_DRIFT` | `HELD`: the guard of the estimate path, its derivation Sprint 11's |
| closed_form_space.py:53-54, 80-81 | A6.20 | the moments surely rise; the spin off the separatrix | `HELD`: K(k) is defined for moments that surely rise, and the period at the separatrix is infinite |
| closed_form_space.py, `small_swing_period` | A6.20 | γ > 0, by `decide` | `HELD`: √(3γ) of a γ at or below zero has no meaning |
| closed_form_space.py, `growth_rate` | A6.20 | each difference of `_ordered`'s moments surely positive | `HELD`: the root of a negative ratio |
| simulation/scene.py:4416-4426 | A6.11 | the turning's ranges overlap the calculator's | `HELD`: A0.29's check that the declared bounds hold (`creative_mode.md` section 2) |

Each id's `liftable` slot is left to Tier 6's classification sprint, `creative_mode.md` C14. The test: one
parametrised test calls each refusal and checks that its message ends with the id in parentheses and that its
`assumption_ids` is that id; inside `lifting` with a stub ledger that lifts every id, each `HELD` call still raises
and each `INPUT` call returns False. The review checks each id against its registry statement and each kind against
the criterion.

### Sprint 3: the registry says why, or the code checks (D10; A6.1, A6.6, A6.7, A6.12, A6.14, A6.16)

The worker adds to the statements of A6.6, A6.7 and A6.14 in `physics/assumptions/tier6.py`, and of A6.10
and A6.12 in `simulation/assumptions.py`, a sentence beginning "No check is possible:" with the reason (A6.6: where
a shape's mass sits is the model itself; A6.7: the laws are definitions, checked through A6.11's comparison; A6.14:
a rigid body has no speed of sound to compare, Tier 9 bounds what it leaves out; A6.10, A6.12: bookkeeping and
readings). In `euler_rates` it adds `if not isinstance(tensor, InertiaTensor): raise TypeError(... (A6.16))` and
`require(torque, ...)` on the torque's first component when it is given, both with `# A6.16`. It cites `# A6.1` on
the `require` lines of `closed_form.py`. The test: the five statements contain "No check is possible:", and
`euler_rates` with a tuple as the tensor raises naming A6.16. The review checks each reason is true.

### Sprint 4: `about` and `checked_unit` without a tolerance (D4, A6.17)

The worker makes `Quaternion.about` refuse unless `agrees(axis.dot(axis), Quantity(1.0))` (A6.17 on the line), and
`checked_unit` refuse unless `agrees(self.norm_squared(), Quantity(1.0))`, and keeps `UNIT_DRIFT` only for `_rk4`'s
binary64 guard, its comment rewritten as "a guard of the estimate path; its derivation is Sprint 11's". The test:
`about` with an axis of length 1 + 4e-10 raises naming A6.17; the identity, `about` of an exact unit axis, and a
`SpinningBody` after 100 steps of the racket all pass `checked_unit`. The proof is section 4.3. The review checks
that the racket's, Poinsot's and Toutatis's presets still build (their orientations come from `about` of exact unit
axes).

### Sprint 5: the mean stopped at its narrowest (D3, A6.20)

The worker rewrites `agm` to keep the hull of the last step and stop at the first step whose hull
`a.upper − b.lower` is not narrower than the one before, returning that previous hull through `between`; the bare
`1e-16` and the claim at line 16 go, and `AGM_STEPS = 40` stays as a cap with the comment "a cap; any step is sound
(docs/notes/rigor/tier6_audit.md, section 4.4)". The test: `agm(Quantity(1.0), Quantity(0.5))` is below 1e-15 wide and
holds 0.72839551552345343459 (on `main`, 2.75e-9 wide); the racket's polhode period is below 1e-12 of itself wide.
The proof is section 4.4. The review checks that the returned hull is one of the computed hulls, no intersection of two. Review of
sprint 5: `between` rebuilds the narrowest hull, 8.9e-16, as a midpoint and radius 1.3e-15 wide; the test allows
2e-15 until F12d keeps the ends with the value.

### Sprint 6: MacCullagh's remainder (D6, A6.19)

The worker adds `gradient_torque_remainder(gm, mass, reach, distance)` to `space.py`, returning
(G M m/r) x³ (3 − 2x)/(1 − x)² in N m with x = reach/distance, refusing x whose range reaches 1 with A6.19 on the
line; `gravity_gradient_torque` gains keyword arguments `mass=None, reach=None` and, when both are given, widens each
component by the remainder. A6.19's statement names the bound. The test: six point masses m/6 at ±a x̂, ±b ŷ, ±c ẑ
(a, b, c = 1, 0.6, 0.3 m, m = 6 kg; principal moments (m/3)(b² + c²) and kin) and a point mass with GM = 1 m³/s² at
(2, 1.5, 0.5) m; the exact torque Σ ρ_i × F_i, by Tier 1 vectors, lies inside the widened torque and outside the
unwidened one in at least one component. The proof is section 4.5. The review checks the bound on |dγ/dφ| and on
|dP_n/dγ|, and that x = 1 is refused.

### Sprint 7: the swing's model error (D5, A6.20)

The worker adds `small_swing_model_error(period, amplitude)` to `closed_form_space.py`, returning period × φ₀²/4 as
a Quantity of seconds, the first omitted term, its docstring naming it a model error to be combined in quadrature
with the measured σ (`docs/guides/data.md`). `MOON_LIBRATION`'s evidence (in `simulation/presets/tier6_3d.py`) passes it
with the amplitude its run reads. The test: at φ₀ = 0.1 rad the model error is T₀/400 within its range, and the
pendulum period at ψ₀ = 0.2 rad by the arithmetic-geometric mean, T₀/M(1, cos(ψ₀/2)), differs from T₀ by less than
1.01 times the model error. The proof is section 4.6. The review checks the factor 1/4 from ψ = 2φ.

### Sprint 8: the precession's rings (D5, A6.20)

The worker adds `ring_factors(eccentricity, inclination)` returning (1 − e²)^−3/2 (1 − (3/2) sin² i), and
`precession_model_error(tensor, spin, tilt, rings)` returning the sum over rings of |each ring's rate| × |factor − 1|,
in rad/s, labelled a model error; the Moon's e and i and the Sun's e enter as dataset records in
`simulation/datasets/rotation_in_space.py` with NASA's fact sheets as source and their printed digits as least
count. The evidence combines the model error with IERS's σ. The test: for the Moon alone the model error is between
0.0075 and 0.0077 of its rate (1.004533 × 0.987937 = 0.992415). The proof is section 4.7. The review checks Williams's factor against the source.

### Sprint 9: the node's swing bound (D7, D12, A5.46)

The worker replaces `ratio = reference / r` by `reference / (r * (1.0 - e))` (refusing e whose range reaches 1),
adds `(5/2) e²` (the first omitted term at two readings) to `SHORT_PERIOD_E * e`, defines
`SHORT_PERIOD_E = Quantity(22.0) / 3.0`, and in `node_turn` refuses with A5.46 when `before.dot(after)` may be zero
or below (a turn that may reach π/2). The test: an orbit with e = 0.1 read at u = 0 gives a swing at least
(3/2) J₂ (a_E/r)² |cos i| ((22/3) (0.1) + (5/2)(0.01)) / 0.81; `node_turn` of (1, 0, 0) and (−1, 0.1, 0) raises.
The proof is section 4.8. The review checks the e² coefficient against Brouwer and Clemence.

### Sprint 10: the presets read their figures (D11)

The worker makes `foucault_pendulum_at_blumenau` read the latitude from `find("PENDULUMS")["Blumenau's latitude,
deg south"]` (negated for the south), both presets read Ω from Tier 5's `SIDEREAL_RATES["earth"]` (tier5 units.py:36-37, with its radius) in place
of `EARTH_SPIN`, `toutatis_tumbles` keeps the periods' ranges, and the Toutatis mass gains the comment "chosen: a
free body's motion does not depend on a common scale of its moments, since ω̇ = I⁻¹((Iω) × ω) is unchanged by
I → kI". The test: the Blumenau preset's floor spin agrees with Ω sin λ computed from the two records. The review
checks that the explainers' quoted figures still match a fresh run (re-run the explainer script).

### Sprint 11: the rounding allowance derived (D13, A6.18, A6.8)

The worker replaces `16.0 * UNIT_ROUNDOFF * self.steps * abs(a)` by an allowance accumulated step by step from
γ₈ (|a| + |h/6| (|k₁| + 2|k₂| + 2|k₃| + |k₄|)) for each component, γ_n = n u/(1 − n u) (Higham, *Accuracy and
Stability of Numerical Algorithms*, 2nd ed., 2002, lemma 3.1), which bounds the rounding of the final update's own
eight operations; `_rk4` returns the k's sizes for it. `Tumbling` adds the same for Verlet's update. Each line
cites the lemma, and A6.18's statement says the propagation of earlier rounding through later steps is part of the
estimate and outside the bound. The test: after one step of the racket, ω₃'s radius is at least γ₈ |h/6| |k| for its
computed k (on `main`, the allowance is 0 there). The review checks the operation count.

### Sprint 12 onward: decisions and other tiers' sprints

- D2 (the start's range): after the owner's choice (section 7). With the variational estimate, one sprint adds the
  divided-difference runs for ω's three components and q's four, and one more for `Tumbling`.
- D8 (the binary64 run): after D2's choice, the float functions become private to one labelled estimate path (one
  module, its docstring and A6.18 saying what is bounded and what estimated), the torque callback takes and returns
  `Vector`s in N m, and `turn_floats` and `gravity_gradient_floats` leave the public interface; or, with Lohner's
  method, they go.
- D14 (the square): after Tier 0 or Tier 1 Sprint 1 provides `square`, one sprint replaces each `x * x` D14 lists.
  The test: a disc of radius 1 ± 0.5 m has I's lower end at least 0.1249 kg m².
- G4: one sprint of `require` at entry in `growth_rate` and `precession_rate`.
- G2: `frames.seen(v, θ)` becomes `turned(v, −θ)` and `motion`'s place the same; one sprint, its test the old and
  new agreeing at fifty angles.
- G1 and G3: after Tier 1's `Matrix` (its Sprint 12) and the named Runge-Kutta operator of the operators inventory.

## 7. For the owner

Tier 6's laws are derived correctly: every closed form, the frame's four forces, the quaternion's turn and Euler's
equations checked out against their derivations, and the operations that hold held under exact checking. The
defects are a factor not representable in binary64 (D1), the run of a body in space not carrying its start's range
(D2), a stopping rule that never stops (D3), truncated models without their model error (D5 to D7), the binary64
run's bare floats (D8), and the hygiene of ids, registry and data (D9 to D13).

Three questions:

1. The start's range in a run of a body in space (D2): the proven Grönwall bound grows as e^{1000 t} for the racket
   and is useless; the first-order variational estimate is cheap and labelled; Lohner's method is proven and costs
   a sprint series of its own. Which?
2. The binary64 run (D8): keep it as a labelled estimate path, private, beside the typed operations, or replace it
   with the typed operations once the start's range is settled?
3. The racket (G6): keep the chosen ellipsoid, labelled, or record a measured racket's three moments from a source
   (Brody, Cross and Lindsey, *The Physics and Technology of Tennis*, 2002, treats measured rackets' moments) and build the flip on it?

## Pass 1 (2026-10-15)

The window's pass over Tier 6 (`docs/project/plans/archive/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `physics/rotation/` (twelve modules), `simulation/presets/tier6.py`, `tier6_3d.py` and `tier6_thought.py`
(17 presets), `docs/notes/tier_notes/tier6.md` (357 lines), `docs/lab/walkthrough/tier6.md`, the guide pages
`tier6_turning_in_a_plane.html`, `tier6_racket_and_poinsot.html` and `tier2_tier6_frames.html`,
`historical_presets.md` (rows 129 to 140) and this audit, on `main` at 7787b54a. Checks run: a script over the 17 keys
(every preset has an explainer and a link from the notes; `FOUCAULT_PENDULUM_ON_A_TURNTABLE` is absent from the
walkthrough); the long literals of the preset modules; a search of `viz/` for each Tier 6 Scene call; the registry's
ids A6.1 to A6.20.

What this audit did not cover and the standard asks for:

- The owner's decisions on this audit, items 82 to 84, have no sprints: section 6 ("Sprint 12 onward") still frames
  D2, D8 and G6 as choices. Item 82 chose Lohner's method for the start's range, item 83 the run on typed operations,
  item 84 a measured racket in a dataset record with the ellipsoid kept as an idealisation with its limit named.
- The Foucault presets hand-compute their pull: `tier6.py:151` and `:203` set 28.64 N/m ("7 kg x 9.8202 m/s^2 /
  2.4 m", 28.6423 rounded to four figures, a model change of 8e-5 carried by no range) and `:176` sets 4.464 N/m; the
  bob's mass and the wire's length are literals beside the record that sprint 10 reads for the latitude.
- The Foucault pendulum is the linear pull of a spherical pendulum. The notes (`tier6.md:162`) give the tension's
  θ² share and state that it "leaves the plane's turning alone"; a spherical pendulum whose swing is an ellipse of
  semi-axes a and b turns by Airy's term (3/8) a b ω / L² (Airy 1851), the classical error of every Foucault
  pendulum, and no run carries it as a model error (item 72).
- The rigid body's idealisation (A6.14) states its limit, τ = L/c with Tier 9's bounds, and no Tier 6 body has a
  material, so no run computes τ against its step (item 90 (1) is the form for Tier 7).
- The lumps (A6.6, `turning.py`): the discrete passage of `discrete_to_continuous.md` section 2 ("the lump spacing
  against the body's size; the midpoint rule's O(1/N²)") has no id, no computed criterion and no preset ("a rod from
  lumps", section 3, item 4).
- Tier 6 registers no bend and has no alternate universe and no creative-mode preset.
- Literals: the Moon's mass 7.35e22 kg (`tier6_3d.py:175`) has no source; `EARTH_SPIN`, `EARTH_RADIUS` and `AU` are
  repeated in two preset modules (`tier6.py:25`, `tier6_3d.py:34-36`) beside Tier 5's records.
- The lesson: `tier6.md` runs Scope, The mathematics, The physics and The simulation, with none of the sections
  `docs/guides/project-style.md` asks for each law ("Why it must be so", "What breaks without it", "The numbers") and no run told
  stage by stage (`worlds.md` section 6, rule 3); the owner asked for rotation much expanded (item 36).
- Historical apparatus missing (`historical_presets.md`): Euler's equations (1765) and Poinsot (row 138), Kamerlingh
  Onnes's pendulum (row 134), Newton's bucket (rows 79 and 136), which a turning frame can show.
- `add_body_in_space` (a body turning in three axes, A6.15 to A6.20) has no sandbox control (no hit in `viz/`).

### Sprint P1: the Foucault pulls from the records (rule 3)

The worker adds the bobs' masses and the wires' lengths of the three Foucault presets to `simulation/datasets/
pendulums.py` with their sources (Foucault 1851 for the Observatoire's 11 m wire and 5 kg bob, read; Blumenau's from
Scatena and Cammarosano), and the presets compute m g / L from the records and the planet's surface pull in place of
28.64 and 4.464. The test: no `decimal("28.64"` or `decimal("4.464"` remains; each preset's turning rate holds Ω sin λ
within its range. The review checks each figure's page.

### Sprint P2: Airy's term as the Foucault pendulum's model error (item 72), after Tier 0's P15 and P16

The worker adds `airy_precession(a, b, omega, length)`, (3/8) a b ω / L², to `physics/rotation/frames.py` with its
source (Airy, *Mon. Not. R. Astron. Soc.* 11, 1851), and each Foucault preset carries it as the model error of the
linear pull, a and b read from the run's swing; the explainer and `tier6.md:162` replace "leaves the plane's turning
alone" with the term and its size. The test: the Observatoire's run prints Airy's term beside Ω sin λ, and the
evidence row combines it. The review derives the term from the spherical pendulum's averaged equations.

### Sprint P3: the measured racket, read (item 84; a reading sprint with web access)

The worker reads a measured racket's three principal moments with their least count (Brody, Cross and Lindsey, *The
Physics and Technology of Tennis*, 2002, or Cross's measured rackets in *Am. J. Phys.*) into a dataset record with
source and σ. The checkable result: the record, its page, its σ or "the source prints none" with the printed digits
stated. The review checks the page.

### Sprint P4: the flip on the measured racket (item 84), after P3

`TENNIS_RACKET_FLIP` builds its body from P3's record; the ellipsoid stays as a second preset `TENNIS_RACKET_AS_AN_
ELLIPSOID`, labelled an idealisation, its limit named (a uniform ellipsoid's moments against the measured ones, the
gap printed). The test: the flip's period lies within its range of Ashbaugh, Chicone and Cushman's formula on the
measured moments. The review checks both explainers.

### Sprints P5 to P7: the space body by Lohner's method and on typed operations (items 82, 83), after Tier 5's L2s to L6s

P5: the worker makes the space body's step a typed operation (`Quantity`, `Vector`, the named Runge–Kutta operator of
the operators inventory) and removes `turn_floats` and `gravity_gradient_floats` from the public interface (item 83).
P6: the start's range carried by Lohner's enclosure in a moving frame on Tier 5's machinery (item 82) for a free body.
P7: the same for a body under the gravity gradient (`MOON_LIBRATION`). The test of each: the racket's ω₃ at 1 s holds a
40-digit reference run from a point of the start's box; P6's range at 1 s is narrower than Grönwall's e^(1000 t)
bound. The review checks the enclosure's hypotheses against `tier5_lohner_audit.md`.

### Sprint P8: the rigid body's limit computed (A6.14), after Tier 7's material records (item 90 (1))

The worker gives the bodies of `SPINNING_BATON`, `TENNIS_RACKET_FLIP` and `REACTION_WHEEL` a material from the records
and computes τ = L/c, the time sound takes to cross each body, and Tier 9's bound (A9.14) on what A6.14 leaves out,
carried as the model error of the rigid body. The test: the baton's τ printed beside its step, the model error under a
named size. The review checks A9.14's bound is the one cited.

### Sprint P9: the lumps as a passage, and a rod from lumps (item 86; discrete_to_continuous.md section 3, item 4)

The worker registers the passage (a new A6 id): the criterion the lump spacing over the body's size; the model error
the midpoint rule's bound on the moment of inertia, (1/12) m (L/N)² for N lumps along a uniform rod, derived in the
notes. A preset `ROD_FROM_LUMPS`: N = 2, 4, 8, 16 and 32 lumps of a 1 m, 1 kg rod, each moment of inertia beside
m L²/12, the gap and the bound printed. The test: each gap equals its bound for a uniform rod's midpoint lumps (the
sum is exact: Σ = m L²/12 − m L²/(12 N²)). The review derives the sum.

### Sprint P10: Tier 6's alternate universe, internal forces off the line of centres

The worker registers a bend of the strong form of the third law for a body of lumps (internal pushes equal and
opposite, and along the line between the lumps), a new A6 id with our universe's rule and the bent rule (the pushes
equal and opposite, at a set angle to that line), refused for every system outside Tier 6's lumps. A preset
`SELF_SPINNING_BODY`: a free dumbbell in the bent world spins itself up, its angular momentum growing at the rate the
bent pair's torque gives, beside the same body in our universe at rest. The test: the bent body's angular momentum
after 1 s equals the pair's torque times 1 s within its range. The review checks the bend in `UNIVERSES.md`'s table.

### Sprint P11: Newton's bucket in a turning frame (historical apparatus)

A preset `NEWTONS_BUCKET`: water parcels at rest in a frame turning at ω about a vertical axis, the surface where the
centrifugal and gravitational potentials sum to a constant, z = ω² r² / (2 g), drawn beside the bucket's flat surface
before it turns, with the frames' views side by side; the explainer tells the Scholium to the Definitions (1687) as
Newton argued it. The test: the parcels' equilibrium heights lie on the paraboloid within their ranges. The review
checks `historical_presets.md` rows 79 and 136.

### Sprint P12: Euler's equations in their own form (historical apparatus)

The worker reads Euler's equations as he printed them (*Mém. Acad. Sci. Berlin*, 1765, the free body's three
equations) and adds to `tier6.md` and `POINSOT_CONSTRUCTION`'s explainer the equations in his notation mapped term by
term to the engine's ω̇ = I⁻¹((Iω) × ω), with Poinsot's 1834 construction as he drew it (owner notes 2026-10-07,
item 3). The checkable result: the passage with page references. The review checks the mapping.

### Sprint P13: the Moon's figures from records (rule 3)

The worker replaces the Moon's mass 7.35e22 kg (`tier6_3d.py:175`) by Tier 5's Moon record (G M over G, labelled) and
the repeated `EARTH_SPIN`, `EARTH_RADIUS` and `AU` (`tier6.py:25`, `tier6_3d.py:34-36`) by the records Tier 5's P5
builds. The test: no figure of the Earth or the Moon remains a literal in the Tier 6 presets. The review re-runs
`MOON_LIBRATION` against its explainer.

### Sprint P14: a body in space from the sandbox (A6.15 to A6.20)

The worker adds a control for `Scene.add_body_in_space`: a shape from `shapes.py` with its size, the start's angular
velocity and orientation, with the Poinsot view. The test: a `viz` test adds an ellipsoid and reads its three moments
back. The review starts a body near its middle axis and watches it flip.

### Sprints P15 to P18: the lesson told law by law (docs/guides/project-style.md, "The tier notes"; worlds.md section 6; item 36)

The worker rewrites `tier6.md`'s story around its runs, one law per sprint, each with "Why it must be so", "What breaks
without it" and "The numbers" read from its presets: P15 rotation's first law and torque (`SPINNING_WHEEL`,
`MOTOR_SPINS_A_WHEEL`, `BRAKED_FLYWHEEL`, `COUPLE_AND_PUSH`); P16 the moment of inertia (`ONE_TORQUE_THREE_SHAPES`,
`WHERE_THE_MASS_IS`, P9's rod); P17 the turning frame (`BALL_ACROSS_A_MERRY_GO_ROUND`, the three Foucault presets);
P18 the free body in three axes (`TENNIS_RACKET_FLIP`, `POINSOT_CONSTRUCTION`, `TOUTATIS_TUMBLES`). Scope and The
mathematics move after the story into the reference part. The checkable result: every figure in each section appears in
its preset's `tools/run_preset.py` output. The review re-runs one preset per section.

### Sprint P19: the families of Tier 6 in the notes (item 69)

The worker adds the table "Every topic and its family" (torque and inertia; the turning frame; the free body; the pull
across a body), the six slots each, a preset key or "missing" with its sprint. Its breakdowns: a flywheel spun past its
material's strength (hoop stress ρ ω² r² against the record's tensile strength, a preset after Tier 7's records) and
P8's speed of sound. The checkable result: every key loads. The review checks the slots.

### Sprint P20: Tier 6's classification (C14), after sprint 2

The worker sets each A6 id's `liftable` slot with its reason, by sprint 2's kinds (A6.17's unit quaternion and A6.15's
positive moments `HELD`). The test: Tier 6's C14 registry test. The review reads each reason.

### Sprint P21: the explainers, the walkthrough and the Measured rows read from runs

The worker runs the 17 presets and checks every figure of their explainers' moments and of `tier6.md`'s "Measured and
logged" against the output, fixing each that differs, and adds `FOUCAULT_PENDULUM_ON_A_TURNTABLE` to the walkthrough.
The checkable result: the list of keys, each marked checked with the count of figures read. The review re-runs three
presets.

### Sprint P22: the presets in vector notation, after Tier 1's P8

As Tier 1's P9: `tier6.py` (29 component-built vectors), `tier6_3d.py` and `tier6_thought.py`. The test: every preset's
readings unchanged bit for bit. The review reads each changed line.
