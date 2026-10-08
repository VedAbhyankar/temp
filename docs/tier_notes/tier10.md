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

### The action of a path

The principle can be measured. Take a true path q(t) between two events and add a wiggle that vanishes at both ends, η(t) = ε sin(π(t − t₀)/τ), τ the span. Expanding L to second order, S(ε) − S(0) = ½ ∫ (M η̇² − K η²) dt + O(ε³), with M the mass and K the curvature of U along the path; the first-order term is zero because q is a true path. For a ball in a pull g, K = 0 and the change is m π² ε²/(4τ) > 0: the true path is a minimum. 1 kg thrown up for 1 s and wiggled by 10 cm gains 0.0246740 J s; in the planet's real pull, whose strength falls with height, U″ = −2 G M m/r³ adds −U″ ε² τ/4 = 7.7 × 10⁻⁹ J s, and Simpson's rule with its Richardson estimate finds both within 10⁻⁹ (`engine/tier10_analytical/action.py`, `tests/test_tier10_section.py`). For a small swing, M = m ℓ² and K = m g ℓ, the change is (m ℓ² ε² τ/4)(π²/τ² − ω²): positive while τ is shorter than π/ω, half a period, and negative past it. A 1 m pendulum at rest wiggled by 0.01 rad over 0.5 s gains 3.70728 × 10⁻⁴ J s; over 1.5 s it loses 2.03763 × 10⁻⁴ J s. The true path is then a saddle of S: the principle is one of stationary action, and "least" holds only for short spans (Jacobi's condition). In the planet's pull, U = −G M m/r with r² = ℓ² + R² − 2Rℓ cos θ, so m ℓ² ω² = G M m R ℓ/(R − ℓ)³: the pull's slant across the swing adds ℓ/R to ω², 1.9 × 10⁻¹¹ J s here, and the run resolves it.

### The equations by dual numbers

The engine never writes the Euler–Lagrange equations out. Expanded, they are M q̈ = ∂L/∂q − C q̇ − ∂²L/∂q̇∂t, with M the mass matrix ∂²L/∂q̇∂q̇. Each entry is one evaluation of L at a state seeded with nested dual numbers: a number a + b ε with ε² = 0 carries its slope b exactly through every operation, so seeding q̇ᵢ and q̇ⱼ gives M_ij, and a seed along (q̇, 1) in (q, t) gives the time derivative of ∂L/∂q̇ along the motion. Where T comes from the places of the masses, Lagrange's two identities reduce the work: M = Σ m Jᵀ J, with J = ∂x/∂q by one seed per coordinate (A10.2). The mass matrix is factored as L D Lᵀ with each pivot a range; a pivot whose range reaches zero refuses the state (A10.3), as at a cycloid's cusp, where a bead has no mass to move along its coordinate.

### Coordinates of your choosing

The constraint of a rod or a wire never enters as a force. A bead on a hoop of radius R, turned at Ω about its upright diameter, has one coordinate θ from the bottom, and its place (R sin θ cos Ωt, −R cos θ, R sin θ sin Ωt) moves with t. Its L is ½ m R²(θ̇² + Ω² sin² θ) − U(θ): the hoop's turning adds a term that pushes the bead out from the axis. Held still on the hoop the bead feels U_eff = −m g R cos θ − ½ m R² Ω² sin² θ, whose slope vanishes at the bottom and, once Ω² > g/R, at cos θ₀ = g/(R Ω²). Below √(g/R) = 4.43175 rad/s for R = 0.5 m the bottom is the one rest; above, it becomes a hilltop and two valleys appear at ±θ₀, a pitchfork. At Ω = 6 rad/s, θ₀ = 56.937° and the bead swings about it at Ω sin θ₀ = 5.0284 rad/s (`tests/test_tier10_catalog.py`, [A bead climbs a spinning hoop](preset:BEAD_ON_A_SPINNING_HOOP)).

Coordinates may also turn. The scene's frame stays inertial (A2.10, restated in this tier); a system may still name its places in axes that turn, a turntable's or the ground of a turning planet, and the engine reads those places into the inertial frame before it writes T (A10.12). With y the place in the turning axes, ẋ = R(ẏ + Ω × y), so T = ½ m |ẏ|² + m ẏ · (Ω × y) + ½ m |Ω × y|². The Euler–Lagrange equations turn the middle term into the Coriolis force −2 m Ω × ẏ and the last into the centrifugal pull −m Ω × (Ω × y): no fictitious force is typed, and nothing in the engine knows the words. On the Earth's ground at latitude φ, x east, y up and z north, the axes seen from the stars are up = (cos φ cos Ωt, cos φ sin Ωt, sin φ), east = (−sin Ωt, cos Ωt, 0) and north = (−sin φ cos Ωt, −sin φ sin Ωt, cos φ), and a ground place is (R + y) up + x east + z north from the centre (`engine/tier10_analytical/frames.py`). The scene turns its planet only when asked, `set_planet("earth", turning=True, latitude=φ)` (A5.30, a logged re-opening of Tier 5).

Foucault's pendulum as it hung in the Panthéon in 1851, 28 kg on 67 m at 48.8462° N (the figures usually given, the scene's inputs, untraced to a primary source: `docs/sources/TO_READ.md`, D10.1), turns its plane clockwise. The pendulum hangs along the plumb line, so the latitude that sets the turning is the plumb line's, φ_a; the sine law Ω sin φ_a gives 11.3251° an hour. The run, fitted over seven swings, gives 11.3166° an hour, and one correction accounts for the difference within one part in 10⁵. Let go from rest on the turning floor, the bob carries the floor's motion about the vertical, so it swings on a thin ellipse of minor axis b = Ω sin φ_a a/ω, whose axis turns back at (3/8) ω a b/L² (Airy): −0.0752% at a = 3 m (`tests/test_tier10_frames.py`, [Foucault's pendulum in the Panthéon](preset:FOUCAULT_PANTHEON)). The momentum conjugate to the bob's east coordinate reads 8577.3 kg m/s while the bob is at rest: ∂L/∂ẋ holds the ground's own motion, Ω R cos φ = 306.33 m/s, and a canonical momentum is not m ẋ. A ball dropped 20 m at Paris lands 1.2923 mm east of the plumb line, (2√2/3) Ω cos φ_a h^(3/2)/√g, and 34.3 mm south of the point straight below on the sphere's radius, falling along the plumb line.

The plumb line's latitude. A latitude as a place states it, the Panthéon's 48.8462° N among them, is geodetic: the angle between the equator's plane and the normal to the reference ellipsoid, which the plumb line follows to within the local deflection of the vertical, a few seconds of arc that the scene leaves out. It is not the angle of the radius from the Earth's centre, the geocentric latitude φ. The scene's Earth is a sphere of G M and R turning at Ω, and on it the two differ by the centrifugal pull alone. In the meridian plane, with s outward from the axis and z along it, the pull at the ground is −g (cos φ, sin φ), g = G M/R², and the centrifugal pull is Ω² R cos φ (1, 0). Their sum, the pull a plumb line hangs along, is −((g − Ω² R) cos φ, g sin φ), and its latitude obeys

tan φ_a = g sin φ/((g − Ω² R) cos φ) = tan φ/(1 − q),  q = Ω² R/g = Ω² R³/(G M) = 0.00344980.

The tilt δ = φ_a − φ from the radius follows by the tangent of a difference: tan δ = (tan φ_a − tan φ)/(1 + tan φ_a tan φ) = Ω² R sin φ cos φ/(g − Ω² R cos² φ), the form the tests use; at small q, δ ≈ q sin φ cos φ. The scene therefore stands at φ = arctan((1 − q) tan φ_a) = 48.748068°, where δ = 0.098132° and the plumb line points to 48.8462° (A10.12, `engine/tier10_analytical/frames.py`, `on_turning_planet`, which carries cos φ and sin φ as cos φ_a and (1 − q) sin φ_a over their length, with no arctangent).

Why the plumb line's latitude and not the geocentric one. Both of the tier's effects read the vertical. The plane of a pendulum hanging along the plumb line turns at Ω's share along it, Ω sin φ_a. A dropped body falls along the plumb line, and Coriolis's force turns its downward velocity east by Ω's share across it, Ω cos φ_a. Had the sphere stood at the geocentric 48.8462°, its plumb line would point to 48.9443°: the plane would turn 0.150% fast, at 11.3335° an hour with Airy's share, and the fall land 0.196% short, at 1.28978 mm. Those numbers are a sphere's, read at the wrong place.

What the sphere leaves out. The real Earth is flattened, 1/f = 298.25642 ± 0.00001 (IERS Conventions 2010, table 1.1; `simulation/datasets/constants.py`). On its ellipsoid the geocentric latitude of a point at geodetic φ_a is arctan((1 − f)² tan φ_a), 48.655422° at the Panthéon, 0.190778° below the plumb line's: 1.94 times the sphere's 0.098132°. A sphere's own level surfaces, its pull with the centrifugal share, are flattened by about q/2 = 1/580, the Earth's ellipsoid by 1/298.26; the rest is the equatorial bulge's own pull, which a sphere has not. The flattening moves the place beneath the plumb line, and with it the size of g there, but the turning reads the direction of the vertical alone, so the sine law at the stated latitude stands on the flattened Earth to the same order. The same method sets the prediction at Blumenau: [Foucault's pendulum at Blumenau](preset:FOUCAULT_PENDULUM_AT_BLUMENAU) applies Ω sin λ at the latitude Scatena and Cammarosano state, 26.9208° S, a stated latitude, the plumb line's.

A cycloid shows a coordinate's power the other way. On x = R(θ + sin θ), y = R(1 − cos θ) the arc length from the bottom is s = 4R sin(θ/2) and the height y = s²/(8R), so in s the bead obeys s̈ = −(g/4R) s exactly: a linear oscillator at every amplitude. From rest anywhere on the arc it reaches the bottom in π √(R/g) = 0.708885 s for R = 0.5 m: Huygens's tautochrone. The same arc from a cusp 1 m up to a point π/2 m along beats the straight wire, 0.840351 s, though the wire is shorter: Bernoulli's brachistochrone ([The quickest way down](preset:BRACHISTOCHRONE_RACE)).

### A Lagrangian typed in the sandbox

A system need not come from the catalogue. `scene.add_typed_system(name, coordinates, parameters, kinetic, potential, start)` takes T and U as text: arithmetic, a whole power written ^, and sin, cos, sqrt, exp and log, over the coordinates, their rates written name_dot, the parameters and t (`engine/tier10_analytical/typed.py`). The text is read by recursive descent into a tree, once; no character of it is run as Python, and anything outside the grammar is refused with its place. Evaluating the tree is the engine's own arithmetic, so a typed T carries dual numbers and ranges as a catalogue entry does (A10.2). U is parsed over the coordinates, the parameters and t alone, so a velocity typed into U is refused: interactions act at once and no U bends a path by its velocity (A10.15). The spring pendulum typed by hand, T = ½ m (ṙ² + r² θ̇²) and U its spring plus the planet's pull at the bob, gives the catalogue's accelerations equal in floats to rounding and with overlapping ranges in the proven arithmetic, and the two step together in a scene to 10⁻¹² m (`tests/test_tier10_typed.py`).

### Equilibria and normal modes

A system at rest at q has L = L₀(q) = −U_eff(q), and an equilibrium solves ∂L₀/∂q = 0. The engine finds it by Newton's method and proves it with Krawczyk's test: K(X) = y − Y F(y) + (I − Y F′(X))(X − y) lying inside the box X proves one zero of F in X, unique there (A10.8). About an equilibrium, with K = −∂²L₀/∂q² and M the mass matrix, small motions solve M ẍ = −K x, and x = a cos ωt solves them where det(K − ω² M) = 0. The engine finds each root in floats and proves it: the determinant, worked in quantities at the two ends of a narrow bracket, has surely opposite signs there. The double pendulum's roots are (2 ∓ √2) g/ℓ, the slow mode 2.39845 rad/s with θ₂ = √2 θ₁ and the fast 5.79037 rad/s with θ₂ = −√2 θ₁; the triple pendulum's are λ g/ℓ with λ³ − 9λ² + 18λ − 6 = 0, 2.02064, 4.74661 and 7.85930 rad/s. In the planet's real pull g falls off with height and every root moves by a share of order ℓ/R, 1.6 × 10⁻⁷ a metre of rod, which the proven brackets resolve. Upside down, both of the double pendulum's roots are negative: it falls whichever way it is nudged (`tests/test_tier10_modes.py`).

### Symmetry and what it keeps

Noether's theorem in three lines. Let a family of changes q → G_ε(q) leave L unchanged to first order, or change it by a total time derivative dF/dt. Then along the motion, with δq = ∂G/∂ε at ε = 0,

0 = δL − dF/dt = ∂L/∂q · δq + ∂L/∂q̇ · δq̇ − dF/dt = d/dt (∂L/∂q̇ · δq) − dF/dt,

using the Euler–Lagrange equations for ∂L/∂q. So Q = p · δq − F is kept. A shift of one coordinate keeps its momentum; a turn keeps angular momentum; a shift in time keeps the energy function h = Σ q̇ᵢ ∂L/∂q̇ᵢ − L. The engine decides a symmetry by the slope of L along it, one dual seed in ε, worked in the proven arithmetic: exactly zero is a promise by L's form; a slope that agrees with zero within its range is evidence at the states checked; one surely nonzero breaks it (A10.6). The spinning hoop's L has no t, so h, here Jacobi's integral T₂ − T₀ + U, is kept, while the bead's energy T + U is not: the motor works on it. A pumped swing, whose rider's height is a given function of time, has an L that knows the time, and its energy function is promised nothing (`tests/test_tier10_noether.py`).

A bent law shows which symmetry each law needs. Bend gravitation's power to 3 (A5.3, a bend of the universe the scene's central systems read): U = −F₀ a (a/r)²/2 still has no t and no φ, so the energy function and p_φ are still promised by L's form, before a step is taken; the inverse square's hidden symmetry is gone, and the eccentricity vector is promised nothing. A body 1% faster than the circular orbit spirals out: in 15 s h holds to 10⁻¹³ J and p_φ to its last digit, while the eccentricity vector grows from 0.0201 to 0.5806 and turns more than once. The Laws table carries each system's rows, and names A5.3 on the row it withdrew ([A broken symmetry loses its law](preset:NOETHER_WITH_A_BENT_LAW)).

