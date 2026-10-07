# Tier 10: one function for every motion, the Lagrangian and the Hamiltonian

Tier 9 closed on a double pendulum built from Tier 8's joints: two 1 kg bobs on two 1 m rods, let go in their slow normal mode at θ₁ = 2°, θ₂ = √2 × 2°. Its equations were written force by force, a rod's pull at each joint, and each joint carried a violation that the step corrected by moving the bobs; each correction moved energy, and the energy drifted at its joints by more than the test allowed (`tests/test_tier9_double_pendulum.py`). A third rod would have tripled the page of forces.

Tier 10 writes the same pendulum as one function. Its coordinates are the two angles, its places x₁ = ℓ(sin θ₁, −cos θ₁) and x₂ = x₁ + ℓ(sin θ₂, −cos θ₂), its potential the planet's pull on each bob, and from L = T − U the engine takes every derivative by nested dual numbers, exact within its range. The rods' pulls never appear: the constraint lives in the coordinates. Stepped by RK4 at 1 ms for 20 s, the pendulum keeps its energy within 10⁻⁹ of its swing's, and its slow mode swings at 2.39845 rad/s less the amplitude's own correction, 1.04 × 10⁻⁴ of it (`tests/test_tier10_lagrangian.py`, Tier 9's trigger in Tier 10's vocabulary). A triple pendulum is three lines of places.

The question this tier answers: is there one rule from which every motion follows, in whatever coordinates suit it, and what does that rule say a body cannot do?

## Scope

**In.** Generalized coordinates, each with its dimension (`coordinates.py`). A system given by the places of its masses, or by T written by hand, and its potential U(q, t) (`lagrangian.py`). The Euler–Lagrange equations by nested dual numbers, solved through a mass matrix factored with interval pivots (`linear.py`). The Hamiltonian by the Legendre transform (`hamiltonian.py`). Forward Euler and RK4 as baselines; Störmer–Verlet for a separable H; the implicit midpoint rule for any H, each step proven by Krawczyk's test (`integrators.py`, `krawczyk.py`); a step's Jacobian and its symplectic defect; H's proven band under Verlet for a linear system (`bands.py`). Noether's kept quantities, found from L's symmetries (`noether.py`). Equilibria and normal modes, each root proven (`modes.py`). Pulls as r⁻ⁿ, the eccentricity vector and Poisson brackets (`central.py`, `brackets.py`). Twins and Benettin's Lyapunov estimate (`chaos.py`). Clouds of states and their area (`cloud.py`). A catalogue of named systems (`catalog.py`). In the scene: systems, twins, clouds and the Noether table (`simulation/systems.py`).

**Forbidden at this tier** (spec, Tier 10). Symbolic differentiation, a computer-algebra system. Nonholonomic constraints. Dissipation written into L. Velocity-dependent potentials beyond turning coordinates. Fields as coordinates.

**Trigger to leave.** Two charged pith balls on threads hang straight down in every Tier 10 Lagrangian, where Coulomb's law spreads them 0.13139 m apart (`tests/test_tier10_charged_pith_balls.py`, see *The trigger to leave*).

## The lesson

### One function in place of forces

Newton's laws ask for every force on every body. Lagrange's rule asks for one number at each moment, L = T − U, and says the motion between two given places at two given times is the path along which the action S = ∫ L dt is stationary: change the path by a small δq(t) that vanishes at the ends, and S changes by nothing to first order. Integrating by parts, δS = ∫ (∂L/∂q − d/dt ∂L/∂q̇) δq dt, and this is zero for every δq only where

d/dt (∂L/∂q̇ᵢ) = ∂L/∂qᵢ, for each coordinate i,

the Euler–Lagrange equations. For one free body in Cartesian coordinates, T = ½ m ẋ · ẋ, ∂L/∂ẋ = m ẋ and ∂L/∂x = −∇U, and the equations are m ẍ = −∇U: Newton's second law. The engine checks this limit every step for two bodies in mutual gravitation, their accelerations equal to Tier 5's within their ranges (`tests/test_tier10_newton_limit.py`).

