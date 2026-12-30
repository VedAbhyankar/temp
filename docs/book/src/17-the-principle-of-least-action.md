# The principle of least action

In June 1696, writing in the *Acta Eruditorum*, Johann Bernoulli flung a single geometrical problem at the finest mathematicians of Europe: given two points A and B at different heights in a vertical plane, find the frictionless wire connecting them along which a heavy bead released from rest at A reaches B in the shortest possible time. Within six months five solutions arrived—from Johann himself, his older brother Jakob, Leibniz, l'Hôpital, and an anonymous sheet from London whose style Johann famously recognized at a glance as Newton's.

The curve turned out to be the inverted cycloid, the very arch Huygens had proved tautochronous forty years earlier. Yet the deeper prize was not the curve itself. Every problem solved up to the end of Part II began with Newton's second law, 𝐅 = m 𝐚, decomposed into Cartesian axes and cluttered with unknown tension, normal, and hinge forces whose sole office is to keep bodies attached to rails, rods, and hoops. Bernoulli's challenge revealed that mechanics could be posed entirely differently: not as a local push acting instant by instant, but as a global optimization problem over an entire candidate history, selecting the single physical path for which one scalar integral—the *action*—is stationary.

## The curve of quickest descent {#sec:brachistochrone}

A straight line between A = (0, 0) and B = (π, −2) is the shortest distance, yet a bead dropping straight down the ramp accelerates sluggishly at first and loses precious time. Dropping steeper initially buys higher speed early, at the price of a longer arc. Balancing those two competing demands produces the *brachistochrone* (from the Greek for "shortest time").

Johann Bernoulli solved the problem without calculus of variations by exploiting an optical analogy. Recall Fermat's principle of least time: a ray of light moving through a medium whose speed v(y) varies continuously with depth bends according to Snell's law, sin α / v(y) = const, where α is the angle the ray makes with the vertical. A frictionless bead released from rest at y = 0 obeys conservation of energy ½ m v² = m g |y|, so its speed at depth |y| is strictly v(y) = √(2 g |y|). Discretizing the vertical drop into thin horizontal strata of constant speed and demanding minimum total travel time forces the bead's tangent angle α with the vertical to obey

