# Plan: Tier 10, analytical mechanics: the Lagrangian and the Hamiltonian

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier10_analytical/`.

## In one paragraph

A double pendulum built from joints leaks energy at its joints, and writing its equations of motion by hand, force by
force, is the error-prone route that does not scale. Tier 10 derives the equations of motion from one function,
L = T − U, in coordinates the user chooses, with every derivative taken by Tier 5's nested dual numbers and so exact
within its range. It turns L into the Hamiltonian H, steps the motion by methods whose every step the engine proves
symplectic by computing its Jacobian, and makes Noether's theorem code: a coordinate L does not depend on is found,
and its momentum is promised and checked. The scenes are the spec's (the pendulum at large angles, the double
pendulum's chaos, H kept) and a set of wacky ones: the inverse-cube universe, the brachistochrone, the bead on a
spinning hoop, the pendulum that stands on its head, a blob of phase space that keeps its area.

## The trigger

`tests/test_tier9_double_pendulum.py::test_a_double_pendulum_built_from_joints_keeps_its_energy_and_its_slow_mode`
(Tier 9's last commit): energy within 10⁻⁹ over 20 s and joint lengths within 10⁻⁹ m fail under Tier 8's joints.
The spec's Tier 8 trigger joins it here (decision D3): a pendulum's period is measured by the joint solver and never
derived from a principle.

## The physics, and why each law must be so

**Least action.** Of all the paths from one place at one moment to another place at a later moment, the body takes
the one whose action S = ∫ L dt is stationary: changing the path by a small δq changes S by nothing at first order.
Fermat found the same rule for light (the path of least time), and Tier 11d returns to it. Why L = T − U: write
δS = ∫ (∂L/∂q δq + ∂L/∂q̇ δq̇) dt, integrate the second term by parts, and the path is stationary when
d/dt(∂L/∂q̇) = ∂L/∂q, the Euler–Lagrange equation. For L = ½ m ẋ² − U(x) it reads m ẍ = −U′(x): Newton's second law
with F = −∇U. L = T − U is the choice that reproduces Newton. With L = T + U the same equation reads m ẍ = +U′(x), and
a ball falls up (BALL_FALLS_UP).

**Why the constraint forces vanish.** In coordinates that obey the constraints (a pendulum's angle θ), every path
already keeps them, so the constraint forces, at right angles to every allowed motion (d'Alembert, Tier 8), do no
virtual work and never appear. The rod's tension, which Tier 8 solved for every step, is not in the equations.

**Noether's theorem.** If L does not change when a coordinate q_k is shifted (∂L/∂q_k = 0), then the Euler–Lagrange
equation reads d/dt(∂L/∂q̇_k) = 0: the momentum p_k = ∂L/∂q̇_k is kept. If L does not depend on time, the energy
function h = Σ q̇_k ∂L/∂q̇_k − L is kept. A symmetry of the laws is a conserved quantity; the engine finds the symmetry
and promises the quantity.

**The Hamiltonian and phase space.** With p = ∂L/∂q̇, H(q, p) = p · q̇ − L, and the motion is q̇ = ∂H/∂p,
ṗ = −∂H/∂q: a flow in the space of (q, p). Its divergence is ∂²H/∂q∂p − ∂²H/∂p∂q = 0 wherever H is twice
differentiable: the same equality of mixed partials that made a gradient curl-free at Tier 5 (A5.19). A flow with no
divergence keeps volume: a blob of states keeps its area while it stretches (Liouville). An integrator whose steps are
themselves Hamiltonian flows of a nearby H keeps the area exactly, and its energy oscillates about the true one and
does not drift: that is why Tier 5's symplectic Euler and Verlet kept their orbits, and why forward Euler, whose steps
grow the area by 1 + ω² dt² each, did not.

**Chaos is deterministic.** Two double pendulums started 10⁻⁹ rad apart separate as e^(λt). The laws are deterministic
(A8); the starting state is known to a range; so the future is known for a time of about ln(1/10⁻⁹)/λ = 20.7/λ, the
prediction horizon. The engine's own ranges show it: the declared range of θ₂ grows until it spans a full turn.

**Bertrand's theorem.** Of all central forces F ∝ −r^(−n), only the inverse square (n = 2) and Hooke's (n = −1) close
every bound orbit. For a nearly circular orbit the angle from perihelion to aphelion is π/√(3 − n): 180° for n = 2,
189.74° for n = 2.1 (the orbit's long axis turns by 19.47° each turn), and at n = 3 no circular orbit is stable at all:
a body spirals in or out (Cotes's spirals). The inverse square has a hidden symmetry: the Runge–Lenz vector, pointing
at the perihelion, is kept, and it is what keeps the ellipse from turning.

**What breaks without it.** L = T + U: the world runs uphill. A Lagrangian that depends on time: energy is not kept
(a swing pumped by a child). An integrator that is not symplectic: phase-space area grows, energy drifts.

## The mathematics

- **Generalized coordinates of mixed dimension.** A pendulum on a spring has (r, θ), a length and an angle. Tier 1's
  `Vector` holds one dimension (A1.4), so the coordinates are a `Coordinates` tuple of quantities, each with its own
  dimension, and a `State(q, q̇)`.
- **The Euler–Lagrange equations by nested duals.** Seed each q̇_i, read p_i = ∂L/∂q̇_i; seed again inside for the
  mass matrix M_ij = ∂²L/∂q̇_i∂q̇_j and the mixed C_ij = ∂²L/∂q̇_i∂q_j; seed q_j for ∂L/∂q_j; seed t for ∂²L/∂q̇∂t.
  Then M q̈ = ∂L/∂q − C q̇ − ∂²L/∂q̇∂t. Each derivative is exact within its range (A5.18); no step size is chosen. The
  spec asks for finite differences; the plan uses duals (decision D4), and the guide page shows finite differences'
  error, truncation against cancellation, as a "what if".
- **Kinetic energy from an embedding.** A system can be given by its masses and their places as functions of q,
  x_i(q); then ẋ_i = J_i(q) q̇ by duals, and T = ½ Σ m_i |J_i q̇|². The user writes the geometry; the engine writes T.
- **Linear solves with interval pivots.** M q̈ = rhs by Gaussian elimination in the engine's arithmetic, refusing a
  pivot whose range holds zero (A0.11): the configuration where the coordinates fail.
- **The Legendre transform.** p = ∂L/∂q̇ = M q̇ + b for the quadratic T of mechanics; H = ½ (p − b)ᵀ M⁻¹ (p − b) + U.
- **The step's Jacobian.** One integrator step as a function of (q, p), seeded by duals along each of the 2n
  coordinates: its 2n × 2n Jacobian J. The step is symplectic when Jᵀ Ω J = Ω, Ω the block matrix [[0, I], [−I, 0]];
  the engine computes Jᵀ Ω J − Ω with ranges and checks it agrees with zero. For one degree of freedom this is
  det J = 1.
- **Linearizing about an equilibrium.** M and the Hessian K of U at the equilibrium, by nested duals; the normal modes
  from det(K − ω² M) = 0, closed form for two degrees of freedom: the double pendulum's (2 ± √2) g/L.
- **The tangent map** (for the Lyapunov exponent): the step's Jacobian applied to a separation, renormalized.
- **The pendulum's exact motion** (optional, question 3): θ(t) = 2 arcsin(k sn(K(k) − ω₀ t, k)), with Jacobi's sn by
  the descending Landen transformation (Tier 8's AGM) and arcsin with a proven range.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| Accelerations | nested duals; Gaussian elimination | exact within ranges (A10.2, A10.3) |
| Separable H, constant M (a central force, the Kepler problem, particles in a potential) | Störmer–Verlet, explicit | each step proven symplectic (its Jacobian); the truncation estimated by the half-step shadow, Richardson (A5.6) |
| Non-separable H (the double pendulum in its angles, M depending on q) | the implicit midpoint rule, symplectic and symmetric, second order; each step's equations solved by Newton's method with the duals' Jacobian | the step's solution proven to exist and be unique in a box by the Krawczyk test (interval Newton), or the step refused (A10.8); the truncation estimated by Richardson |
| Baselines | forward Euler; classical RK4 (fourth order, not symplectic) | as their own truncation estimates; the lesson sets RK4's slow energy drift beside Verlet's bounded oscillation |
| H over a long run | — | read with its range at every step; its drift under a symplectic method is bounded by backward error analysis (H̃ = H + O(dt²)), whose constants the engine does not compute: an estimate, said so |
| Chaos | the tangent map | λ estimated; the horizon read where the declared range of an angle spans 2π |
| A proven enclosure of nonlinear motion | a validated (Taylor-model) integrator | not planned (decision D8) |

## Engine additions

`engine/tier10_analytical/`:

- `coordinates.py`: `Coordinates` (names and dimensions), `State`.
- `lagrangian.py`: `LagrangianSystem(coordinates, potential, kinetic=None, embedding=None, masses=None,
  depends_on_time=False)`; `kinetic_from_embedding`; `accelerations(state, t)`; `momenta(state)`;
  `energy_function(state)`; `places(state)` (the embedding, for drawing).
- `linear.py`: `solve(matrix, right)`, `determinant(matrix)`, interval pivots.
- `hamiltonian.py`: `hamiltonian(system, q, p)`, `velocities(system, q, p)`, `hamilton_equations(system)`.
- `integrators.py`: `stormer_verlet`, `implicit_midpoint` (with `krawczyk(step_equations, box)`), `forward_euler`,
  `rk4`; `step_jacobian(step, q, p)`; `symplectic_defect(jacobian)`; `area_ratio(jacobian)`.
- `noether.py`: `ignorable_coordinates(system, region)` (a slope along q_k exactly zero, radius zero, over a box of
  states); `promised_quantities(system)`.
- `chaos.py`: `separation_growth(system, state, dt, steps)`, `horizon(range_history)`.
- `catalog.py`: named systems with their parameters: pendulum, double pendulum, spring pendulum, bead on a spinning
  hoop, central force with exponent n, bead on a cycloid and on a line, a pendulum with a shaken pivot, a 2D
  oscillator on a turntable, a pumped swing.
- `phase_cloud.py`: `PhaseCloud(system, centre, spread, count)`, many states stepped together, its area read by its
  boundary's polygon. (The word "ensemble" is Tier 12's in the architecture test, so Tier 10 says "cloud".)
- `assumptions.py`.

**Excluded:** symbolic differentiation (the spec forbids a computer-algebra system); nonholonomic constraints (a
rolling coin); rigid bodies in three axes; Hamilton–Jacobi theory; canonical transformations beyond the step's
Jacobian; field Lagrangians (11c's lesson mentions the Maxwell Lagrangian, with no code); RATTLE in Cartesian
coordinates (named in the lesson as what Tier 8's joints approximate).

## Re-openings this tier forces

| Earlier tier | What | Why | Commit |
|---|---|---|---|
| 5 | `calculus.py`: `sin`, `cos` and `exp` of dual numbers at every level of nesting, d sin u = cos u du, as `calculus.sqrt` does | every Lagrangian with an angle has sines and cosines of the coordinates | `tier5: dual numbers carry sines, cosines and exponentials` |
| 2 | A2.10's statement: the scene's frame is inertial; rotating coordinates are a Lagrangian's choice, whose Coriolis and centrifugal terms come from L | FOUCAULT_ON_A_TURNTABLE | `tier2: the frame is inertial; rotating coordinates are a choice of coordinates` |
| 5 (simulation) | `Scene.set_gravitation_exponent(n)` (the thread's INVERSE_CUBE_UNIVERSE), with A5.29: "The gravitation exponent is 2 unless a scene chooses another, which the Laws table flags" | Bertrand's theorem in the sandbox | `tier5: a "what if" exponent for gravitation` |

## Older models kept as limits

- **Tier 8's joint pendulum** is set beside the Lagrangian pendulum: the joint's violation, measured each step, bounds
  how far it strays (PENDULUM_LAGRANGE_AND_JOINT).
- **The small-angle normal modes** of the double pendulum are the linear limit of the full Lagrangian; their error
  is bounded as Hooke's law's is (Tier 9): by the cubic terms of the potential over the visited angles.
- **Tier 5's Kepler closed forms** are the n = 2 case of the central-force system; at n ≠ 2 the Kepler calculator is
  flagged outside its domain (the Runge–Lenz vector turns).

## Assumptions to register

Engine:

- **A10.1** A system is given by generalized coordinates, each with its dimension, and L = T − U.
- **A10.2** The Euler–Lagrange equations are derived by nested dual numbers, each derivative exact within its range.
- **A10.3** The mass matrix must be surely invertible; a pivot whose range holds zero refuses the state.
- **A10.4** Constraints are holonomic and absorbed in the coordinates, fixed or given functions of time.
- **A10.5** H = p · q̇ − L; kept when L does not depend on time.
- **A10.6** A coordinate whose slope in L is exactly zero over the reachable states is ignorable, and its momentum is
  promised kept (Noether).
- **A10.7** A symplectic step keeps phase-space area: each step's Jacobian is checked, Jᵀ Ω J agreeing with Ω.
- **A10.8** An implicit step's solution is proven to exist and be unique in a box by the Krawczyk test, or the step
  is refused.
- **A10.9** Truncation is estimated by Richardson's rule (A5.6); the prediction horizon is read where an angle's
  declared range spans a full turn.
- **A10.10** Equal starting states give equal runs (A0.4); states 10⁻⁹ rad apart separate as the run measures.

Simulation:

- **A10.11** A system lives in a scene by name, drawn by its embedding, stepped on the scene's clock.
- **A10.12** A system's laws come from its Lagrangian's symmetries: each ignorable coordinate's momentum, and the
  energy function where L does not depend on time.
- **A10.13** A cloud of states in phase space is stepped together and its area read.

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `add_system(name, kind, parameters, start)` from the catalogue, or `add_system(name, coordinates=…, embedding=…, masses=…, potential=…, start=…)` | Systems panel: the catalogue, each parameter typed; the start dragged in the view |
| `set_system_integrator(name, method)` | Systems panel: Störmer–Verlet, implicit midpoint, forward Euler, RK4 |
| `add_twin(name, coordinate, offset)` | Systems panel: "Add a twin 10⁻⁹ apart" |
| `add_phase_cloud(name, system, centre, spread, count)` | Phase view: drag a disc of states |
| `set_coordinates_frame(name, angular_velocity)` (rotating coordinates) | Systems panel: "Seen from a turntable turning at" |
| `set_lagrangian_sign(name, sign)` ("what if" L = T + U, flagged by A10.1) | Systems panel, under What if |
| `set_gravitation_exponent(n)` | Environment panel, gravitation's group, under What if |

Views: the phase plane (q against p) with the cloud and its area; a Poincaré section for the double pendulum; the
Noether table (each coordinate, ignorable or not, its momentum and whether kept); the separation of twins on a log
scale against time, its slope λ; the action of the true path beside wiggled paths (for the guide page); the systems
drawn by their embeddings in the plane view.

A free-form Lagrangian editor is decision D16: the catalogue first, then an editor with a small parser of arithmetic,
sin, cos, sqrt and exp over the named coordinates (no `eval`).

## Presets

### The spec's acceptance scenarios

| Key | Scene | What it shows |
|---|---|---|
| PENDULUM_LAGRANGE_AND_JOINT | a Lagrangian pendulum beside Tier 8's revolute pendulum, 1 m, at 5° and at 90° | at 5° both give 2.00598 s; at 90° the Lagrangian pendulum's period agrees with the AGM's 2.36661 s and its energy holds within its range, while the joint pendulum's violation and energy drift are read beside it |
| DOUBLE_PENDULUM_TWINS | two double pendulums released at 120° and 120°, the second's first angle 10⁻⁹ rad more | they move as one for seconds, then part: the separation's slope on the log graph is λ, and the horizon 20.7/λ is read; each run's own declared range spans a full turn at about the same moment |
| HAMILTONIAN_KEPT | a pendulum at 60° for 10⁵ steps under forward Euler, RK4 and Störmer–Verlet | Euler's H climbs; RK4's drifts slowly; Verlet's oscillates in a band that does not grow; each Verlet step's Jacobian proven symplectic |

### Wacky scenarios

| Key | What it shows, and why it is vivid |
|---|---|
| INVERSE_CUBE_UNIVERSE | a "what if" universe: gravitation as r^(−n). n = 2: the ellipse closes. n = 2.1: its axis turns 19.47° each orbit, a rosette. n = 3: the circular orbit nudged by 1% spirals into the sun or escapes (Cotes's spirals). Bertrand's theorem, and why our solar system's orbits close |
| BRACHISTOCHRONE_RACE | beads down a cycloid and down a straight wire from the same top to a point 1 m lower and 1.571 m along: the cycloid arrives at 0.70888 s, the straight wire at 0.84034 s; the shortest path is the slower one |
| TAUTOCHRONE | three beads released at three heights on the same cycloid arrive at the bottom together, at 0.70888 s (Huygens, 1673) |
| BEAD_ON_A_SPINNING_HOOP | a hoop of radius 0.5 m spun faster and faster: below 4.4318 rad/s the bead rests at the bottom; above, the bottom becomes unstable and the bead climbs to a side; at 6 rad/s it settles at 56.94° and swings about it at 5.028 rad/s. The symmetric state is lost: a pitchfork bifurcation |
| KAPITZA_PENDULUM | a 0.2 m pendulum whose pivot is shaken by 2 cm at 150 rad/s stands on its head and swings about the top at 7.96 rad/s; below 99.1 rad/s it falls (Kapitza, 1951) |
| LIOUVILLE_BLOB | 2000 pendulum states in a disc of phase space: under Störmer–Verlet the blob shears into a thin spiral filament, its area unchanged; under forward Euler at ω dt = 0.1 each step grows the area by 1.01, 20 959 times in 1000 steps |
| BALL_FALLS_UP | a "what if": L = T + U. The ball released at rest rises with acceleration g; the lesson's derivation of why L is T − U |
| FOUCAULT_ON_A_TURNTABLE | a mass on a spring swinging along a line, seen from a turntable turning at 0.1 rad/s: its line of swing turns backwards at 0.1 rad/s. The Coriolis force appears in the equations from L in turning coordinates, with no force typed |
| SWING_PUMPED | a pendulum whose length shortens by 5% at the bottom of each swing and lengthens at each end: its swing grows. L depends on time, and the energy function's row says it is not promised (Noether) |
| RUNGE_LENZ_ARROW | the Kepler ellipse with its Runge–Lenz vector drawn: fixed at n = 2, turning at n = 2.1; the hidden symmetry made visible |
| MERRY_GO_ROUND_IN_ITS_OWN_FRAME | Tier 8's merry-go-round pendulum as a two-coordinate Lagrangian in turning coordinates: the centrifugal term is its "gravity", ω² R, and its period 3.1416 s comes out of L |

## The lesson

- **The story.** Tier 9's double pendulum leaks energy at its joints. Is there a way to get the motion without ever
  computing the rod's pull?
- **Why it must be so.** Least action and why L = T − U; why the constraints vanish; Noether's symmetry and quantity;
  phase-space flow without divergence, from the same equality of mixed partials as Tier 5's curl-free gradient; why
  symplectic steps keep orbits.
- **What if.** L = T + U; gravitation as r^(−2.1) and r^(−3); an integrator that grows phase-space area.
- **The numbers.** 2.36661 s at 90°; 19.47° of turning per orbit at n = 2.1; 0.70888 s against 0.84034 s; 4.4318
  rad/s and 56.94°; the horizon 20.7/λ.
- **Guide page.** `docs/guide/pages/tier10_least_action.html`, "The action, its stationary path, and Noether's
  quantities": the action of a thrown ball's true path beside wiggled paths; the Euler–Lagrange equation derived by
  dual numbers on a worked pendulum; finite differences' error against the step size (the "V"); a step's Jacobian
  and its determinant under three integrators.
- **Literature.** L. Susskind, *Classical Mechanics: The Theoretical Minimum*, Stanford 2011: Lecture 3 (the
  Lagrangian, least action, the Euler–Lagrange equations), 4 (symmetry and conservation laws), 5 and 6 (the
  Hamiltonian, Hamilton's equations), 7 (Liouville's theorem), 8 (Poisson brackets, angular momentum). MIT 8.223
  (IAP 2017) and 8.09 (Fall 2014) lecture notes. L. D. Landau and E. M. Lifshitz, *Mechanics*, §2 (least action),
  §§6 to 9 (conservation laws), §15 (Kepler), §30 (motion in a rapidly oscillating field). R. P. Feynman, *Lectures*,
  Vol. II, ch. 19 (the principle of least action). E. Noether, "Invariante Variationsprobleme", Nachr. Ges. Wiss.
  Göttingen (1918). J. Bertrand, C. R. Acad. Sci. 77, 849 (1873). P. L. Kapitza, Zh. Eksp. Teor. Fiz. 21, 588
  (1951). J. Bernoulli, Acta Eruditorum (1696): the brachistochrone. C. Huygens, *Horologium Oscillatorium* (1673): the
  tautochrone. E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, ch. VI (symplectic methods,
  the implicit midpoint rule) and IX (backward error analysis). R. Krawczyk, Computing 4, 187 (1969); R. E. Moore,
  R. B. Kearfott and M. J. Cloud, *Introduction to Interval Analysis* (SIAM, 2009), ch. 8.

## Commits, in order

1. The trigger exists (Tier 9's last commit).
2. `tier5: dual numbers carry sines, cosines and exponentials` (re-opening).
3. `tier10: a system in generalized coordinates, its accelerations from L by nested duals` — the trigger's double
   pendulum, rebuilt as a Lagrangian system, keeps its energy and its joints (it has none); the slow mode agrees.
4. `tier10: linear solves with interval pivots`.
5. `tier10: kinetic energy from an embedding`.
6. `tier10: Störmer–Verlet, each step proven symplectic`.
7. `tier10: the implicit midpoint rule, its step proven by the Krawczyk test`.
8. `tier10: the Hamiltonian, by the Legendre transform`.
9. `tier10: Noether's ignorable coordinates, found and promised`.
10. `tier10: separation, the Lyapunov estimate and the horizon`.
11. `tier10: a cloud of states and its area`.
12. `tier10: the catalogue of systems`.
13. `tier10: the engine's assumptions A10.1 to A10.10`.
14. `tier2: the frame is inertial; rotating coordinates are a choice of coordinates` and `tier5: a "what if"
    exponent for gravitation` (re-openings).