In the scene, each system's Noether table lists every symmetry, its verdict, and its quantity at the start and now, read against Richardson's estimate of the run's truncation (A10.18). On the fast hoop Jacobi's integral moves 6.9 × 10⁻⁷ J in 5 s, as large as its estimate: kept within the declared error.

### Phase space and the Hamiltonian

With p = ∂L/∂q̇, the Legendre transform H(q, p, t) = p · q̇ − L at q̇ = M⁻¹(p − b) turns the n second-order equations into 2n first-order ones, q̇ = ∂H/∂p and ṗ = −∂H/∂q. Where the places do not move with t, b = 0 and H = T + U, the spec's form; in turning coordinates H is Jacobi's integral (A10.5). The spec's "H = T + U" holds only for coordinates fixed in an inertial frame, and the notes restate it so.

Kepler's problem in Hamilton's form is H = p_r²/(2m) + p_φ²/(2 m r²) − k/r. The Earth's orbit from J2000 mean elements, a = 1.00000261 au and e = 0.01671123, about the Sun's G M of DE440, stepped every 4 days for 50 years: the implicit midpoint rule holds H within 1.3 × 10⁻⁶ J of 4.4 × 10⁸ J through 25 years, where RK4's H climbs 0.034 J the first year and 1.663 J in fifty. The symplectic step keeps H and still turns the perihelion 0.142° a year by its own h² error, 44 times the real turning, 0.00323° a year, which the other planets cause; RK4, of order h⁴, turns it 0.00335° in fifty years. A band in H is one guarantee among several, and the step must still be small enough that its error does not touch the quantity asked for ([The Earth's orbit in Hamilton's form](preset:KEPLER_IN_HAMILTONS_FORM)).

