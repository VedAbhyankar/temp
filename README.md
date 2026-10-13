# Physics engine from scratch

A physics engine built one tier at a time, each tier opened by a scenario the tier before it could not handle. Each tier has three cornerstones: the mathematics, the physics, and the simulation. The rules are in `CLAUDE.md`; the full specification is the linked spec document, with a copy in this repository's root.

Every number in the engine carries its unit and a *range*: the interval value ± radius, which holds every value the number's inputs allow, rounding included. Every assumption is written down in code, enforced there, and checked by a test. Every scenario a tier covers can be built, run and read in the sandbox.

The *simulation* is a scene stepped forward, step by step, by an integrator. A *preset* is a ready-made scene, and its *explainer* is the page that explains it. *The sandbox* is `python3 -m viz`, and *the lessons window* is `python3 -m viz.lessons`.

## Status

Every tier of the specification from 0 to 13b is on `main` with its engine package, presets and lesson (Tier 11b: engine and data, no presets or lesson yet; Tier 13a: its first slices 13a.0 to 13a.2). The tiers beyond the specification (14a to 19) are built on their own branches, passed review on their physics, and wait for the rigour sweep before they merge. See `HANDOVER.md` section 8 and `docs/plans/tier15_onward.md` for the larger scope; all work now is the rigour sweep (`docs/plans/rigor_sweep.md`, `docs/RIGOR_AUDIT.md`).

Tier 0, scalar kinematics (Galilean, 1D), is closed. Its bodies lie on one straight line, and each has a position, a velocity and an acceleration. One clock moves them all together by forward Euler. A *step* is one advance of the clock, and Euler declares the error it leaves out of each step. The *calculator* is the closed-form answer worked out from the formulas x = x₀ + v₀t + ½at² and their kin, and every step is checked against it. A *watch* asks when a body reaches a place or a speed, or when two bodies meet. Its answer is an *event*, and the simulation proves around it a *window*, the stretch of time the event surely lies in. An event is *validated* when its window holds the calculator's moment for it. Twenty-two presets, three of them thought experiments: Achilles and the tortoise, a chase on a moving deck, and one meeting on three worlds. See `docs/tier_notes/tier0.md`.

Tier 1, vector kinematics, brings positions, velocities and accelerations as vectors, in a flat scene of two axes (x along, y up) or a solid one of three (z across), the number of axes chosen per scene. Each axis moves as a Tier 0 body would, so projectile motion is two independent motions at once. Launches are given by angles, through sines and cosines with proven ranges. Relative velocity is subtraction, and each body reports its telemetry. Scenes of two and three axes are built, run, validated axis by axis and read like Tier 0's. Thirty-four presets, three of them on trains: one lob thrown on a train and on the platform, balls fired backwards and forwards from a train, and one ball seen from two trains. See `docs/tier_notes/tier1.md`.

Tier 2, Newtonian dynamics, gives motion a cause. A body has a mass, in kilograms, the units algebra's third base dimension, and forces, vectors of newtons, are applied to it. The forces add as vectors, act for one step and are cleared, and the body's acceleration is their sum over its mass. This is a *body with a mass*; the bodies of Tiers 0 and 1 have none (*bodies without a mass*), and their acceleration is given directly. In a scene, a body's named forces last until changed, a push between two bodies is set as an equal and opposite pair, and the scene's one uniform field gives each body its weight, m g, so every body falls alike, Galileo's result now derived. Twenty-six presets show every scenario the tier covers, from the same push on a cart and a car to a drone hovering. See `docs/tier_notes/tier2.md`.

Tier 3, work, energy and power, measures what forces do. Vectors gain the dot product (a logged re-opening of Tier 1), a force dotted with a displacement is its work, in joules, and ½ m v · v a body's kinetic energy; a uniform field gives a potential energy, zero at the scene's origin, and F · v is power, in watts. Energy is read after the steps, and no step uses it: the readings check the work–energy theorem force by force, and show forward Euler's drift, ½ m g² t dt, while the declared range still holds the energy a body started with. Twenty-two presets show every scenario the tier covers. See `docs/tier_notes/tier3.md`.

Tier 4, momentum, impulse and collisions, gives a body with a mass a radius and lets a scene collide two bodies that touch while closing: elastically, keeping momentum and kinetic energy, or sticking, keeping momentum alone. Every collision is logged and checked, and the sandbox lists it in the Collisions tab. Thirty-three presets, from the stop shot to two balls colliding in mid-air. See `docs/tier_notes/tier4.md` and `docs/walkthrough/tier4.md`.

Tier 5, gravitation and integrators, lets every body with a mass pull every other, F = G m₁ m₂ / r², and lets a scene choose its integrator: forward Euler, symplectic Euler or velocity Verlet. Forces come from potentials by exact differentiation with dual numbers. Under gravitation no closed form follows each body, and the system's momentum and energy are checked instead. Sixty-four presets of gravitation, from Tier 3's falling ball kept by Verlet to Mercury's ellipse and three bodies on a figure eight. See `docs/tier_notes/tier5.md` and `docs/walkthrough/tier5.md`.

The environment (a re-opening of Tiers 1 and 5) makes space and its fields the scene's own. The metric of space is a choice, Euclidean, Manhattan or Chebyshev, with everything else the same. The uniform field and gravitation are fields of the environment: each acts on the set of bodies registered to it, is turned on or off at any moment or at a scheduled one, and is written either as a force, the cause, or as a potential φ, a scalar field whose negative gradient g = −∇φ is the force per kilogram. The scene checks energy, momentum and angular momentum at every step against what the environment promises, and flags a broken promise, an undefined force and every refusal with the assumption it enforces. In taxicab space the two formulations part: the potential keeps energy and loses angular momentum, the force law the reverse. Five presets and the Environment dock. See `docs/tier_notes/tier5.md`, "Force or potential".

