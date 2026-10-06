# Tier 5: gravitation between bodies, forces from potentials, and real integrators

Tier 3 closed on a measured failure. A 1 kg ball dropped from 490 m and stepped every 0.1 s by forward Euler had 48.02 J more mechanical energy after 10 s than it started with, and 480.2 J more after 100 s: the integrator, Tier 0's, adds energy at every step. Tier 4 closed on bodies that act on one another only when they touch. Tier 5 answers both. It adds the first force that depends on where another body is, Newton's gravitation, and with it two integrators that keep an orbit: symplectic Euler and velocity Verlet. Under velocity Verlet the falling ball keeps its 4802 J to rounding; a satellite circles the Earth three times on its circle; Mercury runs its ellipse; three equal bodies chase one another round a figure eight.

The mathematics is Newton's constant with its measured range, the force law and its potential, a force derived exactly from its potential by differentiating in the engine's own arithmetic, and three integrators with the truncation each leaves out (`engine/tier5_gravitation/`). The physics is universal gravitation, Kepler's laws, escape, and the many-body problem, which has no closed form. The simulation steps every body with a mass by the integrator a scene chooses, lets the bodies pull one another when the scene asks, and, where no closed form exists to check each body against, checks the system's momentum and energy (`simulation/scene.py`, `simulation/readings.py`, the sandbox's toolbar and Energy tab).

## Scope

**In.** Newton's law of universal gravitation, F = G m₁ m₂ / r², along the line between two bodies, equal and opposite. Its potential energy, −G m₁ m₂ / r, and the force as the potential's negative gradient. The many-body sum of pulls, every pair. Three integrators: forward Euler kept as the known-bad baseline, symplectic Euler and velocity Verlet. The two-body orbits Kepler described, and the three-body motion no formula gives.

**Forbidden at this tier** (spec, Tier 5). A step that adapts to the motion. Orientation, spin and torque: the trigger to leave.

**Trigger to leave.** An elongated asteroid tumbling past a planet has its spin changed by the difference of the pulls on its two ends; Tier 5's bodies are points with no orientation (`tests/test_tier5_tumbling_asteroid.py`, see *The trigger to leave*).

## The mathematics

### G, measured

Newton's constant is a measurement. The engine holds CODATA 2018's value, G = 6.67430 × 10⁻¹¹ m³ kg⁻¹ s⁻², with its standard uncertainty, 0.00015 × 10⁻¹¹, as its range (A5.2). Every gravitational force and energy carries that range, 22 parts per million, beside its rounding. Its dimension is length³ / (mass time²), and the units algebra checks it: G m₁ m₂ / r² comes out in newtons.

### The force and its potential

Two bodies at x₁ and x₂ attract each other along the line between them (A5.3):

F on 1 = −G m₁ m₂ (x₁ − x₂) / |x₁ − x₂|³,  F on 2 = −F on 1.

Its size is G m₁ m₂ / r². The Earth pulls the Moon with 1.9805 × 10²⁰ N, and a 1 t ball pulls another 1 m away with 6.674 × 10⁻⁵ N. The acceleration a body is given does not depend on its own mass: G m₂ / r² toward the other, 9.82 m/s² at the Earth's surface.

The force comes from a potential energy, U = −G m₁ m₂ / r, zero at infinite separation and negative everywhere else. A force that comes from a potential is its negative gradient, F = −∇U (A5.4). The engine derives it exactly. A **dual number** a + bε, with ε² = 0, carries a value and its derivative together: (a + bε)(c + dε) = ac + (ad + bc)ε, and every function applied to it applies the chain rule on the way. Evaluating U at x + ε e for each axis e gives U and ∂U/∂x along e in one pass, in the engine's interval arithmetic, with no difference quotient and no step to choose (`potential.Dual`, `potential.force_from`). The force so derived agrees with the force law within ranges, and the uniform field's potential, −m g · x, gives back the weight m g.

### Three integrators

Each steps every body together, from all their positions at once (A5.5). With a(x) the accelerations the positions give:

- **Forward Euler**, Tier 0's: x ← x + v dt, then v ← v + a(x) dt. Kept as the known-bad baseline.
- **Symplectic Euler**: v ← v + a(x) dt, then x ← x + v dt, with the new velocity. The same two lines in the other order.
- **Velocity Verlet**: x ← x + v dt + ½ a(x) dt², then v ← v + ½ (a(x) + a(x_new)) dt. Second order: halving the step quarters its error.

Under a constant acceleration Verlet's two lines are the exact motion. Forward Euler falls short by ½ a dt² each step and symplectic Euler runs ahead by as much, so after a time t forward Euler's ball is ½ g t dt above the true one and symplectic Euler's ½ g t dt below it; their energies are off by ½ m g² t dt either way.

### What each step leaves out

Where the acceleration is the same everywhere, a uniform field, the truncation is known exactly: ½ |a| dt² on the position for either Euler, nothing for Verlet. It is declared in the ranges, as at Tier 0 (A5.6).

Where the acceleration depends on position, no simple bound holds the truth through an orbit: a box of possible positions carried through the forces grows by a factor of about e^(2π) a turn. The engine estimates the error instead. It carries a shadow of the bodies, stepped from the same start at half the step, and after each step declares the gap between the full-step run and the shadow, times 2ᵖ/(2ᵖ − 1) for an integrator of order p, as the full-step run's global error (Richardson's estimate). The estimate compounds through the forces as the error does. It is an estimate: where a closed form exists, as for a body circling a fixed mass, the engine's tests check that the declared range holds the true circle (`tests/test_tier5_gravitation.py`). Forward Euler's estimate grows with its spiral until the ranges cannot say where the body is, and then the engine refuses to state the energy (A0.11).