15. `tier10: systems, twins and clouds in the Scene`, A10.11 to A10.13.
16. `tier10: the sandbox's Systems panel, the phase view, the Noether table and the twins' graph`.
17. `tier10: the spec's presets`; the wacky presets, two or three a commit.
18. `tier10: the notes`, `tier10: the walkthrough`, `tier10: a guide to least action`.
19. (decision D16) `tier10: a Lagrangian typed in the sandbox`.
20. `tier10: two charged pith balls hang straight down` — 11a's trigger, a strict xfail.

## Risks, and questions for the owner

- **Duals in place of finite differences** departs from the spec's text (decision D4). Question 1.
- **The Krawczyk test** may fail at large steps or near singular configurations; the step is then refused, and the
  scene must say why. Question 2: refuse, or halve the step and declare it?
- **Jacobi's sn as the pendulum's calculator** (proven θ(t) at any amplitude) costs a module of special functions.
  Question 3: build it, or validate the large-angle pendulum by its period and energy alone?
- **Speed.** The double pendulum's step evaluates L with nested duals of two levels on four seeds: a few hundred
  Quantity operations, about a millisecond. A cloud of 2000 states for 1000 steps takes minutes. Question 4: the
  cloud's size.

## The trigger to leave

`tests/test_tier10_charged_pith_balls.py`, the spec's trigger, in two tests:

- `test_two_charged_pith_balls_on_threads_hang_apart`: two 1 g balls on 0.5 m threads from one point, each given
  50 nC. Coulomb's law would push them apart until tan θ = F/(m g): each thread at 7.55° from the vertical, the balls
  0.1314 m apart, pushed by 1.30 mN. Tier 10 has no charge: `scene.set_charge(ball, …)` raises `AttributeError`.
- `test_two_particles_leaving_one_place_in_opposite_directions_curve_to_opposite_sides`: in a uniform magnetic field
  a particle's path curves one way and its reverse the other. Any Lagrangian of Tier 10, L = T − U(q), gives both
  particles the same force −∇U at the shared place, so both curve to the same side. A force that depends on the
  velocity and does no work has no U(q): the test fails for every Tier 10 system.