The Earth's pull and the World's error (re-openings of Tier 5). There is no uniform gravity near the ground: `scene.set_planet("earth")` pulls each body G M / r² toward the Earth's centre, 6371 km below the origin, 9.82022 m/s² at the ground, and a calculator still follows each body with the pull's variation over a step bounded and declared (A5.27, A5.28). The uniform field stays as an idealisation typed by hand: the guide page `docs/guide/tier5_earth.html` shows for which flights it holds within a run's ranges, and the preset `UNIFORM_FIELD_FROM_NEWTON` drops one ball under each. Under gravitation the World carries how far the run of its inputs' true values can be from its own: a first-order column for each input wider than 2⁻⁴⁰ of itself, G's 67 parts per million among them, a second order by nested dual numbers, a third-order remainder bounded over the box the run can be in, and every rounding (A5.23 to A5.26; the guide page `docs/guide/tier5_world.html`).

Tier 6, rotation and rigid bodies, gives a body a shape, a moment of inertia, an angle and a spin. Flat vectors gain the cross product (a logged re-opening of Tier 1), a force off the centre gives a torque r × F, and α = τ / I turns the body, checked every step against the turning's own calculator. Tier 5's tumbling asteroid is turned by the difference of a planet's pulls. Seventeen presets. See `docs/tier_notes/tier6.md` and `docs/walkthrough/tier6.md`.

Each tier's notes hold its derivations, its literature, every assumption, the measured figures and every departure from the spec; walkthroughs (`docs/walkthrough/`, for Tiers 0 to 7 and 9, 10) take a reader through their presets in the sandbox, with the sandbox's numbers at each moment. The style the project is written in is `docs/STYLE.md`.

Tier 7, collision detection and impulse-based resolution, finds where two shapes touch and pushes them apart there: a broad phase over bounding boxes, the separating axis test, a contact manifold of up to two points, and sequential impulses that change linear and angular velocity together, j = −(1 + e) u / K, with a coefficient of restitution for the scene and for each pair, and static bodies for floors and walls. A ball on the Earth bounces back to its height at e = 1 and to e² of it at e = 0.5, a box landing on its corner starts to turn, two discs meeting off centre keep momentum, angular momentum and energy, and a stack of three boxes sinks 0.5 mm in 0.2 s and refuses at 0.232 s, Tier 8's trigger. Every contact is logged and checked against the laws it must keep, and the sandbox draws each one's points, normals and pushes. Twenty-two presets, among them a Newton's cradle of discs and dominoes that skate on ice. See `docs/tier_notes/tier7.md` and `docs/walkthrough/tier7.md`.

Tier 8, constraints, contact and friction, holds a stack of boxes at rest on a floor by warm starting the constraint solver: a contact's impulse from the previous step initializes the next, so a resting contact finds its equilibrium in one pass instead of hundreds. Coulomb's law of friction, μ_s F_n for statics and μ_k for sliding, is built from the constraint rows. A distance joint holds two points at a fixed length, a pin joint at one point, and a rope is a distance joint that goes slack. Joints are solved together with contacts, and the ranges they carry grow from the uncertainties of the Newton–Schulz iteration on the constraint matrix. Twenty-three presets, from the stack that rests to Atwood's machine and pulleys. See `docs/tier_notes/tier8.md`.

Tier 9, the spring, the swing and a push that takes time, adds Hooke's law, every smooth potential near its minimum, with a cubic term for large displacements shown as a bend in the law. Damping by a force against velocity, and a driving force at resonance, grow unbounded or beat. A chain of masses on springs carries a push at the speed of sound, slower than a rigid body's infinite speed, and the error of the limit is proven. A string is the continuum limit of the chain, and a rigid body's speed of sound is the limit where the body's size shrinks to zero. Exact periods by the arithmetic-geometric mean. Sixty-five presets, from a simple spring to the Millennium Bridge crowd-driven sway and the Tacoma Narrows twist. See `docs/tier_notes/tier9.md` and `docs/walkthrough/tier9.md`.

Tier 10, analytical mechanics, writes every motion from one function, L = T − U, by the principle of stationary action. The Euler–Lagrange equations are taken by nested dual numbers, exact within the range, and the code takes no derivatives by hand. Systems in generalized coordinates, from pendulums to beads on hoops and spinning surfaces; the Hamiltonian's conservation of phase-space area; Noether's symmetries and the quantities they keep; equilibria and normal modes; orbits in other inverse-power laws; chaos and Lyapunov exponents; Poincaré sections; and the Krawczyk test that proves a root of a system. Eleven presets, from double pendulums that show order and chaos to Foucault's pendulum on the turning Earth. See `docs/tier_notes/tier10.md` and `docs/walkthrough/tier10.md`.

Tier 11a, charge and static fields, adds a second kind of force: Coulomb's law, k q₁ q₂ r̂/r², repelling like charges and attracting unlike. The field a charge makes, E = k Q r̂/r² in volts per metre, is the force per coulomb. Gauss's law and its inverse-square form are tested by Cavendish's torsion balance and the null test of a charged shell. Charged pith balls spread as they should, and the potential that would let a Tier 10 Lagrangian describe them appears here. Twenty-three presets, from Coulomb's force to dipole fields, Millikan's oil drop and the shell. See `docs/tier_notes/tier11a.md`.

Tier 11b, induction, adds the magnetic field and Faraday's law: a moving charge makes B, and a changing B makes E. Currents and coils, and the half-turn mirror that takes a dipole's field. Eddy currents in a loop, transformer action, and flux through circuits. No lesson yet. See the engine in `engine/tier11b_induction/`.

