# Plan: Tier 8, constraints, joints, friction and stacking stability

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier8_constraints/`. Written on 2026-10-06 from the draft of
the same day, against Tier 7 as it stands on branch `wip/tier7-contacts` (the engine `engine/tier7_collision/`, the
Scene's contact calls, the presets in `simulation/presets/tier7.py`, the notes `docs/tier_notes/tier7.md`) and the
measured-data convention of `docs/guides/data.md` (A0.40, `simulation/data.py`). The sections follow the overview's order;
a register of measured data and a section on the solver's order of operations are added.

## In one paragraph

Tier 7 solves each contact afresh every step, with no memory and no friction. Three 1 kg boxes stacked on a floor
sink 0.506 mm in 0.2 s and tilt, and their ranges grow until the step refuses at 0.232 s. A steel block on a 30°
steel slope slides away at 4.91 m/s², where the handbook's coefficient of static friction, 0.74, holds it still.
Tier 8 names the pattern Tier 7 used, a constraint on the bodies' velocities kept by an impulse along the
constraint's gradient, and gives it three things:
a memory (warm starting: each contact starts its solve from its impulse of the step before, matched to the same
contact by the features that made it); friction under Coulomb's law, with a static and a kinetic coefficient; and two
joints built on the same base, a distance joint and a revolute joint. A position correction moves bodies back onto
their constraints without touching their velocities, and declares the distance it moved them and the energy that
changed. The pendulum's period gets its exact value from Gauss's arithmetic-geometric mean, with a proven range, and
the small-angle formula becomes its limit with a proven error.

## The trigger, against what was measured

### What Tier 7 does, measured in this engine

#### The stack

The test
`tests/test_tier7_stacking.py::test_three_stacked_boxes_rest_for_a_second_within_a_hundredth_of_a_millimetre`
exists on `wip/tier7-contacts` as a strict expected failure. Three 1 kg boxes, 0.4 m by 0.2 m, stand at heights 0.1,
0.3 and 0.5 m on a static floor in the Earth's pull, with e = 0, stepped every 1 ms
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

#### The slope

Tier 7's contact can only push along its normal (A7.5), so a box on a static slope at angle θ slides at
g sin θ, 4.91011 m/s² at 30° on the Earth's ground. Prerequisite P1 adds the second trigger in the form the stacking
test set: `tests/test_tier7_block_on_a_slope.py::test_a_steel_block_on_a_steel_slope_at_30_degrees_stays_put`, a strict
expected failure that calls `scene.set_surface` (Tier 8's vocabulary; `AttributeError` today), its docstring logging
the slide measured in a Tier 7 preset, BLOCK_ON_A_FRICTIONLESS_SLOPE: the box's acceleration along the slope, read
from the run, against g sin 30° = 4.91011 m/s².

#### The braking car

Tier 0's [car brakes to a stop](preset:BRAKING_CAR) and, pressed on, reverses: its −6 m/s² is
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
| D8.4 | Friction nearly proportional to the load, over woods, iron and copper, dry and with water, olive oil, tallow, axle grease and soot; static friction of wood rising with the time of repose, over periods from half a second to almost four days | C. A. Coulomb, *Théorie des machines simples, en ayant égard au frottement de leurs parties et à la roideur des cordages*, the Académie's double prize of 1781, from experiments at the arsenal of Rochefort; printed in *Mémoires de mathématique et de physique présentés à l'Académie royale des sciences par divers savans* 10 (1785) | to read | the title, the prize, Rochefort, the materials and lubricants, the repose times, from search summaries of Dowson's and Popova and Popov's histories. The brief's title, "Essai sur la théorie des machines simples", matches no printing found: the printed title is the one given here | the lesson, and what the model leaves out |
| D8.5 | Static coefficients after long repose: pine on pine 0.56, oak on pine 0.66, elm on elm 0.46, oak on oak 0.43 | attributed to Coulomb (1785) by a secondary summary | none seen | unverified: not traced to a page of the memoir | none until traced |
| D8.6 | A body drawn along a plane by a falling weight: the friction of hard bodies in motion is a uniformly retarding force | S. Vince, "On the motion of bodies affected by friction", *Phil. Trans. R. Soc.* 75, 165–189 (1785), read 25 November 1784, doi 10.1098/rstl.1785.0010 | to read | the paper, its date and its question; the conclusion's wording is unverified | the lesson: kinetic friction independent of speed |
| D8.7 | Oak on oak, dry: fibres parallel μ_s 0.62, μ_k 0.48; fibres crossed μ_s 0.54, μ_k 0.32 | A. Morin, "Nouvelles expériences sur le frottement, faites à Metz en 1831, 1832 et 1833", *Mémoires présentés par divers savants à l'Académie des Sciences* (1833 and 1835) | none seen | Morin's memoirs and their years verified; the four figures appear in engineering tables, their attribution to Morin unverified | OAK_ON_OAK, once traced |
| D8.8 | Mild steel on mild steel, dry: static 0.74, sliding 0.57 | tables in R. L. Weber, K. V. Manning and M. W. White, *College Physics*, 4th ed. (McGraw-Hill), as compiled by G. Elert's *Physics Factbook*; the CRC *Handbook of Chemistry and Physics* prints a table of coefficients taken from D. D. Fuller in the *American Institute of Physics Handbook*, 3rd ed. (1972) | none printed | the pair of figures, widely tabulated; the handbook's page and its own source unverified | the slope's trigger; BLOCK_HOLDS_ON_A_SLOPE, BLOCK_SLIDES_DOWN_A_SLOPE |
| D8.9 | A steel speed skate on ice: mean coefficient 0.0046 on the straights, 0.0059 in the curves, measured with instrumented skates during skating | J. J. de Koning, G. de Groot and G. J. van Ingen Schenau, "Ice friction during speed skating", *J. Biomechanics* 25(6), 565–571 (1992) | to read from the paper's tables | the figures and the method, from the abstract | ICE_THEN_SANDPAPER, RACE_DOWN_A_RAMP |
| D8.10 | Sliding friction of a sledge on sand falls as water is added, to about half the dry pulling force at the right water content, and rises again with more water | A. Fall, B. Weber, M. Pakpour, N. Lenoir, N. Shahidzadeh, J. Fiscina, C. Wagner and D. Bonn, "Sliding friction on wet and dry sand", *Phys. Rev. Lett.* 112, 175502 (2014) | to read from the paper's figure | the finding and the halving, from the abstract and APS's summary; the coefficients per water content unverified | EGYPTIAN_SLEDGE |
| D8.11 | Stops with ABS shorter than with the wheels locked on most surfaces; on loose gravel, 27.2% longer on average | G. J. Forkenbrock, M. Flick and W. R. Garrott, "A comprehensive light vehicle antilock brake system test track performance evaluation", SAE Technical Paper 1999-01-1287 (NHTSA's Light Vehicle ABS Research Program) | to read from the paper's tables | the finding and the 27.2%, from the abstract | LOCKED_WHEELS_AGAINST_ABS |
| D8.12 | Static friction measured again and again on one interface scatters, and the scatter belongs to the interface | G. Albertini, S. Karrer, M. D. Grigoriu and D. S. Kammer, "Stochastic properties of static friction", *J. Mech. Phys. Solids* (2021), arXiv 2005.06113 | (the subject of the paper) | from the abstract | the lesson: why a coefficient carries a standard uncertainty |
| D8.13 | A block on a tilted plane slides at an angle read on camera; μ_s = tan θ | W. Lewin, MIT 8.01 Fall 1999, Lecture 8, "Frictional Forces", recorded 24 September 1999 | none | the lecture and its demonstration, from the course listing; the angle he reads is unverified | the lesson |
| D8.14 | The free end of a falling folded chain accelerates faster than g | M. G. Calkin and R. H. March, "The dynamics of a falling chain: I", *Am. J. Phys.* 57, 154–157 (1989) | to read | unverified (cited from memory) | CHAIN_FALLS_FASTER_THAN_G |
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

### The constraint force: the force with no formula

Gravity has a law, G M m/r²; the floor's push has none. It is
whatever it takes to keep the box out of the floor: zero for a box in the air, m g for a box at rest, 3 m g under a
stack of three. A constraint force is defined by what it prevents. Lagrange's mathematics says how: a constraint
C(x) = 0 on the bodies' places is kept by a force along its gradient, F = ∇C λ, with the multiplier λ whatever keeps
C at zero. In the engine the gradient is the row J of C's partial derivatives, and λ is an impulse over the step.

### Why an ideal constraint does no work

A constraint that holds for all time, C(x) = 0, has a rate Ċ = J v = 0
along every motion it allows. Its force is Jᵀ λ, so its power is vᵀ Jᵀ λ = (J v) λ = 0. A rigid rod and a
frictionless hinge cannot store energy (no spring) or spend it (nothing slides), and this is the same fact in
symbols: d'Alembert's principle, that constraint forces do no work in any motion the constraints allow. The
exceptions are where the derivation's premise fails, and each is a preset:

- a constraint that moves with time, C(x, t) = 0 (a pivot on a turning disc, a tablecloth pulled), has
  J v = −∂C/∂t, and its force does work −λ ∂C/∂t (MERRY_GO_ROUND_PENDULUM, TABLECLOTH_TRICK);
- a contact at the moment of impact has J v jumping from −u to e u: its work is the impact's loss, Tier 7's;
- friction at a sliding point pushes along the tangent while the point slides along it: power −μ_k λ_n |v_t|,
  always below zero, which is heat.

In the engine, after the solve each constraint's power is λ (J v) = λ r, its impulse times its residual r. So the
work a joint does in a step is bounded by |λ| |r|, read in the Joints panel, and it agrees with zero within that
bound. JOINT_THAT_PUMPS_ENERGY and BAUMGARTE_THROWS_A_BOX show what a correction that breaks the premise does.

### Why the solver is an optimizer (Gauss's principle of least constraint, 1829)

Of all the velocities the
constraints allow, nature picks the one nearest the free velocity v* in the measure of kinetic energy:
minimize ½ (v − v*)ᵀ M (v − v*) subject to J v = 0 for joints and J_n v ≥ 0 for contacts. Its conditions of
optimality are M (v − v*) = Jᵀ λ with λ ≥ 0 at each contact and λ (J_n v) = 0: a contact pushes only while it closes,
and every impulse lies along a gradient. These are the impulses Tier 7 computes. Written in λ alone, the problem
minimizes ½ λᵀ A λ + λᵀ b with A = J M⁻¹ Jᵀ and b = J v*, subject to λ ≥ 0 at contacts: a convex quadratic program,
whose conditions are a linear complementarity problem. Sequential impulses minimize it one coordinate at a time,
exactly in that coordinate, then clip: projected Gauss–Seidel.

### Why warm starting converges, and why it is needed

Each update of projected Gauss–Seidel lowers the quadratic's
value. Where the rows of J are independent, A is positive definite, the minimum is unique, and the iterates reach it
from any start, the error shrinking each pass by at least a factor ρ < 1 that A fixes (C. W. Cryer, SIAM J. Control
9, 385 (1971), for the bound-constrained case; to verify). Ten passes multiply the starting error by ρ¹⁰. Started from
zero, the error is the whole answer: the weight over the step. Started from the last step's impulses, the error is
the change of the answer since the last step: zero for a stack at rest. A tall stack has ρ near 1, since each pass
carries the weight down by one box, and Tier 7's first step leaves 17% of the floor's share undone (0.02448 N s of
0.02946 N s). Warm starting spreads the passes over steps: after n steps at rest the stack's solve has had 10 n passes
on one problem (Catto's "temporal coherence"). The law is unchanged; the solver's starting guess improves.

Friction breaks the argument: the friction row's bound μ λ_n moves as λ_n changes, and the problem is no longer a
quadratic program. Convergence with friction is measured (the residual per pass, in the Solver panel), and the
plan claims no proof of it.

### Friction is an empirical law

Leonardo sketched blocks dragged on their face and their edge (D8.2). Amontons
stated in 1699 that friction is proportional to the load and independent of the area, about one third of the load
for every greased material he tried (D8.1). Euler gave the angle of slip its tangent and separated friction at rest
from friction in motion (D8.3). Coulomb tested woods and metals, dry and lubricated, under loads, at speeds and after
rests of half a second to four days, at the arsenal of Rochefort (D8.4). Vince timed bodies drawn across a plane and
found the friction of hard bodies in motion a uniformly retarding force (D8.6). Morin's tables at Metz (D8.7) fed a
century of engineers' handbooks (D8.8). Coulomb's law, as engines use it, is their summary:

- at rest, the friction force is whatever keeps the surfaces from sliding, up to μ_s N, and no more;
- sliding, it is μ_k N, against the sliding, whatever the speed and the area.

### Why proportional to the load and independent of the area (Bowden and Tabor, 1950)

Two surfaces touch at the
tips of their roughness, the asperities. Each tip flattens until the pressure on it falls to the softer material's
yield pressure p, so the true area of contact is A_true = N/p, set by the load and blind to the apparent area. To
slide, the junctions must be sheared, at the softer material's shear strength s: F = s A_true = (s/p) N = μ N. A brick
on its face or on its edge needs the same push (AMONTONS_BRICK). Static friction exceeds kinetic because junctions at
rest creep and grow: Coulomb's wood gained static friction over days (D8.4), and J. H. Dieterich measured the growth
in rock as the logarithm of the time in contact (J. Geophys. Res. 77, 3690 (1972)).

### What the law leaves out

A8.1 is a model with a domain, and the lesson names its edges:

1. μ belongs to a pair of surfaces in a condition: greased, dry, wet, hot. D8.1, D8.5 and D8.7 disagree by a factor
   of two for wood.
2. Static friction grows with the time at rest (D8.4); kinetic friction varies with speed (Stribeck's curve in
   lubricated contacts; A. Ruina's rate-and-state laws, J. Geophys. Res. 88, 10359 (1983)).
3. Elastomers break Amontons's area law: a tyre's grip depends on its area, its speed and its temperature.
4. Soft ground is ploughed: a sledge on dry sand pushes a heap ahead of it, and wet sand halves the pull (D8.10).
5. Repeated measurements on one pair scatter, and the scatter belongs to the interface (D8.12): a coefficient
   carries a standard uncertainty like any measured figure.
6. A rigid box on two points in a flat scene with friction is statically indeterminate: equilibrium fixes the sum of
   the two friction forces and leaves their split open. The engine's split is one solution of many (A8.12).
7. Rigid bodies with Coulomb friction can have no consistent motion at all: a rod sliding on a floor with μ above
   4/3 at a steep angle (P. Painlevé, *Leçons sur le frottement*, 1895; D. E. Stewart, SIAM Review 42, 3 (2000)). A
   solver on velocities answers with an impulse where no collision occurred, the rod's end stopping dead
   (C. Génot and B. Brogliato, Eur. J. Mech. A/Solids 18, 653 (1999); to verify) (PAINLEVES_ROD).

### The friction cone, and the angle of slip

In a flat scene the contact forces Coulomb's law allows at rest,
λ_n n + λ_t t with |λ_t| ≤ μ_s λ_n, fill a wedge of half-angle φ = atan μ_s about the normal. A block on a slope at θ
feels its weight at an angle θ from the slope's normal. The floor can hold the block when its push, equal and
opposite to the weight, lies in the wedge: when θ ≤ φ. The angle of slip is the cone's half-angle, Euler's
tan α = μ (D8.3). In three dimensions the wedge becomes a round cone, which engines approximate by a four-sided
pyramid; in a flat scene the tangent has one direction and the wedge is exact, two clamps on one number.

### Why friction opposes the sliding (maximal dissipation)

Of all the forces in the cone at a sliding point, kinetic
friction is the one whose power is most negative: −μ_k λ_n v_t/|v_t| (J. J. Moreau, "Unilateral contact and dry
friction in finite freedom dynamics", in *Nonsmooth Mechanics and Applications*, CISM Courses 302, Springer (1988)).
Friction that pushed along the sliding would do positive work: a block on a level floor would speed itself up, energy
from nothing. The engine refuses a negative coefficient (A8.3), and the energy ledger's heat line is never below zero.

### The block on a slope

Across the slope the floor's push balances the weight's part m g cos θ, so N = m g cos θ;
along it the weight pulls m g sin θ. Sliding, the block accelerates at g(sin θ − μ_k cos θ). At rest, static friction
supplies m g sin θ, which the floor can give while m g sin θ ≤ μ_s m g cos θ, that is tan θ ≤ μ_s. In the planet's
pull the direction of g turns by x/R radians over a run x along the ground, 1.6 × 10⁻⁷ rad a metre, declared as at
A5.28.

### Rolling

A disc rolling without slipping touches the ramp at a point at rest, so static friction does no work,
and the energy goes into the spin as well as the motion: a = g sin θ/(1 + k), k = I/(m r²). The friction it takes
is m g sin θ k/(1 + k), so rolling needs μ_s ≥ tan θ k/(1 + k): 0.19245 for a disc (k = ½) and 0.28868 for a hoop
(k = 1) on 30°. Below that the wheel skids.

### The ladder

Two discs joined by a distance joint of length ℓ, one against a frictionless wall, one on a
frictionless floor, form a ladder whose centre moves on a circle of radius ℓ/2 about the corner. With φ the joint's
angle from the vertical, energy gives (ℓ/2)² (1 + 4k) φ̇² = g ℓ (cos φ₀ − cos φ), k = I/(m ℓ²), so φ̇² is a constant
times cos φ₀ − cos φ whatever the mass distribution. The wall pushes while the centre's horizontal speed,
(ℓ/2) cos φ φ̇, grows; it stops pushing where cos² φ (cos φ₀ − cos φ) is greatest, at cos φ = ⅔ cos φ₀. The top
leaves the wall at two thirds of its starting height, for a ladder of any build. From 60° above the floor with
ℓ = 3 m: 2.59808 m to 1.73205 m. With friction on the floor and none on the wall, it stands while μ_s ≥ 1/(2 tan θ),
0.28868 at 60°.

### A pendulum on a merry-go-round

A ball on a rope of length ℓ tied to the rim of a disc of radius R turning at ω,
with no gravity. In the disc's turning frame the ball feels ω² times its distance from the axis, outward; the torque
of that pull about the rim point, at an angle α from the outward line, is −m ω² ℓ R sin α, so ℓ α̈ = −ω² R sin α
exactly. The ball swings as a pendulum in a field of strength ω² R, and the Coriolis force, at right angles to its
motion, lies along the rope and is taken by the tension. Period 4√(ℓ/(ω² R)) K(sin(α₀/2)): π s for small swings at
ℓ = 0.5 m, R = 2 m, ω = 1 rad/s, and 3.14309 s at α₀ = 5°.

### Stacking stability

A stack stands when each sub-stack's centre of mass lies over the block beneath. The harmonic
stack sets each one exactly at the edge: offsets ½, ¼, ⅙, ⅛ of a block's length overhang the table by 25/24 of a
block (M. Paterson and U. Zwick, "Overhang", Amer. Math. Monthly 116, 19 (2009)). Every level balances on its edge,
which the ranges leave undecided; at 99% of those offsets four 0.4 m blocks overhang 0.4125 m and stand, the top block
with 2 mm to spare. No friction is needed: every force in the stack is vertical.

### Warm starting is numerics

A box at rest on a floor needs the same impulse
every step. Starting each step's solve from the last step's answer is the solver's memory; it changes no law. The
spec calls warm starting "a numerical-stability concept" and the thing that fixes Tier 7's stacking failure (Tier 8,
Physics scope), and the lesson keeps that distinction.

### What breaks without it

Friction off: no car can start, no person can walk, the ladder slides, the disc skids down
the ramp beside the box. Friction along the sliding: a machine that runs on nothing (refused, A8.3). A joint that does
work: a pendulum that swings higher each swing. Memory off: Tier 7's stack, sinking.

## The mathematics

### A constraint's row and its effective mass

An island's velocities are one list w, each moving body's v_x, v_y
and ω, as Tier 7's `declared.dofs` orders them. A constraint C has the rate Ċ = J w. An impulse λ along Jᵀ changes w
by M⁻¹ Jᵀ λ, M holding the masses and moments of inertia, and Ċ by K λ, K = J M⁻¹ Jᵀ, the inverse effective mass.
Each update solves Δλ = (target − J w)/K.

| Constraint | C | Row J, for bodies a and b with offsets r_a, r_b from their centres | K |
|---|---|---|---|
| Contact, normal | the separation along n | (−n, −(r_a × n), n, r_b × n) | 1/m_a + 1/m_b + (r_a × n)²/I_a + (r_b × n)²/I_b (Tier 7's) |
| Contact, friction | the slip along t, t = (n_y, −n_x) as box2d-lite's `Cross(normal, 1.0f)` | (−t, −(r_a × t), t, r_b × t) | the same with t |
| Distance joint | \|p_b − p_a\| − ℓ | (−u, −(r_a × u), u, r_b × u), u = (1/\|d\|) d, d = p_b − p_a | the same with u |
| Revolute joint | p_b − p_a, two rows | the 2 × 2 block below | |
| Rope (question 7) | \|p_b − p_a\| − ℓ ≤ 0; for a string wound on an axle of radius r, the free length less ℓ₀ + r (θ − θ₀) | as the distance joint; wound: (0, −1, −r) for a vertical string | 1/m + r²/I |

Three details the code must honour:

- Tier 7's `impulse.lever_arm` returns exactly zero for a disc, since the normal passes through its centre (A7.5). The
  friction row's arm is r × t, ± the disc's radius: Tier 8 computes it in its own module, and friction at a disc's
  rim turns the disc.
- u is (1/|d|) d, as Tier 7's discs compute their normal. The vector operation `normalize` stays held back by the
  architecture test (its row 99) until a tier names it. A joint whose anchors may coincide, |d|'s range holding zero,
  has no direction and is refused (A0.11).
- The revolute block, from box2d-lite's `Joint::PreStep`:
  K = (1/m_a + 1/m_b) 𝟙 + (1/I_a) [r_ay², −r_ax r_ay; −r_ax r_ay, r_ax²] + (1/I_b) [same with r_b]. Each added term is
  positive semidefinite, so every eigenvalue of K is at least 1/m_a + 1/m_b and det K ≥ (1/m_a + 1/m_b)² > 0 when a
  body moves: Cramer's rule with ranges never meets a determinant whose range holds zero, and the bound is a test.

Accumulated impulses and their clamps (Catto 2006; box2d-lite `Arbiter::ApplyImpulse`, lines 139–186). Each row
keeps its total impulse P over the step. A pass computes Δλ, clamps the total, and applies only the change of P:

- normal: P_n ← max(P_n + Δλ_n, 0);
- friction at a point decided sticking: P_t ← clamp(P_t + Δλ_t, −μ_s P_n, μ_s P_n);
- friction at a point decided sliding: P_t ← clamp(P_t + Δλ_t, −μ_k P_n, μ_k P_n), which saturates against the
  sliding, unless friction stops the point within the step, where the point sticks for the rest of it;
- a rope: P ≥ 0 on the pulling side; a joint: no clamp.

box2d-lite uses one μ, the geometric mean √(μ_a μ_b) of the two bodies' (`Arbiter::Arbiter`, line 31). Tier 8 keeps
Coulomb's two and takes them from a table of pairs (A8.16).

### The stick-slip step

A point sticking at the start of a step whose friction saturates at μ_s P_n breaks loose
within the step. From the moment it slides, its friction should be μ_k P_n; the solve gave μ_s P_n for the whole step.
The impulse's error is at most (μ_s − μ_k) P_n, and each velocity's error at most that times the entry of M⁻¹ Jᵀ for
it: a proven bound, declared in the velocities of the transition step (A8.2).

### A proven bound for a frictionless island (decision Q5)

For a linear complementarity problem with a P-matrix A
(a positive definite A is one), R. Mathias and J.-S. Pang bound the distance to the solution by the computed residual:
‖λ − λ*‖∞ ≤ (1 + ‖A‖∞)/c(A) · ‖min(λ, A λ + b)‖∞, with c(A) = min over ‖x‖∞ = 1 of max_i x_i (A x)_i (Linear
Algebra Appl. 132, 123 (1990); to verify). For a symmetric positive definite A with n rows, max_i x_i (A x)_i ≥
xᵀ A x/n ≥ σ_min ‖x‖₂²/n ≥ σ_min/n at ‖x‖∞ = 1, so c(A) ≥ σ_min/n, and σ_min has a proven lower bound from a Cholesky
factorization carried out with ranges or from Gershgorin's discs. The velocities' error is then M⁻¹ Jᵀ (λ − λ*): a
proven range for a frictionless stack's solve, replacing Tier 7's estimate. With friction the problem has no such
matrix, and the estimate stays.

### Position correction, three ways, named exactly

1. *Projection* (nonlinear Gauss–Seidel on places: box2d v2's position solver; SHAKE in molecular dynamics; RATTLE's
   first half, Hairer, Lubich and Wanner, *Geometric Numerical Integration*, ch. VII). After the velocities are
   solved and the places stepped, each constraint still violated by C moves the bodies along M⁻¹ Jᵀ: Δλ = −C/K,
   x ← x + M⁻¹ Jᵀ Δλ, for a few passes. Velocities are untouched.
2. *Split impulses* (Catto's pseudo-velocities, used in Bullet). A second solve on separate velocities with the target
   −β C/dt; the result moves the places and is then discarded. Velocities are untouched.
3. *Baumgarte's stabilization* (J. Baumgarte, Comput. Methods Appl. Mech. Eng. 1, 1 (1972)). The target −β C/dt is
   added to the main solve, so the correction becomes velocity, and kinetic energy, that stays. box2d-lite uses
   β = 0.2 with a slop of 0.01 m (`Arbiter::PreStep`, lines 85–109; `Joint::Set`, biasFactor 0.2). A box pressed
   5 cm into a floor at dt = 1 ms gets 0.2 × 0.05/0.001 = 10 m/s and flies 5.09 m high: 50 J from nothing
   (BAUMGARTE_THROWS_A_BOX).

The draft called method 1 "split impulses"; that name belongs to method 2. The overview's decision D6 should read
"projection, split impulses or Baumgarte". The plan recommends projection (question 3): it moves each body by an
amount read directly, keeps velocities, and is the method of RATTLE, whose analysis the guide can cite. Every method
moves bodies by no law of motion, which Tier 7 refused (A7.11): Tier 8 relaxes A7.11 for scenes that choose a
correction, declares the distance moved, and books the potential energy it changes in the ledger: a box lifted δ out
of a floor in the Earth's pull gains m g δ.

### The exact pendulum period

The energy equation, θ̇² = (2g/L)(cos θ − cos θ₀), gives T = 4√(L/g) K(k),
k = sin(θ₀/2), with K(k) = ∫₀^(π/2) dφ/√(1 − k² sin² φ), the complete elliptic integral of the first kind. Gauss showed
K(k) = π/(2 M(1, √(1 − k²))), M the arithmetic-geometric mean: a₀ = 1, b₀ = √(1 − k²), a_(n+1) = (a_n + b_n)/2,
b_(n+1) = √(a_n b_n). Every b_n ≤ M ≤ a_n, and a_(n+1) − b_(n+1) = (√a_n − √b_n)²/2 ≤ (a_n − b_n)²/(8 b_n): the gap
squares each step, and five steps bring it below rounding for k ≤ sin 85°. Computed with ranges, [b_n.lower,
a_n.upper] holds M: a range proven by the bracket itself. Expanding K, T/T₀ = Σ c_n² k^(2n) with c_n = binom(2n, n)/4ⁿ;
c_1² = ¼ and every c_n² ≤ ¼, so k²/4 ≤ T/T₀ − 1 ≤ k²/(4(1 − k²)): the small-angle formula's error, proven. For
L = 1 m in the Earth's pull at the ground, T₀ = 2π√(L/g) = 2.0050222 s:

| Amplitude θ₀ | T | T/T₀ − 1 | lower bound k²/4 | upper bound k²/(4(1 − k²)) |
|---|---|---|---|---|
| 5° | 2.0059769 s | 4.7617 × 10⁻⁴ | 4.7566 × 10⁻⁴ | 4.7657 × 10⁻⁴ |
| 10° | 2.0088462 s | 1.9072 × 10⁻³ | 1.8990 × 10⁻³ | 1.9136 × 10⁻³ |
| 30° | 2.0399272 s | 1.7409 × 10⁻² | 1.6747 × 10⁻² | 1.7949 × 10⁻² |
| 90° | 2.3666091 s | 0.18034 | 0.125 | 0.25 |
| 170° | 4.8909764 s | 1.4394 | 0.2481 | 32.66 |

### Why the AGM is forced at Tier 8

The spec's scenario asks the small-angle period. At 5° the tenth crossing comes at
10 T = 20.0598 s, and 10 T₀ = 20.0502 s misses it by 9.5 ms, about ten of the watch's 1 ms windows. A calculator holding
T₀ alone fails the validation; T₀ widened by its proven upper bound holds it. That failing test opens the AGM's
commit (commit 15), and the AGM is the calculator's mathematics for the pendulum: energy (Tier 3) and an integral.

### A pendulum from shapes that exist

A dumbbell (Tier 6) pinned by a revolute joint at one of its lumps is a simple
pendulum: the pinned lump sits on the axis, the other swings at L, I about the pin is (m/2) L², and the weight's arm
is L/2, so T₀ = 2π√((m/2) L²/(m g L/2)) = 2π√(L/g). A disc on a distance joint to its centre is a simple pendulum
too: the joint pulls through the centre, and the disc keeps its spin.

## The solver's order within a step

Tier 7 steps every body (forward Euler, x ← x + v dt, v ← v + a dt), checks the step against the calculator, finds the
contacts at the new places and solves the velocities there (A7.15). box2d-lite's `World::Step` integrates the forces
(v ← v + a dt), solves at the old places, then moves (x ← x + v dt). Write X_n for Tier 7's places after step n + 1
and S(X, v) for the solve. Tier 7 gives V_(n+1) = S(X_n, V_n + a(X_(n−1)) dt), X_(n+1) = X_n + V_(n+1) dt; box2d-lite
gives V_(n+1) = S(X_n, V_n + a(X_n) dt), X_(n+1) = X_n + V_(n+1) dt. They are one algorithm, symplectic Euler with the
solve, except that Tier 7 takes the acceleration one place earlier. In a uniform field they are identical; in the
planet's pull they differ by the pull's variation over a step, which A5.28 already bounds. The plan keeps Tier 7's
order (no re-opening of A7.15's order), adds the position correction after the solve, and a test proves the two
orders give equal states in a uniform field on the stack and on the revolute pendulum.

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| A body's free motion through a step | unchanged: forward Euler checked against the calculator; the World's integrators under gravitation (A5.6) | as at Tiers 0 to 7 |
| Bodies held by joints | symplectic Euler with the solve (above) | the calculator's closed form where one exists (the pendulum's period by the AGM, a block on a fixed slope, a rolling disc); the scene's laws otherwise. For a pendulum's small swings symplectic Euler's period is short by 1 − ω/ω_h, ω_h = (2/dt) asin(ω dt/2): 4.09 × 10⁻⁷ of the period at dt = 1 ms, L = 1 m, a proven closed form for the linear motion; for wide swings an estimate from a run at half the step (A5.6) |
| One fresh contact point, frictionless | Tier 7's proof | proven (A7.9, A7.10) |
| One fresh contact point with friction | the solve's map is linear on each of three pieces (stick, slide forward, slide back); Tier 7's argument holds on each | proven where the ranges decide the piece; estimated otherwise. The proof is written in the notes before the code (commit 12) |
| A contact that persists | matched by features to the step before, so it began before the step: no lag to declare. Tier 7 declared every step's contact a fresh impact found a step late (A7.10), and that lag swelled the stack's range to ±9.8 mm | the residual and the ranges carried through the solve's derivative (A8.8); whether the stack's range stays under 0.01 mm for 1000 steps is measured at commit 7 (risk 2) |
| Several points and joints | projected Gauss–Seidel with warm starting, ten passes or the scene's count | estimated: the solve's derivative replayed along its run, with the residuals added (A7.9 carried, A8.8); proven for a frictionless island by the Mathias–Pang bound, if the owner chooses it (question 5) |
| Stick or slip | decided on the range of the point's sliding speed at the start of the step | proven where decided; a point the ranges leave open is solved both ways and the wider result declared; the transition step's error proven at most (μ_s − μ_k) P_n (A8.2) |
| The split of friction between a box's two points | the solver's choice | the sums are fixed by the bodies' momentum; the split is labelled "one solution of many" (A8.12) |
| Position correction | projection, after the solve | the distance each body moved and the potential energy it changed, read with their ranges every step and summed in the ledger; the violation left after the passes, measured with its range |
| A joint's work | λ (J v) after the solve | bounded by \|λ\| \|r\| a step, read, agreeing with zero within it (A8.5) |
| The pendulum's period | the AGM | proven by the bracket |
| The small-angle period | T₀ widened by T₀ k²/(4(1 − k²)) | proven |
| The pull's variation over a swing | the pull at the pivot | the period's relative range widened by half the pull's relative variation over the swing, 1.6 × 10⁻⁷ a metre of height (A5.28) |

Honest limits: a stack's velocities after the solve carry estimated ranges, as Tier 7's do, unless the Mathias–Pang
bound is computed; with friction they stay estimated. A joint's violation is measured exactly each step; the motion it
would have had without the violation is the estimate.

## Engine additions

`engine/tier8_constraints/`, the `math` module alone, nothing from a later tier. Names avoid the words the
architecture test reserves for later tiers (Tier 9's `spring`, `oscillat…`, `damp…`, `wave`; Tier 10's `lagrang…`,
`hamilton…`): the multiplier is called `impulse` in code.

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `constraint.py` | `Constraint`, the base: `bodies`, `rows`, `prepare(dt)`, `warm_start()`, `solve_velocity()`, `violation()`, `accumulated`, `residual()`, `power()`. `solve(constraints, bodies, dt, iterations, warm_starting, correction)`, returning a `Solution` in the form of Tier 7's `Resolution` (velocities with declared ranges, the widening, the record of each island). `islands(bodies, constraints)`, Tier 7's grouping with joints joining bodies too | the stack with memory off and μ = 0 reproduces Tier 7's impulses (commit 4) |
| `contact.py` | `ContactConstraint(Constraint)`, built from a Tier 7 `Manifold`, the pair's restitution and its friction; `FeatureKey`; `persist(previous, current)`, carrying each point's accumulated normal and friction impulses to the point with the same features | the stack (commit 7) |
| `friction.py` | `Friction(static, kinetic)`; `checked_friction` (both surely at least 0, μ_k ≤ μ_s); `sliding_state(speed)`, "sticks", "slides" or "undecided" on the range of a point's sliding speed | the slope (commit 12) |
| `correction.py` | `project(constraints, passes)`, moving places along M⁻¹ Jᵀ and returning the distance each body moved; `bias(violation, fraction, dt)` for Baumgarte's "what if" | the stack's residual sinking, if warm starting leaves any (commit 9) |
| `joints.py` | `DistanceJoint(Constraint)`, `RevoluteJoint(Constraint)` with its 2 × 2 block by Cramer's rule with ranges, each with `force()` (its impulse over the step) and `power()`; `RopeJoint(Constraint)`, pulling only, optionally wound on a disc (question 7) | a disc held at 1 m from a pivot (commit 13); the revolute pendulum (commit 14); the yo-yo (commit 17) |
| `elliptic.py` | `arithmetic_geometric_mean(a, b)`, its proven bracket; `complete_elliptic_k(k)` | the tenth crossing at 5° (commit 15) |
| `pendulum.py` | `simple_period(length, g, amplitude)`, `physical_period(inertia_about_pin, mass, arm, g, amplitude)`, `small_angle_error(amplitude)` (the bounds k²/4 and k²/(4(1 − k²))) | the same |
| `driven.py` | `DrivenBody`, a class of its own beside Tier 7's static body (A7.8 keeps a static body still): it moves on a given path, its inverse mass and inertia zero, its velocity the path's derivative, which enters each row it touches as a known term of the closing speed; paths `Steady(velocity)` and `Turning(angular_velocity)` | the tablecloth and the merry-go-round (commit 16) |
| `bound.py` (question 5) | `complementarity_bound(rows, impulses)`: the Mathias–Pang bound with a proven lower bound on σ_min | a frictionless stack's ranges proven (commit 10, if chosen) |
| `assumptions.py` | A8.1 to A8.14 | commit 18 |

### Excluded, though tempting

- soft constraints, joints with stiffness and damping, Box2D v3's soft step, box2d-lite's `softness` (forbidden by the
  spec: Tier 9's springs);
- a weld joint: the spec's physics scope names "a fixed/weld joint", and no Tier 8 scenario needs one. Leaving it out
  is a departure from the spec's scope, said here as rule 8 asks; it waits for a scenario (a car's locked wheel is
  modelled by the brake's torque, below);
- joint motors and angle limits; 3D joints (forbidden);
- a direct solver for the complementarity problem (Lemke's method);
- static friction that grows with the time at rest (Coulomb's repose, Dieterich), kinetic friction that varies with
  speed (Stribeck, rate and state), tyre models (Pacejka), rolling resistance, anisotropic friction;
- paths the presets do not use (`Shake`, `Circle`, `Still` of the draft): each waits for its scene;
- continuous collision detection.

## Re-openings this tier forces

Each is its own commit, prefixed with the earlier tier's number and logged in that tier's notes under *Re-openings*
(CLAUDE.md, rule 5).

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| 7 | `narrow.ContactPoint`, `narrow._clipped` | each point carries `feature`: the reference body, its reference face's index, the incident edge's index and which end the clip kept (box2d-lite's `FeaturePair` holds four edge indices, `inEdge1`, `outEdge1`, `inEdge2`, `outEdge2`) | persistence matches a point to the same point a step later | `tier7: contact points carry the features that made them` |
| 7 | `solver.resolve`; A7.7, A7.11 | stays as the memoryless baseline, chosen by `scene.set_solver("tier 7")`; A7.7 and A7.11 hold for scenes that choose it | the spec refactors the contact onto the new base; keeping the old one keeps Tier 7's presets and their numbers | `tier7: the memoryless contact solver becomes Tier 8's baseline` |
| 7 | A7.5's statement | "a push along the normal" holds where the pair's coefficients are zero; with friction the impulse has a part along the tangent | friction | `tier7: a frictionless contact is the limit μ = 0 of Tier 8's` |
| 7 | A7.10, A7.16 | a contact matched by its features to the step before began before the step and declares no lag | the lag inflated the stack's range to ±9.8 mm | `tier7: a contact that persists declares no lag` |
| 7 | A7.11 | relaxed where a scene chooses a position correction: the body moves by no law of motion, the distance and the energy declared | the stack, the joints' drift | `tier7: a correction may move a body out of another, declared` |
| 7 (simulation) | A7.15, `Scene.begin_after_contact` | a body in a persistent contact, or on a joint, whose closed form the scene knows (a block sliding down or resting on a fixed slope, a disc rolling) keeps one calculator stretch across steps, the contact's forces in its acceleration | the slope and the race; a new stretch every step validates nothing | `tier7: a resting or sliding contact keeps the calculator's stretch` |
| 7 (simulation) | A7.17, A7.18, `contacts.withheld` | an island with friction keeps momentum and angular momentum among moving bodies; energy is withdrawn where friction can act | friction | `tier7: the laws contacts keep, with friction` |
| 7 (simulation) | `contacts.takes_part` | two bodies joined by a joint do not meet at contacts (box2d's `collideConnected` false) | the chain's links overlap at their joints; the ladder's discs | `tier7: bodies joined by a joint pass through each other` |
| 5 (simulation) | `LAWS`, `Scene.laws`, `readings.laws`; A5.16 | the laws checked become a registry each tier adds to (prerequisite P6) | heat, a pivot pushing from outside, the correction's energy | `tier5: the laws a scene checks become a registry` |
| 3 | A3.5, the energy account | the ledger gains "heat" (friction's work) and "position correction" | friction and projection | `tier3: the energy account books heat and corrections` |
| 0 (simulation) | `Phase`, `Spin`; A0.32 | a calculator's stretch becomes any closed form with `state(t)`; constant acceleration and constant torque are two kinds | the slope's block, the rolling disc, the pendulum's crossings | `tier0: a calculator's stretch is any closed form` |
| 6 | `shapes.Ring` | I = m r², with the outline of a disc | a hoop for the race (decision D9) | `tier6: a ring, for a race down a ramp` |
| 6 (simulation) | `Scene.set_torque_pair(first_id, second_id, name, torque)` | a torque on one body and its opposite on another | a brake between a wheel and its car | `tier6: a torque between two bodies, for a brake` |

