# The book's outline

## Motion, Measured: classical physics from the ground up, with an engine that checks every step

The book follows the engine's tiers, which follow the order in which the ideas became necessary, but its chapters
are cut by the argument and not by the tiers: a tier may give two chapters, two tiers one. Each part is an arc.
`docs/book/STYLE.md` says how it is written.

## The six threads

1. What we can know, and how well. A number with its range (Chapter 1) → an integrator's declared error → the
   calculator that checks every step → measured data with its uncertainty and the verdict in σ → statistical
   verdicts over ensembles → the limits relativity and quantum mechanics set (Epilogue).
2. Invariance and conservation. Galileo's ship → inertial frames and the first law → momentum from a pair that
   cannot push itself along → energy from laws unchanged in time → angular momentum from isotropy, broken in
   taxicab space → Noether's theorem stated whole (Part VI) → Lorentz invariance (Part IX).
3. Action at a distance, and its end. Forces that act at once → the rigid body, a push that arrives everywhere
   at once → the speed of sound in a chain (Part V) → fields with their own state → retarded fields at c (Part VII)
   → no rigid bodies, and gravity at c (Part IX, Epilogue).
4. How a computer integrates the laws. Forward Euler and its drift → symplectic Euler and velocity Verlet →
   Richardson's estimate → interval arithmetic → sequential impulses → symplectic structure (Part VI) → grids for
   fields (Part VII) → event-driven gases (Part VIII).
5. The history. Galileo → Kepler and Newton → Euler, Lagrange, Hamilton → Coulomb, Faraday, Maxwell →
   Boltzmann → Michelson, Lorentz, Einstein, each step forced by a measurement the old theory could not meet.
6. From discrete to continuous (the owner's item 86, relayed by the coordinator; `docs/plans/discrete_to_continuous.md`).
   The real line and the float → the derivative and the step → the rigid body as a limit of lumps → the string from
   the chain → charge and current, the delta and distributions → the thermodynamic limit and the fluid → the quantum
   levels and the lattice, each passage with its theorem, its criterion and its model error.

## Part I. Describing motion (Tiers 0 and 1)

1. Numbers that know their own error. Why a simulation must say how wrong it may be; binary64, rounding,
   ranges, dimensions; the engine's arithmetic (Tier 0's `Quantity`). Opens on a calculation that goes quietly
   wrong.
2. Falling. Galileo's inclined planes and the odd numbers (his own data, folio 107v; folio 116v is the projection experiment of Chapter 3); uniform acceleration; the
   first integrator and its error, halving dt; the calculator that checks the simulation. Zeno's race as the limit
   the step approaches.
3. Space. Why a position is a vector; independence of the axes; projectiles; Galileo's ship, the first
   statement of relativity; the metric of space, and what changes in taxicab space; motion along a curve: tangent and normal, the radius of curvature, polar components, uniform circular motion, Huygens's v²/r and his evolutes.

### Interlude A. How a computer adds

Floating point, error-free transformations, interval arithmetic, and why the
engine rounds every radius up.

## Part II. Causes (Tiers 2 to 4)

4. Force and mass. The first law as the definition of an inertial frame; the second as the definition of force
   and mass together; weight and the equality of the two masses; the elevator. The frame that is not inertial, and
   the fictitious forces that rescue the first law.
5. Work and energy. The work-energy theorem; potential energy; energy conservation as the consequence of laws
   unchanged in time, and a field switched on and off to break it; Euler's energy drift measured.
6. Momentum and collisions. The third law, a pair that cannot push itself along; momentum from space the same
   everywhere; elastic and sticking collisions; Newton's own collision experiments in the Principia.

## Part III. The heavens (Tier 5)

7. Universal gravitation. Newton's Moon test (the 1/3600); Kepler's laws from Newton's; Cavendish; the real
   pull at the ground and the uniform field as its limit, with the bound.
8. The long run. Integrators for orbits; why explicit Euler spirals out; symplectic methods; Richardson's
   estimate of the World's error; three bodies and no closed form; the figure-eight.