Why must the sign be minus? Write L = T + U for a ball near the ground, U = m g y: the equation becomes m ÿ = +m g, and the ball falls up at 9.82022 m/s². The minus sign is what makes a potential's slope a force pointing downhill. The engine keeps L = T + U as a flagged what-if (A10.1), a system of sign −1, and the scene runs it: a pendulum with L = T + U let go at 5° swings away from the bottom (`tests/test_simulation_systems.py`).

### The equations by dual numbers

The engine never writes the Euler–Lagrange equations out. Expanded, they are M q̈ = ∂L/∂q − C q̇ − ∂²L/∂q̇∂t, with M the mass matrix ∂²L/∂q̇∂q̇. Each entry is one evaluation of L at a state seeded with nested dual numbers: a number a + b ε with ε² = 0 carries its slope b exactly through every operation, so seeding q̇ᵢ and q̇ⱼ gives M_ij, and a seed along (q̇, 1) in (q, t) gives the time derivative of ∂L/∂q̇ along the motion. Where T comes from the places of the masses, Lagrange's two identities reduce the work: M = Σ m Jᵀ J, with J = ∂x/∂q by one seed per coordinate (A10.2). The mass matrix is factored as L D Lᵀ with each pivot a range; a pivot whose range reaches zero refuses the state (A10.3), as at a cycloid's cusp, where a bead has no mass to move along its coordinate.

### Coordinates of your choosing

The constraint of a rod or a wire never enters as a force. A bead on a hoop of radius R, turned at Ω about its upright diameter, has one coordinate θ from the bottom, and its place (R sin θ cos Ωt, −R cos θ, R sin θ sin Ωt) moves with t. Its L is ½ m R²(θ̇² + Ω² sin² θ) − U(θ): the hoop's turning adds a term that pushes the bead out from the axis. Held still on the hoop the bead feels U_eff = −m g R cos θ − ½ m R² Ω² sin² θ, whose slope vanishes at the bottom and, once Ω² > g/R, at cos θ₀ = g/(R Ω²). Below √(g/R) = 4.43175 rad/s for R = 0.5 m the bottom is the one rest; above, it becomes a hilltop and two valleys appear at ±θ₀, a pitchfork. At Ω = 6 rad/s, θ₀ = 56.937° and the bead swings about it at Ω sin θ₀ = 5.0284 rad/s (`tests/test_tier10_catalog.py`, [A bead climbs a spinning hoop](preset:BEAD_ON_A_SPINNING_HOOP)).

A cycloid shows a coordinate's power the other way. On x = R(θ + sin θ), y = R(1 − cos θ) the arc length from the bottom is s = 4R sin(θ/2) and the height y = s²/(8R), so in s the bead obeys s̈ = −(g/4R) s exactly: a linear oscillator at every amplitude. From rest anywhere on the arc it reaches the bottom in π √(R/g) = 0.708885 s for R = 0.5 m: Huygens's tautochrone. The same arc from a cusp 1 m up to a point π/2 m along beats the straight wire, 0.840351 s, though the wire is shorter: Bernoulli's brachistochrone ([The quickest way down](preset:BRACHISTOCHRONE_RACE)).

### Equilibria and normal modes

A system at rest at q has L = L₀(q) = −U_eff(q), and an equilibrium solves ∂L₀/∂q = 0. The engine finds it by Newton's method and proves it with Krawczyk's test: K(X) = y − Y F(y) + (I − Y F′(X))(X − y) lying inside the box X proves one zero of F in X, unique there (A10.8). About an equilibrium, with K = −∂²L₀/∂q² and M the mass matrix, small motions solve M ẍ = −K x, and x = a cos ωt solves them where det(K − ω² M) = 0. The engine finds each root in floats and proves it: the determinant, worked in quantities at the two ends of a narrow bracket, has surely opposite signs there. The double pendulum's roots are (2 ∓ √2) g/ℓ, the slow mode 2.39845 rad/s with θ₂ = √2 θ₁ and the fast 5.79037 rad/s with θ₂ = −√2 θ₁; the triple pendulum's are λ g/ℓ with λ³ − 9λ² + 18λ − 6 = 0, 2.02064, 4.74661 and 7.85930 rad/s. In the planet's real pull g falls off with height and every root moves by a share of order ℓ/R, 1.6 × 10⁻⁷ a metre of rod, which the proven brackets resolve. Upside down, both of the double pendulum's roots are negative: it falls whichever way it is nudged (`tests/test_tier10_modes.py`).