Hamilton's flow keeps area in phase space: its velocity (∂H/∂p, −∂H/∂q) has divergence ∂²H/∂q∂p − ∂²H/∂p∂q = 0, since the mixed derivatives of one function are equal (Liouville). A step that keeps area too, a symplectic step, has a Jacobian Φ with Φᵀ Ω Φ = Ω, and the engine checks that defect entry by entry in the proven arithmetic (A10.7). Störmer–Verlet is symplectic for a separable H with a constant mass matrix (A10.9); the implicit midpoint rule for any H, its Jacobian the Cayley transform at the proven midpoint. A loop of 64 pendulum states about a release at 60°, stepped at ω h = 0.1, keeps its area under Verlet to 3.8 × 10⁻⁵ of 0.376386 J s in 100 steps; under forward Euler it grows 1.858 times ([A cloud of states keeps its area](preset:LIOUVILLE_BLOB)).

Area kept is why a symplectic step keeps H in a band. For a linear oscillator one Verlet step keeps H̃ = p²/(2m) + ½ k (1 − (ω h/2)²) q² exactly, and H lies within a share (ω h)²/(4 − (ω h)²) of it for every step (A10.10, `bands.py`, proven). For a nonlinear system backward error analysis gives the same picture with an estimated band. A 1 m pendulum at 60°, stepped every 0.05 s: forward Euler's H passes the top within 5 s; RK4 loses 1.43 × 10⁻⁴ of H₀ every 50 s, its error growing with the time; Verlet's H stays within 0.56% of H₀, its band not growing ([Three integrators, one pendulum](preset:HAMILTONIAN_KEPT)). The double pendulum's mass matrix moves with its angles, so Verlet refuses it (A10.9) and the implicit midpoint rule keeps its H in a band of order h² over 10⁵ steps (`tests/test_tier10_implicit.py`).