9. Fields and potentials. The field as a function of place; the gradient, the curl and the divergence by dual
   numbers; when a force has a potential; Gauss's law.

### Interlude B. Truncation, rounding and the declared error

Local and global error, the order of a method,
Richardson extrapolation, stability; how each enters a range.

## Part IV. Bodies with extent (Tiers 6 to 8)

10. Rotation. Torque, the moment of inertia, angular momentum; the tumbling asteroid; the Moon's locked face.
11. Contact. Where two shapes touch (the separating axis test), the impulse at a point, restitution; Newton's
    ratios; the rigid body as the infinite speed of sound, named as the model's edge.
12. Constraint and friction. Coulomb's and Amontons's laws with their data; constraints as forces that do no
    work; warm starting and the stack that stands; the pendulum on a joint.

### Interlude C. Solving many contacts at once

Sequential impulses as an iterative solver; projection; convergence.

## Part V. Vibration and waves (Tier 9)

13. Oscillators. Hooke's law; simple harmonic motion; damping and resonance (Tacoma Narrows, the Millennium
    Bridge); the pendulum's exact period by the arithmetic-geometric mean.
14. Waves, and the speed of a push. The chain of masses and its continuum limit; the speed of sound; the falling
    slinky whose bottom waits; the rigid body recovered as a limit with its bound.

## Part VI. The principle of least action (Tier 10)

15. Lagrange. Generalized coordinates; the Euler-Lagrange equations; derivatives by dual numbers; the double
    pendulum.
16. Hamilton, phase space and chaos. The Hamiltonian; Liouville's theorem; why symplectic integrators keep the
    energy; Noether's theorem whole; sensitivity to initial conditions measured.

### Interlude D. Geometry of numerical integration

Symplectic maps, backward error analysis, the shadow Hamiltonian.

## Part VII. Fields (Tier 11)

17. Charges at rest and in motion. Coulomb's torsion balance and its data; the field; the Lorentz force;
    cyclotron motion.
18. Induction. Faraday's experiments; a changing field makes a field; the eddy-current brake.
19. Maxwell's equations and light. The displacement current; Weber and Kohlrausch's number and Maxwell's
    recognition of light; retarded fields; radiation; the field's momentum and the third law's strong form failing
    while momentum holds; every earlier force looked back on at its finite speed.
20. Optics. Light in matter; reflection, refraction, interference and diffraction on the grid; Young, Arago,
    Newton's rings; rays as the short-wavelength limit.

### Interlude E. Fields on a grid

The Yee scheme, the Courant condition, dispersion and what can be proven.

## Part VIII. Many bodies (Tier 12)

21. Temperature and pressure. Pressure as momentum delivered to a wall; Boyle's table read with its real scatter; the ideal
    gas law emerging; Maxwell-Boltzmann against Miller and Kusch.
22. Entropy and time's arrow. Counting microstates; the second law as a tendency; a gas run backwards and the
    horizon of proof; Brownian motion and Perrin's count of atoms.

## Part IX. Relativity (Tier 13b)

23. The same speed for everyone. Michelson and Morley; Einstein's postulates; time dilation and the muons;
    length contraction; simultaneity.
24. Spacetime dynamics. Four-vectors; energy and momentum; Bertozzi's electrons; no rigid bodies; Newtonian
    mechanics as the slow limit with its bound; the GPS clocks and where the book stops.

## Epilogue. What lies beyond

The atom that should collapse, the black body, Mercury's 43 arcseconds: the measurements that open quantum mechanics
and general relativity (`docs/plans/beyond_tier_13.md`).

## Appendices

A. The engine's arithmetic, proved. B. Numerical methods, a compendium. C. Data and its uncertainty (the GUM in
brief, `docs/DATA.md`). D. The tier reference notes. E. The sandbox and the presets, chapter by chapter.

## Building it

Chapters are Markdown in `docs/book/src/`, numbered by chapter, built by `tools/build_book.py` into
`docs/book/*.html` with figures (`tools/book_figures/`), applets (`docs/book/applets/`) and the guide's directives.
A chapter is written once the tier it needs is built; Parts I to IV can be written now.