### Symmetry and what it keeps

Noether's theorem in three lines. Let a family of changes q → G_ε(q) leave L unchanged to first order, or change it by a total time derivative dF/dt. Then along the motion, with δq = ∂G/∂ε at ε = 0,

0 = δL − dF/dt = ∂L/∂q · δq + ∂L/∂q̇ · δq̇ − dF/dt = d/dt (∂L/∂q̇ · δq) − dF/dt,

using the Euler–Lagrange equations for ∂L/∂q. So Q = p · δq − F is kept. A shift of one coordinate keeps its momentum; a turn keeps angular momentum; a shift in time keeps the energy function h = Σ q̇ᵢ ∂L/∂q̇ᵢ − L. The engine decides a symmetry by the slope of L along it, one dual seed in ε, worked in the proven arithmetic: exactly zero is a promise by L's form; a slope that agrees with zero within its range is evidence at the states checked; one surely nonzero breaks it (A10.6). The spinning hoop's L has no t, so h, here Jacobi's integral T₂ − T₀ + U, is kept, while the bead's energy T + U is not: the motor works on it. A pumped swing, whose rider's height is a given function of time, has an L that knows the time, and its energy function is promised nothing (`tests/test_tier10_noether.py`).

In the scene, each system's Noether table lists every symmetry, its verdict, and its quantity at the start and now, read against Richardson's estimate of the run's truncation (A10.18). On the fast hoop Jacobi's integral moves 6.9 × 10⁻⁷ J in 5 s, as large as its estimate: kept within the declared error.

### Phase space and the Hamiltonian

With p = ∂L/∂q̇, the Legendre transform H(q, p, t) = p · q̇ − L at q̇ = M⁻¹(p − b) turns the n second-order equations into 2n first-order ones, q̇ = ∂H/∂p and ṗ = −∂H/∂q. Where the places do not move with t, b = 0 and H = T + U, the spec's form; in turning coordinates H is Jacobi's integral (A10.5). The spec's "H = T + U" holds only for coordinates fixed in an inertial frame, and the notes restate it so.

Hamilton's flow keeps area in phase space: its velocity (∂H/∂p, −∂H/∂q) has divergence ∂²H/∂q∂p − ∂²H/∂p∂q = 0, since the mixed derivatives of one function are equal (Liouville). A step that keeps area too, a symplectic step, has a Jacobian Φ with Φᵀ Ω Φ = Ω, and the engine checks that defect entry by entry in the proven arithmetic (A10.7). Störmer–Verlet is symplectic for a separable H with a constant mass matrix (A10.9); the implicit midpoint rule for any H, its Jacobian the Cayley transform at the proven midpoint. A loop of 64 pendulum states about a release at 60°, stepped at ω h = 0.1, keeps its area under Verlet to 3.8 × 10⁻⁵ of 0.376386 J s in 100 steps; under forward Euler it grows 1.858 times ([A cloud of states keeps its area](preset:LIOUVILLE_BLOB)).

Area kept is why a symplectic step keeps H in a band. For a linear oscillator one Verlet step keeps H̃ = p²/(2m) + ½ k (1 − (ω h/2)²) q² exactly, and H lies within a share (ω h)²/(4 − (ω h)²) of it for every step (A10.10, `bands.py`, proven). For a nonlinear system backward error analysis gives the same picture with an estimated band. A 1 m pendulum at 60°, stepped every 0.05 s: forward Euler's H passes the top within 5 s; RK4 loses 1.43 × 10⁻⁴ of H₀ every 50 s, its error growing with the time; Verlet's H stays within 0.56% of H₀, its band not growing ([Three integrators, one pendulum](preset:HAMILTONIAN_KEPT)). The double pendulum's mass matrix moves with its angles, so Verlet refuses it (A10.9) and the implicit midpoint rule keeps its H in a band of order h² over 10⁵ steps (`tests/test_tier10_implicit.py`).

