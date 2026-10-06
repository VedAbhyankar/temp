# Plan: Tier 8, constraints, joints, friction and stacking stability

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier8_constraints/`. Written on 2026-10-06 from the draft of
the same day, against Tier 7 as it stands on branch `wip/tier7-contacts` (the engine `engine/tier7_collision/`, the
Scene's contact calls, the presets in `simulation/presets/tier7.py`, the notes `docs/tier_notes/tier7.md`) and the
measured-data convention of `docs/DATA.md` (A0.40, `simulation/data.py`). The sections follow the overview's order;
a register of measured data and a section on the solver's order of operations are added.

## In one paragraph

Tier 7 solves each contact afresh every step, with no memory and no friction. Three 1 kg boxes stacked on a floor
sink 0.506 mm in 0.2 s and tilt, and their ranges grow until the step refuses at 0.232 s. A steel block on a 30°
steel slope slides away at 4.91 m/s², where the handbook's coefficient of static friction, 0.74, holds it still. Tier 8 names the pattern Tier 7 used, a
constraint on the bodies' velocities kept by an impulse along the constraint's gradient, and gives it three things:
a memory (warm starting: each contact starts its solve from its impulse of the step before, matched to the same
contact by the features that made it); friction under Coulomb's law, with a static and a kinetic coefficient; and two
joints built on the same base, a distance joint and a revolute joint. A position correction moves bodies back onto
their constraints without touching their velocities, and declares the distance it moved them and the energy that
changed. The pendulum's period gets its exact value from Gauss's arithmetic-geometric mean, with a proven range, and
the small-angle formula becomes its limit with a proven error.

## The trigger, against what was measured

### What Tier 7 does, measured in this engine

**The stack.** `tests/test_tier7_stacking.py::test_three_stacked_boxes_rest_for_a_second_within_a_hundredth_of_a_millimetre`
exists on `wip/tier7-contacts` as a strict expected failure. Three 1 kg boxes, 0.4 m by 0.2 m, stand at heights
0.1, 0.3 and 0.5 m on a static floor in the Earth's pull, with e = 0, stepped every 1 ms
([Three stacked boxes drift](preset:THREE_BOX_STACK)). Tier 7's notes record the run:

| After 200 steps (0.2 s) | Box 1 | Box 2 | Box 3 |
|---|---|---|---|
| Sunk | 0.241 mm | 0.437 mm | 0.506 mm |
| Tilted | | | 1.207 mrad |
| Height's range | | | ±9.8 mm |

At step 232 (t = 0.232 s) the ranges can no longer place Box 2's outline, and the step refuses (A7.19). The first
step shows both causes. Each corner of a resting box should carry half the weight above it over the step: 3 m g dt / 2
= 0.0147303 N s at each floor corner, 0.0098202 N s at each of Box 1's top corners, 0.0049101 N s at each of Box 2's,
with g = 9.82022 m/s² and dt = 1 ms. Tier 7 gives 0.01151 and 0.01297 N s at the floor, 0.00726 and 0.00844 N s on
Box 1, 0.00355 and 0.00419 N s on Box 2. The totals fall short of the weights (ten passes started from zero leave the
iteration unfinished, A7.7), and each pair's second corner takes more than its first (the first is solved first, so
the box turns). Box 3 keeps −0.00208 m/s and turns at 0.00765 rad/s. The test asks for `scene.set_warm_starting(True)`
and for the top box to stay within 0.01 mm of 0.5 m for 1 s, its range under 0.01 mm; today the call raises
`AttributeError`.

**The slope.** Tier 7's contact can only push along its normal (A7.5), so a box on a static slope at angle θ slides at
g sin θ, 4.91011 m/s² at 30° on the Earth's ground. Prerequisite P1 adds the second trigger in the form the stacking
test set: `tests/test_tier7_block_on_a_slope.py::test_a_steel_block_on_a_steel_slope_at_30_degrees_stays_put`, a strict
expected failure that calls `scene.set_surface` (Tier 8's vocabulary; `AttributeError` today), its docstring logging
the slide measured in a Tier 7 preset, BLOCK_ON_A_FRICTIONLESS_SLOPE: the box's acceleration along the slope, read
from the run, against g sin 30° = 4.91011 m/s².

**The braking car.** Tier 0's [car brakes to a stop](preset:BRAKING_CAR) and, pressed on, reverses: its −6 m/s² is
given outright, and its explainer says "Friction is what lets real brakes go when the wheels stop, and friction is a
later tier's subject." Tier 8 is that tier (BRAKING_CAR_STAYS_STOPPED).

### What nature does: the register of measured data

Every figure below is named with its exact source. "Verified" says what was checked while this plan was written, on
2026-10-06, with web search alone (the environment's fetches of publishers' pages, Gallica, archive.org and
box2d.org were blocked); box2d-lite's source was read whole from its public repository. A figure marked unverified
stays out of `simulation/datasets/` until it is checked against the printed source (DATA.md: a number that cannot be
traced to a source is left out).

| Id | Figure, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D8.1 | Friction "about one third" of the load, the same for iron, copper, lead and wood, each greased; independent of the area of contact | G. Amontons, "De la résistance causée dans les machines", read to the Académie Royale des Sciences in December 1699, printed in *Histoire de l'Académie Royale des Sciences, année 1699, avec les Mémoires* (Paris, 1702) | none | the figure, the materials, the springs Amontons loaded and measured with, and the 1702 printing, from I. M. Hutchings, "A note on Guillaume Amontons and the laws of friction", *Proc. IMechE Part J: J. Engineering Tribology* (2021), doi 10.1177/13506501211039385. Hutchings also finds the laws stated six months earlier, in Amontons's paper on a heat engine, from measurements on glass polishing. The memoir's pages are unchecked | AMONTONS_BRICK; the lesson's story |
| D8.2 | Friction a quarter of the weight | Leonardo da Vinci's notebooks, read by I. M. Hutchings, "Leonardo da Vinci's studies of friction", *Wear* (2016) | none | the paper exists and dates the sketches 1506–08 (Codex Atlanticus); the "quarter" is unverified | the lesson's story, if verified |
| D8.3 | The angle at which a body on a plane begins to slide gives the ratio of friction to load as its tangent; friction in motion is less than friction at rest; an experiment proposed to measure friction in motion from a body's descent of a slope | L. Euler, "Sur le frottement des corps solides", *Mémoires de l'Académie des Sciences de Berlin* 4 (1748, printed 1750), Eneström E143 | (a theory: no figure) | from the Euler Archive's record and search summaries | EULERS_INCLINE; the lesson |
| D8.4 | Friction nearly proportional to the load, over woods, iron and copper, dry and with water, olive oil, tallow, axle grease and soot; static friction of wood rising with the time of repose, over periods from half a second to almost four days | C. A. Coulomb, *Théorie des machines simples, en ayant égard au frottement de leurs parties et à la roideur des cordages*, the Académie's double prize of 1781, from experiments at the arsenal of Rochefort; printed in *Mémoires de mathématique et de physique présentés à l'Académie royale des sciences par divers savans* 10 (1785) | to read | the title, the prize, Rochefort, the materials and lubricants, the repose times, from search summaries of Dowson's and Popova and Popov's histories. The brief's title, "Essai sur la théorie des machines simples", matches no printing found: the printed title is the one given here | the lesson; COULOMBS_REPOSE as a "what the model leaves out" |
| D8.5 | Static coefficients after long repose: pine on pine 0.56, oak on pine 0.66, elm on elm 0.46, oak on oak 0.43 | attributed to Coulomb (1785) by a secondary summary | none seen | **unverified**: not traced to a page of the memoir | none until traced |
| D8.6 | A body drawn along a plane by a falling weight: the friction of hard bodies in motion is a uniformly retarding force | S. Vince, "On the motion of bodies affected by friction", *Phil. Trans. R. Soc.* 75, 165–189 (1785), read 25 November 1784, doi 10.1098/rstl.1785.0010 | to read | the paper, its date and its question; the conclusion's wording is unverified | the lesson: kinetic friction independent of speed |
| D8.7 | Oak on oak, dry: fibres parallel μ_s 0.62, μ_k 0.48; fibres crossed μ_s 0.54, μ_k 0.32 | A. Morin, "Nouvelles expériences sur le frottement, faites à Metz en 1831, 1832 et 1833", *Mémoires présentés par divers savants à l'Académie des Sciences* (1833 and 1835) | none seen | Morin's memoirs and their years verified; the four figures appear in engineering tables, their attribution to Morin **unverified** | OAK_ON_OAK, once traced |
| D8.8 | Mild steel on mild steel, dry: static 0.74, sliding 0.57 | tables in R. L. Weber, K. V. Manning and M. W. White, *College Physics*, 4th ed. (McGraw-Hill), as compiled by G. Elert's *Physics Factbook*; the CRC *Handbook of Chemistry and Physics* prints a table of coefficients taken from D. D. Fuller in the *American Institute of Physics Handbook*, 3rd ed. (1972) | none printed | the pair of figures, widely tabulated; the handbook's page and its own source **unverified** | the slope's trigger; BLOCK_HOLDS_ON_A_SLOPE, BLOCK_SLIDES_DOWN_A_SLOPE |
| D8.9 | A steel speed skate on ice: mean coefficient 0.0046 on the straights, 0.0059 in the curves, measured with instrumented skates during skating | J. J. de Koning, G. de Groot and G. J. van Ingen Schenau, "Ice friction during speed skating", *J. Biomechanics* 25(6), 565–571 (1992) | to read from the paper's tables | the figures and the method, from the abstract | ICE_THEN_SANDPAPER, RACE_DOWN_A_RAMP |
| D8.10 | Sliding friction of a sledge on sand falls as water is added, to about half the dry pulling force at the right water content, and rises again with more water | A. Fall, B. Weber, M. Pakpour, N. Lenoir, N. Shahidzadeh, J. Fiscina, C. Wagner and D. Bonn, "Sliding friction on wet and dry sand", *Phys. Rev. Lett.* 112, 175502 (2014) | to read from the paper's figure | the finding and the halving, from the abstract and APS's summary; the coefficients per water content **unverified** | EGYPTIAN_SLEDGE |
| D8.11 | Stops with ABS shorter than with the wheels locked on most surfaces; on loose gravel, 27.2% longer on average | G. J. Forkenbrock, M. Flick and W. R. Garrott, "A comprehensive light vehicle antilock brake system test track performance evaluation", SAE Technical Paper 1999-01-1287 (NHTSA's Light Vehicle ABS Research Program) | to read from the paper's tables | the finding and the 27.2%, from the abstract | LOCKED_WHEELS_AGAINST_ABS |
| D8.12 | Static friction measured again and again on one interface scatters, and the scatter belongs to the interface | G. Albertini, S. Karrer, M. D. Grigoriu and D. S. Kammer, "Stochastic properties of static friction", *J. Mech. Phys. Solids* (2021), arXiv 2005.06113 | (the subject of the paper) | from the abstract | the lesson: why a coefficient carries a standard uncertainty |
| D8.13 | A block on a tilted plane slides at an angle read on camera; μ_s = tan θ | W. Lewin, MIT 8.01 Fall 1999, Lecture 8, "Frictional Forces", recorded 24 September 1999 | none | the lecture and its demonstration, from the course listing; the angle he reads is **unverified** | the lesson |
| D8.14 | The free end of a falling folded chain accelerates faster than g | M. G. Calkin and R. H. March, "The dynamics of a falling chain: I", *Am. J. Phys.* 57, 154–157 (1989) | to read | **unverified** (cited from memory) | CHAIN_FALLS_FASTER_THAN_G |
| D8.15 | Tier 7's stack: the drift and the refusal above | this engine, `wip/tier7-contacts`: `docs/tier_notes/tier7.md`, Measured; the test's docstring | the run's own ranges | read from the branch | STACK_WITHOUT_MEMORY |

No published incline experiment giving an angle of slip with a stated uncertainty was found. Question 8 asks the
owner how to fill that gap.

### What each model predicts beside the data

g = 9.82022 m/s², a 1 kg block; "slides at" is its acceleration along the slope, g(sin θ − μ_k cos θ).

| What is observed | No friction (Tier 7) | Coulomb with Amontons's μ = 1/3 | Coulomb, oak on oak, 0.62 and 0.48 (D8.7, unverified) | Coulomb, mild steel, 0.74 and 0.57 (D8.8) | Measured |
|---|---|---|---|---|---|
| Angle of slip, atan μ_s | 0° | 18.435° | 31.799° | 36.501° | none with an uncertainty (question 8) |
| Block on a 30° slope | slides at 4.91011 m/s² | slides at 2.07526 m/s² | stays: it needs 4.91011 N of friction, its ceiling is 0.62 × 8.50456 N = 5.27283 N | stays: ceiling 6.29338 N | the tables' coefficients are themselves measurements: no angle of slip with its uncertainty was found |
| Block on a 35° slope | slides at 5.63265 m/s² | slides at 2.95123 m/s² | slides at 1.77141 m/s² | stays: tan 35° = 0.70021 < 0.74 | |
| Block on a 40° slope | slides at 6.31232 m/s² | slides at 3.80474 m/s² | slides at 2.70141 m/s² | slides at 2.02436 m/s²: it needs 6.31232 N, its ceiling is 0.74 × 7.52273 N = 5.56682 N | |
| Friction against load | none | F = N/3 | F = μ N | F = μ N | proportional (Amontons, Coulomb, D8.1, D8.4) |
| Friction against area | none | none | none | none | none for metals and wood (D8.1); rubber departs |
| Static friction after a long rest | | | | | rises over days for wood (Coulomb, D8.4): outside A8.1 |
| Speed skate on ice, 2 m down 30° | 0.90258 s | | | | with D8.9's 0.0046: 0.90619 s |

Amontons's surfaces were greased, so his one third is a greased figure: set beside dry oak by Morin's figure, it slips
13° early. The two oak figures disagree with each other too: D8.5's 0.43 after a long repose gives an angle of slip of
23.268°, and an oak block on a 30° oak slope would slide, where D8.7's 0.62 holds it. Both are unverified, and
tracing them is commit 2. That spread between sources is the lesson's first fact: μ belongs to a pair of surfaces in
a condition, and a law that takes μ from a table is as good as the table. The acceptance scenarios therefore use the
handbook's mild steel (D8.8), whose pair of figures is the most widely tabulated, and the oak figures wait.

### How the figures enter

A dataset `simulation/datasets/friction.py`, `FRICTION`, holds each verified figure as `measured(label, value,
uncertainty, DIMENSIONLESS, source)` with its `Source` (citation, table or page, URL). A figure whose source prints no
uncertainty enters through `quoted()`, half a unit of its last digit, by DATA.md's rule; for a friction coefficient
that rule claims far less spread than D8.12 shows, and question 9 asks the owner whether to keep it. Amontons's "about
one third" has no last digit: the plan shows it as a historical statement in the lesson and sets it beside no
prediction in σ. A preset that names a real material uses a measured figure; any other pair's coefficients are
"chosen", and the Surfaces panel says which (A8.16).

## The physics, and why each law must be so

**The constraint force: the force with no formula.** Gravity has a law, G m₁ m₂/r²; the floor's push has none. It is
whatever it takes to keep the box out of the floor: zero for a box in the air, m g for a box at rest, 3 m g under a
stack of three. A constraint force is defined by what it prevents. The mathematics that says so is Lagrange's: a
constraint C(x) = 0 is kept by a force along its gradient, F_c = λ ∇C, with λ (the multiplier) whatever keeps C at 0.

**Why an ideal constraint does no work (d'Alembert's principle).** A frictionless hinge or a rigid rod cannot store
energy, since it has no spring, and cannot dissipate it, since nothing in it slides. The force it exerts must
therefore be at right angles to every motion the constraint allows, so that its power, F_c · v, is zero. The
pendulum's rod pulls along the rod while the bob moves across it. The sandbox reads the power of every joint: zero
within its range (JOINT_THAT_PUMPS_ENERGY shows a joint that breaks this, and the energy it creates).

**Why the solver is an optimizer (Gauss's principle of least constraint, 1829).** Of all accelerations the
constraints allow, nature picks the one closest to the free motion, measured by Σ m |a − F/m|². The sequential
impulse solver is an iterative way to find that closest motion: each pass projects the velocities onto one
constraint, then the next.

**Friction (Amontons 1699, Coulomb 1785).** A block slides when pushed with a force above μ_s N, and then is resisted
by μ_k N, whatever the area of its face. Why proportional to the load and independent of the area: two surfaces touch
at the tips of their roughness, the asperities, whose total true area grows with the load until the pressure on each
reaches the softer metal's yield pressure p: A_true = N/p. The force to shear them is the shear strength s times
A_true, so F = (s/p) N = μ N (Bowden and Tabor, 1950). A brick on its face or on its edge needs the same push. Static
friction exceeds kinetic because the junctions, given time, weld a little. Static friction is a constraint force
too, an inequality one: whatever it takes to stop the sliding, up to μ_s N, and no more.

**Why the block's acceleration down a slope is g(sin θ − μ_k cos θ).** Along the slope the pull is m g sin θ; across
it, the floor's push balances m g cos θ, so N = m g cos θ and the friction is μ_k m g cos θ. Below tan θ = μ_s
static friction can hold the block, at any θ below that angle.

**Warm starting is numerics, and persistence is physics's continuity.** A box at rest on a floor needs the same
impulse every step. Starting each step's solve from the last step's answer is the solver's memory; it changes no law.

**Rolling.** A disc rolling without slipping touches the ramp at a point at rest, so static friction does no work,
and the disc's energy goes into its spin as well as its motion: a = g sin θ/(1 + I/(m r²)). A hoop (I = m r²) rolls
at ½ g sin θ, a disc (I = ½ m r²) at ⅔ g sin θ, a box on ice slides at g(sin θ − μ_k cos θ).

**What breaks without it.** Friction off: no car can start, no person can walk, the ladder slides (LADDER_LEAVES_THE_WALL
with a frictionless floor). Friction that pushed along the sliding: the energy ledger's heat would be negative, a
machine that runs on nothing; the engine refuses a negative coefficient (A8.3). A joint that did work: a pendulum
that swings higher every swing (JOINT_THAT_PUMPS_ENERGY).

## The mathematics

**A constraint's Jacobian.** A constraint is C(x, θ) = 0 on the bodies' places and angles. Its rate is Ċ = J w,
where w = (v_a, ω_a, v_b, ω_b) is the bodies' velocities and J the row of C's partial derivatives. An impulse λ along
Jᵀ changes w by M⁻¹ Jᵀ λ, M the bodies' masses and moments of inertia, and Ċ by K λ, with the effective mass
K = J M⁻¹ Jᵀ. Tier 7's K, 1/m_a + 1/m_b + (r_a × n)²/I_a + (r_b × n)²/I_b, is the contact's case. Each constraint
solves λ = −(J w + b)/K, b a target (a restitution, a correction).

- **A distance joint** keeps |p_b − p_a| = ℓ for anchor points p_a and p_b: J's direction is the unit vector between
  the anchors, one row.
- **A revolute joint** keeps p_a = p_b: two rows, a 2 × 2 block K solved by Cramer's rule with interval arithmetic,
  which refuses a determinant whose range holds zero (A0.11).
- **A contact with friction**: a normal row (Tier 7's) and a tangent row t = (−n_y, n_x), the tangent impulse clamped
  to [−μ λ_n, μ λ_n], λ_n the point's accumulated normal impulse.

**Accumulated impulses, clamped** (Catto, GDC 2006): each constraint holds its total impulse P over the step; each
pass computes a change dλ, clamps the total (P ← max(P + dλ, 0) for a contact's normal; P_t ← clamp(P_t + dλ_t,
±μ P_n) for friction) and applies only the change of P.

**The exact pendulum period.** The energy equation, θ̇² = (2g/L)(cos θ − cos θ₀), gives
T = 4√(L/g) K(k), k = sin(θ₀/2), with K(k) = ∫₀^(π/2) dφ/√(1 − k² sin² φ), the complete elliptic integral of the
first kind. Gauss showed K(k) = π/(2 M(1, √(1 − k²))), M the arithmetic-geometric mean: a₀ = 1, b₀ = √(1 − k²),
a_(n+1) = (a_n + b_n)/2, b_(n+1) = √(a_n b_n). Every b_n ≤ M ≤ a_n, and the gap squares each step, so after five steps
it is below rounding: a range proven by the bracket itself. Expanding K, T/T₀ = Σ_n c_n² k^(2n), c_n = binom(2n, n)/4ⁿ,
so k²/4 ≤ T/T₀ − 1 ≤ k²/(4(1 − k²)): the small-angle formula's error, proven. For L = 1 m in the Earth's pull at the
ground, g = 9.82022 m/s²: T₀ = 2.00502 s; at 5° T = 2.00598 s (T/T₀ = 1.000476); at 90° T = 2.36661 s
(1.180341); at 170° T = 4.89098 s.

**A pendulum from existing shapes.** A dumbbell (Tier 6) pinned at one of its lumps is a simple pendulum: the pinned
lump sits on the axis, the other swings at L, I about the pin is (m/2) L² and the torque arm of the weight is L/2, so
T₀ = 2π√((m/2) L²/(m g L/2)) = 2π√(L/g). A disc on a distance joint to its centre is a simple pendulum too: the joint
pulls through the centre, and the disc keeps its spin.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| Velocities under forces | symplectic Euler, as box2d: v += a dt, solve the constraints, x += v dt | the integrator's truncation as at Tier 5: ½ ‖a‖ dt² declared, or a half-step shadow where no contact begins or ends in the step |
| One fresh contact, one point | Tier 7's proof carries over | proven (A7.9, A7.10) |
| Several points, joints | sequential impulses with warm starting, ten passes (box2d-lite) or the scene's count | estimated: each constraint's residual after the passes, the change of velocity it would take to close it, declared in the velocities (A7.9 carried). The residual shrinks with warm starting, and the readings show it per constraint |
| Stick or slip | decided on ranges: a point sticks when its sliding speed's range holds zero, slides when the range excludes it | proven where decided; flagged "undecided" otherwise, and the solver tries both clamps, declaring the wider result |
| Drift | split impulses: after the velocity solve, each constraint's violation C is corrected by moving positions along M⁻¹ Jᵀ, without changing velocities | the distance moved, read each step and summed, and the violation left, measured with its range. Both are readings with proven ranges; neither is physics, and the Laws table says so |
| The pendulum's period | the AGM | proven by the bracket |
| A proven bound on a stack's solve | the error bound for a linear complementarity problem with a P-matrix (Mathias and Pang) | not planned; an option for the owner (question 5) |

Honest limits: a stack's velocities after the solve are estimates, as Tier 7's are. A joint's violation is measured
exactly at each step, but the motion it would have had without violation is the estimate.

## Engine additions

`engine/tier8_constraints/`:

- `constraint.py`: `Constraint` (the base: `bodies`, `prepare(dt)`, `warm_start()`, `solve_velocity()`,
  `solve_position()`, `violation()`, `accumulated`), `solve(constraints, dt, iterations, warm_start, correction)`,
  `Island` (Tier 7's union by moving bodies), `Residual`.
- `contact.py`: `ContactConstraint(Constraint)` built from a Tier 7 `Manifold` and the pair's friction;
  `FeatureKey` (the reference face and the incident corner); `persist(previous, current)` carrying each point's
  accumulated normal and tangent impulses to the matching point.
- `friction.py`: `Friction(static, kinetic)`, `checked_friction` (μ_k ≤ μ_s, both surely ≥ 0), `pair_friction(a, b,
  table)`, `sticks(sliding_speed)` deciding on ranges.
- `joints.py`: `DistanceJoint(Constraint)`, `RevoluteJoint(Constraint)`, each with `tension()` (its impulse over the
  step) and `power()`.
- `driven.py`: `DrivenBody`, a static body whose place and angle follow a given path: `Still`, `Steady(velocity)`,
  `Circle(centre, radius, angular_velocity)`, `Shake(axis, amplitude, angular_frequency)`. Its inverse mass and
  inertia are zero; its velocity is the path's derivative. (Named with "shake" and "angular frequency": "oscillat" is
  Tier 9's word in the architecture test.)
- `pendulum.py`: `arithmetic_geometric_mean(a, b)` with its proven bracket, `complete_elliptic_k(k)`,
  `simple_period(length, g, amplitude)`, `physical_period(inertia_about_pin, mass, arm, g, amplitude)`,
  `small_angle_error(amplitude)` (the bounds k²/4 and k²/(4(1 − k²))).
- `assumptions.py`.

**Excluded, though tempting:** soft constraints with stiffness and damping (Tier 9's springs); joint motors and
angle limits; a weld joint (the spec lists it in the physics scope and no Tier 8 scenario needs it); 3D joints; a
direct LCP solver (Lemke); rolling resistance and anisotropic friction; continuous collision detection.

## Re-openings this tier forces

| Earlier tier | What | Why | Commit |
|---|---|---|---|
| 7 | `narrow.ContactPoint` gains `feature`, the pair of the reference face and the incident corner (box2d-lite's `FeaturePair`) | warm starting matches a point to the same point a step later | `tier7: contact points carry the features that made them` |
| 7 | `solver.resolve` stays as the memoryless baseline (A7.7, A7.11 hold for scenes that choose it); a test proves Tier 8's solver with warm starting off and no friction gives the same impulses on the three-box stack | the spec says the contact is refactored onto the new base; keeping the old one keeps Tier 7's presets and their numbers | `tier7: the memoryless contact solver becomes Tier 8's baseline` |
| 5 (simulation) | `LAWS` and `Scene.laws` become a registry each tier extends; A5.16 reworded | heat (friction), a pivot from outside (momentum) and position correction are new rows | `tier5: the laws a scene checks become a registry` |
| 0 (simulation) | `Phase` and `Spin` become two kinds of a calculator stretch, any closed form with `state(t)` | the incline's block and the pendulum need closed forms of other kinds | `tier0: a calculator's stretch is any closed form` |
| 6 | `shapes.Ring`, I = m r², an outline of a disc | the race down a ramp needs a hoop (decision D9) | `tier6: a ring, for a race down a ramp` |

## Older models kept as limits

- **The small-angle pendulum.** T₀ = 2π√(L/g) is the k → 0 limit of 4√(L/g) K(k), with k²/4 ≤ T/T₀ − 1 ≤
  k²/(4(1 − k²)). A watch on the pendulum's crossings validated against T₀ widens T₀'s range by the upper bound; at
  5° the widening is 4.8 × 10⁻⁴ T₀, inside a run's range at dt = 1 ms. PENDULUM_SWINGS_WIDE at 90° shows the
  small-angle event window and the AGM's side by side: the small-angle one fails by 18%, flagged "outside its
  domain".
- **Tier 7's memoryless contact** is the limit of Tier 8's solver with warm starting off and μ = 0: equal, proven by
  a test.
- **The rigid joint** is itself the stiff limit of Tier 9's spring; that limit is declared at Tier 9.

## Assumptions to register

Engine:

- **A8.1** Coulomb friction: a sliding contact's friction is μ_k times its normal force, against the sliding; a
  sticking contact's is at most μ_s times it.
- **A8.2** A contact sticks while its sliding speed's range holds zero and slides when the range excludes it; a case
  the ranges leave open is flagged and solved both ways, the wider result declared.
- **A8.3** Friction coefficients are plain numbers, surely nonnegative, with μ_k ≤ μ_s.
- **A8.4** A constraint C = 0 is enforced on velocities: J w = target after the solve, by an impulse along Jᵀ.
- **A8.5** An ideal joint does no work: its impulse lies along Jᵀ, at right angles to every motion it allows; its
  power is read and agrees with zero.
- **A8.6** Warm starting: a contact or joint that persists starts each step's solve from its last accumulated
  impulse; contacts persist when their features match.
- **A8.7** Drift is corrected by moving positions along M⁻¹ Jᵀ without changing velocities; the distance moved each
  step is declared and read.
- **A8.8** A solve's residual is declared in the velocities it leaves (A7.9 carried to joints and friction).
- **A8.9** A driven body follows its given path; no impulse changes it.
- **A8.10** A constraint's force is its impulse over the step: the normal force, the friction force, the tension.
- **A8.11** A pendulum's period is 4√(L/g) K(sin(θ₀/2)), K by the arithmetic-geometric mean, its range proven by
  the bracketing means.

Simulation:

- **A8.12** Joints are named, added and removed at any moment; a removal starts a new stretch for the laws.
- **A8.13** Each body has a surface, and each pair of surfaces a static and a kinetic coefficient, from the scene's
  table or, where the table has no row, the geometric mean of the two surfaces' own.
- **A8.14** Friction's work is heat: the energy ledger gains a "heat" line, and energy is not promised where
  friction can act.
- **A8.15** A fixed pivot or a driven body acts from outside: momentum is not promised, energy is promised where
  every joint is ideal and no body is driven.

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `set_surface(object_id, surface)` | Inspector, Surface: a list (ice, steel, rubber, wood, concrete, sandpaper, cloth) |
| `set_friction(surface_a, surface_b, static, kinetic)` | Surfaces panel: the pair table, each cell editable |
| `add_distance_joint(name, first_id, second_id, anchor_first, anchor_second, length=None)` | Joint tool: click a body, then another body or empty space (a fixed point); the anchors where clicked, draggable |
| `add_revolute_joint(name, first_id, second_id, pivot)` | the same tool with Revolute chosen; `second_id=None` pins to the world |
| `remove_joint(name)`, `joints()`, `joint(name)` | Joints panel: each joint's kind, bodies, length, violation, tension, power; a remove button |
| `set_warm_starting(on)`, `set_iterations(count)`, `set_position_correction(kind, fraction=None)` with kinds "none", "split", "baumgarte" | Solver panel |
| `add_driven_body(name, x, shape, path)`, `set_path(object_id, path)` | Objects panel: "Add a driven body", its path's kind and numbers |

Readings: `readings.constraints(scene)` (each joint and contact: forces, violation, residual, stick or slip),
`readings.energy_ledger(scene)` gains heat and position correction, `readings.symmetries(scene)` rows.

Views: arrows for the normal force, the friction force and each joint's tension, each toggled (View menu); the
friction cone at each contact point, a wedge of half-angle atan μ_s about the normal; each contact point coloured by
its state (sticking green, sliding orange, undecided grey); a joint's violation drawn as a red gap between its
anchors; a graph of the residual per pass, for the guide.

## Presets

### The spec's acceptance scenarios

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| STACK_OF_THREE | Tier 7's stack, warm starting and split impulses on | the top box stays within 0.1 mm for 10 s; the Solver panel's residual per contact |
| STACK_WITHOUT_MEMORY | the same, warm starting off and no correction | Tier 7's failure re-run: the drift Tier 7 logged |
| BLOCK_HOLDS_ON_AN_INCLINE | 1 kg box on 30° rubber on concrete, μ_s = 0.6, μ_k = 0.4 | stays: tan 30° = 0.57735 < 0.6; static friction reads m g sin θ = 4.91011 N, below μ_s N = 5.10274 N |
| BLOCK_SLIDES_DOWN_AN_INCLINE | the same at 35° | slides at g(sin 35° − 0.4 cos 35°) = 2.41495 m/s², validated against the calculator's constant acceleration |
| REVOLUTE_PENDULUM | a 1 m dumbbell pinned at one lump, released at 5° | period 2.00598 s by the AGM, validated; the small-angle 2.00502 s agrees within its declared error |

### Wacky scenarios

| Key | What it shows, and why it is vivid |
|---|---|
| ICE_THEN_SANDPAPER | a box released on a 20° ramp: 2 m of ice (μ_k 0.03) then sandpaper (μ_s 0.9, μ_k 0.7). It reaches 3.51 m/s on the ice in 1.14 s, brakes at 3.10 m/s² on the sandpaper and stops 1.99 m on, and stays: tan 20° = 0.364 < 0.9 |
| TABLECLOTH_TRICK | a cloth pulled from under a plate in 0.1 s moves the plate by μ_k g t²/2 = 1.5 cm; pulled slowly at 0.2 m/s, the plate sticks to it and leaves the table |
| LADDER_LEAVES_THE_WALL | a 3 m ladder on a frictionless wall and floor, from 60°: its top leaves the wall when it has fallen to ⅔ of its starting height, 1.732 m; a constraint force that reaches zero and lets go |
| LEANING_TOWER_OF_BLOCKS | four blocks stacked with offsets ½, ¼, ⅙, ⅛ of a length overhang the table's edge by 25/24 of a block: the top block lies wholly beyond the table; the top block pushed 1 mm farther topples |
| RACE_DOWN_A_RAMP | a hoop, a disc and a box on ice, 2 m down a 30° ramp: the box arrives at 0.927 s, the disc at 1.105 s, the hoop at 1.276 s; the spin takes its share of the energy |
| NEWTONS_CRADLE | five balls on distance joints, e = 1: one in, one out with gaps of 1 mm; touching at rest, the sequential solver's order decides what comes out, shown side by side |
| CHAIN_FALLS_FASTER_THAN_G | a chain of 40 links held at both ends, one end released: the free end accelerates faster than g (Calkin and March, 1989) |
| MERRY_GO_ROUND_PENDULUM | top-down, no gravity: a ball on a 0.5 m rope tied to the rim of a disc of radius 2 m turning at 1 rad/s swings like a pendulum about the outward line, period 2π√(ℓ/(ω² R)) = 3.1416 s: gravity made by spinning |
| JOINT_THAT_PUMPS_ENERGY | a "what if": Baumgarte's correction at full strength, β = 1, on a pendulum: the joint does work and the pendulum swings higher every swing; the Laws table flags energy BROKEN and names A8.5 |
| PYRAMID_OF_TEN | ten boxes in a pyramid: with warm starting it stands; without it collapses in seconds |
| PAINLEVES_ROD (stretch, decision 4) | a rod sliding on a floor with μ = 1.5 > 4/3 at a steep angle: rigid bodies with Coulomb friction have no consistent answer (Painlevé, 1895); the solver's residual does not shrink and the engine says so |

## The lesson

- **The story.** Tier 7's stack sinks by the drift it logged. The question: how does a floor know how hard to push?
- **Why it must be so.** Constraint forces have no formula; they are whatever keeps a constraint, along its
  gradient. An ideal constraint does no work (d'Alembert). Nature deviates from free motion as little as the
  constraints allow (Gauss). Friction's μ N from asperities (Bowden and Tabor). Static friction is a constraint force
  with a ceiling.
- **What if.** Friction switched off (the ladder falls, the disc skids down the ramp beside the box); a joint that
  does work (JOINT_THAT_PUMPS_ENERGY); Painlevé's rod, where the model itself has no answer.
- **The numbers.** 2.41495 m/s² on the 35° slope; static friction 4.91011 N below its ceiling 5.10274 N on the 30°
  slope; the pendulum's 2.00598 s and 2.36661 s; the stack's drift with and without memory.
- **Guide page.** `docs/guide/pages/tier8_constraints.html`, "The impulse that keeps a joint": the Jacobian and the
  effective mass worked for a revolute joint; the friction cone; a figure of the accumulated impulses of a two-point
  box converging pass by pass, with and without warm starting; the AGM's two sequences closing on K for θ₀ = 90°.
- **Literature.** MIT 8.01 Fall 1999 (Lewin), Lecture 8 (friction), Lecture 10 (pendulums, the small-angle
  approximation), Lecture 24 (rolling motion), Lecture 25 (static equilibrium, stability). Erin Catto, "Fast and
  Simple Physics using Sequential Impulses" (GDC 2006: accumulated impulses, warm starting), "Understanding
  Constraints" (GDC 2014); box2d-lite, `Arbiter.cpp` (friction, feature pairs, warm starting) and `Joint.cpp` (the
  revolute joint). Randy Gaul, ImpulseEngine (friction). F. P. Bowden and D. Tabor, *The Friction and Lubrication of
  Solids* (1950). J. le R. d'Alembert, *Traité de dynamique* (1743). C. F. Gauss, "Über ein neues allgemeines
  Grundgesetz der Mechanik", J. reine angew. Math. 4, 232 (1829). P. Painlevé, *Leçons sur le frottement* (1895).
  J. M. Borwein and P. B. Borwein, *Pi and the AGM* (1987), ch. 1. M. G. Calkin and R. H. March, "The dynamics of a
  falling chain", Am. J. Phys. 57, 154 (1989). M. Paterson and U. Zwick, "Overhang", Amer. Math. Monthly 116, 19
  (2009). E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, ch. VII (RATTLE, for contrast).

## Commits, in order

1. (Tier 7, in P1) the two strict expected failures, their measured numbers in `tier7.md`.
2. `tier7: contact points carry the features that made them` (re-opening).
3. `tier8: a constraint with an accumulated impulse, and the contact as one` — `Constraint`, `ContactConstraint`,
   `solve`; test: with memory off and μ = 0 it gives Tier 7's impulses on the stack.
4. `tier7: the memoryless contact solver becomes Tier 8's baseline` (re-opening, notes only).
5. `tier8: warm starting and contact persistence` — the stack's test passes; the xfail marker removed in this commit.
6. `tier8: split impulses correct drift, the distance declared`.
7. `tier8: Coulomb friction, sticking decided on ranges` — the incline test passes; the slide's acceleration test.
8. `tier8: the distance joint`.
9. `tier8: the revolute joint` — the 2 × 2 block.
10. `tier8: the pendulum's period by the arithmetic-geometric mean` — the revolute pendulum's test.
11. `tier8: driven bodies`.
12. `tier8: the engine's assumptions A8.1 to A8.11`.
13. `tier0: a calculator's stretch is any closed form` and `tier5: the laws a scene checks become a registry`
    (re-openings, simulation).