Tier 11c, fields that move, brings Maxwell's displacement current: ε₀ ∂E/∂t carries charge conservation into Ampère's law, and the two curls that make a wave, at the speed 1/√(μ₀ ε₀), appear. Weber and Kohlrausch's measurement of that speed sits beside light's, exact within their scatter, and Maxwell's identification of light and electromagnetic waves is confirmed. The Yee grid steps Maxwell's equations on a lattice, every component where it lives, and waves travel at c through empty space, reaching a distant antenna at light's delay. Thirteen presets, from current sheets' fields to plane waves' propagation. See `docs/tier_notes/tier11c.md`.

Tier 11d, optics and light in matter, gives light a speed in glass and water through the interaction of the wave with the medium's charges. Sellmeier's formula, fitted to data, holds the index as a function of wavelength from the ultraviolet through the infrared. Snell's law and the boundary conditions make rays bend and reflect; Fresnel's equations give the amplitude of reflection and transmission; and Ptolemy's table of refraction from the second century stands beside the law fifteen centuries later, undecided by his stated precision but decided by the modern one. Rays are the short-wavelength limit of the wave. Twenty-three presets, from Foucault's measurement of light's speed in water to the optical bench and the corner cube. See `docs/tier_notes/tier11d.md`.

Tier 12, statistical mechanics and thermodynamics, steps a gas of hard discs from collision to collision, holding every place's range through meetings where error grows. Temperature is the mean kinetic energy per quadratic term; pressure is the momentum transfer to walls; and entropy is the logarithm of the count of states. Boyle's law emerges from the geometry, the virial theorem from the meetings, and the Maxwell-Boltzmann speed distribution from equipartition. The Ising model, the demon, Brownian motion, and the heat engine on a cycle. Fifty-two presets, from the ideal gas law to Miller and Kusch's molecular beam and the demon's refrigeration. See `docs/tier_notes/tier12.md`.

Tier 13a, continuum mechanics (diffusion), solves the partial differential equation ∂c/∂t = D ∂²c/∂x² on a grid by Crank-Nicolson, second-order in space and time. A Gaussian peak diffuses in its closed form, checked at every step. The condition r ≤ 1/(2d) for the explicit scheme is enforced. Two sub-tiers: advection (∂c/∂t = −v ∂c/∂x) and pressure projection. Two presets of diffusion, a dye spreading. See `docs/tier_notes/tier13a.md`.

Tier 13b, special relativity, keeps the speed of light invariant in every frame. Time dilates by γ = 1/√(1 − v²/c²) for a moving clock; length contracts; and the Lorentz transformation mixes space and time. Bertozzi's electrons never reach light's speed; muons live longer at high speed than at rest; the muons from Mount Washington reach the sea in their own short lifetime because the mountain contracts in their frame. Four-vectors and the invariant interval; E = mc²; and the light-clock that ticks slower when moving. Seventeen presets, from time dilation to relativistic collisions and muons from the atmosphere. See `docs/tier_notes/tier13b.md`.

The book, *Motion, Measured* ([`docs/book/index.html`](docs/book/index.html)), is the project's textbook, written apart from the per-tier lessons in the voice of a teacher, in nine parts whose chapters run along shared arcs (`docs/book/STYLE.md`, `docs/book/OUTLINE.md`). `python tools/build_book.py` builds it from `docs/book/src/`: sections, equations, figures, worked examples and problems numbered across the book, margin notes, figures drawn from the engine's own numbers, applets that run a port of the engine's arithmetic in the browser, and a card for every preset with its command. The contents page lists every part, the chapters written and those in preparation. [`docs/book/README.md`](docs/book/README.md) says how to write a chapter.

The guides (`docs/guide/index.html`) walk through each tier's hardest parts, built from the engine itself: dimensions and error ranges, proven sines and the metric, the calculator's check, the energy account, two points colliding, dual numbers and the curl, the Earth's pull, the World's error, turning in a plane, and shapes in contact.

## Layout

