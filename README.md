# Physics engine from scratch

A physics engine built one tier at a time, each tier opened by a scenario the tier before it could not handle. Each tier has three cornerstones: the mathematics, the physics, and the simulation. The rules are in `CLAUDE.md`; the full specification is the linked spec document, with a copy in this repository's root.

Every number in the engine carries its unit and a *range*: the interval value ± radius, which holds every value the number's inputs allow, rounding included. Every assumption is written down in code, enforced there, and checked by a test. Every scenario a tier covers can be built, run and read in the sandbox.

The *simulation* is a scene stepped forward, step by step, by an integrator. A *preset* is a ready-made scene, and its *explainer* is the page that explains it. *The sandbox* is `python3 -m viz`, and *the lessons window* is `python3 -m viz.lessons`.

## Status

Every tier from 0 to 19 is on `main`, each with its engine package, its tests and its lesson, 468 presets in all. The specification's tiers (0 to 13b) came first; the tiers beyond it (14a to 19, Phase A's first slices of `docs/plans/tier15_onward.md`) were built on their own branches and merged on 2026-10-16 and 17, one at a time in tier order, each by its own gate (owner item 110). Tier 11b has its engine, Scene support, data and six presets, and no lesson yet; Tiers 14a, 14b, 16a and 17b have engine, runs and lessons and no Scene presets yet. The rest of Phase A, slice by slice, is `docs/plans/phase_a_rest.md`. The rigour sweep (`docs/plans/rigor_sweep.md`, `docs/RIGOR_AUDIT.md`) runs over every tier from behind, and each tier's audit is in `docs/rigor/`.

Tier 0, scalar kinematics (Galilean, 1D), is closed. Its bodies lie on one straight line, and each has a position, a velocity and an acceleration. One clock moves them all together by forward Euler. A *step* is one advance of the clock, and Euler declares the error it leaves out of each step. The *calculator* is the closed-form answer worked out from the formulas x = x₀ + v₀t + ½at² and their kin, and every step is checked against it. A *watch* asks when a body reaches a place or a speed, or when two bodies meet. Its answer is an *event*, and the simulation proves around it a *window*, the stretch of time the event surely lies in. An event is *validated* when its window holds the calculator's moment for it. Twenty-two presets, three of them thought experiments: Achilles and the tortoise, a chase on a moving deck, and one meeting on three worlds. See `docs/tier_notes/tier0.md`.

Tier 1, vector kinematics, brings positions, velocities and accelerations as vectors, in a flat scene of two axes (x along, y up) or a solid one of three (z across), the number of axes chosen per scene. Each axis moves as a Tier 0 body would, so projectile motion is two independent motions at once. Launches are given by angles, through sines and cosines with proven ranges. Relative velocity is subtraction, and each body reports its telemetry. Scenes of two and three axes are built, run, validated axis by axis and read like Tier 0's. Thirty-four presets, three of them on trains: one lob thrown on a train and on the platform, balls fired backwards and forwards from a train, and one ball seen from two trains. See `docs/tier_notes/tier1.md`.

Tier 2, Newtonian dynamics, gives motion a cause. A body has a mass, in kilograms, the units algebra's third base dimension, and forces, vectors of newtons, are applied to it. The forces add as vectors, act for one step and are cleared, and the body's acceleration is their sum over its mass. This is a *body with a mass*; the bodies of Tiers 0 and 1 have none (*bodies without a mass*), and their acceleration is given directly. In a scene, a body's named forces last until changed, a push between two bodies is set as an equal and opposite pair, and the scene's one uniform field gives each body its weight, m g, so every body falls alike, Galileo's result now derived. Twenty-six presets show every scenario the tier covers, from the same push on a cart and a car to a drone hovering. See `docs/tier_notes/tier2.md`.

Tier 3, work, energy and power, measures what forces do. Vectors gain the dot product (a logged re-opening of Tier 1), a force dotted with a displacement is its work, in joules, and ½ m v · v a body's kinetic energy; a uniform field gives a potential energy, zero at the scene's origin, and F · v is power, in watts. Energy is read after the steps, and no step uses it: the readings check the work–energy theorem force by force, and show forward Euler's drift, ½ m g² t dt, while the declared range still holds the energy a body started with. Twenty-two presets show every scenario the tier covers. See `docs/tier_notes/tier3.md`.

Tier 4, momentum, impulse and collisions, gives a body with a mass a radius and lets a scene collide two bodies that touch while closing: elastically, keeping momentum and kinetic energy, or sticking, keeping momentum alone. Every collision is logged and checked, and the sandbox lists it in the Collisions tab. Thirty-three presets, from the stop shot to two balls colliding in mid-air. See `docs/tier_notes/tier4.md` and `docs/walkthrough/tier4.md`.

Tier 5, gravitation and integrators, lets every body with a mass pull every other, F = G m₁ m₂ / r², and lets a scene choose its integrator: forward Euler, symplectic Euler or velocity Verlet. Forces come from potentials by exact differentiation with dual numbers. Under gravitation no closed form follows each body, and the system's momentum and energy are checked instead. Sixty-four presets of gravitation, from Tier 3's falling ball kept by Verlet to Mercury's ellipse and three bodies on a figure eight. See `docs/tier_notes/tier5.md` and `docs/walkthrough/tier5.md`.

The environment (a re-opening of Tiers 1 and 5) makes space and its fields the scene's own. The metric of space is a choice, Euclidean, Manhattan or Chebyshev, with everything else the same. The uniform field and gravitation are fields of the environment: each acts on the set of bodies registered to it, is turned on or off at any moment or at a scheduled one, and is written either as a force, the cause, or as a potential φ, a scalar field whose negative gradient g = −∇φ is the force per kilogram. The scene checks energy, momentum and angular momentum at every step against what the environment promises, and flags a broken promise, an undefined force and every refusal with the assumption it enforces. In taxicab space the two formulations part: the potential keeps energy and loses angular momentum, the force law the reverse. Five presets and the Environment dock. See `docs/tier_notes/tier5.md`, "Force or potential".

The Earth's pull and the World's error (re-openings of Tier 5). There is no uniform gravity near the ground: `scene.set_planet("earth")` pulls each body G M / r² toward the Earth's centre, 6371 km below the origin, 9.82022 m/s² at the ground, and a calculator still follows each body with the pull's variation over a step bounded and declared (A5.27, A5.28). The uniform field stays as an idealisation typed by hand: the guide page `docs/guide/tier5_earth.html` shows for which flights it holds within a run's ranges, and the preset `UNIFORM_FIELD_FROM_NEWTON` drops one ball under each. Under gravitation the World carries how far the run of its inputs' true values can be from its own: a first-order column for each input wider than 2⁻⁴⁰ of itself, G's 67 parts per million among them, a second order by nested dual numbers, a third-order remainder bounded over the box the run can be in, and every rounding (A5.23 to A5.26; the guide page `docs/guide/tier5_world.html`).

Tier 6, rotation and rigid bodies, gives a body a shape, a moment of inertia, an angle and a spin. Flat vectors gain the cross product (a logged re-opening of Tier 1), a force off the centre gives a torque r × F, and α = τ / I turns the body, checked every step against the turning's own calculator. Tier 5's tumbling asteroid is turned by the difference of a planet's pulls. Seventeen presets. See `docs/tier_notes/tier6.md` and `docs/walkthrough/tier6.md`.

Each tier's notes hold its derivations, its literature, every assumption, the measured figures and every departure from the spec; walkthroughs (`docs/walkthrough/`, for Tiers 0 to 10, 11a, 11c, 11d, 12 and 13b) take a reader through their presets in the sandbox, with the sandbox's numbers at each moment. The style the project is written in is `docs/STYLE.md`.

Tier 7, collision detection and impulse-based resolution, finds where two shapes touch and pushes them apart there: a broad phase over bounding boxes, the separating axis test, a contact manifold of up to two points, and sequential impulses that change linear and angular velocity together, j = −(1 + e) u / K, with a coefficient of restitution for the scene and for each pair, and static bodies for floors and walls. A ball on the Earth bounces back to its height at e = 1 and to e² of it at e = 0.5, a box landing on its corner starts to turn, two discs meeting off centre keep momentum, angular momentum and energy, and a stack of three boxes sinks 0.5 mm in 0.2 s and refuses at 0.232 s, Tier 8's trigger. Every contact is logged and checked against the laws it must keep, and the sandbox draws each one's points, normals and pushes. Twenty-two presets, among them a Newton's cradle of discs and dominoes that skate on ice. See `docs/tier_notes/tier7.md` and `docs/walkthrough/tier7.md`.