## Older models kept as limits

- Tier 7's contact is the limit of Tier 8's solver with friction zero, warm starting off, no correction and ten
  passes. A test runs the three-box stack both ways for 200 steps and finds every impulse and every velocity equal,
  bit for bit: a requirement on the code, which must make the same operations in the same order. THREE_BOX_STACK
  keeps Tier 7's solver and its numbers; STACK_WITHOUT_MEMORY runs Tier 8's in that limit.
- A frictionless surface is the limit μ → 0. Each point's friction impulse is at most μ_s P_n, so a scene with
  coefficients μ departs from its frictionless twin by at most that per point per step: a proven bound. A speed skate
  on ice (D8.9) on a 30° slope loses 0.0046 × 9.82022 × cos 30° = 0.0391 m/s² of its 4.91011 m/s².
- One coefficient (box2d-lite's, Amontons's) is the case μ_s = μ_k.
- The small-angle pendulum. T₀ = 2π√(L/g) is the k → 0 limit of 4√(L/g) K(k), with k²/4 ≤ T/T₀ − 1 ≤
  k²/(4(1 − k²)). The small-angle calculator's period is widened by the upper bound; at 5° the widening is 4.77 × 10⁻⁴
  T₀, 0.96 ms a period. PENDULUM_SWINGS_WIDE at 90° shows the small-angle window and the AGM's side by side: the
  small-angle period misses the run's 2.36661 s by 18%, and the Laws table flags it "outside its domain" (A8.11).