```
engine/tier0_kinematics_scalar/   mathematics and physics, the math module alone
    quantity.py      units algebra (length, time) and proven error ranges
    closed_form.py   the calculator: constant-acceleration motion in closed form
    particle.py      Particle1D, stepped by forward Euler, its error declared
    assumptions.py   the engine's assumptions, each with where it is enforced
engine/tier1_vectors/             vectors, angles, Particle, its calculator, telemetry
    vector.py        Vector of any number of axes, componentwise ranges, Euclidean length
    angles.py        pi, degrees, sin and cos with proven ranges, polar and spherical
    particle.py      Particle: forward Euler axis by axis, its telemetry
    closed_form.py   the calculator on vectors; relative velocity and position
    telemetry.py     the registry every tier adds its readings to
    assumptions.py   A1.1-A1.3 and A1.4-A1.13
engine/tier2_dynamics/            mass, force, F = ma
    units.py         the kilogram and the newton
    closed_form.py   a = F (1/m) and the weight m g, with ranges
    particle.py      Particle: Tier 1's, given a mass, a force accumulator and a = F/m
    assumptions.py   A2.1 and A2.2-A2.9
engine/tier3_energy/              work, energy and power, read after the steps
    energy.py        work F · d, kinetic energy ½ m v · v, potential energy, power F · v
engine/tier4_momentum/            momentum, impulse, two point masses colliding
    momentum.py      p = m v and the impulse F dt
    collisions.py    elastic and sticking collisions in closed form
engine/tier5_gravitation/         gravitation, the environment, three integrators
    gravity.py       F = G m₁ m₂ / r², the uniform field derived from it
    fields.py        the environment: the metric, fields with members, force or potential
    calculus.py      gradient, divergence and curl by dual numbers
    integrators.py   the World: bodies stepped together by Euler, symplectic Euler or Verlet
    sensitivity.py   the World's error carried from its inputs (with slopes.py, enclosure.py)
engine/tier6_rotation/            a rigid body in a plane: shape, angle, spin, torque
    body.py          RigidBody, turned by torques
    shapes.py        disc, box and dumbbell, with their moments of inertia
    turning.py       the pull of fixed masses on each lump of a body
engine/tier7_collision/           where shapes touch, and the impulses that part them
    broad.py, narrow.py   bounding boxes, then the separating axis test and the manifold
    impulse.py, solver.py the impulse at a point, and sequential impulses
    static.py        floors and walls that nothing moves
    declared.py      the ranges a contact's result carries
engine/tier8_constraints/         joints, stacks, friction, memory and the constraint solver
    constraint.py    the base: islands, graph, solve with warm starting
    contact.py       Tier 7's contact as a constraint, with friction and a memory
    joints.py        distance joint, rope, revolute joint
    friction.py      Coulomb's law, static and kinetic, sticking or sliding
    declared.py      the ranges a solve's result carries
    rows.py          a constraint's row, the direction an impulse keeps along
engine/tier9_oscillation/         springs, damping, driving, chains and waves
    spring.py        Hooke's law, dashpot, contact spring
    driving.py       a force on time, resonance and resonance's counterfeit
    chain.py         masses on springs, normal modes, the speed of sound
    string.py        the wave equation on a grid, leapfrog stepping
    closed_form.py   the oscillator's motion in every regime
    elliptic.py      the arithmetic-geometric mean, exact periods
    rigid_limit.py   the error of a rigid body as the speed of sound grows
engine/tier10_analytical/         generalized coordinates, Lagrangian, Hamiltonian, chaos
    lagrangian.py    the Euler-Lagrange equations by nested dual numbers
    hamiltonian.py   the Legendre transform, phase-space area, symplectic steps
    coordinates.py   generalized coordinates and their meanings
    catalog.py       pendulums, hoops, beads on surfaces, catalogue systems
    modes.py         equilibria and normal modes by Newton and Krawczyk
    chaos.py         Lyapunov exponents, twin trajectories, Poincaré sections
    central.py       orbits in power-law potentials, the eccentricity vector
    bands.py         symplectic defect, Hamiltonian's proven band
    action.py        the principle of stationary action, the action's second variation
engine/tier11a_charge/            charge, Coulomb's law, electric fields and potentials
    coulomb.py       F = k q₁ q₂ r̂/r², the inverse-square law
    electrostatics.py the field E and potential φ from a charge
    dipole.py        a pair of charges, the dipole moment and field
    charged_world.py charges in the scene, the electric field as an environment field
engine/tier11b_induction/         moving magnets, Faraday's law, eddy currents, transformers
    motional.py      the magnetic field from a moving charge, v × B
    flux.py          flux through a surface, Faraday's law of induction
    eddy.py          eddy currents in a loop, transformer action
    circuit.py       circuits and Kirchhoff's laws
engine/tier11c_fields_that_move/  Maxwell's displacement current, waves at the speed of light
    yee.py           the Yee grid: E on edges, B on faces
    propagation.py   the two curls that make a wave, at speed 1/√(μ₀ ε₀)
    radiation.py     an antenna, the fields it radiates
    retarded.py      retarded fields, the delay of a wave's travel
    dispersion.py    dispersion relations on the grid
engine/tier11d_optics/            light in matter, refraction, reflection, rays and interference
    indices.py       refractive indices, Sellmeier's formula, air and water
    fresnel.py       Snell's law, Fresnel's equations, the critical angle
    rays.py          rays in glass and air, traced by the boundary conditions
    interference.py  phasors, two waves meeting, reflection and transmission
    diffraction.py   apertures, the round and the slit, Bessel functions
    polarization.py  polarized light, the Jones vector
engine/tier12_thermodynamics/     gases, temperature, pressure, entropy, the demon
    gas.py           hard discs, collision by collision, the heap
    cells.py         grid of cells for fast neighbour-finding
    distributions.py Maxwell-Boltzmann, molecular beams, the flux
    equations_of_state.py Boyle's law, the virial theorem, the compressibility factor
    brownian.py      Brownian motion, Einstein's diffusion coefficient
    cycles.py        heat engines, the Carnot cycle, the demon
    ising.py         the Ising model, spin flips, phase transitions
engine/tier13a_continuum/         fields on a grid, diffusion, advection, pressure
    diffusion.py     ∂c/∂t = D ∂²c/∂x², explicit FTCS and Crank-Nicolson
    advection.py     ∂c/∂t = −v ∂c/∂x, upwind and advection by semi-Lagrangian
    projection.py    pressure projection, the Poisson equation for incompressible flow
engine/tier13b_relativity/        special relativity, 4-vectors, Lorentz transformation
    lorentz.py       the Lorentz transformation, boosts and rotations
    spacetime.py     events, world-lines, the invariant interval
    light_clock.py   time dilation, length contraction, simultaneous events
    dynamics.py      momentum and energy, E² = (pc)² + (mc²)², collisions
    closed_form.py   motion under a constant force
simulation/       the scene, its readings and its presets; the standard library and the engine
    scene.py         bodies on one clock, in 1, 2 or 3 axes; watches, events, proven windows
    contacts.py      Tier 7's pipeline in a scene: restitution, pairs, the contact log
    readings.py      plain-data readings, relative motion, CSV export, step-size comparison
    inputs.py        typed text as quantities
    data.py          measured data with its source and uncertainty (datasets/ holds the figures)
    presets/         a module per tier, every scene with an explainer (tools/run_preset.py --list)
    assumptions.py   the simulation's assumptions
viz/              the sandbox and the lessons (PySide6); reads the simulation and imports nothing from the engine
tools/            run a preset, draw the sandbox, build the guides, check the style (tools/README.md)
tests/            a module per concern, scenario-named
docs/tier_notes/  a lesson per tier
docs/walkthrough/ each tier walked through in the sandbox
docs/guide/       the correctness guide, built from template.html by tools/build_guide.py
docs/book/        the book: chapters written in docs/book/src/, built by tools/build_book.py
```

## Running it

The engine and the simulation need Python 3.11 and nothing else. The tests need pytest, and the sandbox needs PySide6:

```
pip install pytest==9.1.1 pyside6==6.11.2
```

Then:

```
python3 -m pytest                          # every test (the sandbox's run offscreen)
python3 -m viz                             # the sandbox
python3 -m viz --preset ROCKET             # the sandbox with a preset loaded
python3 -m viz --preset CHASE --run --screenshot chase.png   # render and exit (works offscreen)
```

The preset keys are, for Tier 0, BALL_DROP, CAR_FROM_REST, HALVING_THE_STEP, EULER_ERROR_GROWS, TIMES_SQUARED, ODD_NUMBERS, THROWN_UP, LEDGE_THROW, BRAKING_CAR, CRUISING, CHASE, HEAD_ON, DROPPED_AND_THROWN, ROCKET, TRIP, ACHILLES_AND_THE_TORTOISE, CHASE_ON_A_MOVING_DECK and ONE_MEETING_ON_THREE_WORLDS; for Tier 1, LAUNCH_45, SAME_UPWARD_SPEED, COMPLEMENTARY_ANGLES, ROLLED_OFF_A_TABLE, SEMI_PARABOLA, MONKEY_AND_HUNTER, CLIFF_LAUNCH, KICK_TO_THE_SIDE (three axes), RIVER_CROSSING, RAIN_AND_CAR, SIDEWAYS_BURN, GALILEOS_CHORDS, SLANTED_ACCELERATION, THROWN_AT_A_WALL, PASSING_SHIPS, CROSSING_STRAIGHT_OVER, BALL_FROM_A_MOVING_CART, CLIMB_IN_A_CROSSWIND (three axes), CATCH_ON_A_TRAIN, FIRED_BACKWARDS_FROM_A_TRAIN and ONE_BALL_TWO_TRAINS; for Tier 2, CART_AND_CAR, BLOCK_PUSHED, MASSES_FALL_TOGETHER, CANNON_PUSH, FIRST_LAW, FORCES_ADD, TUG_OF_WAR, SKATERS_PUSH_APART, SKATERS_WITHOUT_THE_THIRD_LAW, PAIR_PUSHES_ITSELF, PULLED_TOGETHER, CRATE_ON_THE_MOON, MASSES_ON_ONE_PATH, WIND_ON_LIGHT_AND_HEAVY, CROSSWIND_KICK (three axes), MODEL_ROCKET, DOCKING and HOVER; for Tier 3, DROP_ENERGY, EULER_ENERGY_DRIFT, BLOCK_WORK, THROWN_UP_ENERGY, LAUNCH_ENERGY, SAME_SPEED_ANY_DIRECTION, WORK_BY_WEIGHT, SIDEWAYS_WORK, CAR_POWER, ROCKET_WORK, BRAKING_WORK, SAME_WORK_TWO_RATES, PUSH_APART, ZERO_OF_POTENTIAL, HEAVY_AND_LIGHT_ENERGY, KICKS_IN_SPACE (three axes) and DRONE_CLIMB (three axes); for Tier 4, STOP_SHOT, PASSING_THROUGH, GLIDERS_EXCHANGE, BOWLING, TENNIS_AND_BASKETBALL, GLIDERS_STICK, REAR_END, TACKLE, CROSSROADS, CUT_SHOT, GLANCING_PUCKS, COLLISION_IN_SPACE (three axes), ROW_OF_BALLS, AIR_TABLE, SLED_PUSH, PUCK_STRUCK_SIDEWAYS, GLIDERS_PUSHED_APART and THROWN_AT_EACH_OTHER; for Tier 5, VERLET_ENERGY_KEPT, SYMPLECTIC_FALL, SATELLITE_VERLET, SATELLITE_SYMPLECTIC, SATELLITE_EULER, MERCURY_ELLIPSE, ESCAPE_SPEED, BINARY_STARS, EARTH_AND_MOON, FIGURE_EIGHT, FALL_FROM_THE_MOONS_DISTANCE, BALLS_PULL_AS_THEY_FALL, ORBIT_RAISING_BURN, EUCLIDEAN_ORBIT, TAXICAB_ORBIT_BY_POTENTIAL, TAXICAB_ORBIT_BY_FORCE, FIELD_WITH_MEMBERS, FIELD_TURNED_OFF and UNIFORM_FIELD_FROM_NEWTON; for Tier 6, SPINNING_WHEEL, MOTOR_SPINS_A_WHEEL, BRAKED_FLYWHEEL, ONE_TORQUE_THREE_SHAPES and SPINNING_BATON; for Tier 7, BALL_BOUNCES_BACK, BALL_BOUNCES_LOWER, BOX_LANDS_ON_A_CORNER, DISCS_MEET_OFF_CENTRE, THREE_BOX_STACK, NEWTONS_CRADLE, SUPERBALL_IN_A_BOX, DOMINOES_ON_ICE, BALL_BOUNCES_ON_THE_MOON, BALL_OFF_A_WALL, ROD_STRUCK_OFF_CENTRE and CORNER_SENDS_IT_BACK. `python tools/run_preset.py --list` lists them with their titles, and `python tools/run_preset.py KEY` runs one and prints what the sandbox shows.

### Lessons

```
python3 -m viz.lessons                     # each tier's notes beside a live scene
python3 -m viz.lessons --lesson 0 --preset CHASE --run --screenshot lessons.png   # render and exit
```

On the left, each tier's lesson (its notes, `docs/tier_notes/tier<N>.md`) with the tier's presets beneath it; in the middle, the lesson's text, where a preset's name is a link that loads it; on the right, the scene, which plays, steps and runs to its stop exactly as in the sandbox. Only a lesson's presets are offered: to change a scene, Open in the sandbox starts the sandbox on it.

## The sandbox