### Order and chaos

Two double pendulums let go at 120°, one 10⁻⁹ rad further round, move as one for seconds and then part: 1.22 × 10⁻⁸ apart at 2 s, 3.77 × 10⁻⁴ at 10 s, 1.04 at 15 s. From 2 s to 10 s the separation grew by e^(1.29 × 8): the largest Lyapunov exponent, λ = 1.29 s⁻¹, read from the run; Benettin's method with renormalization reads 1.27 s⁻¹ at 5 ms (A10.11). The horizon ln(10⁹)/λ = 16 s. Each factor of ten in the start's precision buys ln 10/λ = 1.8 s more of prediction ([Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS)). Released at 10° the same pendulum is regular and its λ tends to zero. The run's own truncation estimate grows at the same rate, 0.0024 rad at 10 s; each run is an exact motion of the step's map, whose spreading of nearby states tends to the flow's as the step shrinks.

### Orbits that close

In a pull F₀ (a/r)ⁿ a nearly circular orbit swings in r at ω_r and goes round at ω_φ, and the curvature of U + ℓ²/(2 m r²) gives ω_r/ω_φ = √(3 − n). From perihelion to perihelion the body goes round 360°/√(3 − n): the orbit closes at n = 2 and turns 19.473° an orbit at n = 2.1. (The plan's 19.474° rounds 19.4733° the wrong way.) Bertrand proved only n = 2 and Hooke's n = −1 close every bounded orbit. The inverse square's extra symmetry keeps the eccentricity vector e = (P × L − m k r̂)/(m k), pointing at the perihelion with the orbit's eccentricity for its size. Its Poisson bracket with H is its rate of change, {e, H} = φ̇ r² (F − k/r²) φ̂ / k: zero at n = 2, and at n = 2.1 surely nonzero wherever r differs from the scale radius a, where both laws pull alike. The engine reads the bracket's range at r = 1.2 m: it holds zero at n = 2 and excludes it at n = 2.1 (A10.13, `tests/test_tier10_central.py`). In the scene the vector stays at 0.000000° under r⁻² and steps on by 19.47° each radial swing under r⁻²·¹; under r⁻³ a body 1% over the circular speed spirals out for good, Cotes's spiral ([Orbits in other universes](preset:INVERSE_CUBE_UNIVERSE)).

### What a Lagrangian of particles cannot hold

Every U(q, t) of Tier 10 depends on the coordinates at one moment: a pull acts at once across any distance (A10.15, spec A5). A delayed interaction needs coordinates of its own for what carries it, a field's, which Tier 11c builds. A force that depends on a body's velocity and does no work, the magnetic part of the Lorentz force, has no U(q, t) at all: it needs a potential linear in the velocity, q v · A. That is the trigger to leave.

## The simulation

A system lives in the scene by name (A10.17): `scene.add_lagrangian_system(name, kind, start, parameters)`, the kind from the catalogue (pendulum, double, triple and spring pendulums, a bead on a hoop, a cycloid or a line, a body about a centre pulling as r⁻ⁿ). It steps on the scene's one clock by its own integrator, `set_system_integrator(name, method, dt)`, in equal substeps no longer than dt; the default is Störmer–Verlet where H is separable and the implicit midpoint rule elsewhere. A shadow run at half the substep gives Richardson's estimate of each coordinate's truncation (A10.10), and every hundredth step the step's Jacobian is checked symplectic in the proven arithmetic (A10.7). `add_twin` starts a copy a set offset away (A10.20); `add_phase_cloud` a loop of states (A10.19); `set_lagrangian_sign` the what-if L = T + U (A10.1); `set_system_start` a new start (A10.21). The readings: `readings.lagrangian_systems`, `symmetries` (the Noether table), `twins`, `clouds` and `phase` (the path in (q, p) with H on a grid for the contours). `tools/run_preset.py` prints them all.

## Assumptions

| Id | Statement |
|---|---|
| **A10.1** | A system is its coordinates and L = T − U; the what-if L = T + U is flagged |
| **A10.2** | Every derivative of L by nested dual numbers, exact within its range |
| **A10.3** | The mass matrix is surely positive definite, or the state is refused |
| **A10.4** | L is quadratic in the velocities; constraints are holonomic |
| **A10.5** | H is the Legendre transform of L; T + U for fixed places; Jacobi's integral in turning ones |
| **A10.6** | A symmetry is promised by L's form, evidence at the states checked, or broken |
| **A10.7** | A symplectic step's Jacobian is checked |
| **A10.8** | An implicit step, and an equilibrium, are proven by Krawczyk's test |
| **A10.9** | Störmer–Verlet only for a separable H with a constant mass matrix and no kinetic energy at rest |
| **A10.10** | Truncation is estimated by Richardson's rule, and proven for a linear system |
| **A10.11** | Twins and the horizon are read from runs |
| **A10.13** | A bracket that holds zero is evidence at the state; one that excludes it proves change |
| **A10.15** | Interactions in a Lagrangian act at once |
| **A10.16** | A pull as r⁻ⁿ with n other than 2 is a what-if |
| **A10.17** | A system lives in a scene by name, on the scene's clock |
| **A10.18** | A system's laws come from its Lagrangian's symmetries |
| **A10.19** | A cloud of states is stepped together and its area read with its estimate |
| **A10.20** | A twin starts a set offset away, and the pair's separation is read every step |
| **A10.21** | A system's start is typed or dragged, and the run begins again from it |

A10.12 (turning coordinates) and A10.14 (a Poincaré section's crossing) wait for their code.

## Measured and logged

| Quantity | Run | Value |
|---|---|---|
| Double pendulum's modes, proven brackets | `tests/test_tier10_modes.py` | 2.39845 and 5.79037 rad/s |
| Triple pendulum's modes | the same | 2.02064, 4.74661, 7.85930 rad/s (uniform field) |
| Hoop's threshold and tilt at 6 rad/s | `tests/test_tier10_catalog.py` | 4.43175 rad/s; 56.937°, swinging at 5.0284 rad/s |
| Cycloid and wire | BRACHISTOCHRONE_RACE | 0.708883 s (two releases); 0.840351 s |
| Apse turn at n = 2.1 | `tests/test_tier10_central.py`, INVERSE_CUBE_UNIVERSE | 19.473° an orbit |
| Twins at 120° | DOUBLE_PENDULUM_TWINS | 1 rad apart at 15.0 s; λ = 1.29 s⁻¹ |
| H at 0.05 s, 100 s | HAMILTONIAN_KEPT | Euler +229 J; RK4 −1.41 × 10⁻³ J; Verlet within 0.56% |
| Cloud's area, 100 steps at ω h = 0.1 | LIOUVILLE_BLOB | Verlet 0.376347 ± 0.00064 J s; Euler ×1.858 |

## Deliberately left out

Symbolic differentiation. Nonholonomic constraints (a coin rolling without slipping). Rayleigh's dissipation function. Hamilton–Jacobi theory, action-angle variables and canonical perturbation theory, named here and built by no scenario. Lindstedt's amplitude correction to a mode (the owner's question Q3). RATTLE in Cartesian coordinates. A fourth-order composition of symplectic steps. Euler's equations for a body turning in three axes. Still to come in this tier: turning coordinates and the turning planet (Foucault's pendulum, the eastward fall), Poincaré sections, the action of a path, the sandbox's panels for systems, a Lagrangian typed in the sandbox, the walkthrough and the guide page.

## Departures from the spec

The spec takes derivatives of L by finite differences; the engine takes them by nested dual numbers, exact within their ranges (owner's decision D4). The spec writes H = T + U; that holds for coordinates fixed in an inertial frame, and A10.5 states the general Legendre transform. The spec's first scenario says the constraint solver breaks down at large angles; Tier 8 validates its one-rod pendulum at 90°, and the difference Tier 10 makes is the error's form, no violation and no position correction.

## The trigger to leave

`tests/test_tier10_charged_pith_balls.py`, two strict expected failures in Tier 10's vocabulary. Two 1 g balls on 0.5 m threads from one point, each given 50 nC, would hang apart where tan θ = F/(m g), F = k q²/(2ℓ sin θ)²: each thread at 7.5499°, the balls 0.13139 m apart, pushed by 1.3016 mN. Tier 10's L of the pair holds masses and the planet's pull, and its one equilibrium, proven by Krawczyk's test, hangs both threads straight down. And two bodies at one place with opposite velocities get the same push from any U(q, t), where a magnetic field bends them opposite ways. Tier 11a adds charge, Coulomb's law and the Lorentz force.

## Concepts and code

| Concept | Code |
|---|---|
| Generalized coordinates, states | `engine/tier10_analytical/coordinates.py` |
| L = T − U, Euler–Lagrange by duals | `engine/tier10_analytical/lagrangian.py` |
| Mass matrix with interval pivots | `engine/tier10_analytical/linear.py` |
| Legendre transform, H | `engine/tier10_analytical/hamiltonian.py` |
| Symplectic steps, the Jacobian's defect | `engine/tier10_analytical/integrators.py` |
| Krawczyk's test | `engine/tier10_analytical/krawczyk.py` |
| Equilibria, normal modes | `engine/tier10_analytical/modes.py` |
| Noether's kept quantities | `engine/tier10_analytical/noether.py` |
| r⁻ⁿ pulls, the eccentricity vector | `engine/tier10_analytical/central.py` |
| Poisson brackets | `engine/tier10_analytical/brackets.py` |
| Twins, Lyapunov, horizon | `engine/tier10_analytical/chaos.py` |
| Phase clouds | `engine/tier10_analytical/cloud.py` |
| The catalogue | `engine/tier10_analytical/catalog.py` |
| Systems in a scene | `simulation/systems.py` |

## Literature

- MIT 8.223, Classical Mechanics II, IAP 2017 (Prof. Matthew Evans): Lec. 2 and 3, the principle of least action and the Lagrangian workflow; Lec. 4 and 5, the mechanics of Lagrangians and the conservation of energy; Lec. 8, Kepler's laws; Lec. 10, oscillators; Lec. 15, introduction to Hamiltonian mechanics; Lec. 16, Poisson brackets.
- MIT 8.09, Classical Mechanics III, Fall 2014: Chapter 1, a review of analytical mechanics; Chapter 3, vibrations and oscillations; Chapter 7, chaos and nonlinear dynamics.
- L. Susskind, *Classical Mechanics*, Stanford, Fall 2011: Lec. 3, the Lagrangian and least action; Lec. 4, symmetry and conservation laws; Lec. 5 and 6, the Hamiltonian; Lec. 7, Liouville's theorem; Lec. 8, Poisson brackets; Lec. 9, electric and magnetic forces, the trigger.
- L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed., §2, §§6–9, §§14–15, §§21–23, §§40–46.
- H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., ch. 2, 3, 8 and 9.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), ch. I, VI and IX. R. Krawczyk (1969); R. E. Moore, R. B. Kearfott and M. J. Cloud (2009), ch. 8. G. Benettin, L. Galgani, A. Giorgilli and J.-M. Strelcyn, *Meccanica* 15, 9 (1980).
- History: J.-L. Lagrange, *Mécanique analytique* (1788); W. R. Hamilton, *Phil. Trans. R. Soc.* (1834, 1835); J. Bertrand, *C. R. Acad. Sci.* 77, 849 (1873); C. Huygens, *Horologium Oscillatorium* (1673); J. Bernoulli, *Acta Eruditorum* (1696).

## Re-openings

Tier 10 is closed. Each change made to it since is logged here.

1. **One result on every interpreter (2026-10-07, with Tier 0's re-opening 11).** Python's builtin `sum()` of floats is compensated on CPython from 3.12 and plain on PyPy 3.11, so a run gave different last bits on the two. Every float sum in this tier now goes through Tier 0's `compensated_sum`: the Lyapunov estimate's mean, windows and spread and the scaled distance of `chaos.py` (5 calls), the cloud's gap in `cloud.py` (1) and the modes' matrix product and bound in `modes.py` (2). On CPython `compensated_sum` is the builtin itself, so no CPython result changed; on PyPy it is CPython 3.13's sum written out, and the two interpreters give the same bits (A0.44).