### Order and chaos

Two double pendulums let go at 120°, one 10⁻⁹ rad further round, move as one for seconds and then part: 1.22 × 10⁻⁸ apart at 2 s, 3.77 × 10⁻⁴ at 10 s, 1.04 at 15 s. From 2 s to 10 s the separation grew by e^(1.29 × 8): the largest Lyapunov exponent, λ = 1.29 s⁻¹, read from the run; Benettin's method with renormalization reads 1.27 s⁻¹ at 5 ms (A10.11). The horizon ln(10⁹)/λ = 16 s. Each factor of ten in the start's precision buys ln 10/λ = 1.8 s more of prediction ([Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS)). Released at 10° the same pendulum is regular and its λ tends to zero.

Poincaré's section makes the difference visible. Mark the state each time the upper rod passes straight down moving to the right, θ₁ = 0 mod 2π with θ̇₁ > 0, and plot the lower rod's (θ₂, p₂). H is kept, so the marks of one run lie on one energy surface, and the section of a two-coordinate system at one energy is a plane. Each crossing is the root of the step's interpolant of order five in Hermite's form, matching q, q̇ and q̈ at both ends; its window is the distance to the cubic's root, an estimate of the cubic's error that bounds the quintic's (A10.14). In 40 s the pendulum from 10° leaves 15 marks on one small loop, θ₂ within 0.071 rad of zero and p₂ between 0.803 and 0.922 kg m²/s, its twin still 4.65 × 10⁻⁹ away; the pendulum from 120° leaves 17 marks over the whole circle of θ₂ and p₂ from −5.12 to 8.08 kg m²/s, its twin 75.3 away. The section map keeps area, as the flow does: a triangle of three marks 10⁻³ apart, carried round once, keeps its area to −3.65 × 10⁻⁴, a share proportional to its size; extrapolated twice to zero size it is kept to −4.7 × 10⁻⁸ within its estimate 1.4 × 10⁻⁶ (`tests/test_tier10_section.py`, [Chaos measured on Poincaré's sections](preset:DOUBLE_PENDULUM_SECTIONS)). The run's own truncation estimate grows at the same rate, 0.0024 rad at 10 s; each run is an exact motion of the step's map, whose spreading of nearby states tends to the flow's as the step shrinks.