- The track is the line the bodies move along, drawn upright or across (View menu). Wheel to zoom, drag to pan, double-click to fit, click a body to select it. A body is a disc, with a bar for its error range when the bar is wider than a pixel. A dotted ring marks the calculator's position for it, dashed lines mark watched places, and faint dots are strobe marks (View > Strobe interval).
- The graphs plot x, v and a against time. Solid lines are the run, with error bands; dashed lines are the calculator. Shaded strips are events' proven windows, and the diamonds mark the calculator's moments. The tangent at the present moment shows v = dx/dt and a = dv/dt. Compared runs are drawn over the position plot.
- Objects adds and removes bodies. Inspector types the selected body's name, colour, position, velocity and acceleration, and schedules changes of acceleration. Watches asks when a body reaches a position or a velocity, or when two bodies meet, and picks the one the scene stops at.
- Readings shows every body's values beside the calculator's, each with its range, and whether they agree. Events shows each event's noticed time, proven window, the calculator's moment and the verdict.
- Presets loads a scene and Explainer walks through it, marking the paragraph for the moment on the clock. Compare reruns the scene at other step sizes. Assumptions lists every assumption with where it is enforced.
- The time bar has Reset, Step, Play (at a chosen speed), Run to stop, the step size and the stop. File > Export run as CSV writes the whole run. The shortcuts are Space to play or pause, Right to step, R to reset, F to fit and Ctrl+R to run to the stop.

Scenes of two and three axes (Tier 1) are drawn by the view their axes call for, swapped in whenever a scene is shown; File > New scene (or the toolbar) starts a line, a plane or space, and an empty scene can change its number of axes.

- The plane draws two axes, x along and y up, at one scale on both, over a grid in metres. The ground, y = 0, is a solid line with a tint below it; nothing stops a body there until Tier 7, so a body falling past it is drawn below it. Each body has its recorded path, an arrow for its velocity (View > Acceleration arrows adds dashed ones), and a box for its x and y ranges once zoomed in far enough for it to show; the calculator's path is dashed and its position a dotted ring. A watch on x is an upright dashed line, a watch on y a level one. Wheel to zoom, drag to pan, double-click to fit.
- The solid view draws three axes orthographically over a grid on the ground, with each path's shadow and a line dropped from each body to the ground. Drag to turn it, Shift+drag to pan; its buttons face the scene from the front, from above or from the side, and three small side views show it from all three at once.
- The Inspector types each component of a position, velocity or acceleration on its own (the others stay exactly as they are), or a velocity as a speed and its direction in degrees: one angle in a plane, an elevation and an azimuth in space. Below the fields every component is read out with its range, beside each vector's length, the body's telemetry and its agreement with the calculator. Watches asks along an axis: when does the ball reach y = 0? The graphs plot the component chosen above them. Readings shows each vector component by component with its length, and its Relative motion tab the motion of one body seen from another.

In a plane or in space a body may have a mass (Tier 2), and then forces move it, and its acceleration is the one they give.

- Objects adds a body with a mass from its name, mass (kg), position and velocity, typed below the list; the list gives each such body's mass. A line takes none.
- The Inspector of a body with a mass shows its mass in place of acceleration fields, and the acceleration its forces give, F/m, read only. The mass is chosen before a run: typed mid-run, the scene refuses it and the status bar says why. Its Forces section lists each named force, its weight m g and the net force, every component with its range, beside each one's length. Below the list a named force is set by its components (N) or as a length and its angle(s), and ended; on the body alone, or as a pair with another body with a mass, equal and opposite; now, or, with a moment typed in *At t*, scheduled for then. Click a force in the list to edit it. The scheduled changes list shows "push = (200, 0) N" or "push ends".
- The scene toolbar chooses the scene's field g before a run: none, Earth (9.8 m/s² down), Moon (1.62 m/s² down) or custom components. The Readings header shows it.
- The plane and the solid view label a body with a mass with its mass and give its disc a dark core. View > Force arrows draws its forces from it on one newton scale shared by every body, with a legend: each named force solid and named at its tip, its weight dash-dot, the net force a wide pale band beneath them.
- Readings adds each body's mass and the net force on it, with its length. The graphs plot a(t) as before, the net force over the mass; the net force has no graph of its own, since a run records x, v and a at each step and the forces are no part of the record.

Typed values are taken as the exact decimals written, in the SI unit of the field. Text the scene cannot take is refused in the status bar, and nothing changes.

## Verify Tier 0, layer by layer

```
python3 -m pytest tests/test_tier0_units_and_margins.py   # mathematics: units, error ranges
python3 -m pytest tests/test_tier0_ball_drop.py            # physics: Particle1D, the calculator
python3 -m pytest tests/test_tier0_assumptions.py          # every engine assumption enforced
python3 -m pytest tests/test_simulation_scene.py tests/test_simulation_readings.py \
                  tests/test_simulation_inputs.py tests/test_simulation_presets.py
python3 -m pytest tests/test_viz_sandbox.py                # the sandbox, offscreen
python3 -m pytest tests/test_lessons.py                    # the lessons, offscreen
python3 -m pytest tests/test_architecture.py               # layers, tiers, later concepts kept out
python3 -m pytest tests/test_tier0_thrown_ball.py -rx      # the trigger to leave: an expected failure
python3 -m pytest tests/test_tier0_ball_drop.py --log-cli-level=INFO   # the logged dt measurements
```

## Verify Tier 1

```
python3 -m pytest tests/test_tier1_vectors.py              # mathematics: vectors, sin and cos with ranges
python3 -m pytest tests/test_tier1_projectile.py           # physics: Particle, the calculator, the parabola
python3 -m pytest tests/test_tier1_assumptions.py          # every Tier 1 engine assumption enforced
python3 -m pytest tests/test_simulation_plane.py tests/test_tier1_presets.py   # scenes of 2 and 3 axes
python3 -m pytest tests/test_tier1_notes.py                # the notes keep step with the code
python3 -m pytest tests/test_tier1_pushed_cart.py -rx      # the trigger to leave: an expected failure
```