14. `tier8: surfaces, joints, the solver and driven bodies in the Scene`, with A8.12 to A8.15 and the readings.
15. `tier8: the sandbox's joint tool, the Surfaces, Joints and Solver panels, and the constraint forces drawn`.
16. `tier6: a ring, for a race down a ramp` (if D9).
17. `tier8: the spec's presets` (five, with explainers from runs).
18. `tier8: …` the wacky presets, two or three a commit, each with its explainer.
19. `tier8: the notes`, `tier8: the walkthrough`, `tier8: a guide to the impulse that keeps a joint`, README.
20. `tier8: a joint cannot bounce` — Tier 9's trigger, a strict xfail.

## Risks, and questions for the owner

- **Run time.** Tier 7's estimated ranges replay the solve once per degree of freedom. A ten-box pyramid has 30, and
  ten passes over about 20 points; at 1.5 μs a Quantity operation, a step may take a fraction of a second, and 10 s at
  1 ms takes minutes. Mitigation: profile first; declare the estimate every step from a cheaper bound where a proven
  one is not available. Question 1: the run-time budget (decision D18).
- **The stack's threshold.** 0.1 mm over 10 s is the plan's proposal for "tight" (the spec gives none). Question 2.
- **Split impulses or Baumgarte** (decision D6). Question 3.
- **Painlevé's rod** is hard to reproduce cleanly. Question 4: include it as a stretch.
- **A proven bound for a stack's solve** (Mathias and Pang's LCP error bound) would replace an estimate by a proof for
  small islands. Question 5: worth a commit?
- **The spec's trigger to leave** points at Tier 10 from both Tier 8 and Tier 9. The plan's replacement is decision D3.

## The trigger to leave

`tests/test_tier8_hung_from_a_spring.py::test_a_block_pulled_down_and_released_bounces_with_a_period_of_0_628_s`. A
1 kg block hangs from a ceiling by a distance joint standing where a spring of 100 N/m would hang. Pulled down 5 cm
and released, a spring would bounce it with the period 2π√(m/k) = 0.62832 s. A joint is rigid, so the test's
assertion that the block's height changes by more than 4 cm within the first 0.32 s fails; and soft constraints are
forbidden at Tier 8 (spec). The spec's own Tier 8 trigger, a pendulum whose period the engine can measure but not
derive from a principle, moves to Tier 10's motivation (decision D3).
