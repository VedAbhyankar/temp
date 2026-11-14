# Tiers 2, 3 and 4: the rigour audit

Written 2026-10-13 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 2), the physics from Tier 2
upward. It audits `engine/tier2_dynamics/` (`closed_form.py`, `frames.py`, `pairs.py`, `particle.py`, `units.py`,
`assumptions.py`), `engine/tier3_energy/` (`energy.py`, `heat.py`, `units.py`, `assumptions.py`) and
`engine/tier4_momentum/` (`collisions.py`, `momentum.py`, `rocket.py`, `descartes.py`, `units.py`,
`assumptions.py`), 1430 lines, and the simulation lines that enforce their assumptions: the registry entries A2.11 to
A2.21, A3.8 to A3.13 and A4.8 to A4.16 in `simulation/assumptions.py`, `Scene._collide` and `_descartes_after` in
`simulation/scene.py`, the Aristotle step, and `simulation/rockets.py`'s `tsiolkovsky`. `Quantity` belongs to
`wip/rigor-tier0`, the vector to the Tier 1 audit (`docs/rigor/tier1_vectors_audit.md`), the logarithm to
`wip/rigor-functions`; this audit cites them where Tiers 2 to 4 lean on them.

Line numbers are those of `main` at eaf5f804 (the three packages and `simulation/scene.py` are unchanged since
3570c9fc, where the reading began).

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, every rounding
counted. Each function was also asked whether one range enters twice (the dependency problem: Moore, Kearfott and
Cloud, *Introduction to Interval Analysis*, SIAM 2009, section 4.1), whether its refusals raise with an assumption id
on the line of the check, whether its dimensions are checked, whether it is written in vector notation, and whether
the law it computes is a named function.

The soundness run took random boxes with radii from 1e-8 to 1e-1 and evaluated each function exactly in
`fractions.Fraction` at the corners, the centre and random rational points of each box, each box being
value ± radius taken exactly. A first run that took the corners from `lower` and `upper` reported 52 failures in the
anisotropic acceleration; `lower` and `upper` are themselves outward bounds (quantity.py:303-312), so those corners
lay one unit in the last place outside the box, and the failures were the test's. With the boxes taken exactly:

| function | boxes | exact points | failures |
|---|---:|---:|---:|
| `closed_form.acceleration`, anisotropic, δ in (−0.4, 0.9) | 300 | 6000 | 0 |
| `collisions.elastic`, two axes, exact n from exact places | 300 | 7200 | 0 |
| `collisions.stuck` | 300 | 7200 | 0 |
| `collisions.line_of_centres`, three axes | 1000 | 24 000 | 0 |

The width of a result was measured against the exact hull where the hull is known in closed form (the anisotropic
acceleration, monotone in each input) and against an inner hull of 12 sampled points where it is unknown (the
elastic collision; this ratio overstates the excess, since a sampled hull lies inside the exact one).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the function is clean), defect (a rule of the sweep
is broken, or an input the assumption refuses is accepted), gap (the result holds and is wider than it need be, or a
piece the theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | closed_form.py:74-88 | a = F (1/m), our universe (A2.3) | holds | F and m each enter once; scalar times vector |
| H2 | closed_form.py:89-91 | a = M⁻¹ F with M = m (1 + δ ŷŷ) (A2.21) | holds, wide (G1) | 0 failures in 6000 exact checks; M⁻¹ derived in section 4.1 |
| H3 | closed_form.py:94-103 | W = m g (A2.7) | holds | one product per axis |
| H4 | closed_form.py:106-138 | a mass or a sum of masses surely nonzero, positive in our universe (A2.2) | holds | a range holding zero is refused in every universe; the messages lack ids (D9) |
| H5 | frames.py:15-44 | x' = x − X, F = −m A, a' − F/m (A2.20) | holds | each input once; the frame's dimension check is missing (D4) |
| H6 | pairs.py:13-31 | F₂₁ = −F₁₂ and the pair's sum (A2.18) | holds | negation is exact; `balanced` asks whether 0 lies in each range, with no tolerance |
| H7 | particle.py:74-85 | a held over the step, Tier 1's Euler widened by ½\|a_i\|dt² (A2.3, A2.5) | holds | a force constant over the step (A2.5) makes the widening the whole truncation (Tier 1 audit, H11) |
| H8 | energy.py:20-37, 57-67 | W = F · d, P = F · v, U = −m g · (x − x_ref) | holds | each component once; dimensions checked by `checked_vector` |
| H9 | heat.py:23-37 | C = m c, ΔT = Q / C (A3.12) | holds as the constant-C model | the model error is not carried (D11); negative inputs pass (D6) |
| H10 | momentum.py:21-64 | p = m v, J = F dt, Σ m v (A4.1, A4.2, A4.3) | holds | scalar times vector; the duration's sign refused (id missing, D9) |
| H11 | collisions.py:65-109 | n = d/\|d\| with a range holding every direction the places allow (A4.5) | holds | 0 failures in 24 000 exact checks; the derivation is checked step by step in section 4.2 |
| H12 | collisions.py:112-149 | the elastic and the sticking collisions in closed form, with the reaction λ (A4.3, A4.6, A4.7) | holds, wide (G2, G3) | 0 failures in 7200 exact checks each; derived in section 4.3 |
| H13 | rocket.py:35-73, 97-105 | T = −ṁ u, v' = v − (dm/m) u, a stage dropped (A4.13, A4.14) | holds | v' from m v = (m − dm) v' + dm (v' + u); each input once |
| H14 | rocket.py:76-94 | Σ dm/m_k ≤ ln(m₀/m_N) ≤ Σ dm/m_{k+1} (A4.13) | holds for positive masses | section 4.5; negative masses pass (D5); wide (G4) |
| H15 | descartes.py:19 | rule 6's rebound, three quarters of B's speed (art. 51) | holds | a figure of the rule's own text, exact, cited on its line |
| D1 | energy.py:52, 54 | K = ½ m \|v\|² (A3.3) | defect | v · v multiplies each component by itself as two independent ranges (Tier 1 audit, D1): a 1 kg body at (0 ± 1, 0) m/s has K in [−0.50, 0.50] J against the exact [0, 0.5]; at (2 ± 1, 0) m/s, [−0.50, 4.50] J against [0.5, 4.5]. A3.3's K ≥ 0 in our universe is checked nowhere. Line 54's `size * size` has the same fault |
| D2 | closed_form.py:40-51 | v = F (1/R), Aristotle's law (A2.3 bent) | defect | R's dimension is unchecked and `checked_resistance` is not called: R = 2 (a plain number) returned (0.5, 0) kg m/s² as a velocity; R = 1e9 kg/s, above `THICKEST`, was accepted |
| D3 | closed_form.py:74-91 | δ within (−0.5, 1] (A2.21) | defect | `acceleration` does not call `checked_anisotropy`: δ = −0.9 was accepted and gave a_y = 10 m/s² from 1 N on 1 kg. The scene checks δ when the bend is set (bends.py:425); the engine function trusts its caller |
| D4 | frames.py:23-29 | the frame force −m A in newtons (A2.20) | defect | A's dimension is unchecked: a velocity (1, 0) m/s gave a "force" (−1, −0) kg m/s. A2.2's registry says frames keep masses positive, and `frame_force` takes `signs` and passes a negative mass where the scene states "either"; `unexplained` takes no `signs` and refuses one (section 7, item 4) |
| D5 | rocket.py:84-94 | the bracket of ln(m₀/m_N) needs positive masses | defect | (2 kg, −1 kg) returned lower 1.5 and upper −3, a bracket of ln(−2) whose ends are crossed; only the earlier mass of each pair passes `require` |
| D6 | heat.py:23-27 | C = m c is surely positive (A3.12) | defect | a mass of −1 kg returned C = −4186 J/K; A3.12 states C surely positive and `warming` alone checks it |
| D7 | collisions.py:39-62; scene.py:2861-2867 | whether two bodies touch and close (A4.4, A4.5) | defect | both are decided on `.value`, the ranges dropped: places (0 ± 0.2, 0) m and (1.05, 0) m with radii 0.5 m allow a contact (the distance spans 0.85 to 1.25 m against a reach of 1 m), and `touching` returned False. The registry labels the decision ("decided on the values the steps reached") and states no size for its error (rule 1) |
| D8 | descartes.py:17-131; scene.py:373-400 | Descartes's rules on ranges | defect | the module takes and returns bare floats (tool findings R1 at 86, 87, 100, 104); `SAME = 1e-3` (descartes.py:26) is a tolerance with no derivation, its comment naming A4.9's step error without a bound; `_descartes_after` drops every range (`.nominal()`, `.value` at 380-388), casts the float `ua2 − ua` to an exact `Quantity` (390-391), and checks the quantity of motion with `math.isclose(rel_tol=1e-9, abs_tol=1e-12)` (392-396), two bare tolerances |
| D9 | listed in the evidence | every refusal names its assumption on the line and in its message | defect | no id in the message: closed_form.py:35 (A2.3), 57 (A2.2), 70 (A2.21), 118 (A2.2), 144 and 146 (`checked_vector`, used for A2.4, A3.2, A4.1 and others); particle.py:28 (A1.2), 52 (A2.8), 71 (A2.4); frames.py:49 and pairs.py:36 (A1.1); momentum.py:42 and 58 (A4.2); descartes.py:58, 68, 88 (`NotInTheRules`, A4.16); scene.py:383 (A4.16), 3155 (A4.10, with A4.3 or A4.6 as the case may be) |
| D10 | engine/tier2_dynamics/assumptions.py, tier3, tier4 | each assumption enforced where a check is possible, and the registry says why where none is | defect | the tool's 20 registry findings, ruled one by one in section 3: A2.4, A2.8, A3.3, A4.2 and A4.4 have a possible check with no id on its line; A2.5, A2.6, A2.7, A2.9, A2.10, A3.1, A3.2, A3.4 to A3.7, A4.1 and A4.5 to A4.7 hold by construction or are enforced elsewhere, and their entries name neither the line elsewhere nor the reason no line can check them. Tier 0's `Assumption` has no field for the reason a check is impossible |
| D11 | heat.py:9-13, 30-37 | ΔT = Q/C with C constant over the rise (A3.12) | defect | a truncated model whose model error is stated in the docstring (about 5e-5 of ΔT over Joule's 0.3 K, from water's specific heat changing by about 0.3 % between 10 and 30 °C) and not carried in the result (rule 7); the 0.3 % is "a figure not re-read" and sits in no dataset record (rule 3). Section 4.6 turns the model into a proven enclosure |
| D12 | scene.py:3093-3160 (A4.9) | a contact resolved at the end of the step | defect | the true contact lies within the step (A4.9), and the line of centres and the velocities are taken at the step's end, where the bodies overlap. The difference is a model error the result does not carry (rule 7): the velocities at the step's end are off by the impulse's change over the step, c_i \|k(τ) − k(0)\|, which is zero under a common pull head on and 2\|w·n\| dt for a bounce on a fixed floor, and the places by τ (v_i⁺ − v_i) (section 4.4) |
| G1 | closed_form.py:89-91 | a = M⁻¹ F, its width | gap | δ enters twice in δ/(1 + δ), and F_y twice in F_y − F_y δ/(1 + δ). Over 300 boxes a_y came out a median 1.14 and at most 2.87 times as wide as the exact hull. The form a = (1/m)(F_⊥ + F_y (1/(1 + δ)) ŷ) uses each input once (section 4.1) |
| G2 | collisions.py:127-131 | the elastic collision, its width | gap | n enters twice in ((v₁ − v₂) · n) n, v₁ twice, and m₂ twice in 2λm₂/(m₁ + λm₂). Against a 12-point inner hull v₁' came out a median 1.54 and at most 46.2 times as wide. The mass factors 2/(1 + m₁/(λm₂)) and 2/(1 + λm₂/m₁) use each mass once (section 4.3) |
| G3 | collisions.py:147-149 | the sticking collision, its width | gap | each mass enters twice; v' = v₂ + (v₁ − v₂) (1/(1 + λm₂/m₁)) uses each mass once (section 4.3) |
| G4 | rocket.py:92-93 | the bracket's terms | gap | `drop / before` takes `before` twice; (b − a)/b = 1 − a/b takes it once (section 4.5) |
| G5 | closed_form.py:25, 62, 69; collisions.py:25 | the scope of the bent laws: R ≤ 10⁶ kg/s, δ in (−0.5, 1], λ in [0, 2] | gap | none is derived. The mass tensor m (1 + δ ŷŷ) is positive for every δ > −1 (its eigenvalues are m and m (1 + δ)), so −0.5 is a choice whose reason is unstated; the bounds 10⁶ kg/s, 1 and 2 carry no reason. These bound the alternate universes; they are no tolerances, and the owner decides them (section 7, item 3) |
| G6 | engine/tier4_momentum/rocket.py; simulation/rockets.py:308-311 | the rocket equation Δv = u ln(m₀/m₁) as a named law of Tier 4 | gap | it lives in `simulation/rockets.py` as `tsiolkovsky`, on Tier 9's logarithm, since Tier 4 cannot import Tier 9. `log_bracket` is a quadrature (left and right Riemann sums with a proven bracket) and is absent from `docs/rigor/operators_inventory.md` |
| G7 | scene.py:4325-4340 | the Aristotle step's widening by \|m\| dg dt / R (A2.3, A5.28) | gap | the region the weight's variation is taken over is built from x₁ before x₁ is widened; the step needs an a-priori enclosure of the path over the step (section 4.8) before dg over that region bounds the error |
| G8 | closed_form.py:89 | ŷ in vector notation | gap | ŷ is built component by component (`Quantity(float(i == 1))`) and cast to a `Vector`; a basis vector ê_k of Tier 1 would name it. The per-axis bound vectors of collisions.py:100-108 are error bounds axis by axis and hold as written |