In code, the scenes the sandbox builds:

```python
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from simulation import readings
from simulation.scene import Scene

scene = Scene(step_size=decimal("0.001", SECOND))
ball = scene.add_object("Ball", x=decimal("20", METRE), v=0.0 * METRE_PER_SECOND,
                        a=decimal("-9.8", METRE_PER_SECOND_SQUARED))
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
scene.run()
print(readings.event_rows(scene)[0])   # noticed 2.021 s; window 2.020 to 2.022 s; calculator 2.0203 s; validated
```

and in two axes, a ball launched at 20 m/s and 45 degrees:

```python
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND_SQUARED, SECOND, decimal
from engine.tier1_vectors.angles import degrees, polar
from engine.tier1_vectors.vector import Vector2
from simulation import readings
from simulation.scene import Scene

scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
ball = scene.add_object("Ball", x=Vector2(0.0 * METRE, 0.0 * METRE),
                        v=polar(decimal("20", METRE / SECOND), degrees(decimal("45", DIMENSIONLESS))),
                        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)))
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))   # y = 0, the landing
scene.run()
print(readings.event_rows(scene)[0])   # noticed 2.888 s; window 2.886 to 2.889 s; calculator 2.886150 s
```

## Verify Tier 2

```
python3 -m pytest tests/test_tier2_dynamics.py              # mathematics and physics: kg, N, a = F/m, the particle
python3 -m pytest tests/test_tier2_assumptions.py           # every Tier 2 engine assumption enforced
python3 -m pytest tests/test_simulation_dynamics.py tests/test_tier2_presets.py   # bodies with a mass in scenes
python3 -m pytest tests/test_tier2_notes.py                 # the notes keep step with the code
python3 -m pytest tests/test_tier2_billiards.py -rx         # the trigger to leave: an expected failure
```

In code, a 1 kg block pushed by 5 N:

```python
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from simulation import readings
from simulation.scene import Scene

scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
block = scene.add_body("Block", x=Vector2(0.0 * METRE, 0.0 * METRE),
                       v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                       mass=decimal("1", KILOGRAM))
scene.set_force(block.id, "push", Vector2(decimal("5", NEWTON), 0.0 * NEWTON))
scene.stop_when(scene.watch_velocity(block.id, decimal("10", METRE_PER_SECOND), axis=0))
scene.run()
print(readings.event_rows(scene)[0])   # noticed 2.00 s; window 1.99 to 2.01 s; calculator 2 s; validated
```

## Verify Tier 3

```
python3 -m pytest tests/test_tier3_energy.py                # mathematics and physics: work, energy, power, the drift
python3 -m pytest tests/test_tier3_assumptions.py           # every Tier 3 engine assumption enforced
python3 -m pytest tests/test_simulation_energy.py tests/test_tier3_presets.py   # energy read from scenes
python3 -m pytest tests/test_viz_energy.py                  # the sandbox's energy views, offscreen
python3 -m pytest tests/test_tier3_notes.py                 # the notes keep step with the code
python3 -m pytest tests/test_tier3_energy_drift.py -rx      # the trigger to leave: an expected failure
```

## Verify Tiers 4 to 6

```
python3 -m pytest tests/test_tier4_momentum.py tests/test_simulation_collisions.py      # momentum, collisions
python3 -m pytest tests/test_tier5_gravitation.py tests/test_simulation_gravitation.py  # gravitation, integrators
python3 -m pytest tests/test_tier6_rotation.py tests/test_simulation_rotation.py        # rigid bodies, torque
python3 -m pytest tests/test_viz_momentum_and_gravitation.py tests/test_viz_handling.py # the sandbox, offscreen
python3 -m pytest tests/test_tier4_spinning_disc.py tests/test_tier5_tumbling_asteroid.py tests/test_tier6_spinning_boxes.py -rx   # the triggers
python3 -m pytest tests/test_tier5_fields.py tests/test_tier5_calculus.py tests/test_simulation_environment.py  # the environment
python3 -m pytest tests/test_tier5_planet.py tests/test_tier5_surface.py tests/test_tier5_world_error.py  # the Earth's pull, the World's error
python3 -m viz --preset MERCURY_ELLIPSE    # or STOP_SHOT, SATELLITE_EULER, ONE_TORQUE_THREE_SHAPES
```

## Verify Tier 7

```
python3 -m pytest tests/test_tier7_contacts.py              # mathematics and physics: outlines, the separating axis, impulses
python3 -m pytest tests/test_simulation_contacts.py tests/test_tier7_presets.py   # contacts in scenes, every preset
python3 -m pytest tests/test_viz_contacts.py                # the sandbox's contacts, offscreen
python3 -m pytest tests/test_tier7_notes.py                 # the notes keep step with the code
python3 -m pytest tests/test_tier7_stacking.py -rx          # the trigger to leave: an expected failure
python3 tools/run_preset.py BOX_LANDS_ON_A_CORNER --contacts   # each contact as it is logged
```

## Verify Tier 8

```
python3 -m pytest tests/test_tier8_constraints.py           # mathematics and physics: constraint rows, warm starting
python3 -m pytest tests/test_simulation_constraints.py tests/test_tier8_presets.py  # constraints in scenes, every preset
python3 -m pytest tests/test_tier8_assumptions.py           # every Tier 8 engine assumption enforced
python3 tools/run_preset.py BLOCK_HOLDS_ON_A_SLOPE         # a block held by friction on a slope
```

## Verify Tier 9

```
python3 -m pytest tests/test_tier9_mathematics.py           # mathematics: springs, damping, driving, chains
python3 -m pytest tests/test_tier9_linear.py tests/test_tier9_chain.py  # oscillators and chains with their closed forms
python3 -m pytest tests/test_simulation_systems.py tests/test_tier9_presets.py   # oscillating systems in scenes
python3 -m pytest tests/test_tier9_assumptions.py           # every Tier 9 engine assumption enforced
python3 tools/run_preset.py SPRING_AND_MASS                # a mass on a spring bouncing
```

