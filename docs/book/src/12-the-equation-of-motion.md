# The equation of motion

Newton's second law in the *Principia* is not a differential equation. It is a geometric statement of proportion between an impressed impulse and the resulting change of momentum: "Mutationem motus proportionalem esse vi motrici impressae, & fieri secundum lineam rectam qua vis illa imprimitur."[@newton1726principia, Axioms, Law II] When a force acts continuously—gravity pulling a planet, a fluid resisting a projectile—Newton approximates it in Book I, Proposition 1 as a sequence of discrete blows at equal infinitesimal intervals, constructs a polygonal trajectory, and passes to the limit of ratios on a diagram tailored to that individual force law.[@newton1726principia, Book I, Prop. 1] Every new force requires a new geometric construction.

Turning mechanics from a gallery of geometric problems into a general theory of dynamical systems required two conceptual shifts, both carried out by Leonhard Euler{{index:Euler, Leonhard}}: writing the law of motion as an ordinary differential equation in the *Mechanica* (1736), and resolving that equation along a fixed Cartesian frame independent of the trajectory in his 1750 Berlin memoir. Once the law stands as a first-order vector field on phase space, the deepest questions of classical mechanics become theorems of analysis rather than acts of faith: does an initial state determine a unique future? How rapidly can nearby trajectories diverge? Does the motion survive for all time, or can a smooth force drive a body to infinity in finite time? What geometric quantities survive under the flow, and what happens when a force law resists closed-form quadrature and forces numerical discretization?

This chapter develops that machinery from first principles—from Euler's intrinsic equations and fixed inertial bases, through the Banach contraction proof of Picard–Lindelöf uniqueness, Grönwall stability, finite-time blow-up, Norton's breakdown of Lipschitz determinism, and Liouville's divergence theorem, down to the hodograph reduction of quadratic aerodynamic drag and the global convergence theorem for Euler's polygonal scheme.

## Intrinsic geometry and Euler's *Mechanica* {#sec:mechanica}

Euler's *Mechanica sive motus scientia analytice exposita* (1736) systematically translates Newton's geometric dynamics into differential analysis.[@euler1736mechanica] For a point mass moving along a straight line under a tangential force, Propositions 19 and 20 express the speed increment in terms of the force, the mass, and the time or arc-length element.[@euler1736mechanica, §§150–157]

::: forms Mechanica, Book I, Proposition 20, Corollaries 1 and 3
"dc = npdt/A" … "cdc = npds/A", with c the speed of the point, p the force pulling along its motion, A its quantity of matter, dt the element of the time, ds the element of the path, and n "the same number" in all cases, depending "neither on the size of the force, on the element of the time, or on the quantity of matter".[@euler1736mechanica, §§155, 157]
::: modern
dv/dt = F/m,   v dv = (F/m) ds,

with v = ds/dt the speed, F the tangential force, and m the inertial mass. The dimensional constant n reduces to unity in any coherent system where unit force imparts unit acceleration to unit mass.
:::

Writing v = ds/dt turns the first corollary into a second-order *ordinary differential equation*{{index:differential equation!ordinary}},