Dimensions are checked at every function except three: `aristotle_velocity` (R, D2), `frame_force` (A, D4) and
`log_bracket` (the last mass, D5). `seen`, `imbalance` and `unexplained` rely on vector subtraction and addition,
which refuse mixed dimensions (A1.4). Every law the brief names is a named function except the rocket equation (G6):
`acceleration` (F = m a), `weight`, `work`, `kinetic`, `potential`, `power`, `of` (p = m v), `impulse`,
`elastic`, `stuck`, `thrust`, `shed`, `dropped`, `reaction` (the third law), `aristotle_velocity`, and
`descartes.collide` with its seven rules. No physical figure is written in the three packages' code, save rule 6's
three quarters (H15) and the docstring's 0.3 % (D11).

## 3. The tool's 73 findings, ruled

Counts: 16 defects, 15 gaps, 42 false positives. A finding ruled defect or gap points to the row of section 2 that
carries the fix; a false positive says why.

### Tier 2 (31): 8 defects, 5 gaps, 18 false positives

| line | rule | verdict | why |
|---|---|---|---|
| closed_form.py:91 | R1 | false positive | `1.0 + anisotropy` is a float added to a `Quantity`, a `Quantity`; the line's real fault is width (G1) |
| assumptions.py:111 (A2.4) | R4 | defect | particle.py:69-71 checks a force is a vector of newtons on the body's axes; neither line names A2.4 (D9, D10) |
| assumptions.py:123 (A2.5) | R4 | gap | the clearing at particle.py:85 is construction; nothing can fail; the entry should state that (D10) |
| assumptions.py:131 (A2.6) | R4 | gap | follows from A2.3 and exact zero arithmetic; nothing to check; the entry should state that |
| assumptions.py:139 (A2.7) | R4 | gap | the law W = m g is the function; nothing to check |
| assumptions.py:151 (A2.8) | R4 | defect | particle.py:52 raises and its message lacks A2.8 (D9) |
| assumptions.py:159 (A2.9) | R4 | gap | where a force came from is invisible to the particle; no check is possible; the entry should give that reason |
| assumptions.py:168 (A2.10) | R4 | gap | the scene's frame is inertial by definition; no check is possible; the entry should give that reason |
| closed_form.py:19, 20 | R4 | false positive (2) | the names of the signs; the check is at 56 and 117 |
| closed_form.py:24 | R4 | false positive | our universe's resistance, a constant |
| closed_form.py:25 | R4 | false positive | a constant; its value is underived (G5) |
| closed_form.py:32 | R4 | false positive | selects our universe; nothing is refused there |
| closed_form.py:34 | R4 | defect | the raise at 35 lacks A2.3 in its message (D9) |
| closed_form.py:56 | R4 | defect | the raise at 57 lacks A2.2 (D9) |
| closed_form.py:61 | R4 | false positive | our universe's δ, a constant |
| closed_form.py:62 | R4 | false positive | a constant; underived (G5) |
| closed_form.py:69 | R4 | defect | the raise at 70 lacks A2.21 (D9) |
| closed_form.py:87, 90 | R4 | false positive (2) | 87 selects our universe; 90 is the law's line |
| closed_form.py:103 | R4 | false positive | `checked_mass` raises, naming A2.2 at 120 and 122 |
| closed_form.py:117 | R4 | defect | the raise at 118 lacks A2.2 (D9) |
| frames.py:28 | R4 | false positive | `checked_mass` checks |
| frames.py:39 | R4 | false positive | A2.10 has no possible check (its registry gap is counted at assumptions.py:168) |
| particle.py:27 | R4 | defect | the raise at 28 lacks A1.2 (D9) |
| particle.py:31, 32, 82 | R4 | false positive (3) | the callee checks and raises |
| particle.py:52 | R4 | defect | the raise lacks A2.8 in its message (D9) |
| particle.py:72 | R4 | false positive | the law's line, the sum of forces; A2.4's check is at 69-71 |
| closed_form.py:28 | R6 | false positive | `require` checks R's dimension at 31 before `.value` is read; `.value == 0.0` tests our universe's exact zero. The missing check is in `aristotle_velocity` (D2), which the tool did not flag |