### Orbits that close

In a pull F₀ (a/r)ⁿ a nearly circular orbit swings in r at ω_r and goes round at ω_φ, and the curvature of U + ℓ²/(2 m r²) gives ω_r/ω_φ = √(3 − n). From perihelion to perihelion the body goes round 360°/√(3 − n): the orbit closes at n = 2 and turns 19.473° an orbit at n = 2.1. (The plan's 19.474° rounds 19.4733° the wrong way.) Bertrand proved only n = 2 and Hooke's n = −1 close every bounded orbit. The inverse square's extra symmetry keeps the eccentricity vector e = (P × L − m k r̂)/(m k), pointing at the perihelion with the orbit's eccentricity for its size. Its Poisson bracket with H is its rate of change, {e, H} = φ̇ r² (F − k/r²) φ̂ / k: zero at n = 2, and at n = 2.1 surely nonzero wherever r differs from the scale radius a, where both laws pull alike. The engine reads the bracket's range at r = 1.2 m: it holds zero at n = 2 and excludes it at n = 2.1 (A10.13, `tests/test_tier10_central.py`). In the scene the vector stays at 0.000000° under r⁻² and steps on by 19.47° each radial swing under r⁻²·¹; under r⁻³ a body 1% over the circular speed spirals out for good, Cotes's spiral ([Orbits in other universes](preset:INVERSE_CUBE_UNIVERSE)).

### Three bodies and the Trojans

Lagrange found in 1772 that three bodies can keep the shape of an equilateral triangle. In axes turning with the Sun and Jupiter, the restricted problem's places are named in the turning axes (A10.12), U has no t, and Jacobi's integral is kept (A10.5). The points are where U_eff = U − ½ m Ω² |y|² is stationary: L4, proven by Krawczyk's test, lies at 60° from Jupiter seen from the Sun within 10⁻⁹ degree (`tests/test_tier10_frames.py`), and L1, found the same way, 0.0667 a short of Jupiter. A body at rest at L4 stays at 60.0000° for 474.5 years. One let go 20° ahead swings on a tadpole between 44.455° and 80.244° in about 150 years, the small-swing theory's T_J/√(27μ/4) = 147.8 years lengthened by the width of the swing; its mean lead is 64.281°. One let go at L4's angle 2% farther out falls behind, rounds the far side of the Sun on a horseshoe, and after 216 years passes within 0.0305 a of Jupiter, where its run's estimate grows past trust.

JPL's catalogue holds 10 633 numbered Trojans (retrieved 2026-10-07): 6697 ahead of Jupiter, their mean lead 63.266° ± 0.149°, and 3936 behind, their mean lag 62.191° ± 0.192° (`simulation/datasets/trojans.py`). The point L4, 60°, lies 22.0σ from the L4 cloud's mean, and the run's tadpole, 64.281°, 6.8σ: both disagree, and the disagreement teaches. A tadpole is lopsided, 16° toward Jupiter and 20° away in this run, so a cloud caught at random moments of its swings has its mean beyond 60°, by an amount the spread of the Trojans' swings sets; one body's run gives neither the point's nor the cloud's mean. The clouds' counts, 1.70 ± 0.03 to one, disagree with the restricted problem's mirror symmetry (y → −y with t → −t) by 20.5σ: the model holds neither the Trojans' capture nor the surveys' bias ([The Sun, Jupiter and the Trojans](preset:LAGRANGE_POINTS)).

### Four histories of order and chaos

Four results of the history of mechanics run as presets of their own setups (`simulation/presets/tier10_orbits.py`). Three catalogue kinds were added for them in a logged re-opening of the tier, each with its failing test first (`tests/test_tier10_orbits.py`): a body in Hénon and Heiles's potential, a pendulum on a shaken pivot, and a body turning on its orbit.

Newton read the Moon's apse as a law of force (*Principia*, Book I, Prop. 45, Cor. 2). An apse that turns three degrees a revolution makes the angle from perigee to perigee 363°, so for a nearly circular orbit 3 − n = (360/363)² and n = 2.0164606; he printed 2 4/243 = 2.0164609, "very nearly". (The register's "3°3′" is corrected to Newton's three degrees: 363°3′ gives 2.01673, and only 363° gives his fraction.) His Sun subtracts from the Earth's pull a share growing as r, 1/357.45 of it at the mean distance, and his rule 360° √((1 − ε)/(1 − 4ε)) turns the apse 1°31′28.4″ a revolution: "about half". Run 1% from a circle, the r^-(2 4/243) orbit turns 3.00013° a revolution against the theory's 3.00005°, and the Sun's share 1°31′29.9″ against Newton's printed 1°31′28″ ([Newton reads the Moon's apse](preset:NEWTONS_APSIDAL_ADVANCE)). The missing half is the Sun's second-order pull, found by Clairaut in 1749; the inverse square stood.