dv/dt = F/m,  {#eq:mechanica}

d²s/dt² = F/m.  {#eq:second-order}

In the special case of constant acceleration F/m = g from initial state (s₀, v₀), two elementary quadratures recover

s(t) = s₀ + v₀ t + ½ g t²,  {#eq:uniform-fall}

and eliminating t via v dv = g ds yields the energy relation from rest,

v = √(2 g s).  {#eq:speed-height}

Euler adopted equation {{num:eq:speed-height}} as his convention for speed throughout the *Mechanica* and the 1750 memoir, measuring every speed by the free-fall height h = v²/(2g) that would produce it.[@dias2017euler, on the Mechanica, §§196–201]

The genuine difficulty begins in three dimensions, where a force acts obliquely to the trajectory. Consider a regular C³ space curve 𝐫(s) parametrized by arclength s, so that the unit tangent 𝐭 = d𝐫/ds satisfies 𝐭·𝐭 = 1. Differentiating gives 𝐭·(d𝐭/ds) = 0; wherever the curvature κ(s) = |d𝐭/ds| does not vanish, define the principal unit normal 𝐧 = κ⁻¹ d𝐭/ds (with radius of curvature ρ = κ⁻¹) and the binormal 𝐛 = 𝐭 × 𝐧. The moving orthonormal triad E(s) = (𝐭, 𝐧, 𝐛) belongs to SO(3) at every point, so its derivative satisfies Eᵀ (dE/ds) + (dEᵀ/ds) E = 0. Skew-symmetry immediately forces the Frenet–Serret equations:

d𝐭/ds = κ 𝐧,   d𝐧/ds = −κ 𝐭 + τ 𝐛,   d𝐛/ds = −τ 𝐧,

where τ = −(d𝐛/ds)·𝐧 is the torsion measuring the rate at which the osculating plane rotates about 𝐭.

Transforming from arclength to time via ds/dt = v gives the velocity 𝐯 = v 𝐭 and, by the product rule, the acceleration in the moving intrinsic basis:

𝐚 = d𝐯/dt = (dv/dt) 𝐭 + (v²/ρ) 𝐧.  {#eq:tangent-normal}

::: proof Decomposition of acceleration along the Frenet–Serret triad
Since 𝐯 = v 𝐭 and dt/ds = v⁻¹, differentiating along the curve yields

𝐚 = d(v 𝐭)/dt = (dv/dt) 𝐭 + v (d𝐭/ds)(ds/dt) = (dv/dt) 𝐭 + v² κ 𝐧 = (dv/dt) 𝐭 + (v²/ρ) 𝐧.

The binormal component of acceleration vanishes identically at every point of any smooth curve: a particle's instantaneous acceleration always lies entirely within the osculating plane spanned by 𝐭 and 𝐧, while the torsion τ enters only in the third derivative d𝐚/dt (the jerk).
:::

Equation {{num:eq:tangent-normal}} is exact, geometric, and—as a general engine for solving mechanical problems—structurally awkward. The basis vectors 𝐭(t) and 𝐧(t) and the radius ρ(t) are functionals of the unknown curve 𝐫(t) itself. Projecting an ambient force field 𝐅(t, 𝐫, 𝐯) onto the osculating plane entangles the force law with the unknown curvature of the trajectory ({{ref:fig:axes}}). For a single particle constrained to a prescribed wire, the intrinsic frame is ideal because 𝐭 and 𝐧 are known in advance; for coupled bodies moving freely in three-dimensional space, the intrinsic formulation leaves each problem isolated.

::: figure axes
{{svg:ch12.moving_and_fixed_axes}}
A ball launched at 30 m/s and 45° under g = 9.82 m/s² without air resistance, shown at t = 0.7 s. Left: the intrinsic Frenet frame (𝐭, 𝐧) and osculating circle of radius ρ = 80.6 m, both evolving with the unknown trajectory. Right: resolution in a fixed inertial basis (v_x = 21.21 m/s, v_y = 14.34 m/s), where the basis vectors have zero time derivative.
:::

## Fixed inertial bases and phase space {#sec:components}

Euler broke out of the intrinsic trap in his 1750 memoir *Découverte d'un nouveau principe de mécanique* (published 1752), motivated by rigid-body rotation about a moving axis.[@euler1752decouverte] Rather than attaching axes to the path, he referred every mass element to three mutually orthogonal fixed planes.

::: forms Découverte d'un nouveau principe de mécanique, §§20–22
"2M ddx = ±P dt²", "according as the force P tends to make the body recede from or approach the plane", and "it is this formula alone, which contains all the principles of Mechanics." For three planes at right angles: "I. 2M ddx = P dt², II. 2M ddy = Q dt², III. 2M ddz = R dt²", with y and z the distances from the second and third planes and Q and R the forces at right angles to them.[@euler1752decouverte, §§20–22, trans. Langton]
::: modern
m d²x/dt² = F_x,   m d²y/dt² = F_y,   m d²z/dt² = F_z,

equivalently m d²𝐫/dt² = 𝐅(t, 𝐫, 𝐫̇) in a fixed orthonormal basis. Euler's units express mass M and force P in weights (P/M = F/(mg)) and time τ via free-fall height (dx/dτ)² = h = V²/(2g), so dτ = √(2g) dt. Substituting both scales into 2 d²x/dτ² = P/M cancels 2 and g identically, recovering d²x/dt² = F/m.
:::

Why does referring motion to three fixed planes simplify the law so dramatically? Because Euclidean space ℝ³ carries a flat affine connection whose Cartesian basis vectors 𝐞₁, 𝐞₂, 𝐞₃ are parallel across space and constant in time. In a general time-dependent orthonormal frame 𝐞′_a(t) = R(t) 𝐞_a with R(t) ∈ SO(3), writing 𝐫 = Σ_a q_a 𝐞′_a and differentiating twice introduces the skew-symmetric angular velocity matrix Ω = Rᵀ Ṙ (equivalently the axial vector 𝛚 via Ω 𝐮 = 𝛚 × 𝐮):

d𝐫/dt = R(𝐪̇ + Ω 𝐪),   d²𝐫/dt² = R(𝐪̈ + 2 Ω 𝐪̇ + Ω̇ 𝐪 + Ω² 𝐪).

The connection terms 2 𝛚 × 𝐪̇ (Coriolis), 𝛚̇ × 𝐪 (Euler), and 𝛚 × (𝛚 × 𝐪) (centrifugal) vanish identically if and only if the frame has zero angular velocity and zero linear acceleration relative to the inertial class of {{ref:ch:9}}. In such an inertial Cartesian basis, differentiation commutes with component extraction, yielding the universal vector form

m 𝐚 = 𝐅(t, 𝐫, 𝐫̇),   𝐚 = d²𝐫/dt².  {#eq:newton-vector}

For a system of N particles with masses m₁, …, m_N and configuration vector 𝐪 = (𝐫₁, …, 𝐫_N) lying in an open domain U ⊂ ℝ^{3N} (for instance, ℝ^{3N} minus the collision diagonals 𝐫_i = 𝐫_j under inverse-square gravity), introducing velocities 𝐯 = 𝐪̇ converts the 3N second-order equations into a *first-order system* of dimension d = 6N on the velocity phase space (the tangent bundle) M = U × ℝ^{3N}:

d𝐳/dt = X(t, 𝐳),   𝐳 = (𝐪, 𝐯),   X(t, 𝐪, 𝐯) = (𝐯, M⁻¹ 𝐅(t, 𝐪, 𝐯)),

where M = diag(m₁ I₃, …, m_N I₃) is the constant mass matrix. Whenever 𝐅 depends explicitly on time, adjoining an extra coordinate τ with dτ/dt = 1 lifts the system to an autonomous vector field X̃(τ, 𝐳) = (1, X(τ, 𝐳)) on the extended phase space ℝ × M. Every problem in Newtonian particle mechanics—from a single harmonic oscillator to the gravitational N-body problem—now has one mathematical structure: an integral curve of a vector field on a finite-dimensional manifold.

::: sim
In the world language, Cartesian coordinates of particles in an inertial basis form the state 𝐳 = (𝐪, 𝐯) directly. Conservative potentials U(𝐪, t) enter the Euler–Lagrange equations via automatic differentiation as −∂U/∂𝐪, while non-conservative velocity forces enter through a Rayleigh dissipation function R(𝐪, 𝐯, t) as −∂R/∂𝐯 (A10.1).
:::

## Determinism as a theorem: existence, uniqueness, and breakdown {#sec:well-posedness}

Laplace famously imagined an intellect that, knowing all forces and the instantaneous positions and velocities of every particle in the universe, could compute both future and past without uncertainty. Mathematically, that claim is not self-evident from writing down d𝐳/dt = X(t, 𝐳); it is a theorem with hypotheses, and when those hypotheses fail, Newtonian mechanics itself ceases to be deterministic.

Equip ℝ^d with a norm ‖·‖ (for definiteness, the Euclidean norm). A vector field X : I × Ω → ℝ^d is *locally Lipschitz* in 𝐳 if for every compact K ⊂ I × Ω there exists a constant L ≥ 0 such that

‖X(t, 𝐳₁) − X(t, 𝐳₂)‖ ≤ L ‖𝐳₁ − 𝐳₂‖   for all (t, 𝐳₁), (t, 𝐳₂) ∈ K.

Every C¹ vector field is locally Lipschitz by the mean value theorem, with L = sup_K ‖D_𝐳 X‖_{op}.

### The Picard–Lindelöf theorem

Let X : [t₀ − T, t₀ + T] × B̄_R(𝐳₀) → ℝ^d be continuous, bounded by ‖X(t, 𝐳)‖ ≤ M₀, and Lipschitz in 𝐳 with constant L on the closed cylinder Q = [t₀ − T, t₀ + T] × B̄_R(𝐳₀). Set α = min(T, R/M₀, θ/L) for any fixed θ ∈ (0, 1) (with θ/L = ∞ if L = 0). Then the Cauchy problem

d𝐳/dt = X(t, 𝐳),   𝐳(t₀) = 𝐳₀,

possesses a unique continuously differentiable solution 𝐳 : [t₀ − α, t₀ + α] → B̄_R(𝐳₀).

::: proof Picard–Lindelöf via the Banach contraction mapping principle
1. Equivalence to an integral equation. By the fundamental theorem of calculus, a continuous function 𝐳 : [t₀ − α, t₀ + α] → B̄_R(𝐳₀) solves the Cauchy problem if and only if it is a fixed point of the Picard operator

   (𝒫𝐳)(t) = 𝐳₀ + ∫_{t₀}^{t} X(s, 𝐳(s)) ds.  {#eq:picard}

2. Complete metric space. Let 𝒳 = C([t₀ − α, t₀ + α], B̄_R(𝐳₀)) endowed with the uniform norm ‖𝐮 − 𝐰‖_∞ = sup_{|t − t₀| ≤ α} ‖𝐮(t) − 𝐰(t)‖. Since B̄_R(𝐳₀) ⊂ ℝ^d is closed and uniform limits of continuous functions are continuous, (𝒳, ‖·‖_∞) is a complete metric space.

3. Self-map property. For any 𝐳 ∈ 𝒳 and |t − t₀| ≤ α,

   ‖(𝒫𝐳)(t) − 𝐳₀‖ ≤ |∫_{t₀}^{t} ‖X(s, 𝐳(s))‖ ds| ≤ M₀ |t − t₀| ≤ M₀ α ≤ R.

   Continuity of t ↦ (𝒫𝐳)(t) is immediate from the continuity of the integrand, so 𝒫 maps 𝒳 into 𝒳.

4. Contraction. For any 𝐮, 𝐰 ∈ 𝒳 and |t − t₀| ≤ α,

   ‖(𝒫𝐮)(t) − (𝒫𝐰)(t)‖ ≤ |∫_{t₀}^{t} ‖X(s, 𝐮(s)) − X(s, 𝐰(s))‖ ds| ≤ L |t − t₀| ‖𝐮 − 𝐰‖_∞ ≤ α L ‖𝐮 − 𝐰‖_∞.

   Taking the supremum over t gives ‖𝒫𝐮 − 𝒫𝐰‖_∞ ≤ θ ‖𝐮 − 𝐰‖_∞ with θ = α L < 1.

5. Convergence and uniqueness. Starting from the constant function 𝐳^{(0)}(t) ≡ 𝐳₀, define iterates 𝐳^{(k+1)} = 𝒫(𝐳^{(k)}). By induction, ‖𝐳^{(k+1)} − 𝐳^{(k)}‖_∞ ≤ θᵏ ‖𝐳^{(1)} − 𝐳^{(0)}‖_∞, so for m > n,

   ‖𝐳^{(m)} − 𝐳^{(n)}‖_∞ ≤ (θⁿ / (1 − θ)) ‖𝐳^{(1)} − 𝐳^{(0)}‖_∞ → 0.

   Thus (𝐳^{(k)}) is Cauchy in the complete space 𝒳 and converges uniformly to a limit 𝐳 ∈ 𝒳. Continuity of 𝒫 gives 𝒫(𝐳) = lim 𝒫(𝐳^{(k)}) = lim 𝐳^{(k+1)} = 𝐳. If 𝐰 ∈ 𝒳 also satisfies 𝒫(𝐰) = 𝐰, then ‖𝐳 − 𝐰‖_∞ = ‖𝒫(𝐳) − 𝒫(𝐰)‖_∞ ≤ θ ‖𝐳 − 𝐰‖_∞ forces ‖𝐳 − 𝐰‖_∞ = 0.
:::

In fact, equipping C([t₀ − α, t₀ + α], B̄_R(𝐳₀)) with the exponentially weighted Bielecki norm ‖𝐮‖_β = sup_t e^{−β|t − t₀|} ‖𝐮(t)‖ (choosing β > L) removes the restriction α < 1/L entirely, yielding uniqueness and existence across the full geometric window α = min(T, R/M₀).

### Grönwall's inequality and continuous dependence

Physical initial data are never known to infinite precision; they occupy an uncertainty ball of radius ε₀ around 𝐳₀, and every mathematical model omits small perturbations of size δ. Controlling how rapidly those uncertainties grow requires Grönwall's inequality.

::: proof Grönwall's inequality and perturbation bound
Claim: let u : [t₀, t₁] → [0, ∞) be continuous, and suppose u(t) ≤ C + ∫_{t₀}^{t} L u(s) ds for constants C ≥ 0, L > 0. Then u(t) ≤ C e^{L(t − t₀)} on [t₀, t₁].

1. Define G(t) = C + ∫_{t₀}^{t} L u(s) ds. Then G is C¹ with G(t₀) = C and u(t) ≤ G(t), hence G′(t) = L u(t) ≤ L G(t).
2. Multiply by the integrating factor e^{−L(t − t₀)}:

   d/dt [e^{−L(t − t₀)} G(t)] = e^{−L(t − t₀)} (G′(t) − L G(t)) ≤ 0.

3. Integrating from t₀ to t gives e^{−L(t − t₀)} G(t) ≤ G(t₀) = C, so u(t) ≤ G(t) ≤ C e^{L(t − t₀)}.

Now let 𝐳(t) solve d𝐳/dt = X(t, 𝐳) and 𝐰(t) solve the perturbed system d𝐰/dt = X(t, 𝐰) + Δ(t, 𝐰) with ‖Δ‖ ≤ δ on [t₀, t₁]. Subtracting their integral equations and applying the triangle inequality yields

‖𝐳(t) − 𝐰(t)‖ ≤ ‖𝐳₀ − 𝐰₀‖ + δ (t − t₀) + ∫_{t₀}^{t} L ‖𝐳(s) − 𝐰(s)‖ ds.

Applying the same integrating factor to H(t) = ‖𝐳₀ − 𝐰₀‖ + δ (t − t₀) + ∫_{t₀}^{t} L ‖𝐳(s) − 𝐰(s)‖ ds gives H′ − L H ≤ δ, whose integration yields the fundamental stability bound:

‖𝐳(t) − 𝐰(t)‖ ≤ ‖𝐳₀ − 𝐰₀‖ e^{L|t − t₀|} + (δ/L)(e^{L|t − t₀|} − 1).  {#eq:gronwall}
:::

Equation {{num:eq:gronwall}} simultaneously proves that solutions depend continuously on initial data and force perturbations on any compact time interval, and exposes the fundamental horizon of predictability. Even a tiny error ‖𝐳₀ − 𝐰₀‖ = 10⁻¹⁵ can amplify by e^{LT}; when trajectories diverge exponentially (positive Lyapunov exponent, as in the gravitational three-body problem), strict interval enclosures inflate exponentially regardless of machine precision.

### Finite-time blow-up and failure of uniqueness

Picard–Lindelöf guarantees only *local* existence and depends sharply on the Lipschitz hypothesis. Two concrete Newtonian examples show that neither caveat is a technicality.

::: example blowup Finite-time escape in a smooth conservative potential
Consider a unit mass moving on ℝ in the smooth cubic potential U(x) = −⅔ x³, giving the equation of motion ẍ = 2 x². Start at x(0) = x₀ > 0 with velocity ẋ(0) = √(4/3) x₀^{3/2}, which sets the total energy E = ½ ẋ² + U(x) = 0.

Since E = 0, the motion satisfies ẋ = (2/√3) x^{3/2}. Separating variables gives

∫_{x₀}^{x} u^{−3/2} du = (2/√3) t  ⇒  2(x₀^{−1/2} − x^{−1/2}) = (2/√3) t,

so

x(t) = (x₀^{−1/2} − t/√3)^{−2}.

The force F(x) = 2x² is C^∞ everywhere on ℝ, yet the particle reaches x = +∞ in the finite blow-up time t_* = √3 x₀^{−1/2}. By the escape lemma of ODE theory, a maximal solution on (t_−, t_+) can fail to extend past a finite t_+ only by leaving every compact subset of the phase space M. Consequently, any conservative system whose energy sublevel sets {(𝐪, 𝐯) : ½ 𝐯ᵀ M 𝐯 + U(𝐪) ≤ E} are compact in M is automatically complete: its solutions exist for all t ∈ (−∞, +∞).
:::

What happens if continuity holds but the Lipschitz condition fails? Consider John Norton's dome: a point mass sliding without friction on a radially symmetric surface of height z(r) = −(2/(3g)) k r^{3/2} parametrized by arclength r ≥ 0 from the apex. The tangential component of gravity along the dome is

d²r/dt² = −g dz/dr = k r^{1/2}.

The right-hand side is continuous everywhere on [0, ∞), but its derivative ½ k r^{−1/2} blows up at the apex r = 0, destroying the Lipschitz condition there. Place the particle at rest at the apex: r(0) = 0, ṙ(0) = 0. The static solution r(t) ≡ 0 satisfies Newton's law for all t ≥ 0. Yet for *any* arbitrary waiting time T ≥ 0, the C² function

r_T(t) = 0   (t ≤ T),   r_T(t) = (k²/144) (t − T)⁴   (t > T)

satisfies r̈_T(t) = (k²/12)(t − T)² = k √((k²/144)(t − T)⁴) = k r_T(t)^{1/2}, vanishes with zero velocity at t = 0, and conserves mechanical energy E = ½ ṙ² − ⅔ k r^{3/2} = 0 identically at every instant. Uncountably many distinct futures branch spontaneously out of the exact same initial state without any external trigger. Classical determinism is strictly contingent on local Lipschitz regularity of the force law.

## Phase flows, first integrals, and Liouville's theorem {#sec:flows-integrals}

When X is locally Lipschitz and autonomous on M ⊂ ℝ^d, uniqueness allows us to assemble all solution curves into a single geometric object: the *phase flow* Φ_t : U_t → M, mapping each initial state 𝐳₀ to the state Φ_t(𝐳₀) reached after elapsed time t. Uniqueness of solutions immediately implies the local *one-parameter group law*:

Φ₀ = id,   Φ_{t+s}(𝐳) = Φ_t(Φ_s(𝐳)),   Φ_{−t} = (Φ_t)⁻¹

wherever both sides are defined, with infinitesimal generator X(𝐳) = dΦ_t(𝐳)/dt evaluated at t = 0. Moreover, if X is C^r, each map Φ_t is a local C^r diffeomorphism whose Jacobian matrix J(t) = D_𝐳 Φ_t(𝐳₀) solves the *variational equation*

dJ/dt = D_𝐳 X(Φ_t(𝐳₀)) J(t),   J(0) = I.

### First integrals and foliation of phase space

A smooth function I : M → ℝ is a *first integral*{{index:integral of motion}} (or constant of motion) of X if it is invariant along every integral curve, I(Φ_t(𝐳)) = I(𝐳). Differentiating at t = 0 shows this is equivalent to the vanishing of the *Lie derivative* of I along X:

L_X I = (d/dt)|_{t=0} I(Φ_t(𝐳)) = ∇I · X = 0.

Geometrically, the integral curves of X are tangent everywhere to the level hypersurfaces I⁻¹(c). If a system possesses k functionally independent first integrals I₁, …, I_k (meaning dI₁ ∧ … ∧ dI_k ≠ 0 on an open dense set), the motion is confined to (d − k)-dimensional invariant submanifolds.

For a single particle on ℝ in a positional force F(x) = −U′(x), the vector field X(x, v) = (v, −U′(x)/m) immediately satisfies L_X E = 0 for the mechanical energy

E(x, v) = ½ m v² + U(x) = constant.  {#eq:energy-integral}

Because d = 2 and k = 1, the one-dimensional level curves E(x, v) = E₀ determine the phase portrait globally without solving any differential equation:
- Isolated local minima of U(x) with U″(x_*) > 0 are surrounded by nested closed orbits (elliptic centers), whose oscillation period between turning points x_− < x_+ is the quadrature

  T(E₀) = √(2m) ∫_{x_−}^{x_+} dx / √(E₀ − U(x)).

- Non-degenerate local maxima of U(x) with U″(x_*) < 0 are hyperbolic saddle points whose invariant stable and unstable manifolds form separatrices (homoclinic or heteroclinic orbits) dividing bound librations from unbound motion, with logarithmically diverging approach times as E → U(x_*).

For any autonomous scalar first-order equation dv/dt = f(v), separation of variables is simply one-dimensional quadrature of the inverse flow: wherever f(v) ≠ 0, the map t ↦ v(t) is strictly monotone with inverse dt/dv = 1/f(v), giving

t − t₀ = ∫_{v₀}^{v} dv / f(v).  {#eq:separation}

### Liouville's divergence theorem

How does a compact ensemble Ω₀ ⊂ M of initial states deform as it is carried along by the flow Φ_t? By the change-of-variables theorem, its d-dimensional phase-space volume is V(t) = ∫_{Φ_t(Ω₀)} d^d z = ∫_{Ω₀} det(D_𝐳 Φ_t(𝐳₀)) d^d z₀. The rate of change of the Jacobian determinant is governed by Liouville's theorem (1838).[@liouville1838note]

::: proof Liouville's divergence theorem via Jacobi's identity
Claim: along any integral curve of a C¹ vector field X on ℝ^d, the Jacobian determinant Δ(t) = det(D_𝐳 Φ_t(𝐳₀)) obeys

dΔ/dt = (∇ · X)(Φ_t(𝐳₀)) Δ(t),  {#eq:liouville}

and therefore V′(t) = ∫_{Φ_t(Ω₀)} (∇ · X)(𝐳) d^d z.

1. First-order expansion of the determinant. For any matrix A and small ε, det(I + ε A) = 1 + ε tr(A) + O(ε²), since every off-diagonal permutation term contains at least two factors of ε.
2. Differentiate J(t) = D_𝐳 Φ_t(𝐳₀). Because J(t) is invertible (its inverse is D_𝐳 Φ_{−t} at Φ_t(𝐳₀)),

   det(J(t + ε)) = det(J(t) + ε J′(t) + O(ε²)) = det(J(t)) det(I + ε J(t)⁻¹ J′(t) + O(ε²)).

3. Substituting the variational equation J′(t) = A(t) J(t) with A(t) = D_𝐳 X(Φ_t(𝐳₀)) and using tr(J⁻¹ A J) = tr(A) gives

   dΔ/dt = Δ(t) tr(D_𝐳 X(Φ_t(𝐳₀))) = (∇ · X)(Φ_t(𝐳₀)) Δ(t).

4. Integrating over Ω₀ and changing variables back to 𝐳 = Φ_t(𝐳₀) yields V′(t) = ∫_{Φ_t(Ω₀)} (∇ · X) d^d z.
:::

Now compute the phase-space divergence of any Newtonian system 𝐳 = (𝐪, 𝐯), X = (𝐯, M⁻¹ 𝐅(t, 𝐪, 𝐯)):

∇_𝐳 · X = Σ_i ∂v_i/∂q_i + Σ_i (1/m_i) ∂F_i/∂v_i = Σ_i (1/m_i) ∂F_i/∂v_i.

Two sweeping physical consequences follow at once:
1. For any positional force law 𝐅(t, 𝐪)—even time-dependent or non-conservative in space—∂F_i/∂v_i = 0, so ∇_𝐳 · X ≡ 0. The flow strictly preserves phase-space volume, ruling out asymptotically stable attractors or limit cycles! (The same holds for magnetic Lorentz forces q 𝐯 × 𝐁, since ∂(𝐯 × 𝐁)_i/∂v_i = 0.)
2. For dissipative velocity-dependent drag, ∇_𝐳 · X < 0 everywhere away from rest. Phase-space volumes shrink strictly to zero along trajectories, collapsing ensembles onto lower-dimensional attractors (such as the terminal-velocity fixed point or rest).

## Scaling, quadrature, and quadratic aerodynamic resistance {#sec:solving}

A body of characteristic diameter D and cross-section A moving at speed v through an incompressible fluid of density ρ and dynamic viscosity μ transfers momentum to the wake at a rate governed by one dimensionless group, the Reynolds number Re = ρ v D / μ. At Re ≪ 1, viscous shear dominates and drag is linear in velocity (Stokes's law, F ∝ μ D v). Across the broad inertial plateau 10³ ≲ Re ≲ 2 × 10⁵ before boundary-layer turbulence triggers the drag crisis near Re ≈ 3 × 10⁵, inertial momentum flux dominates and the drag law takes the quadratic form

𝐅_{air} = −k |𝐯| 𝐯,   k = ½ ρ C_d A,  {#eq:drag}

with an approximately constant dimensionless drag coefficient C_d (near 0.47 for a smooth sphere in the subcritical plateau).

### Dimensionless universality and one-dimensional asymptotics

For a projectile of mass m under uniform gravity −m g 𝐞_y and quadratic drag {{num:eq:drag}}, there is a single intrinsic speed—the {{define:terminal speed}} where drag balances weight,

v_T = √(m g / k),  {#eq:terminal}

together with an intrinsic timescale t_T = v_T / g and length scale L_T = v_T² / g. Rescaling time, velocity, and position by these natural units,

τ = g t / v_T,   𝐮 = 𝐯 / v_T,   𝛏 = g 𝐫 / v_T²,

strips away m, g, ρ, C_d, and A simultaneously, reducing every quadratic-drag projectile in any gravitational field and any fluid to a single parameter-free dynamical system:

d𝐮/dτ = −𝐞_y − |𝐮| 𝐮,   d𝛏/dτ = 𝐮.

Every qualitative property of the flight—asymmetry of the arc, optimal launch angle below 45°, terminal approach, and finite horizontal range—depends strictly on the launch elevation θ₀ and the dimensionless launch speed u₀ = v₀ / v_T.

Along the vertical axis (measuring x downward, u = v/v_T < 1), the system reduces to du/dτ = 1 − u², which separates via {{num:eq:separation}} to give

v(t) = v_T tanh(g t / v_T + φ),   φ = atanh(v₀ / v_T),  {#eq:tanh}

x(t) = (v_T² / g) ln(cosh(g t / v_T + φ) / cosh φ).  {#eq:lncosh}

For a start from rest (φ = 0) at large τ = g t / v_T ≫ 1, expanding ln cosh τ = τ − ln 2 + ln(1 + e^{−2τ}) = τ − ln 2 + e^{−2τ} + O(e^{−4τ}) reveals an exact asymptotic offset:

x(t) = v_T t − (ln 2) (v_T² / g) + O(e^{−2 g t / v_T}).

The body falls asymptotically as if it had travelled at terminal speed v_T from the start, lagging behind that steady asymptote by a fixed distance (ln 2) L_T = (2 ln 2) F ≈ 1.3863 F, where F = v_T²/(2g) is the vacuum drop height required to reach v_T.

Newton derived this exact asymptotic offset geometrically in Book II, Propositions 38–40 of the *Principia* (with theoretical C_d = ½ from his impact model) and tested it in June 1710 by dropping six air-filled glass globes alongside mercury-filled globes 220 English feet inside St Paul's Cathedral.[@newton1729, Book II, Prop. 40, Scholium, Exper. 13]

::: forms Principia, Book II, Proposition 40, Scholium, Experiment 13 (Motte's translation, 1729)
"Therefore the fifth in order among the globes that were full of air, being 5 inches in diameter, and 483 grains in weight, fell in 8″12‴, describing a space of 220 feet. The weight of a bulk of water equal to this globe is 16600 grains; and the weight of an equal bulk of air is 16600/860 grains, or 19 3/10 grains; and therefore the weight of the globe in vacuo is 502 3/10 grains; and this weight is to the weight of a bulk of air equal to the globe as 502 3/10 to 19 3/10, and so is 2F to 8/3 of the diameter of the globe, that is, to 13 1/3 inches. Whence 2F becomes 28 feet 11 inches. … With this velocity the globe in 8″12‴ of time will describe 245 feet and 5 1/3 inches. Subduct 1,3863F or 20 feet and ½ an inch, and there remain 225 feet 5 inches. This space therefore the falling globe ought by the theory to describe in 8″12‴. But by the experiment it described a space of 220 feet. The difference is insensible."[@newton1729, Book II, Prop. 40, Scholium, Exper. 13]
::: modern
Here the effective downward weight is W = 483 grains (net of buoyancy), the total inertial mass is m = 502.3 grains (glass plus enclosed air, giving effective gravity g_e = (483/502.3) g), and F = v_T²/(2 g_e) = 4 m / (ρ π D²). Newton's asymptotic subtraction 1.3863 F is precisely (2 ln 2) F from equation {{num:eq:lncosh}}.
:::

A rigorous uncertainty audit exposes a subtlety Newton smoothed over. Because the hinged release board swung away slowly, the heavy mercury globes took about 4 s instead of the vacuum time 3.70 s; Newton therefore subtracted an estimated systematic correction of 18 thirds (0.30 s) from every raw timing. Across all six globes, the quadratic theory with C_d = ½ predicts arrival 0.15 to 0.34 s *earlier* than Newton's corrected times (about 2 to 4% of the fall)—a discrepancy 2 to 5 times larger than the quarter-second pendulum reading uncertainty (σ ≈ 0.072 s), and comparable in magnitude to the unmeasured 0.30 s board-release offset itself. Switching to the modern subcritical C_d = 0.47 widens the gap by another 0.19 s, while the added mass of accelerated ambient air (½ ρ V for a sphere in potential flow) restores only 0.013 s. Newton's data confirm the order of magnitude of quadratic scaling, while illustrating that an unmeasured systematic bias larger than the statistical scatter precludes a decisive precision verdict.

### Two-dimensional drag: Liouville contraction and Bernoulli's hodograph quadrature

In two dimensions, the Cartesian components couple through the speed |𝐯| = √(ẋ² + ẏ²):

m d²x/dt² = −k √(ẋ² + ẏ²) ẋ,   m d²y/dt² = −m g − k √(ẋ² + ẏ²) ẏ.  {#eq:drag-components}

Applying Liouville's divergence formula {{num:eq:liouville}} in d spatial dimensions to X = (𝐯, −g 𝐞_y − (k/m)|𝐯|𝐯) gives

∇_𝐳 · X = −(k/m) Σ_{j=1}^{d} ∂(|𝐯| v_j)/∂v_j = −(k/m) Σ_{j=1}^{d} (|𝐯| + v_j²/|𝐯|) = −(d + 1)(k/m) |𝐯|.

Thus phase-space volume contracts at rate −3(k/m)|𝐯| in the plane and −4(k/m)|𝐯| in three dimensions, immediately obstructing any Hamiltonian or volume-preserving reformulation.

Yet it is a common misconception that equation {{num:eq:drag-components}} resists exact analysis altogether. Following Johann Bernoulli (1719), pass to *hodograph coordinates* (v, θ), where v = |𝐯| and θ is the inclination angle of the velocity vector (v_x = v cos θ, v_y = v sin θ). Projecting equation {{num:eq:drag-components}} onto the Frenet directions (𝐭, 𝐧) yields

dv/dt = −g sin θ − (k/m) v²,   v dθ/dt = −g cos θ.

Dividing the first equation by the second eliminates time and yields a Bernoulli differential equation for v(θ), which becomes linear in w(θ) = v⁻²:

dw/dθ + 2 tan θ · w = −(2 k / (m g)) sec θ.  {#eq:hodograph}

Multiplying by the integrating factor sec²θ solves it in closed form.

::: proof Exact hodograph integration of two-dimensional quadratic drag
1. From v_x = v cos θ and v_y = v sin θ, differentiating gives ẍ = v̇ cos θ − v θ̇ sin θ and ÿ = v̇ sin θ + v θ̇ cos θ. Taking projections along 𝐭 = (cos θ, sin θ) and 𝐧 = (−sin θ, cos θ) yields

   v̇ = −g sin θ − (k/m) v²,   v θ̇ = −g cos θ.

2. Dividing v̇ by θ̇ = −(g/v) cos θ gives

   dv/dθ = v tan θ + (k/(mg)) v³ sec θ.

3. Set w = v⁻², so dw/dθ = −2 v⁻³ dv/dθ. Substituting yields the linear first-order ODE

   dw/dθ + 2 tan θ · w = −(2k/(mg)) sec θ.

4. Multiply by the integrating factor sec²θ (since d(sec²θ)/dθ = 2 sec²θ tan θ):

   d(w sec²θ)/dθ = −(2k/(mg)) sec³θ.

5. Integrate using the elementary antiderivative 2 ∫ sec³θ dθ = sec θ tan θ + ln(sec θ + tan θ):

   v(θ)⁻² sec²θ = v₀⁻² sec²θ₀ + (k/(mg)) [F(θ₀) − F(θ)],   F(θ) = sec θ tan θ + ln(sec θ + tan θ).

6. Because v_x = v cos θ = 1 / √(v⁻² sec²θ), the horizontal velocity is given explicitly as a closed-form function of inclination angle θ:

   v_x(θ) = 1 / √(v_{x0}⁻² + (k/(mg)) (F(θ₀) − F(θ))).
:::

This exact integral delivers two sharp geometric theorems invisible in raw Cartesian coordinates. First, as θ → −π/2, F(θ) → −∞, so v_x(θ) → 0 and v(θ) → v_T from below or above depending on the launch. Second, changing integration variable from t to θ via dx = v cos θ dt = −(v²/g) dθ gives the total horizontal excursion down to vertical asymptote θ → −π/2:

x_∞ = (1/g) ∫_{−π/2}^{θ₀} v(θ)² dθ = (1/g) ∫_{−π/2}^{θ₀} sec²θ · [v_x0⁻² + (k/(mg))(F(θ₀) − F(θ))]⁻¹ dθ < ∞.

As θ → −π/2⁺ (setting ε = θ + π/2 → 0⁺), F(θ) = sec θ tan θ + ln(sec θ + tan θ) ∼ −ε⁻², so the bracket grows as (k/(mg)) ε⁻², cancelling the sec²θ ∼ ε⁻² numerator and driving v(θ)² → mg/k = v_T² smoothly. Because v(θ)² stays bounded across the finite interval [−π/2, θ₀], the integral converges unconditionally: every projectile under quadratic drag approaches a vertical asymptote at a finite horizontal distance x_∞—an exact qualitative feature completely absent from the vacuum parabola ({{ref:fig:paths}}, {{ref:fig:speeds}}).

What fails to be elementary is inverting t(θ) = −(1/g) ∫ v(θ) sec θ dθ to express 𝐫(t) explicitly in terms of t. Computing trajectories as functions of time therefore requires numerical integration. For a 41 g lead sphere (D = 19.05 mm, C_d = 0.47, ρ = 1.204 kg/m³, v_T = 70.66 m/s) launched at 100 m/s (u₀ = 1.415) and 45°, quadratic drag cuts the range from 1018.3 m to 441.6 m, drops the apex from 254.6 m to 151.7 m, shifts the speed minimum past the apex (37.3 m/s), and makes the descent markedly steeper than the ascent (6.01 s falling vs. 5.02 s rising).

::: figure paths
{{svg:ch12.drag_paths}}
Trajectory of a 41 g, 19.05 mm lead sphere launched at 100 m/s (u₀ = 1.415) and 45° with quadratic air resistance (blue) and in vacuum (pink), dots marking 1 s intervals. Drag reduces range by 56.6% (441.6 m vs. 1018.3 m) and breaks front–back symmetry as the trajectory bends toward its vertical asymptote.
:::

::: figure speeds
{{svg:ch12.drag_speeds}}
Speed versus time under quadratic drag. Blue: the 45° launch (100 m/s), attaining its minimum speed slightly after the apex before accelerating toward the terminal asymptote v_T = 70.66 m/s (dashed). Green: vertical downward release from 300 m at 1 m/s against the exact hyperbolic tangent law {{num:eq:tanh}} (rings).
:::

::: sim
`worlds/book/PROJECTILE_WITH_DRAG.scene` and `worlds/book/ST_PAULS_AIR_GLOBES.scene` represent quadratic drag via the cubic Rayleigh dissipation function R = (k/3)|𝐯|³ (giving −∂R/∂𝐯 = −k|𝐯|𝐯) and step the coupled equations with classical fourth-order Runge–Kutta (`tools/book_figures/part2_motion_runs.py`). In the vacuum check at 100 m/s over the spherical Earth, the +5.4 cm gain from altitude weakening of g (δg/g ≈ −2h/R) cancels the −5.4 cm horizontal restoring component (−g x/R) to within 7 μm—a clean illustration of why second-order spherical-Earth corrections cancel to leading order in flat-range checks at 45°. Note also a subtle automatic-differentiation edge case: differentiating |𝐯| = √(𝐯·𝐯) via the chain rule divides by |𝐯| at 𝐯 = 0 even though |𝐯|³ is C² at the origin.
:::

## Driven oscillators, resonance, and nonlinear frequency shifts {#sec:resonance-duffing}

Every linear restoring force −k x near a stable equilibrium—a pendulum at small angle, a bridge span, a crystal atom, or a bound optical electron in Chapter 21—paired with linear viscous damping −γ ẋ and periodic external forcing F₀ cos(ω t) obeys the fundamental inhomogeneous second-order ODE

m ẍ + γ ẋ + k x = F₀ cos(ω t)   ⟹   ẍ + (ω₀ / Q) ẋ + ω₀² x = (F₀ / m) cos(ω t),  {#eq:driven-osc}

where ω₀ = √(k / m) is the undamped natural frequency and Q = m ω₀ / γ is the dimensionless *quality factor*.

::: proof Exact steady-state resonance amplitude, phase lag, and Q-factor energy ratio
Promote {{num:eq:driven-osc}} to the complex equation z̈ + (ω₀ / Q) ż + ω₀² z = (F₀ / m) e^{i ω t} with physical displacement x(t) = Re z(t). Trying the steady-state ansatz z(t) = Z₀ e^{i ω t} converts differentiation into multiplication by i ω:

[(ω₀² − ω²) + i (ω ω₀ / Q)] Z₀ = F₀ / m.

Write the complex amplitude in polar form Z₀ = A(ω) e^{−i δ(ω)} (so x(t) = A(ω) cos(ω t − δ)). Taking the modulus and argument directly yields the exact steady-state *amplitude magnification* and *phase lag*:

A(ω) = (F₀ / m) / √((ω₀² − ω²)² + (ω ω₀ / Q)²),   tan δ(ω) = (ω ω₀ / Q) / (ω₀² − ω²).  {#eq:resonance-amp}

Check three exact physical signatures of {{num:eq:resonance-amp}}:
1. *Phase crossover:* At low drive frequency (ω ≪ ω₀), x moves in phase with the drive (δ → 0) with static deflection A₀ = F₀ / k. Exactly at ω = ω₀, ω₀² − ω² vanishes and the displacement lags the force by δ = π/2 (so velocity ẋ is strictly in phase with the drive, maximizing power absorption!), amplifying deflection by the exact factor A(ω₀) / A₀ = Q. Above resonance (ω ≫ ω₀), inertia dominates and the oscillator moves out of phase (δ → π) with A ∝ ω⁻².
2. *Half-power bandwidth:* The time-averaged absorbed power equals ⟨P⟩ = ⟨F₀ cos(ω t) ẋ(t)⟩ = ½ F₀ ω A(ω) sin δ = ½ (F₀² / (m ω₀)) (ω² ω₀ / Q) / [(ω₀² − ω²)² + (ω ω₀ / Q)²]. For high Q ≫ 1 near ω ≈ ω₀ (writing ω − ω₀ = Δ and ω₀² − ω² ≈ −2 ω₀ Δ), ⟨P⟩ drops to half its peak when 4 ω₀² Δ² = ω₀⁴ / Q², giving the full width at half maximum Δω_FWHM = ω₀ / Q.
3. *Stored-to-dissipated energy definition of Q:* At ω = ω₀, stored energy is E = ½ k A² = ½ m ω₀² A² while energy dissipated per radian of oscillation is P_diss / ω₀ = (½ γ ω₀² A²) / ω₀ = ½ γ ω₀ A², confirming Q = m ω₀ / γ = ω₀ E / P_diss = 2π E / ΔE_cycle identically.
:::

::: figure resonance-q
{{svg:ch12.resonance_amplitude_phase}}
Linear driven damped harmonic magnification A(ω) / (F₀ / k) for quality factors Q = 1.5, 3.0, and 6.0 alongside the normalized phase lag 2 δ(ω) / π for Q = 3.0 (dotted), which passes cleanly through 1 (δ = 90°) right at ω = ω₀ while peak amplitude grows as Q and bandwidth narrows as ω₀ / Q.
:::

Real springs, pendulums (sin θ ≈ θ − θ³/6), and micro-mechanical resonators deviate from Hooke's law at finite amplitude. Adding the leading symmetric cubic nonlinearity produces the *Duffing oscillator* (1918):

ẍ + (ω₀ / Q) ẋ + ω₀² x + α x³ = (F₀ / m) cos(ω t),  {#eq:duffing}

where α > 0 models a *hardening* spring and α < 0 a *softening* spring (such as a pendulum, with α = −ω₀² / 6). Substituting the fundamental harmonic x(t) ≈ A cos(ω t − δ) into α x³ and applying the trigonometric identity cos³ φ = ¾ cos φ + ¼ cos(3 φ) yields an effective amplitude-dependent squared frequency ω_eff²(A) = ω₀² + ¾ α A² at the driving harmonic! Matching cosine and sine coefficients produces the exact first-order *harmonic-balance* response relation:

[(ω₀² + ¾ α A² − ω²)² + (ω ω₀ / Q)²] A² = (F₀ / m)².  {#eq:duffing-hb}

Notice how {{num:eq:duffing-hb}} bends the linear Lorentzian peak along the *Duffing backbone curve* ω_res(A) = √(ω₀² + ¾ α A²) ≈ ω₀ [1 + (3 α / (8 ω₀²)) A²]: for a hardening spring (α > 0) driven past a critical amplitude, the curve leans far enough to the right that three steady-state amplitudes coexist at the same drive frequency—two stable branches separated by an unstable middle branch, causing sudden *jump bifurcations* and frequency-sweep hysteresis ({{ref:fig:duffing-backbone}}).

::: figure duffing-backbone
{{svg:ch12.duffing_backbone}}
Hardening Duffing frequency response (α = 0.12, Q = 6, F₀/m = 0.35, blue) computed from harmonic balance {{num:eq:duffing-hb}} compared against the linear Lorentzian (α = 0, dotted) and the nonlinear backbone curve ω_res(A) = ω₀ √(1 + ¾ α A²) (red dashed). Past the fold frequency, sweeping drive upward carries the oscillator onto the upper branch until it jumps discontinuously downward; sweeping downward traces a distinct hysteresis loop.
:::

## Discretization, global error bounds, and stability {#sec:euler-method}

When closed-form integration of d𝐳/dt = X(t, 𝐳) is unavailable, Euler's *Institutiones calculi integralis* (1768) supplies the prototype for every time-stepping scheme: freeze the tangent vector X(t_n, 𝐳_n) across a short step h and advance along the chord.[@euler1768institutiones, sec. II, chap. 7]

::: forms Institutiones calculi integralis, Volume I, Problem 85, §650
Hold V = dy/dx at its value A at (a, b) over a small interval to a′, giving b′ = b + A(a′ − a), then evaluate A′ at (a′, b′) and continue b″ = b′ + A′(a″ − a′), "through the individual intervals".[@euler1768institutiones, §650]
::: modern
𝐳_{n+1} = 𝐳_n + h X(t_n, 𝐳_n),   t_{n+1} = t_n + h.
:::

Applied to the phase-space state 𝐳 = (𝐫, 𝐯), *forward Euler's method*{{index:Euler's method}} reads

𝐫_{n+1} = 𝐫_n + h 𝐯_n,   𝐯_{n+1} = 𝐯_n + (h/m) 𝐅(t_n, 𝐫_n, 𝐯_n),   t_{n+1} = t_n + h.  {#eq:euler-method}

Euler warned in §§652–653 that errors made at each step accumulate through subsequent steps. Turning that warning into a theorem requires distinguishing local truncation error, global error, and linear stability.

### The global error theorem

Assume 𝐳(t) is a C² exact solution on [t₀, t₀ + T] with M₂ = sup_{[t₀, t₀+T]} ‖𝐳̈(t)‖ < ∞, and that X is Lipschitz in 𝐳 with constant L on a neighborhood enclosing both exact and discrete trajectories. Expanding by Taylor's theorem gives the {{define:local error}} of one step from the exact curve:

𝐳(t_{n+1}) − [𝐳(t_n) + h X(t_n, 𝐳(t_n))] = ∫_{t_n}^{t_{n+1}} (t_{n+1} − s) 𝐳̈(s) ds,

whose norm is bounded uniformly by ½ M₂ h². Let e_n = ‖𝐳(t_n) − 𝐳_n‖ denote the {{define:global error}} after n steps, starting from e₀ = 0.

::: proof Global convergence of Euler's method via the discrete Grönwall lemma
1. Error recurrence. Subtracting 𝐳_{n+1} = 𝐳_n + h X(t_n, 𝐳_n) from the exact Taylor expansion and applying the triangle inequality and Lipschitz bound yields

   e_{n+1} ≤ e_n + h ‖X(t_n, 𝐳(t_n)) − X(t_n, 𝐳_n)‖ + ½ M₂ h² ≤ (1 + h L) e_n + ½ M₂ h².

2. Discrete Grönwall induction. Iterating this linear recurrence from e₀ = 0 gives a finite geometric series:

   e_n ≤ ½ M₂ h² Σ_{j=0}^{n−1} (1 + h L)ʲ = (M₂ h / (2 L)) [(1 + h L)ⁿ − 1].

3. Exponential envelope. Since 1 + x ≤ eˣ for all x ≥ 0, we have (1 + h L)ⁿ ≤ e^{n h L} = e^{L(t_n − t₀)}, establishing the global error theorem:

   ‖𝐳(t_n) − 𝐳_n‖ ≤ (h M₂ / (2 L)) (e^{L(t_n − t₀)} − 1).  {#eq:euler-global}
:::

Equation {{num:eq:euler-global}} proves rigorous first-order convergence (sup_{n h ≤ T} e_n = O(h) as h → 0), while revealing two structural limits that govern all of computational physics:
1. The exponential amplification factor e^{LT} is the discrete twin of Grönwall's bound {{num:eq:gronwall}}—tight for unstable directions, wildly pessimistic for dissipative or oscillatory systems.
2. Linear stability on the test equation. Consider the linear scalar test problem ż = λ z (λ ∈ ℂ), which models each eigenmode of a linearized Jacobian D_𝐳 X. Forward Euler maps z_{n+1} = (1 + h λ) z_n. Boundedness requires |1 + h λ| ≤ 1—the closed unit disc centered at −1 in the complex h λ-plane. Crucially, the imaginary axis lies *entirely outside* this disc (except at the origin): for any pure undamped oscillation λ = ±i ω, |1 ± i h ω| = √(1 + h² ω²) > 1 for every h > 0! Forward Euler is therefore unconditionally unstable on conservative harmonic oscillators and Kepler orbits, pumping artificial energy into the motion at every step regardless of how small h is chosen—a geometric failure rectified by the symplectic methods of Interlude B.

::: example uniform Exact global error and asymptotic expansion
Under constant acceleration g from rest, 𝐳̈ is constant and L = 0 (since F does not depend on 𝐳). The discrete velocity is exact, v_k = k g h, while x_n = h Σ_{k=0}^{n−1} k g h = ½ g h² n(n − 1) = ½ g t_n² − ½ g h t_n. The global error is identically ½ g h t_n—saturating the L → 0 limit of {{num:eq:euler-global}} (½ M₂ h t_n) with zero higher-order remainder.

For general smooth vector fields, Euler's global error admits an asymptotic expansion in powers of h (proved by Gragg and Stetter,[@hairer1993solving, §II.8]):

R_h = R + C h + D h² + O(h³).

Evaluating any scalar observable R_h at three halved steps h, h/2, and h/4 yields an empirical convergence order without needing an exact solution:

p = log₂((R_h − R_{h/2}) / (R_{h/2} − R_{h/4})).  {#eq:observed-order}

For the 45° resisted lead sphere above, Euler's method yields ranges of 441.893 m (h = 0.04 s), 441.752 m (h = 0.02 s), and 441.681 m (h = 0.01 s), against a fourth-order Runge–Kutta reference of 441.609 m at h = 0.001 s. The successive differences 0.141 m and 0.071 m give p = 0.980, and one Richardson extrapolation 2 R_{0.01} − R_{0.02} = 441.610 m eliminates the O(h) term, recovering the reference to 0.6 mm ({{ref:fig:halving}}).
:::

::: figure halving
{{svg:ch12.euler_halving}}
Step-halving convergence of forward Euler on the 45° resisted sphere. Left: landing-range error versus step size (0.04, 0.02, 0.01 s) on log–log axes beside the unit-slope O(h) reference line. Right: linear extrapolation of R_h to h → 0 (441.610 m) meeting the RK4 reference (441.609 m) to 0.6 mm.
:::

::: sim
`worlds/book/EULER_STEP_HALVING.scene` specifies `integrator forward_euler` explicitly under `theory newtonian`; without it, dissipative worlds default to fourth-order Runge–Kutta (A10.9). `tools/book_figures/part2_motion_runs.py` executes the three Euler steps and the 0.001 s RK4 reference.
:::

Euler's differential equation converts any force law in three dimensions into a computable step, and halving the step confirms that the computed landing point moves linearly toward the exact curve. What it does not yet reveal is *how big* the global error remains when thousands of steps accumulate, or why one rule shrinks its error twice as fast as another while a third blows up completely. Interlude B opens the hood on numerical stepping before returning to energy and rigid rotation.

## Problems

::: problem picard-contraction derivation
Consider the nonlinear pendulum θ̈ = −ω₀² sin θ written as a first-order system on ℝ² with the weighted norm ‖(θ, v)‖ = √(ω₀² θ² + v²). Compute the exact global Lipschitz constant L of the vector field X(θ, v) = (v, −ω₀² sin θ) with respect to this norm, and apply Picard–Lindelöf to prove global existence and uniqueness on all of ℝ without invoking energy compactness.
::: shows
Since |sin θ₁ − sin θ₂| ≤ |θ₁ − θ₂|, we have ‖X(θ₁, v₁) − X(θ₂, v₂)‖² = ω₀²(v₁ − v₂)² + ω₀⁴(sin θ₁ − sin θ₂)² ≤ ω₀²(v₁ − v₂)² + ω₀⁴(θ₁ − θ₂)² = ω₀² ‖(θ₁, v₁) − (θ₂, v₂)‖², so L = ω₀ globally on ℝ² (attained at θ = 0). Because X is globally Lipschitz with uniform constant L = ω₀, Picard–Lindelöf extends any solution step by step in uniform intervals of fixed length α < 1/ω₀ across all of (−∞, ∞).
:::

::: problem blowup-cubic derivation
A unit mass moves on ℝ in the potential U(x) = −¼ x⁴ (force F = x³), starting from x(0) = x₀ > 0 with velocity ẋ(0) = v₀ ≥ 0. Show that for every v₀ ≥ 0 the trajectory blows up to +∞ in finite time t_*(x₀, v₀), find the exact closed-form blow-up time when v₀ = x₀²/√2, and express t_*(x₀, 0) as a complete elliptic integral.
::: shows
Conservation of energy gives ½ ẋ² − ¼ x⁴ = E = ½ v₀² − ¼ x₀⁴, so ẋ = √(½ x⁴ + 2E). For x large, ẋ ∼ x²/√2, whose reciprocal is integrable at ∞: t_* = ∫_{x₀}^∞ dx / √(½ x⁴ + 2E) < ∞ for all E ≥ −¼ x₀⁴. At E = 0 (v₀ = x₀²/√2), t_* = √2 ∫_{x₀}^∞ x⁻² dx = √2 / x₀. At v₀ = 0, setting x = x₀/u yields t_*(x₀, 0) = (√2/x₀) ∫₀¹ du / √(1 − u⁴) = (1/x₀) K(1/√2), where K is the complete elliptic integral of the first kind.
:::

::: problem norton-energy conceptual
On Norton's dome r̈ = k r^{1/2}, prove that every solution r_T(t) starting from r(0) = 0, ṙ(0) = 0 preserves total mechanical energy E = 0 for all t ≥ 0, and verify directly that no solution exists for any power law r̈ = k r^α with α ≥ 1 that departs from equilibrium at finite T > 0. What happens for 0 < α < 1?
::: shows
Along r_T(t), ṙ_T = (k²/36)(t − T)³ for t > T, so ½ ṙ_T² = (k⁴/2592)(t − T)⁶ and ⅔ k r_T^{3/2} = ⅔ k (k³/1728)(t − T)⁶ = (k⁴/2592)(t − T)⁶, hence E ≡ 0. For α ≥ 1, f(r) = k r^α is locally Lipschitz near r = 0 (f′(r) = α k r^{α−1} is bounded near 0), so Picard–Lindelöf makes r ≡ 0 the unique solution. For any 0 < α < 1, separation of variables from E = 0 gives r_T(t) = [((1 − α)² k / (2(1 + α))) (t − T)²]^{1/(1 − α)} for t > T, producing the exact same family of spontaneous departures.
:::

::: problem liouville-drag derivation
Compute the phase-space divergence ∇_𝐳 · X for a particle in ℝ^d subject to general power-law drag 𝐅_d = −k |𝐯|^{p−1} 𝐯 (p > 0) in an arbitrary positional potential U(𝐫). Show that a phase-space ensemble of initial volume V₀ contracts strictly whenever p > 0, and determine the exact exponential decay rate V(t)/V₀ for linear Stokes drag (p = 1).
::: shows
Differentiating |𝐯|^{p−1} v_j with respect to v_j gives |𝐯|^{p−1} + (p − 1) |𝐯|^{p−3} v_j². Summing over j = 1, …, d yields ∇_𝐳 · X = −(k/m)(d + p − 1)|𝐯|^{p−1} < 0 for every p > 0 and 𝐯 ≠ 0. For linear Stokes drag (p = 1), ∇_𝐳 · X = −d k/m is constant across phase space, so Liouville's theorem integrates immediately to V(t) = V₀ exp(−d k t / m).
:::

::: problem hodograph-asymptote derivation
From the hodograph integral v_x(θ) = 1 / √(v_{x0}⁻² + (k/(mg))(F(θ₀) − F(θ))) derived in Section {{ref:sec:solving}}, prove rigorously that x_∞ = (1/g) ∫_{−π/2}^{θ₀} v(θ)² dθ converges for every launch angle θ₀ ∈ (−π/2, π/2) and launch speed v₀ > 0, and determine the asymptotic behavior of the trajectory y(x) as x → x_∞⁻.
::: shows
Set ε = θ + π/2 → 0⁺. Then sec θ ∼ 1/ε and tan θ ∼ −1/ε, so F(θ) = sec θ tan θ + ln(sec θ + tan θ) ∼ −1/ε². Hence v_x(θ)⁻² ∼ (k/(mg)) ε⁻², giving v_x(θ) ∼ v_T ε and v(θ) = v_x(θ) sec θ ∼ v_T (confirming terminal speed!). Consequently v(θ)² → v_T² is bounded as ε → 0⁺, so the integral for x_∞ = (1/g) ∫_{−π/2}^{θ₀} v(θ)² dθ converges trivially. Moreover, x_∞ − x(θ) ∼ (v_T²/g) ε while dy/dθ = (v²/g) tan θ ∼ −(v_T²/g) ε⁻¹, yielding y(x) ∼ (v_T²/g) ln(x_∞ − x) → −∞ logarithmically as x → x_∞⁻.
:::

::: problem euler-stability-compare derivation
Apply forward Euler, backward (implicit) Euler 𝐳_{n+1} = 𝐳_n + h X(𝐳_{n+1}), and symplectic Euler (q_{n+1} = q_n + h v_n, v_{n+1} = v_n − h ω² q_{n+1}) to the undamped harmonic oscillator q̇ = v, v̇ = −ω² q. Compute the determinant and spectral radius of each 2 × 2 step matrix A(h ω), showing that forward Euler expands phase area as 1 + (h ω)², backward Euler damps it as (1 + (h ω)²)⁻¹, and symplectic Euler preserves det A = 1 identically and remains bounded for all h ω < 2.
::: shows
Forward Euler: A_FE = [[1, h], [−h ω², 1]], det A_FE = 1 + (h ω)², eigenvalues 1 ± i h ω, spectral radius √(1 + (h ω)²) > 1. Backward Euler: A_BE = A_FE⁻¹, det A_BE = (1 + (h ω)²)⁻¹, spectral radius (1 + (h ω)²)⁻¹/² < 1 (artificial damping). Symplectic Euler: A_SE = [[1, h], [−h ω², 1 − (h ω)²]], det A_SE = 1 identically, trace = 2 − (h ω)²; its eigenvalues lie on the unit circle |λ| = 1 precisely when |2 − (h ω)²| < 2, i.e., 0 < h ω < 2.
:::

## Notes and references

- Euler (1736, 1750, 1768): *Mechanica sive motus scientia analytice exposita*, vol. I, ch. 2 (§§150–161) develops intrinsic tangential–normal dynamics; "Découverte d'un nouveau principe de mécanique" (written 1750, printed 1752, §§20–23) introduces the three-plane Cartesian form; *Institutiones calculi integralis*, vol. I, sec. II, ch. 7 (§§650–656) states Euler's polygonal integration rule and flags error accumulation.
- Existence, uniqueness, and flows: Cauchy proved local existence for analytic equations and Lipschitz refined the continuity hypothesis; Picard (1890) introduced the successive-approximation iteration, cast in modern Banach-space form by Banach (1922). For a rigorous geometric treatment of flows, completeness, and manifolds, see V. I. Arnold, *Ordinary Differential Equations* (3rd ed., Springer, 1992).
- Liouville (1838): J. Liouville, "Note sur la théorie de la variation des constantes arbitraires," *J. Math. Pures Appl.* 3 (1838): 342–349,[@liouville1838note] derives the determinant transport identity {{num:eq:liouville}}.
- Aerodynamic resistance and St Paul's: I. Newton, *Principia*, Book II, Props. 38–40, Scholium, Exper. 13 (Motte's 1729 translation).[@newton1729] Johann Bernoulli's hodograph reduction appeared in *Acta Eruditorum* (May 1719).
- Convergence and geometric integration: E. Hairer, S. P. Nørsett, and G. Wanner, *Solving Ordinary Differential Equations I* (2nd ed., Springer, 1993),[@hairer1993solving] §§I.7–I.10 and II.8, give the complete theory of Grönwall bounds, asymptotic error expansions, and step-size control; geometric and symplectic stability are developed in Hairer, Lubich, and Wanner (2003).[@hairer2003geometric]
