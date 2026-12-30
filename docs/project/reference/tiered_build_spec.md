# Physics Engine From Scratch — Tiered Build Specification

Oct 5, 2026

## Project Philosophy

The engine is built in strict dependency order: a tier's code is only written once a concrete, runnable scenario *fails* under the current tier's capabilities — not because a future tier is "obviously coming." This is Test-Driven Physics: the failing scenario is written as a test **first**, in the vocabulary of the *current* tier's API, and only the minimum code to pass it is added.

**Hard rules the agent must enforce on itself at every commit:**

1. **No `numpy`, no `scipy`, no third-party vector/matrix/physics library, ever**, for the physics/math core (`engine/` package). Pure Python (`math` module only: `sqrt`, `sin`, `cos`, `atan2`, `pi`) is the entire numeric substrate. Visualization (`matplotlib`/`pygame`/`pyglet`) lives in a completely separate `viz/` package that only ever *reads* engine state — it never computes physics.
2. **No abstraction before its triggering failure.** A `Vector2` class does not exist until Tier 1's test needs simultaneous x/y motion. `Quaternion` does not exist until Tier 6's test needs 3D rotation composition that a rotation-angle float cannot represent without gimbal-lock bugs. If it isn't needed to pass the current failing test, it is not written — not "for later," not "since we'll need it anyway."
3. **One physics concept per tier.** Kinematics tiers never import `Force`. Dynamics tiers never import `Energy` as a *driving* quantity (it may appear afterward as a derived diagnostic/conservation check, per Tier 3). A tier's module may never import a module introduced in a later tier — enforced by a dependency-direction test (see Engineering Conventions).
4. **Each tier ships with a concrete, falsifiable real-world scenario**, not an abstract unit test of a bare formula. "Verify `v = v0 + a*t`" is not a scenario. "A ball dropped from 20 m hits the ground at the time and speed a calculator predicts, within floating-point tolerance" is a scenario.
5. **A tier is closed once its scenarios pass** — the agent does not pre-emptively generalize a closed tier's code while writing a later one. If Tier 7 needs Tier 1's `Vector2` to grow a `cross()` method, that is a new failing test *inside Tier 1's own test file*, a deliberate, logged re-opening of Tier 1 — never a silent drive-by edit from inside a later tier's module.
6. **Physics correctness is checked against the literature**, not intuition. Every tier's implementation notes cite the specific lecture/text it followed (see the Literature map) and the specific equation or timestamp, so a reviewer can verify the derivation without re-deriving it from scratch.
7. **Historical/pedagogical order, not textbook order.** The tiers follow the order in which these ideas became *necessary* to describe nature more accurately (Galilean → Newtonian → analytical mechanics → electromagnetic → thermodynamic/statistical → relativistic) — which is also, not coincidentally, the order a bottom-up simulation needs them.

**Rule 8 (added after initial draft, by explicit instruction):** every foundational modeling assumption — not just every added abstraction — must be stated, not left implicit. If physics or mathematics makes a claim about the system, that claim must be programmable and queryable somewhere in the engine (see the Simulation & Telemetry Layer and the Foundational Assumptions Registry, both below), even for assumptions this spec does not yet relax.

## Foundational Assumptions Registry

All physics rests on assumptions usually left implicit. Per Rule 8, every foundational assumption baked into the tiers above is named here, with the tier that first assumes it and — where this spec reaches that far — the tier that relaxes it. An assumption with no entry in "Relaxed at" is not a gap; it is an honest, currently-unaddressed boundary of this spec, left exactly where it is until a concrete scenario (Philosophy rule 4) forces it open — the same discipline applied to every tier.