## Verify Tier 10

```
python3 -m pytest tests/test_tier10_lagrangian.py           # mathematics: Lagrangian, Euler-Lagrange equations, the double pendulum
python3 -m pytest tests/test_tier10_hamiltonian.py tests/test_tier10_modes.py  # Hamiltonian, normal modes, Lyapunov exponents
python3 -m pytest tests/test_tier10_noether.py tests/test_tier10_central.py  # Noether's symmetries, orbits in other universes
python3 -m pytest tests/test_simulation_systems.py tests/test_tier10_presets.py  # systems in scenes, every preset
python3 -m pytest tests/test_tier10_assumptions.py           # every Tier 10 engine assumption enforced
python3 tools/run_preset.py DOUBLE_PENDULUM_TWINS          # twins that separate on chaotic paths
```

## Verify Tier 11a

```
python3 -m pytest tests/test_tier11a_coulomb.py            # mathematics and physics: Coulomb's law, the inverse square
python3 -m pytest tests/test_tier11a_electrostatics.py tests/test_tier11a_dipole.py  # electric fields and potentials
python3 -m pytest tests/test_simulation_electrostatics.py tests/test_tier11a_presets.py  # charged bodies in scenes
python3 -m pytest tests/test_tier11a_assumptions.py         # every Tier 11a engine assumption enforced
python3 tools/run_preset.py LIKE_AND_UNLIKE                # two like charges repel, two unlike attract
```

## Verify Tier 11c

```
python3 -m pytest tests/test_tier11c_yee.py                 # mathematics and physics: the Yee grid, Maxwell's equations
python3 -m pytest tests/test_tier11c_propagation.py         # waves on the grid at the speed of light
python3 -m pytest tests/test_simulation_grid.py tests/test_tier11c_presets.py   # electromagnetic waves in scenes
python3 -m pytest tests/test_tier11c_assumptions.py         # every Tier 11c engine assumption enforced
python3 tools/run_preset.py SHEETS_IN_ONE_DIMENSION        # two sheets of current, one field reaching the other at c
```

## Verify Tier 11d

```
python3 -m pytest tests/test_tier11d_indices.py             # mathematics: refractive indices, Sellmeier's formula
python3 -m pytest tests/test_tier11d_fresnel.py             # physics: Snell's law, Fresnel's equations, refraction and reflection
python3 -m pytest tests/test_tier11d_rays.py tests/test_tier11d_interference.py  # rays through glass, the optical bench
python3 -m pytest tests/test_simulation_optics.py tests/test_tier11d_presets.py  # light in scenes, every preset
python3 -m pytest tests/test_tier11d_assumptions.py         # every Tier 11d engine assumption enforced
python3 tools/run_preset.py NEWTONS_PRISM                  # white light dispersed into a spectrum
```

## Verify Tier 12

```
python3 -m pytest tests/test_tier12_gas.py                  # mathematics and physics: hard discs, collision by collision
python3 -m pytest tests/test_tier12_counting.py             # temperature, pressure, entropy from mechanics
python3 -m pytest tests/test_tier12_distributions.py tests/test_tier12_data.py  # Maxwell-Boltzmann, molecular beams
python3 -m pytest tests/test_simulation_gas.py tests/test_tier12_presets.py  # gas in scenes, every preset
python3 -m pytest tests/test_tier12_assumptions.py          # every Tier 12 engine assumption enforced
python3 tools/run_preset.py REVERSED_GAS                    # a gas run backwards, sensitive to initial conditions
```

## Verify Tier 13a

```
python3 -m pytest tests/test_tier13a_diffusion.py           # mathematics and physics: the diffusion equation, FTCS and Crank-Nicolson
python3 -m pytest tests/test_tier13a_advection.py           # advection, upwind and semi-Lagrangian
python3 -m pytest tests/test_tier13a_projection.py          # pressure projection, incompressible flow
python3 -m pytest tests/test_simulation_continuum.py tests/test_tier13a_presets.py  # fields on a grid in scenes
python3 -m pytest tests/test_tier13a_field.py               # the field and its closed-form checks
python3 tools/run_preset.py DYE_IN_A_STREAM                # a dye spreading into a moving stream
```

## Verify Tier 13b

```
python3 -m pytest tests/test_tier13b_lorentz.py             # mathematics and physics: the Lorentz transformation, 4-vectors
python3 -m pytest tests/test_tier13b_dynamics.py            # relativistic momentum and energy, E = mc squared
python3 -m pytest tests/test_tier13b_data.py                # historical measurements of time dilation and length contraction
python3 -m pytest tests/test_simulation_relativity.py tests/test_tier13b_presets.py  # relativistic motion in scenes
python3 -m pytest tests/test_tier13b_assumptions.py         # every Tier 13b engine assumption enforced
python3 tools/run_preset.py ELECTRONS_AT_THE_ULTIMATE_SPEED  # electrons never reach light's speed
```

## The correctness guide

`docs/guide/correctness.html` is one page on how the engine keeps every number's dimension and proves every error range: the code itself, each derivation, the engine's own results, every assumption, and live instruments that run a port of the arithmetic (`docs/guide/quantity.js`) in the browser. The build writes the page, and nobody edits it by hand: it is made from `docs/guide/template.html`, with code cut from the sources at their line numbers and examples run by the engine as it is built.

```
python3 tools/build_guide.py           # rebuild the page after a change to the engine, the template or the scripts
python3 tools/build_guide.py --check   # exit 1 if the page on disk is stale
python3 -m pytest tests/test_guide.py  # the page is current, its code is the sources', the port matches bit for bit (needs Deno)
```