A pendulum whose pivot is shaken as a cos Ωt (Stephenson, 1908; Kapitza, 1951) has L with t in it (A10.4). Averaged over the shaking it feels U_eff = −m g l cos θ + (m a² Ω²/4) sin² θ, whose top is a valley once a Ω > √(2 g l): 99.097 rad/s for l = 0.2 m and a = 2 cm, and the swing about the top 7.9623 rad/s at 150 rad/s (Landau and Lifshitz, §30). Let go 0.1 rad from the top, the rod shaken at 150 rad/s stays within 0.100 rad of it for 2 s and rocks at 7.979 rad/s; at 80 rad/s it passes the horizontal at 0.821 s, on a still pivot at 0.500 s ([A pendulum stands on a shaken pivot](preset:STEPHENSON_KAPITZA_PENDULUM)). Neither paper's apparatus is traced, so the rod and stroke are the plan's.

Hénon and Heiles (1964) cut a star's motion in the potential U = ½ (x² + y²) + x² y − y³/3 by the line x = 0. At E = 1/12 a twin 10⁻⁹ m away is 1.5 × 10⁻⁸ m away after 500 s, its separation growing linearly as on a torus; at 1/8 (from y = −0.2 m) and 1/6 the twins part, 3.4 × 10⁻⁶ m and 1.0 × 10⁻³ m apart at 100 s, a Lyapunov exponent near 0.14 s⁻¹ at 1/6 ([Hénon and Heiles's sections](preset:HENON_HEILES_SECTIONS)). The energies are the classic ones; the paper's own are untraced (D10.26).

Wisdom, Peale and Mignard (1984) predicted that Saturn's moon Hyperion tumbles. In their planar model Saturn's gravity-gradient torque, C θ̈ = −(3/2)(G M/r³)(B − A) sin 2(θ − φ), acts on a body of asphericity ω₀² = 3(B − A)/C = 0.89² on an orbit of e = 0.1. The catalogue's body is two lumps on a rod with a disc (A10.22; the lumps stand in for the shape, A6.6). On Hyperion's mean distance from JPL, a = 1 481 500 km, a twin 10⁻⁹ rad away parts by e^10.1 from the 8th to the 16th orbit, a Lyapunov exponent of 1.26 an orbit, and the spin wanders from 0.56 to 2.25 times the mean motion; on a circle the same body rocks about facing Saturn every 1.1348 orbits, 1/ω₀ lengthened by its swing ([Hyperion tumbles](preset:HYPERION_TUMBLES)). The model's ω₀ and e are the paper's as later papers quote them, untraced (D10.20).

The Kirkwood gaps and Laskar's Lyapunov time need a long run of many bodies, Tier 5's `LongRun`, which is not yet on `main`; their presets wait on it.