- The rigid joint is itself the stiff limit of Tier 9's spring; that limit is declared at Tier 9.

## Assumptions to register

Ids continue Tier 7's registry pattern: engine and simulation share the tier's numbers (HANDOVER, section 7).

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A8.1 | A sliding point's friction is μ_k times its normal force, against the sliding; a sticking point's is at most μ_s times it; in a flat scene the cone is a wedge, clamped exactly | `contact.ContactConstraint.solve_velocity` | A7.5 (frictionless push) becomes its limit μ = 0 |
| A8.2 | A point sticks while its sliding speed's range holds zero, slides when the range excludes it; a point the ranges leave open is solved both ways and the wider result declared; the transition step's error, at most (μ_s − μ_k) P_n, is declared | `friction.sliding_state`, `contact.ContactConstraint.prepare` | |
| A8.3 | Friction coefficients are plain numbers, surely at least zero, with μ_k ≤ μ_s | `friction.checked_friction` | |
| A8.4 | A constraint is kept on velocities: after the solve J v equals its target, to the residual measured, by an impulse along Jᵀ | `constraint.solve` | |
| A8.5 | A fixed, ideal joint does no work: its impulse lies along Jᵀ; its power, λ times its residual, is read and agrees with zero within \|λ\| \|r\| | `joints.DistanceJoint.power`, `joints.RevoluteJoint.power` | |
| A8.6 | A constraint that persists starts each step's solve from its last accumulated impulse; contacts persist when their features match | `contact.persist`, `constraint.Constraint.warm_start` | A7.7 (no memory) for scenes with warm starting |
| A8.7 | A position correction moves places along M⁻¹ Jᵀ and leaves velocities alone (projection), or adds −β C/dt to the target (Baumgarte, a "what if"); the distance moved and the energy changed are declared | `correction.project`, `correction.bias` | A7.11 for scenes with a correction |
| A8.8 | A solve's residual per constraint is measured and declared in the velocities (A7.9 carried); a persistent contact declares no lag | `constraint.solve`, `contact.ContactConstraint` | A7.10, A7.16 for persistent contacts |
| A8.9 | A driven body follows its path; no impulse changes it; it acts from outside the system | `driven.DrivenBody` | spec A7 (closed system), flagged in the Laws table |
| A8.10 | A constraint's force is its accumulated impulse over the step: the normal force, the friction force, the tension | `constraint.Constraint.force` | |
| A8.11 | A pendulum's period is 4√(L/g) K(sin(θ₀/2)), K by the arithmetic-geometric mean, its range proven by the bracket; the small-angle period is its limit within k²/4 to k²/(4(1 − k²)) | `elliptic.arithmetic_geometric_mean`, `pendulum.small_angle_error` | |
| A8.12 | Where the rigid model leaves contact forces open (two points of one box), the solver's split is one solution of many; only the sums are reported as determined | `contact.ContactConstraint`, `readings.friction` | |
| A8.13 | A rope pulls and cannot push; a wound rope's free length changes by the axle's radius times its turning (question 7) | `joints.RopeJoint` | |
| A8.14 | The revolute block's determinant is at least (1/m_a + 1/m_b)², so its inverse always exists for a moving pair | `joints.RevoluteJoint.prepare` | |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A8.15 | Joints are named, added and removed at any moment; each change starts a new stretch for the laws | `Scene.add_distance_joint`, `Scene.add_revolute_joint`, `Scene.add_rope`, `Scene.remove_joint` | A5.16 |
| A8.16 | Each body has a surface; each pair of surfaces has a static and a kinetic coefficient from the scene's table, each "measured" (a dataset's figure, with its source and σ) or "chosen"; a pair with no row is frictionless and flagged (question 6) | `Scene.set_surface`, `Scene.set_friction`, `simulation.surfaces.Surfaces.pair` | |
| A8.17 | Friction's work is heat: the ledger books it, and energy is withdrawn where friction can act | `simulation.contacts.withheld`, `readings.energy_ledger` | A3.5, A7.18 |
| A8.18 | A fixed pivot, a static body or a driven body pushes from outside: momentum is withdrawn; energy is promised where every joint is fixed and ideal, no friction acts, no body is driven and no correction moves a body | `Scene.laws` | A7.18 |
| A8.19 | A body in a persistent contact or on a joint keeps its calculator's stretch where the scene knows its closed form | `Scene.begin_after_contact`, `simulation.stretches` | A7.15 |
| A8.20 | The constraints are solved after each step at the new places, Tier 7's order, which equals box2d's order in a uniform field | `simulation.contacts.resolve` | |