Tier 8, constraints, friction and a stack that rests, names the constraint: a condition on the bodies' velocities kept by impulses along its rows, Tier 7's contact the first of them. Under Tier 7 three stacked boxes sink 0.506 mm in 0.2 s. Tier 8's solver remembers each persistent contact's impulse from the step before and starts from it (warm starting, A8.6), and after one second the top box stands 6 micrometres below its start. Without the memory, ten Gauss–Seidel passes from zero deliver about four fifths of each weight, and the boxes sink as under Tier 7. Coulomb's law of friction, an empirical law, holds a point at rest with any force up to μ_s N and pushes μ_k N against a point that slides: a steel block on a 30° slope stays put, since mild steel's handbook μ_s = 0.74 holds it on any slope up to atan 0.74 = 36.5°. A distance joint holds two anchors a length apart, a rope holds them at most that length, and a revolute joint pins two bodies at one point; a string over a wheel makes the pulley and Atwood's machine. The ranges a solve's result carries are estimates (A8.8), and a joint island's error is carried in Lohner's turned frame (A8.21). Twenty-three presets, from the stack that rests and Coulomb's repose to Atwood's machine and a cue ball that slides, then rolls. See `docs/tier_notes/tier8.md` and `docs/walkthrough/tier8.md`.

Tier 9, the spring, the swing and a push that takes time, adds the spring between two bodies or a body and a fixed point by Hooke's law, the first term of any smooth potential near its minimum, with a cubic term where a scene asks; the dashpot and drag, forces against the velocity; a driving force F₀ cos(Ωt + φ), resonance, and resonance's counterfeit, self-excitation; contact by a spring, by Hooke's law or Hertz's; a chain of masses on springs, its normal modes its calculator; and a string on a grid stepped by leapfrog, the first field with a state of its own. A chain carries a push at a finite speed: the falling slinky's bottom stays still until 0.2885 ± 0.0005 s, against the continuum's 0.2887 s. A rigid body passes a push across itself within the step, its speed of sound infinite. It is the limit of an elastic body whose speed of sound grows without bound, and for a bar the error of the limit is proven: under a steady push every point stays within (2/3) a τ² of the rigid motion, τ the time sound takes to cross the bar. The exact period of a finite swing comes from the arithmetic-geometric mean. Twenty-five presets, from a block on a spring beside its closed form to the Millennium Bridge's walkers and the Tacoma Narrows twist. See `docs/tier_notes/tier9.md` and `docs/walkthrough/tier9.md`.

Tier 10, the Lagrangian and the Hamiltonian, writes a system's motion from one function, L = T − U, in generalized coordinates, each with its dimension. The engine takes every derivative of L by nested dual numbers, exact within its range, and solves the Euler–Lagrange equations through a mass matrix factored with interval pivots; no derivative is taken by hand, and no symbolic algebra is done. Tier 9's double pendulum, which leaked energy at its joints, keeps its energy within 10⁻⁹ of its swing's over 20 s. The tier adds the Hamiltonian by the Legendre transform; steps that keep phase-space area, Störmer–Verlet and the implicit midpoint rule, each midpoint step proven by Krawczyk's test; Liouville's theorem on a cloud of states; the quantities Noether's theorem keeps, found from L's symmetries; equilibria and normal modes, each root proven; pulls as r⁻ⁿ and the eccentricity vector only the inverse square keeps; twins, the largest Lyapunov exponent and Poincaré's sections. Eleven presets, from double-pendulum twins and the brachistochrone to the Lagrange points and Foucault's pendulum at the Panthéon. See `docs/tier_notes/tier10.md` and `docs/walkthrough/tier10.md`.

Tier 11a, charges, static fields and the Lorentz force, adds charge, a property of a body like its mass, a number of coulombs of either sign, with the ampere a base dimension. Coulomb's law, F = k q₁ q₂ (x₁ − x₂)/|x₁ − x₂|³, is gravitation's twin. It is set beside Coulomb's torsion balance of 1785 and beside the null test of a charged shell, whose field inside is zero only under the inverse square: Cavendish's test of 1773 bounds the exponent's departure δ, in a force 1/r^(2+δ), by |δ| < 1/50, and Williams, Faller and Hill's of 1971 finds δ = (2.7 ± 3.1) × 10⁻¹⁶. Fixed sources give a potential φ and a field E = −∇φ; wires, loops and magnets give B by the Biot–Savart law, with its vector potential A; and the Lorentz force q(E + v × B) moves a charge by the Boris step. A force that depends on the velocity has no potential of the places alone, Tier 10's trigger; the charged L = ½ m v · v − q φ + q v · A gives it through Tier 10's Euler–Lagrange equations. Every field is the field of its sources where they are now (A11.8). Twenty-three presets, from like and unlike charges and Coulomb's balance to Millikan's drop, Thomson's tube and the aurora. See `docs/tier_notes/tier11a.md` and `docs/walkthrough/tier11a.md`.

Tier 11b, induction in the quasi-static limit, adds the magnetic flux through a ring and Faraday's law: a ring whose current is a state, driven by the EMF of a changing flux and held back by its resistance and self-inductance, pushes back on the magnet that drives it, Lenz's law. It adds motional EMF, q v × B on a moving conductor's charges; mutual inductance; the energy kept in a magnetic field; circuits of lumped elements, RC, RL, LC and RLC in closed form, and coupled loops stepped by Kirchhoff's voltage law; the transformer; eddy currents in a copper tube as a stack of rings, the brake a falling magnet feels; and the induced electric field, E = −∂A/∂t, whose lines close on themselves. Every field is still that of its sources' present state, and the quasi-static ratio says how far that can be trusted. The engine, its Scene support (`simulation/induction.py`) and its data (`simulation/datasets/induction.py`: Faraday's ring of 1831, Weber and Kohlrausch's ratio of units) are on `main`; no presets or lesson yet. See `docs/plans/tier11b.md` and `engine/tier11b_induction/`.

Tier 11c, fields that move, gives every interaction light's delay: a sheet of current switched on at t = 0 reaches a second sheet 1 m away after 1 m / c = 3.33564 ns, where every force before it acts at once. Charge conservation demands Maxwell's displacement current, ε₀ ∂E/∂t, in Ampère's law, and with it the two curls make a wave at 1/√(μ₀ ε₀). The Yee grid steps Maxwell's equations on one, two or three axes, E on the edges of each cell and B on its faces; its dispersion is proven, its rounding bounded through its discrete energy, and its truncation estimated by refinement where no proof is practical. Light's measured speeds stand beside the prediction: Weber and Kohlrausch's ratio of units of 1856, 310 740 km/s with no stated uncertainty, is undecided (+3.65%); Foucault's figure of 1862, his bound read as a maximum, disagrees at 6.21σ; Evenson's of 1972 agrees at 1.64σ. A point charge's field comes from its own past (Liénard and Wiechert), an accelerated charge radiates Larmor's power, between moving charges the third law's strong form fails and the field's momentum makes up the difference, and every force so far is looked back on at its finite speed. Thirteen presets, from the two sheets to a dipole that radiates and gravity at light's speed. See `docs/tier_notes/tier11c.md` and `docs/walkthrough/tier11c.md`.

Tier 11d, optics, light in matter and where rays come from, says why light slows in glass: the bound electrons the wave shakes send out a late wave that adds to it. Sellmeier's formula, from electrons bound by springs, its constants fitted to a glass's measured indices, gives the index against wavelength, and Cauchy's two-term formula is its limit far from every resonance. Snell's law and Fresnel's coefficients follow from the boundary conditions, each a closed form in complex arithmetic with proven ranges: N-BK7, n_d = 1.51680, reflects 4.2165% at normal incidence. Ptolemy's table of refraction, from the second century, agrees with the sine law to 70° and disagrees at 80° by 8.21σ, and its second differences, −½° at every step, show its entries were filled in by an arithmetic rule. Foucault's turning mirror of 1850 decides between Newton's corpuscles, faster in water, and the wave, slower. Rays are the short-wavelength limit of the wave, and Snell's law follows from Fermat's least time; the tier adds polarization by Jones's vectors, total reflection and the light that tunnels past it, thin films, two slits, Newton's rings, diffraction and guided light. Twenty-three presets, from Newton's prism and the rainbow to Poisson's spot and Cherenkov's cone. See `docs/tier_notes/tier11d.md` and `docs/walkthrough/tier11d.md`.