### Tier 3 (15): 1 defect, 6 gaps, 8 false positives

| line | rule | verdict | why |
|---|---|---|---|
| energy.py:52, 54 | R1 | false positive (2) | 0.5 times a `Quantity` is a `Quantity`, exact; the lines carry a fault the tool did not name, the dependency of D1 |
| assumptions.py:12 (A3.1) | R4 | gap | the dot product's checks are Tier 1's (A1.1, A1.4); the entry should name them |
| assumptions.py:24 (A3.2) | R4 | gap | a law; its inputs' dimensions are checked by `checked_vector`, which should name the id (D9) |
| assumptions.py:35 (A3.3) | R4 | defect | K ≥ 0 for a positive mass is checkable and is broken (D1) |
| assumptions.py:48 (A3.4) | R4 | gap | a law; as A3.2 |
| assumptions.py:60 (A3.5) | R4 | gap | that no step reads an energy is an import rule; `tests/test_architecture.py` can hold it, and the entry should say where |
| assumptions.py:76 (A3.6) | R4 | gap | a law; as A3.2 |
| assumptions.py:86 (A3.7) | R4 | gap | units by construction; the dimension algebra of Tier 0 enforces the sums |
| energy.py:50, 67, 77 | R4 | false positive (3) | `checked_mass` checks, or the line reads the signs to pass on |
| energy.py:51, 53 | R4 | false positive (2) | they select the universe's norm; nothing is refused |
| units.py:9 | R4 | false positive | the kelvin's definition |

### Tier 4 (27): 7 defects, 4 gaps, 16 false positives

| line | rule | verdict | why |
|---|---|---|---|
| collisions.py:131 | R1 | false positive | 2.0 times a `Quantity`; the line's fault is width (G2) |
| descartes.py:86, 87, 100, 104 | R1 | defect (4) | bare floats in and out (D8) |
| assumptions.py:15 (A4.1) | R4 | gap | a law; as A3.2 |
| assumptions.py:23 (A4.2) | R4 | defect | momentum.py:57-58 refuses a negative duration with no id (D9) |
| assumptions.py:67 (A4.4) | R4 | defect | the contact is decided on dropped ranges (D7) |
| assumptions.py:79 (A4.5) | R4 | gap | where the centres may coincide the line widens to every direction and the run goes on (a sound enclosure, section 4.2); the entry should say that this widening is its check |
| assumptions.py:99 (A4.6), 112 (A4.7) | R4 | gap (2) | enforced by A4.10's check at scene.py:3155, whose message names no id (D9); the entries should name it |
| collisions.py:24, 25 | R4 | false positive (2) | constants; 25's upper bound is underived (G5) |
| collisions.py:91, 98 | R4 | false positive (2) | the designed answer is a widening to every direction, sound (section 4.2) |
| collisions.py:124, 126, 129, 143, 148 | R4 | false positive (5) | the callees check and raise; `checked_total` names A2.2 at 135-136 |
| collisions.py:130, 142 | R4 | false positive (2) | derivation comments |
| descartes.py:27 | R4 | defect | `SAME` cites A4.9 with no bound derived from it (D8) |
| momentum.py:27; rocket.py:54, 101 | R4 | false positive (3) | `checked_mass` checks |
| rocket.py:76 | R5 | false positive | `log_bracket` computes no logarithm; it brackets one by two Riemann sums, a quadrature with a proven bound (G6) |

## 4. The proofs the sprints rest on

### 4.1 The inverse of the anisotropic mass (H2, G1)

Let P = ŷŷ, so P² = P. For δ ≠ −1, (I + δP)(I − δ/(1 + δ) P) = I + δP − δ/(1 + δ) P − δ²/(1 + δ) P = I +
P (δ(1 + δ) − δ − δ²)/(1 + δ) = I. Hence M⁻¹ = (1/m)(I − δ/(1 + δ) P), and a = M⁻¹F has a_y = F_y/(m(1 + δ)) and
a_⊥ = F_⊥/m, F_⊥ = F − (F · ŷ)ŷ. M's eigenvalues are m (on the plane across ŷ) and m(1 + δ) (along ŷ), so M is
positive for m > 0 exactly when δ > −1. In a = (1/m)(F_⊥ + (F_y (1/(1 + δ))) ŷ), each of F_x, F_y, m and δ occurs
once, and an interval expression in which each variable occurs once evaluates to the exact range of the expression
over the box, up to the outward rounding (Moore, Kearfott and Cloud 2009, the theorem on single-use expressions).
F_⊥ is built as Σ_{k≠y} F_k ê_k, scalars times basis vectors, so no component enters twice.

### 4.2 The line of centres (H11)

Let d = d₀ + D with |D_i| ≤ r_i, n₀ = d₀/|d₀|. Put a = D · n₀ and D⊥ = D − a n₀. Then |a| ≤ Σ|n₀_i| r_i = R, and
D⊥_j = D_j (1 − n₀_j²) − n₀_j Σ_{i≠j} n₀_i D_i, so |D⊥_j| ≤ P_j = (1 − n₀_j²) r_j + |n₀_j| Σ_{i≠j} |n₀_i| r_i.
Then d = (|d₀| + a) n₀ + D⊥ with D⊥ · n₀ = 0, so for |d₀| > R the angle θ between d and n₀ satisfies
cos θ = (|d₀| + a)/|d| > 0 and tan θ = |D⊥|/(|d₀| + a) ≤ s = √(Σ P_j²)/(|d₀| − R). Since n = d/|d|,
n_i − n₀_i = (cos θ − 1) n₀_i + D⊥_i/|d|. By Bernoulli's inequality (1 + u)^(−1/2) ≥ 1 − u/2 for u ≥ 0, so
1 − cos θ = 1 − (1 + tan²θ)^(−1/2) ≤ tan²θ/2 ≤ s²/2; and |d| ≥ |d₀| + a ≥ |d₀| − R. Hence
|n_i − n₀_i| ≤ (s²/2)|n₀_i| + P_i/(|d₀| − R), the code's bound. The code evaluates it with n₀ and |d₀| as
enclosures; the exact n₀ lies in its range, so the upper end of the evaluated bound is at least the bound at the
exact n₀, and `room.lower` is at most the exact |d₀| − R. Where |d₀| − R may be zero or less every component lies in
[−1, 1] (Tier 1 audit, section 4.4), the 0 ± 1 the code returns.

### 4.3 The collisions (H12, G2, G3)

With the impulses along n and the first body's λ times the second's, m₁(v₁' − v₁) = −λm₂(v₂' − v₂), write
v₁' = v₁ − α n, v₂' = v₂ + β n, so m₁α = λm₂β. Elastic: the normal relative velocity reverses,
(v₁' − v₂') · n = −c with c = (v₁ − v₂) · n, so α + β = 2c. Then β = 2m₁c/(m₁ + λm₂) and α = 2λm₂c/(m₁ + λm₂),
the code's lines 127-131. Sticking: v₁' = v₂' = v', and m₁(v' − v₁) = −λm₂(v' − v₂) gives
v' = (m₁v₁ + λm₂v₂)/(m₁ + λm₂), line 149. With w = λm₂, for m₁ and w surely nonzero:
2w/(m₁ + w) = 2/(1 + m₁/w), 2m₁/(m₁ + w) = 2/(1 + w/m₁), and v' = v₂ + (v₁ − v₂) (1/(1 + w/m₁)), since
(m₁v₁ + wv₂)/(m₁ + w) − v₂ = m₁(v₁ − v₂)/(m₁ + w). In each factor each mass occurs once. Where λ's range holds 0, w's
range holds 0, and the forms with 1/w do not apply; the factor 2w/(m₁ + w) stays there.

### 4.4 A contact within the step (D12)

The scene finds a contact after a step, from the step's end values: places x₁, x₂, velocities v₁, v₂ (vectors, each
with its range) and pulls a₁, a₂, the accelerations the forces give each body over the step. It resolves the contact
at the step's end t, where the bodies overlap. The contact happened at t_c = t − τ, with τ in [0, T]. T = dt when the
contact is decided on the nominal places, as now (A4.9); when the places carry ranges, the true contact may precede the
step that shows the overlap, and T grows to dt + ρ/(u·n), with ρ the radius of the gap along the line of centres and
u·n the closing speed (Sprint 13, D7, sets it). The derivation below holds for any T.