### What a Lagrangian of particles cannot hold

Every U(q, t) of Tier 10 depends on the coordinates at one moment: a pull acts at once across any distance (A10.15, spec A5). A delayed interaction needs coordinates of its own for what carries it, a field's, which Tier 11c builds. A force that depends on a body's velocity and does no work, the magnetic part of the Lorentz force, has no U(q, t) at all: it needs a potential linear in the velocity, q v · A. That is the trigger to leave.

## The simulation

A system lives in the scene by name (A10.17): `scene.add_lagrangian_system(name, kind, start, parameters)`, the kind from the catalogue (pendulum, double, triple and spring pendulums, a bead on a hoop, a cycloid or a line, a body about a centre pulling as r⁻ⁿ). It steps on the scene's one clock by its own integrator, `set_system_integrator(name, method, dt)`, in equal substeps no longer than dt; the default is Störmer–Verlet where H is separable and the implicit midpoint rule elsewhere. A shadow run at half the substep gives Richardson's estimate of each coordinate's truncation (A10.10), and every hundredth step the step's Jacobian is checked symplectic in the proven arithmetic (A10.7). `add_twin` starts a copy a set offset away (A10.20); `add_phase_cloud` a loop of states (A10.19); `set_lagrangian_sign` the what-if L = T + U (A10.1); `set_system_start` a new start (A10.21). The readings: `readings.lagrangian_systems`, `symmetries` (the Noether table), `twins`, `clouds` and `phase` (the path in (q, p) with H on a grid for the contours). `tools/run_preset.py` prints them all.

`add_section(name, system, coordinate, value, upward, period)` cuts a system's run by a surface, every crossing a point with its window (A10.14), read by `readings.section`; `readings.trajectory` gives a run step by step. `set_planet(planet, turning=True, latitude=φ)` turns the planet (A5.30): the systems on its ground, the Foucault pendulum and the eastward fall, take its rate and latitude, and a body of the World under a turning pull is refused at the step, since its step holds no Coriolis term. The Laws table carries each system's laws from its symmetries (A10.18): each quantity, whether L promises it, whether the run kept it, "BROKEN" where a promise fails, and the bent assumption that withdrew a promise our universe's L makes; a central system takes gravitation's power and the metric of space from the scene's universe where none is given (A5.3, A1.3). In the sandbox the phase view shows four panels of the focus system: its drawing with its trace and its laws, its phase portrait over H's contours from the simulation's grid, its section's marks shaded by the run's energy, and its path through (q₁, q₂, p₁) in three dimensions with the section's marks where the path pierces the plane, turned by dragging (`viz/phase_view.py`).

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
| **A10.12** | Turning coordinates are a choice of coordinates; the scene's frame stays inertial |
| **A10.13** | A bracket that holds zero is evidence at the state; one that excludes it proves change |
| **A10.14** | A section's crossing lies within its window, the cubic's distance from the quintic's root |
| **A10.15** | Interactions in a Lagrangian act at once |
| **A10.16** | A pull as r⁻ⁿ with n other than 2 is a what-if |
| **A10.17** | A system lives in a scene by name, on the scene's clock |
| **A10.18** | A system's laws come from its Lagrangian's symmetries |
| **A10.19** | A cloud of states is stepped together and its area read with its estimate |
| **A10.20** | A twin starts a set offset away, and the pair's separation is read every step |
| **A10.21** | A system's start is typed or dragged, and the run begins again from it |
| **A10.22** | A body turning on its orbit is two lumps on a rod and a disc; its ω₀ lies above 0 and at most √3 |

Tier 10 also restates A2.10 (the scene's frame is inertial; turning coordinates are a choice of coordinates) and adds A5.30 (a planet turns only when the scene asks), each a logged re-opening in its tier's notes.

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
| Foucault's plane at the Panthéon | `tests/test_tier10_frames.py`, FOUCAULT_PANTHEON | 11.3166° an hour (sine law 11.3251° at the plumb line's 48.8462°) |
| Eastward fall, 20 m at Paris | `tests/test_tier10_frames.py` | 1.2923 mm east; 34.3 mm south along the plumb line |
| Wiggled throw and swing | `tests/test_tier10_section.py` | +0.0246740 J s; +3.70728 × 10⁻⁴ and −2.03763 × 10⁻⁴ J s |
| Section marks in 40 s | DOUBLE_PENDULUM_SECTIONS | 15 on a loop (10°); 17 scattered (120°) |
| Earth's apse under the midpoint rule, 4 d | KEPLER_IN_HAMILTONS_FORM | 0.142° a year; RK4 0.00335° in 50 years |
| Tadpole from 80° | LAGRANGE_POINTS | 44.455° to 80.244°, about 150 years, mean 64.281° |
| Trojans' clouds | TROJANS (JPL) | L4 63.266° ± 0.149°, L5 62.191° ± 0.192°, 6697 to 3936 |
| Apse at r^-(2 4/243), Sun's share | NEWTONS_APSIDAL_ADVANCE | 3.00013° a revolution (theory 3.00005°); 1°31′29.9″ (Newton 1°31′28″) |
| Shaken pivot, 0.2 m, 2 cm | STEPHENSON_KAPITZA_PENDULUM | stands at 150 rad/s, rocking at 7.979 rad/s; falls at 80 |
| Hyperion's twin, orbits 8 to 16 | HYPERION_TUMBLES | e^10.1, 1.26 an orbit; on a circle, a rocking every 1.1348 orbits |
| Hénon and Heiles's twins at 100 s | HENON_HEILES_SECTIONS | 6.1 × 10⁻⁹, 3.4 × 10⁻⁶, 1.0 × 10⁻³ m at 1/12, 1/8, 1/6 |