| ID | Assumption | First holds at | Physically means | Relaxed at |
| --- | --- | --- | --- | --- |
| A1 | Space is a vector space (closed under addition and scalar multiplication) | Tier 1 | Positions, velocities, forces all compose linearly | Not relaxed in this spec (a curved, non-flat continuum would need more than a vector space; not reached by Tier 13) |
| A2 | The vector space's dimension N is explicit and switchable per scenario (practically N=2 or N=3) | Tier 1 | "2D" vs. "3D" is a configuration choice, not a hard-coded tier boundary — `Vector` is dimension-parametric from Tier 1 onward | — (a design choice, not a physical assumption that later breaks) |
| A3 | The metric on that vector space is Euclidean: flat, positive-definite (`dot(v,v) ≥ 0`) | Tier 1 (used from Tier 3's `dot()`) | Ordinary Pythagorean distance; no curvature | Tier 13b: 4-vectors use the Minkowski (pseudo-Euclidean, signature −+++) metric instead |
| A4 | Time is a single universal scalar `t`, identical for every object (absolute simultaneity) | Tier 0 | Any two events in the simulation are unambiguously "at the same time" | Tier 13b: each object gets its own proper time via the Lorentz transform; simultaneity becomes frame-dependent |
| A5 | Forces act instantaneously at a distance (infinite propagation speed) | Tier 5 (gravity), Tier 11 (Coulomb) | A force's source and its effect are simultaneous everywhere | Not relaxed anywhere in this spec — retarded potentials / finite field-propagation speed would need a tier beyond 13, not yet triggered |
| A6 | Space and time are continuous and infinitely divisible | All tiers | No smallest length or time step exists in the physics itself (only in the numerical `dt`) | Not relaxed — quantization is quantum mechanics, out of scope |
| A7 | The simulated system is closed: no unmodeled external force or energy enters or leaves | All tiers | Energy/momentum diagnostics are meaningful because nothing sneaks in from outside | Not relaxed, though stressed (not broken) by Tier 12's ensembles |
| A8 | Dynamics are deterministic: identical initial conditions always produce identical trajectories | All tiers | No randomness in the physics itself (only, optionally, in how Tier 12 ensembles choose initial conditions) | Not relaxed — quantum indeterminacy is out of scope |
| A9 | Mass is conserved separately from energy | Tiers 0–12 | `mass` never changes due to energy input or output | Tier 13b: `E=mc²` makes mass and energy interconvertible |

## Literature Map

Every source below was individually checked for what it actually contains (video vs. notes-only) before being listed. "MIT OCW" entries are MIT OpenCourseWare course pages; everything else is YouTube/public.

| Resource | Covers | Tier(s) | Format | Link |
| --- | --- | --- | --- | --- |
| MIT 8.01, Fall 1999 (Lewin) | Kinematics, Newtonian mechanics, momentum, rotation, gravitation | 0, 1, 2, 3, 4, 5, 6 | Full video (35 lec.) | ocw.mit.edu/courses/8-01-physics-i-classical-mechanics-fall-1999 |
| MIT 18.01 Fall 2006 (Jerison) / 18.03 Spring 2010 (Mattuck) | Derivatives, integrals, ODEs — the actual integrator math | 0–5, 9 | Full video | ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006 · ocw.mit.edu/courses/18-03-differential-equations-spring-2010 |
| MIT 18.06 Spring 2010 (Strang) | Linear algebra: matrices, eigenvalues, transformations | 6, 7, 10 | Full video | ocw.mit.edu/courses/18-06-linear-algebra-spring-2010 |
| MIT 18.085 Fall 2008 (Strang) | Computational science/engineering: spring-mass systems, finite differences, discretization — closest MIT course to "how to code the engine" | 5, 7, 9, 13 | Full video | ocw.mit.edu/courses/18-085-computational-science-and-engineering-i-fall-2008 |
| MIT 8.223 (IAP 2017) / 8.09 (Fall 2014) | Lagrangian & Hamiltonian mechanics, derivation | 10 | Notes only, no video — typed student lecture notes are unusually complete | ocw.mit.edu/courses/8-223-classical-mechanics-ii-january-iap-2017 |
| MIT 18.303 Fall 2006 / 18.330 | Discretized wave/heat equation, numerical analysis | 9, 13 | Notes only | ocw.mit.edu/courses/18-303-linear-partial-differential-equations-fall-2006 |
| **Susskind, "The Theoretical Minimum"** (Stanford Continuing Studies) — Classical Mechanics (2011), Special Relativity & EM, Statistical Mechanics, Classical Field Theory | Lagrangian/Hamiltonian from a different angle than 8.223; fills the exact two gaps MIT left without video (relativity, stat mech) | 10, 11, 12, 13 | Full video, free on YouTube | search "Susskind Theoretical Minimum Classical Mechanics" — use the 2011 Stanford playlist, not the 2007 one, which is less complete |
| **Erin Catto** — "Fast and Simple Physics using Sequential Impulses" (GDC 2006) and "Understanding Constraints" (GDC 2014) | The actual algorithm real game engines (Box2D) use for impulse-based collision resolution | 7, 8 | GDC slides/talk, `box2d.org/publications` | box2d.org/publications |
| **box2d-lite** (Erin Catto, GitHub `erincatto/box2d-lite`) | A complete, minimal, readable reference implementation of exactly what Tier 7–8 builds | 7, 8 | Source code, not video — read alongside | github.com/erincatto/box2d-lite |
| **Dirk Gregorius** — "The Separating Axis Test Between Convex Polyhedra" (GDC) | SAT collision detection, the algorithm Tier 7 implements | 7 | GDC talk | search "Dirk Gregorius Separating Axis Test GDC" |
| **Nilson Souto**, "Video Game Physics" 3-part series (Toptal) | Narrative walkthrough of the same rigid-body pipeline, good second explanation | 6, 7, 8 | Long-form article | toptal.com/game/video-game-physics-part-i-an-introduction-to-rigid-body-dynamics |
| **Randy Gaul**, `ImpulseEngine` + blog series | A second complete worked reference, slightly more beginner-paced than box2d-lite | 7, 8 | Source + blog | github.com/RandyGaul/ImpulseEngine, randygaul.net |
| **Daniel Shiffman / The Coding Train**, "The Nature of Code" (2.0, p5.js) | Chapter-by-chapter: 1 Vectors, 2 Forces, 3 Oscillation, 4 Particle Systems — this is almost exactly our Tier 1/2/9 build order, already done once in a different language | 1, 2, 3, 9 | Full video playlist, free, + free book at natureofcode.com | YouTube: "The Coding Train — Nature of Code 2.0"; book: natureofcode.com |
| MIT 8.04/8.05/8.06 (Zwiebach) | Quantum mechanics | *not required for this project* — listed only because it closes the sequence if a future quantum tier is ever opened | — | Full video |

**Deliberately not used as primary sources, cite only for cross-checking:** general-audience physics-engine YouTube tutorials of unknown rigor (titles like "Coding a Physics Engine From Scratch") — useful for motivation/UI ideas, not for the numerical method itself; use Catto/Gregorius/box2d-lite as the authority whenever a tutorial and the primary source disagree.

## Engineering Conventions

**Repository layout**

```
engine/
 tier0_kinematics_scalar/
 tier1_vectors/
 tier2_dynamics/
 tier3_energy/
 tier4_momentum/
 tier5_gravitation/
 tier6_rotation/
 tier7_collision/
 tier8_constraints/
 tier9_oscillation/
 tier10_analytical/
 tier11_electromagnetism/
 tier12_thermodynamics/
 tier13_stretch/
tests/
 <mirrors engine/, one test module per tier, scenario-named>
viz/
 <separate package; imports engine read-only; never imported BY engine>
docs/
 tier_notes/<tierN>.md <derivation + literature citation + what was deliberately excluded>
```

**Testing discipline**

- `pytest`, nothing else, as the only test dependency.
- Every tier's test module starts with a docstring describing the real-world scenario in plain English before any code.
- A test name is the scenario, not the method: `test_ball_dropped_from_20m_hits_ground_at_2s()`, not `test_update()`.
- Floating point comparisons always via explicit tolerance (`math.isclose(a, b, rel_tol=1e-6)`), never `==`.
- A tier is not "done" until (a) its own scenario tests pass, (b) all previous tiers' tests still pass unmodified, (c) a dependency-direction test passes: `tests/test_architecture.py` statically greps `engine/tierN/` for imports of `engine/tierM/` where `M > N` and fails the build if any exist.

**Commit discipline**

One commit = one failing-test-to-passing-test cycle within one tier. Commit message format:

```
tier<N>: <what capability this adds>

Failure: <the exact scenario that tier N-1 could not handle>
Adds: <the new class/function/concept, named explicitly>
Excludes: <what was deliberately NOT added even though it was tempting>
Ref: <literature source + specific lecture/section>
```

Example: `tier1: add Vector2 for projectile motion` / `Failure: tier0's scalar position can't represent a cannonball's x and y simultaneously` / `Adds: Vector2(x,y) with __add__, __sub__, __mul__(scalar), magnitude()` / `Excludes: dot(), cross(), normalize() — nothing in tier 1's scenarios needs them yet` / `Ref: MIT 8.01 Lec. 3–4 (Lewin); Nature of Code ch.1`.

**Numeric policy**

- `math` stdlib only in `engine/`. No `numpy`. No `scipy`. No `pygame.math.Vector2` or any framework's built-in vector type, even in `viz/` when it touches physics state.
- Integration method is whatever the *current tier* can justify: Tier 0–2 use explicit (forward) Euler and are expected, correctly, to visibly leak energy — that leak is itself the trigger that motivates Tier 5's symplectic/Verlet integrator. Do not "fix" Euler early; let it fail on camera.
- All physical quantities carry units in variable names or docstrings (`mass_kg`, `time_s`), not a units library — a units library is itself a later-tier-worthy abstraction nothing before Tier 9 needs.

**What "done" means for the whole project**: there is no final done. Tier 13 is explicitly open-ended (see below) and the project is designed to keep accepting new tiers (quantum, general relativity, fluid turbulence) the same way it accepted Tier 11 — only when an actual scenario the current engine cannot represent is written down first.

## Simulation & Telemetry Layer

This is cross-cutting infrastructure, not a tier: it grows alongside every tier rather than being gated by one, because it never drives physics, only observes it — the same "diagnostic, never a driver" rule already used for Tier 3's energy check and Tier 12's thermodynamic measurements, made systematic from the start instead of reinvented ad hoc per tier.

**What it is.** Every object in a scene (`Particle`, `RigidBody`, and any object type a later tier introduces) exposes a `telemetry()` method returning every quantity about it that the *currently implemented* tiers make computable — position, velocity, acceleration, momentum, kinetic energy, and, once those tiers exist, angular velocity, angular momentum, forces/torques applied this step, potential energy relative to each active field, charge, local field values, temperature/pressure contribution, and so on. A quantity appears in telemetry if and only if some tier has actually implemented the code to compute it — this layer is a registry and a reporter, never a place to stub out a quantity a later tier hasn't earned yet.

**How it grows.** Each tier, when implemented, registers its new computable quantities into a shared `TelemetryRegistry` instead of building its own ad hoc print/debug function — retroactively unifying what Tier 3's and Tier 12's diagnostics already were. The registry starts at Tier 1 (position and velocity are its first entries) and only ever grows.

**What it produces.** A `SimulationState` snapshot per step: a structured record (plain dict or dataclass, loggable as CSV or JSON — no dependency beyond the stdlib) of every object's full current telemetry. Any UI, replay system, or plotting tool reads from this, never from engine internals directly, which is also what keeps `viz/` fully decoupled per the Engineering Conventions above.

**Acceptance scenario for this layer.** Folded into every tier's own acceptance scenarios, not a separate tier: each tier's tests additionally assert that every quantity that tier newly claims to compute actually appears, correctly, in the relevant object's `telemetry()` output — e.g., Tier 6's rotation tests also assert `telemetry()['angular_momentum']` is present and matches the value already checked directly. This operationalizes Rule 8 ("nothing should be implicit; if physics or math makes a statement about it, it should be programmable and simulatable") as a concrete, checkable requirement rather than a sentiment.

## The Tiers

&#91;embedded content: roadmap · 5 eras, 14 tiers\]

Each phase exists only because the previous one hit a concrete simulation it physically could not represent; within a phase, tiers share the same math-library scope.

### Tier 0 — Scalar Kinematics (Galilean, 1D)

**Physics scope.** Position, velocity, and constant acceleration along a single axis. Galileo's result that falling bodies accelerate uniformly regardless of mass. No notion of *why* things move — kinematics describes motion, it does not explain it.

**Math/code introduced.** `float` position, velocity, acceleration. A `Particle1D` holding `x`, `v` (no mass field — mass does not exist yet). An explicit-Euler `step(dt)`: `x += v*dt; v += a*dt`. Nothing else.

**Explicitly forbidden at this tier.** `Vector`, `Force`, `mass`, `Energy`, any 2D/3D quantity, any integration method beyond forward Euler.

**Trigger to leave this tier.** A scenario requiring horizontal *and* vertical position at once (a thrown ball, not a dropped one) — a single float literally cannot hold two independent numbers. This is Tier 1's entire reason to exist.

**Acceptance scenarios.**

- A ball dropped from 20 m (`a = -9.8 m/s²`) reaches the ground (`x = 0`) at `t ≈ 2.02 s` with `v ≈ -19.8 m/s`, matching the closed-form `x(t) = x0 + v0*t + 0.5*a*t²` within tolerance at small `dt`.
- A car accelerating from rest at `2 m/s²` for 10 s reaches `v = 20 m/s`, `x = 100 m`.
- Demonstrate (don't yet fix) that halving `dt` changes the numerical answer — this quietly plants the seed for Tier 5's integrator discussion; log it, don't solve it.

**Primary references.** MIT 8.01 Lec. 1–2 (Lewin, kinematics, uniform acceleration); MIT 18.01 Lec. 1 (derivatives as rates — why `v = dx/dt` is the definition being discretized).

### Tier 1 — Vector Kinematics (2D, then 3D)

**Physics scope.** Position/velocity/acceleration as directed quantities. Projectile motion: independence of horizontal and vertical motion (Galileo's key insight). Relative velocity (simple addition only, not yet relativistic).

**Math/code introduced.** `Vector` — the first new class in the whole project — implemented as a single, dimension-parametric type (`Vector(*components)`, with `Vector2`/`Vector3` as thin named constructors over the same underlying N-component implementation), so 2D vs. 3D is a per-scenario configuration choice from day one, not a later tier-gated refactor. This is a deliberate, explicit exception to Philosophy rule 2, made because the *dimensionality* of space is itself a foundational assumption the project wants visible and adjustable from the start, not a premature feature — see Assumption A2 in the Foundational Assumptions Registry. Only the operations the kinematics scenarios actually use are implemented at this tier: `__add__`, `__sub__`, `__mul__(scalar)` (and `__rmul__`), `magnitude()`. **Not yet**: `dot()`, `cross()`, `normalize()`, `angle_between()` — each gets added only when a later tier's test needs it specifically, as its own logged re-opening of Tier 1. `Particle` now holds a `Vector position` and `Vector velocity`, at whatever dimension N the scenario configures.

**Explicitly forbidden at this tier.** `Force`, `mass`, anything implying *why* the acceleration vector has the value it has (that's Tier 2). `dot`/`cross` products. Rotation/orientation (that's Tier 6).

**Trigger to leave this tier.** A scenario where the *cause* of acceleration must vary — e.g., a feather and a bowling ball both dropped produce the same kinematics (Tier 0/1 can already do this), but a cannonball fired at different muzzle masses behaves identically kinematically yet a pushed shopping cart does not accelerate the same as a pushed car. Kinematics has no vocabulary for "push harder" or "heavier" — this absence is Tier 2's trigger.

**Acceptance scenarios.**

- A projectile launched at 20 m/s, 45°, lands at the textbook range `R = v²sin(2θ)/g`, and its trajectory is a parabola (sampled points fit `y = ax² + bx + c`).
- Two projectiles launched with the same vertical component but different horizontal components land at the same time (independence of axes) — this is the scenario that *justifies* why `Vector2` is a thin pair of independent floats and not something more coupled.
- A `Vector2` constructed with no `dot`/`cross` method still raises `AttributeError` if a test calls them — codified as a regression test that *asserts the methods don't exist yet*, so a future tier's addition of them is a deliberate, visible diff, not an accidental scope-creep already baked in.

**Primary references.** MIT 8.01 Lec. 3–4 (Lewin — vectors, cross/dot products are *shown* here but we intentionally delay implementing them); Nature of Code ch. 1 ("Vectors") — nearly identical incremental build order, in p5.js, worth reading in parallel.

### Tier 2 — Newtonian Dynamics

**Physics scope.** Newton's three laws. Force as the *cause* of acceleration: `F = ma`. Mass as a scalar resistance to acceleration (inertia), distinct from weight. A single body under a known, externally-specified force field (constant gravity, constant wind) — not yet two bodies interacting with each other.

**Math/code introduced.** `mass` (float, kg) added to `Particle`. A `Force` is modeled as a plain `Vector2` (no new class — a force *is* a vector; wrapping it would be premature abstraction) accumulated per-step: ` net_force = sum of applied vectors; a = net_force * (1/mass);  ` then the Tier-0 Euler step. A simple `apply_force(f: Vector2)` method that accumulates into a per-step accumulator, cleared after `step()` — this is the first appearance of the accumulate-then-integrate pattern every later tier reuses.

**Explicitly forbidden at this tier.** Energy, work, momentum as named concepts (they exist mathematically as `0.5*m*v²` etc. but are not yet given names/classes — that's Tier 3). Two-body interaction (one body's force depending on another body's position) — that is Tier 4/5's trigger. Torque/rotation.

**Trigger to leave this tier.** Simulate two billiard balls on a frictionless table on a collision course. Tier 2 can move each ball under a force, but has no concept of *what happens at contact* — nothing about momentum being conserved, nothing about an impulse. The bodies will either pass through each other or the code has no defined behavior at all. That absence is Tier 4's trigger.

**Acceptance scenarios.**

- A 1 kg block under a constant 5 N force for 2 s reaches `v = 10 m/s` (`F=ma` directly).
- A 2 kg object in freefall and a 10 kg object in freefall (same gravity field, same initial conditions) land at the same time — reproduce Galileo's result, but now *derived* from `F = mg` and `a = F/m` cancelling, rather than hard-coded as it effectively was in Tier 0.
- A cannonball launched with the Tier 1 kinematics now instead launched by *applying a force* over a short timestep (modeling the cannon's push), demonstrating the accumulate/clear force pattern.

**Primary references.** MIT 8.01 Lec. 6–9 (Lewin — Newton's laws, weight vs. mass, friction introduced here but not yet implemented in our engine).

### Tier 3 — Work, Energy, Power

**Physics scope.** Work as force-dot-displacement. Kinetic energy `0.5*m*v²`. Potential energy as a property of a force field (gravitational `mgh`, later spring `0.5*k*x²` at Tier 9). The work–energy theorem. Conservation of mechanical energy as a *diagnostic*, not a driver of motion — energy is never used to compute the next position; it is computed *after* a step to check the simulation against itself.

**Math/code introduced.** `Vector2.dot()` is added here — this is its actual trigger (work = F·d needs a dot product; Tier 1 deliberately didn't have one). Free functions `kinetic_energy(particle)`, `gravitational_pe(particle, g, reference_height)`, and a `total_mechanical_energy(particle)` used only inside tests/diagnostics, never inside the `step()` physics loop.

**Explicitly forbidden at this tier.** Using energy conservation to *solve for* a trajectory (that's a Lagrangian/Hamiltonian technique — Tier 10). Momentum (Tier 4). Any force whose potential isn't trivially known in closed form yet.

**Trigger to leave this tier.** Drop the Tier-0 Euler integrator's mask: run the Tier 0/2 ball-drop scenario for a long time at a large `dt` and *measure* total mechanical energy at each step with the new diagnostic — it visibly drifts upward (Euler is not energy-conserving). This measured, numeric drift — not an abstract worry about Euler — is what later motivates Tier 5's symplectic integrator; log the drift now as a committed, reproducible failing diagnostic that Tier 5 will later close.

**Acceptance scenarios.**

- A ball dropped from height `h` has `KE` at the ground equal to `mgh` within tolerance, for a *single* small step, verifying the work–energy theorem in the simplest case.
- Energy diagnostic on a long-duration freefall under Euler at `dt=0.1s` drifts by a measurable, logged, non-zero amount; the same scenario at `dt=0.001s` drifts less — numerically demonstrating that the issue is the integrator, not the physics, setting up Tier 5.
- A block pushed across a *frictionless* surface by a constant force: `Work = Force × distance` equals the measured `ΔKE` exactly (friction is out of scope until a later tier explicitly adds it, if ever).

**Primary references.** MIT 8.01 Lec. 10–11 (Lewin — work, kinetic/potential energy, conservative forces).

### Tier 4 — Momentum, Impulse, Two-Body Collisions (point masses)

**Physics scope.** Linear momentum `p = mv`. Conservation of momentum for an isolated system. Impulse as `Δp = F·Δt`. Elastic and inelastic collisions between two point masses in 1D, then 2D — still point masses (no size, no rotation, no orientation: a billiard ball is a point until Tier 6).

**Math/code introduced.** `momentum(particle)` diagnostic function. A `World` container holding a list of particles (first time more than one particle exists in the same simulation step). A naive pairwise distance check `(p1.position - p2.position).magnitude() < radius_sum` for "are they touching" — the *crudest possible* collision detection, deliberately not generalized into a broad/narrow-phase system yet (that's Tier 7). A collision response function that directly sets post-collision velocities from the closed-form 1D/2D elastic-collision equations — not yet an impulse-based solver (that's Tier 7/8; here it is the textbook algebraic solution, not a numerical method).

**Explicitly forbidden at this tier.** Rotation, angular momentum, torque — a "collision" here only ever changes linear velocity, which is physically wrong for anything but perfectly smooth point masses, and that wrongness is exactly what motivates Tier 6/7. Rigid-body shape (circle, box) — the `radius_sum` check is a placeholder, not a real shape system. Friction at contact.

**Trigger to leave this tier.** Two *actual circles* (not points) colliding off-center: momentum conservation alone under-determines the outcome once the bodies have size, because some of the energy/momentum must go into spin, which Tier 4's point-mass math has no variable for. This is the exact, concrete failure Tier 6 (rotation) exists to fix, and it's why rotation comes *after* this simple collision tier, not before it.

**Acceptance scenarios.**

- 1D elastic collision, equal masses, one body initially at rest: velocities exchange exactly (textbook result).
- 1D perfectly inelastic collision: bodies stick together, final velocity = `(m1v1 + m2v2)/(m1+m2)`, momentum conserved, kinetic energy measurably *not* conserved (demonstrate the diagnostic from Tier 3 catching this correctly).
- 2D collision at an angle between two equal-mass bodies reproduces the classic result that, for equal masses in an elastic collision, the post-collision velocity vectors are perpendicular — a nontrivial geometric check that the 2D math, not just the 1D math, is right.

**Primary references.** MIT 8.01 Lec. 9–11 and the momentum/collision portion of Lec. 11–12 (Lewin).

### Tier 5 — Gravitation, N-Body, Real Numerical Integrators

**Physics scope.** Newton's law of universal gravitation `F = Gm1m2/r²`, now as a force *between* two bodies (first time a force depends on another particle's state, not an external field). Two-body closed-form orbits (Kepler). The N-body problem (N≥3) has no general closed-form solution — this is the historical/mathematical fact that forces real numerical methods to exist, not a software-engineering preference.

**Math/code introduced.** `gravitational_force(p1, p2, G)`. An `O(N²)` pairwise force summation over the `World`'s particle list. This tier is where the integrator question Tier 3 deliberately left open finally gets resolved: implement **semi-implicit (symplectic) Euler** (`v += a*dt; x += v*dt` — note the order flip from Tier 0's explicit Euler) and **velocity Verlet**, and keep the Tier-0 explicit Euler as a labeled "known bad" baseline for comparison, not deleted. Optionally RK4 for the two-body closed-form check (highest accuracy, used to validate against the analytic Kepler orbit, not meant for production use in a game-style loop because of its cost).

**Explicitly forbidden at this tier.** Adaptive timestep (fixed `dt` is enough to demonstrate the point and keeps the tier focused). Rotation/rigid bodies. Collision between gravitating bodies (a star doesn't need Tier 4's collision code; if two bodies get too close, that's a future numerical-stability problem, not a new physics concept — log it, don't solve it here).

**Trigger to leave this tier.** Simulate a spinning asteroid tumbling under no external torque, or a planet that is not a point but has a size and a moment of inertia relevant to tidal/rotational effects — gravitation and the N-body solver have no notion of *orientation*, only position. That gap is Tier 6's trigger. Separately: two gravitating bodies that visually overlap expose that Tier 4's naive point-mass collision code was *not* carried forward into this tier (deliberately) — this is the trigger that will motivate Tier 7's general collision system to eventually subsume Tier 4's ad hoc version.

**Acceptance scenarios.**

- Two-body circular orbit: a small mass orbiting a much larger fixed (or barycenter-corrected) mass traces a closed circular path whose period matches Kepler's third law, under RK4, within tight tolerance.
- The same two-body scenario under **explicit Euler** visibly spirals outward (energy gain) over many orbits — a reproducible, logged failure. Under **symplectic Euler**, the orbit's energy oscillates but does not drift — the qualitative difference between the two methods, demonstrated numerically, not asserted.
- A 3-body figure-eight or similar chaotic/near-chaotic configuration is simulated and shown to have no closed-form check possible — the test asserts internal consistency (energy/momentum conservation bounds) rather than comparison to an analytic answer, which is itself the point of this tier.

**Primary references.** MIT 8.01 Lec. 11 (Lewin — gravitation, Kepler); MIT 18.03 (Mattuck — ODE numerical methods, Euler vs. higher-order); MIT 18.085 (Strang — discretization, the same spirit applied to PDEs later feeds Tier 9/13).

### Tier 6 — Rotational Kinematics & Rigid-Body Dynamics

**Physics scope.** Angular position, velocity, acceleration. Torque `τ = r × F`. Moment of inertia `I` (for simple shapes: disk, rod, box — closed-form formulas, not yet general). Angular momentum `L = Iω`, its conservation. A rigid body now has *orientation*, not just position.

**Math/code introduced.** This is where `Vector2.cross()` (2D scalar cross product `x1*y2 - x2*y1`) finally gets added to Tier 1's class — triggered specifically by torque needing it. A `RigidBody` class (distinct from Tier 0–5's `Particle`): adds `orientation` (a single float angle in 2D — **not** a rotation matrix or quaternion yet, because 2D orientation composes fine under plain scalar addition), `angular_velocity` (float), `moment_of_inertia` (float, from a closed-form shape formula), `apply_torque()`. Shape becomes a real property for the first time: `Circle(radius)`, `Box(width, height)` — needed to compute `I`, and this is also the natural trigger to finally replace Tier 4's `radius_sum` placeholder collision check with real shape-aware geometry (prepares Tier 7).

**Explicitly forbidden at this tier.** 3D rotation (quaternions, rotation matrices) — stay in 2D `orientation: float` until an actual 3D scenario is written; 2D is sufficient to demonstrate torque/angular momentum/moment of inertia completely. Collision *response* that uses the new rotational quantities (that's Tier 7 — this tier only gets bodies that *can* spin, not bodies that spin *because of* a collision).

**Trigger to leave this tier.** Drop a spinning box onto a spinning box: contact point, not center of mass, is what determines whether a collision imparts spin — Tier 4's center-of-mass-only collision math literally cannot compute this because it has no concept of where on the body contact occurred. That's Tier 7's exact trigger.

**Acceptance scenarios.**

- A rigid rod free-falling under no torque (symmetric drop) does not rotate; the same rod released from a pivot at one end rotates under gravity's torque, angular acceleration matching `τ = Iα` for a rod's known `I = (1/3)mL²` about its end.
- Conservation of angular momentum: a spinning disk with no external torque maintains constant `L` and constant `ω` over the simulation.
- A torque applied off-axis to a free body changes `ω` by exactly the amount `Δω = τ·Δt / I` predicts — closed-form check analogous to Tier 2's `F=ma` check, but rotational.
- `Vector2.cross()` did not exist before this tier (regression-tested in Tier 1, per Tier 1's "forbidden methods" test) and is added here with its own new test, logged in the commit per the philosophy's rule 5.

**Primary references.** MIT 8.01 Lec. 18–24 (Lewin — rotation, torque, angular momentum, moment of inertia); MIT 18.06 (Strang — composing 2D rotations as linear maps, a preview of the matrix machinery Tier 6/7 implicitly uses even while staying scalar).

### Tier 7 — Collision Detection & Impulse-Based Resolution

**Physics scope.** This is the tier most people mean by "physics engine." Rigid-body contact: detecting *that* two shapes overlap, *where* and *how deep*, and resolving it with a physically correct impulse so linear *and* angular momentum both change appropriately, restitution (bounciness) included. This is the standard Catto/Gregorius/box2d-lite pipeline, followed closely rather than reinvented: broad-phase → narrow-phase → manifold → sequential impulse solver.

**Math/code introduced.**

1. **Broad phase**: axis-aligned bounding box (AABB) overlap test, `O(N²)` is fine at this tier (spatial partitioning is a performance optimization, explicitly out of scope until a scenario is slow — see Engineering Conventions).
2. **Narrow phase**: the Separating Axis Theorem (SAT) for convex polygons (circle-circle and circle-polygon as special cases) — Gregorius's GDC talk is the reference derivation.
3. **Contact manifold**: penetration depth + contact normal + (for polygons) up to two contact points, per Catto.
4. **Resolution**: sequential (iterative) impulse solver — for each contact, compute the impulse scalar `j` from the relative velocity along the normal, masses, and (new here) the two bodies' moments of inertia and the contact point's offset from each center of mass, apply it to both linear *and* angular velocity, repeat for a fixed number of iterations per step. This finally supersedes Tier 4's closed-form point-mass collision code, retired in this tier's commit with an explicit note of what replaced it and why (contact point now matters).
5. Restitution coefficient `e` (0 = perfectly inelastic, 1 = perfectly elastic) as a per-body or per-pair property.

**Explicitly forbidden at this tier.** Friction (Tier 8). Joints/constraints other than contacts (Tier 8). Warm starting / contact persistence across frames (Tier 8 — a performance/stability refinement, not a new physics concept). 3D collision (stay in 2D; 3D SAT over polyhedra is a straightforward but substantial generalization, deferred until a genuinely 3D scenario is written).

**Trigger to leave this tier.** Stack three boxes. Resolve each contact independently, one pair at a time, with no memory between simulation steps: the stack visibly jitters or sinks, because each contact's impulse ignores the others and there is no friction to prevent boxes sliding off each other. This observed instability — not a theoretical concern — is Tier 8's trigger.

**Acceptance scenarios.**

- A ball with `e=1` dropped onto a static floor returns to (within tolerance of) its drop height on every bounce; with `e=0.5`, each bounce is measurably lower, matching `h_{n+1} = e² h_n`.
- A box falling corner-first onto a floor begins rotating on contact (angular velocity becomes non-zero from a contact impulse applied off-center) — this is the scenario Tier 4 structurally could not produce.
- Two circles colliding off-center exchange both linear *and* angular momentum, and total linear+angular momentum and (for `e=1`) total kinetic+rotational energy are conserved within tolerance.
- A three-box stack is simulated and the instability described above is *measured and logged* (e.g., "box 3's vertical position drifts by X mm over Y steps") as the documented, reproducible failure Tier 8 exists to close — not silently patched here.

**Primary references.** Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006) and "Understanding Constraints" (GDC 2014); Dirk Gregorius, "The Separating Axis Test Between Convex Polyhedra" (GDC); `box2d-lite` source as the canonical minimal reference implementation; Nilson Souto's 3-part series as a second, more narrative walkthrough of the same pipeline.

### Tier 8 — Constraints, Joints, Friction, Stacking Stability

**Physics scope.** Coulomb friction (static and kinetic). Generalized constraints: a contact is reframed as one kind of constraint among several (a distance joint, a hinge/revolute joint, a fixed/weld joint). Warm starting (reusing the previous step's impulse as the next step's initial guess) and contact persistence, which is a numerical-stability concept, not new physics, but is what actually fixes Tier 7's logged stacking failure.

**Math/code introduced.** A `Constraint` base abstraction (finally — this is the first "generalize" moment in the whole project, and it is earned: Tier 7 already needed something constraint-*like* for contacts, and this tier recognizes the pattern and names it, rather than inventing it speculatively). Concrete constraints: `ContactConstraint` (Tier 7's contact, refactored onto the new base), `DistanceJoint`, `RevoluteJoint`. A friction impulse computed alongside the normal impulse at each contact, clamped by `μ × normal_impulse` (Coulomb's law). Warm-starting: each `ContactConstraint` caches its accumulated impulse across steps and applies it as a first guess before the iterative solver runs.

**Explicitly forbidden at this tier.** Soft constraints / spring-like joints with their own stiffness and damping (that naturally belongs with Tier 9's oscillator machinery — a spring joint is a spring, and Tier 9 is where springs get their first proper treatment). 3D joints.

**Trigger to leave this tier.** A pendulum built from a `RevoluteJoint` swings, but the engine has no language yet for describing *why* a pendulum's period is what it is, or for solving a *double* pendulum's genuinely chaotic motion in a principled way — the current per-constraint, per-contact iterative solver is a numerical patch, not a derivation from a general principle. That gap — wanting equations of motion for an arbitrarily constrained system *derived*, not iteratively patched — is exactly the motivation historically (and here) for the Lagrangian reformulation in Tier 10.

**Acceptance scenarios.**

- The three-box stack from Tier 7's logged failure, re-run unchanged except for routing contacts through the new `ContactConstraint` + warm-starting, now sits stably with measured drift below a tight threshold over a long run — closing Tier 7's exact failure, quantitatively.
- A block on an inclined plane: below the critical angle (`tan θ < μ_s`) it stays put; above it, it slides with acceleration matching `g(sinθ − μ_k cosθ)`.
- A `RevoluteJoint`-based pendulum's small-angle period matches the standard pendulum formula `T = 2π√(L/g)` within tolerance — the first appearance of a textbook SHM result (a preview of Tier 9) emerging from the constraint solver rather than from a dedicated oscillator class.

**Primary references.** Erin Catto, "Understanding Constraints" (GDC 2014) and the box2d-lite joint source; Randy Gaul's `ImpulseEngine` and blog series for a second, more beginner-paced worked treatment of the same friction/warm-starting pipeline.

### Tier 9 — Oscillation & Waves

**Physics scope.** Simple harmonic motion (SHM): Hooke's law `F = -kx`, the spring as a first-class force, not just a joint. Damped and driven oscillators, resonance. Coupled oscillators (two or more masses connected by springs). The transition from discrete coupled oscillators to the continuous wave equation as the number of masses grows — the historical bridge from point-particle mechanics to field/continuum physics.

**Math/code introduced.** A `Spring` force generator: `force = -k * (current_length - rest_length) * direction`, applied symmetrically to both endpoints via `apply_force` (reusing Tier 2's accumulator pattern, not a new mechanism). A `DampedOscillator` scenario combining spring force with a velocity-proportional drag force `-b*v`. A `CoupledOscillatorChain`: N particles connected in series by springs — this is where the project's first genuinely multi-body *field-like* behavior appears, and it is built from primitives already in hand (Tier 1 vectors, Tier 2 forces, Tier 5's `World`), not a new abstraction. A simple 1D discretized wave equation solver (finite difference in space, explicit time-stepping) as the continuum limit of the coupled-oscillator chain, directly reusing MIT 18.303/18.085's finite-difference approach.

**Explicitly forbidden at this tier.** Full continuum/fluid mechanics (that's Tier 13, stretch). Electromagnetic waves specifically (Tier 11 first needs E/B fields to exist before "wave" can mean "EM wave"). Quantum wave mechanics (far future, not in scope).

**Trigger to leave this tier.** A double pendulum — two `RevoluteJoint`-connected rigid bodies under gravity — is technically expressible with Tier 6/8's tools (two rigid bodies, one joint constraint, gravity as a force), but deriving its correct, non-chaotic-looking-wrong equations of motion by hand, constraint by constraint, is extremely error-prone, and extending the same ad hoc approach to a triple pendulum or a general constrained system does not scale. This is the textbook historical motivation for Lagrangian mechanics, and it is this project's trigger for Tier 10: not that Newtonian/constraint methods are *impossible*, but that they stop being *tractable* for compound constrained systems.

**Acceptance scenarios.**

- An undamped spring-mass system's position matches the closed-form `x(t) = A cos(ωt + φ)` with `ω = √(k/m)`, within tolerance, under symplectic Euler.
- A damped oscillator's amplitude decays as the closed-form envelope `e^{-bt/2m}` predicts; critically-damped, under-damped, and over-damped regimes are each demonstrated as distinct qualitative behaviors from the same code with different `b`.
- A driven oscillator at the system's natural frequency shows resonance (amplitude growth bounded only by the (still absent) damping) compared to off-resonance driving.
- A coupled chain of 10+ masses, plucked at one end, visibly propagates a disturbance along the chain at a measurable speed that converges, as N grows and spacing shrinks, toward the continuous wave equation's analytic wave speed `v = √(k·a²/m)` in the appropriate limit.

**Primary references.** Nature of Code ch. 3 ("Oscillation") for the incremental spring/SHM build order; MIT 18.03 (Mattuck) for the ODE treatment of damped/driven oscillators and resonance; MIT 18.303/18.085 (Hancock/Strang) for the finite-difference wave-equation discretization.

### Tier 10 — Analytical Mechanics (Lagrangian & Hamiltonian)

**Physics scope.** Generalized coordinates. The Lagrangian `L = T - U` (kinetic minus potential energy). The Euler–Lagrange equation as a *derivation method* for equations of motion, replacing hand-built force/torque/constraint bookkeeping for compound systems. The Hamiltonian `H = T + U` as an equivalent, energy-centric reformulation (`H` is conserved for time-independent systems — a free, exact diagnostic Tier 3's energy check only ever approximated). Symplectic integrators are revisited here with their deeper justification: they are structure-preserving for Hamiltonian systems specifically, which is *why* Tier 5 observed them conserving energy better, not a coincidence.

**Math/code introduced.** A small symbolic-free, numerical Lagrangian framework: a system is described by a list of generalized coordinates `q` and their velocities `q̇`, plus Python functions for `T(q, q̇)` and `U(q)`. Rather than hand-deriving Euler–Lagrange symbolically (out of scope — no computer-algebra system is being built), equations of motion are obtained via **numerical differentiation** of `L` with respect to `q` and `q̇` (finite differences, reusing exactly the discretization skills from Tier 9/18.085), then integrated with Tier 5's symplectic integrator generalized to arbitrary `q`. This reuses, rather than replaces, nearly everything built so far — it is a new *organizing layer*, not a new physics substrate.

**Explicitly forbidden at this tier.** A full computer-algebra/symbolic-differentiation engine (tempting, explicitly out of scope — numerical differentiation is sufficient and keeps the "no heavy dependency" rule intact). General relativity (a much later, much bigger reformulation; not implied by "Hamiltonian").

**Trigger to leave this tier.** The Lagrangian/Hamiltonian machinery describes how *isolated mechanical* systems evolve, but has no concept of charge, current, or field — drop two charged pith balls near each other and there's no force between them at all (gravity is the only force-at-a-distance the engine knows). This absence is Tier 11's trigger.

**Acceptance scenarios.**

- A simple pendulum's Lagrangian-derived equation of motion matches Tier 8's constraint-solver pendulum for small angles, and *also* remains accurate at large angles where the small-angle approximation (and a naive constraint solver's assumptions) start to break down — demonstrating the method's advantage.
- A double pendulum is simulated via the Lagrangian/numerical-differentiation framework and its motion is shown to be sensitive to initial conditions (two runs differing by a tiny `Δθ₀` diverge over time) — the first *chaos* scenario in the project, and a direct payoff of Tier 9's trigger.
- `H(q, q̇)` is measured over a long run of a conservative system and shown to be conserved to a tighter tolerance than Tier 3's naive mechanical-energy diagnostic was under plain Euler, demonstrating the structure-preservation claim rather than asserting it.

**Primary references.** MIT 8.223 (IAP 2017) and 8.09 (Fall 2014) lecture notes (Lagrangian/Hamiltonian derivation, typed student notes, Landau & Lifshitz as their textbook); Susskind's "Classical Mechanics: The Theoretical Minimum" (2011 Stanford playlist) as a second, differently-paced full video treatment of the same material, useful where the MIT notes are terse.

### Tier 11 — Electromagnetism

**Physics scope.** Electric charge as a new particle property. Coulomb's law `F = kq1q2/r²` (structurally identical to gravitation — the parallel is deliberate and should be called out in the code comments, since the implementation genuinely mirrors Tier 5's `gravitational_force`). The electric field `E` as force-per-unit-charge, visualized as a vector field sampled on a grid. The magnetic field `B` and the Lorentz force `F = qv × B` on moving charges — the first force in the whole project whose direction depends on velocity, not just position. A simple current loop or straight wire's `B` field (Biot–Savart, simplified cases only).

**Math/code introduced.** `charge` (float, Coulombs) added to `Particle`/`RigidBody`. `coulomb_force(p1, p2, k)` — code-level near-duplicate of `gravitational_force`, intentionally, to make the structural analogy explicit rather than hide it behind a premature "generic inverse-square force" abstraction (tempting, but exactly the premature abstraction the philosophy forbids until a third inverse-square force actually shows up). Because `Vector` has been dimension-parametric since Tier 1 (Assumption A2), field sampling and the `v × B` Lorentz force work at whatever dimension the scenario is configured for — 2D scenarios use a scalar `B` out of the simulated plane as the standard 2D cross-product simplification, 3D scenarios use a full `Vector3 B`; no separate migration step is needed here. A `FieldSample(position) -> Vector` function type, used by both `E` and `B` field queries and by the existing gravity code retroactively recognized as "also just a field," without rewriting gravity's working code.

**Explicitly forbidden at this tier.** Maxwell's equations in full generality (no `curl`/`div` PDE solver — this tier computes fields from explicit charge/current configurations via Coulomb/Biot–Savart, not by solving Maxwell's equations as PDEs, which would belong with Tier 13's continuum machinery if ever attempted). Relativistic electrodynamics (Tier 13).

**Trigger to leave this tier.** A gas of charged particles in a box, at a given temperature, should produce a predictable distribution of speeds and a predictable pressure on the walls — but "temperature" and "pressure" do not exist as concepts anywhere in the engine; only individual trajectories do. Simulating thousands of individual particle trajectories to answer a question that is fundamentally statistical (what's the average pressure?) is the wrong tool for the job, and that mismatch is Tier 12's trigger.

**Acceptance scenarios.**

- Two like charges repel, two opposite charges attract, with force magnitude matching Coulomb's law exactly, reusing the gravitation acceptance-test pattern from Tier 5 with `q` substituted for `m`.
- A charged particle moving through a uniform magnetic field traces a circular path (cyclotron motion) with the textbook radius `r = mv/(qB)` — the first scenario in the project where velocity direction, not just magnitude, determines the force direction.
- A dipole field (two opposite charges) sampled on a grid and rendered (via `viz/`, never inside `engine/`) visually matches the textbook field-line pattern — a qualitative but code-verifiable check (field vectors point from + to − along the axis, etc.).

**Primary references.** MIT 8.02 Spring 2002 (Lewin — full video, Coulomb's law, E and B fields, Lorentz force, Biot–Savart).

### Tier 12 — Thermodynamics & Statistical Mechanics

**Physics scope.** This tier is deliberately *not* a new simulation primitive — it is a reinterpretation of the N-body machinery already built (Tier 5) through a statistical lens. Temperature as average kinetic energy per particle. Pressure as momentum transfer rate at a boundary. The ideal gas law `PV = NkT` emerging as a measured, derived result from many-particle simulation, not hard-coded. Entropy, qualitatively, via the number of accessible microstates (counting, not deriving from first principles). The second law as an observed statistical tendency in the existing simulation (an ensemble of particles started in a corner of a box spreads out and does not spontaneously re-collect), not an axiom asserted by new code.

**Math/code introduced.** Mostly *diagnostics* over the existing `World`/particle collection, not new forces: `temperature(world)` (from average `0.5*m*v²` per particle, Tier 3's `kinetic_energy` reused), `pressure(world, boundary)` (momentum transferred to a wall per unit time per unit area, measured from the existing Tier 7 wall-collision impulses — another case of an old tier's machinery being *measured*, not modified), a simple micro-state counter for a toy discretized system (e.g., particles in a coarse grid of cells) to make "entropy" concrete and countable rather than hand-waved. An ensemble-average helper that runs many short simulations with randomized initial conditions and aggregates the diagnostics statistically.

**Explicitly forbidden at this tier.** Quantum statistical mechanics (Bose–Einstein/Fermi–Dirac — out of scope, this is classical/Maxwell–Boltzmann only). Modifying `engine/tier5_gravitation` or `engine/tier7_collision` to "add" thermodynamics — if this tier needs to touch earlier tiers' files at all, that is itself a signal the diagnostic should have been written as an external measurement instead, per the architecture rule.

**Trigger to leave this tier.** None of the physics built so far has any notion of a speed limit, or of time/space measurements depending on an observer's motion — a charged particle accelerated by a strong enough field in Tier 11's engine would, if run long enough, numerically exceed the speed of light with no warning, because nothing in the model knows `c` is special. This silent wrongness at high energy is the concrete trigger for Tier 13's relativistic extension.

**Acceptance scenarios.**

- A box of N particles (Tier 5's gravitation-free, elastic-collision-only point masses, repurposed) started with random velocities drawn from a non-equilibrium distribution relaxes, after many collisions, toward a measured speed distribution resembling Maxwell–Boltzmann — a statistical, not exact, check (e.g., a chi-squared goodness-of-fit against the theoretical distribution within a tolerance band).
- Measured `pressure × volume` for such a gas tracks measured `N × temperature` linearly, reproducing the ideal gas law's *proportionality* (not necessarily the exact constant, since the toy 2D model doesn't match real 3D gas constants) — the point is demonstrating the relationship emerges from mechanics, not asserting the formula.
- An ensemble of particles initialized entirely in one corner of a box is run forward; a coarse-grained "occupied cells" entropy measure is shown to increase and then plateau near its maximum, and a reverse-time run from the same final state does *not* reliably reconstruct the corner-start state (the arrow-of-time / irreversibility demonstration).

**Primary references.** Susskind, "Statistical Mechanics: The Theoretical Minimum" (Stanford Continuing Studies, full video); MIT 8.044/8.333 lecture notes (notes-only for 8.044; 8.333 graduate version has full video and is usable as a more rigorous cross-check).

### Tier 13 — Stretch: Continuum/Fluids, Special Relativity (explicitly open-ended)

This tier is where the project stops being fully pre-specified, by design (see Philosophy, rule 7). Two independent branches, either or both of which may be opened, each only once a concrete scenario demands it:

**13a — Continuum mechanics / fluids.** Trigger: a scenario where tracking individual particles (Tier 5–8's approach) becomes the wrong abstraction — e.g., simulating water filling a container, where "which specific water molecule is where" is irrelevant and the field quantities (density, velocity field, pressure field) are what matters. Builds directly on Tier 9's finite-difference wave-equation work and MIT 18.303/18.085's discretization techniques: a grid-based field representation (still no `numpy` — a `list[list[float]]` grid and explicit nested loops), discretized Navier–Stokes in its simplest (incompressible, 2D, low-Reynolds-number) form. This is a large undertaking and should itself be broken into its own sub-tiers (13a.0 diffusion only, 13a.1 add advection, 13a.2 add pressure projection) following the exact same failure-driven discipline as Tiers 0–12.

**13b — Special relativity.** Trigger: Tier 11's electromagnetism or Tier 12's thermodynamics produces a particle whose simulated speed approaches or exceeds `c` with unphysical results (the trigger logged at the end of Tier 12). Builds by *generalizing* Tier 1's `Vector2`/`Vector3` into a 4-vector `(ct, x, y, z)` — the single clearest example in the whole project of an earlier abstraction being extended rather than replaced, because the structural pattern (components + add/subtract/scale) is identical; only the Lorentz transformation and the invariant interval `ds² = -c²dt² + dx² + dy² + dz²` are new. Time dilation, length contraction, and relativistic momentum/energy (`E² = (pc)² + (mc²)²`) follow as consequences, each with its own closed-form acceptance scenario against known results (e.g., a fast-moving unstable particle's measured decay time matches the time-dilation formula).

**Explicitly forbidden until their own future trigger (not part of this spec at all).** General relativity, quantum mechanics, quantum field theory. If the project ever reaches a scenario that forces one of these open, it should be specified with the same rigor as Tiers 0–12 at that time — not sketched speculatively now, per the Philosophy's own rule against pre-emptive generalization.

**Primary references.** For 13a: MIT 18.085/18.303 (Strang/Hancock — finite-difference PDE methods, directly transferable). For 13b: Susskind, "Special Relativity and Classical Field Theory: The Theoretical Minimum" (Stanford Continuing Studies, full video) — the only complete free video treatment found in this literature survey, since MIT 8.033 has notes only, no video, in every archived year checked.

## Operating Instructions for the Executing Agent

This section is addressed directly to whichever Claude Code session implements this spec.

1. **Work tier by tier, in order, never skip ahead.** Before writing any code for Tier N, re-read Tier N's "Explicitly forbidden" list and grep the existing `engine/` tree to confirm none of those concepts already leaked in from an earlier, overeager commit. If they have, that is a bug to fix before proceeding, not a head start to build on.
2. **"Inadequate to a specific failure" is operational, not vibes-based.** It means: a test exists, written in the current tier's own vocabulary, that fails with the code as it stands. If you cannot write such a failing test, you are not ready to open the next tier — go find or construct the scenario first. A tier's "Trigger to leave this tier" paragraph above names that scenario; turn it into `tests/test_tierN_scenario_name.py` before touching `engine/tierN+1/`.
3. **When in doubt about an acceptance tolerance, numerical method choice, or a borderline scope call** (e.g., "does this need `Vector3` yet or can it stay 2D" in Tier 11), stop and ask the user rather than guessing — these are exactly the kinds of judgment calls the spec flags explicitly rather than pre-deciding, because pre-deciding them would itself violate the "no premature abstraction" rule.
4. **Do not silently "clean up" or refactor an earlier tier while working on a later one.** If a later tier's work reveals that an earlier tier's API was awkward, that is worth raising explicitly to the user as a proposed, logged re-opening of that tier (Philosophy rule 5) — never a quiet drive-by edit bundled into a later tier's commit.
5. **Cite the literature in every tier's `docs/notes/tier_notes/tierN.md`.** Not "per MIT OCW" generically — the specific course, instructor, and lecture number or timestamp, so a human reviewer who wants to check a derivation knows exactly where to look, per the Literature Map above.
6. **Visualization is a spectator, never a participant.** If you find yourself wanting to import `engine` code into `viz/` to "help" a calculation, or `viz/` code into `engine/`, stop — that is almost always a sign a physics concept is missing from `engine/` and is being faked in the rendering layer instead.
7. **This document is a living spec.** If, while implementing, a tier boundary turns out to be wrong (a concept assigned to Tier N actually can't be built without something from Tier N+2), say so to the user explicitly with the concrete code-level reason, rather than quietly reordering tiers in the repo without updating this document.

## Appendix: Math/Code-Library Growth Table

| Tier | New primitive(s) | Why it was forced | Still forbidden |
| --- | --- | --- | --- |
| 0 | `float` position/velocity/accel.; Euler `step()` | Baseline | `Vector`, `Force`, `mass`, any class at all |
| 1 | `Vector` (dimension-parametric; `Vector2`/`Vector3` as thin constructors): add, sub, scale, magnitude | Simultaneous motion along more than one axis; dimensionality made explicit and switchable from the start (Assumption A2) | `dot`, `cross`, `normalize` |
| 2 | `mass`; `apply_force()` accumulator | Need a *cause* for acceleration | `Energy`, `Momentum`, two-body forces |
| 3 | `Vector.dot()`; energy diagnostics (read-only) | Work = F·d | Using energy to *drive* motion (that's Tier 10) |
| 4 | `World` (multi-particle); naive distance collision; closed-form collision formulas | Two bodies interacting | Rotation, real shapes, impulse solver |
| 5 | Pairwise `O(N²)` forces; symplectic Euler; velocity Verlet | N-body has no closed form | Adaptive `dt`, rotation |
| 6 | `Vector.cross()`; `RigidBody`; `orientation` (float); `Circle`/`Box` shapes; `moment_of_inertia` | Torque needs cross product; bodies need shape for `I` | 3D orientation (quaternion), collision *response* using rotation |
| 7 | SAT narrow-phase; contact manifold; sequential impulse solver; `restitution` | Point-mass collision math can't handle off-center contact | Friction, joints, warm-starting |
| 8 | `Constraint` base class; `DistanceJoint`, `RevoluteJoint`; friction impulse; warm-starting | Stacking is unstable without persistence and friction | Soft/spring constraints, 3D joints |
| 9 | `Spring` force; `DampedOscillator`; `CoupledOscillatorChain`; 1D finite-difference wave solver | Need SHM/resonance; discrete chain → continuum bridge | Full continuum/fluids, EM waves |
| 10 | Generalized-coordinate `q`/`q̇`; numerical `∂L/∂q` via finite differences; Hamiltonian `H` diagnostic | Compound constrained systems (double pendulum) don't scale by hand | Symbolic differentiation/CAS |
| 11 | `charge`; `coulomb_force()`; `E`/`B` field sampling (at whatever dimension the scenario uses); Lorentz force | No force exists between charges | Maxwell PDEs, relativistic EM |
| 12 | `temperature()`, `pressure()` diagnostics (read-only over existing `World`); micro-state counter | Individual trajectories can't answer statistical questions | Quantum statistics |
| 13a | Grid field (`list[list[float]]`); discretized Navier–Stokes | Particle tracking is the wrong abstraction for fluids | — (open-ended, self-governing per its own sub-tiers) |
| 13b | 4-vector (generalizes `Vector`); Lorentz transform; invariant interval; Minkowski metric (Assumption A3 relaxed) | Nothing in the model respects a speed limit or frame-dependent time (Assumption A4) | General relativity, QM, QFT |

**Rule of thumb visible in this table**: every "new primitive" row has a one-sentence, falsifiable reason in the "why" column. If a future addition to this table can't get a comparably concrete reason, it does not belong in the engine yet — see Philosophy, rule 2. The one deliberate exception is Tier 1's dimension-parametric `Vector` (rule 8: an explicit foundational assumption, not a premature feature).
