# Numerical methods, a compendium

In 1768 Leonhard Euler{{index:Euler, Leonhard}} set out how to follow a differential equation dy/dx = V when no formula solves it: hold V at its value at the start of a small interval, move y along that slope to the interval's end, and repeat from there.[@euler1768institutiones, §650]{{chronology:euler1768-method}} Two paragraphs later he named the price. Smaller intervals give more accurate values, "yet meanwhile the errors in the individual points are joined together, and even if they are much smaller, on account of the multitude of these they add up."[@euler1768institutiones, §652][^bruce] Every method in this appendix is an answer to that sentence: how large the joined errors grow, what a method keeps exactly while they grow, and how the engine bounds what it leaves out.

The appendix is a reference. It gathers every numerical method the engine on main uses, by family, each in one short layout: the scheme as equations; its order, with the local truncation per step and the global error over a run; its stability; what it conserves and what it fails to; the engine's declared error, the way its truncation enters a range; the module and function that hold it, by the code's own names; the chapter or interlude that develops it; and a line of history, each date read in the source cited. A table at the end ({{ref:sec:table}}) sets the methods side by side. The derivations are in the chapters and the interludes; here they are stated and pointed to. Methods of later tiers are added as their tiers land.

Three numbers recur. A method of *order* p has a local error of order h^{p+1} per step and a global error of order hᵖ after a fixed time. Its *growth per step* on the oscillation x″ = −ω² x is the largest size of the eigenvalues of the matrix one step applies to (x, v); above 1, every oscillation grows. And its *declared error* is the truncation the engine adds to a range, proven where the mathematics bounds it and estimated, with the label, where it does not.

## Explicit one-step methods {#sec:explicit}

An explicit method computes the new state from the old by evaluations alone, with no equation to solve. Its cost is the number of times it asks for the acceleration.

### Forward Euler

The place moves with the velocity at the start of the step, and the velocity with the acceleration there:

x₁ = x + v h,  v₁ = v + a(x) h.  {#eq:euler}

| | Forward Euler |
|---|---|
| Order and truncation | 1: a local error of ½ a h² on the place and ½ ȧ h² on the velocity, a global error of order h |
| Stability | growth √(1 + ω² h²) > 1 at every step: every oscillation grows, at every h |
| Keeps | the total momentum of bodies that pull in pairs; energy drifts, ½ m g² t h in a uniform field |
| Declared error | ½ \|a\| h² a step on the place, proven where a is held through the step (A0.15, A0.16); in Tier 5's World, the same under a uniform field and Richardson's estimate elsewhere (A5.6) |
| Code | `Particle1D.step` (Tier 0); `World._advance`, method `"explicit euler"` (Tier 5); `SpringWorld.advance` and `linear.scheme` (Tier 9); `integrators.forward_euler` (Tier 10) |
| Developed in | the earlier chapters on falling and on work and energy |
| History | Euler, *Institutiones calculi integralis* (1768), vol. 1, sect. II, chap. 7, problem 85, §§650–654[@euler1768institutiones, §650] |

Euler's method is the engine's baseline, kept in every tier that steps a motion so that the drift the better methods remove can be measured. Its global error after one period of a unit oscillator falls as the step to the power 1.02 in {{ref:fig:convergence}}, and its 0.0393 at 512 steps a period is a thousand times Verlet's.

### Classical Runge–Kutta

Four evaluations of the acceleration, at the start, twice at the middle and at the end, are averaged with the weights 1, 2, 2, 1:{{index:Runge–Kutta method}}

k₁ = f(z),  k₂ = f(z + ½ h k₁),  k₃ = f(z + ½ h k₂),  k₄ = f(z + h k₃),  z₁ = z + (h/6)(k₁ + 2k₂ + 2k₃ + k₄),  {#eq:rk4}

with z = (q, q̇) and f(z) = (q̇, q̈).

| | Classical Runge–Kutta |
|---|---|
| Order and truncation | 4: a local error of order h⁵, a global error of order h⁴ |
| Stability | growth √(1 − y⁶/72 + y⁸/576) with y = ω h: below 1 up to y = 2√2, so an oscillation decays slowly; above it, growth |
| Keeps | linear invariants, the total momentum among them; the step is not symplectic (A10.7), and its energy falls steadily on an oscillation |
| Declared error | Richardson's estimate from a shadow run at half the substep, labelled estimated (A10.10) |
| Code | `integrators.rk4` (Tier 10) |
| Developed in | Lagrange's and Hamilton's mechanics |
| History | Runge{{index:Runge, Carl}}'s paper on the numerical solution of differential equations, 1895;[@runge1895numerische]{{chronology:runge1895}} Kutta{{index:Kutta, Martin Wilhelm}}'s paper of 1901 is untraced here |

The growth follows from the step's polynomial. On x″ = −ω² x the step multiplies the complex amplitude by R(i y) = 1 + i y − y²/2 − i y³/6 + y⁴/24, and

|R(i y)|² = 1 − y⁶/72 + y⁸/576,  {#eq:rk4-growth}

which is below 1 for y² < 8. At ω h = 1 the engine's step, read by its Jacobian in dual numbers, shrinks an oscillation by 0.99391 a step, the value equation {{num:eq:rk4-growth}} gives. A method of high order and small truncation still bleeds energy over a long run; for that reason it is set beside the symplectic steps in Hamilton's mechanics.

## Symplectic and splitting methods {#sec:symplectic}

A step is *symplectic* when its Jacobian Φ = ∂z₁/∂z₀ keeps the form Ω = [[0, I], [−I, 0]]: Φᵀ Ω Φ = Ω (A10.7). For one degree of freedom this is det Φ = 1: the step keeps area in the phase plane. Such a step keeps a modified energy close to the true one for exponentially long times, and its energy error oscillates without drift. Tier 10 checks the property on every system it steps, by the step's Jacobian taken with one dual seed per component (`integrators.step_jacobian`, `integrators.is_symplectic`). Hairer, Lubich and Wanner date the idea to De Vogelaere's report of 1956, "not followed up until (Ruth 1983) and (Feng 1985)".[@hairer2003geometric, §2.2]

### Symplectic Euler

The velocity changes first, and the place moves with the new velocity:

v₁ = v + a(x) h,  x₁ = x + v₁ h.  {#eq:symplectic-euler}

| | Symplectic Euler |
|---|---|
| Order and truncation | 1: a local error of ½ a h² on the place; on an oscillation, after whole periods, the error falls as h² |
| Stability | growth exactly 1 for ω h ≤ 2; beyond, one eigenvalue exceeds 1 and the run explodes |
| Keeps | phase-space area exactly; a modified energy, so the energy swings within each turn and returns; the total momentum of pairs |
| Declared error | as forward Euler: ½ \|a\| h² proven under a uniform field, Richardson's table to its second column elsewhere in Tier 5's World (A5.6); the factor 2 plus one gap in Tier 9 (A9.6) |
| Code | `World._advance`, `"symplectic euler"` (Tier 5); `SpringWorld.advance` and `linear.scheme` (Tier 9) |
| Developed in | {{ref:ch:ID}} |
| History | Hairer{{index:Hairer, Ernst}}, Lubich{{index:Lubich, Christian}} and Wanner{{index:Wanner, Gerhard}} present it as the composition from which Störmer–Verlet is built[@hairer2003geometric, §1.4] |

### Velocity Verlet, or Störmer–Verlet

A half kick, a drift and a half kick:{{index:Störmer–Verlet method}}

p_{½} = p + ½ h F(q),  q₁ = q + h M⁻¹ p_{½},  p₁ = p_{½} + ½ h F(q₁).  {#eq:verlet}

In Tier 5's variables, with a = F/m, the same step is x₁ = x + v h + ½ a(x) h², v₁ = v + ½ (a(x) + a(x₁)) h, the form the chapter on the long run uses.

| | Velocity Verlet |
|---|---|
| Order and truncation | 2: a local error of −⅙ ȧ h³ on the place, a global error of order h²; exact under a constant acceleration |
| Stability | growth exactly 1 for ω h ≤ 2 (A9.7); the same matrix trace and determinant as symplectic Euler |
| Keeps | phase-space area; time reversal; on a linear oscillator the shadow energy H̃ exactly, equation {{num:eq:shadow}}; the total momentum of pairs |
| Declared error | zero under a uniform field, proven; elsewhere Richardson's table to its second column in Tier 5's World (A5.6), \|run − shadow\| × 4/3 from a shadow at half the step in Tier 6 (A6.8), plus one gap in Tier 9 (A9.6); a proven band on H for a linear oscillator (A10.10) |
| Code | `World._advance`, `"velocity verlet"` (Tier 5); `Tumbling._verlet` (Tier 6, the angle stepped beside the place); `SpringWorld.advance` (Tier 9); `integrators.stormer_verlet` (Tier 10); `graded.verlet_ray` (Tier 11d, a ray in τ with ds = n dτ); `magnet_and_ring.AxialRun.step` (Tier 11b) |
| Developed in | the oscillators, Hamilton's mechanics, {{ref:ch:21}} |
| History | Störmer{{index:Störmer, Carl}}, 1907, for charged particles in the Earth's magnetic field; Verlet{{index:Verlet, Loup}}, 1967, in molecular dynamics; Hairer, Lubich and Wanner find the scheme in Newton{{index:Newton, Isaac}}'s *Principia* of 1687[@hairer2003geometric, §1.3; @verlet1967computer]{{chronology:stormer1907}}{{chronology:verlet1967}} |

Three variants are the engine's own. Tier 10 refuses the step where H is not separable with a constant mass matrix, since its kicks would miss forces that depend on the velocities (A10.9). Tier 9 meets forces that do depend on the velocity, a dashpot or drag, and takes the end's force at a predicted velocity, corrected once (`stepping.py`). And for a linear oscillator H = p²/(2m) + ½ k q², one step keeps exactly

H̃ = p²/(2m) + ½ k (1 − (ω h/2)²) q²,  {#eq:shadow}

so H stays within a fraction (ω h)²/(4 − (ω h)²) above H̃ for every step, with no growth: a band proven in closed form (`bands.shadow_energy`, `bands.band`, A10.10).

::: proof Baker–Campbell–Hausdorff derivation of Verlet's shadow Hamiltonian
Consider any smooth separable Hamiltonian H(q, p) = T(p) + V(q) with T(p) = |p|²/(2m). For any phase-space observable f(q, p), Hamilton's equations evolve f by the Lie derivative df/dt = {f, H} = D(H) f, where D(F) f = {f, F} = (∂f/∂q) · (∂F/∂p) − (∂f/∂p) · (∂F/∂q). By the Jacobi identity, the commutator of two Lie derivatives obeys [D(F), D(G)] = −D({F, G}), and iterating once gives [D(F), [D(G), D(K)]] = +D({F, {G, K} }).

A single velocity Verlet (kick–drift–kick) step of size h composes three exact flows: a half-kick under V, a full drift under T, and a second half-kick under V. As an operator on observables, the one-step map is

Φ_h = exp((h/2) D(V)) exp(h D(T)) exp((h/2) D(V)) = exp(Z(h)).

First, because reversing h gives Φ_{−h} ∘ Φ_h = I, the generator satisfies Z(−h) = −Z(h); every even power h^{2k} in Z(h) vanishes identically, proving time-reversibility and even-order accuracy. Second, set A = h D(V) and B = h D(T) and expand exp(A/2) exp(B) exp(A/2) to cubic order in A and B:

exp(A/2) exp(B) exp(A/2) = I + (A + B) + ½(A + B)² + (1/8) A² B + (1/4) A B A + (1/8) B A² + (1/4) A B² + (1/4) B² A + (1/6)(A³ + B³) + O(h⁴).

Subtracting the cubic term (1/6)(A + B)³ = (1/6)(A³ + B³ + A² B + A B A + B A² + A B² + B A B + B² A) leaves exactly

−(1/24)(A² B − 2 A B A + B A²) + (1/12)(B² A − 2 B A B + A B²) = −(1/24) [A, [A, B]] + (1/12) [B, [B, A]].

Therefore the symmetric Baker–Campbell–Hausdorff expansion yields

Z(h) = h (D(T) + D(V)) + h³ ( −(1/24) [D(V), [D(V), D(T)]] + (1/12) [D(T), [D(T), D(V)]] ) + O(h⁵) = h D(H_mod),

where the modified (shadow) Hamiltonian is

H_mod(q, p) = H(q, p) + h² ( −(1/24) {V, {V, T} } + (1/12) {T, {T, V} } ) + O(h⁴).

Evaluating the nested Poisson brackets for T = |p|²/(2m) gives {V, T} = ∇V · (p/m), hence {V, {V, T} } = |∇V(q)|²/m and {T, {T, V} } = (pᵀ ∇²V(q) p)/m², so

H_mod(q, p) = H(q, p) + h² ( (1/(12 m²)) pᵀ ∇²V(q) p − (1/(24 m)) |∇V(q)|² ) + O(h⁴).

For the harmonic oscillator V(q) = ½ k q² with ω² = k/m, this collapses to H_mod = (1 + (ω h)²/6) T + (1 − (ω h)²/12) V + O(h⁴). Dividing by the frequency-scaling factor (1 + (ω h)²/6) yields T + (1 − (ω h)²/4) V + O(h⁴), recovering the exact invariant {{ref:eq:shadow}} of the discrete step. Because the numerical trajectory follows the exact Hamiltonian flow of H_mod truncated at optimal order N ~ 1/h (up to an exponentially small remainder O(e^{−c/h}) per step for analytic potentials), H_mod stays nearly constant over exponentially long times and the physical energy H oscillates within a bounded O(h²) band with no secular drift.
:::

Hairer{{index:Hairer, Ernst}}, Lubich{{index:Lubich, Christian}} and Wanner{{index:Wanner, Gerhard}} set out the names: the Verlet method in molecular dynamics, the Störmer method after Carl Störmer, who "in 1907, used higher-order variants of it for his computations of the motion of ionised particles in the earth's magnetic field", the Encke method, and the leap-frog method of wave equations; Loup Verlet himself later found the scheme in Delambre{{index:Delambre, Jean-Baptiste Joseph}}'s tables of 1792 and in the *Principia*.[@hairer2003geometric, §1.3]

### The implicit midpoint rule

The phase velocity X = (∂H/∂p, −∂H/∂q) is taken at the midpoint of the step's own two ends:{{define:implicit midpoint rule}}

z₁ = z₀ + h X((z₀ + z₁)/2, t + h/2).  {#eq:midpoint}

The equation is solved for z₁ by Newton's method, its matrix I − (h/2) ∂X/∂z taken by dual numbers at z₀ and kept.

| | Implicit midpoint |
|---|---|
| Order and truncation | 2: a local error of order h³ |
| Stability | growth exactly 1 at every ω h: the step's Jacobian on a linear system is the Cayley transform (I − ½ h A)⁻¹(I + ½ h A) |
| Keeps | phase-space area for every H, separable or not; every quadratic invariant, so a circuit's field energy ½ Iᵀ L I + ½ qᵀ C⁻¹ q where nothing resists or drives |
| Declared error | Richardson's estimate from a half-step shadow (A10.10); each step's equation proven to have exactly one solution in a box by Krawczyk's test ({{ref:sec:equations}}, A10.8); a step Newton's method fails to solve in 40 iterations is refused (A10.8) |
| Code | `integrators.implicit_midpoint`, `krawczyk.proven_midpoint`, `krawczyk.midpoint_jacobian` (Tier 10); `network.CoupledCircuits.step`, with the circuits' linear step solved directly (Tier 11b, A11.23) |
| Developed in | Hamilton's mechanics, {{ref:ch:19}}, {{ref:ch:ID}} |
| History | untraced here |

### Leapfrog on a grid

Tier 9's string, u_tt = c² u_ss, is held at N + 1 nodes Δs apart and stepped with the Courant number r = c h / Δs:{{define:Courant number}}

u_j^{n+1} = u_j^n + (u_j^n − u_j^{n−1}) + r² ((u_{j+1}^n − u_j^n) + (u_{j−1}^n − u_j^n)).  {#eq:leapfrog}

| | Leapfrog for the wave equation |
|---|---|
| Order and truncation | 2 in h and in Δs; at r = 1 the step is d'Alembert's solution on the nodes, exactly (A9.10) |
| Stability | r ≤ 1, refused beyond (A9.9) |
| Keeps | each mode's amplitude, its growth exactly 1 for r ≤ 1; at r = 1 every wave, exactly |
| Declared error | none at r = 1; every operation's rounding found exactly (TwoSum, and a fused multiply-add for the product), and an error made at step m carried to step n by at most (n − m) times itself in each mode (A9.8) |
| Code | `String.step` (Tier 9) |
| Developed in | the chain of masses, {{ref:ch:IE}} |
| History | the condition named after Courant{{index:Courant, Richard}}, Friedrichs{{index:Friedrichs, Kurt}} and Lewy{{index:Lewy, Hans}}'s paper of 1928[@courant1928partiellen]{{chronology:courant1928-cfl}} |

### Maxwell's equations on a Yee grid

Tier 11c holds E on the edges of each cell and c B on its faces, half a step apart in time, and steps them by alternating half-steps, the leapfrog of the string carried to two fields, with the Courant number S = c h / Δs:{{index:Yee scheme}}

c B ← c B − S ∇ × E,  E ← E + S ∇ × (c B) − (h/ε₀) J,  {#eq:yee}

each curl taken across one cell (A11.35). A plane wave e^{i(k · x − ω t)} on the grid obeys sin(ω h/2) = S σ, σ = √(Σᵢ sin²(kᵢ Δs/2)), the scheme's exact relation, mode by mode.

| | The Yee scheme |
|---|---|
| Order and truncation | 2 in h and in Δs at a fixed S; on a line at S = 1 in vacuum the step is d'Alembert's solution on the nodes, exactly (A11.37) |
| Stability | S at most 1/√d on d axes, judged exactly on the float given, refused beyond (A11.36) |
| Keeps | a discrete energy, in vacuum and between conducting walls, which an electric loss only lowers; Gauss's law for a field painted from a potential (A11.39, A11.42) |
| Declared error | each plane wave's phase error exactly, from the relation above; a proven bound only for a Gaussian released from rest on a periodic grid in vacuum; elsewhere estimated by refinement, half the cell and half the step, the gap times 4/3, with the order the runs show checked (A11.38); the rounding bounded through the discrete energy (A11.39) |
| Code | `yee.YeeGrid.half_step`, `YeeGrid.__init__`, `yee.courant_limit`; `dispersion.phase_error`, `dispersion.pulse_error_bound`; `refinement.estimate`, `refinement.observed_order`; `grid_rounding.GridRounding` (Tier 11c) |
| Developed in | {{ref:ch:20}} |
| History | untraced here |

## Steps exact for a held force {#sec:exact}

Where the force or the source can be held through a step, some laws have a closed form for the step, and the truncation shrinks to what the hold leaves out.

### A ring's current over a step

L dI/dt + R I = EMF with the EMF held at its value at the step's start, τ = L/R:

I(t + h) = I(t) e^{−h/τ} + (EMF/R)(1 − e^{−h/τ}).  {#eq:ring}

The EMF's change within the step moves the current by at most max|dEMF/dt| · min(h²/(2L), h/R), declared in the current's range (A11.24). Stable at every step, since e^{−h/τ} < 1. Code: `Ring.step` (Tier 11b). Developed in {{ref:ch:19}}.

### A body under a constant force, at any speed

Tier 13b carries a body's proper velocity u = γ v. A force held through the step gives a constant proper acceleration α = F/m, so u grows linearly, u(t) = u₀ + α t, and the place follows in closed form, a hyperbola along α and a catenary across it, arranged so that no two nearly equal numbers are subtracted (A13.5, A13.7). The step adds rounding alone; the change of the force within the step is the scene's to bound. Code: `RelativisticParticle.step` and `closed_form.ConstantForce` (Tier 13b). Developed in {{ref:ch:25}}.

### A gas stepped from collision to collision

Between events a hard disc flies in a straight line, x + (t − t₀) v, exactly. Two discs whose separation and relative velocity are Δx and Δv, with σ the sum of their radii, meet after

Δt = c / (√D − b),  b = Δx · Δv,  c = |Δx|² − σ²,  D = b² − |Δv|² c,  {#eq:meeting}

the root written so that two positive numbers are added where the textbook's (−b − √D)/|Δv|² subtracts nearly equal ones (A12.3). Each event waits in a binary heap, and each disc keeps its earliest. While a disc's place is proven it carries ranges, and each decision is taken only where the ranges decide it; at its first undecided event it runs on in binary64 (A12.4, A12.27). Code: `meeting.discs_meet`, `gas.py`, `heap.py` (Tier 12). Developed in {{ref:ch:22}}. Alder and Wainwright set out the method for hard spheres in 1959.[@alder1959studies]{{chronology:alder1959-dynamics}}

## A particle pusher: Boris's step {#sec:boris}

A charge in E and B is kicked by half the electric impulse, turned about B, and kicked again; its place moves with the velocity half a step ahead, as in leapfrog:{{index:Boris step}}

v⁻ = v + (q E/m)(h/2),  t = (q B/m)(h/2),  s = 2t/(1 + t²),  v′ = v⁻ + v⁻ × t,  v⁺ = v⁻ + v′ × s,  v₁ = v⁺ + (q E/m)(h/2).  {#eq:boris}

The two cross products turn v⁻ through the angle 2 atan(Ω h/2), Ω = q B/m, and keep its size exactly in exact arithmetic.

| | Boris's step |
|---|---|
| Order and truncation | 2; in a uniform B the turn per step errs by 2 atan(Ω h/2) − Ω h ≈ −(Ω h)³/12, and the circle's radius by the factor √(1 + (Ω h/2)²) |
| Stability | growth exactly 1 at every Ω h in a magnetic field ({{ref:fig:stability}}) |
| Keeps | the speed in a magnetic field: the magnetic force does no work, and the step does none (A11.6) |
| Declared error | proven: the orbit in a uniform B is a regular polygon on a circle known in closed form, so its errors in phase and radius are closed forms (`boris_orbit`, A11.12) |
| Code | `lorentz.boris_velocity`, `lorentz.boris_step`, `lorentz.boris_orbit`, `lorentz.boris_phase_error`, `lorentz.boris_radius_factor` (Tier 11a); `charged_world.ChargedWorld.step` |
| Developed in | {{ref:sec:18/cyclotron}} |
| History | Boris{{index:Boris, Jay P.}}'s paper of 1970 on relativistic plasma simulation, as later bibliographies cite it; the paper is unread here[@boris1970]{{chronology:boris1970}} |

## Error estimation and extrapolation {#sec:estimation}

### Richardson's estimate

A run at the step h and a shadow run at h/2, from the same start, differ by about C hᵖ (1 − 2⁻ᵖ) when the error expands as C hᵖ; so

x_h − x ≈ (x_h − x_{h/2}) 2ᵖ/(2ᵖ − 1),  {#eq:richardson}

the factor 2 for either Euler method and 4/3 for Verlet. The estimate holds when the error has an expansion in powers of h, its leading term dominates and p is the order it follows; it overstates the error safely when the error falls faster, and falls short when a higher-order term dominates, as forward Euler's first step on a circle does. Tier 5's World therefore carries a second shadow at h/4 and takes the table to its second column, with that column's length as the margin on every axis.

| Where | Shadow | Factor | Label |
|---|---|---|---|
| Tier 5's World, a pull that depends on place | half and quarter step | Richardson's table to its second column, that column's length on every axis as the margin, plus the sensitivity's bound | estimated (A5.6) |
| Tier 6's tumbling body | half step | 4/3 on place, velocity, angle and spin | estimated (A6.8) |
| Tier 9's spring systems | half step | 2ᵖ/(2ᵖ − 1) + 1, a margin for the terms after the leading one | estimated (A9.6) |
| Tier 10's systems in a scene | half substep | Richardson's | estimated (A10.10) |
| Tier 10's phase cloud, a loop's area | every other point | (I_N − I_{N/2})/3, the trapezoid rule of order 2 | estimated (A10.19) |
| Tier 11b's circuits, Tier 11d's graded rays | half step | the gap | estimated (A5.6, A11.61) |
| Tier 11b's flux round a ring, Tier 11d's diffraction | half the points; twice the panels | the gap | estimated (A11.19, A11.70) |
| Tier 11c's grid | half the cell and half the step, S kept | 4/3, a third run checking the order | estimated (A11.38) |

Code: `World._declared` (Tier 5), `Tumbling.step` (Tier 6), `stepping.richardson` (Tier 9), `PhaseCloud` (Tier 10). Richardson{{index:Richardson, Lewis Fry}}'s paper of 1911 on finite differences and the paper of 1927 with J. Arthur Gaunt{{index:Gaunt, J. Arthur}}, "The Deferred Approach to the Limit", are the sources;[@richardson1911approximate; @richardson1927deferred]{{chronology:richardson1911}} both are unread here, and the pages where the extrapolation is set out are untraced.

### Proven truncation

Where the mathematics bounds what a step leaves out, the engine adds the bound and calls it proven.

- Forward and symplectic Euler under an acceleration held through the step: ½ |a| h² on the place, a step (`Particle1D.step`, `World._proven_truncation`, A0.16, A5.6).
- Velocity Verlet under a uniform field: zero (A5.6).
- A linear oscillator under any of the three integrators of Tier 5: the global error e obeys e_{n+1} = φ e_n + (Φ − φ)(y_n − y_p(t_n)) + (S(y_p(t_n)) − y_p(t_{n+1})) + r_n, with Φ the step's matrix and φ the exact flow's, both worked with ranges, so ‖e_n‖ is at most the sum of the local terms' norms, each grown by ‖φ‖ a step after it (`linear.LineBound`, A9.6). The norm is √(ω₀² u² + w²), twice the energy per kilogram under the root; the exact flow never lengthens it while the damping is at least zero.
- Verlet's band on a linear oscillator's energy, equation {{num:eq:shadow}} (A10.10).

### The sensitivity to the inputs, and a box that turns

Tier 5's World also bounds how far the run made by the true inputs, G and the masses within their measured ranges, can lie from the nominal run. Each step is written as shears, a kick v += c h a(x) and a drift x += c h v (`sensitivity.PROGRAMS`); the first order in each input's offset is carried by a dual number, the second by nested duals, the third-order remainder bounded over every place the true run can reach (A5.23, A5.24). What these leave out, rounding included, is carried in a parallelepiped C[−w, w] whose columns turn with the motion and are re-orthonormalized, Lohner's QR method, which tames the wrapping effect of a box held square to the axes (`enclosure.Enclosure`, A5.25).[@moore2009introduction, sec. 6.4] The derivation is in Tier 5's notes, "The World's error, derived".

### Stability limits, enforced

Two limits are checked on the line of the step that would break them: ω h < 2 for symplectic Euler and Verlet on a linear oscillator (`linear.checked_step`, A9.7; Tier 9's chain has its highest note at 2√(k/m), `chain.highest_frequency`), and r ≤ 1 for the string (`String.__init__`, A9.9). Forward Euler is run at any step, its proven bound growing with its state.

::: figure stability
{{svg:appb.stability}}
The factor by which one step multiplies the size of an oscillation x″ = −x, against ω h, read from the engine's own steps: Tier 9's `linear.scheme` for forward Euler, symplectic Euler and velocity Verlet, Tier 10's `step_jacobian` for classical Runge–Kutta and the implicit midpoint rule, and Tier 11a's `boris_velocity` for a velocity turned in a magnetic field. At ω h = 1 forward Euler gives 1.414, Runge–Kutta 0.99391, the rest 1; at ω h = 2.1 Verlet's growth is 1.877 and Runge–Kutta's 0.682; at 2.9 Runge–Kutta's has passed 1, at 1.193. The implicit midpoint rule and Boris's turn give 1 at every step.
:::

::: figure convergence
{{svg:appb.convergence}}
The distance in the phase plane from the start after one period of x″ = −x, started at (1, 0), against the steps per period N, on log scales, each run the engine's step in binary64. The slopes between 256 and 1024 steps are the orders: 1.02 for forward Euler, 2.00 for velocity Verlet and the implicit midpoint rule, 4.00 for classical Runge–Kutta. Symplectic Euler, of order 1, shows 2.00 after whole periods of an oscillation; at 512 steps it misses by 3.94 × 10⁻⁵, as Verlet does, so its thin dashed line lies on Verlet's. Runge–Kutta reaches 2.9 × 10⁻¹³ at 4096 steps.
:::

## Derivatives by dual numbers {#sec:duals}

A *dual number* a + b ε with ε² = 0 carries a value and its slope together. Every operation obeys the chain rule exactly, (a + a′ε)(b + b′ε) = a b + (a′ b + a b′) ε, so a function evaluated at x + ε returns f(x) + f′(x) ε, with no step to choose and nothing subtracted: the truncation and the cancellation of the difference quotient are both gone, and only rounding remains, which the engine's ranges hold.{{index:dual number}}

| | Dual numbers |
|---|---|
| Order and truncation | exact: no truncation; each part carries its range |
| Cost | one evaluation per seeded direction; a gradient in n axes takes n; a Jacobian of a 2n-dimensional step takes 2n |
| Keeps | the chain rule, exactly; nested duals, one per seed, ordered by their tags, give second derivatives |
| Declared error | the rounding of each part, held by the parts' ranges (A5.18, A10.2) |
| Code | `calculus.Dual`, `calculus.partial`, `gradient`, `divergence`, `curl` (Tier 5); `numbers.Jet`, the float dual, and `integrators.step_jacobian`, `field_jacobian` (Tier 10); the slopes of K and E in `elliptic.k_integral` and `e_integral` (Tier 11a); `dipole.force_on_dipole` (Tier 11a) |
| Developed in | Lagrange's mechanics |
| History | Clifford introduced the unit ε with ε² = 0 in his biquaternions, dated 1873;[@delphenich2012representation; @clifford1873preliminary]{{chronology:clifford1873-dual}} Wengert's automatic derivative evaluation program appeared in 1964[@wengert1964simple]{{chronology:wengert1964}} |

## Special functions with proven ranges {#sec:functions}

### Series with a bounded tail

The engine sums each elementary function from its Taylor series in its own arithmetic, after reducing the argument to where the series converges fast, and widens the sum by a bound on everything it leaves out and by the argument's own radius.

| Function | Reduction | Tail bound | Code |
|---|---|---|---|
| sin, cos | by whole turns, 2π with its range k times; refused beyond 8 rad unreduced (A1.9) | the first term left out, once a term falls below 10⁻²⁰ (A1.8) | `angles.sin`, `angles.cos` (Tier 1) |
| exp | x = n ln 2 + r, \|r\| ≤ ½ ln 2, then 2ⁿ exactly (Tiers 9, 13b); x/2ˢ with \|x/2ˢ\| ≤ ½, then squared back (Tiers 11a, 11d) | twice the next term | `functions.exp` (Tiers 9, 11a, 11d, 13b), `exponential.exp` (Tier 12) |
| log | x = m 2ᵉ with m within √2 of 1, then 2 atanh((m − 1)/(m + 1)) | the next term over 1 − u² | `functions.log` (Tiers 9, 11a, 13b) |
| atan | atan x = π/2 − atan(1/x) and π/4 + atan((x − 1)/(x + 1)), to \|x\| ≤ tan(π/8) | the next term, the series alternating | `functions.atan` (Tier 11a) |
| asin, acos, atan2 | enclosed through the sines: a rising function's inverse lies between two angles whose proven sines bracket y | the bracket | `functions` (Tier 11d, A11.67) |
| J₀, J₁; Fresnel's C and S | series to \|u\| = 3, then the auxiliary functions of NIST's DLMF, 7.12 | the first term left out | `functions` and `diffraction.fresnel_integrals` (Tier 11d, A11.70) |

The sine shows the cost of an unreduced series ({{ref:fig:sine}}). At x the terms climb to about xᵏ/k! before they cancel; their sizes sum to sinh x, and each carries a rounding of u times its size, so the radius grows like u sinh x: 1.2 × 10⁻¹⁶ at 0.5 rad, 4.5 × 10⁻¹³ at 8 rad. The reduction by whole turns brings every angle within π, where the radius is at most 2.1 × 10⁻¹⁵. Developed in the independence of the axes in the chapter on space and {{ref:sec:P2/verdict}}.

::: figure sine
{{svg:appb.sine}}
The radius of the range Tier 1's `angles.sin` gives the sine of an exact angle, against the angle, on a log scale (blue), beside u sinh x (dashed pink), the unit roundoff times the sum of the sizes of the series' terms. The radius is 1.2 × 10⁻¹⁶ at 0.5 rad, 4.2 × 10⁻¹⁶ at 2 rad and 4.5 × 10⁻¹³ at 8 rad, where the engine stops and asks for the angle reduced.
:::

### The arithmetic-geometric mean and the elliptic integrals

From a₀ = a and b₀ = b, both positive,{{define:arithmetic-geometric mean}}

a_{n+1} = ½ (a_n + b_n),  b_{n+1} = √(a_n b_n),  {#eq:agm}

the a's fall and the b's rise to one limit M(a, b), with every b_n ≤ M ≤ a_n, and the gap a_n − b_n squares at each step. Worked with ranges, the last bracket [b_n, a_n] holds M: a range proven by the bracket itself. Then

K(k) = π / (2 M(1, √(1 − k²))),  E = K (1 − Σ 2^{n−1} c_n²),  c_{n+1} = (a_n − b_n)/2,  {#eq:elliptic}

the second with c₀ = k and a tail at most twice the next term, since c_{n+1} = c_n²/(4 a_{n+1}). A pendulum swinging to θ₀ has the period T₀/M(1, cos(θ₀/2)), T₀ its small-swing period.

| | Arithmetic-geometric mean |
|---|---|
| Order and truncation | quadratic convergence: the bracket's width squares a step, below rounding within six steps for k up to sin 89.9° |
| Keeps | the bracket b_n ≤ M ≤ a_n at every step |
| Declared error | the last bracket, proven (A8.11, A9.23, A11.10); E's tail bounded; the slopes dK/dm and dE/dm from K and E themselves, or from their series near m = 0 |
| Code | `elliptic.arithmetic_geometric_mean`, `complete_elliptic_k` (Tiers 8 and 9); `elliptic.k_integral`, `e_integral` (Tier 11a), used by `magnetic.Loop` and `flux.mutual_inductance_of_rings`; `pendulum.simple_period` (Tier 8); `elliptic.period_ratio` (Tier 9); `exponential` (Tier 12, for Onsager's energy) |
| Developed in | the oscillators, {{ref:ch:18}} |
| History | Gauss{{index:Gauss, Carl Friedrich}}'s diary, 30 May 1799: the mean of 1 and √2 is π/ϖ "to the eleventh decimal place"; the relation K = π/(2M) published in 1818 in a paper on secular perturbations, his only published article on the mean[@cox1984arithmetic, 281]{{chronology:gauss1799-agm}}{{chronology:gauss1818-agm}} |

## Quadrature {#sec:quadrature}

| Rule | Scheme | Error | Code |
|---|---|---|---|
| trapezoid, round a ring | (2π a/N) Σ A(r_k) · t_k, N = 64 | for a smooth periodic integrand it falls faster than any power of 1/N; estimated by the gap to N/2 (A11.19) | `flux.flux_through_ring` (Tier 11b) |
| trapezoid, round a loop of states | Σ p dq over the polygon through the points | exact for the polygon; the curve's share estimated by (I_N − I_{N/2})/3 (A10.19) | `cloud.PhaseCloud` (Tier 10) |
| midpoint, along a moving conductor | Σ (v × B) · Δl at each piece's middle | of order 2 in the piece's length | `motional.motional_emf` (Tier 11b) |
| Gauss–Legendre panels | 8 points on each panel a tenth of a fringe wide | exact for polynomials of degree 15 on a panel; estimated by the gap to twice the panels (A11.70) | `diffraction.integrated` (Tier 11d) |

Developed in Hamilton's mechanics, {{ref:ch:19}} and {{ref:ch:21}}. The histories of these rules are untraced here.

## Equations and linear systems {#sec:equations}

### Bisection with ranges

A function that rises strictly on [low, high], evaluated in the engine's arithmetic, keeps its root in the bracket at each halving while the ranges at the midpoint decide the sign; when they overlap the target, the bracket is as narrow as the arithmetic allows, and it is the proven range. Code: `closed_form.pith_ball_angle` (Tier 11a), `van_der_waals` (Tier 12, the liquid and vapour roots), `statistics.critical_value` (Tier 12); the normal modes' roots are proven the same way, by opposite signs of det(K − λ M) at a narrow bracket's ends (`modes._proven_root`, Tier 10). The retarded time of a field from a moving charge, the root of c (t − t_r) = |x − r(t_r)|, unique below the speed of light, is found by bisection in floats and then bracketed with each end's sign proven by ranges (`retarded.retarded_time`, Tier 11c, A11.43).

### Newton's method and Krawczyk's test

Newton's method, x₁ = x − F′(x)⁻¹ F(x), converges quadratically near a simple root and proves nothing. Krawczyk{{index:Krawczyk, R.}}'s operator makes it a proof: for a box X = c ± r, Y a float inverse of F′(c),

K(X) = c − Y F(c) + (I − Y F′(X))(X − c),  {#eq:krawczyk}

with F′(X) enclosed over the whole box; if K(X) lies inside X, F has exactly one zero in X, and it lies in K(X). The engine widens a box that fails by ε-inflation before it gives up, and halves a step whose equation it cannot prove. Code: `integrators.implicit_midpoint` (Newton), `krawczyk.krawczyk`, `inflated_krawczyk`, `proven_midpoint` (Tier 10, A10.8); `modes.equilibrium` (Tier 10). Developed in Hamilton's mechanics. Krawczyk published the test in 1969.[@krawczyk1969newton; @moore2009introduction, chap. 8]{{chronology:krawczyk1969-test}}

### Linear systems

| Method | Where | Arithmetic | Code |
|---|---|---|---|
| Cholesky, M = L D Lᵀ, square-root free | the mass matrix of a system in generalized coordinates; a pivot whose range reaches zero refuses the state (A10.3) | either, floats or ranges | `linear.cholesky`, `solve` (Tier 10) |
| Cholesky with ranges | the inductance matrix, refused where its positive definiteness is left open (A11.23) | ranges | `network.check_positive_definite` (Tier 11b) |
| Gaussian elimination, partial pivoting | the contact solve's derivative S and its residuals (A7.9, A8.8); any square matrix in Tier 10, the pivot chosen by its middle | floats; either in Tier 10 | `declared._solve` (Tier 7), `declared._solve_many` (Tier 8), `linear.general_solve` (Tier 10) |
| Gaussian elimination without pivoting | the circuits' step | ranges | `network.solve` (Tier 11b) |

## Contact solvers {#sec:contact}

### Sequential impulses

Each contact point's closing speed u must reach its target, −e u₀ for a fresh contact; one impulse along the normal changes it by K per unit, K the inverse effective mass. The solver passes over the points in turn, ten passes a step (A7.7), and at each point

Δj = (target − u)/K,  j ← max(j + Δj, 0),  {#eq:impulse}

applying the change of the clamped total: a point's total impulse never pulls (A7.6). This is the Gauss–Seidel iteration on the contact equations, with a projection onto j ≥ 0.{{index:sequential impulses}}

| | Sequential impulses |
|---|---|
| Order and truncation | an iteration: the residual after the passes is what it leaves undone |
| Keeps | each pair's momentum and angular momentum exactly, the impulses being equal and opposite at one point (A7.5); the step fails if an island's momentum leaves its range (A7.17) |
| Declared error | proven for one fresh point; estimated otherwise, from the solve's derivative S along its run, the lag of a contact begun within the step, an uncertain restitution, and what the passes leave undone (A7.9, A7.10) |
| Code | `solver.resolve`, `solver._passes`, `declared.proven`, `declared.estimated`, `declared.unfinished` (Tier 7) |
| Developed in | {{ref:ch:IC}} |
| History | Catto{{index:Catto, Erin}}'s talk at the Game Developers Conference of 2006, and box2d-lite's ten passes[@catto2006sequential; @catto-box2dlite] |

Tier 8 extends the solve to every constraint row (`constraint.solve`, `constraint._passes`, `_update`). A row's total is clamped as its kind demands: a contact pushes, a rope pulls, and friction stays within |P_t| ≤ μ P_n, the clamp moving with the normal impulse (A8.1). A row that persists from the step before starts from its old impulse, *warm starting*, after the forces the step already applied are removed (`_remove_applied`); rows that act together, a joint's, are solved as a block (A8.14). The declared ranges are estimated (A8.8, `declared.estimated` of Tier 8).

### Position correction

A constraint the velocities keep can still drift in place. Projection moves each body along M⁻¹ Jᵀ by ΔP = −C/K, a few passes, the nonlinear Gauss–Seidel of box2d's position solver and of SHAKE, and leaves the velocities alone; Baumgarte's alternative adds a target −β C/h to the velocity solve. Either moves bodies by no law of motion, so the distance moved is declared (`correction.project`, `correction.bias`, A8.7). Baumgarte{{index:Baumgarte, J.}} published his stabilization in 1972; Hairer, Lubich and Wanner credit SHAKE to Ryckaert{{index:Ryckaert, Jean-Paul}}, Ciccotti{{index:Ciccotti, Giovanni}} and Berendsen{{index:Berendsen, Herman J. C.}} in 1977.[@baumgarte1972stabilization; @hairer2003geometric, §6.2]{{chronology:baumgarte1972-stabilization}}

## Statistical methods {#sec:statistics}

These estimate; none proves. Each result carries a standard error, and a verdict reads it in standard deviations (A0.40, Appendix C).

| Method | Scheme | What it gives | Code |
|---|---|---|---|
| Metropolis | flip one spin, accept with probability min(1, e^{−ΔE/kT}) | a chain whose states are distributed as e^{−E/kT}, by detailed balance (A12.64) | `ising.metropolis_sweep`, `acceptance` (Tier 12) |
| Wolff | grow a cluster of aligned neighbours, each added with probability 1 − e^{−2J/kT}, and turn it over | the same distribution in zero field, a whole cluster turned at once (A12.64) | `ising.wolff_step`, `wolff_sweep` |
| Block averages | means of blocks doubled in length until the standard error stops growing | the standard error of a correlated mean (A12.6) | `statistics.block_average` |
| Integrated autocorrelation time | τ = ½ + Σ_{t=1}^{W} ρ(t), the window closing at the first W ≥ 6τ | n/(2τ) independent samples, and the error √(2τ var/n) (A12.62) | `montecarlo.integrated_time`, `estimate` |
| Jackknife | a function of means recomputed with each block left out | its standard error | `montecarlo.jackknife` |
| χ² test | Σ (O − E)²/E over bins of at least five expected counts; its tail in closed form for even degrees of freedom | a verdict on a distribution of speeds (A12.7, A12.8) | `statistics.chi_squared`, `chi_squared_tail` |
| Benettin's twins | step a twin δ₀ away, record ln(δ_k/δ₀) every τ, pull it back to δ₀ | the largest Lyapunov exponent, λ ≈ (1/(N τ)) Σ ln(δ_k/δ₀), and its spread over windows (A10.11) | `chaos.benettin`, `lyapunov_estimate` (Tier 10) |

Every sum of a mean is `math.fsum`'s, correctly rounded, so a mean's rounding is half a unit in the last place, far below its statistical error (A12.62). Developed in Hamilton's mechanics and {{ref:ch:23}}. The sources, each a paper whose year and title are read in Crossref's record: Metropolis, Rosenbluth, Rosenbluth, Teller and Teller, 1953;[@metropolis1953equation]{{chronology:metropolis1953-montecarlo}} Wolff, 1989;[@wolff1989collective]{{chronology:wolff1989-cluster}} Flyvbjerg and Petersen, 1989;[@flyvbjerg1989error]{{chronology:flyvbjerg1989-blocking}} Benettin, Galgani, Giorgilli and Strelcyn, 1980.[@benettin1980lyapunov]{{chronology:benettin1980-lyapunov}}

## The methods side by side {#sec:table}

The cost counts evaluations of the force or the field a step; "solve" marks an equation solved each step.

| Method | Order | Cost a step | Keeps | Growth on an oscillation | Declared error |
|---|---|---|---|---|---|
| forward Euler | 1 | 1 | linear invariants, momentum of pairs | √(1 + ω²h²) | proven held; estimated |
| classical Runge–Kutta | 4 | 4 | linear invariants | below 1 to 2√2 | estimated |
| symplectic Euler | 1 | 1 | area, momentum of pairs | 1 to ω h = 2 | proven held; estimated |
| velocity Verlet | 2 | 1 (the end's force is the next start's) | area, reversal, H̃ on a linear system | 1 to ω h = 2 | proven uniform; estimated; band proven |
| implicit midpoint | 2 | solve, Newton | area for any H, quadratic invariants | 1 at every step | estimated; equation proven |
| leapfrog on a grid | 2 | 1 per node | each mode's energy | 1 to r = 1 | rounding only at r = 1 |
| Yee scheme | 2 | 1 per cell | a discrete energy | 1 to S = 1/√d | phase exact per wave; a pulse proven; estimated |
| ring's exact step | exact for a held EMF | 1 exponential | the flux of a perfect ring | below 1 | proven |
| constant-force hyperbola | exact for a held force | closed form | the held force's exact motion | — | rounding |
| event-driven flight | exact | one root per pair | energy and momentum at each meeting | — | proven until undecided |
| Boris's step | 2 | 1 | the speed in a magnetic field | 1 at every step | proven in a uniform B |
| dual numbers | exact | 1 per seed | the chain rule | — | rounding |
| arithmetic-geometric mean | quadratic | a few steps | its bracket | — | proven |
| sequential impulses | iteration | 10 passes | momentum, angular momentum | — | proven for one point; estimated |

## Verification & Validation (V&V) and Richardson Grid Convergence Index {#sec:vv-gci}

A single numerical run—no matter how crisp its plot—never proves that its discretization error is small. Formal computational Verification & Validation (ASME V&V 20) separates two distinct questions: *verification* ("are we solving the equations right?", quantifying numerical truncation error) and *validation* ("are we solving the right equations?", comparing the converged prediction against empirical data with uncertainty).

For verification, run the same `.scene` world on three systematically refined grids or time steps h₁ < h₂ < h₃ with constant refinement ratio r = h₂ / h₁ = h₃ / h₂ > 1 (typically r = 2), obtaining scalar observables f₁, f₂, f₃. Assuming the run lies in the asymptotic convergence range f(h) = f_exact + C h^p + O(h^{p+1}), taking differences eliminates the unknown exact value f_exact:

f₃ − f₂ = C h₁^p r^p (r^p − 1),   f₂ − f₁ = C h₁^p (r^p − 1).

Dividing the two differences isolates the *observed order of accuracy* p directly from the data:

p = ln(|(f₃ − f₂) / (f₂ − f₁)|) / ln r.  {#eq:observed-order}

Comparing p against the formal order p_formal of the method (for instance p_formal = 2 for Störmer–Verlet, Crank–Nicolson, or Yee FDTD, and p_formal = 4 for classical RK4) immediately detects bugs, boundary-condition degradation, or non-smoothness. Richardson extrapolation then yields the higher-order estimate f_ext = f₁ + (f₁ − f₂) / (r^p − 1), and Roache's *Grid Convergence Index (GCI)* converts the fractional discretization error ε_{21} = |(f₂ − f₁) / f₁| into a conservative numerical uncertainty bound with safety factor F_s = 1.25 (for three-grid studies):

GCI_fine = F_s |ε_{21}| / (r^p − 1).  {#eq:gci}

When combined in quadrature with parameter uncertainty u_input and experimental measurement uncertainty u_data (Appendix C), GCI_fine completes the formal validation budget u_val = √(u_num² + u_input² + u_data²), certifying whether a simulation agrees with experiment cleanly or reveals missing physics. The same three-level convergence verification governs unstructured boundary-fitted discretizations—such as 2D Bowyer–Watson Delaunay P1 finite elements (solving weak Galerkin systems K u = f on arbitrary curved domains with expected H¹ error O(h) and L² error O(h²))—as well as native accelerated targets (ISO C99 + OpenMP, Metal, CUDA, and MPI halo-exchange codegen), where differential checks against the pure-Python solver verify bit-level or roundoff-level parity before any high-throughput sweep is trusted.

::: sim
Automated three-level refinement, observed-order extraction {{ref:eq:observed-order}}, Roache GCI {{ref:eq:gci}}, energy/invariant drift checks, differential Python-vs-C/GPU parity checks, and standalone HTML/JSON V&V certificate generation live in `simulation/api/engineering.py` (`certify_scene`, `benchmark_solvers(vv20=True)`, `compare_python_vs_c`); pure-Python unstructured Delaunay P1 finite elements live in `simulation/solvers/fem2d.py` (`DelaunayMesh2D`, `FEMSolver2D`, `fem_domain`), and GPU/cluster emitters (Metal, CUDA, MPI) live in `simulation/language/codegen/pde_gpu_emitter.py`.
:::

## Shared-BVH blind contact and two-way field coupling {#sec:blind-contact}

Heterogeneous multi-physics scenes combine deformable cloth sheets, tetrahedral solids, rigid CAD or sculpted obstacles, discrete mass-spring lattices, and continuum acoustic wave fields in one shared three-dimensional coordinate space. Entities store zero hardcoded obstacle target lists. At each substep, internal mechanics advance independently, and a single global bounding-volume hierarchy (`AABBTree` with leaf size 4) is rebuilt over live triangles and entity bounding boxes.

Broad-phase discovery collects overlapping entity bounding-box pairs padded by twice the maximum contact radius plus 10⁻³ m. Narrow-phase discovery performs sphere-tree queries against the shared hierarchy and evaluates either closest-point barycentric projections onto triangles or signed-distance values with finite-difference surface normals. For a vertex with inverse mass w_p meeting a triangle with barycentric weights (u, v, w) and nodal inverse masses (w_a, w_b, w_c) at separation d below r_eff = r_src + r_dst, the penetration p_pen = r_eff − d is projected along the contact normal 𝐧 weighted by the effective compliance denominator:

D = w_p + w_a u² + w_b v² + w_c w²,  s_corr = p_pen / D.

For approaching motion (relative normal speed v_n < 0), two-way impulse exchange applies normal restitution j_n = −(1 + e) v_n / D with e = min(e_src, e_dst) and Coulomb tangential friction clamped at |j_t| ≤ μ j_n with μ = ½(μ_src + μ_dst), logging every discovered contact with its timestamp, source and target names, point, normal, impulse, and penetration.

A spatial coupler links discrete mechanics and continuum acoustics in both directions through a normalized Gaussian kernel exp(−|Δ𝐱|² / (2 σ²)) truncated at reach 3 σ. Forward coupling deposits contact impulses and discrete lattice or deformable-surface velocities as smooth pressure pulses before advancing the acoustic FDTD grid with CFL-safe substepping. Backward coupling samples central-difference pressure gradients −∇p at discrete vertices to apply back-reaction accelerations, and tracks the live L² velocity discrepancy against the acoustic impedance Z = ρ₀ c₀.

::: sim
The shared-BVH blind-contact architecture lives in `simulation/solvers/unified_world.py`: `WorldSpatialIndex`, `UnifiedWorld`, `DiscreteContinuumCoupler`, `ContactEvent`, `WorldEntity`, `ClothEntity`, `TetEntity`, `CADSolidEntity`, `DiscreteLatticeEntity`, and `ContinuumAcousticEntity`. Verified in `tests/test_unified_world.py`: swapping unknown CAD/sculpted obstacles under the exact same blind cloth produces distinct discovered targets, contact times, and contact points with zero obstacle lists attached to the cloth mesh.
:::

## Three-dimensional turbulent and compressible reacting flows {#sec:cfd-3d}

### Staggered-MAC incompressible Navier–Stokes

Three-dimensional incompressible flow evolves velocity 𝐮 = (u, v, w) and kinematic pressure p on a uniform Cartesian staggered Marker-and-Cell (MAC) grid over [0, L_x] × [0, L_y] × [0, L_z]:

∂𝐮/∂t + (𝐮 · ∇)𝐮 = −(1/ρ) ∇p + ∇ · ((ν + ν_t)(∇𝐮 + ∇𝐮ᵀ)) + 𝐟,  ∇ · 𝐮 = 0.

Chorin projection enforces incompressibility by solving the symmetric positive (semi-)definite 3D discrete negative Laplacian for pressure using either Jacobi-preconditioned conjugate gradient (PCG) or Red-Black Gauss–Seidel (RBGS) on periodic, lid-driven cavity, and parabolic-inflow channel domains supporting arbitrary 3D solid obstacle masks.

Two turbulence closures augment molecular kinematic viscosity ν with an eddy viscosity ν_t:

- Smagorinsky large-eddy simulation (LES) uses default constant C_s = 0.17, filter scale Δ, Van Driest near-wall damping with A⁺ = 26.0, and Launder–Spalding log-law wall shear evaluation (κ = 0.41, B = 5.2).
- Menter's k–ω shear stress transport (SST) model carries standard closure constants β* = 0.09, a₁ = 0.31, σ_{k1} = 0.85, σ_{k2} = 1.0, σ_{ω1} = 0.5, σ_{ω2} = 0.856, β₁ = 0.075, and β₂ = 0.0828. Bounded blending functions F₁, F₂ ∈ [0, 1] transition between near-wall k–ω and free-stream k–ε regimes with ν_t = a₁ k / max(a₁ ω, |S| F₂), enforcing positive floors k ≥ 10⁻¹², ω ≥ 10⁻⁶, and cross-diffusion floor CD_{kω} ≥ 10⁻¹⁰.

Vorticity magnitude, Q-criterion, wall shear stress dictionaries, and ParaView XML `.vtu` hexahedral exports expose coherent 3D structures. On a 6 × 6 × 6 laminar lid-driven cavity (ν = 0.05, 15 steps at Δt = 0.01), PCG maintains max|∇ · 𝐮| < 10⁻⁹, RBGS maintains max|∇ · 𝐮| < 10⁻⁸, and the two velocity fields agree to below 10⁻⁷.

### Unsplit 3D HLLC MUSCL–Hancock compressible reacting flow

Compressible multi-species Euler and Navier–Stokes dynamics advance conserved cell averages (ρ, ρ u, ρ v, ρ w, E, ρ Y) with total energy E = p/(γ − 1) + ½ ρ (u² + v² + w²) + ρ q (1 − Y), where Y tracks reaction progress and q is the heat release per unit mass. Spatial reconstruction applies unsplit 3D MUSCL–Hancock total-variation-diminishing slopes limited by the Van Leer limiter. Interface fluxes are evaluated in local (normal, t₁, t₂) coordinates by the 3D HLLC approximate Riemann solver using pressure-based wave-speed estimates (s_L, s_*, s_R). Viscous runs add Sutherland dynamic viscosity, Fourier heat conduction, and Fickian species diffusion. Exothermic finite-rate Arrhenius kinetics advance via symmetric Strang splitting: a half-step chemistry update (0.5 Δt), a full hydrodynamic update (Δt), and a closing half-step chemistry update (0.5 Δt).

Verified checks on the 3D reacting solver confirm planar Sod shock tube accuracy on an 80 × 3 × 3 grid at t = 0.15 (CFL = 0.3) with density L¹ error below 0.025 and transverse velocity and density variation below 10⁻¹⁴. A 10 × 10 × 10 spherical reacting blast at t = 0.08 (CFL = 0.25) conserves mass, total energy, and octant symmetry to relative error below 10⁻¹².

::: sim
Pure-Python 3D CFD solvers live in `simulation/solvers/fluid_projection_3d.py` (`FluidProjection3D`, `TURBULENCE_MODELS_3D`) and `simulation/solvers/compressible_reacting_3d.py` (`CompressibleReacting3D`, `hllc_flux_3d`, `sod_shock_3d`, `sod_l1_error_3d`, `reacting_blast_3d`), with turbulence constants shared from `simulation/solvers/fluid_projection.py`. Standalone ISO C99 + OpenMP emitters and drivers live in `simulation/language/codegen/cfd_3d_c_emitter.py`. Verification tests live in `tests/test_cfd_3d.py`.
:::

## Three-dimensional unstructured P1 tetrahedral elasticity {#sec:elasticity-fem3d}

Linear isotropic Navier–Cauchy elasticity is discretized on unstructured positive-volume tetrahedral meshes (`AdaptiveTetMesh3D`) with three displacement degrees of freedom per node. Young's modulus E > 0 and Poisson's ratio ν ∈ (−1, 0.5) convert to Lamé parameters via μ = E / (2(1 + ν)) and λ = E ν / ((1 + ν)(1 − 2ν)), forming the symmetric 6 × 6 Voigt constitutive matrix D in ordering [xx, yy, zz, yz, xz, xy] with diagonal entries (λ + 2μ, λ + 2μ, λ + 2μ, μ, μ, μ) and off-diagonal normal couplings λ.

On each tetrahedron of volume V_e, the four linear P1 shape-function gradients define the constant 6 × 12 strain-displacement matrix B and the exact symmetric 12 × 12 element stiffness matrix:

K_e = V_e Bᵀ D B.

Global assembly fills a compressed sparse row matrix (`SparseCSR`). Neumann surface tractions integrate over boundary triangles using 3-point symmetric Gauss quadrature (exact through degree 2), and prescribed Dirichlet displacements apply through symmetric static elimination so the reduced system stays symmetric positive definite. Three linear solvers operate on the reduced system: Jacobi-preconditioned conjugate gradient (with true-residual verification), skyline sparse Cholesky factorization, and Ruge–Stüben algebraic multigrid (`RugeStubenAMG`). Post-processing computes per-tetrahedron Voigt strain, 3 × 3 Cauchy stress tensors, elastic strain energy, and von Mises equivalent stress:

σ_vM = √(½[(σ_{xx} − σ_{yy})² + (σ_{yy} − σ_{zz})² + (σ_{zz} − σ_{xx})²] + 3(τ_{yz}² + τ_{xz}² + τ_{xy}²)).

Linear P1 tetrahedra represent constant strain inside each element, which introduces parasitic shear energy during bending (shear locking). On an end-loaded 3D cantilever beam (L = 2.0, width 0.5, height 0.5, E = 7.0 × 10¹⁰, ν = 0.3), the mean tip deflection therefore converges monotonically from below toward Euler–Bernoulli and Timoshenko beam theory as subdivisions refine from (8, 3, 3) to (16, 4, 4), reaching under 22 % discrepancy against Euler–Bernoulli and under 25 % against Timoshenko on the finer grid. On a unit-cube uniaxial tension patch test, PCG and sparse Cholesky reproduce exact analytical displacements, stresses, von Mises stress, and strain energy to relative error below 10⁻¹¹, while Ruge–Stüben AMG matches below 10⁻¹⁰. On a perforated mounting flange carved from a signed-distance function, the solver captures a stress concentration factor above 1.5 and exports ParaView `.vtu` displacement and stress fields.

::: sim
The 3D P1 elasticity solver lives in `simulation/solvers/elasticity_fem3d.py` (`ElasticityFEM3D`, `ElasticityResult3D`, `lame_from_young_poisson`, `young_poisson_from_lame`, `isotropic_constitutive_matrix`, `element_strain_displacement`, `element_stiffness_matrix`, `jacobi_pcg_solve`, `von_mises_stress`, `emit_elasticity_fem3d_c99`, `compile_and_run_elasticity_c99`). Sparse CSR and multigrid solvers live in `simulation/solvers/sparse_solvers.py` (`SparseCSR`, `RugeStubenAMG`, `sparse_cholesky_solve`). Tests live in `tests/test_elasticity_fem3d.py`.
:::

## Precondition/postcondition dependency-DAG parallelism {#sec:parallel-dag}

Each solver or scene term declares a static footprint (`TermIO`) comprising its resource read set, write set, lifted-assumption bend set, estimated cost, and barrier flag. Dependency analysis emits four directed hazard edge kinds between terms in program order:

- RAW (read after write): a later term reads a resource written by an earlier term;
- WAR (write after read): a later term overwrites or bends a resource read since the prior write;
- WAW (write after write): two terms write or bend the same resource;
- BARRIER: explicit synchronization boundaries inserted at couplings, stop-condition watches, and mid-run bends.

Topological sorting partitions conflict-free terms into ordered waves, each carrying a deterministic `reduction_order`, backend hint (`serial`, `serial_barrier`, `openmp`, `mpi`, or `mpi_openmp`), total work, critical-path cost, and work-span speedup bound.

To keep concurrent execution isolated under assumption lifting (A0.49), the active enforcement ledger stack is stored as an immutable tuple inside a Python `ContextVar` (`RegimeSnapshot`). Executing a wave runs every term inside a fresh `contextvars.copy_context()` seeded with `snapshot_regime()` and restored via `restore_regime()`, ensuring lifted or bent rules inside one term stay isolated from sibling terms, subsequent waves, and the caller.

Two compiled or multi-process backends preserve fixed deterministic reduction order:

- A standalone ISO C99 + OpenMP DAG emitter places independent terms in parallel waves inside `#pragma omp parallel sections`, accelerates inner term loops with `#pragma omp parallel for schedule(static) reduction(+:...)`, inserts `#pragma omp flush` barriers between waves, and sums wave outputs strictly in `reduction_order`.
- Coarse independent waves execute across spawned `ProcessPoolExecutor` worker processes, packing and unpacking immutable `RegimeSnapshot` tuples across process boundaries while keeping core solver modules single-threaded.

::: sim
Dependency analysis and context-isolated execution live in `simulation/language/analysis/parallel_dag.py` (`TermIO`, `DependencyEdge`, `ParallelWave`, `ParallelPlan`, `ParallelExecutionResult`, `analyze_term_dependencies`, `analyze_scene_parallelism`, `execute_parallel_plan`). The C99 + OpenMP DAG emitter lives in `simulation/language/codegen/parallel_dag_c_emitter.py` (`emit_parallel_dag_openmp_c99`, `compile_and_run_openmp_dag`). `ContextVar` regime snapshots live in `mathematics/core/enforcement.py` (`RegimeSnapshot`, `snapshot_regime`, `restore_regime`, `using_regime`). Process-pool coarse-wave and sweep helpers live in `physics_engine/parallel.py` (`execute_coarse_waves_mp`, `parallel_sweep_scenes`).
:::

## Quantitative phase-space diagnostics {#sec:phase-analytics}

General dynamical trajectories (t_k, 𝐪_k, 𝐩_k) across arbitrary numbers of degrees of freedom admit a standard library suite of phase-space diagnostics:

1. Canonical principal-mode projection. Exact symmetric Jacobi eigendecomposition (`jacobi_symmetric_eigen`) diagonalizes the configuration covariance matrix (or momentum covariance if configuration trace is zero). Applying the same orthogonal eigenvector basis V to both centered 𝐪 and centered 𝐩 produces principal coordinates (𝐐, 𝐏) that preserve the canonical symplectic 2-form Σ_i dp_i ∧ dq_i = Σ_k dP_k ∧ dQ_k to machine precision (orthogonality error below 10⁻¹¹ and symplectic form invariance below 10⁻¹⁰ on the 3-DOF test in `tests/test_phase_analytics_and_theory.py`).
2. Fixed-point classification. Global ordinary least squares and distance-weighted local fits near trajectory slowdowns fit [q̇, ṗ] = 𝐜 + J [q, p]. From trace tr(J), determinant det(J), and discriminant Δ = tr(J)² − 4 det(J), each equilibrium is classified into center, saddle, stable focus, unstable focus, stable node, or unstable node.
3. Poincaré sections. Linear interpolation locates upward crossings of q₀ = q_section with p₀ > 0. Momentum dispersion (and transverse dispersion for multi-DOF trajectories) separates periodic (dispersion < 0.02), quasiperiodic (0.02 to 0.15), and chaotic or aperiodic regimes (dispersion ≥ 0.15) once at least three crossings occur.
4. Rosenstein maximal Lyapunov exponent. Standardized phase-space states pair reference points with nearest neighbors separated in time beyond a Theiler window set by the dominant period. Averaging ½ ln d²(k) over lag k and fitting the initial linear region before saturation (85 % of total rise) yields λ_max and predictability horizon T_p = 1 / λ_max when λ_max > 10⁻⁴.
5. Symplectic action integral. Between consecutive Poincaré crossings, the shoelace polygon area yields the closed-loop action J = (1 / 2π) ∮ p dq alongside its mean, standard deviation, fractional drift, and end-to-end drift. On a linear harmonic oscillator, J matches E / ω to within 1 %, while the Hénon–Heiles trajectory at chaotic energy E = 1/6 exhibits λ_max > 0.02 and positive section dispersion.
6. Hann-windowed FFT spectrum. Uniform resampling, mean removal, Hann windowing, zero-padded iterative radix-2 Cooley–Tukey FFT (capped at 4096 points), and quadratic sub-bin peak interpolation extract dominant frequencies and inter-mode winding ratios.

::: sim
Pure-Python phase-space diagnostics live in `simulation/epistemic/phase_analytics.py` (`jacobi_symmetric_eigen`, `principal_projection`, `classify_jacobian_2x2`, `analyze_phase_space`) and panel prioritization helpers live in `simulation/epistemic/phase_diagram.py` (`principal_panels`, `most_moving`, `analyze_panels`). Verification tests live in `tests/test_phase_analytics_and_theory.py`.
:::

## Quadratic, hyperelastic, elastoplastic, and contact 3D finite elements {#sec:nonlinear-fem3d}

Linear P1 tetrahedra enforce constant strain inside each element and therefore suffer shear locking on slender beams. Replacing the 4-node element with a 10-node isoparametric quadratic tetrahedron (P2, carrying four corner nodes and six deduplicated mid-edge nodes) allows linear variation of strain inside every element. Volume integrals use symmetric 4-, 5-, and 11-point tetrahedral Gauss quadrature, and Neumann tractions integrate over 6-node quadratic boundary triangles via 7-point symmetric triangle Gauss rules. On a quadratic bending patch test with exact body force and face tractions, the P2 solver reproduces the analytical quadratic displacement field to relative error 3.03 × 10⁻¹⁴ under skyline Cholesky factorization, and on an L/H = 10 slender cantilever it lowers the tip-deflection discrepancy against Timoshenko beam theory to 2.44 %.

Finite-strain compressibility enters through the total Lagrangian Neo-Hookean hyperelastic strain-energy density

Ψ(C) = ½ μ (tr C − 3) − μ ln J + ½ λ (ln J)²,   J = det F = √(det C),

where F = I + ∇_X 𝐮 is the deformation gradient and C = Fᵀ F is the right Cauchy–Green tensor. Differentiating gives the second Piola–Kirchhoff stress S = μ (I − C⁻¹) + λ (ln J) C⁻¹ and the exact fourth-order material tangent ℂ = 2 ∂S / ∂C, assembled alongside the geometric stiffness matrix inside damped Newton–Raphson load stepping. Under 15 % uniaxial stretch with free transverse contraction, the solver matches the exact analytical displacement field to relative error 1.80 × 10⁻¹⁵.

Rate-independent J2 elastoplasticity couples linear isotropic elasticity with the von Mises yield function f(σ, α) = √(3/2) ‖s‖ − (σ_y0 + H α), where s is the deviatoric stress tensor and H ≥ 0 is the isotropic hardening modulus. Each Gauss point executes the exact radial-return mapping: an elastic trial state is projected onto the updated yield surface via plastic multiplier Δγ = f_trial / (3 μ + H), and the consistent algorithmic tangent

ℂ_ep = K (𝟏 ⊗ 𝟏) + 2 μ θ 𝕀_dev − 2 μ θ̄ (𝐧 ⊗ 𝐧)

restores quadratic Newton convergence across load, unload, and reload cycles. On a uniaxial load–unload–reload cycle, peak stress, residual plastic strain, and reload plastic strain agree with the exact solution to relative error 1.46 × 10⁻¹⁴.

Unilateral frictional contact against rigid planes, spheres, analytical signed-distance functions, and BVH-accelerated triangle meshes is enforced through augmented-Lagrangian Signorini–Coulomb iterations. Normal gap g_n = (𝐱 − 𝐱_c) · 𝐧 satisfies g_n ≥ 0, p_n ≤ 0, and g_n p_n = 0, while tangential traction stays inside the Coulomb cone ‖𝐭_t‖ ≤ μ_f |p_n| with slip saturating the bound. On a sliding block with μ_f = 0.3, the summed per-node tangential traction matches μ_f F_n to relative error 1.52 × 10⁻¹⁶ with minimum gap −8.35 × 10⁻¹³ m.

::: sim
The 3D P2 quadratic, Neo-Hookean, J2 elastoplastic, and Signorini–Coulomb contact FEM solvers live in `simulation/solvers/nonlinear_fem3d.py` (`TetMeshP2`, `QuadraticElasticityFEM3D`, `NeoHookeanFEM3D`, `ElastoplasticFEM3D`, `ContactFEM3D`, `PlaneObstacle`, `SphereObstacle`, `SDFObstacle`, `TriMeshObstacle`, `emit_nonlinear_fem3d_c99`, `compile_and_run_nonlinear_fem3d_c99`). Exported ParaView XML files use cell type `VTK_QUADRATIC_TETRA = 24`. The standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG emitter reproduces the Python reference solution to relative error 6.42 × 10⁻¹⁴ with zero compiler warnings. Tests live in `tests/test_nonlinear_fem3d.py`.
:::

## Unstructured body-fitted 3D finite-volume CFD {#sec:unstructured-fvm3d}

To eliminate staircasing around curved geometries, arbitrary positive-volume tetrahedral meshes convert directly into face-based unstructured polyhedral meshes storing strict upper-triangular internal face connectivity (owner < neighbour) and contiguous boundary patches. Every cell satisfies geometric vector closure Σ_f 𝐒_f = 𝟎; on both skewed interior boxes and curved SDF-projected perforated ducts, the normalized closure residual stays at 1.30 × 10⁻¹⁴.

Each internal face area vector 𝐒_f decomposes by the over-relaxed non-orthogonal split 𝐒_f = 𝐄_f + 𝐓_f with 𝐄_f parallel to the owner-to-neighbour centroid vector 𝐝_PN and 𝐒_f · 𝐓_f = 0. Cell-centered gradients come from weighted least squares or skewness-corrected Green–Gauss reconstruction. Implicit diffusive flux combines an orthogonal matrix contribution with a deferred non-orthogonal cross-diffusion correction using BiCGSTAB; on a skewed non-orthogonal tetrahedral mesh, the linear patch test recovers the exact field to relative L₂ error 7.53 × 10⁻¹⁴.

Incompressible steady flow on collocated cell-centered grids couples velocity and pressure through the SIMPLE algorithm with Rhie–Chow face-flux interpolation to suppress checkerboard pressure oscillations. Momentum under-relaxation α_u = 0.7 and pressure under-relaxation α_p = 0.3 combine with non-orthogonal pressure-correction passes. On a curved SDF cylindrical duct containing an internal spherical obstacle, SIMPLE converges to continuity mass residual 9.59 × 10⁻¹¹ with exact zero normal flux across every wall face.

Compressible inviscid flow evolves conservative density, momentum, and total energy via the face-normal HLLC approximate Riemann solver rotated into each face's local orthonormal frame (𝐧_f, 𝐭_1, 𝐭_2). On skewed unstructured tetrahedral meshes, uniform freestream preservation holds to relative residual 1.77 × 10⁻¹⁴, and closed-box pulse evolution conserves total mass to 4.18 × 10⁻¹⁶ and total energy to 3.08 × 10⁻¹⁶.

::: sim
Unstructured body-fitted 3D FVM solvers live in `simulation/solvers/unstructured_fvm3d.py` (`UnstructuredMesh3D`, `green_gauss_gradient`, `least_squares_gradient`, `UnstructuredDiffusionFVM3D`, `UnstructuredIncompressibleFVM3D`, `UnstructuredCompressibleFVM3D`, `exact_sod_solution`, `export_openfoam_case`, `emit_unstructured_fvm3d_c99`, `compile_and_run_unstructured_fvm3d_c99`). Meshes export to ParaView `.vtu` and native OpenFOAM ASCII `polyMesh` cases. The standalone ISO C99 + OpenMP face-loop emitter matches Python HLLC residuals to relative error 1.19 × 10⁻¹⁵ with zero compiler warnings. Tests live in `tests/test_unstructured_fvm3d.py`.
:::

## Live Apple Metal GPU compute runtime and CUDA/WGSL codegen {#sec:metal-gpu}

Alongside ISO C99 and OpenMP CPU backends, compute kernels compile directly at runtime against Apple Metal via Objective-C and Metal Shading Language while remaining zero-dependency pure Python in the repository (zero stored `.c`, `.h`, `.m`, `.metal`, or `ctypes` files). Device probing reports hardware name, unified memory status, recommended working-set size, and maximum threads per threadgroup with zero compiler warnings.

Four live GPU kernels run in float32 with explicit CPU parity checks on Apple M1 Pro hardware:

1. Acoustic 3D FDTD wave propagation: explicit 7-point leapfrog pressure stencil with CFL validation. On a 24³ grid over 40 steps, maximum relative difference against the CPU reference is 1.15 × 10⁻⁶; on a 64³ grid over 60 steps, throughput reaches 3,774 Mcell·steps/s.
2. Sparse CSR SpMV and Jacobi-PCG: row-parallel matrix-vector product driving a conjugate-gradient Poisson solver. On a 10³ 3D Poisson matrix (1,000 unknowns), PCG converges to relative residual 3.05 × 10⁻⁶.
3. Incompressible 3D MAC fluid projection: lid-driven cavity velocity advection, viscosity, Jacobi pressure projection, and divergence-free correction. On a 10³ grid over 5 steps, maximum divergence reaches 8.92 × 10⁻⁷ and maximum u-velocity difference against the CPU reference is 2.48 × 10⁻⁸.
4. Physically based path tracing: Monte Carlo Cornell-box global illumination producing direct PNG output. At 160 × 120 resolution and 16 samples per pixel, mean luminance is 0.5496, peak channel value is 253, and primary ray throughput reaches 19.56 Mrays/s.

Portability emitters translate the same 3D stencil and sparse-kernel families into standalone CUDA (`__global__` kernels) and WebGPU Shading Language (`@compute @workgroup_size(...)`) source strings.

::: sim
The live Apple Metal runtime and CUDA/WGSL kernel emitters live in `simulation/language/codegen/metal_gpu_emitter.py` (`detect_metal_gpu`, `run_metal_acoustic_fdtd_3d`, `run_metal_csr_spmv_pcg`, `run_metal_fluid_mac_3d`, `run_metal_path_tracer`, `emit_cuda_kernel_3d`, `emit_wgsl_kernel_3d`). Tests live in `tests/test_metal_gpu_runtime.py` and the public benchmark runner entry lives at `B11` in `tools/bench/public_suite/run_suite.py`.
:::

## Conclusion {-}

Euler's sentence of 1768 holds for every method here: the errors of the steps join and add. The engine's methods answer it in three ways. Some make the step exact for what they hold, the exponential of a ring, the hyperbola of a constant force, the straight flight of a gas between collisions, so that the truncation is what the hold leaves out and can be bounded. Some keep a structure exactly while the errors join, the area of symplectic Euler, Verlet and the implicit midpoint rule, the speed of Boris's turn, the momentum of sequential impulses, so that the errors cannot drift where the structure forbids it. And the rest bound or estimate the joined error: Richardson's estimate from a shadow at half the step, labelled estimated; the proven bound of a linear oscillator; the bracket of the arithmetic-geometric mean. Dual numbers and the series with bounded tails supply the slopes and the functions every method needs, with no truncation of their own. The appendix grows as the tiers do.

## Problems

::: problem rk4-growth derivation
Apply one step of equation {{num:eq:rk4}} to x″ = −ω² x, written as z′ = i ω z for z = x + i v/ω, and show that the step multiplies z by R(i y) = 1 + i y − y²/2 − i y³/6 + y⁴/24, y = ω h. Derive equation {{num:eq:rk4-growth}} and find the stability limit on the imaginary axis.
::: shows
The four stages k₁ = i ω z, k₂ = i ω (1 + i y/2) z and so on, combined with the weights 1, 2, 2, 1; |R|² = (1 − y²/2 + y⁴/24)² + (y − y³/6)² = 1 − y⁶/72 + y⁸/576; |R| ≤ 1 while y² ≤ 8, so y ≤ 2√2.
:::

::: problem shadow derivation
Write one step of velocity Verlet on H = p²/(2m) + ½ k q² as a 2 × 2 matrix, show that its determinant is 1, and verify that H̃ of equation {{num:eq:shadow}} takes the same value before and after the step. Deduce the band (ω h)²/(4 − (ω h)²).
::: shows
The matrix [[1 − (ωh)²/2, h/m], [−k h (1 − (ωh)²/4), 1 − (ωh)²/2]] of determinant 1; H̃ as the quadratic form it keeps; H − H̃ = ½ k (ωh/2)² q² between 0 and H̃ (ωh)²/(4 − (ωh)²), the second where all of H̃ lies in q.
:::

::: problem boris-turn derivation
Show that the two cross products of equation {{num:eq:boris}}, with s = 2t/(1 + t²), turn v⁻ about B through the angle 2 atan(|t|) and keep its size. Expand 2 atan(Ω h/2) − Ω h to the first term.
::: shows
For v⁻ across B, v′ = v⁻ + v⁻ × t turns v⁻ by atan |t| and lengthens it by √(1 + t²); v′ × s brings it to the full angle 2 atan |t| at the original size, since tan(2 atan t) = 2t/(1 − t²); the expansion −(Ω h)³/12.
:::

::: problem richardson-margin estimate
Tier 9 declares the gap between a run and its half-step shadow times 2ᵖ/(2ᵖ − 1) + 1. For symplectic Euler on an oscillation, whose error after whole periods falls as h², by what factor does the declared error exceed the true error after whole periods? What does the margin of one gap buy at the turning points, where Tier 9 measured the leading term alone to fall short of the true error?
::: shows
With q = 2 the true error is the gap times 4/3; the declared 3 is 2.25 times it after whole periods; at the turning points the leading term alone falls short by 0.5 %, and the margin adds 50 %, which restores the bound with room (`stepping.richardson`).
:::

::: problem agm-steps estimate
Starting from a = 1 and b = cos(θ₀/2), estimate how many steps of equation {{num:eq:agm}} bring the gap below the unit roundoff for a pendulum swinging to 90°, using the squaring of the gap, a_{n+1} − b_{n+1} = (a_n − b_n)²/(2(√a_n + √b_n)²), about (a_n − b_n)²/(8M).
::: shows
The first gap 1 − cos 45° = 0.29; then 1.3 × 10⁻², 2.4 × 10⁻⁵, 8 × 10⁻¹¹ and 10⁻²¹: four steps, so the engine's twelve-step cap and its stop at 4 × 10⁻¹⁶ of the mean are met at the fourth or fifth.
:::

::: problem orders computational
In Python, import `book_figures.appb` (with `tools` on the path) and compute `miss(method, n)` for each method at n = 64 and 128. Read off each method's order, and explain why the implicit midpoint rule's miss is close to twice Verlet's.
::: shows
Ratios near 2, 4, 4, 16 and 4 for forward Euler, symplectic Euler, Verlet, Runge–Kutta and the implicit midpoint; both second-order methods err in the phase of the turn, Verlet's by about (ω h)³/24 of a radian a step and the midpoint rule's by about (ω h)³/12, twice as much, since 2 atan(ω h/2) for the midpoint rule and 2 asin(ω h/2) for Verlet straddle ω h.
:::

::: problem sine-reduction computational
With `mathematics.special.angles`, compute `sin(Quantity(7.5))` and `sin(reduced(Quantity(7.5)))`. Compare the radii, and explain from {{ref:fig:sine}} why the reduction narrows the range although it subtracts 2π with its own range.
::: shows
A radius of 1.4 × 10⁻¹³ unreduced against 7.8 × 10⁻¹⁶ reduced; the reduced angle 1.217 rad sums terms of size sinh 1.2 ≈ 1.5 in place of sinh 7.5 ≈ 900, and the radius of 2π, half a unit in the last place of π doubled, adds less than 10⁻¹⁵.
:::

::: problem pass-count conceptual
Sequential impulses keep a pair's momentum exactly at every pass, however few the passes. Explain why, and say what a solve with one pass gets wrong in a stack of three boxes that the tenth pass corrects.
::: shows
Each update applies equal and opposite impulses at one point, so every pass keeps momentum and angular momentum; one pass leaves the lower contacts' targets unmet once the upper ones have pushed, a residual closing speed that the declared error reports as unfinished and later passes reduce.
:::

## Further reading

- [@hairer2003geometric, §§1–2]: the Störmer–Verlet method, its history, and four proofs that it is symplectic.
- [@hairer2006geometric, chaps. I and IX]: symplectic Euler, the Störmer–Verlet scheme and the energy they keep, and backward error analysis.
- [@hairer1993solving, sects. II.3 and I.14]: local and global error, convergence, and the variational equation.
- [@moore2009introduction, chaps. 6 and 8]: interval methods for differential equations, and Krawczyk's operator.
- [@cox1984arithmetic, §1]: the arithmetic-geometric mean, Gauss's diary and his proofs.
- [@higham2002accuracy, chap. 4]: the error of sums, with `fsum`'s kind of correct rounding.
- The engine's own derivations are in the tier notes, `docs/notes/tier_notes/tierN.md`, at the sections each module's docstring names.

[^bruce]: Ian Bruce's English translation of the *Institutiones*, vol. 1, sect. II, chap. 7, problem 85, §§650 and 652 (www.17centurymaths.com). Corollary 3, §653, gives the cause: in each interval x and y are treated as constants, so V is taken as constant, and the more V changes over an interval the greater the error.