### Kepler's laws, from Newton's

For two bodies the motion has a closed form, and the presets check the simulation against it:

- A **circular orbit** of radius r about a mass M has speed v = √(GM/r) and period T = 2π √(r³/GM). A satellite 765 km up, r = 7136.57 km, moves at 7473.4 m/s and goes round in 6000 s.
- An **ellipse** keeps r v the same at its nearest and farthest points (the second law, equal areas in equal times) and has a period set by its semi-major axis a, T = 2π √(a³/GM) (the third law). Mercury at 46.0 million km and 58.98 km/s swings out to 69.8 million km at 38.9 km/s in 44 days.
- Its **energy** is −GMm/2a, and a body **escapes** when its energy is zero or more: from the Earth's surface, at √(2GM/R) = 11 186 m/s.
- For two bodies of comparable mass M is the total mass, and each body circles their centre of mass.
- A body falling straight in from rest at r₀ follows a degenerate ellipse: it reaches r after √(r₀³/2GM) [√(x(1 − x)) + arccos √x], with x = r/r₀.

For three or more bodies no such formula exists. That fact, the spec notes, is what makes numerical integration necessary.

## The physics

**Universal gravitation.** Every mass attracts every other, along the line between them, with a force in proportion to both masses and to the inverse square of their distance (Newton, *Principia*, Book III). The same law holds a satellite in orbit, keeps Mercury on its ellipse, binds two stars to each other, and pulls two lead balls together as they fall, by a seventh of a micrometre in 2 s.

**Momentum and energy in a gravitating system.** The pulls come in equal and opposite pairs, so an isolated system's total momentum is kept, and its centre of mass moves steadily: the Earth and the Moon drift on together at 12.44 m/s while the Earth swings round a point 4670 km from its centre. The force comes from a potential, so the system's mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, is kept too.

**Why the integrator matters.** An orbit tests an integrator the way a long fall does not. Forward Euler's error in an orbit feeds on itself: each step's excess energy moves the satellite outward, where the next step adds more, and in three turns its energy goes from −27.93 GJ to −13.31 GJ. Symplectic Euler and Verlet are symplectic: each step is an exact motion of a slightly different system, near the real one, so their energy oscillates about its true value and does not drift, however long the run. The integrator's character, more than its order, decides whether an orbit survives.

## The simulation