## The Scene, the sandbox's controls and views

Every choice is a Scene call and a sandbox control (the owner's directive). Calls a scene must make before a run are labelled in the sandbox; the rest work at any moment.

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `set_surface(object_id, surface)` | Inspector, Surface: a list of the surfaces in the scene's table | A8.16 |
| `set_friction(surface_a, surface_b, static, kinetic)`, `friction_of(surface_a, surface_b)`, `friction_table()`; `static` and `kinetic` each a quantity (chosen) or a `Measurement` from `simulation.datasets.friction` (measured, its range ±3σ, A0.40) | Surfaces panel: the pair table, each cell editable, each row marked "measured" with its source on hover, or "chosen"; a "Measured…" menu listing the dataset's pairs | A8.3, A8.16 |
| `add_distance_joint(name, first_id, anchor_first, second_id=None, anchor_second=None, length=None)`; no second body ties the first to a fixed point at `anchor_second` | Joint tool: click a body, then another body or empty space (a fixed point); the anchors where clicked, draggable | A8.15 |
| `add_revolute_joint(name, first_id, pivot, second_id=None)` | the same tool with Revolute chosen; no second body pins to the world | A8.15 |
| `add_rope(name, first_id, anchor_first, second_id=None, anchor_second=None, length=None, wound_on=None)` (question 7) | the same tool with Rope chosen | A8.13, A8.15 |
| `remove_joint(name)`, `joints()`, `joint(name)` | Joints panel: each joint's kind, bodies, length, violation, force, power and its bound; a remove button | A8.5, A8.10 |
| `set_solver(kind)`, "tier 7" or "tier 8"; `set_warm_starting(on)` (the name Tier 7's test already calls); `set_iterations(count)`; `set_error_frame(kind)`, "lohner" or "axes"; `set_position_correction(kind, fraction=None)`, kinds "none", "projection", "baumgarte" | Solver panel, with the residual per pass of the selected island graphed; the error frame's drop-down beside the solver's | A7.7, A8.6, A8.7, A8.22 |
| `add_driven_body(name, x, shape, path, orientation=None)`, `set_path(object_id, path)`, paths `Steady(velocity)` and `Turning(angular_velocity)` | Objects panel: "Add a driven body", its path's kind and numbers | A8.9 |
| `set_torque_pair(first_id, second_id, name, torque)` | Inspector, Torques: "between this body and …" | re-opening of Tier 6's simulation |
| `watch_slip(first_id, second_id)`: the step where a pair's contact begins to slide; `watch_parting(first_id, second_id)`: the step where a contact's normal force reaches zero and the pair parts | Watches menu | A8.2 |

### Readings

`readings.constraints(scene)`: each joint and contact, its force, violation, residual, power and the
power's bound. `readings.friction(scene)`: each point sticking, sliding or undecided, its normal force, its friction
force and the ceiling μ_s N, the cone's half-angle, each pair's total and its split marked "one solution of many"
(A8.12). `readings.solver(scene)`: each island's residual after each pass, with warm starting and without.
`readings.energy_ledger(scene)` gains "heat" and "position correction". `readings.symmetries(scene)`: time reversal
broken where friction acts.

### Views

Arrows for the normal force, the friction force and each joint's force, each toggled (View menu). The
friction wedge at each contact point, half-angle atan μ_s about the normal. Each contact point coloured by its state:
sticking green, sliding orange, undecided grey. A joint's violation drawn as a red gap between its anchors. Graphs:
the residual per pass; the heat against time; the ladder's wall force against time, falling to zero. Dark text on
white, as every view.

## Presets

Each preset is built by the Scene's public calls alone; every number below is computed from the formulas in this plan
with g = 9.82022 m/s², and each explainer quotes the run's own.

### The spec's acceptance scenarios

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| STACK_OF_THREE | Tier 7's stack (three 1 kg boxes 0.4 m by 0.2 m, e = 0, dt = 1 ms), warm starting on, projection on | the top box within 0.01 mm of 0.5 m for 1 s, its range under 0.01 mm (the test's demand); from the second step the corners carry 0.0147303, 0.0098202 and 0.0049101 N s each, read in the Solver panel |
| STACK_WITHOUT_MEMORY | the same in Tier 8's solver with friction zero, warm starting off and no correction | Tier 7's numbers, bit for bit: 0.506 mm and 1.207 mrad at 0.2 s, the step refused at 0.232 s |
| BLOCK_HOLDS_ON_A_SLOPE | a 1 kg mild steel block on a mild steel slope at 30° (D8.8) | stays: tan 30° = 0.57735 < 0.74; static friction reads 4.91011 N, 78.0% of its ceiling 6.29338 N; the wedge's half-angle 36.501° holds the weight's direction |
| BLOCK_SLIDES_DOWN_A_SLOPE | the same at 40° | slides at 2.02436 m/s², validated against the calculator's stretch along the slope; the heat after 1 m is 0.57 × 7.52273 N × 1 m = 4.28796 J |
| REVOLUTE_PENDULUM | a 1 kg dumbbell 1 m long pinned at one lump, released at 5° | the period 2.0059769 s by the AGM, ten crossings validated; the small-angle 2.0050222 s agrees within its declared error, 0.96 ms a period |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| ICE_THEN_SANDPAPER | A steel runner on a 20° ramp, 2 m of ice (D8.9, 0.0046, one coefficient) then sandpaper (0.9 and 0.7, chosen: no source found): 3.64212 m/s at 1.09826 s, then braking at 3.10088 m/s² to rest 2.13892 m on, where it stays, tan 20° = 0.36397 < 0.9. |
| YO_YO | Maxwell's wheel: a disc of radius 0.05 m on a string wound round its 0.005 m axle falls at g/(1 + R²/(2 r²)) = 0.19255 m/s²; its string carries 98.04% of its weight and its spin takes 50/51 of the energy (question 7). |
| LADDER_LEAVES_THE_WALL | Two 0.05 m discs on a 3 m distance joint, wall and floor frictionless, released at 60°: the top leaves the wall at 1.73205 m, two thirds of 2.59808 m, the joint at 35.264° to the floor, where the graphed wall force reaches zero (`watch_parting`). |
| LADDER_STANDS | The same ladder with the floor's μ_s at 0.30 (chosen) stands, needing 0.28868; at 0.25 it slides. |
| TABLECLOTH_TRICK | A driven cloth pulled at 3 m/s from under a 0.5 kg plate (cloth and table 0.3, chosen) moves the plate 1.473 cm in the 0.1 s the cloth is under it, then 1.473 cm more on the table: 2.946 cm. Pulled at 0.2 m/s, the plate catches up with the cloth in 0.0679 s and rides off the table on it. |
| LOCKED_WHEELS_AGAINST_ABS | Two cars at 30 m/s with wheels on revolute joints and brakes as torque pairs. Locked, the tyres slide at μ_k; with an ideal ABS (a torque held just below the sticking limit) they roll at μ_s. With 0.7 and 0.9 (chosen: no tyre data traced), 65.46 m against 50.92 m; set beside NHTSA's measured stops (D8.11, to read), and its gravel, where ABS stopped 27.2% longer, which Coulomb's law cannot give. |
| EGYPTIAN_SLEDGE | A loaded sledge drawn on dry sand and on damp sand with Fall's coefficients (D8.10, to read): the pull halves. The lesson sets it beside the Djehutihotep tomb painting of a colossus on a sledge with water poured before it (date and place to verify). |
| BRAKING_CAR_STAYS_STOPPED | Tier 0's car, now a sliding box with μ_k = 6/g = 0.61098 (chosen to give Tier 0's 6 m/s²): it stops at 5 s after 75 m, and static friction holds it there, where Tier 0's car reversed. |
| AMONTONS_BRICK | A 2 kg steel brick (D8.8) pushed by a force raised 0.5 N a second: it starts to slide past 14.534 N on its face and on its edge at the same step; a second brick on top doubles it to 29.068 N. Amontons's two laws, area and load. |
| EULERS_INCLINE | Euler's experiment (D8.3): a block runs 1 m down the 40° steel slope in 0.99397 s, and μ_k = tan θ − 2s/(g t² cos θ) recovers 0.57 from the run's own time. |
| FIVE_FRICTIONS | box2d-lite's Demo 3 rebuilt: ramps at 0.25 rad (tan = 0.25534); boxes of 0.75, 0.5, 0.35, 0.1 and 0 against ramps of 0.2 under box2d-lite's geometric mean give 0.38730, 0.31623, 0.26458, 0.14142 and 0: three hold, the third with 3.6% to spare, and two slide. A check of Tier 8 against the reference code. |
| RACE_DOWN_A_RAMP | A hoop (`Ring`), a disc and a steel runner on ice (D8.9), 2 m down 30°: the runner arrives at 0.90619 s, the disc at 1.10543 s, the hoop at 1.27644 s; the spin takes its share. With the ramp's μ_s below 0.28868 the hoop skids. |
| LEANING_TOWER_OF_BLOCKS | Four 0.4 m blocks at 99% of the harmonic offsets ½, ¼, ⅙, ⅛ overhang the table by 0.4125 m, more than a block: the top block lies wholly beyond the edge. Dragged 3 mm farther, past its 2 mm margin, it topples. |
| NEWTONS_CRADLE | Five balls on ropes, e = 1: with 1 mm gaps, one in, one out; touching, the sequential solver's order decides what comes out, shown side by side with the gapped cradle. |
| CHAIN_FALLS_FASTER_THAN_G | A chain of 40 links on revolute joints, both ends held at one height, one end let go: the free end accelerates faster than g (D8.14, unverified), a rigid chain keeping its energy. |
| MERRY_GO_ROUND_PENDULUM | Seen from above, no gravity: a ball on a 0.5 m distance joint tied to the rim of a driven disc of radius 2 m turning at 1 rad/s swings about the outward line with the period 3.14309 s at 5°, π s in the small-swing limit: gravity made by turning. |
| PENDULUM_SWINGS_WIDE | The revolute pendulum at 90°: 2.36661 s by the AGM; the small-angle calculator misses by 18% and is flagged outside its domain. |
| BAUMGARTE_THROWS_A_BOX | A "what if": a 1 kg box pushed 5 cm into a floor by hand. Baumgarte's correction at β = 0.2 throws it up at 10 m/s, 5.09 m high, 50 J from nothing; projection lifts it out at rest and books 0.49101 J of correction in the ledger. |
| JOINT_THAT_PUMPS_ENERGY | A "what if": Baumgarte's correction at β = 1 on the revolute pendulum; the energy it adds or takes per swing is read from the run, and the Laws table names A8.5. |
| PYRAMID_OF_TEN | Ten boxes in a pyramid of four rows (box2d-lite's Demo 5 in small): with warm starting it stands; without it, its drift is measured. |
| OAK_ON_OAK | Once D8.5 and D8.7 are traced: the same oak block on a 30° oak slope under Coulomb's coefficient and under Morin's, holding under one and sliding under the other: the sources' disagreement shown. |
| PAINLEVES_ROD | Stretch (question 4): a rod sliding on a floor with μ = 1.5 > 4/3 at a steep angle: no consistent motion exists, and the solver answers with an impulse where nothing collided. |

## The lesson

### The story

Three boxes stacked on a floor sink half a millimetre and tilt in a fifth of a second, and the run
refuses at 0.232 s. A steel block on a 30° steel slope slides away at 4.91 m/s². Tier 0's car, braked to a stop,
drives backwards. The question: how does a floor know how hard to push, and what holds a block on a slope?

### Why it must be so

- The constraint force has no formula: it is whatever keeps the constraint, along its gradient (Lagrange).
- An ideal constraint does no work: J v = 0, so (J v) λ = 0 (d'Alembert). The exceptions are moving constraints,
  impacts and friction, each a preset.
- Nature deviates from free motion as little as the constraints allow (Gauss), and sequential impulses solve that
  smallest deviation one constraint at a time. Memory makes them converge on a stack, since each step's answer is the
  last step's.
- Friction is proportional to the load and blind to the area because the true area of contact is N/p (Bowden and
  Tabor); static exceeds kinetic because junctions at rest grow (Coulomb's repose).
- The angle of slip is the friction cone's half-angle (Euler), and kinetic friction is the force in the cone that
  dissipates most (Moreau).

### What if

Friction off: the ladder slides, the disc skids beside the box, the car cannot stop. Friction along the
sliding: refused (A8.3), since the heat would be negative. A correction that becomes velocity: the box thrown 5 m
(BAUMGARTE_THROWS_A_BOX). Memory off: Tier 7's stack, again. A rod the rigid model cannot move (PAINLEVES_ROD).

### The numbers

2.02436 m/s² on the 40° slope; static friction at 78.0% of its ceiling on the 30° slope; 2.0059769 s
and 2.36661 s for the pendulum; the ladder's 1.73205 m; the race's 0.90619, 1.10543 and 1.27644 s; the stack's drift
with and without memory.

### The data

Amontons's third, greased; Coulomb's woods gaining grip over days of rest; Morin's oak and the
handbook's steel; a skate on ice at 0.0046; wet sand halving a sledge's pull; ABS against locked wheels, shorter on
asphalt and longer on gravel. Each beside the model's prediction, and each place the model ends named (A8.1's limits).

### Guide page

`docs/guide/pages/tier8_constraints.html`, "The impulse that keeps a joint, and the friction that
holds a block": the row and the effective mass worked for the revolute pendulum; the 2 × 2 block and its determinant
bound; the friction wedge and the angle of slip drawn on the steel slope; the six accumulated impulses of the stack
converging pass by pass, from zero and from the step before (a figure from runs); the AGM's two sequences closing on
K at 90°, as a table; projection beside Baumgarte, the thrown box; the ladder's wall force falling to zero.

### Notes and walkthrough

`docs/tier_notes/tier8.md` in the structure of STYLE.md (the story, then each law's why,
what if and numbers, then the reference material); `docs/walkthrough/tier8.md`, preset by preset, every number worked
by hand beside the sandbox's.

### Literature

† marks what was checked while this plan was written; the rest is checked when the notes are written.

- MIT 8.01 Fall 1999 (W. Lewin): Lecture 8, "Frictional Forces", recorded 24 September 1999 †; Lecture 10, springs and
  pendulums; Lecture 24, rolling motion; Lecture 25, static equilibrium and stability (the overview's confirmations).
- E. Catto, "Fast and Simple Physics using Sequential Impulses", GDC 2006
  (box2d.org/files/ErinCatto_SequentialImpulses_GDC2006.pdf †): accumulated impulses, warm starting, friction,
  joints. "Modeling and Solving Constraints", GDC 2009 (title to
  verify). "Soft Constraints", GDC 2011 †, for Tier 9's contrast. "Understanding Constraints", GDC 2014
  (box2d.org/files/ErinCatto_UnderstandingConstraints_GDC2014.pdf †). "Iterative Dynamics with Temporal Coherence"
  (2005).
- box2d-lite, read whole †: `src/Arbiter.cpp`: `Arbiter::Arbiter` (the geometric mean, line 31), `Arbiter::Update`
  (features matched and impulses carried, lines 34–80), `Arbiter::PreStep` (effective masses, β = 0.2, slop 0.01 m,
  the warm start applied, lines 83–123), `Arbiter::ApplyImpulse` (the normal clamp and the friction clamp at μ P_n,
  lines 125–197); `src/Joint.cpp` (the 2 × 2 block, biasFactor 0.2, softness 0); `src/World.cpp` (`World::Step`'s
  order); `samples/main.cpp` (ten iterations at 1/60 s; Demos 3, 4, 5 and 9).
- R. Gaul, ImpulseEngine and its blog series (friction), github.com/RandyGaul/ImpulseEngine.
- The history: Amontons (1699, printed 1702); L. Euler, E143 (1750) †; C. A. Coulomb (1781, printed 1785) †; S. Vince,
  Phil. Trans. 75, 165 (1785) †; A. Morin (1833, 1835) †; F. P. Bowden and D. Tabor, *The Friction and Lubrication of
  Solids* (Oxford, 1950); D. Dowson, *History of Tribology* (Longman, 1979) †; D. Dowson, "Men of Tribology:
  C. A. Coulomb and A.-J. Morin", J. Lubr. Technol. 100(2), 148 (1978), doi 10.1115/1.3453126 †; E. Popova and V. L.
  Popov, "The research works of Coulomb and Amontons and generalized laws of friction", Friction 3, 183 (2015), doi
  10.1007/s40544-015-0074-6 †; I. M. Hutchings, Wear (2016) † and Proc. IMechE Part J (2021) †.
- Mechanics: J. le R. d'Alembert, *Traité de dynamique* (1743); J.-L. Lagrange, *Mécanique analytique* (1788); C. F.
  Gauss, "Über ein neues allgemeines Grundgesetz der Mechanik", J. reine angew. Math. 4, 232 (1829); J. J. Moreau
  (1988); P. Painlevé, *Leçons sur le frottement* (1895); D. E. Stewart, SIAM Review 42, 3 (2000); C. Génot and
  B. Brogliato (1999); J. Baumgarte (1972); E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*,
  2nd ed. (2006), ch. VII (SHAKE and RATTLE).
- Numerical analysis: C. W. Cryer (1971); R. Mathias and J.-S. Pang (1990); J. M. Borwein and P. B. Borwein, *Pi and
  the AGM* (1987), ch. 1.
- Scenes: M. Paterson and U. Zwick, "Overhang", Amer. Math. Monthly 116, 19 (2009); M. G. Calkin and R. H. March
  (1989); J. H. Dieterich (1972); A. Ruina (1983); the register D8.1 to D8.15.

## Commits, in order

Each commit starts from a failing test, written before the code, and carries CLAUDE.md's message. Roles as in the
overview: the engine (E), the simulation (S), the sandbox (V), the presets (P), the notes, walkthrough and guide (D),
and here a data role (R). A re-opening of an earlier tier is its own commit, before the commit that needs it.

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | P1 | `tier7: a block on a frictionless slope, Tier 8's second trigger` | BLOCK_ON_A_FRICTIONLESS_SLOPE measured; `tests/test_tier7_block_on_a_slope.py`, a strict expected failure |
| 2 | R | `tier8: the friction dataset, each figure traced to its source` | `simulation/datasets/friction.py`; a test that every figure has a `Source` with its table or page. D8.2, D8.5, D8.7, D8.13 and D8.14 are traced first (question 8); what cannot be traced stays out and is said in the notes |
| 3 | E | `tier7: contact points carry the features that made them` | a resting box's two points carry equal features on consecutive steps |
| 4 | E | `tier8: a constraint with an accumulated impulse, and the contact as one` | Tier 8's solver with memory off, μ = 0 and no correction gives Tier 7's impulses and velocities, bit for bit, on the stack's first 200 steps |
| 5 | E | `tier7: the memoryless contact solver becomes Tier 8's baseline` | the notes and A7.7, A7.11's wording |
| 6 | E | `tier7: a contact that persists declares no lag` | a persistent contact's declared widening holds no lag term |
| 7 | E | `tier8: warm starting and contact persistence` | `tests/test_tier7_stacking.py` passes; its expected-failure marker is removed in this commit. The range's growth over 1000 steps is measured here (risk 2) |
| 8 | E | `tier7: a correction may move a body out of another, declared` | A7.11's wording |
| 9 | E | `tier8: projection corrects drift, the distance and the energy declared` | a box placed 1 mm into a floor is lifted out at rest, the distance read as 1 mm and m g δ booked |
| 10 | E | `tier8: a proven bound on a frictionless island's solve` (question 5) | the stack's velocities carry a range proven by the Mathias–Pang bound |
| 11 | E | `tier7: a frictionless contact is the limit μ = 0 of Tier 8's` | A7.5's wording |
| 12 | E | `tier8: Coulomb friction, sticking decided on ranges` | the slope's trigger passes (marker removed); a 40° slide at 2.02436 m/s². The proof for one fresh point with friction is written in the notes before the code |
| 13 | E | `tier8: the distance joint` | a disc swung on a 1 m joint to a fixed point keeps its length within the declared violation, its power within \|λ\| \|r\| |
| 14 | E | `tier8: the revolute joint` | a dumbbell pinned at a lump keeps its pin; the determinant bound A8.14 |
| 15 | E | `tier8: the pendulum's period by the arithmetic-geometric mean` | the tenth crossing at 5°: T₀ alone misses it by 9.5 ms |
| 16 | E | `tier8: driven bodies` | a plate on a cloth driven at a steady speed moves ½ μ g τ² while the cloth is under it |
| 17 | E | `tier8: a rope that pulls and cannot push, wound on an axle` (question 7) | the yo-yo falls at 0.19255 m/s² |
| 18 | E | `tier8: the engine's assumptions A8.1 to A8.14` | `tests/test_tier8_assumptions.py`, in the form of `tests/test_tier5_assumptions.py`, finds each enforcer citing its id |
| 19 | S | `tier5: the laws a scene checks become a registry` (P6, if not yet done) | a law added by a later tier appears in the Laws table |
| 20 | S | `tier3: the energy account books heat and corrections` | the 40° slide's heat, 4.28796 J after 1 m |
| 21 | S | `tier0: a calculator's stretch is any closed form` | the slope's block validated against one stretch for its whole slide |
| 22 | S | `tier7: a resting or sliding contact keeps the calculator's stretch` | the same, from the contact's side |
| 23 | S | `tier7: the laws contacts keep, with friction` | an island with friction keeps momentum; energy withdrawn |
| 24 | S | `tier7: bodies joined by a joint pass through each other` | two jointed boxes overlapping at their joint make no contact |
| 25 | S | `tier6: a torque between two bodies, for a brake` | a wheel and a car body braked against each other keep their angular momentum |
| 26 | S | `tier6: a ring, for a race down a ramp` (D9) | a ring's inertia m r² and a disc's outline |
| 27 | S | `tier8: surfaces, joints, the solver and driven bodies in the Scene` | each call of the Scene table, with A8.15 to A8.20 and the readings |
| 28 | V | `tier8: the sandbox's joint tool, the Surfaces, Joints and Solver panels, and the forces drawn` | `tools/screenshot.py sandbox` on each acceptance preset |
| 29 | P | `tier8: the spec's presets` | the five, each explainer's numbers read from runs (`tools/run_preset.py`) |
| 30 | P | `tier8: …`, two or three inventive presets a commit | each with its explainer |
| 31 | D | `tier8: the notes`, `tier8: the walkthrough`, `tier8: a guide to the impulse that keeps a joint`, the README's status and the window's title | `tests/test_tier8_notes.py`; `tools/style.py scan` |
| 32 | E | `tier8: a joint cannot bounce` | Tier 9's trigger, a strict expected failure |

## Risks

1. Run time. A Quantity addition costs 1.13 µs and a multiplication 2.03 µs (overview, P10). Tier 7's estimated
   ranges replay the solve once per velocity of the island. The chain of 40 links has 120 velocities and 80 rows;
   ten passes replayed 120 times is about 10⁵ row updates a step; at some twenty Quantity operations a row, about
   3 s a step, near an hour for a simulated second at dt = 1 ms. Mitigation: profile first; replay the derivative in
   plain floats with one bound on its rounding, as D11 does for 11c's grid; decision D18.
2. The stack's range. Without the lag, the stack's range comes from the residuals and the derivative. Whether it
   stays under 0.01 mm for 1000 steps is unknown until commit 7 runs it. If it does not, question 2.
3. Unverified data. This environment blocked fetches of the primary sources. Until D8.2, D8.5, D8.7, D8.13 and
   D8.14 are traced, the presets that would use them run on chosen coefficients, labelled so.
4. Friction's convergence. No proof covers projected Gauss–Seidel with friction. The residual readings show it
   per pass; a preset whose residual stays large is flagged in the Laws table, and its explainer gives the same flag.
5. Stick or slip near the edge. A point at its friction ceiling may be undecided step after step, and solving
   both ways doubles the island's cost. Measured on the steel slope tilted to 36°, half a degree below its angle of
   slip.
6. Features of discs. A disc's contact has no corner: its feature is the face or corner of the polygon it meets,
   or the pair alone for two discs (one point).
7. Painlevé's rod is hard to reproduce cleanly (question 4).
8. Newton's cradle depends on the order of the points: the preset shows that dependence; the explainer must name
   it as the solver's and leave the physics open.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | The run-time budget per preset (D18) | under 2 minutes by `tools/run_preset.py`, the overview's assumption; the chain shortened to 20 links if needed |
| Q2 | The stack's threshold: the existing test asks 0.01 mm over 1 s with a range under 0.01 mm | keep it; if the range cannot meet it, keep the nominal 0.01 mm and declare the range's growth, measured |
| Q3 | Position correction: projection, split impulses or Baumgarte (D6, its wording corrected) | projection; Baumgarte as the "what if" |
| Q4 | Painlevé's rod | a stretch, after the other presets |
| Q5 | The Mathias–Pang bound for frictionless islands, replacing an estimate by a proof | yes, one commit (10), for islands of up to twelve rows |
| Q6 | A pair with no row in the table | frictionless and flagged; box2d-lite's geometric mean available as a labelled convention (FIVE_FRICTIONS uses it) |
| Q7 | A rope joint, pulling only, optionally wound on an axle | yes: the yo-yo and Newton's cradle need it |
| Q8 | The data no fetch reached: who traces D8.2, D8.5, D8.7, D8.13, D8.14, and where an angle of slip with its uncertainty comes from | an agent with access to Gallica and archive.org for Coulomb's and Morin's memoirs; for the angle of slip, the owner's own measurement (a steel block on a steel plate tilted slowly, twenty trials, a phone's inclinometer, the protocol written down as its source), or Lewin's on-camera reading |
| Q9 | A coefficient whose source prints no uncertainty: `quoted()` gives half a unit of its last digit, far below the scatter D8.12 shows | keep `quoted()` for the dataset, and let the lesson say the comparison is optimistic; a sourced scatter replaces it where one exists |
| Q10 | The triggers call Tier 8's names and fail with `AttributeError`, the pattern Tier 7's stacking test set; CLAUDE.md, rule 4 asks for the current tier's vocabulary | keep the pattern, with each docstring logging the physical failure measured in Tier 7's vocabulary |
| Q11 | The AGM at Tier 8, as the calculator's mathematics for the pendulum | yes: the tenth crossing at 5° fails without it |
| Q12 | Two coefficients (Coulomb's) or one (box2d-lite's) | two; one is the case μ_s = μ_k |
| Q13 | ABS as an ideal constant torque below the sticking limit, or a controller that reads the wheel each step | the ideal torque, labelled; a controller is a later scene's |
| Q14 | The weld joint the spec names, left out until a scenario needs it | accept, logged as a departure from the spec's scope |

## The trigger to leave

`tests/test_tier8_hung_from_a_spring.py::test_a_block_pulled_down_and_released_bounces_with_a_period_of_0_628_s`. A
1 kg block hangs from a ceiling by a distance joint standing where a spring of 100 N/m would hang. Pulled down 5 cm and
released, a spring would bounce it with the period 2π√(m/k) = 0.62832 s. A joint is rigid, so the test's assertion
that the block's height changes by more than 4 cm within the first 0.32 s fails; and soft constraints are forbidden at
Tier 8 (spec). The spec's own Tier 8 trigger, a pendulum whose period the engine can measure but cannot derive from a
principle, moves to Tier 10's motivation (decision D3); the AGM gives the single pendulum's period from energy, and
the double pendulum stays without a derivation until Tier 10.