Tier 12, statistical mechanics and thermodynamics, reads the motion of many bodies statistically. A gas of hard discs is stepped from collision to collision at the exact moments, each moment computed with ranges, "meets" or "misses" decided only where the ranges decide it. A meeting multiplies an error by about the free path over the radius: in Loschmidt's gas run backwards the error reaches a diameter after about 4.6 collisions per disc, the horizon of the gas, and half the places' ranges are lost by 2.4. A disc past its first undecided event runs on in binary64, counted as lost with its reason. Temperature is the mean kinetic energy per quadratic term; pressure is the momentum the walls receive per unit time, and the virial theorem counts the same pressure from the meetings; entropy is the logarithm of a count of arrangements. Maxwell and Boltzmann's distribution of speeds follows when every arrangement of one energy is equally likely, and Miller and Kusch's beam of 1955 stands beside it. Boyle's air halved and quartered: five tubes of 200 discs give a pressure at 12 spaces 4.058 ± 0.08 times that at 48, beside the calculator's 4.072. The tier adds engines and Carnot's bound, entropy counted and the arrow of time, van der Waals's liquid and vapour, Maxwell's demon as Szilard's engine with Landauer's cost of forgetting, Brownian motion against Perrin, transport, and the Ising model. Fifty-two presets. See `docs/tier_notes/tier12.md` and `docs/walkthrough/tier12.md`.

Tier 13a, continuum mechanics, follows a field on a grid in place of Tier 12's walkers: the concentration c(x, t) of a dye, no molecule followed. 13a.0 solves the diffusion equation ∂c/∂t = D ∂²c/∂x² on one axis by the explicit scheme (FTCS), taken only for r = D dt/dx² ≤ 1/2 (A13a.0.3), and by Crank–Nicolson, stable for every r; at a fixed r both are second order in dx against the Gaussian closed form (measured orders 2.001 and 1.998). 13a.1 carries the dye by a uniform current on a periodic grid, first-order upwind in flux form, refused above a Courant number of one (A13a.1.1). 13a.2 projects a velocity field on a periodic square grid onto one with no divergence, Chorin's projection, and 13a.2.2 drives a walled cavity by its lid, set against Ghia, Ghia and Shin at Re = 100: three grids and Richardson's extrapolation give the limit −0.2137 beside their −0.21090, a gap of 0.0028 against a labelled estimate of 0.0030 (Ghia's figure is a computed reference with no uncertainty printed, held in the record `GHIA_1982` and UNVERIFIED until the table is read). Both flows are Scene systems with an arrows view, every figure they read labelled an estimate computed in floats. Four presets: a drop of dye spreading, a dye in a stream, the Taylor–Green vortex projected, and the lid-driven cavity. See `docs/tier_notes/tier13a.md`.

Tier 13b, special relativity, starts from Einstein's two postulates: the laws are the same in every frame that moves steadily, and light in vacuum moves at c in every such frame (A13.1). A moving clock runs slow by γ = 1/√(1 − v²/c²), a length along the motion is shorter by γ, simultaneity depends on the frame, and the Lorentz transformation keeps the interval. Velocities compose below c; energy and momentum make a 4-vector, kept in collisions, and a body's rest mass is its energy at rest over c². Bertozzi's electrons of 1962 never pass c. Frisch and Smith counted 563 muons an hour on Mount Washington, 1907 m up, at 0.9952 c: the muon's own clock lets 0.752 of them reach the sea, where one clock for all would leave 30.7 an hour, and in the muon's frame the mountain is 1907 m/γ tall. The tier adds the twins, the pole in the barn, motion under a constant force, Newton's mechanics as the slow limit with its model error, gravity whose change travels at c, and the refusal of every force that acts at once (spec A5 relaxed). Seventeen presets, from Bertozzi's electrons and the light clock to the twins and the GPS clock. See `docs/tier_notes/tier13b.md` and `docs/walkthrough/tier13b.md`.

Tier 14a, waves of matter, opens the quantum tiers, the first past the specification on `main`. Davisson and Germer's 54 eV electrons, diffracted by the surface rows of a nickel crystal, peak at a colatitude of 50° (Phys. Rev. 30, 705, 1927, Table I); de Broglie's wavelength h/√(2mE) = 1.669 Å, sent through Tier 11d's grating law with d = 2.15 Å, puts the first order at 50.92°, 0.40σ from the paper, and the 65 V beam 0.45σ from its 44°, each σ = 4°/√3 from the paper's own bound of 0 to 4° on a beam's offset (the record `DAVISSON_GERMER_1927`). The Schrödinger equation is stepped by Crank–Nicolson on a grid with walls, solved by Thomas's algorithm: a free packet spreads as σ₀√(1 + (t/t_s)²), a box's levels come out as n²π²ħ²/2mL², and a packet of 1 eV tunnels through a 3 eV barrier 0.2 nm wide with the packet-averaged transmission 0.1822, each within Richardson's declared error. The electron double slit builds its fringes one seeded electron at a time on an illustrative geometry. Every figure of the runs is computed in floats and Python's `complex` and is labelled an estimate until the complex disc of `mathematics_advanced.md` 2.1 replaces it. The runs are in `simulation/wave_runs.py`; no Scene presets yet. See `docs/tier_notes/tier14a.md` and its audit, `docs/rigor/tier14a_audit.md`.

Tier 14b, the atom, starts from the failure Tier 11c records: a classical electron spirals into the proton in about 1.6 × 10⁻¹¹ s. Here the electron is a standing wave of the radial equation u'' = [−2/r − 2ε] u (l = 0, atomic units), solved by Numerov's method of order 4 and shooting: the levels come out at −1/(2n²) hartree, −13.606 eV at the ground, where ⟨r⟩ = 1.5 a₀ and no lower state exists to fall to. With the reduced mass the Balmer lines H-α, H-β and H-γ come within 0.22 cm⁻¹ of NIST's observed air wavelengths, 656.279(3), 486.135(5) and 434.0472(6) nm (the record `BALMER_AIR`, σ as the ASD prints it), on the side the fine structure and the Lamb shift, left to Tier 16, put them. Every level is an estimate computed in floats, labelled so. No Scene presets yet. See `docs/tier_notes/tier14b.md` and its audit, `docs/rigor/tier14b_audit.md`.

Tier 14c, spin and entanglement, starts from Gerlach and Stern's silver beam of 1922, which a magnet split into two spots where a classical moment would smear one band. A spin one half is a two-component spinor, its measurement along any axis gives ±ħ/2 with Born's probabilities, and three filters at 0°, 45° and 90° pass a quarter of what two crossed filters stop. Two spins in the singlet are correlated as −a·b, and at the standard angles the CHSH sum reaches 2√2 where every local hidden-variable model stays within 2: 4000 seeded singlet pairs give S = 2.873 ± 0.044 and 4000 pairs of Bell's local model 1.933 ± 0.055 (statistical estimates), set beside Hensen and colleagues' S = 2.42 ± 0.20 of 2015 (the record `BELL_TESTS`), 2.0σ from the ideal 2√2 and 2.1σ above the bound, the paper's own p-value 0.039 beside it. Two presets, both in the sandbox with a spin panel and views. See `docs/tier_notes/tier14c.md` and its audit, `docs/rigor/tier14c_audit.md`.

Tier 14d, quantum statistics, counts indistinguishable quanta where Tier 12 counted classical bodies. Its trigger is the Rayleigh–Jeans law: equipartition gives each cavity mode k T, so the energy below 1 THz at 2.72548 K is already 280 times Planck's total a T⁴. Bose's counting of photon states gives Planck's law, its peak at ν = 2.821439 k T/h, 160.229 GHz at COBE FIRAS's T = 2.72548 ± 0.00057 K (Fixsen 2009, the record `FIRAS`), and the total a T⁴ = 4.1747 × 10⁻¹⁴ J/m³ (no measured peak or total is recorded, so no verdict). Fermions fill their states to the Fermi energy, and a white dwarf is held up by that degenerate pressure: Sirius B's mass, 1.018 ± 0.011 M_sun (Bond and colleagues 2017, the record `SIRIUS B`), lies below Chandrasekhar's limit of 1.456 M_sun for two mass units per electron, while a classical gas at 10⁷ K falls short of the pressure gravity demands by a factor of 115. Two presets: the black body beside FIRAS, and Sirius B. See `docs/tier_notes/tier14d.md` and its audit, `docs/rigor/tier14d_audit.md`.

