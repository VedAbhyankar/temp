# Tier 2: Newtonian dynamics (F = ma)

Tier 2 gives motion a cause. A body now has a mass, and forces, vectors of newtons, are applied to it. The body's acceleration is the sum of those forces over its mass. This is a *body with a mass*; the bodies of Tiers 0 and 1 are *bodies without a mass*, whose acceleration is given directly. The tier has three cornerstones: the mathematics, the physics and the simulation.

The mathematics is the kilogram and the newton in the units algebra, and a = F·(1/m) with *ranges*, the intervals value ± radius that hold every value a number's inputs allow, rounding included (`engine/tier2_dynamics/units.py`, `closed_form.py`). The physics is Tier 2's `Particle`, which is Tier 1's particle given a mass. It gathers forces, takes a *step* (one advance of the clock, of length dt) and clears the forces (`particle.py`). The simulation advances bodies with a mass, in scenes of two and three axes, by that integrator. Each body is checked every step against the *calculator*, the closed-form answer worked out from the formulas x = x₀ + v₀t + ½at² and their kin. The scene has named forces, pairs of forces and a uniform field, and its *presets* (ready-made scenes, each with an *explainer*, the page that explains it) show every scenario the tier covers (`simulation/`).

## Scope

### In

Newton's three laws. Force as the cause of acceleration, F = ma. Mass as inertia, a scalar resistance to a change of velocity, distinct from weight. Forces as vectors that add. A body under known, external forces: pushes and pulls given by the author, a constant wind, and one uniform field per scene (constant gravity), in which each body weighs m g. Equal and opposite pairs of forces between two bodies, set as pairs.

Forbidden at this tier (spec, Tier 2). Energy, work and momentum as named concepts (Tiers 3 and 4). Two-body interaction, a force depending on another body's position (Tiers 4 and 5). Torque and rotation (Tier 6).

### Trigger to leave

Two billiard balls on a collision course. Tier 2 moves each under any force it is given, but says nothing about contact: they pass through each other (see *The trigger to leave*).

## The mathematics

### Kilograms and newtons in the units algebra

Tier 1's trigger could not be written: a newton is a kg·m/s², and Tier 0's dimensions were length and time alone. Tier 0's `Dimension` now carries a third exponent, mass, a logged re-opening of Tier 0 (`tier0.md`, *Re-openings*, item 2). The kilogram and the newton themselves are named in Tier 2's package: `KILOGRAM = Dimension(mass=1)` and `NEWTON = KILOGRAM * METRE_PER_SECOND_SQUARED`, printed `kg m/s^2` (A2.2). A mass and a length can no more be added than a length and a time, and every role checks its dimension: a force where an acceleration belongs, or a field given in newtons, raises `DimensionError`. A field is in m/s², which is the same dimension as N/kg: the newtons per kilogram of mass it pulls with.

### a = F·(1/m), with its range

`closed_form.acceleration(F, m)` is the net force times one over the mass, the spec's `net_force * (1/mass)`. A mass must be surely positive, its whole range above zero (A2.2), so 1/m never divides by a range that holds zero (A0.11). The division's range is Tier 0's: zero when q·m gives 1 back exactly, half an ulp otherwise, plus the spread of the mass's own range. Scaling a vector by it multiplies each component, each with Dekker's exact product error. So 200 N on 20 kg gives 10 ± 1.2·10⁻¹⁵ m/s², since 1/20 has no exact binary64 value, and on 1000 kg 0.2 ± 2.9·10⁻¹⁷ m/s². The weight in a uniform field is `closed_form.weight(m, g)`, g scaled by m (A2.7).

### Superposition

The net force is the vector sum of every force on the body, component by component (A2.4). A force has no class of its own: it is a `Vector` of newtons with the body's number of axes. The sum is taken from zero in one fixed order, the weight first and then the named forces in the order they were set, by the particle and by the scene's calculator alike (A2.13), so the calculator's acceleration is the particle's to the last bit. Sums of exact decimals are exact: 520 N + (−500 N) is 20 N with a range of zero, and (3, 0) + (0, 4) + (−3, −4) N is (0, 0) N exactly.

### Accumulate, then integrate

`apply_force(f)` adds f to the forces gathered for the next step. `step(dt)` works out a = F·(1/m), takes the step, records the net force that acted, and clears the gathered forces (A2.5). This is the spec's accumulate-then-integrate pattern, the one every later tier reuses. A force is constant through the step it acts in, as an acceleration is (A0.15); what should go on acting is applied again each step, which the scene does for every named force (A2.12). With nothing applied, the net force is a vector of exact zeros, and so is the acceleration (A2.6).

### Tier 1's step, reused bit for bit

Tier 2's `Particle` is a subclass of Tier 1's. Its step sets the acceleration from the forces and calls Tier 1's step, which is Tier 0's forward Euler on each axis. So every bound Tiers 0 and 1 proved holds unchanged: each axis declares Euler's truncation, ½·|aᵢ|·dt², in its own range (A1.7), and a velocity under no force carries no error at all. A test steps a Tier 2 particle under a force beside a Tier 1 particle given the acceleration that force gives, and finds every component equal bit for bit (`test_a_step_is_tier_1s_step_on_the_acceleration_the_forces_give`). The calculator is likewise Tier 1's closed form, applied to a = F/m over each stretch in which the forces are constant.

## The physics

### The three laws

Newton's *Principia* (1687) states them as axioms; in Motte's translation (1729):

- Law I. "Every body perseveres in its state of rest, or of uniform motion in a right line, unless it is compelled to change that state by forces impress'd thereon." With no net force the velocity is unchanged, exactly (A2.6). Two forces that cancel are, to the body, no force.
- Law II. "The alteration of motion is ever proportional to the motive force impress'd; and is made in the direction of the right line in which that force is impress'd." In the form MIT 8.01's Lecture 6 writes it, F = ma, a vector relationship (A2.3). One force on fifty times the mass gives a fiftieth of the acceleration; twice the force on one mass, twice the acceleration. Corollary I, the parallelogram of forces, is the vector sum (A2.4).
- Law III. "To every Action there is always opposed an equal Reaction: or the mutual actions of two bodies upon each other are always equal, and directed to contrary parts." Skaters pushing apart feel one push, at two ends.

These laws hold in a frame that is not itself accelerating (Lewin, Lecture 6). The scene's frame is taken to be such a frame; no fictitious force exists in Tier 2.

### Inertia, mass and weight

Mass is inertia: Newton's *vis insita*, "a power of resisting" (Definition III), how hard a body is to speed up, slow down or turn (A2.2). It never changes (A2.1). Weight is the pull of a field on a mass, m g (A2.7): it changes from world to world while the mass does not. A 10 kg crate weighs 98.2 N on the Earth and 16.24 N on the Moon (whose surface gravity NASA gives as 1.62 m/s²), and the same 50 N push gives it 5 m/s² on both.