## Deliberately left out

Symbolic differentiation. Nonholonomic constraints (a coin rolling without slipping). Rayleigh's dissipation function. Hamilton–Jacobi theory, action-angle variables and canonical perturbation theory, named here and built by no scenario. Lindstedt's amplitude correction to a mode (the owner's question Q3). RATTLE in Cartesian coordinates. A fourth-order composition of symplectic steps. Euler's equations for a body turning in three axes. Still to come in this tier: the Systems panel's controls in the sandbox for adding catalogue systems, typed systems, twins and sections by hand (the Scene's calls exist), and the guide page's applets.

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
| Turning coordinates | `engine/tier10_analytical/frames.py` |
| Poincaré's sections | `engine/tier10_analytical/section.py` |
| The action of a path | `engine/tier10_analytical/action.py` |
| The phase view | `viz/phase_view.py` |
| A Lagrangian typed as text | `engine/tier10_analytical/typed.py` |
| The Trojans | `simulation/datasets/trojans.py` |
| The catalogue | `engine/tier10_analytical/catalog.py` |
| Systems in a scene | `simulation/systems.py` |

## Literature

- MIT 8.223, Classical Mechanics II, IAP 2017 (Prof. Matthew Evans): Lec. 2 and 3, the principle of least action and the Lagrangian workflow; Lec. 4 and 5, the mechanics of Lagrangians and the conservation of energy; Lec. 8, Kepler's laws; Lec. 10, oscillators; Lec. 15, introduction to Hamiltonian mechanics; Lec. 16, Poisson brackets.
- MIT 8.09, Classical Mechanics III, Fall 2014: Chapter 1, a review of analytical mechanics; Chapter 3, vibrations and oscillations; Chapter 7, chaos and nonlinear dynamics.
- L. Susskind, *Classical Mechanics*, Stanford, Fall 2011: Lec. 3, the Lagrangian and least action; Lec. 4, symmetry and conservation laws; Lec. 5 and 6, the Hamiltonian; Lec. 7, Liouville's theorem; Lec. 8, Poisson brackets; Lec. 9, electric and magnetic forces, the trigger.
- L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed., §2, §§6–9, §§14–15, §§21–23, §§40–46.
- H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., ch. 2, 3, 8 and 9.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), ch. I, VI and IX. R. Krawczyk (1969); R. E. Moore, R. B. Kearfott and M. J. Cloud (2009), ch. 8. G. Benettin, L. Galgani, A. Giorgilli and J.-M. Strelcyn, *Meccanica* 15, 9 (1980).
- Turning coordinates and the Earth: L. Foucault, *Comptes rendus* 32, 135 (1851); G. B. Airy, *Mem. R. Astron. Soc.* 20, 121 (1851); MIT 8.09, Fall 2014, lecture 7, rotating frames; Landau and Lifshitz, §39.
- Sections and the three bodies: H. Poincaré, *Les méthodes nouvelles de la mécanique céleste* (1892–1899); M. Hénon and C. Heiles, *Astron. J.* 69, 73 (1964); C. D. Murray and S. F. Dermott, *Solar System Dynamics* (1999), ch. 3; V. Szebehely, *Theory of Orbits* (1967), ch. 4.
- History: J.-L. Lagrange, *Mécanique analytique* (1788), and "Essai sur le problème des trois corps" (1772); W. R. Hamilton, *Phil. Trans. R. Soc.* (1834, 1835); J. Bertrand, *C. R. Acad. Sci.* 77, 849 (1873); C. Huygens, *Horologium Oscillatorium* (1673); J. Bernoulli, *Acta Eruditorum* (1696).