Tier 14e, nuclei, starts from the masses: the eight nuclei of the trigger weigh less than their protons and neutrons, by binding energies read from AME 2020's mass excesses (the record `NUCLEI`, each σ as the AME prints it). Weizsäcker's semi-empirical mass formula, its five terms fitted to the AME table, draws the binding curve, its peak near iron, and the fit's residual standard deviation is the model error carried beside each comparison. Gamow's tunnelling through the Coulomb barrier gives the Geiger–Nuttall law: the logarithm of an alpha emitter's half-life falls as Z/√Q, set against fifteen even-even emitters of NUBASE 2020 (the record `ALPHA_DECAY`), where Po-210 disagrees at 7.85σ with the line fitted to the other fourteen. Two presets: the binding-energy curve and Gamow's alpha decay. See `docs/tier_notes/tier14e.md` and its audit, `docs/rigor/tier14e_audit.md`.

Tier 15a, clocks in gravity, opens general relativity's weak field. Two clocks at rest 22.5 m apart tick alike in Tier 13b, where a clock's rate is set by its speed alone; Pound and Rebka (1960) measured the difference of the two directions' frequency shifts up and down Harvard's tower, (5.13 ± 0.51) × 10⁻¹⁵ (the record `GRAVITY_CLOCKS`). The equivalence principle gives a clock where the potential is Φ the rate √(1 + 2Φ/c²), 1 + Φ/c² to first order with its remainder proven: 2(Φ_top − Φ_bottom)/c² = 4.9169 × 10⁻¹⁵, 0.42σ from the measurement, where Tier 13b's clocks give zero within a width of their own too wide to decide. A GPS clock over a day gains 38.543 μs on one on the equator by the height's share less the speed's, beside Ashby's 38.575 (a prediction, set beside as a statement). The tier re-opens 13b's A13.16: a planet's pull is accepted in a relativistic scene where its weak field holds, its next order carried as a model error. Two presets. See `docs/tier_notes/tier15a.md` and its partial audit, `docs/rigor/tier15a_audit.md`.

Tier 15b, geodesics, starts from Mercury: Newton's law with every planet leaves Clemence's residual of 42.56 ± 0.94 arcseconds a century unexplained, 45σ (Clemence 1947 through Berche and Medina, the records `mercury` and `MERCURY_PERIHELION`). The orbit equation of the Schwarzschild metric, u'' + u = GM/L² + 3GM u²/c², run by RK4 for a century of 415 revolutions, advances the perihelion by 42.98051 arcseconds a century, its step-doubling and twin's-floor estimate 0.00006, within 0.5σ of the residual; the closed form 6πGM/(c²a(1 − e²)) gives 42.98048. Near a black hole of ten solar masses an orbit at 4 r_s precesses by 259° a revolution, and a particle released inside the innermost stable orbit plunges to the horizon in a proper time of 55.14 r_s/c, while its coordinate time grows without bound. Two presets. See `docs/tier_notes/tier15b.md` and its audit, `docs/rigor/tier15b_audit.md`.

Tier 15c, light, bends a ray past the Sun. Newton's law, light as a particle at c, bends a ray at the Sun's limb by Soldner's 0.876 arcseconds; the null orbit of the Schwarzschild metric bends it by 1.751, twice as much. The 1919 eclipse measured 1.98 ± 0.12 at Sobral and 1.61 ± 0.30 at Príncipe, and VLBI measures γ = 0.99983 ± 0.00045 (the record `SUN_BENDS_LIGHT`, its 1919 conventions and VLBI's figure still to be read in the papers); the run's γ is 1 within 3 × 10⁻¹⁰, Soldner's 0. The Shapiro delay of a radar round trip grazing the Sun at an assumed geometry comes out near 256 μs, and the metric's γ − 1 = 0 is set beside Cassini's (2.1 ± 2.3) × 10⁻⁵ (the record `SHAPIRO_DELAY_CASSINI`). Every run figure is an estimate computed in floats. Two presets. See `docs/tier_notes/tier15c.md` and its partial audit, `docs/rigor/tier15c_audit.md`.

Tier 15d, gravitational waves, starts from the Hulse–Taylor pulsar: under Newton's gravity a two-body orbit keeps its energy, so its period stays fixed, while PSR B1913+16's period shrinks at an intrinsic rate of (−2.398 ± 0.004) × 10⁻¹², 600σ from zero (Weisberg and Huang 2016, the record `HULSE_TAYLOR`). Peters and Mathews' quadrupole formula, with the masses found from the timing's ω̇ and γ, predicts −2.40263 × 10⁻¹² with its propagated range, 1.16σ from the measurement. The chirp of GW150914 gives its chirp mass from the frequency and its rate, set beside LIGO's figures (the record `GW150914`), with the post-Newtonian series' breakdown named. Two presets. See `docs/tier_notes/tier15d.md` and its gate audit, `docs/rigor/tier15d_audit.md`.

Tier 16a, relativistic waves, starts where Tier 14a's E = p²/2m breaks: an electron packet of 1 MeV would move at 1.978 c. The Klein–Gordon equation, stepped by leapfrog on a grid, has the dispersion ω² = c²k² + ω_C² and a group velocity below c, 0.9411 c at 1 MeV, with the lattice's own group velocity in closed form. Dirac's equation in one dimension gives a free packet's zitterbewegung, its trembling at 2mc²/ħ, and Klein's step reflects a packet with the probability (7 − 3√5)/2 at the single energy, 0.1474 averaged over the packet, matched by the run's extrapolation. Every run figure is an estimate computed in floats. Engine and tests; no presets yet. See `docs/tier_notes/tier16a.md` and its gate audit, `docs/rigor/tier16a_audit.md`.

Tier 16b, hydrogen's fine structure, starts from the n = 2 doublet: Tier 14b's Schrödinger levels depend on n alone and give 2P3/2 − 2P1/2 = 0, where NIST's levels give 0.3658881(5) cm⁻¹, about 11 GHz (the record `HYDROGEN_LEVELS`). Dirac's levels, Sommerfeld's formula in Dirac's notation, with the reduced mass, split the doublet by 0.36504 cm⁻¹; the residual of −25.361 MHz is the electron's magnetic anomaly, and with a_e = 1.159 652 180 59(13) × 10⁻³ (Fan and colleagues 2023, Tier 0's record, read by Tiers 16b and 17b alike) the budget closes to −7.9 kHz, −0.53σ, inside the recoil and higher radiative scales. Dirac's 2S1/2 and 2P1/2 are one level, so the whole Lamb shift, Lundeen and Pipkin's 1057.845(9) MHz, is left for Tier 17b. The closed forms' figures are estimates computed in floats. Three presets. See `docs/tier_notes/tier16b.md` and its audit, `docs/rigor/tier16b_audit.md`.

Tier 17a, a field on a lattice, quantizes Tier 9's chain of masses: each normal mode is an oscillator with levels (j + ½)ħω, so the vacuum keeps ½ħω in every mode, and the sum depends on the box. With Dirichlet ends the Euler–Maclaurin split of that sum leaves the Casimir energy of a massless field in 1+1 dimensions, −πħc/(24L), which the lattice reaches within 10⁻⁵ at N = 200, 400 and 800, the deviation falling as N grows; the 3D parallel plates' energy follows, and the sphere–plate geometry of Lamoreaux's 1997 measurement is stated through the proximity-force approximation (the records `CASIMIR`, Casimir 1948 and Lamoreaux 1997, as statements until the ± convention is read). The closed forms' figures are estimates computed in floats. One preset. See `docs/tier_notes/tier17a.md` and its audit, `docs/rigor/tier17a_audit.md`.