"Weight" has two meanings in the literature. MIT 8.01's Lecture 7 calls weight what a bathroom scale reads, the push of the floor, which is zero in free fall. *The Nature of Code* and this engine call weight the force of gravity on the body, m g. Tier 2 has no floor and no scale (see *Deliberately left out*), so only the second meaning exists here.

### Galileo's result, derived

At Tier 0 every falling body was given one acceleration, so no body could fall differently from another: the independence of falling from the body was built in (A0.14). Tier 2 derives it. The field pulls on each body with m g, and the body resists with the same m, so a = m g/m = g whatever m is (A2.7). That the mass which feels the field is the mass which resists it is an experimental fact: Newton's Definition I says mass "is known by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums". A 10 g marble, a 2 kg ball and a 10 kg ball land together; so do launched masses of 0.1 kg and 10 kg, on one path. Nothing else in Tier 2 behaves this way. A push or a wind is no stronger on a heavier body, so a wind of 1 N blows a 0.5 kg ball ten times as far as a 5 kg one while both fall alike.

### The third law, as the scene's pairs

The engine has no interaction between bodies: every force is given from outside, and none depends on where another body is (A2.9). So the third law cannot arise in the engine; it is a promise the author makes. The scene keeps it: a push between two bodies is set, scheduled and ended as one pair, the force on one and exactly its negative on the other, under one name (A2.15). Skaters of 50 and 100 kg pushed apart by 200 N for 0.5 s move off at −2 and +1 m/s; pulling on a rope from 10 m apart they meet two thirds of the way from the lighter one. Each product of mass and velocity comes out equal and opposite. Tier 4 names that quantity; Tier 2 does not.

### Newton's laws, made explicit

#### The third law, registered

Press two identical pucks together on ice and let go. Nothing in the pair tells either puck which way to favour, so they leave at equal speeds in opposite directions: whatever the first did to the second, the second did back, equal and opposite. That is the third law, F₁₂ = −F₂₁ at one instant (A2.18), and over an instant the same holds for the two impulses, J₁₂ = −J₂₁. Every interaction the engine makes between two bodies is now made as such a pair, one end the other's reaction (`engine/tier2_dynamics/pairs.py`): a push set between two bodies (`set_force_pair`), gravitation's pulls between two members (Tier 5), a collision's impulses (Tier 4) and each contact point's (Tier 7). After every step the scene lists every interaction, `Scene.interactions()`, sums each pair, and fails the step where a sum's range excludes zero, naming the pair and A2.18 (`simulation/interactions.py`). One end of a pair set alone, `set_force` on the light skater's "push", is refused for the same reason.

A pair adds nothing to the total, so a scene whose named forces are all pairs promises its momentum. It promises neither energy, since the push does work on both bodies, nor angular momentum, since a push may point off the line between them and turn the pair about the origin. In [Skaters push apart](preset:SKATERS_PUSH_APART) the pair is (200, 0) N on the heavy skater and (−200, 0) N on the light one; it sums to (0, 0) N exactly at each of the 2000 steps of the push, and the system's momentum reads (0 ± 1.1 × 10⁻¹¹, 0) kg m/s at 2 s, kept, against 150 J of kinetic energy the push has made.

The law holds where action is instantaneous, as the spec's assumption A5 takes it: in a contact, and in Newton's gravitation, whose pull on each body points at where the other is now. Between moving charges it fails. The magnetic forces two charges exert on each other are unequal and need not lie along one line, and the momentum the bodies lose is carried by the field (Tier 11c; `docs/plans/tier11a.md`, "The third law fails between moving charges").

## The simulation

Bodies with a mass (`simulation/scene.py`). In a scene of two or three axes, `add_body(name, x, v, mass)` adds a body moved by forces: Tier 2's particle, whose acceleration the forces on it give (A2.11). A mass belongs to scenes of vectors, and Tier 0's line refuses it (A2.17). A mass is chosen before a run: `set_mass` is accepted at the start, and a run in progress refuses it (A2.16, A2.1). `set_gravity(g)` sets the scene's one uniform field, chosen before a run when Tier 2 closed and, since Tier 5 made fields the environment's, set or changed at any moment (A5.15); every body with a mass registered to it weighs m g in it, while a body without a mass, Tier 1's, keeps its given acceleration and is not pulled (A2.14).

### Named forces and pairs

`set_force(id, name, f)` sets a named force that acts from that moment until it is changed or ended (None ends it); set at the start it is part of the start, and Reset brings back the forces each body started with (A2.12). `schedule_force(id, t, name, f)` changes or ends it at the first step boundary whose time reaches t (A0.26), so a force scheduled to end at 2 s acts through the step that ends at 2 s and no further. `set_force_pair` and `schedule_force_pair` act on two bodies at once, equal and opposite (A2.15). Each step the scene applies every body's weight and named forces to its particle, for that step alone. Each change of a force begins a new stretch of the calculator's motion, so every step is checked against a = F/m in closed form (A2.13), as before on every axis. `weight(id)`, `forces(id)` and `net_force(id)` read a body's forces now.

The readings (`simulation/readings.py`). A snapshot carries each body's mass, named forces, weight and net force, and the scene's field. Each body's telemetry gains its mass and the net force of its last step. Scheduled changes of force are listed by name, with None where a force ends.

The presets (`simulation/presets/tier2.py`), each built by the Scene's public calls alone, each with an explainer whose code builds the very same scene and whose every Try is run by a test:

1. [One push, a cart and a car](preset:CART_AND_CAR): Tier 1's trigger, answered
2. [Blocks pushed by 5 N and 10 N](preset:BLOCK_PUSHED): the spec's first scenario
3. [Heavy and light fall together](preset:MASSES_FALL_TOGETHER): the spec's second
4. [A cannon's push](preset:CANNON_PUSH): the spec's third
5. [No net force, no change](preset:FIRST_LAW)
6. [Forces add as vectors](preset:FORCES_ADD)
7. [Tug of war on ice](preset:TUG_OF_WAR)
8. [Skaters push apart](preset:SKATERS_PUSH_APART)
9. [Skaters pull on a rope](preset:PULLED_TOGETHER)
10. [A crate on the Moon](preset:CRATE_ON_THE_MOON)
11. [Launched masses share one path](preset:MASSES_ON_ONE_PATH)
12. [One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY)
13. [A kick in a crosswind](preset:CROSSWIND_KICK): a solid scene, three axes
14. [A model rocket's thrust](preset:MODEL_ROCKET)
15. [A spacecraft docks](preset:DOCKING)
16. [A drone hovers, climbs, and climbs on](preset:HOVER)

Between them they use every kind of watch (a position, a velocity, a meeting), one body and several, a field and none, two and three axes, a stop at a time and at a watch, forces scheduled to end and to change, pairs of forces, several named forces on one body, and a body without a mass beside one with a mass (`tests/test_tier2_presets.py`).

### The third law switched off

What breaks without it? Untick "third law" in the toolbar, or call `scene.set_third_law(False)` before a run (A2.19): a push set between two bodies then acts on its first body alone, and its reaction is never made. In [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW) the heavy skater leaves at 1 m/s and the light one stays put; the pair's momentum, zero at the start, reads (100, 0) kg m/s from 0.5 s on, the push's impulse, 200 N × 0.5 s, with nothing to cancel it. In [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF) two 50 kg carts each push the other forward with 100 N: both speed up at 2 m/s², and the pair gains 200 kg m/s every second, 400 kg m/s and 800 J at 2 s, from nothing outside it. The Laws table says why it no longer promises momentum: "the third law is off: a push between two bodies acts on the first alone, so the two bodies' total momentum changes by its impulse". The step's check holds the bent law to its word: a reaction found on the second body fails the step (A2.19). Collisions, contacts and gravitation keep their pairs.

### A frame that accelerates

A passenger in an elevator whose cable has snapped sees an apple, released beside her, hang still in the air, with its weight pulling on it. In her frame a body with a force on it does not accelerate, and the first two laws fail. Newton stated his laws for one kind of frame, and the scene steps in such a frame, its own (A2.10). A frame that accelerates is read from it.

Let the frame's origin be at X, moving at V with acceleration A, its axes parallel to the scene's. A body at x reads x' = x − X. Differentiating twice:

v' = v − V,   a' = a − A.

Multiply by the body's mass and use the second law in the scene's frame, m a = F:

m a' = F − m A.

In the frame the second law holds once one force more is counted on every body, the frame force −m A. It is no push from any body, and it has no reaction. It is proportional to the body's mass, as a weight is. In free fall A is the pull per kilogram where the elevator is, so the frame force cancels every body's weight at once: the passenger feels weightless, and so does the apple.

`scene.set_frame(rider)` reads the scene from a frame riding a body with a mass (A2.20); `engine/tier2_dynamics/frames.py` holds the four lines it needs. After every step the scene computes each body's a' and the forces counted there, its real net force and, while counted, the frame force; what they leave unexplained, a' − F_counted / m, must hold zero within its ranges, or the step fails (A2.20). `scene.set_fictitious_forces(False)` stops counting the frame force: the verdict then fails wherever A is not zero, and the Frame tab says so.

In [An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR) the elevator, 1000 kg, and the apple, 0.2 kg, fall from 100 m and 101.5 m in the Earth's real pull. Read from the elevator at 1 s, the apple is at (0, 1.5 ± 0.0098) m; its weight, (0, −1.96399) N, and the frame force, (0, 1.96399) N, cancel to six figures, and the verdict holds. Not to seven: the apple is 1.5 m farther from the Earth's centre, where the pull is weaker by 2 g Δh / R = 2 × 9.81993 × 1.5 / 6371009 = 4.624 × 10⁻⁶ m/s². The apple rises from the floor at that acceleration, read in the frame as (0, 4.62396 × 10⁻⁶ ± 2 × 10⁻⁷) m/s²: the tide. A free-falling box is a frame without weight only while it is small. Uncounted, the frame force leaves the elevator's −A, (0, 9.81993) m/s², unexplained on both bodies, and the verdict fails.

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| The same push on a light and a heavy body: a = F/m | Tier 1's trigger to leave | `CART_AND_CAR` |
| A 1 kg block under 5 N for 2 s reaches 10 m/s | the spec's first Tier 2 scenario | `BLOCK_PUSHED` |
| Twice the force on one mass, twice the acceleration | Law II | `BLOCK_PUSHED` |
| A push with the third law off acts on one body, and the pair gains its impulse | A2.19 | `SKATERS_WITHOUT_THE_THIRD_LAW` |
| Two bodies push each other forward with the law off, and speed up together from nothing | A2.19 | `PAIR_PUSHES_ITSELF` |
| An apple floats in a falling elevator once the frame force is counted, and rises by the tide | A2.20, the re-opening of A2.10 | `APPLE_IN_A_FALLING_ELEVATOR` |
| One force on bodies of different mass, accelerations in inverse ratio | Law II | `CART_AND_CAR`, `WIND_ON_LIGHT_AND_HEAVY` |
| A 2 kg and a 10 kg body fall together, derived from F = m g and a = F/m | the spec's second scenario; A2.7 | `MASSES_FALL_TOGETHER` |
| Weight in proportion to mass | Definition I; Lewin, Lecture 6 | `MASSES_FALL_TOGETHER`, `MASSES_ON_ONE_PATH` |
| A cannonball launched by a force over one step: accumulate, then clear | the spec's third scenario; A2.5 | `CANNON_PUSH` |
| A body whose acceleration is given beside one whose acceleration is caused | A2.14 | `CANNON_PUSH` |
| No force: a body keeps its velocity | Law I | `FIRST_LAW` |
| Balanced forces: no change | Law I; A2.6 | `FIRST_LAW`, `FORCES_ADD` |
| Coasting at constant velocity between forces | Law I | `CART_AND_CAR`, `DOCKING` |
| Forces at an angle add as vectors | Corollary I; A2.4 | `FORCES_ADD` |
| Only the net force counts | Law II | `TUG_OF_WAR` |
| A push between two bodies, equal and opposite | Law III; A2.15 | `SKATERS_PUSH_APART` |
| A pull between two bodies, and where they meet | Law III; A2.15 | `PULLED_TOGETHER` |
| Mass is not weight: one mass in two fields | A2.2, A2.7 | `CRATE_ON_THE_MOON` |
| A projectile's path does not depend on its mass | A2.7 | `MASSES_ON_ONE_PATH` |
| A constant wind on a body falling in a field | the spec's "constant wind" | `WIND_ON_LIGHT_AND_HEAVY` |
| Forces in three axes | A1.2; A2.4 | `CROSSWIND_KICK` |
| A thrust against the weight, then free flight | Law II | `MODEL_ROCKET` |
| A force reversed: speeding up, then slowing to rest | Law II; A2.12 | `DOCKING` |
| A thrust that balances a weight: hovering, and a steady climb | Law I; A2.6 | `HOVER` |

The sandbox (`python3 -m viz`) loads, runs and validates every Tier 2 preset in its plane and solid views (`tests/test_viz_sandbox.py`), and builds Tier 2's scenes by hand (`tests/test_viz_dynamics.py`):

- The Objects panel adds a body with a mass, and lists each body with its mass.
- For a body with a mass, the Inspector takes its mass, refused once a run has begun. It reads out the acceleration the forces give in place of acceleration fields. Its Forces section lists each named force, the weight and the net force with their ranges, sets or ends a named force (as components, or as a length and angles) on the body alone or as a pair with another, now or scheduled for a moment, and lists the scheduled changes of force.
- The scene toolbar chooses the field (none, Earth's, the Moon's, or components of one's own) before a run.
- The views draw each force, the weight and the net force as arrows on one newton scale, toggled by View > Force arrows.
- The Readings give each body's mass and net force, and the field.

As at the earlier tiers, it never imports the engine: every number it draws comes from `simulation.readings`, and every edit is one of the Scene's public calls.

The lessons (`python3 -m viz.lessons --lesson 2`) set these notes beside a live scene, each preset named above a link that loads it.

## Assumptions

Every assumption is stated in code, beside the code that enforces it and the test that checks it, and the enforcing code cites the assumption back by its id. Tests fail if an entry names missing code or a missing test, if the code does not cite its entry, or if an entry is missing here. The registries in `engine/tier2_dynamics/assumptions.py` and `simulation/assumptions.py` (`TIER2_ASSUMPTIONS`) are authoritative. Tier 0's and Tier 1's assumptions all still hold (`tier0.md`, `tier1.md`). A2.1 is the spec's Foundational Assumptions Registry entry that first needs a mass.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A2.1 | Mass is conserved | A body's mass never changes: no energy given to it or taken from it, and nothing else, alters it. | `tier2_dynamics.particle.Particle.mass` |
| A2.2 | Mass is inertia, a surely positive number of kilograms | A body's mass is a scalar in kilograms, the SI unit Tier 2 names with the newton, kg m/s^2; it is surely positive, zero, negative or possibly either is refused, and it measures how much the body resists a change of velocity. A scene's universe may bend the sign (A0.43): its masses may then be negative, surely nonzero, one mass resisting a push, feeling a pull and making one (Bondi 1957); a range holding zero is refused in every universe. Collisions, shapes, springs, charges, joints, frames and relativity keep masses positive, and a scene that gives one of them a negative mass is refused. | `tier2_dynamics.closed_form.checked_mass`, `tier2_dynamics.closed_form.checked_signs`, `tier2_dynamics.closed_form.acceleration`, `tier2_dynamics.closed_form.weight`, `tier2_dynamics.particle.Particle.signs`, `tier2_dynamics.units`, `tier3_energy.energy.kinetic`, `tier4_momentum.momentum.of`, `simulation.bends.negative_mass_reach` |
| A2.3 | The second law, F = ma | A body's acceleration in a step is the net force on it then times one over its mass, and the step is Tier 1's forward Euler on that acceleration, axis by axis. | `tier2_dynamics.closed_form.acceleration`, `tier2_dynamics.particle.Particle.step` |
| A2.4 | Forces add as vectors | The net force on a body is the vector sum of every force applied to it for a step; a force is a vector of newtons with the body's number of axes, and has no class of its own. | `tier2_dynamics.particle.Particle.apply_force` |
| A2.5 | A force acts for one step | Forces are gathered for the next step, act through it, constant as acceleration is (A0.15), and are then cleared: what should go on acting is applied again each step. | `tier2_dynamics.particle.Particle.step` |
| A2.6 | The first law | With no net force a body's velocity is unchanged, exactly: balanced forces sum to zero, and zero acceleration changes nothing. | `tier2_dynamics.particle.Particle.step` |
| A2.7 | Weight is mass times the field | In a uniform field g a body's weight is m g; the mass that feels the field is the mass that resists it, so every body falls at g, whatever its mass: Galileo's result, now derived where Tier 0 built it in (A0.14). | `tier2_dynamics.closed_form.weight` |
| A2.8 | Acceleration comes from the net force | A body with a mass has no acceleration of its own to set: its acceleration is what the forces on it give. | `tier2_dynamics.particle.Particle.a` |
| A2.9 | Forces come from outside | Every force on a body is given to it: a push, or a uniform field's pull. No force depends on where another body is, so bodies never act on one another (two-body interaction is Tier 4's and Tier 5's). | `tier2_dynamics.particle.Particle.apply_force` |
| A2.10 | The frame is inertial | Newton's laws hold in the frame positions are given in, which is itself not accelerating: a body's acceleration is the net force over its mass and nothing more, no fictitious force ever added. Re-opened in Tier 2: the scene may be read from a frame that accelerates, where the frame force -m A is counted (A2.20); it still steps in this one. Restated in Tier 10: the scene's frame is inertial, and turning coordinates are a choice of coordinates, and the scene never steps in them; read in them, a body at rest breaks the first law until the Coriolis and centrifugal terms are counted, which in a Lagrangian come from L itself (A10.12). | `tier2_dynamics.particle.Particle.step` |
| A2.11 | A body with a mass is moved by its forces | A body with a mass is Tier 2's particle: each step every force on it, its weight and its named forces, is applied to it for that step alone, and it is never given an acceleration, by an edit or a schedule. | `simulation.scene.Scene.step`, `simulation.scene.Scene.set_acceleration`, `simulation.scene.Scene.schedule_acceleration` |
| A2.12 | A force lasts until it is changed | A body's named force acts from the moment it is set, by hand or by a schedule, until it is changed or ended; set at the start it is part of the start, and Reset brings back the forces the body started with. | `simulation.scene.Scene.set_force`, `simulation.scene.Scene.schedule_force`, `simulation.scene.Scene._apply_due_changes`, `simulation.scene.Scene.reset` |
| A2.13 | The calculator follows a = F / m | For a body with a mass, each stretch of the calculator's motion has the acceleration its forces give, F / m, the forces summed from zero in the order the particle adds them, weight first; each change of a force begins a new stretch. | `simulation.scene.Scene._forces_on`, `simulation.scene.Scene._net_force`, `simulation.scene.Scene._acceleration` |
| A2.14 | One uniform field per scene | A scene has at most one uniform field g, a field of its environment, set, changed or taken away at any moment; every body with a mass registered to it weighs m g in it, and a body without a mass is not pulled: its acceleration is given. | `simulation.scene.Scene.set_gravity`, `simulation.scene.Scene._forces_on`, `simulation.scene.Scene.weight` |
| A2.15 | A push between two bodies is a pair | A push between two bodies is set, scheduled and ended as a pair: the force on one and its opposite on the other, under one name (Newton's third law, A2.18); with the third law turned off, the force on the first alone (A2.19). | `simulation.scene.Scene.set_force_pair`, `simulation.scene.Scene.schedule_force_pair` |
| A2.16 | A mass is chosen before a run | A body's mass may be chosen at the start; during a run it never changes (the spec's A2.1, held by the scene). | `simulation.scene.Scene.set_mass` |
| A2.17 | A mass needs vectors | Bodies with a mass, their forces and the field are vectors: they live in scenes of two or three axes; Tier 0's line has none. | `simulation.scene.Scene.add_body`, `simulation.scene.Scene.set_gravity` |
| A2.18 | The third law: every interaction is a pair | Every interaction between two bodies is a pair at one instant: the push the first gives the second and the push the second gives the first are equal and opposite, F_12 = -F_21, and so are their integrals over an instant, a collision's or a contact point's impulses. A push between two bodies, gravitation's pulls between two members, a collision and a contact point are each made as such a pair, one end the other's reaction, and one end of a push set as a pair is never changed alone. After every step each pair's sum must hold zero within its ranges, or the step fails naming the pair. Gravitation's pulls, a collision's impulses and a contact point's lie along one line; a push between two bodies may point anywhere, so it keeps the total momentum and may turn the pair about the origin. The law holds where action is instantaneous (the spec's A5): a contact, and Newton's gravitation, which acts at once across any distance. Between moving charges it fails (Tier 11a, A11.13): a charge moving at v makes a magnetic field (mu0 / 4 pi) q v x r / r^3, and the magnetic forces two moving charges give each other are unequal and off the line between them. Where a charge moves in another's magnetic field the scene withholds momentum and angular momentum (A11.17), and the forces are made as no pair; Tier 11c finds the missing momentum in the field. | `simulation.scene.Scene.set_force_pair`, `simulation.scene.Scene.schedule_force_pair`, `simulation.scene.Scene.interactions`, `simulation.scene.Scene.laws`, `simulation.interactions.Pairs.register`, `simulation.interactions.refuse_one_end`, `simulation.interactions.interactions`, `simulation.interactions.promises`, `simulation.scene.Collision`, `tier2_dynamics.pairs.reaction`, `tier2_dynamics.pairs.balanced`, `tier4_momentum.collisions.elastic`, `tier4_momentum.collisions.stuck`, `tier5_gravitation.fields.Gravitation.pair_force`, `tier5_gravitation.fields.Gravitation.forces`, `tier7_collision.solver.apply_impulse`, `simulation.charges.Charges.withheld` |
| A2.19 | The third law may be turned off | A scene may turn Newton's third law off for pushes between two bodies, before a run: a push set as a pair then acts on its first body alone, its reaction never made, a scheduled reaction included. Collisions, contacts and gravitation keep their pairs; the bend of A4.3 reaches a collision's and a contact point's. The step's check applies the bent law: a push carries no reaction on its second body, or the step fails. The environment no longer promises momentum, energy or angular momentum for the pair, and the Laws table says why: the two bodies' total momentum changes by the push's impulse. The switch is a bend of the scene's universe (A0.43): set_third_law(on) is bend("A2.19", on), and the Universe panel shows it. | `simulation.scene.Scene.set_third_law`, `simulation.scene.Scene.third_law`, `simulation.scene.Scene.remake_reactions`, `simulation.bends._third_law_withholds`, `simulation.scene.Scene.set_force_pair`, `simulation.scene.Scene.laws`, `simulation.scene.Scene._apply_due_changes`, `simulation.interactions.reaction_of`, `simulation.interactions.check`, `simulation.interactions.promises` |
| A2.20 | A frame that accelerates is read from the scene's own | The scene steps in its own frame, inertial (A2.10). It may be read from a frame riding a body with a mass: its origin at the body's centre X, its axes parallel to the scene's. There a body reads x' = x - X, v' = v - V and a' = a - A, and the first two laws hold once the frame force -m A is counted on every body. After every step, with the frame's forces counted, each body's a' less the forces counted over its mass must hold zero within its ranges, or the step fails. Uncounted, the readings show the laws failing wherever A is not zero. | `simulation.scene.Scene.set_frame`, `simulation.scene.Scene.set_fictitious_forces`, `simulation.scene.Scene.step`, `simulation.frames.observe`, `simulation.frames.check`, `simulation.readings.frame`, `tier2_dynamics.frames.seen`, `tier2_dynamics.frames.frame_force`, `tier2_dynamics.frames.unexplained`, `tier2_dynamics.frames.holds` |

The scene's frame is inertial, as Newton's laws require (A2.10), and the scene steps in it. A frame that accelerates is read from it, with the frame force counted there (A2.20); the particle's step still states A2.10 in code.

## Measured and logged

Runs of the presets and their variations (each figure is also checked by a test or an explainer):

| Run | Noticed at | Proven window | Calculator |
|---|---|---|---|
| 200 N for 2 s, dt = 10 ms: the car's 0.2 m/s / the cart's 10 m/s | 1.00 s / 1.01 s | 0.99 to 1.01 s / 0.99 to 1.01 s (cart x 4.8014 to 5.1006 m) | 1 s at 0.1 m / 1 s at 5 m; 20 and 0.4 m/s at 3 s, 40 and 0.8 m along |
| 1 kg under 5 N: 10 m/s | 2.00 s | 1.99 to 2.01 s (x 9.8007 to 10.1003 m) | 2 s at 10 m |
| 10 g, 2 kg and 10 kg from 20 m on the Earth, dt = 1 ms | 2.019 s, all three | 2.018 to 2.020 s; heights equal to 3·10⁻¹² m at every step | 2.01823 s |
| The same, dt = 10 ms | 2.03 s, all three | 2.01 to 2.03 s | 2.01823 s |
| Cannonball pushed for 1 ms: top / landing; the launched ball's landing | 1.441 s / 2.881 s / 2.882 s | 1.440 to 1.441 s (x 20.3435 to 20.3717 m, y 10.1619 to 10.1902 m) / 2.878 to 2.882 s (x 40.6798 to 40.7505 m) / 2.880 to 2.883 s (x 40.7294 to 40.7718 m) | 1.44010 s at (20.359, 10.176) m / 2.87971 s at 40.718 m / 2.88021 s at 40.732 m |
| Sled, a rope let go at 5 s: 4 m/s | 6.00 s | 5.99 to 6.01 s (x 12.9403 to 13.0401 m) | 6 s at 13 m |
| Box under 3 N east and 4 N north: x = 6 m, y = 8 m | 2.01 s | 1.99 to 2.02 s (x 5.8804 to 6.1206 m, y 7.8405 to 8.1609 m) | 2 s at (6, 8) m |
| Tug of war: 1 m/s / 10 m | 5.00 s / 10.01 s | 4.99 to 5.01 s / 9.99 to 10.02 s (x 9.96 to 10.04 m) | 5 s / 10 s; the two crates bit for bit equal |
| Skaters pushing apart: −1 and 0.5 m/s | 0.25 s | 0.24 to 0.26 s | 0.25 s at −0.125 and 1.0625 m; −2 and +1 m/s after 0.5 s |
| Skaters on a rope: the meeting | 4.72 s | 4.71 to 4.73 s (x 6.6270 to 6.7119 m and 6.6441 to 6.6865 m) | 4.714045 s at 6.6667 m |
| Crate on the Moon: 5 m/s / the landings | 1.001 s / 2.482 s | 1.000 to 1.001 s / 2.481 to 2.483 s (x 15.3760 to 15.4132 m) | 1 s / 2.48130 s at 15.392 m |
| 0.1 kg and 10 kg launched at 20 m/s and 45° | 2.882 s, both | 2.880 to 2.883 s (x 40.7293 to 40.7717 m) | 2.88021 s at 40.732 m |
| 1 N of wind on 0.5 kg and 5 kg | 2.019 s, both | 2.018 to 2.020 s (x 4.0683 to 4.0804 m and 0.40683 to 0.40804 m) | 2.01823 s at 4.0733 and 0.40733 m |
| 1 N crosswind on a 0.45 kg kick (three axes) | 2.882 s | 2.880 to 2.883 s (z 9.2096 to 9.2352 m) | 2.88021 s at (40.732, 0, 9.2173) m |
| Model rocket, dt = 10 ms: 30.36 m up / top / 30.36 m down / landing | 2.01 / 5.10 / 8.19 / 9.07 s | 2.00 to 2.02 / 5.09 to 5.10 (y 76.9852 to 77.5936 m) / 8.17 to 8.21 / 9.05 to 9.08 s | 2.00001 / 5.09156 s at 77.289 m / 8.18311 / 9.05904 s |
| Drone, rotors set to its weight at 10 m: 2.5 m/s | 3.000 s | 2.999 to 3.000 s (y 11.2450 to 11.2500 m) | 3 s at 11.25 m; at 6 s 25 m up at 5.00007 m/s |
| Docking: 2.5 m/s / 100 m / 2.5 m/s | 5.01 / 25.01 / 35.00 s | 4.99 to 5.01 / 24.99 to 25.02 / 34.99 to 35.01 s | 5 / 25 / 35 s; at rest 150 m on at 40 s |

Euler's declared error is the true error under a constant force, as it was under a constant acceleration: the cart is 1.225 ± 0.025 m along at 0.5 s against the calculator's 1.25 m. Once a force stops, the error stops growing: the cart is 0.1 m behind from 2 s on, its range 0.1 m. A force reversed undoes it: the docking spacecraft lags 0.025 m through its first burn and leads by as much through its second, and comes to rest at 150 ± 0.05 m against the calculator's 150 m. A velocity under no net force carries no error at all: the puck's 3 m/s and the balanced sled's 2 m/s have ranges of exactly zero. A push lasting one step gives its velocity change exactly, but Euler moves the body through that step at the velocity it began with: the cannonball stays at the origin through its push, 1 cm behind the calculator, and declares exactly that 1 cm.

Cost on this machine: a step of a two-axis Tier 2 particle under one force about 37 µs, of a three-axis one about 51 µs, against 25 µs for Tier 1's two-axis particle. In the Earth's real pull a step costs about five times as much: in the cloud container of 2026-10-06, under load, a docking step took 0.21 ms of CPU and a model rocket step 1.0 ms. The heaviest presets are now the model rocket (9060 steps, 9.3 s of CPU there) and the crosswind kick (2882 steps of two three-axis bodies, 8.6 s).

### A defect, found here and fixed in Tier 0

A drone hovering, its rotors' thrust balancing its weight, could not be stepped at first. Neither 9.8 nor 19.6 has an exact binary64 value, so a 2 kg body's weight in (0, −9.8) m/s², plus a thrust of (0, 19.6) N, sums to (0, 0) ± 3.6·10⁻¹⁵ N: zero, with a range on both sides of zero. Euler's truncation bound ½·|a|·dt² then had a range reaching below zero, and `Quantity.widened_by` refused it with `ValueError: an error bound cannot be negative`; Tier 0's `Particle1D` failed alike. The fix, a logged re-opening of Tier 0 (`tier0.md`, Re-openings, item 3), lets `widened_by` refuse only a bound surely below zero and widen by the bound's upper end. `HOVER`, its rotors now set to its weight in the Earth's real pull, hovers at 10 m to within 1.2·10⁻⁷ m, the range of the Earth's G M, climbs, and climbs on at 5 m/s, its 2.5 m/s event validated at 3 s. While it hovers the calculator declines to say when that velocity is reached, since the acceleration may be zero within its range (A0.11), and logs that it cannot answer.

### Measured data

Presets set Tier 2's laws beside what was measured (`simulation/datasets/falling.py`, `collisions.py`, `moon_gravity.py`; A0.40).

Heavy and light fall together. [Heavy and light fall together](preset:MASSES_FALL_TOGETHER) reads the Eötvös ratio η = 2 |a₁ − a₂| / |a₁ + a₂| of its marble and its 10 kg ball, each body's weight over its mass and the pull at its place: Newton's law gives 0, to the float's rounding. Beside it stand two measurements. Newton hung equal weights of gold and of wood, and of seven other substances, in two equal boxes on threads of 11 feet, and saw them swing together; a difference "less than the thousandth part of the whole" would have shown (Principia, 1729, Book III, Proposition VI): an upper limit of 0.001, with no stated confidence. MICROSCOPE let a platinum mass of 0.401706 kg and a titanium mass of 0.300939 kg fall together round the Earth for two and a half years and found η = (−1.5 ± 2.3 stat ± 1.5 syst) × 10⁻¹⁵ (Touboul et al., Phys. Rev. Lett. 129, 121102, 2022; the masses from Table I of the 2017 letter), 2.75 × 10⁻¹⁵ the two added in quadrature. Newton's 0 is allowed by the pendulums and agrees with MICROSCOPE at 0.55σ. Aristotle's rule, read as a fall in proportion to weight, gives the pendulums' equal weights equal falls, so the pendulums cannot tell the two laws apart; MICROSCOPE's unequal masses it gives η = 0.2868, which disagrees by 10¹⁴σ.

The third law. Newton let pendulums of ten feet swing into one another after descents of 8, 12 and 16 feet and found the changes of motion equal and opposite "without an error of 3 inches" (the Scholium after the Laws). Read as a share of the least descent, 3 inches in 8 feet, it bounds the changes' imbalance |Δp₁ + Δp₂| / |Δp₁| below 1/32; the reading is this dataset's, and Newton states no confidence. [Skaters push apart](preset:SKATERS_PUSH_APART) gives 0 and is allowed; with the third law off, [the same push](preset:SKATERS_WITHOUT_THE_THIRD_LAW) gives 1 and [the pair that pushes itself](preset:PAIR_PUSHES_ITSELF) 2, both excluded. Before a run the share is read from the forces, after it from the changes of motion.

The Moon's pull. [A crate on the Moon](preset:CRATE_ON_THE_MOON) sets the pull of the Moon's sphere beside Apollo 17's traverse gravimeter (`simulation/datasets/moon_gravity.py`; A0.40). The gravimeter's reading at the lunar module's site, tied to a known gravity on the Earth, was 162 694.6 mgal with "an uncertainty of +-5 mgal" (M. Talwani and others, "Traverse Gravimeter Experiment", Apollo 17 Preliminary Science Report, NASA SP-330, 1973, chapter 13; the report's text read in the PDF at the Washington University PDS Geosciences node), 1.626946 m/s² with σ = 5 × 10⁻⁵ m/s²; the kind of uncertainty is unstated and is read as a standard one. A second value after the third moonwalk, 162 701.5 mgal, the authors do not adopt. G M/r² for the engine's G M and mean radius gives 1.62421 m/s² at the mean sphere. The lunar module stood 2626.1 ± 4.9 m below that sphere: its distance from the Moon's centre of mass is 1,734,773.9 m (I. Haase and others, *Earth and Space Science* 6, 59 to 95, 2019, Table 3, row LM, from a terrain model tied to the Lunar Orbiter Laser Altimeter; the radius's σ, 1.64 m, combines the paper's 1 m altimeter accuracy and 1.3 m terrain scatter in quadrature, and the range spans 3σ). The report's own free-air gradient, 2 g/r = 0.19 mgal/m (the report prints two digits, so the range is half a unit either side, 0.185 to 0.195 mgal/m; the unrounded 2 G M/r³ is 0.1865 mgal/m, inside it), carries the pull to the site: 1.62921 m/s². The range, 1.62902 to 1.62939 m/s², adds the gradient's curvature (g x² (3 − 2x)/(1 − x)², x the depth over the radius, 1.1 × 10⁻⁵ m/s²) and the planet's turning left out. The measurement lies 2.26 × 10⁻³ m/s² below the nominal pull, 45.2σ, and 41.5σ from the nearest value the range allows: disagrees. The 0.14 percent between them is what a sphere leaves out, the Moon's mass anomalies and flattening (A5.27); no source for their separate sizes is read. An earlier version of this row widened the range by relief figures quoted from memory; it is withdrawn.

## Deliberately left out

- The normal force, a floor, and anything resting on anything: contact is Tiers 7 and 8. A body in a field always falls; y = 0 is a level that stops no body (A0.31). So there is no scale reading, no apparent weight in an elevator (MIT 8.01, Lecture 7), and no pushing a crate along the ground: on the Moon the pushed crate falls as it goes.
- Inclines, friction and tension (MIT 8.01, Lectures 7 and 8): Tier 8 (constraints, joints, friction; its scenario is a block on an inclined plane). A rope here is a given force; no constraint works out a tension.
- Drag, a force that depends on the body's speed through the air: no tier of the spec names it; Tier 9 brings damping, a velocity-dependent force in its oscillators. A "wind" here is the spec's constant force.
- Contact and collisions: Tiers 4 and 7. The billiard balls of the trigger pass through each other.
- Gravitation between bodies, F = G m₁m₂/r²: Tier 5. A body's weight here comes from a uniform field the scene is given (A2.9).
- Circular motion and the centripetal force (MIT 8.01, Lecture 5): a force that turns with the body, which no constant force or field gives.
- Springs, F = −kx: Tier 9.
- Energy, work and momentum as named concepts: Tiers 3 and 4. They appear in these notes only as products a later tier will name.
- More than one uniform field: a scene has one (A2.14). A field that changes mid-run was refused when Tier 2 closed; Tier 5's environment allows it (A5.15).
- A mass that changes, such as a rocket burning its fuel: A2.1, relaxed only at Tier 13b.

## Departures from the spec

1. Mass in Tier 0's `Dimension`. The spec says no units library before Tier 9; the user's standing rule puts a units algebra in from Tier 0. Tier 1's trigger needs kilograms, so Tier 0's dimension gains a mass exponent, as a logged re-opening (`tier0.md`, *Re-openings*, item 2). The kilogram and the newton are named in Tier 2's package, so Tier 0's code carries only the exponent.
2. Tier 2's own `Particle`. The spec adds `mass` to `Particle`. Tier 1 is closed, so its `Particle` does not change: Tier 2's is a subclass that adds the mass and the force accumulator and reuses Tier 1's step bit for bit.
3. Forces in two or three axes. The spec's `apply_force(f: Vector2)` takes a force of the body's own number of axes, two or three, by Assumption A1.2.
4. One field per scene. The spec's "known, externally-specified force field" is, in the scene, at most one uniform field (A2.14), chosen before a run when Tier 2 closed and changed at any moment since Tier 5 (A5.15). Other constant forces, a wind or a thrust, are named forces on single bodies.
5. The third law lives in the scene. The engine has no interaction (A2.9), so it cannot produce a reaction. The scene encodes the third law as pairs set, scheduled and ended together (A2.15).
6. Named forces last. The engine's forces act for one step (A2.5), as the spec says. The scene's named forces last until changed (A2.12): the scene applies them again every step, A2.5's "applied again each step", done for the author.
7. Presets, readings and the sandbox at Tier 2, as at Tiers 0 and 1: by the user's instruction, every scenario the tier covers is simulatable.

## The trigger to leave

`tests/test_tier2_billiards.py`: a 0.17 kg ball rolls at 2 m/s along a frictionless table at an identical ball 1 m away, at rest. On a real table the first stops dead at the contact and the second leaves at 2 m/s. Tier 2 can move each ball under any force it is given, but nothing in it says what happens where they touch. A particle has no size, so they never touch; no force arises between them, since every force comes from outside (A2.9); and there is no momentum to share and no impulse to share it with. The first ball passes straight through the second and rolls on at 2 m/s, and the second never moves. The test asks Tier 2 for the second ball's 2 m/s, fails with Tier 2's vocabulary on that assertion, and is marked as an expected failure, strictly: the lasting record of Tier 2's limit. Momentum and collisions are Tier 4's.

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 6, "Newton's First, Second, and Third Laws" (its recording is titled "Newton's Laws"): the first law and inertial frames; F = ma as a vector relationship, with the unit kg·m/s²; the same pull of a stretched spring on a ten times larger mass giving a ten times lower acceleration; the gravitational force m g, ten times larger on ten times the mass; a hand holding a ball still with a force equal to m g; contact forces as pairs, the recoil of a gun, the jet action of a balloon. Lecture 7, "Weight, Perceived Gravity, and Weightlessness" (spelled "Weightlessnes" on the course page; its recording, "Weight - Perceived Gravity - Weightlessness Free Fall - Zero Gravity in Orbit (misnomer)"): weight as what a scale reads, and weightlessness in free fall. Lecture 8, "Frictional Forces" (its recording, "Friction"): the normal force, friction and inclines, shown there and left to Tier 8 here. The spec's range for Tier 2 runs to Lecture 9, "Review of Lectures 1 through 5" (its recording, "Exam Review"), which reviews scaling, the scalar product and circular motion and holds nothing Tier 2 uses. The course pages are mirrored at opencw.aprende.org/courses/physics/8-01-physics-i-classical-mechanics-fall-1999/video-lectures/ and the recordings are at archive.org/details/MIT8.01F99.
- Isaac Newton, *Philosophiæ Naturalis Principia Mathematica* (1687), translated by Andrew Motte as *The Mathematical Principles of Natural Philosophy* (1729). Definitions: Definition I, the quantity of matter, "known by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums"; Definition III, the *vis insita* or *vis inertiæ*. Axioms, or Laws of Motion: Laws I, II and III, quoted above, and Corollary I, the parallelogram of forces. (Transcribed at en.wikisource.org, *The Mathematical Principles of Natural Philosophy (1729)*.)
- Daniel Shiffman, *The Nature of Code* (2024 edition), Chapter 2, "Forces" (natureofcode.com/forces/): Newton's laws, "Weight vs. Mass", "Force Accumulation" (the forces summed, and the acceleration cleared before each update), "Factoring In Mass", and a wind and gravity applied to bodies of different mass, gravity scaled by the mass so that its effect cancels. The same build as Tier 2's, in JavaScript.
- Bureau International des Poids et Mesures, *The International System of Units (SI Brochure)*, 9th edition (2019): "The kilogram, symbol kg, is the SI unit of mass. It is defined by taking the fixed numerical value of the Planck constant h to be 6.626 070 15 × 10⁻³⁴ when expressed in the unit J s, which is equal to kg m² s⁻¹, where the metre and the second are defined in terms of c and Δν_Cs" (quoted from bipm.org/en/si-base-units/kilogram).
- NASA Space Science Data Coordinated Archive, *Moon Fact Sheet* (nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html): surface gravity 1.62 m/s², the field of the crate on the Moon.
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y'=f(x,y)": the forward Euler step, reused unchanged from Tiers 0 and 1.

## Re-openings

Tier 2 is closed. Each change made to it since is logged here, in a commit of its own.

1. The third law, registered and checked (2026-10-06, Newton's laws made explicit). The third law was kept by construction: `set_force_pair` set a force and its negative (A2.15), Tier 4's closed forms, Tier 5's pairs and Tier 7's impulses each gave both bodies their shares. No assumption stated it, and a broken pair would have been caught only by the momentum check, the law table's A5.16, and only where momentum was promised. A2.18 now states it, with its domain; `engine/tier2_dynamics/pairs.py` makes a reaction and sums a pair; each place an interaction is made cites A2.18 on the line; and `simulation/interactions.py` lists every pair after every step and fails the step on one whose sum is not zero within its ranges. One end of a push set as a pair is refused when set alone. A scene whose named forces are all pairs now promises momentum. Departure 5 above, "the third law lives in the scene", is the state before this re-opening.
2. The third law switched off (2026-10-06, Newton's laws made explicit). A2.18 made every interaction a pair, with no way to see what the pair does. A2.19 adds the switch, `Scene.set_third_law`, chosen before a run and a box in the toolbar: a push set as a pair then acts on its first body alone. The check on A2.18's line changes with it: `simulation.interactions.check` now requires that a push carry no reaction while the law is off, and `promises` withdraws momentum, energy and angular momentum with the reason. Presets: [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW), [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF).
3. A frame that accelerates (2026-10-06, Newton's laws made explicit). A2.10 said the frame is inertial and nothing could read the scene from any other. A2.20 keeps the stepping in the scene's frame and adds frames read from it, riding a body: `engine/tier2_dynamics/frames.py` (the place, velocity and acceleration seen, the frame force −m A, what the counted forces leave unexplained), `simulation/frames.py` (every body's row, and the check after every step), `Scene.set_frame`, `Scene.set_fictitious_forces`, the Frame tab. A2.10's statement now names the re-opening. Preset: [An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR).

4. The third law fails between moving charges, stated (2026-10-06, Tier 11a). A2.18 said the two forces between moving charges are unequal and left the case to Tier 11c. Tier 11a computes them. A charge moving at v makes the magnetic field B = (μ₀/4π) q v × r̂/r² at a place r̂ r away. Feynman's example (*Lectures* Vol. II, ch. 26): q₂ = 1 μC at the origin moving along y at 10⁶ m/s, q₁ = 1 μC at (−1, 0) m moving along x at 10⁶ m/s, toward q₂. q₁'s field at q₂ is zero, since v₁ points along the line between them; q₂'s field at q₁ points across the plane, and q₁ feels k q₁ q₂ β₁ β₂/d² = 8.98755 × 10⁻³ N × 1.1127 × 10⁻⁵ = 1.0001 × 10⁻⁷ N along −y. One force is zero and the other is not, and neither lies along the line. The scene makes these forces as no pair. Where a charge moves in another's magnetic field (`Scene.set_magnetism_between_charges`), it withholds momentum and angular momentum and names A11.13 (`simulation.charges.Charges.withheld`, which cites A2.18). The statement of A2.18 now says so; Tier 11c finds the missing momentum in the field (`tests/test_simulation_charges.py::test_two_moving_charges_feel_magnetic_forces_that_are_no_pair`).
5. The third law, a bend of the universe (2026-10-06, the alternate universes). A2.19's switch was a flag of its own on the scene, `_third_law`, outside the universe that every other bent rule lives in (A0.43). It is now the bend of A2.19 registered in `simulation/bends.py`, a switch whose value in our universe is on. `scene.set_third_law(on)` keeps its refusal after a run and is otherwise `scene.bend("A2.19", on)`; `scene.third_law` reads `scene.rule("A2.19")`. The bend's `changed` remakes or takes away each pair's reaction (`Scene.remake_reactions`), and its `withholds` gives the Laws table momentum, energy and angular momentum, each reason ending "(A2.19 bent)", where the scene's named forces are all pairs. The Universe panel shows the switch beside the other bends, and the Assumptions panel colours A2.19 purple while it is off. The flag is gone, so no line still reads the old rule: the step's pair check, the scheduled reaction and the laws all read the universe.
6. The frame is inertial; turning coordinates are a choice of coordinates (2026-10-07, Tier 10). Tier 10 writes systems in coordinates that turn with a turntable or with the ground of a turning planet: Foucault's pendulum and the eastward fall. A2.10 said the frame is inertial and said nothing of such coordinates, so a reader could take them for a frame the scene steps in. A2.10's statement now says the scene steps in its own inertial frame and turning coordinates are only a way of naming places, whose Coriolis and centrifugal terms come from L (A10.12). The check that can fail is `frames.unexplained`, which now cites A2.10 on its line: a 3 kg body at rest at (2, 0) m, read in axes turning at 0.5 rad/s, moves on a circle with no force counted, so the first law fails there; counting m Ω² x′ and −2 m Ω k × v′ leaves nothing unexplained within the ranges (`tests/test_tier2_dynamics.py::test_a_body_at_rest_read_in_turning_coordinates_breaks_the_first_law_until_its_terms_count`).

7. Masses of either sign, a bend of the universe (2026-10-07, the alternate universes). A2.2 refused every mass that is not surely positive, on the line of `closed_form.checked_mass`, and no scene could ask what a negative mass would do. The check now reads the universe: `checked_mass(mass, signs)` takes `"positive"`, our universe's rule and the default, or `"either"`, which takes a mass surely nonzero of either sign; a range that holds zero is refused in every universe, since 1/m must exist. `acceleration`, `weight`, Tier 3's `kinetic` and Tier 4's `momentum.of` and `total_momentum` take the same argument, and `Particle(signs)` steps with it. The scene and its readings pass `scene.rule("A2.2")` on every line that checks a mass of a body with one. `simulation/bends.py` registers the bend; our universe's rule is refused while the scene holds a negative mass, and `bends.negative_mass_reach` refuses a step where a negative mass has a radius or a shape, or meets springs, charges, joints, a frame or relativity, whose checks keep masses positive. The bend withdraws no law: gravitation's forces stay a pair, so momentum, energy and angular momentum are still promised and checked. Preset, in Tier 5's lesson since the chase needs gravitation between bodies: [A negative mass chases a positive one](preset:NEGATIVE_MASS_RUNAWAY), its fall set beside ALPHA-g's antihydrogen.