Notation, as in `collisions.elastic`: d = x₁ − x₂ the separation, n = d/|d| the unit normal, u = v₁ − v₂ the relative
velocity, w = a₁ − a₂ the relative pull, u⊥ = u − (u·n) n the part of u across the line of centres. The reaction λ is 1
in our universe; c₁ = 2λm₂/(m₁ + λm₂), c₂ = 2m₁/(m₁ + λm₂) for an elastic contact, f = m₁/(m₁ + λm₂) for sticking.

Before the contact. Over a step the forces are constant (A2.5), so body i moved as x_i(s) = x_i − (t − s) v_i +
½(t − s)² a_i and v_i(s) = v_i − (t − s) a_i. At the contact, with one τ for both bodies:

    X_i = x_i − τ v_i + ½τ² a_i,    V_i = v_i − τ a_i,
    d_c = d − τ u + ½τ² w,           u_c = u − τ w.

The relative quantities at the contact depend on the relative velocity and the relative pull alone.

The contact. Elastic: V₁' = V₁ − c₁ k, V₂' = V₂ + c₂ k, with k(τ) = (u_c·n_c) n_c and n_c = d_c/|d_c|. Sticking:
V' = V₂ + f u_c for both.

After the contact. Each body moves for τ with its new velocity under its own pull, which the contact does not change
(A2.5, an impulse acts at one moment, A4.5). At the step's end, elastic:

    v₁⁺ = V₁' + τ a₁ = v₁ − c₁ k(τ),    v₂⁺ = V₂' + τ a₂ = v₂ + c₂ k(τ).

The pull over the step cancels from each body's own velocity: the velocity at the step's end is the step-end
velocity before the contact, changed by the impulse taken at the contact. Sticking:

    v₁⁺ = v₂ + f u + (1 − f) τ w,    v₂⁺ = v₂ + f u − f τ w.

The places. Without the contact the scene carries body i from X_i to x_i = X_i + τ V_i + ½τ² a_i; with it, the body
reaches X_i + τ V_i' + ½τ² a_i. The two differ by τ (V_i' − V_i) = τ Δ_i, with Δ_i = V_i' − V_i = v_i⁺ − v_i the
velocity change, the same at the contact and at the step's end (elastic Δ₁ = −c₁ k, Δ₂ = c₂ k; sticking
Δ₁ = −(1 − f) u_c, Δ₂ = f u_c). So

    x_i⁺ = x_i + τ (v_i⁺ − v_i),

exact for the true τ, with both velocities taken at the step's end. Written with the step-end velocity before and the
contact's velocity after, V_i' − v_i = Δ_i − τ a_i, and the shift |V_i' − v_i| T falls short of |Δ_i| T by up to
|a_i| T² along a_i: that form needs the term |a_i| T² beside it.

The model error. Resolving at the step's end takes k(0) = (u·n) n and, for sticking, drops the τ w terms. The
velocities at the step's end are off by

    elastic:  δv₁ = −c₁ (k(τ) − k(0)),  δv₂ = c₂ (k(τ) − k(0));
    sticking: δv₁ = (1 − f) τ w,         δv₂ = −f τ w,

and the places by τ Δ_i. Sticking's error is linear in τ and exact as written. For the elastic contact, d_c moves by
−u to first order in τ, so n turns at the rate dn/dτ = −u⊥/|d|, and

    dk/dτ (τ = 0) = −(w·n) n − (|u⊥|²/|d|) n − ((u·n)/|d|) u⊥,

the first two along n, the third across it. To first order in T:

    |k(τ) − k(0)| ≤ T [ |w·n| + |u⊥|²/|d| ] along n,  and  T |u·n| |u⊥|/|d| across n.