sin α / √(2 g |y|) = const.  {#eq:snell-bead}

Writing y = −h (with depth h ≥ 0 increasing downward) and noting that dx/dh = tan α = sin α / √(1 − sin² α), equation {{num:eq:snell-bead}} becomes a single first-order differential equation whose solution is the inverted cycloid parameterized by angle θ:

x(θ) = a (θ − sin θ),   y(θ) = −a (1 − cos θ).  {#eq:cycloid-param}

For the endpoints (0, 0) and (π, −2), we have a = 1 m and θ running from 0 to π, giving the exact minimum descent time t_min = π √(a/g) = 1.003 s.

::: figure brachistochrone
{{svg:ch17.brachistochrone_curves}}
Four frictionless paths connecting (0, 0) to (π, −2) under uniform gravity (g = 9.81 m/s²). The inverted cycloid (exact descent 1.003 s) beats the circular arc (1.031 s), the parabola (1.093 s), and the straight ramp (1.132 s) by trading extra arc length for steeper early acceleration.
:::

Bernoulli's optical trick worked because the bead's speed depended only on height y. Jakob Bernoulli—sharper in seeing what lay beneath—replaced his brother's strata by comparing the true curve against a neighbouring curve bent over an infinitesimal interval. That comparison, generalized fifty years later by Euler and Lagrange, became the calculus of variations.

::: proof Exact variational derivation of the brachistochrone
Write the vertical depth downward as y ≥ 0 with the bead starting from rest at (0, 0), so its speed is v = √(2 g y) and the arc-length element is ds = √(1 + y'²) dx (where y' = dy/dx). The total descent time is the functional

T[y] = ∫_0^{x_B} [√(1 + y'²) / √(2 g y)] dx ≡ ∫_0^{x_B} f(y, y') dx.

Let y(x) be the minimizing curve, and perturb it to ȳ(x) = y(x) + ε η(x) for any smooth test function η(x) satisfying η(0) = η(x_B) = 0. Requiring dT[y + ε η]/dε = 0 at ε = 0 and integrating the η' term by parts yields

∫_0^{x_B} [∂f/∂y − d/dx (∂f/∂y')] η(x) dx = 0.

Because η(x) is arbitrary inside (0, x_B), the bracket must vanish identically—the Euler–Lagrange equation. Here f(y, y') does not depend explicitly on x, so multiply the Euler–Lagrange equation by y' and verify the Beltrami identity:

d/dx [f − y' ∂f/∂y'] = (∂f/∂y) y' + (∂f/∂y') y'' − y'' ∂f/∂y' − y' d/dx (∂f/∂y') = y' [∂f/∂y − d/dx (∂f/∂y')] = 0.

Therefore f − y' ∂f/∂y' = C (a constant along the curve). Computing ∂f/∂y' = y' / √(2 g y (1 + y'²)) gives

[√(1 + y'²) − y'² / √(1 + y'²)] / √(2 g y) = 1 / √(2 g y (1 + y'²)) = C.

Squaring and setting 2 a = 1 / (2 g C²) produces the separable equation

y (1 + y'²) = 2 a   ⟹   dx = √(y / (2 a − y)) dy.

Substitute y = a (1 − cos θ), so dy = a sin θ dθ and 2 a − y = a (1 + cos θ). Using (1 − cos θ)/(1 + cos θ) = sin²(θ/2) / cos²(θ/2) = tan²(θ/2) and sin θ = 2 sin(θ/2) cos(θ/2):

dx = a tan(θ/2) · 2 sin(θ/2) cos(θ/2) dθ = 2 a sin²(θ/2) dθ = a (1 − cos θ) dθ.

Integrating from θ = 0 gives x(θ) = a (θ − sin θ) and y(θ) = a (1 − cos θ) (measuring depth y downward), confirming the inverted cycloid exactly.
:::

## Generalized coordinates and Euler–Lagrange equations {#sec:euler-lagrange}

Now step from a single sliding bead to an arbitrary mechanical system of N particles subject to holonomic constraints—beads wired to spinning hoops, rigid bars linked at pin joints, planets moving in spherical coordinates. Suppose the constraints reduce the 3 N Cartesian coordinates 𝐫_a (a = 1, …, N) to n independent *generalized coordinates* q = (q₁, …, q_n), so that every particle position is a smooth function 𝐫_a = 𝐫_a(q₁, …, q_n, t).

Newton's equation for each particle reads m_a 𝐫̈_a = 𝐅_a^{ext} + 𝐑_a, where 𝐑_a is the unknown constraint force exerted by wires, hinges, or tables. Ideal constraints do no virtual work under any instantaneous displacement δ𝐫_a tangent to the constraint surface at fixed time t:

∑_{a=1}^N 𝐑_a · δ𝐫_a = 0.  {#eq:virtual-work}

Multiplying Newton's law by δ𝐫_a and summing over all particles kills every unknown constraint force in a single stroke—d'Alembert's principle (1743):

∑_{a=1}^N (m_a 𝐫̈_a − 𝐅_a^{ext}) · δ𝐫_a = 0.  {#eq:dalembert}

When the applied forces derive from a scalar potential energy U(q, t), defining the kinetic energy T(q, q̇, t) = ½ ∑_a m_a |𝐫̇_a|² and the *Lagrangian*

L(q, q̇, t) = T(q, q̇, t) − U(q, t),  {#eq:lagrangian}

turns d'Alembert's equation into Hamilton's stationary-action principle (1834): among all smooth paths q(t) sharing the fixed endpoints q(t₁) = q₁ and q(t₂) = q₂, the physical motion renders the *action* functional

S[q] = ∫_{t₁}^{t₂} L(q(t), q̇(t), t) dt  {#eq:action}

stationary (δS = 0).

::: proof Equivalence of δS = 0, Euler–Lagrange equations, and d'Alembert's principle
Consider a smooth one-parameter family of paths q(t; ε) = q(t) + ε η(t) with η(t₁) = η(t₂) = 0. Differentiate S[q + ε η] with respect to ε at ε = 0:

δS = d/dε S[q + ε η]|_{ε=0} = ∫_{t₁}^{t₂} ∑_{i=1}^n [(∂L/∂q_i) η_i + (∂L/∂q̇_i) η̇_i] dt.

Integrate the second term by parts using η̇_i = dη_i/dt:

∫_{t₁}^{t₂} (∂L/∂q̇_i) η̇_i dt = [(∂L/∂q̇_i) η_i]_{t₁}^{t₂} − ∫_{t₁}^{t₂} d/dt (∂L/∂q̇_i) η_i dt.

The boundary term vanishes because η_i(t₁) = η_i(t₂) = 0. Collecting terms yields

δS = ∫_{t₁}^{t₂} ∑_{i=1}^n [∂L/∂q_i − d/dt (∂L/∂q̇_i)] η_i(t) dt = 0.

By the fundamental lemma of the calculus of variations, since η_i(t) is arbitrary on (t₁, t₂), every coordinate satisfies the Euler–Lagrange equation

d/dt (∂L/∂q̇_i) − ∂L/∂q_i = 0   (i = 1, …, n).  {#eq:euler-lagrange}

To verify exact equivalence with d'Alembert's principle {{num:eq:dalembert}}, compute 𝐫̇_a = ∑_i (∂𝐫_a/∂q_i) q̇_i + ∂𝐫_a/∂t. Two direct derivative identities hold for every a and i:
1. ∂𝐫̇_a/∂q̇_i = ∂𝐫_a/∂q_i (the "cancellation of dots");
2. d/dt (∂𝐫_a/∂q_i) = ∑_j (∂²𝐫_a/(∂q_i ∂q_j)) q̇_j + ∂²𝐫_a/(∂q_i ∂t) = ∂𝐫̇_a/∂q_i.

Using both identities, differentiate T = ½ ∑_a m_a 𝐫̇_a · 𝐫̇_a:

d/dt (∂T/∂q̇_i) − ∂T/∂q_i = ∑_a m_a [d/dt (𝐫̇_a · ∂𝐫_a/∂q_i) − 𝐫̇_a · ∂𝐫̇_a/∂q_i] = ∑_a m_a 𝐫̈_a · ∂𝐫_a/∂q_i.

Since δ𝐫_a = ∑_i (∂𝐫_a/∂q_i) δq_i and −∂U/∂q_i = ∑_a 𝐅_a^{ext} · ∂𝐫_a/∂q_i, equation {{num:eq:euler-lagrange}} states identically that every generalized component of {{num:eq:dalembert}} vanishes.
:::

Notice the astonishing economy of {{num:eq:euler-lagrange}}: it is strictly invariant under *any* smooth invertible change of coordinates q ↦ Q(q, t), and unchanged when a total time derivative dF(q, t)/dt is added to the Lagrangian.

::: proof Fundamental lemma (du Bois–Reymond), coordinate covariance, and gauge freedom
1. *Fundamental lemma of the calculus of variations.* Suppose g : [t₁, t₂] → ℝ is continuous and ∫_{t₁}^{t₂} g(t) η(t) dt = 0 for every smooth function η vanishing at t₁ and t₂. Suppose for contradiction that g(t_0) > 0 at some interior point t_0 ∈ (t₁, t₂). By continuity, there exists δ > 0 such that g(t) ≥ g(t_0)/2 for all t ∈ [t_0 − δ, t_0 + δ] ⊂ (t₁, t₂). Choose the smooth non-negative bump function η(t) = [(t − (t_0 − δ))((t_0 + δ) − t)]³ on [t_0 − δ, t_0 + δ] and η(t) = 0 elsewhere (which is C² and vanishes at both endpoints). Then ∫_{t₁}^{t₂} g(t) η(t) dt ≥ (g(t_0)/2) ∫_{t_0 − δ}^{t_0 + δ} η(t) dt > 0, contradicting the hypothesis. An identical argument rules out g(t_0) < 0, proving g(t) ≡ 0 on [t₁, t₂].

2. *Coordinate covariance.* Under a smooth invertible change of generalized coordinates q_i = q_i(Q₁, …, Q_n, t), define L'(Q, Q̇, t) = L(q(Q, t), q̇(Q, Q̇, t), t). Because q̇_i = ∑_a (∂q_i/∂Q_a) Q̇_a + ∂q_i/∂t satisfies ∂q̇_i/∂Q̇_a = ∂q_i/∂Q_a and d/dt (∂q_i/∂Q_a) = ∂q̇_i/∂Q_a, differentiating L' directly yields

d/dt (∂L'/∂Q̇_a) − ∂L'/∂Q_a = ∑_{i=1}^n (∂q_i/∂Q_a) [d/dt (∂L/∂q̇_i) − ∂L/∂q_i].

Because the Jacobian matrix J_{ia} = ∂q_i/∂Q_a is invertible everywhere, the Euler–Lagrange equations hold in the Q coordinates if and only if they hold in the q coordinates—the variational operator transforms covariantly as a 1-form on configuration space.

3. *Gauge freedom.* Replacing L(q, q̇, t) by L̃(q, q̇, t) = L(q, q̇, t) + dF(q, t)/dt adds the endpoint constant F(q(t₂), t₂) − F(q(t₁), t₁) to the action S[q]. Since variations hold q(t₁) and q(t₂) fixed, δ(F(q₂, t₂) − F(q₁, t₁)) = 0 identically; equivalently, direct substitution of dF/dt = ∑_i (∂F/∂q_i) q̇_i + ∂F/∂t into the Euler–Lagrange operator gives d/dt (∂F/∂q_i) − ∂(dF/dt)/∂q_i = 0 by equality of mixed partial derivatives.
:::

Whether you parameterize a plane in Cartesian (x, y), polar (r, φ), or parabolic coordinates, you compute one scalar kinetic energy T, subtract one scalar potential energy U, and differentiate. Constraint forces never appear.

::: example turning-hoop Bead on a rotating vertical hoop and the pitchfork bifurcation
A bead of mass m slides frictionlessly along a circular wire hoop of radius R rotating about its vertical diameter at constant angular speed ω. Parameterize the bead's position from the lowest point by polar angle θ ∈ [−π, π]. The bead's speed squared combines meridional motion (R θ̇)² and azimuthal rotation (R sin θ · ω)², while its height is R (1 − cos θ). Therefore the Lagrangian is simply

L(θ, θ̇) = ½ m R² (θ̇² + ω² sin² θ) − m g R (1 − cos θ).

Evaluating ∂L/∂θ̇ = m R² θ̇ and ∂L/∂θ = m R² ω² sin θ cos θ − m g R sin θ yields the exact equation of motion immediately—with zero free-body diagram and zero normal-force algebra:

θ̈ = sin θ (ω² cos θ − g/R).

Check equilibrium points (θ̈ = 0): the bottom θ = 0 is always an equilibrium. Linearizing for small θ gives θ̈ ≈ (ω² − g/R) θ. Below the critical spin rate ω_c = √(g/R), the bracket is negative and θ = 0 is a stable harmonic minimum. Above ω_c, θ = 0 turns unstable and two new symmetric stable equilibria emerge at cos θ_* = g / (ω² R)—a classic supercritical pitchfork bifurcation read directly from the effective potential U_eff(θ) = m g R (1 − cos θ) − ½ m R² ω² sin² θ.
:::

::: example double-pendulum-lagrange Lagrangian of the planar double pendulum
Two masses m₁ and m₂ hang from massless rigid rods of lengths ℓ₁ and ℓ₂ pivoted at the origin, with angles θ₁ and θ₂ measured from the downward vertical. Without touching a single tension vector T₁ or T₂, write Cartesian positions x₁ = ℓ₁ sin θ₁, y₁ = −ℓ₁ cos θ₁, x₂ = x₁ + ℓ₂ sin θ₂, y₂ = y₁ − ℓ₂ cos θ₂. Differentiating and squaring gives

L = ½ (m₁ + m₂) ℓ₁² θ̇₁² + ½ m₂ ℓ₂² θ̇₂² + m₂ ℓ₁ ℓ₂ θ̇₁ θ̇₂ cos(θ₁ − θ₂) + (m₁ + m₂) g ℓ₁ cos θ₁ + m₂ g ℓ₂ cos θ₂.

Writing down {{num:eq:euler-lagrange}} yields two coupled nonlinear second-order ODEs whose mass matrix M(θ₁ − θ₂) is symmetric positive-definite everywhere. Despite possessing only two degrees of freedom and exact energy conservation, large-amplitude swings exhibit sensitive dependence on initial conditions—deterministic chaos emerging from a strictly smooth analytical Lagrangian.
:::

## Symmetry and Noether's theorem {#sec:noether}

Parts I and II collected conservation laws one by one: momentum from Newton's third law, angular momentum from central forces, mechanical energy from work along a path. In 1918, Emmy Noether—called in by Hilbert and Klein to diagnose energy conservation in general relativity—proved that every conservation law of mechanics and field theory springs from a single source: a continuous symmetry of the action.

Observe the simplest case immediately inside {{num:eq:euler-lagrange}}. If a coordinate q_k does not appear explicitly in L (a *cyclic* or *ignorable* coordinate, ∂L/∂q_k = 0), then

d/dt (∂L/∂q̇_k) = 0   ⟹   p_k ≡ ∂L/∂q̇_k = const.

For a free particle in polar coordinates, L = ½ m (ṙ² + r² φ̇²) − U(r) does not depend on φ, so p_φ = m r² φ̇ (angular momentum) is conserved immediately. Noether's theorem removes the restriction that the symmetry coincide with a coordinate axis.

::: proof Noether's theorem for continuous variational symmetries
Suppose a smooth one-parameter family of infinitesimal transformations q_i(t) ↦ q_i(t) + ε δq_i(t) leaves the Lagrangian invariant up to a total time derivative of some scalar function F(q, t):

δL = L(q + ε δq, q̇ + ε δq̇, t) − L(q, q̇, t) = ε dF/dt + O(ε²).

(Notice that adding dF/dt changes the action S only by the constant endpoint difference F(t₂) − F(t₁), leaving the Euler–Lagrange equations untouched.) On the other hand, expanding δL to first order in ε by the chain rule and integrating the q̇_i term by parts using the product rule gives

δL = ε ∑_{i=1}^n [(∂L/∂q_i) δq_i + (∂L/∂q̇_i) d(δq_i)/dt]
   = ε ∑_{i=1}^n [∂L/∂q_i − d/dt (∂L/∂q̇_i)] δq_i + ε d/dt (∑_{i=1}^n (∂L/∂q̇_i) δq_i).

Along any true physical trajectory solving the Euler–Lagrange equations {{num:eq:euler-lagrange}}, the first sum vanishes identically. Equating the two expressions for δL and dividing by ε yields an exact conservation law:

dQ/dt = 0,   Q = ∑_{i=1}^n (∂L/∂q̇_i) δq_i − F.  {#eq:noether-charge}
:::

Three continuous symmetries of empty Euclidean space and Newtonian time, together with uniform inertial boosts, generate all ten classical integrals of motion of the Galilean group for an isolated system of interacting particles (U depending only on pairwise separations |𝐫_a − 𝐫_b|):
- Spatial translation 𝐫_a ↦ 𝐫_a + ε 𝐧 (δ𝐫_a = 𝐧, F = 0): Q = 𝐧 · ∑_a m_a 𝐫̇_a = 𝐧 · 𝐏, conservation of total linear momentum (3 integrals).
- Spatial rotation 𝐫_a ↦ 𝐫_a + ε (𝐧 × 𝐫_a) (δ𝐫_a = 𝐧 × 𝐫_a, F = 0): Q = ∑_a m_a 𝐫̇_a · (𝐧 × 𝐫_a) = 𝐧 · ∑_a (𝐫_a × m_a 𝐫̇_a) = 𝐧 · 𝐋, conservation of total angular momentum (3 integrals).
- Time translation t ↦ t + ε (equivalent to shifting the path q(t) ↦ q(t + ε) so δq_i = q̇_i and δL = ε dL/dt, meaning F = L when ∂L/∂t = 0):

Q = ∑_{i=1}^n (∂L/∂q̇_i) q̇_i − L ≡ H = const,  {#eq:energy-noether}

conservation of total energy (1 integral).
- Galilean boost 𝐫_a ↦ 𝐫_a + ε t 𝐧 (δ𝐫_a = t 𝐧, δ𝐫̇_a = 𝐧). Here the potential energy U(|𝐫_a − 𝐫_b|) is strictly invariant, while the kinetic energy shifts by δT = ε ∑_a m_a 𝐫̇_a · 𝐧 = ε d/dt (∑_a m_a 𝐫_a · 𝐧), a non-zero total time derivative with F = ∑_a m_a 𝐫_a · 𝐧 = M 𝐑_cm · 𝐧. Substituting into {{num:eq:noether-charge}} gives

Q = t (𝐏 · 𝐧) − M (𝐑_cm · 𝐧) = const   ⟹   𝐑_cm(t) = 𝐑_cm(0) + (𝐏 / M) t,

proving that uniform centre-of-mass motion is itself a Noether conservation law—and showing why the boundary term F in {{num:eq:noether-charge}} is indispensable rather than decorative.

## Hamilton's equations and phase space {#sec:hamilton}

The quantity H emerging in {{num:eq:energy-noether}} suggests trading velocities q̇_i for the canonical momenta p_i = ∂L/∂q̇_i via a Legendre transformation. Provided the Hessian matrix ∂²L/(∂q̇_i ∂q̇_j) is invertible, we solve p_i = ∂L/∂q̇_i for q̇_i(q, p, t) and define the *Hamiltonian*

H(q, p, t) = ∑_{i=1}^n p_i q̇_i − L(q, q̇, t).  {#eq:hamiltonian}

Taking the total differential of {{num:eq:hamiltonian}} and cancelling the q̇_i terms identically using p_i = ∂L/∂q̇_i gives

dH = ∑_i q̇_i dp_i + ∑_i (p_i − ∂L/∂q̇_i) dq̇_i − ∑_i (∂L/∂q_i) dq_i − (∂L/∂t) dt
   = ∑_i [q̇_i dp_i − ṗ_i dq_i] − (∂L/∂t) dt,

where the last equality substitutes the Euler–Lagrange equation ∂L/∂q_i = d/dt (∂L/∂q̇_i) = ṗ_i. Reading off partial derivatives yields *Hamilton's canonical equations*—2 n first-order equations replacing n second-order equations:

q̇_i = +∂H/∂p_i,   ṗ_i = −∂H/∂q_i   (i = 1, …, n),  {#eq:hamilton}

plus dH/dt = ∂H/∂t = −∂L/∂t, verifying immediately that H is conserved whenever H does not depend explicitly on time.

Equations {{num:eq:hamilton}} transform mechanics into geometry on the 2 n-dimensional *phase space* spanned by z = (q₁, …, q_n, p₁, …, p_n). Write the canonical symplectic matrix J = ((0, I_n), (−I_n, 0)); then {{num:eq:hamilton}} condenses to ż = J ∇_z H. For any two smooth observables f(q, p, t) and g(q, p, t), their *Poisson bracket* is

{f, g} = ∑_{i=1}^n [(∂f/∂q_i)(∂g/∂p_i) − (∂f/∂p_i)(∂g/∂q_i)],  {#eq:poisson}

so that the time evolution of any observable obeys df/dt = {f, H} + ∂f/∂t. Notice that {f, H} = 0 means f is conserved—and because the Poisson bracket is antisymmetric, {H, H} = 0 automatically. More profoundly, Hamilton's equations forbid trajectories from compressing or expanding volume in phase space.

::: proof Liouville's theorem on phase-space volume conservation
View the Hamiltonian vector field V(z) = (q̇, ṗ) = (∂H/∂p, −∂H/∂q) as the velocity field of an incompressible fluid flowing through 2 n-dimensional phase space. Its divergence is

∇_z · V = ∑_{i=1}^n [∂q̇_i/∂q_i + ∂ṗ_i/∂p_i] = ∑_{i=1}^n [∂²H/(∂q_i ∂p_i) − ∂²H/(∂p_i ∂q_i)] = 0,

provided H is twice continuously differentiable (Schwarz's equality of mixed partials). Therefore, for any bounded measurable region Ω(t) carried along by Hamilton's flow,

d/dt Vol(Ω(t)) = ∫_{Ω(t)} (∇_z · V) d^{2n}z = 0.

In one degree of freedom (n = 1), volume is ordinary plane area: a square patch of initial conditions may stretch, shear, and fold into a long curving ribbon around a pendulum separatrix, yet its exact area never changes by a hair. (More generally, Hamiltonian flow preserves the entire symplectic 2-form ω = ∑_i dq_i ∧ dp_i, from which volume preservation follows by taking the n-th exterior power ω^n.)
:::

::: figure liouville-area
{{svg:ch17.liouville_phase_area}}
A square patch of initial states in the nonlinear pendulum phase plane (θ, p_θ) evolved under a symplectic Verlet step at t = 0, 1.2 s, and 2.6 s. The patch stretches dramatically along the flow yet preserves its enclosed area identically.
:::

## Canonical transformations and the Hamilton–Jacobi equation {#sec:hamilton-jacobi}

Because the Poisson bracket {{num:eq:poisson}} is bilinear, antisymmetric ({f, g} = −{g, f}), obeys the Leibniz product rule ({f g, h} = f {g, h} + {f, h} g), and satisfies the *Jacobi identity*

{ {f, g}, h } + { {g, h}, f } + { {h, f}, g } = 0,  {#eq:jacobi}

it endows the observables on phase space with the structure of a Lie algebra. One immediate reward is Poisson's theorem: if f and g are both conserved ({f, H} = {g, H} = 0), then { {f, g}, H } = −{ {g, H}, f } − { {H, f}, g } = 0, so their bracket {f, g} is automatically another conserved quantity.

A coordinate transformation (q, p) ↦ (Q, P) on phase space is *canonical* (symplectic) if it preserves the fundamental brackets {Q_i, Q_j} = 0, {P_i, P_j} = 0, and {Q_i, P_j} = δ_{ij}, equivalently preserving the symplectic 2-form ∑_i dP_i ∧ dQ_i = ∑_i dp_i ∧ dq_i. Whenever a canonical transformation maps the Hamiltonian to a new Hamiltonian K(Q, P, t) ≡ 0 identically, Hamilton's equations reduce to Q̇_i = 0 and Ṗ_i = 0, solving the entire dynamical system in a single stroke.

To find the generating function S(q, P, t) that effects this transformation, evaluate Hamilton's principal function S(q, t) = ∫_{t_0}^t L(q(τ), q̇(τ), τ) dτ along a *true* classical trajectory while allowing the upper endpoint (q, t) to vary.

::: proof Exact derivation of the Hamilton–Jacobi equation
Perturb a classical trajectory q(τ) ↦ q(τ) + δq(τ) holding the initial point fixed (δq(t_0) = 0) while shifting the final position by δq_i at fixed t. Integrating by parts as in the proof of {{num:eq:euler-lagrange}} keeps only the upper boundary term because the Euler–Lagrange bracket vanishes along the classical path:

δS = ∑_{i=1}^n (∂L/∂q̇_i)|_t δq_i = ∑_{i=1}^n p_i δq_i   ⟹   ∂S/∂q_i = p_i.  {#eq:hj-momentum}

Next, take the total time derivative of S(q(t), t) along the true path. On one hand, by the fundamental theorem of calculus, dS/dt = L(q, q̇, t). On the other hand, by the chain rule,

dS/dt = ∂S/∂t + ∑_{i=1}^n (∂S/∂q_i) q̇_i = ∂S/∂t + ∑_{i=1}^n p_i q̇_i.

Equating the two expressions and recalling H = ∑_i p_i q̇_i − L yields

∂S/∂t = L − ∑_{i=1}^n p_i q̇_i = −H(q, p, t).

Substituting p_i = ∂S/∂q_i from {{num:eq:hj-momentum}} produces the first-order nonlinear partial differential equation known as the *Hamilton–Jacobi equation*:

∂S/∂t + H(q₁, …, q_n, ∂S/∂q₁, …, ∂S/∂q_n, t) = 0.  {#eq:hamilton-jacobi}
:::

When H is independent of time (conserved energy E), separating S(q, t) = W(q) − E t reduces {{num:eq:hamilton-jacobi}} to the time-independent equation H(q, ∇W) = E. For a single particle of mass m in a static potential U(𝐫), this reads

|∇W(𝐫)|² = 2 m [E − U(𝐫)].  {#eq:hj-eikonal}

Compare {{num:eq:hj-eikonal}} side by side with the eikonal equation of geometric optics |∇Ψ|² = n(𝐫)² developed in Chapter 21: particle trajectories with momentum 𝐩 = ∇W cut perpendicularly across the surfaces of constant action W(𝐫) = const exactly as light rays cut perpendicularly across surfaces of constant optical phase Ψ(𝐫) = const, with effective refractive index n_eff(𝐫) ∝ √(2 m (E − U(𝐫)))! Hamilton noticed this optical–mechanical duality in 1834; ninety-two years later, Erwin Schrödinger asked what wave equation has {{num:eq:hj-eikonal}} as its short-wavelength limit, and wrote down wave mechanics (Chapter 33).

::: figure hamilton-jacobi
{{svg:ch17.hamilton_jacobi_action}}
Hamilton's principal function S(t) = ∫ L dt, reduced action W(t) = ∫ p dq, and linear energy phase E t = 0.5 t for a unit harmonic oscillator (m = 1 kg, ω = 1 rad/s, E = 0.5 J). Because S = W − E t, the secular drift E t matches the linear slope of the reduced action while S(t) oscillates with period π between kinetic and potential halves of each cycle.
:::

## Action, phase, and the long run {#sec:action-close}

::: sim
The variational compiler in `simulation/language/` derives the Euler–Lagrange equations automatically by symbolic and dual-number differentiation straight from `potential` and `kinetic` definitions—handling arbitrary generalized coordinates, constraints, and multi-body couplings with zero hand-derived ODEs. Representative worlds include `worlds/book/BRACHISTOCHRONE.scene`, `worlds/general/TURNING_HOOP.scene` (verifying the pitchfork threshold ω_c = √(g/R)), and `worlds/general/DOUBLE_PENDULUM.scene`.
:::

Mechanics has now been rewritten from a single scalar function. Constraints vanish into coordinates; conservation laws become continuous symmetries; trajectories become an incompressible symplectic flow in phase space. That reformulation will return again and again—when Maxwell's equations emerge from a field Lagrangian density, when general relativity bends spacetime by extremizing the Einstein–Hilbert action, and when quantum mechanics turns the action integral itself into a complex wave phase.

Yet before moving on to fields, Hamilton's theorem hands an urgent practical warning to every numerical calculation. If a real physical flow keeps symplectic area strictly invariant over millions of oscillations, an ordinary explicit stepping rule like Euler's or RK4 quietly violates that invariant at every step, causing computed orbits to spiral slowly outward or inward even when local step errors look tiny. Interlude D turns immediately to the geometry of numerical integration and asks which discrete steps keep a nearby Hamiltonian alive forever.

## Problems

::: problem brach-time derivation
Verify explicitly that for a bead sliding from rest along the inverted cycloid {{num:eq:cycloid-param}} with θ running from 0 to π, the exact descent time is t = π √(a/g), independent of whether the bead starts at θ = 0 or at any intermediate point θ₀ ∈ (0, π) (Huygens's tautochrone property).
::: shows
Along the cycloid, ds = 2 a sin(θ/2) dθ and v = √(2 g a (1 − cos θ)) = 2 √(g a) sin(θ/2). The factor sin(θ/2) cancels identically, yielding dt = √(a/g) dθ and t = π √(a/g). Starting from θ₀ gives v = 2 √(g a) √(sin²(θ/2) − sin²(θ₀/2)), substituting cos(θ/2) = cos(θ₀/2) sin ψ again integrates to (π/2) √(a/g) independent of θ₀.
:::

::: problem kepler-lrl-poisson derivation
For the planar Kepler Hamiltonian H = (p_r² + p_φ²/r²)/(2 m) − k/r, show using the Poisson bracket {{num:eq:poisson}} that {p_φ, H} = 0 and verify explicitly that the Laplace–Runge–Lenz vector component A_x = (p_y L_z)/(m k) − x/r satisfies {A_x, H} = 0.
::: shows
Expanding ∂A_x/∂t = {A_x, H} using {x, H} = p_x/m, {p_y, H} = −k y/r³, and {L_z, H} = 0 gives (−k y L_z)/(m² k r³) − (p_x r² − x (x p_x + y p_y))/(m r³). Noting p_x r² − x (x p_x + y p_y) = y (y p_x − x p_y) = −y L_z cancels both terms identically.
:::

::: problem double-pend-freq estimate
Linearize the double-pendulum Lagrangian of Example {{ref:ex:double-pendulum-lagrange}} for equal masses m₁ = m₂ = m and equal lengths ℓ₁ = ℓ₂ = ℓ in the small-angle limit |θ₁|, |θ₂| ≪ 1, and find the two exact normal-mode angular frequencies ω_±.
::: shows
The linearized kinetic matrix is m ℓ² [[2, 1], [1, 1]] and potential matrix is m g ℓ [[2, 0], [0, 1]]. Setting det(K − ω² M) = 0 gives (2 − 2 λ)(1 − λ) − λ² = λ² − 4 λ + 2 = 0 with λ = ω² ℓ/g, hence ω_± = √((2 ± √2) g/ℓ).
:::

::: problem hoop-bifurcation computational
Compute the stable equilibrium angle θ_* and small-oscillation frequency of a bead on a vertical hoop of radius R = 0.5 m spinning at ω = 1.5 ω_c, and check against `worlds/general/TURNING_HOOP.scene`.
::: shows
At R = 0.5 m and g = 9.81 m/s², ω_c = √(19.62) = 4.429 rad/s. At ω = 1.5 ω_c = 6.644 rad/s, cos θ_* = 1/1.5² = 4/9, giving θ_* = 63.61°. Differentiating U_eff''(θ_*) = m R² ω² sin² θ_* gives small-oscillation frequency Ω = ω sin θ_* = 5.952 rad/s.
:::

## Notes and references

- J. Bernoulli, "Problema novum ad cujus solutionem Mathematici invitantur", *Acta Eruditorum* (June 1696), 269.
- J.-L. Lagrange, *Mécanique analytique* (Paris, 1788).
- W. R. Hamilton, "On a General Method in Dynamics", *Phil. Trans. R. Soc.* 124 (1834), 247–308.
- E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen* (1918), 235–257.
- V. I. Arnold, *Mathematical Methods of Classical Mechanics*, 2nd ed. (Springer, 1989).