**The integrator** is the scene's choice before a run (A5.7): `set_integrator("explicit euler")`, the default, `"symplectic euler"` or `"velocity verlet"`; in the sandbox, the scene toolbar's *Forward Euler*, *Symplectic Euler* or *Velocity Verlet*. Every body with a mass is then stepped by the engine's World, all together. Under a uniform field and named forces alone, the calculator still follows each body in closed form, and every step is checked as before: a ball falling 100 s under Verlet passes every check.

**Gravitation between bodies** is the scene's choice before a run too (A5.8): `set_gravitation(True)`, or the toolbar's *gravitation between bodies*. Every body with a mass then pulls every other, beside the scene's field and its named forces. Each pull is a force on the body (`Scene.pulls`), drawn dashed in the views and listed in the Inspector, and the net force includes them.

**No calculator under gravitation** (A5.9). Bodies pulling one another have no closed-form motion the scene can follow, so they are not checked against a calculator: their calculator columns read "none", their events are undetermined, and their ranges are the World's estimates. The acceleration read for such a body is the one the World's next step applies, from the bodies' nominal places. A copy of the scene, made to run ahead and close an event's window, carries its own World.

**The system is checked instead** (A5.10). `readings.system(scene)` gives the bodies with a mass as one system: their total momentum and their mechanical energy now, each beside its start and whether it is kept within its range, and the run's own nominal energy beside its start, for when the ranges are too wide to decide. `readings.system_history` gives the energies at every recorded step for the Energy graph. In the sandbox the system's line sits beneath the clock in the Readings, and under gravitation the Energy tab reads the system; the Error tab says why it has no error to show.

**The presets** (`simulation/presets/tier5.py`, and `simulation/presets/tier5_surface.py` for the fourteenth), each built by the Scene's public calls alone, each with an explainer whose numbers were read from a run of it:

1. [Verlet keeps the ball's energy](preset:VERLET_ENERGY_KEPT): Tier 3's trigger answered
2. [Symplectic Euler drops a ball](preset:SYMPLECTIC_FALL)
3. [A satellite under velocity Verlet](preset:SATELLITE_VERLET): the spec's first scenario
4. [A satellite under symplectic Euler](preset:SATELLITE_SYMPLECTIC)
5. [A satellite under forward Euler](preset:SATELLITE_EULER): the spec's second, the known-bad baseline
6. [Mercury's ellipse](preset:MERCURY_ELLIPSE)
7. [Escape speed](preset:ESCAPE_SPEED)
8. [Binary stars](preset:BINARY_STARS)
9. [The Earth and the Moon](preset:EARTH_AND_MOON)
10. [Three bodies on a figure eight](preset:FIGURE_EIGHT): the spec's third, many bodies with no closed form
11. [A fall from the Moon's distance](preset:FALL_FROM_THE_MOONS_DISTANCE)
12. [Two balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL)
13. [An orbit-raising burn](preset:ORBIT_RAISING_BURN)
14. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON): the uniform field beside the Newton's law it stands in for

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| A long fall's energy kept by an integrator exact under a constant force | Tier 3's trigger; A5.5 | `VERLET_ENERGY_KEPT` |
| Symplectic Euler's error under a constant force, declared | A5.5, A5.6 | `SYMPLECTIC_FALL` |
| A circular orbit kept for several turns | the spec's first Tier 5 scenario | `SATELLITE_VERLET` |
| Energy oscillating without drift | the spec's second | `SATELLITE_SYMPLECTIC` |
| Forward Euler spiralling outward, energy gained every turn | the spec's second | `SATELLITE_EULER` |
| An ellipse: Kepler's first, second and third laws | two-body closed form | `MERCURY_ELLIPSE` |
| Escape, and a bound climb that turns back | energy | `ESCAPE_SPEED` |
| Two comparable masses circling their centre | two-body problem | `BINARY_STARS`, `EARTH_AND_MOON` |
| The centre of mass drifting steadily | A4.3 with gravitation | `EARTH_AND_MOON` |
| Three bodies, no closed form | the spec's third | `FIGURE_EIGHT` |
| A radial fall, slow and then fast | degenerate ellipse | `FALL_FROM_THE_MOONS_DISTANCE` |
| Gravitation between ordinary bodies beside a uniform field | A5.3 with Tier 2's field | `BALLS_PULL_AS_THEY_FALL` |
| A named force under gravitation: thrust changes an orbit | Tier 2's forces with A5.3 | `ORBIT_RAISING_BURN` |
| The uniform field as Newton's law to first order in h / R | A5.21 | `UNIFORM_FIELD_FROM_NEWTON` |

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check it. The registries in `engine/tier5_gravitation/assumptions.py` and `simulation/assumptions.py` (`TIER5_ASSUMPTIONS`) are authoritative. A5.1 is the spec's Foundational Assumptions Registry entry that first holds here. The assumptions of Tiers 0 to 4 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| **A5.1** | Forces act instantly at a distance | A body's gravitational pull on another depends on where the other is at the same moment, however far apart they are: the force has no speed and no delay. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.integrators.mutual_gravitation` |
| **A5.2** | G is a measured constant | Newton's constant is CODATA 2018's 6.67430e-11 m^3 kg^-1 s^-2, its range CODATA's standard uncertainty: a measurement's range, carried into every gravitational force and energy. | `tier5_gravitation.units` |
| **A5.3** | Gravitation is G m1 m2 over r squared | Two bodies attract each other along the line between them with a force of size G m1 m2 / r^2, equal and opposite: the first force that depends on where another body is. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.gravity.force` |
| **A5.4** | A force is the negative gradient of its potential | A force that comes from a potential energy U is -grad U; the engine derives it exactly, by differentiating U forward in its own interval arithmetic, with no difference quotient and no step to choose. | `tier5_gravitation.potential.force_from`, `tier5_gravitation.gravity.potential_energy` |
| **A5.5** | Three integrators, one of them known bad | A World steps its bodies together by explicit Euler, Tier 0's, kept as the known-bad baseline; by symplectic Euler, whose energy in an orbit oscillates without drifting; or by velocity Verlet, second order and exact under a constant acceleration. | `tier5_gravitation.integrators.World`, `tier5_gravitation.integrators.World._advance` |
| **A5.6** | Truncation proven where it can be, estimated where it cannot | Under a uniform field a step's truncation is known exactly and declared in the ranges. Under forces that depend on position it is estimated: a shadow run at half the step is carried beside the full-step run, and their gap, times 2^p / (2^p - 1) for an integrator of order p, is declared as the full-step run's global error. An estimate's range may miss the truth; the closed-form orbit checks whether it does. | `tier5_gravitation.integrators.World._proven_truncation`, `tier5_gravitation.integrators.World._estimated_step`, `tier5_gravitation.integrators.World.restart`, `tier5_gravitation.integrators.World.applied_accelerations` |
| **A5.7** | An integrator is chosen before a run | Every body with a mass is stepped by the scene's integrator, chosen before a run: explicit Euler, Tier 0's and the default, symplectic Euler, or velocity Verlet, the engine's World stepping them together. | `simulation.scene.Scene.set_integrator`, `simulation.scene.Scene.step`, `simulation.scene.Scene.world`, `simulation.scene.Scene._own_world` |
| **A5.8** | Gravitation between bodies is chosen before a run | The bodies with a mass may pull one another by Newton's gravitation, chosen before a run; the scene's field and their named forces act beside it. Each pull is read as a force on the body, and the net force on it includes them. | `simulation.scene.Scene.set_gravitation`, `simulation.scene.Scene._law`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.pulls`, `simulation.scene.Scene.net_force` |
| **A5.9** | Under gravitation there is no calculator | Bodies pulling one another have no closed-form motion: they are not checked against a calculator, their events are undetermined, and their ranges are the World's estimates (A5.6). The acceleration read for such a body is the one the World's next step applies, taken at the bodies' nominal places. | `simulation.scene.Scene._calculated`, `simulation.scene.Scene._validate`, `simulation.scene.Scene._calculator_roots`, `simulation.scene.Scene._run_ahead`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.reading`, `simulation.scene.Scene.calculator_state` |
| **A5.10** | The system's momentum and energy are read instead | Where nothing checks each body, the whole system's total momentum and mechanical energy, kinetic plus the field's and every pair's potential, are read after each step: diagnostics, and no step uses them. | `simulation.readings.system_energy`, `simulation.readings.system`, `simulation.readings.system_history`, `simulation.scene.Scene.total_momentum` |

## Measured and logged

Each figure was read from a run of its preset, or from the engine's tests.

| Run | Measured | Exact |
|---|---|---|
| 1 kg dropped from 490 m, dt = 0.1 s, 10 s | Verlet: 4802 J ± 6.4e-11 J, the ball at 1.5e-12 m. Euler: 4850.02 ± 48.02 J | 4802 J at y = 0 |
| Same, symplectic Euler | 4753.98 ± 48 J; the ball at −4.9 ± 4.9 m | −½ m g² t dt = −48.02 J |
| Satellite, dt = 60 s, three orbits, Verlet | distance 7136.6 to 7150.7 km; energy within 3.9e-6 of its start, back each orbit; 1.4° behind after three orbits | a circle of 7136.57 km, period 6000 s |
| Same, symplectic Euler | distance 6926 to 7375 km; energy up to +0.40% within a turn, back at each turn's end | the same |
| Same, forward Euler | energy −27.93, −18.20, −15.57, −13.31 GJ at 0, 6000, 12 000, 18 000 s; out to 15 806 km | −27.93 GJ throughout |
| Mercury, dt = 2 h | aphelion 69.782 million km at 38.880 km/s after 43.9 days; energy kept to 5.6e-10 | r_p v_p = r_a v_a = 2.713e15 m²/s |
| Escape, dt = 10 s | slow probe turns back at 31 720 km; fast probe at 56 088 km moving at 3769 m/s | 31 726 km; √(2GM/r) = 3770 m/s |
| Earth and Moon, dt = 1 h, 27.29 days | separation 384 400 to 384 419 km; energy kept to 2.6e-15 | period 27.28 days; the centre drifting at 12.44 m/s |
| Figure eight, dt = 0.01 s, one period | Body A back at (0.9719, −0.2414) m; energy kept to 1.4e-8 | (0.9700, −0.2431) m |
| Radial fall, dt = 120 s | halfway at 343 200 s; geostationary radius at 412 680 s | 343 111 s; 412 602 s |

A run's cost on this machine: a step of two bodies under gravitation, with its half-step shadow, takes about 0.75 ms.

## Deliberately left out

- A step that adapts to the motion. Every scene keeps one step for its whole run, so a fall that speeds up a hundredfold, as the probe's from the Moon's distance does near the Earth, outruns its step; that preset stops at the geostationary radius.
- RK4, which the spec allows for checking two-body orbits. Velocity Verlet with the closed forms of Kepler's laws does that check here, and keeps energy, which RK4 does not.
- Orientation, spin and torque: Tier 6.
- The speed of gravity: forces act instantly at any distance (A5.1). A finite speed would need a tier beyond the spec's thirteen.
- Tides, oblate planets and the precession of Mercury's perihelion: each needs a body with a shape, or general relativity (Tier 13).

## Departures from the spec

1. **Gravitation as a scene's choice, beside Tier 4's collisions.** The spec says two gravitating bodies that overlap expose Tier 4's collision code as deliberately not carried forward. Here a scene chooses both independently: under gravitation bodies pass through one another unless the scene also collides them. No preset collides gravitating bodies.
2. **Estimated truncation under gravitation.** Earlier tiers prove every range. Under position-dependent forces Tier 5 declares an estimate of the error, said so in A5.6, and checks it against the closed-form circle in its tests.
3. **A uniform field still has its calculator.** The spec's World steps every body; here a scene keeps checking each body against its closed form whenever one exists, under any integrator, and drops the check only under gravitation (A5.9).
4. **No RK4.** See *Deliberately left out*.

## The trigger to leave

`tests/test_tier5_tumbling_asteroid.py` asks Tier 5 for what it cannot do. An elongated asteroid, two 10⁹ kg lumps joined 100 m apart, drifts past a planet turning end over end once a minute. Gravitation pulls each lump a little differently, so the asteroid's spin changes: a torque about its centre, from the difference of the pulls. Tier 5's bodies are points with no orientation, no spin and no moment of inertia, so the test asks for the asteroid's angular velocity and fails, marked as an expected failure, strictly. Rotation and rigid bodies are Tier 6's.

## Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| G | a measured constant with its range | `tier5_gravitation.units.G` (engine) |
| Gravitation | F = −G m₁ m₂ (x₁ − x₂)/\|x₁ − x₂\|³ | `tier5_gravitation.gravity.force`, `acceleration` (engine) |
| Gravitational potential energy | U = −G m₁ m₂ / r | `tier5_gravitation.gravity.potential_energy` (engine) |
| A force from its potential | F = −∇U by dual numbers | `tier5_gravitation.potential.Dual`, `force_from` (engine) |
| A law of motion for many bodies | accelerations from all positions | `tier5_gravitation.integrators.Law`, `uniform_field`, `fixed_masses`, `mutual_gravitation` (engine) |
| Integrators | explicit Euler, symplectic Euler, velocity Verlet | `tier5_gravitation.integrators.World` (engine) |
| Truncation | proven, or estimated by a half-step shadow | `World._proven_truncation`, `World._estimated_step` (engine) |
| The scene's integrator and gravitation | chosen before a run | `Scene.set_integrator`, `Scene.set_gravitation`, `Scene.world` (simulation); the toolbar (sandbox) |
| A pull as a force | read, drawn, summed into the net force | `Scene.pulls`, `Scene.net_force` (simulation); dashed arrows (sandbox) |
| The system's check | momentum and energy beside their start | `readings.system`, `readings.system_history` (simulation); the Readings and the Energy tab (sandbox) |

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 11, whose recording ends with "Newton's Law of Universal Gravitation"; Lecture 14, "Escape Velocities - Bound and Unbound Orbits - Circular Orbits - Various Forms of Energy - Power"; Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites - Change of Orbits"; Lecture 23, "Doppler Effect - Binary Stars - Neutron Stars and Black Holes". The titles are quoted from the listing at archive.org/details/MIT8.01F99.
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y'=f(x,y)": forward Euler's first-order error.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (Springer, 2006), Chapter I, §1: the symplectic Euler method and the Störmer–Verlet scheme, and why their energy does not drift.
- A. Chenciner and R. Montgomery, "A remarkable periodic solution of the three-body problem in the case of equal masses", *Annals of Mathematics* 152 (2000), 881–901: the figure eight.
- E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, "CODATA recommended values of the fundamental physical constants: 2018", *Reviews of Modern Physics* 93 (2021), 025010: G and its uncertainty.

## Re-openings

1. **The environment: fields with members, each a force or a potential (2026-10-06, the user's environment).** The user asked that potentials become properties of the environment, each with the bodies registered to it, and that a scene show how taking the force as the cause, or the potential as the fundamental thing, changes what the simulation does. `engine/tier5_gravitation/fields.py` adds `Field` with two formulations (A5.12), `UniformField` and `Gravitation`, and `Environment`: space with its metric and the fields acting in it, each with its set of members, giving each body the sum of the forces of the fields that are on and hold it, and a law of motion for a World (A5.11). Gravitation's force law points along the line between two bodies, its length and direction by the metric; its potential energy is U = −G m₁ m₂ / r, r by the metric, and its force the negative gradient, −∇U, by dual numbers. In Euclidean space they agree. In taxicab space the force −∇U of U = −G M m / (|dx| + |dy|) points along (±1, ±1), off the line between the bodies: an orbit in the potential formulation keeps its energy to 0.2% and loses 1.9% of its angular momentum in 20 s; the same orbit in the force formulation keeps its angular momentum to rounding and loses half its energy. `Environment.laws` says which laws an environment promises from its fields and metric (A5.13), and the simulation checks them against the run.

2. **The potential, the field and the force, by vector calculus (2026-10-06, the user's correction).** The user asked that the potential be treated as the scalar field it is, the force as its gradient, and the vector operations built. The force is the *negative* gradient: the potential φ(x), in J/kg, is a scalar field; the field g = −∇φ, in m/s² (N/kg), is a vector field; a body of mass m there has the potential energy U = m φ and the force F = m g = −∇U. `engine/tier5_gravitation/calculus.py` adds `gradient`, `divergence`, `curl` and `partial`, of any function of a place, each partial by one dual number seeded along its axis, exact within its range (A5.18). `Dual` moved there from `potential.py` and gained a tag for its seed; its parts may be duals of an earlier seed, so a field that is itself a gradient can be differentiated again. ∂²φ/∂x∂y for 10¹² kg at the origin, read at (6, 8) m, comes out −0.0961099 J/kg/m² in either order, as −3 G M x y / r⁵ gives. `potential.force_from(U, x)` is now −`gradient(U, x)`; `potential.Dual` and `potential.sqrt` still name the same objects.

3. **The curl decides whether a force law has a potential (2026-10-06, the user's correction).** A5.13's verdict on energy was read from the metric's name. A force field is −∇ of a potential only where its curl is zero, and where its curl is zero on a region in which every loop can shrink to a point, it is: the curl of a gradient is zero wherever φ is twice continuously differentiable, since ∂²φ/∂x∂y = ∂²φ/∂y∂x (A5.19). `Field.curl_at` computes a field's curl at any place by `calculus.curl`, and `Environment.laws`, given the bodies' places, computes each force law's curl where each of its members is. The taxicab force law's curl at (6, 8) m from 10¹² kg is 0.0104243 ± 1.6 × 10⁻⁶ 1/s², its range clear of zero, so the law is proven the negative gradient of no energy, and the energy row of the sandbox's laws quotes the number. The Euclidean law's curl agrees with zero; the potential formulation's, taken by nested duals, agrees with zero in all three metrics, off the lines through each body parallel to the axes, where the taxicab φ has a kink. In three axes div g agrees with zero 13 m from the mass, Gauss's law in empty space; a flat scene keeps the inverse square of space, whose divergence in the plane is G M / r³, 0.066743 1/s² at 10 m (A5.20).

4. **The uniform field, derived from Newton's law (2026-10-06, the user's question).** The user asked how −m g h can be a gravitational field, and to see the uniform field derived from the Earth's mass and radius, or named for what it is. It is a uniform acceleration field: φ = −g · x, zero at the origin, and U = −m g · x. With g = (0, −g) pointing down, U = +m g y, so m g h at a height h above the origin; the minus sign belongs to the vector form, where g points down. Near a planet's surface Newton's potential is a constant plus g h to first order in h / R: φ(R + h) = −G M / (R + h) = −G M / R + g h − g h² / R + …, with g = G M / R², and what g h leaves out is at most g h² / R for 0 ≤ h < R (A5.21). `gravity.surface_gravity`, `surface_field`, `surface_truncation` and `potential_rise` build the field and its bound. For the Earth g = 9.819973 ± 0.00022 m/s². A 1 kg ball 490 m up has m (φ(R + h) − φ(R)) = 4811.4169 ± 0.108 J and m g h = 4811.7870 ± 0.108 J, 0.3701 J apart: their ranges disagree, and with the bound g h² / R = 0.37008 J declared they agree. Built for the heights from 0 to 490 m, g = 9.819218 ± 0.000976 m/s² holds G M / (R + h)² at every one of them.

5. **A preset sets the uniform field beside Newton's law (2026-10-06, the user's question).** [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON), in its own module `simulation/presets/tier5_surface.py`, drops two 1 kg balls side by side from 490 m: one in a uniform field built by `gravity.surface_field` from the Earth's mass and radius, 9.819218 ± 0.000976 m/s², the other pulled by Newton's law from an Earth body of 5.972 × 10²⁴ kg centred 6371 km below the ground. Each ball is registered to one field. The uniform ball's event is validated at the calculator's 9.99021 ± 0.0020 s; Newton's ball, with no calculator, lands at the radial fall's 9.990465 s, in the same window, and at 10 s it is 2.5 cm above the uniform ball, inside the calculator's ± 0.049 m. Under gravitation the World steps every body from its nominal values (A5.6), so its ranges for both balls, 10⁻⁷ m or less, hold its integration error alone; the uniform ball's calculator carries g's range.
