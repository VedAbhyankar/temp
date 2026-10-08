# Tier 4: momentum, impulse, and two point masses colliding

A 0.17 kg billiard ball rolls at 2 m/s into an identical ball at rest. At the end of Tier 3 the two balls pass through each other: nothing in the engine knows that two bodies cannot be in one place, and Tier 2's forces cannot say what happens in the instant they meet. Tier 4 answers with a quantity that two colliding bodies share and keep, momentum, and with the closed form that follows from keeping it. The cue ball stops dead and the object ball leaves at 2 m/s.

The tier has the project's three cornerstones. The mathematics is the newton second, the line of centres along which two points can push on each other, and the algebra of an elastic and of a sticking collision, each formula worked in the engine's interval arithmetic (`engine/tier4_momentum/units.py`, `collisions.py`). The physics is momentum, impulse and the conservation of momentum in an isolated system (`engine/tier4_momentum/momentum.py`). The simulation gives bodies with a mass a radius, collides them after each step when they touch while closing, logs every collision with what it kept, and reads each body's momentum and the system's (`simulation/scene.py`, `simulation/readings.py`, the sandbox's Collisions tab).

## Scope

**In.** A body's momentum, p = m v, a vector in kg m/s. The impulse of a constant force acting for a time, J = F Δt, which is the momentum it adds. The conservation of momentum in an isolated system. Two bodies with a radius that touch while closing collide in an instant: elastically, keeping momentum and kinetic energy, or sticking, keeping momentum and losing kinetic energy. Collisions in one, two and three axes, and one after another.

**Forbidden at this tier** (spec, Tier 4). Rotation, angular momentum and torque: a collision changes only linear velocities. A body's shape: the radius is a placeholder that says only whether two bodies touch. Friction at the contact.

**Trigger to leave.** Two discs colliding off centre with the cloth gripping at the contact: the struck ball spins, and momentum alone cannot say how fast (`tests/test_tier4_spinning_disc.py`, see *The trigger to leave*).

## The mathematics

### Momentum and the newton second

A body's momentum is its mass times its velocity, p = m v (A4.1). It is a vector with the velocity's direction, and its unit is the kilogram metre per second, which is also the newton second: a newton is a kg m/s², so N s = kg m/s (`NEWTON_SECOND`). A 20 kg cart at 3 m/s carries (60, 0) kg m/s. The total momentum of several bodies is the vector sum of theirs.

### Impulse

A force F acting for a time Δt gives an impulse J = F Δt (A4.2). Newton's second law, F = m a = m Δv/Δt for a constant force, says that the impulse is the change of momentum: J = m Δv = Δp. A sled of 20 kg pushed with 200 N for 2 s receives 400 N s and goes on at 20 m/s ([An impulse moves a sled](preset:SLED_PUSH)). A puck struck sideways with 340 N for 5 ms receives 1.7 N s sideways and changes direction by 45°, its forward motion untouched ([A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS)).

### When two bodies collide

Two bodies with radii r₁ and r₂ **touch** when the distance between their centres is no more than r₁ + r₂ (A4.4). The engine compares squares, |x₁ − x₂|² ≤ (r₁ + r₂)², and needs no square root. They are **closing** when the distance between them is shrinking: (v₁ − v₂) · (x₁ − x₂) < 0 (A4.5). Bodies that touch while parting do not collide, so two gliders pushed apart from touching leave freely ([Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART)).

Two points can push on each other only along the line through them. So a collision changes each velocity only along the unit vector n = (x₂ − x₁)/|x₂ − x₁|, and the components across it are untouched (A4.5).

### The elastic collision

In an elastic collision both the momentum and the kinetic energy are kept (A4.6). Along n the collision is one-dimensional. Write u₁ and u₂ for the two velocities' components along n. Keeping m₁u₁ + m₂u₂ and ½m₁u₁² + ½m₂u₂² gives two equations in the two components after the collision. Besides the trivial solution, nothing happening, they have one other:

u₁' = ((m₁ − m₂)u₁ + 2m₂u₂)/(m₁ + m₂),  u₂' = ((m₂ − m₁)u₂ + 2m₁u₁)/(m₁ + m₂).

The engine writes it as one vector formula, v₁' = v₁ − (2m₂/(m₁ + m₂)) ((v₁ − v₂) · d / d · d) d with d = x₁ − x₂, and its mirror for the second body, so that no square root and no unit vector enter (`collisions.elastic`). Three cases follow:

- **Equal masses exchange their velocity components along the line.** Head on, the striker stops and the struck body takes its velocity ([The stop shot](preset:STOP_SHOT), [Equal gliders exchange velocities](preset:GLIDERS_EXCHANGE), [Momentum handed down a row](preset:ROW_OF_BALLS)).
- **A heavy striker goes on; a light one comes back.** A 6 kg ball at 5 m/s leaves a 1.5 kg pin at 8 m/s and goes on at 3 m/s ([A bowling ball and a pin](preset:BOWLING)). A 0.06 kg tennis ball at 10 m/s comes back from a 0.54 kg basketball at 8 m/s ([A tennis ball bounces off a basketball](preset:TENNIS_AND_BASKETBALL)).
- **Equal masses meeting off centre, one at rest, leave at right angles.** With p₁ = p₁' + p₂' and |p₁|² = |p₁'|² + |p₂'|² for equal masses, the cross term 2 p₁' · p₂' must vanish ([A cut shot](preset:CUT_SHOT), and in three axes [A collision in space](preset:COLLISION_IN_SPACE)). With unequal masses the angle is less than a right angle when the striker is heavier ([Glancing pucks of unequal mass](preset:GLANCING_PUCKS)).

### The sticking collision

Bodies that stick share one velocity, which momentum fixes: v' = (m₁v₁ + m₂v₂)/(m₁ + m₂) (A4.7). The kinetic energy lost is ½ μ |v₁ − v₂|², with μ = m₁m₂/(m₁ + m₂), the reduced mass: it depends only on the speed of closing. 2 kg at 3 m/s sticking to 1 kg at rest go on at 2 m/s, and 9 J of kinetic energy becomes 6 J ([Gliders that stick](preset:GLIDERS_STICK)). A runner and a tackler with equal and opposite momenta stop dead, all 1050 J lost ([A head-on tackle](preset:TACKLE)). Momentum is a vector, so a crash at a crossroads slides off at the angle the two momenta set ([A crash at a crossroads](preset:CROSSROADS)).

Every formula is the engine's arithmetic on quantities with ranges, so every velocity after a collision carries its range, and every check of what was kept is an agreement of ranges.

## The physics

**Momentum is conserved in an isolated system.** Every force between two bodies comes as an equal and opposite pair (Tier 2's third law), so it changes their two momenta by equal and opposite amounts in every instant, and their sum not at all (A4.3). A collision is such a pair of forces, brief and strong, so it only moves momentum between the two bodies. Four pucks on an air table collide four times and keep their total momentum, (0.2, 0.25) kg m/s, through all of them ([Four pucks on an air table](preset:AIR_TABLE)).

**A force from outside changes the total by its impulse.** Two balls thrown at each other on the Earth keep their momentum in the collision, and the Earth's pull takes 7.856 N s of upward momentum from the pair every second, before and after ([Balls thrown at each other](preset:THROWN_AT_EACH_OTHER)).

**Kinetic energy is kept only in an elastic collision.** Momentum alone fixes the outcome of a sticking collision and leaves an elastic one with a free choice, which the kinetic energy then fixes. Real collisions lie between the two, and the share they keep (the coefficient of restitution) is Tier 7's. Tier 3's energy diagnostic sees the loss in a sticking collision: the kinetic energy before and after do not overlap.

**The centre of mass moves steadily.** The total momentum over the total mass is the velocity of the centre of mass. In an isolated system it never changes: seen from a frame moving with it, two equal gliders approach at ±2 m/s and leave at ∓2 m/s, each bouncing straight back.

**A universe where collisions break momentum.** Momentum is kept because the two pushes of a collision are a pair, equal and opposite. Bend that, and the sum moves: in [Collisions that break momentum](preset:MOMENTUM_FROM_NOWHERE) the cue ball takes back half the impulse it gives, and the pair gains 0.227 kg m/s at each collision. Its energy gain is no longer one number either: 0.302 J seen from the table and −0.151 J seen riding with the cue ball. In our universe the kinetic energy a collision gains or loses is the same in every frame moving steadily, because momentum is kept; here it differs from frame to frame. The same bend reaches Tier 7's contact points: in [A glancing hit whose impulses are no pair](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW) a cue ball strikes an object ball half a ball off centre, and the two part at 60°. The pool player's 90° rule is the third law's fingerprint: momentum kept closes the triangle m v = m v₁ + m v₂, and energy kept makes it a right triangle.

## The simulation

**Bodies with a radius.** A body with a mass may be given a radius, a length, chosen before a run (A4.8): in code `add_body(..., radius=)` or `set_radius`, in the sandbox the Inspector's **Radius** field, blank for a point. The views draw it at its true size.

**How bodies collide** is the scene's choice before a run (A4.8): `set_collisions(None)`, they pass through each other as at the tiers before (A4.12); `"elastic"`; or `"stick"`. In the sandbox it is the scene toolbar's *Bodies pass through*, *Collide elastically* or *Collide and stick*.

**After each step** the scene checks every pair of bodies with a radius. A pair that touches while closing collides there and then by the closed form, pair after pair (A4.9). The true moment of first contact lies within the step: in the stop shot, stepped every 0.1 ms, the balls first touch at 0.2215 s and the scene finds them touching at 0.2216 s, 0.2 mm nearer than at first touch. Where the line of centres matters, that lag turns it slightly: in the glancing pucks, stepped every 10 µs, the light puck leaves at (4.7978, 3.6006) m/s against the first-touch answer of (4.8, 3.6). The step sizes of the presets are chosen so the lag is a fraction of a millimetre. Each body's calculator starts a new stretch from its new velocity, and every later step is checked against it as before.

**Every collision is checked and logged** (A4.10): when, which two bodies, how, both velocities before and after, the pair's momentum and kinetic energy before and after, and whether each was kept. Momentum must be kept, and kinetic energy too in an elastic collision, or the step fails. The velocity a collision sets is set in an instant, as by an edit by hand, so a watch starts over from it and the work account starts over too (A4.11).

**The readings** (`simulation/readings.py`): `collision_rows(scene)`, the log as plain data; each body's `momentum` in the snapshot; `system(scene)`, the bodies with a mass as one system, their total momentum and energy beside their start and whether each is kept.

**The sandbox** gains the toolbar's collision choice, the Inspector's **Radius** and **Momentum**, a momentum column in the Readings, the system's line beneath the clock, and the **Collisions** tab, which lists every collision with its verdicts. Help > About Tier 4 says how to use them.

**The presets** (`simulation/presets/tier4.py`), each built by the Scene's public calls alone, each with an explainer whose code builds the very same scene:

1. [The stop shot](preset:STOP_SHOT): the spec's first scenario, equal masses exchanging velocities
2. [Balls that pass through](preset:PASSING_THROUGH): the stop shot with collisions off
3. [Equal gliders exchange velocities](preset:GLIDERS_EXCHANGE)
4. [A bowling ball and a pin](preset:BOWLING)
5. [A tennis ball bounces off a basketball](preset:TENNIS_AND_BASKETBALL)
6. [Gliders that stick](preset:GLIDERS_STICK): the spec's second scenario
7. [A rear-end collision](preset:REAR_END)
8. [A head-on tackle](preset:TACKLE)
9. [A crash at a crossroads](preset:CROSSROADS)
10. [A cut shot](preset:CUT_SHOT): the spec's third scenario
11. [Glancing pucks of unequal mass](preset:GLANCING_PUCKS)
12. [A collision in space](preset:COLLISION_IN_SPACE): three axes
13. [Momentum handed down a row](preset:ROW_OF_BALLS)
14. [Four pucks on an air table](preset:AIR_TABLE)
15. [An impulse moves a sled](preset:SLED_PUSH)
16. [A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS)
17. [Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART)
18. [Balls thrown at each other](preset:THROWN_AT_EACH_OTHER)

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| Equal masses head on, one at rest: velocities exchanged | the spec's first Tier 4 scenario; A4.6 | `STOP_SHOT` |
| Bodies with a radius that do not collide | A4.12 | `PASSING_THROUGH` |
| Equal masses, both moving, exchange velocities | A4.6 | `GLIDERS_EXCHANGE` |
| A heavy body strikes a light one at rest | A4.6 | `BOWLING` |
| A light body strikes a heavy one and comes back | A4.6 | `TENNIS_AND_BASKETBALL` |
| Bodies that stick; kinetic energy lost and seen to be lost | the spec's second; A4.7 | `GLIDERS_STICK` |
| Both moving the same way, sticking | A4.7 | `REAR_END` |
| Zero total momentum: everything lost | A4.7 | `TACKLE` |
| Momentum kept as a vector in a sticking collision | A4.3, A4.7 | `CROSSROADS` |
| Equal masses off centre leave at right angles | the spec's third; A4.5, A4.6 | `CUT_SHOT`, `COLLISION_IN_SPACE` |
| Unequal masses off centre | A4.5 | `GLANCING_PUCKS` |
| A collision in three axes | A4.5 | `COLLISION_IN_SPACE` |
| Collisions one after another | A4.9 | `ROW_OF_BALLS`, `AIR_TABLE` |
| The total momentum of several bodies kept through several collisions | A4.3 | `AIR_TABLE` |
| A force's impulse is the change of momentum | A4.2 | `SLED_PUSH`, `PUCK_STRUCK_SIDEWAYS` |
| An internal push keeps the total momentum zero | A4.3 | `GLIDERS_PUSHED_APART` |
| Touching bodies that are parting do not collide | A4.5 | `GLIDERS_PUSHED_APART` |
| A collision in a field: kept in the collision, changed by the field between | A4.2, A4.3 | `THROWN_AT_EACH_OTHER` |

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check it. The registries in `engine/tier4_momentum/assumptions.py` and `simulation/assumptions.py` (`TIER4_ASSUMPTIONS`) are authoritative. The assumptions of Tiers 0 to 3 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| **A4.1** | Momentum is mass times velocity | A body's momentum is m v, a vector in N s = kg m/s; it is read from the body after a step, and nothing in a step uses it. | `tier4_momentum.momentum.of`, `tier4_momentum.units` |
| **A4.2** | An impulse is the change of momentum | A constant force acting for a time gives an impulse F dt, and that is the momentum it adds to the body. | `tier4_momentum.momentum.impulse` |
| **A4.3** | An isolated system keeps its momentum | With no force from outside, the total momentum of the bodies never changes: a collision, and every pair of equal and opposite forces, only moves momentum between them. A collision's reaction, the impulse the first body takes as a multiple of the one it gives, is 1; a scene's universe may bend it to a plain number within 0 and 2 (A0.43), and momentum then changes at each collision, and at each contact point between two moving shapes, where Tier 7's solver gives body a λ times the impulse it gives b. A static body takes no impulse, so its contacts keep λ = 1. Tier 8's friction and joints solve their rows as pairs and refuse a bent λ. | `tier4_momentum.momentum.total_momentum`, `tier4_momentum.collisions.elastic`, `tier4_momentum.collisions.stuck`, `tier4_momentum.collisions.checked_reaction`, `tier7_collision.solver.apply_impulse`, `tier7_collision.impulse.inverse_effective_mass`, `tier7_collision.declared.row`, `tier7_collision.declared.reaction_spread`, `simulation.contacts._checked`, `simulation.scene.Scene._refuse_bent_reaction` |
| **A4.4** | A radius says only whether two bodies touch | A body is still a point; its radius is a placeholder for a size, used only to say that two bodies touch when their centres are no farther apart than the sum of their radii, decided on the values the steps reached, as an event is noticed. | `tier4_momentum.collisions.touching` |
| **A4.5** | A collision is instant, along the line of centres | Two bodies that touch while closing collide in an instant, the velocities changing along the line through their centres, the only direction two points have; touching bodies that are parting do not collide, and nothing spins. | `tier4_momentum.collisions.closing`, `tier4_momentum.collisions.elastic` |
| **A4.6** | An elastic collision keeps kinetic energy | In an elastic collision both the momentum and the kinetic energy of the two bodies are kept: equal masses meeting head on exchange velocities, and meeting off centre leave at right angles. | `tier4_momentum.collisions.elastic` |
| **A4.7** | Bodies that stick lose kinetic energy | Bodies that stick together share one velocity, the total momentum over the total mass; momentum is kept and kinetic energy is lost, as Tier 3's diagnostic shows. | `tier4_momentum.collisions.stuck` |
| **A4.8** | Radii and collisions are chosen before a run | A body with a mass may have a radius, a length; the scene's bodies pass through each other, collide elastically or stick, as chosen; both are chosen before a run. | `simulation.scene.Scene.set_collisions`, `simulation.scene.Scene.set_radius`, `simulation.scene.Scene.add_body` |
| **A4.9** | Contacts are resolved at the end of a step | After each step every pair of bodies with a radius that touch while closing collides there and then, pair after pair, by Tier 4's closed form; the true moment of contact lies within that step. The calculator starts a new stretch for each body from its new velocity, and every step is still checked against it. | `simulation.scene.Scene._collide`, `simulation.scene.Scene._begin_phase` |
| **A4.10** | Every contact is checked | Each contact is logged with its bodies' velocities, total momentum and total kinetic energy before and after; the momentum must be kept, and the kinetic energy too if the collision is elastic, or the step fails. | `simulation.scene.Scene._collide`, `simulation.scene.Collision`, `simulation.readings.collision_rows` |
| **A4.11** | A collision's velocity is no motion for a watch | The velocity a collision sets is set in an instant: a watch starts over from it, as from an edit by hand, and the work account starts over too. | `simulation.scene.Scene._collide`, `simulation.readings.work_done` |
| **A4.12** | A scene that does not collide lets bodies pass | Unless the scene collides its bodies, they pass through each other as at the tiers before, whatever their radii. | `simulation.scene.Scene.set_collisions`, `simulation.scene.Scene._collide` |

## Measured and logged

Each figure was read from a run of its preset.

| Run | Measured | Exact |
|---|---|---|
| Stop shot, dt = 0.1 ms | collision at 0.2216 s; after, (2.2e-16 ± 3.8e-12, 0) and (2 ± 3.8e-12, 0) m/s; momentum and kinetic energy 0.34 kg m/s and 0.34 J, kept | first touch at 0.2215 s; 0 and 2 m/s |
| Bowling, dt = 0.1 ms | after, 3 and 8 m/s; kinetic energy 75 J kept within ± 1.2e-10 J | 3 and 8 m/s |
| Gliders that stick | 2 m/s each; kinetic energy 9 J before, 6 J ± 1.7e-15 J after | 2 m/s; 9 J to 6 J |
| Crossroads, dt = 1 ms | (8, 6) m/s at 1.799 s; kinetic energy 275 kJ to 125 kJ | (8, 6) m/s; first touch at 1.7988 s |
| Cut shot, dt = 10 µs | (0.72, −0.96) and (1.28, 0.96) m/s, ranges ~1e-12 | the same; at right angles |
| Glancing pucks, dt = 10 µs | (3.4007, −1.2002) and (4.7978, 3.6006) m/s | (3.4, −1.2) and (4.8, 3.6): the step's contact lag |
| Row of five balls | four collisions at 0.075, 0.1501, 0.2252, 0.3003 s; the velocity ranges grow from 2.3e-13 to 7.5e-10 m/s | 0.075, 0.15, 0.225, 0.3 s |
| Air table, four collisions in 2 s | total momentum (0.2, 0.25) kg m/s, range 1.3e-10 | (0.2, 0.25) kg m/s |
| Balls thrown at each other on the Earth, dt = 0.1 ms | at 0.9832 s, after, (0 ± 0.00017, −4.6552 ± 0.029) and (10 ± 0.0005, −4.6552 ± 0.086) m/s; both land at 1.3257 s, the system's momentum (2.000001 ± 0.0002, −6.41493 ± 0.034) kg m/s | (0, −4.6552) and (10, −4.6552) m/s; 1.32559 s; (2, 4 − 7.856 × 1.32559) = (2, −6.414) kg m/s |

The last row's wider ranges come from Euler's declared error on the positions under the field, about 0.5 mm, which leaves the line of centres uncertain by a few thousandths of a radian; the ranges still hold the exact answer.

### Measured data

Three presets set Tier 4's collisions beside Newton's pendulums (`simulation/datasets/collisions.py`; A0.40). Newton let pendulums of ten feet swing into one another after descents of 8, 12 and 16 feet, read each body's motion from the chord of its arc, and found the changes of motion equal and opposite "without an error of 3 inches" (Principia, 1729, the Scholium after the Laws). Read as a share of the least descent, it bounds |Δp₁ + Δp₂| / |Δp₁| below 3/96 = 1/32, with no stated confidence. [The stop shot](preset:STOP_SHOT), [gliders that exchange speeds](preset:GLIDERS_EXCHANGE) and [gliders that stick](preset:GLIDERS_STICK) each give an imbalance of 10⁻¹² or less after their collision, and 0 before it: allowed.

The same Scholium gives the ratio of the speed two balls part with to the one they met with: "about 5 to 9" for wool, "almost the same" for steel, "about 15 to 16" for glass. Tier 4's two collision laws give 1 (hard bodies, the rule of Huygens and Wren, 1669 and 1668) and 0 (bodies that stick), each read from the run after the collision; each preset sets its law beside the nearer of Newton's ratios, glass or wool. Both of Newton's ratios lie between the two laws, so neither law describes a real ball, and Tier 7's coefficient of restitution takes their place. The verdicts are undecided: Newton printed his ratios as "about", with no account of their precision (docs/sources/TO_READ.md).

## Deliberately left out

- Rotation, angular momentum, torque, and the spin a glancing blow gives: Tier 6.
- A body's shape: a radius is a placeholder. Discs, boxes and their moments of inertia are Tier 6's; contact between shapes is Tier 7's.
- The moment of first contact. A contact is resolved where the step finds it; finding the time of impact within the step, and the coefficient of restitution between elastic and sticking, are Tier 7's.
- Collisions with walls or the ground. Nothing stops a body at a place yet (A0.31).
- More than two bodies touching at once: pairs collide one after another within a step, in a fixed order.
- Friction at the contact.

## Departures from the spec

1. **No separate `World` container.** The spec introduces a `World` holding a list of particles at this tier. The Scene already held several bodies on one clock from Tier 0, and it steps and collides them; Tier 5's `World` arrived when an integrator had to step every body together.
2. **Collisions in the scene.** The spec's collision response sets velocities directly from the closed form. The scene does exactly that, and also logs and checks every collision (A4.10), so a collision is validated as an event is.
3. **The lecture numbers.** The spec cites MIT 8.01 Lec. 9–12 for momentum and collisions. The recordings of the Fall 1999 course put momentum in Lecture 15, collisions in Lecture 16 and impulse in Lecture 17; these notes cite those.

## The trigger to leave

`tests/test_tier4_spinning_disc.py` asks Tier 4 for what it cannot do. A billiard ball strikes an identical ball a glancing blow, and the grip at the contact sets the struck ball spinning. How fast it spins depends on how its mass is spread about its centre, and Tier 4's bodies are points: a radius only says whether two of them touch, a collision acts along the line of centres, and nothing has an orientation, an angular velocity or a moment of inertia. The test asks for the struck ball's angular velocity and fails, marked as an expected failure, strictly: the lasting record of the limit. Rotation is Tier 6's.

## Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| Momentum | p = m v, kg m/s | `tier4_momentum.momentum.of` (engine) |
| Impulse | J = F Δt = Δp | `tier4_momentum.momentum.impulse` (engine) |
| Isolated system | Σ m v constant | `tier4_momentum.momentum.total_momentum` (engine); `readings.system` (simulation) |
| Touching | \|x₁ − x₂\|² ≤ (r₁ + r₂)² | `tier4_momentum.collisions.touching` (engine) |
| Closing | (v₁ − v₂) · (x₁ − x₂) < 0 | `tier4_momentum.collisions.closing` (engine) |
| Elastic collision | p and ½ m v² kept, along the line of centres | `tier4_momentum.collisions.elastic` (engine) |
| Sticking collision | v' = Σ m v / Σ m | `tier4_momentum.collisions.stuck` (engine) |
| Collisions in a scene | resolved after each step, logged, checked | `Scene._collide`, `Collision` (simulation); the Collisions tab (sandbox) |
| A radius | a placeholder for a size | `Scene.set_radius` (simulation); the Inspector's Radius (sandbox) |

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 15, "Momentum - Conservation of Momentum - Center of Mass"; Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference"; Lecture 17, "Impulse - Rockets". The recordings are at archive.org/details/MIT8.01F99, and their titles are quoted from that listing.

## Re-openings

Tier 4 is closed. Each change made to it since is logged here, in a commit of its own.

1. The reaction at a collision, a bend of the universe (2026-10-06, the alternate universes). A4.3 kept a collision's impulses a pair with no way to see what the pair does. `engine/tier4_momentum/collisions.py` takes the reaction λ, the impulse the first body takes as a multiple of the one it gives, as an argument whose default is our universe's 1, `PAIR`; `checked_reaction` refuses a λ outside 0 to 2 on the line citing A4.3. `simulation/bends.py` registers the bend, and the collision's check reads `scene.rule("A4.3")`. Preset: [Collisions that break momentum](preset:MOMENTUM_FROM_NOWHERE).
2. The reaction reaches Tier 7's contact points (2026-10-07, the alternate universes). The bend of A4.3 reached only Tier 4's closed-form collisions: two moving shapes in contact mode still met as a pair, so the universe's rule was kept as ours there without a word. Tier 7's solver now takes λ (`solver.resolve(..., reaction=...)`), and each point between two moving bodies gives body a λ times the impulse it gives body b (`apply_impulse`), with K = 1/m_b + (r_b × n)²/I_b + λ (1/m_a + (r_a × n)²/I_a) (`inverse_effective_mass`). A static body takes no impulse, so a point with one keeps λ = 1. An uncertain λ widens both bodies' velocities to the ends of its range (`declared.reaction_spread`): j = (1 + e) max(−u, 0)/K falls as λ grows and λ j rises, so each share's range is reached at λ's ends. The contact's check reads the bend: no law is promised, and an island of moving bodies must change its momentum by (1 − λ) Σ j n, or the step fails (A7.17). Tier 8's friction and joints solve their rows as pairs, and refuse a bent λ. Preset: [A glancing hit whose impulses are no pair](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW).
3. **An isolated system's momentum includes its field's (2026-10-07, Tier 11c).** A4.3 said that with no force from outside the bodies' momentum never changes, because every force between them comes in an equal and opposite pair. Between moving charges the pair fails: in THIRD_LAW_FAILS_AND_THE_FIELD_PAYS, two 1 μC charges at c/2, at right angles and 1 m apart, feel (−10.37793, −2.59448) mN and (6.74066, 0) mN, which sum to (−3.63727, −2.59448) mN. The field between them holds momentum, ε₀ ∫ E × B dV, and its interaction part changes at minus that sum (A11.44, A11.45), so what is kept is the bodies' momentum plus the field's. `momentum.total_momentum(bodies, field=P)` now takes the field's momentum, and its check on A4.3's line refuses a field's share that is not a momentum or lives in a space of other axes. Over 1 ps the bodies' impulses alone sum to (−3.64, −2.59) × 10⁻¹⁵ N s, surely not zero. The first check of this re-opening built the field's change as minus those impulses, so it agreed with zero by construction; it is withdrawn. The two shares are now computed apart. The bodies' comes from the forces, read from the retarded field with proven ranges. The field's comes from E and B alone: Tier 11c integrates ε₀ (E₁ × B₂ + E₂ × B₁) over all space by quadrature and differences it in time, and finds the rate (3.63729, 2.59450) mN, its error estimated by refinement at 10⁻⁴ mN. The sum of the two shares agrees with zero within the forces' range and three times that estimate (`tests/test_tier4_momentum.py`). The quadrature's range is an estimate, labelled so; what is proven is the momentum theorem, d/dt P_field = −(F₁ + F₂) from Maxwell's equations, which `field_rate_proven` reads with the forces' proven range (`tier11c.md`, "The momentum enclosure"). Bodies that act on each other at once have a field of no momentum, `field=None`, and A4.3 reads as Tier 4 wrote it. Tier 4's p = m v is the slow body's momentum; at c/2 a body's own momentum is γ m v, which is why the test sums changes over a picosecond, m Δv = F Δt, and not the bodies' momenta. Ref: J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §6.7; R. P. Feynman, *Lectures* Vol. II, §26-2 and §27-6.
4. **A rigid push is the limit of a chain (2026-10-07, Tier 11c).** A4.5 said a collision is instant. Tier 11c's look-back names what that leaves out. A real ball carries the push at its speed of sound c_s, as Tier 9's chain of masses and springs carries it at a √(k/m): until the push has crossed the diameter L, the near side has moved and the far side has not, and afterwards every point stays within Δv L/c_s of the instant motion (A9.14, proven for a uniform bar, an estimate for a ball). The centre of mass moves alike in both, the impulse being the same. A4.5 now says so. A Tier 4 ball, a body with a radius and no shape, may now be given a material (`Scene.set_material`, the check on A9.20's line widened from "a body with a shape" to "a body with a shape or a radius"), its length its diameter. Each collision's record carries `crossings`: for a ball with a material, the blow's crossing time and band; for one with none, the flag "rigid by assumption" (`Scene._crossing`, citing A4.5 on its line). Two 25 mm balls of mild steel, one at 1 m/s into the other at rest: sound crosses a diameter at the bar speed 5200 ± 50 m/s (CRC Handbook) in 4.81 μs, and the band is 4.81 μm (`tests/test_simulation_collisions.py`). The plan's 4.2 μm used the bulk speed 5960 m/s; along a ball's diameter neither figure is exact, and the bar speed gives the wider band. Ref: K. L. Johnson, *Contact Mechanics* (1985), §11.1; *CRC Handbook of Chemistry and Physics*, "Speed of Sound in Various Media".