The terms omitted are of order T², each smaller than the first-order term by about |u| T/|d| (the angle the line of
centres turns in T) or |w| T/|u| (the closing speed's change in T). The code does not use the series: it encloses
k(τ) over τ in [0, T] directly, which holds at every order.

Three cases.

1. A common pull (w = 0), head on (u⊥ = 0): u_c = u and n_c = n for every τ, so k(τ) = k(0) and the velocities at the
   step's end are exact. Only the places carry an error, τ Δ_i, up to |Δ_i| T. A contact resolved at the step's end
   under a common pull is right in its velocities; this is the case of two balls falling together.
2. A common pull, oblique (w = 0, u⊥ ≠ 0): the line of centres turns by up to |u⊥| T/|d|, and the velocities carry
   c_i T (|u⊥|²/|d| along n and |u·n||u⊥|/|d| across it) at first order.
3. Different pulls, a body against a fixed one (a floor not in the pull, w = a₁ − 0): head on, |k(τ) − k(0)| =
   |w·n| τ, so the bouncing body's velocity is off by up to c_i |w·n| T, which is 2|w·n| T for a massive floor
   (c → 2). The ball strikes at its speed at the contact, V, rebounds at V, and by the step's end has slowed to
   V − gτ; resolved at the step's end it strikes at V + gτ and leaves at V + gτ: the error is 2gτ.

What the code carries. τ is one Quantity, the range [0, T] s, shared by both bodies, and every vector below is
built as a scalar times a vector or a sum of vectors:

    u_c = u − τ w,  d_c = d − τ u + (½ τ²) w,  n_c = d_c/|d_c|,  k = (u_c·n_c) n_c,
    v₁⁺ = v₁ − c₁ k,  v₂⁺ = v₂ + c₂ k                (elastic)
    v₁⁺ = v₂ + f u + ((1 − f) τ) w,  v₂⁺ = v₂ + f u − (f τ) w   (sticking)
    x_i⁺ = x_i + τ (v_i⁺ − v_i).

The scene keeps x_i⁺ and v_i⁺, the step's end values; the next step starts from them at t. Widening each body's
place and velocity by its own box (|v_i| T + ½|a_i| T², |a_i| T per axis) holds the contact too, and is wider: it
lets each body take its own τ, so the common pull no longer cancels from u_c and the closing speed in the impulse
carries |a₁| T + |a₂| T where the truth carries |w| T. The kept velocity must also be the step's end one: the
contact's V_i' misses τ a_i, up to |a_i| T, and a range built from the boxes need not hold it (equal masses, head on,
body 2 outside the pull: V₁' = V₂ = v₂, with no width from body 2, while v₁⁺ = v₂ + τ a₁).

The checks. Momentum is kept exactly at the step's end: m₁ v₁⁺ + λ m₂ v₂⁺ = m₁ v₁ + λ m₂ v₂, since m₁ c₁ = λ m₂ c₂
and the pulls act on both totals alike (A4.10, A2.18). Kinetic energy is kept at the contact (A4.6). At the
step's end the pulls have done different work on the paths with and without the contact, so the check is made at the
contact, on V_i = v_i − τ a_i and V_i' = v_i⁺ − τ a_i, with the same τ.

Omitted outside this model. A2.5 holds the pull constant over the step; the Earth's pull changes along a path by
(2g/R)|v| per second, so over a step of 0.1 ms at 4.4 m/s its effect on a velocity is 1.4 × 10⁻¹³ m/s, inside the
integrator's declared error the step-end values carry. The contact is an impulse (A4.5): a real ball's contact lasts
milliseconds, longer than these steps; that idealization is named in tier4.md, with its limit, and is no part of this
step's model error.

A worked check: `STACKED_BALL_DROP` (dt = 0.1 ms, the Earth's pull g = 9.821 m/s² at the floor, a heavy body of
10⁹ kg outside the pull, a basketball of 0.6 kg, a ping-pong ball of 2.7 g, every centre on one vertical line, so
u⊥ = 0 at both contacts), with T = dt.

- The basketball on the heavy body (case 3): w·n = g, c = 2 × 10⁹/(10⁹ + 0.6) = 1.9999999988, so the basketball's
  velocity at the step's end is off by up to 2 g dt = 1.9642 × 10⁻³ m/s, and the heavy body's by
  1.2 × 10⁻⁹ g dt = 1.2 × 10⁻¹² m/s. The basketball's place shifts by up to |Δ| dt = 8.866 m/s × 0.1 ms =
  8.9 × 10⁻⁴ m.
- The basketball on the ping-pong ball (case 1, nearly): both are in the Earth's pull, whose strength differs between
  centres 0.14 m apart by w = 2 g (0.14 m)/R = 4.32 × 10⁻⁷ m/s². The ping-pong ball's c is 2 × 0.6/0.6027 =
  1.99104, so this contact's own error on its velocity is 1.99104 × 4.32 × 10⁻⁷ m/s² × 0.1 ms = 8.6 × 10⁻¹¹ m/s.
  The basketball's velocity carries the floor's 1.9642 × 10⁻³ m/s into the impulse once, through u, so the
  ping-pong ball leaves at 13.2181 m/s with 1.99104 × 1.9642 × 10⁻³ = 3.91 × 10⁻³ m/s from the two contacts. Its place
  shifts by up to |Δ| dt = (13.2181 + 4.4338) m/s × 0.1 ms = 1.77 × 10⁻³ m.
- The apex: v δv/g = 13.2181 × 3.91 × 10⁻³/9.821 = 5.26 × 10⁻³ m from the speed, and 1.77 × 10⁻³ m from the place:
  7.0 × 10⁻³ m from the contacts, beside the integrator's declared error of the climb.

Against the runs: before Sprint 12 the leaving speed read 13.2181 ± 7.4 × 10⁻⁷ m/s, without the floor's 2 g dt;
Sprint 12's per-body boxes read ± 0.0108 m/s, 2.8 times the 3.91 × 10⁻³ derived here, from the floor bounce's 2.9 ×
10⁻³ (three times its 9.8 × 10⁻⁴ box, through the elastic form) and the second box on each ball. A run at 0.05 ms
moved the leaving speed by 0.0009 m/s; the floor's error at 0.1 ms is 2 g τ × 1.99104 for some τ in [0, 0.1 ms],
up to 3.9 × 10⁻³ m/s, which holds it. The places of both balls reach the floor with Euler's declared 0.22 mm; on
ranges (Sprint 13) that gives T = 0.1 ms + 0.22 mm/(4.433 m/s) = 0.15 ms at the floor and the leaving speed's error
grows to 5.9 × 10⁻³ m/s, a figure Sprint 13's run will read.

Sprint 13's run (2026-10-16, item 108) brackets the moment on both sides instead, τ in [−A, T] about the nominal
moment, with A + T = 2 (0.22 mm)/(4.433 m/s) = 0.1001 ms: the basketball leaves the floor at 4.43262 ± 0.00099 m/s
(2 g × 0.05 ms) and the ping-pong ball at 13.2167 ± 0.0020 m/s, 1.99104 times it, half the 3.91 × 10⁻³ m/s above for a
moment anywhere in [0, dt]; the apex reads 9.1555 ± 0.0054 m.

### 4.5 The logarithm's bracket (H14, D5, G4)

For 0 < m_{k+1} < m_k, 1/m lies between 1/m_k and 1/m_{k+1} on [m_{k+1}, m_k], so
(m_k − m_{k+1})/m_k ≤ ln(m_k/m_{k+1}) = ∫ dm/m ≤ (m_k − m_{k+1})/m_{k+1}; summing over k gives the bracket. For a
negative mass the integral crosses 1/m's pole at zero and the logarithm of a negative ratio has no real value, so the
bracket needs every mass surely positive. (b − a)/b = 1 − a/b and (b − a)/a = b/a − 1 in the reals, each with b and
a once.

### 4.6 The bath with a heat capacity that changes (D11)

With C(T) the bath's heat capacity, Q = ∫_{T₀}^{T₀+ΔT} C(T) dT. For C between C_min > 0 and C_max over the rise,
C_min ΔT ≤ Q ≤ C_max ΔT, so ΔT lies in [Q/C_max, Q/C_min]: a proven enclosure. The window is [T₀, T₀ + Q/C_min],
which holds the rise since ΔT ≤ Q/C_min. C_min and C_max over the window come from the dataset record of water's
specific heat with its uncertainty, the vessel's term added.

### 4.7 The kinetic energy (D1)

The Tier 1 audit's section 4.5: for x in [v − r, v + r], x² lies in [max(0, |v| − r)², (|v| + r)²]. K = ½ m Σ v_i²
then holds the exact range for a positive mass; for a negative mass (A2.2 bent) the product with m keeps the bound.

### 4.8 The path over an Aristotle step (G7)

The path solves x' = F(x)/R. If a box B holds x₀ and x₀ + [0, dt] F(B)/R ⊆ B, then the path stays in B over the
step (the a-priori enclosure of Picard's operator: Lohner 1987; Nedialkov, Jackson and Corliss, *Applied
Mathematics and Computation* 105, 1999), and the weight's variation over B bounds the error. Taking B
as the hull of x₀ and x₁ widened by a margin, and checking the inclusion, gives the region the code needs; a failed
inclusion refuses the step under A2.3.

## 5. The fix sprints, in order

Each sprint is one change of 5 to 10 minutes for a Haiku worker, a test that fails on `main` and passes after it,
and an Opus review of the proof. Sprints 1 to 7 are independent of each other and of other branches. Sprint 8 waits
for the Tier 1 audit's Sprint 1 (`_square`). Sprints 13 and 14 wait on the owner (section 7).

### Sprint 1: assumption ids on every refusal, through `enforce` (D9)

Waits for `docs/plans/creative_mode.md` C1 and C2 (`enforce`, `decide`). Each refusal D9 lists becomes one call
`enforce(id, holds, message, error, lift=kind)`, in the form of `creative_mode.md` section 5: `holds` is
`decide(...)` where a range decides the condition, and the plain boolean where a setting, a count or a type decides
it; the message keeps its words and `enforce` appends the id; `error` is the line's present class; the kind is the
one the table names, by the criterion of `creative_mode.md` section 2. A line that tests two conditions becomes one
call for each, as `checked_mass` does in that plan's section 3, example 1. `checked_vector` gains a parameter
`assumption` naming the id its caller enforces and passes it to its `enforce` calls; each caller passes its id (A2.4
for a force, A3.2 for a displacement, A4.1 for a velocity in momentum, and so on, read from the registry). Lines are
those of `main` at c9734071.

| Line | Id | Condition | Kind |
|---|---|---|---|
| closed_form.py:34-36 | A2.3 | R ≠ 0 | `HELD`: v = F / R divides by R |
| closed_form.py:34-36 | A2.3 | R > 0 | `INPUT`: v = F / R has a meaning for R < 0, a speed against the push |
| closed_form.py:34-36 | A2.3 | R ≤ `THICKEST` (10⁶ kg/s) | `INPUT`: the bend's chosen range (section 7, question 3), which item 88 (4) frees when A2.3 is lifted; `HELD` only if its reason, still to be stated, protects a range |
| closed_form.py:57 | A2.2 | `signs` one of `SIGNS` | `HELD`: a setting outside the list names no rule |
| closed_form.py:70-71 | A2.21 | δ ≠ −1 | `HELD`: M is singular there, and M⁻¹ of section 4.1 has no meaning |
| closed_form.py:70-71 | A2.21 | δ > −1 | `INPUT`: M positive (section 4.1); M⁻¹ is proven for every δ ≠ −1 |
| closed_form.py:70-71 | A2.21 | −0.5 < δ ≤ 1 | `INPUT`: the bend's chosen range (question 3), freed by item 88 (4) |
| closed_form.py:118-126 | A2.2 | the three calls of `creative_mode.md` section 3, example 1 | `INPUT`, `HELD`, `HELD`, as that example gives (sprint C11 writes them; this sprint leaves them to it) |
| closed_form.py:145-148 (`checked_vector`) | the caller's | a `Vector` of the given dimension | `HELD`: a type and a dimension |
| particle.py:28 | A1.2 | x is a `Vector` | `HELD`: a type |
| particle.py:52 | A2.8 | a massive body takes no set acceleration | `HELD`: the class holds no acceleration to set; a law of motion that sets one is a bend of its own |
| particle.py:71 | A2.4 | the force's axes are the body's | `HELD`: the vector's shape (A1.2), `AxisCountError` |
| frames.py:56 and pairs.py:36 | A1.1 | a `Vector` | `HELD`: a type |
| momentum.py:42 | A4.2 | at least one body | `HELD`: an empty sum has no dimension |
| momentum.py:58 | A4.2 | Δt ≥ 0, by `decide(duration, ">=", ZERO_S)` | `INPUT`: F Δt is proven for either sign of Δt |
| descartes.py:58, 68, 88 | A4.16 | the rules give an outcome | `HELD`: `NotInTheRules`, a law with no outcome |
| scene.py:382-383 | A4.16 | the centres apart, by `decide` | `HELD`: no line between them |
| scene.py:3154-3155 | A4.10 | the conservation laws kept | `EVENT`: `creative_mode.md` section 3, example 3 (sprint C12 writes it; this sprint leaves it to it); the message names A4.3 or A4.6 beside it |

Each id's `liftable` slot is left to Tiers 2 to 4's classification sprint, `creative_mode.md` C14. The test, in
`tests/test_tier2_dynamics.py`: one parametrised test calls each refusal and checks that its message ends with the id
in parentheses and that its `assumption_ids` is that id; inside `lifting` with a stub ledger that lifts every id, each
`HELD` call still raises and each `INPUT` call returns False. The review checks each id against its registry
statement and each kind against the criterion.

### Sprint 2: Aristotle's law checks its medium (D2, A2.3)

The worker makes `aristotle_velocity` call `checked_resistance(resistance)` and then refuse our universe's exact
zero with A2.3 named. The test: R = 2 (a plain number) raises `DimensionError`; R = 10⁹ kg/s raises naming A2.3; the
two Aristotle tests in `tests/test_universes_batch2.py` still pass. The review checks that the scene's calls at
scene.py:4333 and 4340 pass the medium the bend set.

### Sprint 3: the anisotropy checked where it is used (D3, A2.21)

The worker makes `acceleration` call `checked_anisotropy(anisotropy)` after the our-universe test at line 87. The
test: δ = −0.9 raises naming A2.21; δ = 0.5 gives a_y = F_y/(1.5 m). The review checks the check sits before any
arithmetic with δ.

### Sprint 4: the frame's dimensions (D4, A2.20)

The worker makes `frame_force` require `origin_acceleration` in m/s² (`checked_vector` from closed_form) and
`seen` require its two vectors in one dimension, naming A2.20. The test: a velocity passed as A raises
`DimensionError`. The `signs` question waits for the owner (section 7, item 4).

### Sprint 5: the logarithm's bracket on positive masses (D5, A4.13)

The worker checks every mass in `log_bracket` with `checked_mass(m, POSITIVE, meaning="ln(m₀/m) has no real value
for a negative mass")` before the loop. The test: (2 kg, −1 kg) raises naming A2.2; the bracket of (2 kg, 1 kg)
still holds ln 2. The proof is section 4.5.

### Sprint 6: a heat capacity surely positive (D6, A3.12)

The worker refuses in `heat_capacity` a mass or a specific heat whose lower end is at or below zero, A3.12 named on
the line and in the message. The test: −1 kg raises; Joule's preset still runs.

### Sprint 7: the registry says what holds each assumption (D10)

The worker adds one sentence to each entry ruled gap in section 3 (A2.5, A2.6, A2.7, A2.9, A2.10, A3.1, A3.2, A3.4 to
A3.7, A4.1, A4.5 to A4.7): where the check is elsewhere, the line that holds it ("Checked by Tier 1's A1.4 at
vector.py:..."); where no check is possible, "No line can check it:" and the reason, as section 3 gives it. The
test, in `tests/test_tier2_dynamics.py`: every Tier 2, 3 and 4 entry either has an enforcing line citing its id
with a raise, or a statement holding "No line can check it" or "Checked by". The review checks each reason.

### Sprint 8: the kinetic energy never below zero (D1, A3.3), after the Tier 1 audit's Sprint 1

The worker writes K = ½ m Σ _square(v_i) in `kinetic`, and `_square(size)` on the norm's branch, with `_square` from
`engine/tier1_vectors/vector.py`. The test: a 1 kg body at (0 ± 1, 0) m/s has K's lower end at 0 or above; at
(2 ± 1, 0) m/s, at least 0.4999 J (on `main`, −0.50 J for both). The proof is section 4.7. The review checks a
negative mass under A2.2 bent gives K's range at or below zero.

### Sprint 9: the anisotropic acceleration with each input once (G1, A2.21)

The worker rewrites closed_form.py:89-91 as a = (1/m)(F_⊥ + (F_y (1/(1 + δ))) ŷ), F_⊥ = Σ_{k≠1} F_k ê_k, with
ê_k the basis vectors built once per call. The test: on F = (3 ± 0.1, 2 ± 0.1) N, m = 2 ± 0.01 kg, δ = 0.5 ± 0.01,
a_y's width is at most 1.01 times the exact hull's, the hull taken from the eight corners of F_y/((1 + δ) m) in
`Fraction`. The proof is section 4.1. The review checks the inverse and that a_x is unchanged bit for bit.

### Sprint 10: the collisions' mass factors with each mass once (G2, G3, A4.3)

The worker computes, in `elastic` and `stuck`, the factors of section 4.3 when `weight` is surely nonzero, keeping
the present forms when its range holds zero. The test: for m₁ = 1 ± 0.01 kg, m₂ = 3 ± 0.01 kg, λ = 1, the elastic
factor 2m₂/(m₁ + m₂) has width at most 1.01 times the exact hull from the four corners; the sticking velocity of
v₁ = (1, 0), v₂ = (0, 0) m/s has width at most 1.01 times its hull. The proof is section 4.3. The review checks the
two identities and the λ = 0 branch.

### Sprint 11: the bracket's terms with each mass once (G4)

The worker writes the terms of `log_bracket` as 1 − after/before and before/after − 1. The test: the bracket of
(2 ± 0.01 kg, 1 ± 0.01 kg) is narrower than on `main` and still holds ln 2. The proof is section 4.5.

### Sprint 12: a contact's model error (D12, A4.9)

The worker resolves each contact in `Scene._collide` by section 4.4, with A4.9 on the line. τ is one Quantity, the
range [0, T] s with T = dt (the step size), shared by both bodies. From the step's end values the scene forms the
relative vectors u = v₁ − v₂, w = a₁ − a₂, d = x₁ − x₂, and at the contact u_c = u − τ w and d_c = d − τ u + (½ τ²) w,
each a scalar times a vector or a sum of vectors; no vector is built from components, and `_at_contact` goes (it
widened each body by its own box, which lets each body take its own τ). The impulse is taken on u_c and d_c and
applied to the step's end velocities: elastic v₁⁺ = v₁ − c₁ k, v₂⁺ = v₂ + c₂ k with k = (u_c·n_c) n_c; sticking
v₁⁺ = v₂ + f u + ((1 − f) τ) w, v₂⁺ = v₂ + f u − (f τ) w. To keep each operation a named function, `elastic`'s
closing term is split out of `collisions.elastic` as `collisions.closing_share(d, u)`, returning (u·n) n with n from
`line_of_centres`, and `elastic` calls it (a logged re-opening of Tier 4); `stuck` is unchanged and the τ w terms are
added in the scene. The places become x_i⁺ = x_i + τ (v_i⁺ − v_i). The scene keeps x_i⁺ and v_i⁺, the step's end
values. The Collision records v_i and v_i⁺ at time t; momentum's check (A4.10) is made on them, and kinetic energy's
(A4.6) on V_i = v_i − τ a_i and V_i' = v_i⁺ − τ a_i. Descartes's rules keep their own path (Sprint 14).

Tests, written first, in `tests/test_tier4_momentum.py`:

1. Different pulls: two equal balls of 1 kg, head on, the first pulled at 10 m/s² along the line, the second outside
   the pull, contact at the middle of a 0.01 s step. The exact step-end velocities, computed in `Fraction` from the
   contact moment, lie in v₁⁺ and v₂⁺. Sprint 12's first form (the contact's velocities kept) fails it.
2. A common pull, head on (case 1): the after-velocities' radii are under 1.01 times the radii the inputs' ranges give
   through the impulse (no model error is added), and the places are widened by |Δ_i| dt.
3. A common pull, oblique (case 2): a glancing contact whose line of centres turns within the step; the exact
   outcome from `Fraction` lies in the ranges.
4. The worked check: `STACKED_BALL_DROP`'s leaving speed, 13.2181 m/s, with a radius between 3.91 × 10⁻³ and
   1.01 × 3.91 × 10⁻³ m/s plus the carried integrator range; `tests/test_tier4_presets.py` pins the run's figure.

The walkthrough's STACKED_BALL_DROP passage, `STOP_SHOT`'s window, the tier4.md re-opening 10 and the guide's
`tier4_two_points_meet` are re-read from the runs. The review checks the four tests, that τ enters as one range per
contact, that the kept velocities are the step's end ones, and the worked check's figures against the run.

### Sprint 13: contact decided on ranges (D7, A4.4), after the owner's decision

`touching` and `closing` return one of "surely", "surely not" and "undecided" from the ranges, and the scene acts on
"undecided" as items 78 and 89 rule: it subdivides the step and decides again on the narrower ranges; where the
inputs' own ranges still leave the contact open, it carries both outcomes (contact, no contact) and declares the
range that covers them, in every mode. `enforce("A4.4", UNDECIDED, ...)` remains only where no covering range has
meaning. The test: the places of D7 give "undecided".

### Sprint 14: Descartes's rules on quantities (D8, A4.16), after the owner's decision

The worker carries `Quantity` through `descartes.py` and `_descartes_after`: the rule chosen by comparing ranges
(equal where the owner's reading of "equal" holds), the velocities as quantities, the quantity of motion checked by
`quantities_agree`, and `SAME` and `math.isclose` removed. The test: rule 1's outcome holds both bodies' speeds
exactly; a pair whose speeds' ranges overlap without being decided raises or reports as the owner decides.

### Sprint 15: the bath's enclosure (D11, A3.12)

A clerk at high effort first records water's specific heat at 10, 15, 20, 25 and 30 °C from IAPWS-95 (Wagner and
Pruß, *J. Phys. Chem. Ref. Data* 31, 387, 2002, as NIST's Chemistry WebBook tabulates it) in a dataset record with
source and uncertainty. The worker then gives `warming` an optional pair (C_min, C_max) and returns
[Q/C_max, Q/C_min] by section 4.6. The test: Joule's 1849 run gives a rise whose range holds Q/C at 15 °C and is wider
by about 5e-5 of itself.

### Sprint 16: the rocket equation in Tier 4 (G6, A4.13), after the logarithm lands below Tier 4

When `wip/rigor-functions` puts the proven logarithm in a module Tier 4 may import, the worker moves `tsiolkovsky`
from `simulation/rockets.py` to `engine/tier4_momentum/rocket.py`, on that logarithm, and the coordinator adds
`log_bracket` to the operators inventory as a quadrature. The test: Δv for m₀/m₁ = e holds the exhaust speed.

### Sprint 17: the Aristotle step's path enclosure (G7, A2.3)

The worker builds B as the hull of x₀ and x₁ widened by |x₁ − x₀|, checks x₀ + [0, dt] F(B)/R ⊆ B with A2.3 on the
line, and takes the planet's variation over B. The test: a stone in Aristotle's world on the Earth keeps its present
result within its range. The proof is section 4.8.

## 6. What the review of each sprint checks

The Opus review reads the proof the sprint cites line by line, runs the sprint's test on `main` (it fails) and on
the branch (it passes), and re-runs this audit's soundness script on the touched function: the script is
reproduced by the description in section 1 (exact boxes as value ± radius in `Fraction`, corners, centre and random
rational points).

## 7. For the owner

1. Contact on ranges (D7, Sprint 13). Where the places leave a contact undecided, the scene may collide, let the
   bodies pass, or stop the step with A4.4 named. Each choice changes runs where a collision is grazing.
2. Descartes's "equal" (D8, Sprint 14). His rules turn on equal sizes and equal speeds. On ranges, "equal" may mean
   ranges that overlap, or a stated least count of the scene's speeds; the present 1e-3 is neither.
3. The scope of the bent laws (G5): Aristotle's medium up to 10⁶ kg/s, the anisotropy δ in (−0.5, 1] (positivity
   allows every δ above −1), the reaction λ in [0, 2]. Each needs its reason stated, or the bound moved to what the
   physics allows.
4. Frames and negative mass (D4): A2.2's entry says frames keep masses positive, `frame_force` takes `signs` and
   passes a negative mass, and `unexplained` refuses one. Which of the two the code should follow.
5. A contact's model error (D12, Sprint 12) is the change of the impulse over the step (section 4.4): none in the
   velocities of two bodies under one pull meeting head on, 2 g dt for a ball on a floor outside the pull
   (1.96 × 10⁻³ m/s at 0.1 ms), and τ times the velocity change in every place.
6. The registry's form (D10, Sprint 7). Tier 0's `Assumption` has no field for "no line can check it"; the sprint
   writes the reason into the statement. A field would serve every tier's audit, as a re-opening of Tier 0.

## Pass 1 (2026-10-15)

The window's pass over Tiers 2, 3 and 4 (`docs/plans/window.md`, item 100), against the owner's notes of 2026-10-07
to 2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and
`worlds.md`. It read the three engine packages, `simulation/presets/tier2.py`, `tier2_thought.py`, `tier3.py`,
`tier3_history.py`, `tier3_thought.py`, `tier4.py`, `tier4_rockets.py` and `tier4_thought.py` (77 presets), the
notes `tier2.md`, `tier3.md` and `tier4.md`, the guide pages `tier2_checked_every_step.html`,
`tier3_energy_account.html` and `tier4_two_points_meet.html`, `docs/UNIVERSES.md` and `historical_presets.md` (rows 75
to 101), on `main` at 4ec57e21. Checks run: `tools/run_preset.py STOP_SHOT` (the notes' first Measured row holds; its
evidence reads "Glass, restitution 0.9375 ± none (unknown): undecided"); searches of the engine and `simulation/` for
a line integral and of `viz/` for each Scene call; counts of component-built vectors in the presets.

What this audit did not cover and the standard asks for:

- Model errors (item 72): none of the three lessons names one. Newton's second law (A2.3) is the low-speed term of
  the relativistic law, and no run carries its first omitted term (item 95, Tier 11a (5), is the precedent).
- Idealisations without their limit (CLAUDE.md, "every idealization is named with its limit"): A4.5, "a collision is
  instant", names no contact time and no criterion against the step (item 90 (1) gives Tier 7's form); the pairs of
  A2.18 act at once across a rope or a spring, and `tier2.md:135` names the speed of sound with no criterion computed.
- Data: Newton's restitution ratios (wool 5/9, glass 15/16) enter with σ unknown, so Tier 4's trigger has no
  verdict, while Newton states the precision of his chord readings ("without an error of 3 inches",
  `tier2.md:602`), the first source of σ in `docs/guides/data.md`'s order. `ROBINS_PENDULUM` (`tier4.py:440-447`) uses a 30 g
  ball at 500 m/s with no source (`historical_presets.md:100`).
- The line integral (owner notes 2026-10-07, item 6): the engine has no named function for the work along a path;
  `energy.work` is a constant force over one displacement. The presets the owner listed for Tiers 3 to 5 (work along
  a curved path, two paths with friction, a field whose curl is nonzero, the line integral read from a run with its
  bound) are absent from Tier 3.
- The two views of an interaction (owner notes 2026-10-07, "The nature of interactions", item 3): no preset sets
  Newton's ball and an overdamped ball on one landscape; Aristotle's v = F/R (A2.3 bent) is the overdamped law, and
  the bend refuses springs.
- The rocket's parcels (A4.13) are a passage from the discrete to the continuous (item 86): `rocket.py:9-15` derives
  the gap between the parcel sum and Tsiolkovsky's logarithm, and the registry names no criterion and the run carries
  no model error.
- Tier 3 registers no bend and has no alternate universe of its own; its lesson links none of the bends that break
  the energy law (A1.26's norm, A2.3's medium, A5.2's G in time).
- The bends' limits (this audit's section 7, question 3: A2.3 at most 10⁶ kg/s, A2.21 above −0.5, A4.3 in [0, 2])
  were decided by item 88 (4) and have no sprint.
- Vector notation: 82, 39 and 69 vectors built from components in `tier2.py`, `tier3.py` and `tier4.py`; the rockets
  read `body.particle.x.components[0]` (`tier4_rockets.py:168-170`).
- `set_heat_bath` (A3.12) and `set_inertial_frame` (A2.10) have no sandbox control (no hit in `viz/`).
- `historical_presets.md` is stale for these tiers: row 89 lists Joule's paddle-wheel as missing and row 99
  Descartes's rules as missing, while `JOULES_PADDLE` and `DESCARTES_RULES_OF_IMPACT` are on `main`; row 81 places
  `HAMMER_AND_FEATHER` on a failed-review branch.

### Sprint P1: Newton's second law's model error (A2.3; item 72)

The worker adds `newtonian_model_error(velocity, c)` to `engine/tier2_dynamics/` (c passed in from the SI record,
exact by definition): along the velocity the relativistic law gives the acceleration F/(γ³ m), so the second law's
first omitted term is (3/2)β² of the acceleration, β = |v|/c; it is refused only at β ≥ 1, the check citing A2.3. The
scene prints it labelled for each body with a mass at the run's end. The test: `DOCKING` at 0.1 m/s gives (3/2)(0.1 m/s / c)² ≈
1.7e-19 of the acceleration, pinned by the test; a body set at c raises naming A2.3. The review derives γ³ from d(γ m v)/dt along v.

### Sprint P2: A4.5's limit, the contact time (item 90 (1) as the form)

The worker states A4.5's limit in its registry entry: a real contact lasts a time τ set by the bodies' elasticity
(Hertz, 1882), and the instant collision holds while τ is small against the step and the motion's time scale. After
Tier 7's material records land (item 90 (1)), the worker adds `hertz_contact_time(m1, m2, r1, r2, material1,
material2, closing_speed)` to `engine/tier4_momentum/`, the law as a named function, and `STOP_SHOT` and
`NEWTONS_PENDULUM_COLLISIONS` carry τ and the motion within τ, |v| τ, as the model error of the instant collision.
The test: two phenolic billiard balls at 2 m/s give τ of the order of 0.2 ms, the figure pinned from the function.
The review derives Hertz's τ = 2.87 (μ² / (R* E*² v))^(1/5) and checks the record's provenance.

### Sprint P3: the pairs that act at once (A2.18; CLAUDE.md, A5)

The worker states in A2.18's entry the limit of a pair acting at once: the push crosses its connector at the
connector's speed of sound (light for a field), so the pair holds while L / c_s is small against the step. A
function `signal_crossing_time(length, speed)` and the rope of `PULLED_TOGETHER` carrying it, the rope's sound speed
from a material record with source. The test: a 10 m rope of nylon gives a crossing time pinned from the record, and
the run prints it beside dt. The review checks the explainer links Tier 9's falling slinky.

### Sprint P4: Newton's restitution ratios with their σ (DATA.md, the order of sources)

The worker reads the Scholium's statement of precision (`tier2.md:602`, "without an error of 3 inches" in the chords
of descents of 8 to 16 feet) as a stated maximum on each chord reading, propagates it to the ratio of parting to
meeting speed, σ = a/√3 per reading (`kind="maximum"`), and enters wool, steel and glass in
`simulation/datasets/collisions.py` with the derivation in the record's note. The test: `STOP_SHOT`'s evidence for
glass reads a verdict other than "undecided", and the elastic law's verdict against wool is "disagrees". The review
checks the propagation line by line.

### Sprint P5: Robins's pendulum read (a reading sprint with web access)

The worker reads Robins, *New Principles of Gunnery* (1742), the ballistic pendulum's experiments, into a dataset
record (ball mass, charge, pendulum mass and length, the chord or arc, the speeds he deduced) with page and least
count, and adds `ROBINS_PENDULUM_1742` reading it, beside the present preset, kept as the base case. Until read,
`historical_presets.md:100` keeps "approximate". The test: the preset's speed holds Robins's deduced speed within
the record's σ. The review checks the page references.

Done in part (2026-10-19, rigour sprint P5): `simulation/datasets/robins.py` records the one figure read, the speed 1641 feet in a second (500.177 m/s, least count half a foot per second), with its source and page marker, from two optical-character passes over the Internet Archive scan of the 1761 reprint. Open: the ball's and pendulum's masses, lengths and the chord, which the OCR garbles (`xV` of a pound; `71 4.` inches), read from the page images; the preset's 500 m/s lies 0.02 m/s below the record's range, so the preset's speed and explainer await the page-image reading and then a change of their own.

### Sprint P6: the work along a path, a named function (A3.2; owner notes 2026-10-07, item 6)

The worker adds `work_along(forces, displacements)` to `engine/tier3_energy/energy.py`: the line integral over a run
as Σ F_k · Δr_k, exact for a force held through each step (A2.5), its range from the dot products' ranges. The scene
reads each body's work from it. The test: a constant 10 N push over a polygon of three sides gives F · (r_end −
r_start) exactly. The review checks every reader of the work in `simulation/` calls the function.

### Sprints P7 to P9: work beyond weight (owner notes 2026-10-07, "The lessons and presets")

P7 `WORK_ALONG_A_CURVE`: a body pushed by a force of fixed direction along a quarter circle, the work read from P6
beside F · Δr. P8 `TWO_PATHS_WITH_DRAG`: one body between two places by a straight path and a long path in air
(`set_stokes_drag`, the tier named), the two works by the drag unequal, the weight's equal. P9 `FIELD_WITH_CURL`: a
force field with nonzero curl (Tier 5's `fields.py`, `curl_found`, the tier named), the work round a closed loop
nonzero. Each a preset with an explainer read from its run and a paragraph in `tier3.md` section 2. The test of each:
the works' figures in the run, the closed loop's work surely nonzero for P9. The review checks the lesson's
general-then-specific order.

### Sprint P10: Newton's ball and the overdamped ball in one bowl (owner notes 2026-10-07, item 3)

A preset `NEWTON_AND_THE_OVERDAMPED_BALL`: two bodies on equal springs (a bowl U = ½ k x²), one free, one with a Stokes
drag far above critical (`set_stokes_drag`, the tiers named), the first oscillating with K + U kept, the second
sliding to the bottom at v ≈ −k x / R. The overdamped law is a truncated model: its first omitted term, m dv/dt, of
relative size m k / R², is the model error the run carries (item 72). The explainer derives the limit and names
Aristotle's law (A2.3) as the same law. The test: the overdamped body's velocity lies within −k x / R ± its model
error at three moments. The review derives the limit from m ẍ + R ẋ + k x = 0.

### Sprint P11: the rocket's parcels as a passage (A4.13; item 86)

The worker states A4.13's passage in the form of `discrete_to_continuous.md` section 1: the criterion dm/m_N, the
parcel's share of the least mass; the model error the gap u Σ dm_k (1/m_(k+1) − 1/m_k) of `rocket.py:14-15`, carried
beside Tsiolkovsky's logarithm in `TSIOLKOVSKY_1903`, `TWO_STAGES` and `GODDARD_1926`. The test: a rocket of ten
parcels gives a Δv whose distance from u ln(m₀/m_N) lies within the carried gap. The review checks the gap's bound
for unequal parcels.

### Sprint P12: Tier 3's alternate universes (item 69)

The worker adds to `tier3.md` section 3 ("What breaks without it") the runs where energy fails: `MANHATTAN_SPEEDS`
(A1.26, the work no longer sums to the kinetic energy), `ARISTOTLES_WORLD` (A2.3, a body stops with its force) and
the G that changes in time (A5.2, the energy law without time symmetry, Noether), each with the figures its run
prints, and a creative-mode run after C1 to C6 of `JOULES_PADDLE` with A3.12's bath lifted, its lifted row read. The
checkable result: each figure appears in its preset's output. The review checks the Noether paragraph against
`tier3.md`'s section on Noether's theorem.

### Sprint P13: the bends' limits by item 88 (4) (this audit's section 7, question 3)

The worker classifies each bend's limit: A2.3's 10⁶ kg/s, A2.21's −0.5 and A4.3's [0, 2]. A limit that protects a
proven range or a computation with meaning (A2.21 above −1, where the inertia stays positive definite) is a `HELD`
check with its reason; a limit taken from a model or a choice is a check of kind `INPUT`, dropped in creative mode.
The registry statements and `UNIVERSES.md` rows say which. The test: in creative mode δ = −0.7 is accepted with a
lifted row; δ = −1 raises in every mode. The review checks each reason.

### Sprints P14 to P16: the presets in vector notation, after Tier 1's P8

As Tier 1's P9 to P11: P14 `tier2.py` and `tier2_thought.py`, P15 `tier3.py`, `tier3_history.py` and
`tier3_thought.py`, P16 `tier4.py`, `tier4_rockets.py` (the `components[0]` reads become a dot product with `X_HAT`)
and `tier4_thought.py`. The test: every preset's readings unchanged bit for bit. The review reads each changed line.

### Sprint P17: sandbox controls for the bath and the frame (A3.12, A2.10)

The worker adds controls for `Scene.set_heat_bath` (the bath's mass and heat capacity, from the water record of
sprint 15) and `Scene.set_inertial_frame`, each with a tooltip. The test: a `viz` test sets each and reads it back.
The review loads `JOULES_PADDLE` and changes the bath live.

### Sprint P18: `historical_presets.md` current for Tiers 2 to 4 (a clerk)

The worker updates rows 79 to 101: `JOULES_PADDLE` and `DESCARTES_RULES_OF_IMPACT` with their status and difference
read from their explainers, `HAMMER_AND_FEATHER` on `main`, `ROBINS_PENDULUM` pointing to P5. The checkable result:
every preset key in the rows loads under `tools/run_preset.py`. The review checks two rows against their presets.

### Sprint P19: the families of Tiers 2 to 4 in the notes (item 69)

The worker adds to each of `tier2.md`, `tier3.md` and `tier4.md`, Reference, the table "Every topic and its family",
the six slots each (the second law, the third law, the kinds of mass; work, energy, power, heat; momentum, collisions,
the rocket), a preset key or "missing" with its sprint; Newton's bucket (`historical_presets.md:79`) is listed
missing for Tier 2 with the tier that can build it (Tier 6). The checkable result: every key loads. The review checks
the slots.

### Sprints P20 to P22: the explainers read from their runs

As Tier 0's P14: P20 the 23 Tier 2 presets, P21 the 21 Tier 3 presets, P22 the 33 Tier 4 presets, in commits of at
most twelve presets. The checkable result: the list of keys, each marked checked with the count of figures read. The
review re-runs three presets per tier.

### Sprint P23: the notes' Measured rows after sprints 9 to 12

The worker re-runs every preset named in the "Measured and logged" tables of `tier2.md`, `tier3.md` and `tier4.md`
after sprints 9 to 12 land (the ranges of the anisotropic acceleration and the collisions narrow or widen) and
rewrites each figure from the run, one tier per commit. The checkable result: each figure appears in its preset's
output. The review re-runs two rows per tier.

### Sprint P24: Tiers 2 to 4's classification (C14), after sprint 1

The worker sets each A2, A3 and A4 id's `liftable` slot with its reason, by sprint 1's table of kinds and P13's. The
test: the C14 registry test for each tier. The review reads each reason.