Tier 17b, quantum electrodynamics as calculators, starts from the electron's anomaly: Dirac's g = 2 gives a_e = 0, and Fan and colleagues (2023) measure a_e = 0.001 159 652 180 59(13), 8.9 × 10⁹σ away (Tier 0's record, the one 16b reads). The series a_e = Σ A_n (α/π)ⁿ, Schwinger's ½ and A2 computed from its closed form, with A3 to A5, the mass-dependent, hadronic and weak terms as records, closes the gap order by order, each truncation carrying its first omitted term as its model error, and leaves −0.4σ against the combined 2.2 × 10⁻¹³. Klein and Nishina's cross section for Compton scattering reduces to Thomson's at low energy. Engine and tests; no presets yet. See `docs/tier_notes/tier17b.md` and its audit, `docs/rigor/tier17b_audit.md`.

Tier 17c, lattice Monte Carlo, finds the two-dimensional Ising model's critical point from Tier 12's Metropolis chains on lattices of 8, 16 and 32 sites a side: Binder's cumulants cross near Onsager's kT_c/J = 2/ln(1 + √2) = 2.269185, and the slope of ln⟨|m|⟩ against ln L there gives β/ν near Yang's 1/8, each with its jackknife standard error, a statistical estimate; the mean field's kT_c/J = 4 is far off. Two presets, the critical coupling by Monte Carlo and the drift with the lattice's size. See `docs/tier_notes/tier17c.md` and its audit, `docs/rigor/tier17c_audit.md`.

Tier 17d, the standard model as calculators, counts the light neutrinos from the Z's width: the one-kind width at tree level, G_F m_Z³/(12√2π) = 165.88 MeV, divides LEP's invisible width 499.0 ± 1.5 MeV into N_ν = 2.984 ± 0.008, 1.95σ from three (the record `electroweak`, LEP's combination with its reanalysis). The Z's total width at tree level, its model error the full standard model's correction, agrees with the measured 2495.2 MeV, as the full standard model's figure does at 0.28σ; the W's mass at tree level from G_F, α and m_Z is 80.94 GeV, and the loop correction Δr the measured mass implies is 3.6 % (the W rows give no verdict, since no loop value is recorded). Three presets. See `docs/tier_notes/tier17d.md` and its audit, `docs/rigor/tier17d_audit.md`.

Tier 18a, cosmology, follows the expansion's history from the Friedmann equation. A matter-only universe decelerates, and distant type Ia supernovae lie fainter than its Einstein–de Sitter curve: Pantheon+SH0ES's 1701 supernovae, 1590 of them above z = 0.01 (the record `pantheon_plus`, the file saved) fit flat ΛCDM with Ω_m = 0.349 ± 0.019, 1.8σ from Planck's 0.3153, while Ω_m = 1 lies 34σ away. The age t₀ = ∫ dz/((1 + z)H) at Planck's parameters is 13.795 Gyr, 0.09σ from Planck's 13.797 ± 0.023 (Table 2, the column of its H₀ and Ω_m), and the oldest globular clusters' age agrees with it while Einstein–de Sitter's 2/(3H₀) disagrees by 7σ; SH0ES's H₀ and Planck's differ by 4.85σ, the Hubble tension. Galaxies drawn as bodies of the scene leave Newton's domain at the larger distances, the model error shown on each. Seven presets. See `docs/tier_notes/tier18a.md` and its audit, `docs/rigor/tier18a_audit.md`.

Tier 19, stars, asks what holds the Sun up and how hot its centre must be. Lane and Emden's equation for a ball of gas, at Eddington's index 3 with the Sun's mass and radius, gives a central temperature of 1.203 × 10⁷ K for the zero-age composition, 23 % below the standard solar model's 1.5696 × 10⁷ K (Bahcall and colleagues 2001; the Sun's figures in the record `SUN`), the gap the model's own idealizations. Eddington's limit, 4πGMc/κ, is 3.82 × 10⁴ L_sun for the Sun, which shines at 2.6 × 10⁻⁵ of it. Saha's ionisation beside Boltzmann's excitation puts the Balmer lines' peak at 9870 K at an electron pressure of 20 N/m², one subtype above A0V's 9700 K in Pecaut and Mamajek's sequence (the record `STELLAR_TYPES`, the table archived with its date). The closed forms' figures are estimates computed in floats. Three presets. See `docs/tier_notes/tier19.md` and its audit, `docs/rigor/tier19_audit.md`.

The book, *Motion, Measured* ([`docs/book/index.html`](docs/book/index.html)), is the project's textbook, written apart from the per-tier lessons in the voice of a teacher, in nine parts whose chapters run along shared arcs (`docs/book/STYLE.md`, `docs/book/OUTLINE.md`). `python tools/build_book.py` builds it from `docs/book/src/`: sections, equations, figures, worked examples and problems numbered across the book, margin notes, figures drawn from the engine's own numbers, applets that run a port of the engine's arithmetic in the browser, and a card for every preset with its command. The contents page lists every part, the chapters written and those in preparation. [`docs/book/README.md`](docs/book/README.md) says how to write a chapter.

The guides (`docs/guide/index.html`) walk through each tier's hardest parts, built from the engine itself: dimensions and error ranges, proven sines and the metric, the calculator's check, the energy account, two points colliding, dual numbers and the curl, the Earth's pull, the World's error, turning in a plane, shapes in contact, constraints, a push that takes time, least action, the Boris step, the Yee grid, the random walk and the interval.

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
engine/tier8_constraints/         constraints, friction, joints and the solve with a memory
    rows.py          a constraint's row: one direction along which an impulse keeps two velocities
    constraint.py    the constraint, named; the solve over its rows, warm started
    contact.py       Tier 7's contact as a constraint: a normal row, a friction row and a memory
    friction.py      Coulomb's law: a static and a kinetic coefficient, and whether a point slides
    joints.py        a distance joint, a rope and a revolute joint
    correction.py    position correction: bodies moved back onto their constraints, the distance declared
    declared.py      the ranges a solve's result carries, estimated (A8.8)
    lohner.py        Lohner's QR method: a joint island's error as a box in a turned frame
    pendulum.py      a pendulum's exact period at any amplitude, with elliptic.py
engine/tier9_oscillation/         springs, damping, driving, chains, the string, the rigid limit
    spring.py        a spring, a dashpot and drag; system.py and stepping.py join and step the bodies
    driving.py       a driving force F₀ cos(Ωt + φ), its work booked
    closed_form.py   the oscillator in closed form, the calculator; linear.py, a run's proven error
    chain.py         a chain of masses on springs: normal modes, dispersion, impedance
    string.py        a string on a grid, the first field with a state of its own, stepped by leapfrog
    rigid_limit.py   the rigid body as the limit of an elastic one, the error proven for a bar
    elliptic.py      the arithmetic-geometric mean and the exact periods it gives
    air_drag.py      air drag that grows with the square of the speed
engine/tier10_analytical/         generalized coordinates, the Lagrangian and the Hamiltonian
    coordinates.py   generalized coordinates, each with a name and a dimension
    lagrangian.py    a system and its equations of motion from L = T − U, by nested dual numbers
    linear.py        the mass matrix factored and solved, in either arithmetic
    catalog.py       named systems: pendulums, a bead on a hoop, a body about a centre
    hamiltonian.py   the Hamiltonian by the Legendre transform
    integrators.py   forward Euler, RK4, Störmer–Verlet and the implicit midpoint rule
    krawczyk.py      Krawczyk's test: exactly one solution in a box
    bands.py         H's proven band under Störmer–Verlet for a linear oscillator
    cloud.py         a cloud of states and the area it holds: Liouville's theorem
    noether.py       a symmetry of L found, and the quantity it keeps promised
    modes.py         equilibria and normal modes
    central.py       a pull as r⁻ⁿ, and the eccentricity vector the inverse square keeps
    chaos.py         twins, the largest Lyapunov exponent and the horizon
    section.py       Poincaré's sections, each crossing in its window
    action.py        the action of a path, and its change when the path is wiggled
    typed.py         a Lagrangian typed as text, read by a parser with no eval
engine/tier11a_charge/            charge, static fields, currents and the Lorentz force
    units.py         the ampere, the coulomb, the volt, the tesla and the constants
    coulomb.py       Coulomb's law among charged bodies, gravitation's twin
    electrostatics.py fixed sources: point charges, shells, dipoles, a uniform field; φ and E = −∇φ
    magnetic.py      B by the Biot–Savart law, with its vector potential A
    dipole.py        a magnet, a point dipole, in a magnetic field: U = −m · B, the force and the torque
    lorentz.py       the Lorentz force q(E + v × B) and the Boris step
    charged_world.py charged bodies stepped together by Boris through the fields
    lagrangian.py    the Lorentz force from the charged Lagrangian
engine/tier11b_induction/         induction in the quasi-static limit
    flux.py          the flux through a ring, and the inductances
    ring.py          a ring whose current is a state, driven by Faraday's law
    magnet_and_ring.py a magnet on a ring's axis and the ring that pushes it back
    motional.py      motional EMF, q v × B on a moving conductor's charges
    induced_field.py the induced electric field, E = −∂A/∂t
    field_energy.py  the energy kept in a magnetic field
    circuit.py       RC, RL, LC and RLC in closed form; network.py, coupled loops by Kirchhoff
    transformer.py   two coupled coils in their steady state
    eddy.py          eddy currents in a copper tube as a stack of rings
    quasi_static.py  the quasi-static ratio: how far fields of the present state can be trusted
engine/tier11c_fields_that_move/  Maxwell's equations on a grid, fields from the past
    yee.py           Maxwell's equations on a Yee grid of one, two or three axes: E on edges, B on faces
    dispersion.py    the grid's dispersion, proven; refinement.py, its truncation estimated
    grid_rounding.py the grid's rounding, bounded through its discrete energy
    field_momentum.py the field's energy and momentum, Poynting's theorem kept on the grid
    layer_reflection.py the absorbing layer's reflection, measured
    retarded.py      the retarded time, Liénard and Wiechert's field, Heaviside's
    radiation.py     Larmor's power, the dipole's pattern, the size of the radiation reaction left out
    galilean.py      Maxwell's equations seen by Galileo's rules: the test they fail
    propagation.py   every force so far, looked back on at its finite speed
engine/tier11d_optics/            light in matter, rays, waves that add
    complex_numbers.py complex numbers whose parts carry ranges
    indices.py       the index against wavelength: Sellmeier's and Cauchy's formulas
    fresnel.py       Snell's law and Fresnel's equations at a flat boundary
    rays.py          rays traced through flat and round surfaces; paraxial.py, lenses and mirrors
    graded.py        rays in a graded index: the mirage
    deviation.py     the turning by a drop or a prism, and its least
    polarization.py  Jones's vectors and Malus's law
    layers.py        thin layers: films, coatings, gaps
    interference.py  Young's slits, gratings, Newton's rings, Michelson's interferometer
    diffraction.py   slits, edges, round holes and discs by scalar wave theory
    guides.py        a fibre and a waveguide's cutoff
    scattering.py    scattering by molecules: why the sky is blue
engine/tier12_thermodynamics/     many bodies read statistically
    gas.py           hard discs stepped from collision to collision; meeting.py, heap.py, cells.py, walls.py
    arithmetic.py    proven ranges, and binary64 past the horizon of proof
    diagnostics.py   temperature and pressure, read from bodies and walls
    distributions.py the distributions of speeds a gas is tested against
    equations_of_state.py the ideal gas and hard discs, Z = P V / (N k T)
    cycles.py        quasi-static processes and the engines' cycles; piston.py, moving_wall.py
    counting.py      entropy counted, the second law as a tendency, the arrow of time
    van_der_waals.py van der Waals's equation, its critical point, liquid and vapour
    brownian.py      Brownian motion and the count of atoms; einstein.py, Einstein's relation
    transport.py     viscosity, heat conduction and diffusion in a dilute gas
    ising.py         the Ising model; ising_exact.py, its exact results; montecarlo.py, their statistics
engine/tier13a_continuum/         a field on a grid
    diffusion.py     13a.0: diffusion on one axis, explicit (FTCS) and Crank–Nicolson
    advection.py     13a.1: advection by a uniform current, upwind in flux form, on a periodic grid
    projection.py    13a.2: the pressure projection on a periodic square grid
    cavity.py        13a.2.2: the lid-driven cavity on a staggered grid
engine/tier13b_relativity/        special relativity
    lorentz.py       the Lorentz transformation: γ, proper velocity, rapidity, velocities composed, Doppler
    spacetime.py     events and 4-vectors, measured by the Minkowski product
    light_clock.py   a light clock, its mirrors across, along or at any angle to its motion
    dynamics.py      a body at any speed below light's, and a flash of light
    collisions.py    collisions and emissions that keep the 4-momentum, and the rest mass they leave
    closed_form.py   the exact motion under a constant force
    limits.py        Newton's mechanics as the slow limit, its model error in closed form
    gravity.py       Newton's pull aimed at the source's retarded place
engine/tier14a_waves_of_matter/   waves of matter
    grid.py          a grid with walls, its Laplacian and the Thomas solve
    schrodinger.py   the Crank–Nicolson step, its norm checked against its rounding budget
    observables.py   the norm, the mean place, the spread and the overlap on the grid
    diffraction.py   de Broglie's wavelength, its relativistic bound, and the orders of a row
    double_slit.py   the two-slit pattern at de Broglie's wavelength
engine/tier14b_atom/              the atom
    radial.py        the radial equation for l = 0 by Numerov's method and shooting, the levels and <r>
    balmer.py        the Balmer lines with the reduced mass, in vacuum and in air
engine/tier14c_spin/              spin and entanglement
    spinor.py        a spin one half as a two-component state
    pauli.py         the Pauli matrices and a spin's component along a direction
    measurement.py   a measurement along an axis, its Born probabilities and a seeded draw
    two_spin.py      two spins, the singlet, the joint draw and the CHSH sum
    local.py         Bell's local hidden-variable model
    beam.py          a beam of spins through a magnet
engine/tier14d_statistics/        quantum statistics
    photons.py       the cavity's modes, Rayleigh–Jeans, Planck's law, its peak and a T^4
    fermions.py      a Fermi gas: its energy, its degenerate pressure, relativistic and not
    lane_emden.py    Lane's equation for a polytrope, and Chandrasekhar's limit
engine/tier14e_nuclei/            nuclei
    binding.py       binding energies from atomic mass excesses
    semf.py          the semi-empirical mass formula and its fit
    alpha.py         Gamow's tunnelling and the Geiger-Nuttall law
engine/tier15a_clocks_in_gravity/ clocks in gravity
    metric.py        the weak-field metric and the Newtonian potential, its next order
    clocks.py        a clock's rate at rest, the first-order shift with its proven remainder, proper time along a path
    schwarzschild.py the exact static clock outside a mass
engine/tier15b_geodesics/         geodesics of the Schwarzschild metric
    orbit.py         the orbit equation in u = 1/r and its RK4 step
    perihelion.py    a run's perihelia, the advance per orbit and per century, the closed form
    radii.py         the effective potential, the circular orbits and the innermost stable one
    plunge.py        a fall inside the innermost stable orbit, in proper and coordinate time
engine/tier15c_light/             light in the Sun's field
    deflection.py    the null orbit's deflection, Soldner's half, the series, γ from a deflection
    shapiro.py       the Shapiro delay along the null geodesic, its closed form and the metric's γ
engine/tier15d_waves/             gravitational waves
    inspiral.py      Peters and Mathews' period derivative, the masses from the timing, the periastron shift
    chirp.py         a chirp's frequency, its rate, the chirp mass and the time to coalescence
engine/tier16a_relativistic/      relativistic waves
    klein_gordon.py  the Klein-Gordon equation by leapfrog, its dispersion and the lattice group velocity
    dirac.py         Dirac's equation in one dimension, a packet's zitterbewegung
    klein.py         a Dirac packet at a potential step, Klein's reflection
engine/tier16b_fine_structure/    hydrogen's fine structure
    dirac.py         Dirac's levels of hydrogen and their expansion to order alpha^4
    fine_structure.py the n = 2 doublet with the reduced mass, the anomaly's part, the Lamb residual
engine/tier17a_fields/            a scalar field on a lattice
    casimir.py       the lattice's modes, the vacuum energy, its Euler-Maclaurin split, the Casimir energy and force
engine/tier17b_qed/               QED as calculators
    anomaly.py       the electron's anomaly as a series in alpha/pi, each order with its model error
    klein_nishina.py Compton scattering's cross section and its Thomson limit
engine/tier17c_lattice/           lattice Monte Carlo
    criticality.py   Binder's cumulant, its crossing, and beta/nu from the lattice sizes
engine/tier17d_standard_model/    the standard model as calculators
    fermions.py      the fermions' couplings to the Z
    widths.py        the Z's partial widths at tree level with the QCD factor, the neutrino count
    wmass.py         the W's mass at tree level and the loop correction the measured mass implies
engine/tier18a_cosmology/         the expansion's history
    friedmann.py     H(z), the distances and the distance modulus of flat and curved models
    expansion.py     the scale factor's history and the age
    fit.py           Omega_m fitted to the supernovae by chi-squared
engine/tier19_stars/              stars
    structure.py     Lane and Emden's polytropes, the central pressure and temperature
    eddington.py     Eddington's limiting luminosity
    saha.py          Saha's ionisation and Boltzmann's excitation, the Balmer lines' peak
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

Among the preset keys are, for Tier 0, BALL_DROP, CAR_FROM_REST, HALVING_THE_STEP, EULER_ERROR_GROWS, TIMES_SQUARED, ODD_NUMBERS, THROWN_UP, LEDGE_THROW, BRAKING_CAR, CRUISING, CHASE, HEAD_ON, DROPPED_AND_THROWN, ROCKET, TRIP, ACHILLES_AND_THE_TORTOISE, CHASE_ON_A_MOVING_DECK and ONE_MEETING_ON_THREE_WORLDS; for Tier 1, LAUNCH_45, SAME_UPWARD_SPEED, COMPLEMENTARY_ANGLES, ROLLED_OFF_A_TABLE, SEMI_PARABOLA, MONKEY_AND_HUNTER, CLIFF_LAUNCH, KICK_TO_THE_SIDE (three axes), RIVER_CROSSING, RAIN_AND_CAR, SIDEWAYS_BURN, GALILEOS_CHORDS, SLANTED_ACCELERATION, THROWN_AT_A_WALL, PASSING_SHIPS, CROSSING_STRAIGHT_OVER, BALL_FROM_A_MOVING_CART, CLIMB_IN_A_CROSSWIND (three axes), CATCH_ON_A_TRAIN, FIRED_BACKWARDS_FROM_A_TRAIN and ONE_BALL_TWO_TRAINS; for Tier 2, CART_AND_CAR, BLOCK_PUSHED, MASSES_FALL_TOGETHER, CANNON_PUSH, FIRST_LAW, FORCES_ADD, TUG_OF_WAR, SKATERS_PUSH_APART, SKATERS_WITHOUT_THE_THIRD_LAW, PAIR_PUSHES_ITSELF, PULLED_TOGETHER, CRATE_ON_THE_MOON, MASSES_ON_ONE_PATH, WIND_ON_LIGHT_AND_HEAVY, CROSSWIND_KICK (three axes), MODEL_ROCKET, DOCKING and HOVER; for Tier 3, DROP_ENERGY, EULER_ENERGY_DRIFT, BLOCK_WORK, THROWN_UP_ENERGY, LAUNCH_ENERGY, SAME_SPEED_ANY_DIRECTION, WORK_BY_WEIGHT, SIDEWAYS_WORK, CAR_POWER, ROCKET_WORK, BRAKING_WORK, SAME_WORK_TWO_RATES, PUSH_APART, ZERO_OF_POTENTIAL, HEAVY_AND_LIGHT_ENERGY, KICKS_IN_SPACE (three axes) and DRONE_CLIMB (three axes); for Tier 4, STOP_SHOT, PASSING_THROUGH, GLIDERS_EXCHANGE, BOWLING, TENNIS_AND_BASKETBALL, GLIDERS_STICK, REAR_END, TACKLE, CROSSROADS, CUT_SHOT, GLANCING_PUCKS, COLLISION_IN_SPACE (three axes), ROW_OF_BALLS, AIR_TABLE, SLED_PUSH, PUCK_STRUCK_SIDEWAYS, GLIDERS_PUSHED_APART and THROWN_AT_EACH_OTHER; for Tier 5, VERLET_ENERGY_KEPT, SYMPLECTIC_FALL, SATELLITE_VERLET, SATELLITE_SYMPLECTIC, SATELLITE_EULER, MERCURY_ELLIPSE, ESCAPE_SPEED, BINARY_STARS, EARTH_AND_MOON, FIGURE_EIGHT, FALL_FROM_THE_MOONS_DISTANCE, BALLS_PULL_AS_THEY_FALL, ORBIT_RAISING_BURN, EUCLIDEAN_ORBIT, TAXICAB_ORBIT_BY_POTENTIAL, TAXICAB_ORBIT_BY_FORCE, FIELD_WITH_MEMBERS, FIELD_TURNED_OFF and UNIFORM_FIELD_FROM_NEWTON; for Tier 6, SPINNING_WHEEL, MOTOR_SPINS_A_WHEEL, BRAKED_FLYWHEEL, ONE_TORQUE_THREE_SHAPES and SPINNING_BATON; for Tier 7, BALL_BOUNCES_BACK, BALL_BOUNCES_LOWER, BOX_LANDS_ON_A_CORNER, DISCS_MEET_OFF_CENTRE, THREE_BOX_STACK, NEWTONS_CRADLE, SUPERBALL_IN_A_BOX, DOMINOES_ON_ICE, BALL_BOUNCES_ON_THE_MOON, BALL_OFF_A_WALL, ROD_STRUCK_OFF_CENTRE and CORNER_SENDS_IT_BACK. `python tools/run_preset.py --list` lists them with their titles, and `python tools/run_preset.py KEY` runs one and prints what the sandbox shows.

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
python3 -m pytest tests/test_tier8_constraints.py           # friction that grips and lets go, joints that hold, a pendulum's period
python3 -m pytest tests/test_tier8_lohner.py tests/test_tier8_turn_within.py   # the ranges joints and contacts carry
python3 -m pytest tests/test_tier8_pulley.py tests/test_tier8_rolling.py tests/test_tier8_repose_scene.py
python3 -m pytest tests/test_tier8_presets.py tests/test_tier8_assumptions.py  # every preset; every Tier 8 assumption enforced
python3 -m pytest tests/test_tier8_hung_from_a_spring.py -rx   # the trigger to leave: an expected failure
python3 tools/run_preset.py BLOCK_HOLDS_ON_A_SLOPE         # a block held by friction on a slope
```

## Verify Tier 9

```
python3 -m pytest tests/test_tier9_mathematics.py           # exp and log, the arithmetic-geometric mean, the closed forms
python3 -m pytest tests/test_tier9_springs.py tests/test_tier9_linear.py tests/test_tier9_chain.py tests/test_tier9_string.py
python3 -m pytest tests/test_tier9_rigid_limit.py           # the rigid body as a limit, its error proven for a bar
python3 -m pytest tests/test_tier9_scene.py tests/test_tier9_presets.py   # springs in the Scene, every preset
python3 -m pytest tests/test_tier9_assumptions.py           # every Tier 9 assumption enforced
python3 -m pytest tests/test_tier9_double_pendulum.py -rx   # the trigger to leave: an expected failure
python3 tools/run_preset.py SPRING_AND_MASS                # a block on a spring beside its closed form
```

## Verify Tier 10

```
python3 -m pytest tests/test_tier10_lagrangian.py           # Tier 9's double pendulum from L = T − U
python3 -m pytest tests/test_tier10_hamiltonian.py tests/test_tier10_implicit.py tests/test_tier10_cloud.py
python3 -m pytest tests/test_tier10_noether.py tests/test_tier10_modes.py tests/test_tier10_central.py tests/test_tier10_twins.py
python3 -m pytest tests/test_tier10_presets.py tests/test_tier10_assumptions.py   # every preset; every assumption enforced
python3 -m pytest tests/test_tier10_charged_pith_balls.py -rx   # the trigger to leave
python3 tools/run_preset.py DOUBLE_PENDULUM_TWINS          # two double pendulums that part
```

## Verify Tier 11a

```
python3 -m pytest tests/test_tier11a_coulomb.py            # Coulomb's law, gravitation's twin, the shell's null test
python3 -m pytest tests/test_tier11a_magnetic.py tests/test_tier11a_lorentz.py tests/test_tier11a_lagrangian.py
python3 -m pytest tests/test_tier11a_presets.py tests/test_tier11a_history_presets.py tests/test_tier11a_current_presets.py
python3 -m pytest tests/test_tier11a_assumptions.py tests/test_tier11a_triggers.py
python3 tools/run_preset.py LIKE_AND_UNLIKE                # two like charges repel, two unlike attract
```

## Verify Tier 11b

```
python3 -m pytest tests/test_tier11b_magnet_into_a_ring.py tests/test_tier11b_motional.py tests/test_tier11b_induced_field.py
python3 -m pytest tests/test_tier11b_circuits.py tests/test_tier11b_brakes_and_machines.py tests/test_tier11b_data.py
python3 -m pytest tests/test_tier11b_scene.py tests/test_tier11b_assumptions.py
```

## Verify Tier 11c

```
python3 -m pytest tests/test_tier11c_fields_that_move.py   # the Yee grid of one, two and three axes; the sheets
python3 -m pytest tests/test_tier11c_dispersion.py tests/test_tier11c_poynting.py tests/test_tier11c_layer.py
python3 -m pytest tests/test_tier11c_retarded.py tests/test_tier11c_third_law.py tests/test_tier11c_look_back.py
python3 -m pytest tests/test_tier11c_data.py tests/test_tier11c_presets.py tests/test_tier11c_assumptions.py
python3 tools/run_preset.py SHEETS_IN_ONE_DIMENSION        # two sheets of current, the far one reached after 1 m / c
```

## Verify Tier 11d

```
python3 -m pytest tests/test_tier11d_light_at_a_boundary.py   # Snell's law and Fresnel's coefficients, N-BK7's 4%
python3 -m pytest tests/test_tier11d_rays.py tests/test_tier11d_waves_that_add.py tests/test_tier11d_polarized_and_guided.py
python3 -m pytest tests/test_tier11d_data.py tests/test_tier11d_scene.py tests/test_tier11d_presets.py
python3 -m pytest tests/test_tier11d_assumptions.py         # every Tier 11d assumption enforced
python3 tools/run_preset.py NEWTONS_PRISM                  # white light dispersed into a spectrum
```

## Verify Tier 12

```
python3 -m pytest tests/test_tier12_gas.py                  # hard discs stepped from collision to collision
python3 -m pytest tests/test_tier12_counting.py tests/test_tier12_cycles.py tests/test_tier12_ising.py
python3 -m pytest tests/test_tier12_data.py tests/test_tier12_scene_gas.py tests/test_tier12_gas_presets.py
python3 -m pytest tests/test_tier12_assumptions.py          # every Tier 12 assumption enforced
python3 -m pytest tests/test_tier12_hot_electron_gas.py -rx # the trigger to leave
python3 tools/run_preset.py REVERSED_GAS                    # Loschmidt's gas run backwards
```

## Verify Tier 13a

```
python3 -m pytest tests/test_tier13a_diffusion.py           # 13a.0: a drop of dye spreading, FTCS and Crank–Nicolson
python3 -m pytest tests/test_tier13a_advection.py tests/test_tier13a_stream.py   # 13a.1: a dye in a stream
python3 -m pytest tests/test_tier13a_projection.py tests/test_tier13a_cavity.py  # 13a.2 and 13a.2.2
python3 -m pytest tests/test_tier13a_field.py tests/test_tier13a_presets.py      # the grid as a Scene system, the presets
python3 -m pytest tests/test_tier13a_flow_scene.py tests/test_tier13a_flow_presets.py tests/test_viz_flow.py  # the flows
python3 tools/run_preset.py DYE_IN_A_STREAM                # a dye carried by a current
```

## Verify Tier 13b

```
python3 -m pytest tests/test_tier13b_spacetime.py           # events, the interval, the Lorentz transformation
python3 -m pytest tests/test_tier13b_dynamics.py tests/test_tier13b_light_clock.py tests/test_tier13b_twins.py
python3 -m pytest tests/test_tier13b_data.py tests/test_tier13b_scene.py tests/test_tier13b_presets.py
python3 -m pytest tests/test_tier13b_assumptions.py tests/test_tier13b_finite_propagation.py
python3 -m pytest tests/test_tier13b_gps_clock.py -rx       # the trigger to leave
python3 tools/run_preset.py ELECTRONS_AT_THE_ULTIMATE_SPEED  # Bertozzi's electrons never pass c
```

## Verify Tier 14a

```
python3 -m pytest tests/test_tier14a_davisson_germer.py     # the trigger: Davisson and Germer's 54 eV beam at 50 degrees
python3 -m pytest tests/test_tier14a_grid.py tests/test_tier14a_schrodinger.py tests/test_tier14a_presets.py
python3 -m pytest tests/test_tier14a_diffraction.py tests/test_tier14a_tunnelling.py tests/test_tier14a_double_slit.py
python3 -m pytest tests/test_tier14a_assumptions.py tests/test_tier11c_classical_atom.py -rx   # 14b's trigger, red
```

## Verify Tier 14b

```
python3 -m pytest tests/test_tier14b_atom.py              # the trigger: the ground state at -1/2 hartree, <r> = 1.5 a0
python3 -m pytest tests/test_tier14b_balmer.py tests/test_tier14b_assumptions.py   # the Balmer lines against NIST
```

## Verify Tier 14c

```
python3 -m pytest tests/test_tier14c_stern_gerlach.py       # the trigger: the beam lands in two spots
python3 -m pytest tests/test_tier14c_three_filters.py tests/test_tier14c_singlet.py tests/test_tier14c_local_model.py
python3 -m pytest tests/test_tier14c_scene.py tests/test_tier14c_presets.py tests/test_tier14c_data.py tests/test_tier14c_controls.py
python3 tools/run_preset.py BELL_CHSH                         # the singlet against the local model, beside Hensen's S
```

## Verify Tier 14d

```
python3 -m pytest tests/test_tier14d_statistics.py         # the trigger: Rayleigh-Jeans against Planck
python3 -m pytest tests/test_tier14d_fermions.py tests/test_tier14d_presets.py   # white dwarfs; FIRAS and Sirius B
```

## Verify Tier 14e

```
python3 -m pytest tests/test_tier14e_trigger.py            # the trigger: nuclei weigh less than their parts
python3 -m pytest tests/test_tier14e_semf.py tests/test_tier14e_alpha.py tests/test_tier14e_presets.py
```

## Verify Tier 15a

```
python3 -m pytest tests/test_tier15a_trigger.py            # the trigger: Pound and Rebka against Tier 13b's clocks
python3 -m pytest tests/test_tier15a_metric.py tests/test_tier15a_clocks.py tests/test_tier15a_presets.py
python3 -m pytest tests/test_tier15a_relaxation.py tests/test_tier15a_assumptions.py   # A13.16 re-opened
```

## Verify Tier 15b

```
python3 -m pytest tests/test_tier15b_trigger.py            # the trigger: Mercury's residual after the planets
python3 -m pytest tests/test_tier15b_orbit.py tests/test_tier15b_radii.py tests/test_tier15b_plunge.py tests/test_tier15b_assumptions.py
```

## Verify Tier 15c

```
python3 -m pytest tests/test_tier15c_trigger.py            # the trigger: Soldner's half against 1919
python3 -m pytest tests/test_tier15c_shapiro.py tests/test_tier15c_shapiro_preset.py tests/test_tier15c_assumptions.py
```

## Verify Tier 15d

```
python3 -m pytest tests/test_tier15d_inspiral.py           # the trigger: the Hulse-Taylor pulsar's decay
python3 -m pytest tests/test_tier15d_chirp.py tests/test_tier15d_gw150914.py tests/test_tier15d_presets.py tests/test_tier15d_assumptions.py
```

## Verify Tier 16a

```
python3 -m pytest tests/test_tier16a_trigger.py -rx        # the trigger: 1.978 c from E = p^2/2m
python3 -m pytest tests/test_tier16a_klein_gordon.py tests/test_tier16a_dirac.py tests/test_tier16a_klein.py
```

## Verify Tier 16b

```
python3 -m pytest tests/test_tier16b_fine_structure.py -rx # the trigger: Schrodinger's zero against NIST's doublet
python3 -m pytest tests/test_tier16b_levels.py tests/test_tier16b_presets.py tests/test_tier16b_assumptions.py
```

## Verify Tier 17a

```
python3 -m pytest tests/test_tier17a_fields.py             # the trigger: the chain's vacuum energy and the Casimir term
python3 -m pytest tests/test_tier17a_presets.py
```

## Verify Tier 17b

```
python3 -m pytest tests/test_tier17b_data.py               # the trigger: a_e = 0 against Fan et al. 2023
python3 -m pytest tests/test_tier17b_anomaly.py tests/test_tier17b_klein_nishina.py
```

## Verify Tier 17c

```
python3 -m pytest tests/test_tier17c_criticality.py        # the crossing against Onsager, beta/nu against Yang (slow)
```

## Verify Tier 17d

```
python3 -m pytest tests/test_tier17d_neutrinos.py          # the trigger: how many kinds of light neutrino
python3 -m pytest tests/test_tier17d_widths.py tests/test_tier17d_wmass.py tests/test_tier17d_presets.py
python3 tools/run_preset.py COUNTING_NEUTRINOS
```

## Verify Tier 18a

```
python3 -m pytest tests/test_tier18a_cosmology.py          # the trigger: the supernovae against Einstein-de Sitter
python3 -m pytest tests/test_tier18a_data.py tests/test_tier18a_expansion.py tests/test_tier18a_supernovae.py tests/test_tier18a_presets.py
python3 tools/run_preset.py AGE_OF_THE_UNIVERSE
```

## Verify Tier 19

```
python3 -m pytest tests/test_tier19_stars.py               # the trigger: what holds the Sun up
python3 -m pytest tests/test_tier19_eddington.py tests/test_tier19_saha.py tests/test_tier19_presets.py tests/test_tier19_assumptions.py
```

## The correctness guide

`docs/guide/correctness.html` is one page on how the engine keeps every number's dimension and proves every error range: the code itself, each derivation, the engine's own results, every assumption, and live instruments that run a port of the arithmetic (`docs/guide/quantity.js`) in the browser. The build writes the page, and nobody edits it by hand: it is made from `docs/guide/template.html`, with code cut from the sources at their line numbers and examples run by the engine as it is built.

```
python3 tools/build_guide.py           # rebuild the page after a change to the engine, the template or the scripts
python3 tools/build_guide.py --check   # exit 1 if the page on disk is stale
python3 -m pytest tests/test_guide.py  # the page is current, its code is the sources', the port matches bit for bit (needs Deno)
```
