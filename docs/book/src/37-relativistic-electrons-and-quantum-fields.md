# Relativistic electrons and quantum fields

Schrödinger's wave equation i ħ ∂_t ψ = −(ħ² / (2 m)) ∇²ψ + V ψ treats time and space unequally: it is first order in time and second order in space. Because Lorentz transformations mix t and 𝐫 linearly (Chapter 24), no equation with asymmetric derivative orders can be Lorentz invariant. The immediate relativistic starting point is Einstein's energy–momentum relation E² = p² c² + m² c⁴. Promoting energy and momentum to differential operators via E → i ħ ∂_t and 𝐩 → −i ħ ∇ acts on a scalar wave function φ(𝐫, t) to produce the Klein–Gordon equation,

(1 / c²) ∂²φ/∂t² − ∇²φ + (m c / ħ)² φ = 0.  {#eq:kg}

For a plane wave φ(𝐫, t) = A exp(i (𝐤 · 𝐫 − ω t)), substituting ∂_t → −i ω and ∇ → i 𝐤 immediately yields the relativistic dispersion relation ω² = c² k² + μ² c² (where μ = m c / ħ is the inverse reduced Compton wavelength), guaranteeing a strictly subluminal group velocity

v_g = dω/dk = c² k / √(c² k² + μ² c²) < c.

Yet as a single-particle wave equation for an electron, {{num:eq:kg}} runs into two fatal obstacles: it carries zero intrinsic spin, and its conserved density is indefinite—it can turn negative. Let us derive the conserved four-current of {{num:eq:kg}} explicitly to see why. Multiply {{num:eq:kg}} on the left by φ*, write its complex conjugate and multiply on the left by φ, and subtract the second line from the first:

(1 / c²) (φ* ∂_t² φ − φ ∂_t² φ*) − (φ* ∇² φ − φ ∇² φ*) = 0.

Observe that the mass terms (m c / ħ)² (φ* φ − φ φ*) cancel identically. Use the product rule in reverse on both time and space derivatives:

φ* ∂_t² φ − φ ∂_t² φ* = ∂_t (φ* ∂_t φ − φ ∂_t φ*),

φ* ∇² φ − φ ∇² φ* = ∇ · (φ* ∇φ − φ ∇φ*).

Multiplying by i ħ / (2 m) casts this conservation law into continuity form ∂_t ρ_KG + ∇ · 𝐉_KG = 0 with

ρ_KG = [i ħ / (2 m c²)] (φ* ∂_t φ − φ ∂_t φ*),   𝐉_KG = [ħ / (2 i m)] (φ* ∇φ − φ ∇φ*).  {#eq:kg-current}

In Schrödinger's first-order equation, ρ = |ψ|² ≥ 0 is automatically non-negative. In {{num:eq:kg-current}}, because the Klein–Gordon equation is second order in time, both φ(𝐫, 0) and its time derivative ∂_t φ(𝐫, 0) may be chosen independently at t = 0, allowing ρ_KG(𝐫, 0) to take any sign. Even for a free plane wave φ = A exp(i (𝐩 · 𝐫 − E t) / ħ), differentiating gives ∂_t φ = −(i E / ħ) φ and ∂_t φ* = +(i E / ħ) φ*, whence

ρ_KG = [i ħ / (2 m c²)] [−(i E / ħ) |A|² − (i E / ħ) |A|²] = (E / (m c²)) |A|².

Whenever E = −√(p² c² + m² c⁴) < 0, the density ρ_KG is negative. Later, quantum field theory reinterpreted e ρ_KG cleanly as the *electric charge density* of a spin-0 boson field (such as charged π⁺ and π⁻ mesons), which carries opposite signs for particles and antiparticles. In 1928, however, seeking a single-particle relativistic equation for the electron with a strictly positive-definite probability density, Paul Dirac asked whether E² = p² c² + m² c⁴ could be factored into an equation first order in both time and space.

::: proof Dirac's 1925 q-number Poisson-bracket theorem
Three years before his relativistic spinor equation, Paul Dirac asked what classical structure corresponds to Heisenberg's non-commuting observables. Postulate a quantum Poisson bracket {u, v}_q that obeys the same bilinear, antisymmetric, and Leibniz product rules as the classical Poisson bracket {u, v}_PB:

{u₁ u₂, v}_q = u₁ {u₂, v}_q + {u₁, v}_q u₂,   {u, v₁ v₂}_q = {u, v₁}_q v₂ + v₁ {u, v₂}_q.

Evaluate the composite bracket {u₁ u₂, v₁ v₂}_q in two distinct orders.

Order 1 (expand on v₁ v₂ first, then on u₁ u₂):

{u₁ u₂, v₁ v₂}_q = {u₁ u₂, v₁}_q v₂ + v₁ {u₁ u₂, v₂}_q
                 = (u₁ {u₂, v₁}_q + {u₁, v₁}_q u₂) v₂ + v₁ (u₁ {u₂, v₂}_q + {u₁, v₂}_q u₂).

Order 2 (expand on u₁ u₂ first, then on v₁ v₂):

{u₁ u₂, v₁ v₂}_q = u₁ {u₂, v₁ v₂}_q + {u₁, v₁ v₂}_q u₂
                 = u₁ ({u₂, v₁}_q v₂ + v₁ {u₂, v₂}_q) + ({u₁, v₁}_q v₂ + v₁ {u₁, v₂}_q) u₂.

Subtract Order 2 from Order 1. All terms containing {u₂, v₁}_q and {u₁, v₂}_q cancel identically, leaving

{u₁, v₁}_q (u₂ v₂ − v₂ u₂) + (v₁ u₁ − u₁ v₁) {u₂, v₂}_q = 0,

or equivalently

{u₁, v₁}_q [u₂, v₂] = [u₁, v₁] {u₂, v₂}_q,

where [u, v] = u v − v u is the ordinary commutator. Because (u₁, v₁) and (u₂, v₂) are arbitrary independent pairs of dynamical variables, the two sides can agree universally only when the commutator is proportional to the quantum Poisson bracket by a single constant independent of the observables:

[u, v] = u v − v u = i ħ {u, v}_q,

with the proportionality constant fixed to i ħ (so that [u, v] is anti-Hermitian for Hermitian u, v) by matching Heisenberg's canonical relation [q, p] = i ħ = i ħ {q, p}_PB.
:::

## The Dirac equation, Clifford algebra, and g = 2 {#sec:dirac}

::: figure dirac-klein-step
{{svg:ch36.dirac_klein_packet}}
A 1 + 1D relativistic Dirac spinor wavepacket incident on a supercritical potential step V₀ = 4.5 m c² > 2 m c², demonstrating Klein transmission via negative-energy hole states.
:::

To keep the equation first order in ∂_t (so that the continuity density stays quadratic in ψ without time derivatives) while restoring Lorentz symmetry between time and space, the Hamiltonian must also be first order in the momentum operator 𝐩̂ = −i ħ ∇. Dirac postulated the linear matrix Hamiltonian

i ħ ∂ψ/∂t = Ĥ_D ψ = (c 𝛂 · 𝐩̂ + β m c²) ψ = (c α₁ p̂_x + c α₂ p̂_y + c α₃ p̂_z + β m c²) ψ,  {#eq:dirac}

where α₁, α₂, α₃, and β are constant N × N Hermitian matrices independent of position and time, and ψ(𝐫, t) is an N-component column wave function (*Dirac spinor*).

Every component of a free Dirac spinor must still obey the relativistic energy–momentum relation, which requires the square of the Dirac Hamiltonian to equal the Klein–Gordon operator:

Ĥ_D² = (c² 𝐩̂² + m² c⁴) I_N.

Let us square Ĥ_D explicitly, preserving the order of the non-commuting matrices α_j and β at every step:

Ĥ_D² = (c α₁ p̂_x + c α₂ p̂_y + c α₃ p̂_z + β m c²)(c α₁ p̂_x + c α₂ p̂_y + c α₃ p̂_z + β m c²).

Expand every term in the product and group coefficients of p̂_i², p̂_i p̂_j (i < j), p̂_i, and m² c⁴:

Ĥ_D² = c² ∑_{i=1}^3 α_i² p̂_i² + c² ∑_{i < j} (α_i α_j + α_j α_i) p̂_i p̂_j + m c³ ∑_{i=1}^3 (α_i β + β α_i) p̂_i + β² m² c⁴.

Compare this expression term by term with c² (p̂_x² + p̂_y² + p̂_z²) I + m² c⁴ I. For the identity to hold for all momenta 𝐩̂:
1. The coefficient of each p̂_i² requires α_i² = I (i = 1, 2, 3).
2. The coefficient of m² c⁴ requires β² = I.
3. The cross terms p̂_i p̂_j (i ≠ j) must vanish, requiring α_i α_j + α_j α_i = 0.
4. The linear momentum terms p̂_i must vanish, requiring α_i β + β α_i = 0.

Combining all four conditions produces the Clifford anticommutation algebra

{α_j, α_k} = 2 δ_{jk} I,   {α_j, β} = 0,   β² = I.  {#eq:clifford}

What is the smallest matrix dimension N that admits four Hermitian matrices obeying {{num:eq:clifford}}? Every step of the proof is purely algebraic:
- Because each matrix M ∈ {α₁, α₂, α₃, β} is Hermitian and satisfies M² = I, every eigenvalue λ of M obeys λ² = 1, so λ ∈ {+1, −1}.
- Each matrix is traceless. Using β² = I, the cyclic property of the trace tr(A B) = tr(B A), and α_j β = −β α_j:
  tr(α_j) = tr(α_j β²) = tr(β α_j β) = −tr(α_j β²) = −tr(α_j)   ⇒   tr(α_j) = 0.
  Exchanging α_j and β proves tr(β) = 0 identically.
- Because the sum of the eigenvalues equals zero and every eigenvalue is +1 or −1, there must be equally many +1 and −1 eigenvalues, forcing the dimension N to be even (N = 2, 4, 6, …).
- Can N = 2 work? Every traceless Hermitian 2 × 2 matrix is a real linear combination of the three Pauli matrices σ_x, σ_y, σ_z from Chapter 35. Those three matrices span the entire three-dimensional space of traceless Hermitian 2 × 2 matrices, leaving no room for a fourth linearly independent matrix that anticommutes with all three! (In 1 + 1 spacetime dimensions, only α_x and β are needed, so N = 2 suffices with α_x = σ_x, β = σ_z.)

In 3 + 1 spacetime dimensions, therefore, the minimal dimension is N = 4. Writing 4 × 4 matrices in 2 × 2 block form using the 2 × 2 identity I₂ and Pauli matrices 𝛔 yields the standard Dirac–Pauli representation:

α_j = ((0, σ_j), (σ_j, 0)),   β = ((I₂, 0), (0, −I₂)).  {#eq:dirac-matrices}

Check {{num:eq:clifford}} directly by 2 × 2 block multiplication:

α_j α_k + α_k α_j = ((σ_j σ_k + σ_k σ_j, 0), (0, σ_j σ_k + σ_k σ_j)) = ((2 δ_{jk} I₂, 0), (0, 2 δ_{jk} I₂)) = 2 δ_{jk} I₄,

α_j β + β α_j = ((0, −σ_j), (σ_j, 0)) + ((0, σ_j), (−σ_j, 0)) = 0,

β² = ((I₂², 0), (0, (−I₂)²)) = I₄.

Does the Dirac equation cure the indefinite probability density? Multiply {{num:eq:dirac}} on the left by ψ†, take the Hermitian conjugate −i ħ ∂_t ψ† = ψ† (−c 𝛂 · 𝐩̂_← + β m c²) and multiply on the right by ψ, and subtract. Using 𝛂† = 𝛂 and β† = β, the mass terms cancel and the gradient terms combine by the product rule into the continuity equation

∂_t (ψ† ψ) + ∇ · (c ψ† 𝛂 ψ) = 0,

yielding a strictly non-negative probability density ρ_D = ψ† ψ = |ψ₁|² + |ψ₂|² + |ψ₃|² + |ψ₄|² ≥ 0 and probability current 𝐉_D = c ψ† 𝛂 ψ.

Even more remarkably, the four components of ψ encode both electron spin ½ and the electron's antiparticle. Coupling {{num:eq:dirac}} minimally to an electromagnetic field (Φ, 𝐀) turns out to predict the anomalous factor g = 2 of Chapter 35 without any adjustable constant.

::: proof Derivation of the Pauli equation and g = 2 from minimal coupling
Introduce an electromagnetic field (Φ, 𝐀) into {{num:eq:dirac}} by the gauge-invariant minimal-coupling replacements i ħ ∂_t → i ħ ∂_t − q Φ and 𝐩̂ → 𝛑̂ = 𝐩̂ − q 𝐀 (where q = −e for an electron):

i ħ ∂ψ/∂t = [c 𝛂 · 𝛑̂ + β m c² + q Φ] ψ.

Decompose the four-component Dirac spinor into an upper two-component spinor φ and a lower two-component spinor χ, and look for a stationary state of total relativistic energy E = m c² + E' (where E' is the non-relativistic energy, |E'| ≪ m c², and |q Φ| ≪ m c²):

ψ(𝐫, t) = exp(−i E t / ħ) (φ(𝐫), χ(𝐫))ᵀ.

Substitute the block matrices {{num:eq:dirac-matrices}} into the stationary equation (E − q Φ) ψ = (c 𝛂 · 𝛑̂ + β m c²) ψ to separate the upper and lower 2-spinor blocks:

(m c² + E' − q Φ) φ = c (𝛔 · 𝛑̂) χ + m c² φ,

(m c² + E' − q Φ) χ = c (𝛔 · 𝛑̂) φ − m c² χ.

Cancel m c² on the first line and collect 2 m c² on the second line:

(E' − q Φ) φ = c (𝛔 · 𝛑̂) χ,  {#eq:dirac-upper}

(2 m c² + E' − q Φ) χ = c (𝛔 · 𝛑̂) φ.  {#eq:dirac-lower}

Solve {{num:eq:dirac-lower}} for the small lower component χ. Since |E' − q Φ| ≪ 2 m c², divide by 2 m c² to leading order in v / c:

χ = [c (𝛔 · 𝛑̂) / (2 m c² + E' − q Φ)] φ ≈ [(𝛔 · 𝛑̂) / (2 m c)] φ.

Notice that χ is suppressed relative to the large component φ by a factor of order p / (m c) ~ v / c. Substitute this expression for χ directly into {{num:eq:dirac-upper}}:

(E' − q Φ) φ = [c (𝛔 · 𝛑̂)] · [(𝛔 · 𝛑̂) / (2 m c)] φ = [(𝛔 · 𝛑̂)² / (2 m)] φ.

Now expand the operator square (𝛔 · 𝛑̂)² line by line. Do not assume that components of 𝛑̂ commute! Using the Pauli product identity σ_j σ_k = δ_{jk} I + i ε_{jkl} σ_l from {{ref:ch:35}}:

(𝛔 · 𝛑̂)² = ∑_{j,k} σ_j σ_k π̂_j π̂_k = ∑_{j,k} δ_{jk} π̂_j π̂_k I + i ∑_{j,k,l} ε_{jkl} σ_l π̂_j π̂_k.

The first sum is simply 𝛑̂² I. In the second sum, split π̂_j π̂_k into its symmetric and antisymmetric parts: ½ {π̂_j, π̂_k} + ½ [π̂_j, π̂_k]. Because ε_{jkl} is antisymmetric under j ↔ k, the symmetric part cancels identically, leaving

(𝛔 · 𝛑̂)² = 𝛑̂² + ½ i ∑_{j,k,l} ε_{jkl} σ_l [π̂_j, π̂_k].

Compute the commutator [π̂_j, π̂_k] acting on an arbitrary test spinor φ using π̂_j = −i ħ ∂_j − q A_j:

[π̂_j, π̂_k] φ = (−i ħ ∂_j − q A_j)(−i ħ ∂_k φ − q A_k φ) − (−i ħ ∂_k − q A_k)(−i ħ ∂_j φ − q A_j φ).

The second-derivative terms −ħ² ∂_j ∂_k φ and −ħ² ∂_k ∂_j φ cancel, the quadratic potential terms q² A_j A_k φ cancel, and the terms where ∂ hits φ (i ħ q A_k ∂_j φ + i ħ q A_j ∂_k φ) are symmetric in (j, k) and cancel too. Only the terms where ∂_j acts on A_k and ∂_k acts on A_j survive:

[π̂_j, π̂_k] φ = i ħ q (∂_j A_k − ∂_k A_j) φ.

Recognize the curl of the vector potential, (∇ × 𝐀)_m = B_m, which satisfies ∂_j A_k − ∂_k A_j = ∑_m ε_{jkm} B_m:

[π̂_j, π̂_k] = i ħ q ∑_m ε_{jkm} B_m.

Substitute this back into (𝛔 · 𝛑̂)² and apply the Levi–Civita contraction identity ∑_{j,k} ε_{jkl} ε_{jkm} = 2 δ_{lm}:

(𝛔 · 𝛑̂)² = 𝛑̂² + ½ i (i ħ q) ∑_{j,k,l,m} ε_{jkl} ε_{jkm} σ_l B_m = 𝛑̂² − ½ ħ q ∑_{l,m} (2 δ_{lm}) σ_l B_m = 𝛑̂² − q ħ (𝛔 · 𝐁).

Dividing by 2 m and moving q Φ back to the right-hand side yields the complete Pauli equation for the two-component electron spinor φ:

E' φ = [(𝐩̂ − q 𝐀)² / (2 m) + q Φ − (q ħ / (2 m)) (𝛔 · 𝐁)] φ.  {#eq:pauli-limit}

Comparing the magnetic interaction term −(q ħ / (2 m)) (𝛔 · 𝐁) = −2 (q / (2 m)) (𝐒̂ · 𝐁) against the general dipole energy −g (q / (2 m)) (𝐒̂ · 𝐁) establishes g = 2 directly from Lorentz invariance and minimal gauge coupling, without a single fitted constant.
:::

::: proof Manifest Lorentz covariance of the Dirac equation and conserved 4-current
Multiply {{num:eq:dirac}} on the left by β / c and define the four Dirac gamma matrices γ⁰ = β and γ^k = β α_k (k = 1, 2, 3), which obey the covariant Clifford anticommutation algebra {γ^μ, γ^ν} = 2 η^{μν} I₄ with Minkowski metric η = diag(+1, −1, −1, −1). The Dirac equation condenses into the manifestly covariant form

(i ħ γ^μ ∂_μ − m c) ψ(x) = 0.  {#eq:dirac-covariant}

Under an infinitesimal proper Lorentz transformation x'^μ = Λ^μ_ν x^ν = (δ^μ_ν + ω^μ_ν) x^ν (with antisymmetric parameters ω_{μν} = −ω_{νμ}), the spinor transforms as ψ'(x') = S(Λ) ψ(x). Requiring (i ħ γ^μ ∂'_μ − m c) ψ'(x') = 0 for every solution of {{num:eq:dirac-covariant}} forces S(Λ) to satisfy the intertwining condition

S(Λ)⁻¹ γ^μ S(Λ) = Λ^μ_ν γ^ν.

Define the six spinor Lorentz generators Σ^{μν} = (i / 4) [γ^μ, γ^ν] and set S(Λ) = exp(−(i / 2) ω_{ρσ} Σ^{ρσ}) = I − (i / 2) ω_{ρσ} Σ^{ρσ} + O(ω²). Expand S⁻¹ γ^μ S to first order in ω:

S⁻¹ γ^μ S = γ^μ + (i / 2) ω_{ρσ} [Σ^{ρσ}, γ^μ] + O(ω²).

Using the Clifford algebra {γ^α, γ^β} = 2 η^{αβ} directly gives the commutator [γ^ρ γ^σ, γ^μ] = 2 η^{σμ} γ^ρ − 2 η^{ρμ} γ^σ, hence

[Σ^{ρσ}, γ^μ] = i (η^{σμ} γ^ρ − η^{ρμ} γ^σ).

Contracting with (i / 2) ω_{ρσ} (using ω_{ρσ} = −ω_{σρ}) produces

S⁻¹ γ^μ S = γ^μ + ½ ω_{ρσ} (η^{ρμ} γ^σ − η^{σμ} γ^ρ) = γ^μ + ω^μ_ν γ^ν = Λ^μ_ν γ^ν,

proving that {{num:eq:dirac-covariant}} is strictly Lorentz invariant in every inertial frame! Finally, define the Dirac adjoint ψ̄ = ψ† γ⁰ (which transforms as ψ̄' = ψ̄ S⁻¹ because γ⁰ (Σ^{μν})† γ⁰ = Σ^{μν}). Taking the Hermitian conjugate of {{num:eq:dirac-covariant}} yields ψ̄ (i ħ ∂_μ^{←} γ^μ + m c) = 0; subtracting it from {{num:eq:dirac-covariant}} multiplied on the left by ψ̄ eliminates m c and proves exact conservation of the Lorentz four-current j^μ = c ψ̄ γ^μ ψ:

∂_μ (ψ̄ γ^μ ψ) = (∂_μ ψ̄) γ^μ ψ + ψ̄ γ^μ (∂_μ ψ) = (i m c / ħ) ψ̄ ψ − (i m c / ħ) ψ̄ ψ = 0.
:::

What of the negative-energy solutions E = −√(p² c² + m² c⁴) that still inhabit the lower two components of the four-spinor? Dirac initially pictured all negative-energy states as filled (the "Dirac sea"), so that a hole left behind when a negative-energy electron is promoted to positive energy behaves as a particle of identical mass m_e and opposite charge +e—the *positron*, discovered by Carl Anderson in cloud-chamber cosmic-ray tracks in 1932. Even before multiparticle creation enters, a sharp relativistic barrier exposes the breakdown of single-particle mechanics: when a positive-energy Dirac electron of energy E > m c² hits a one-dimensional electrostatic step V₀ > E + m c², its kinetic energy inside the barrier satisfies E − V₀ < −m c², matching directly onto propagating negative-energy states instead of decaying exponentially—*Klein tunnelling*, the wave-equation signature of electron–positron pair production in supercritical electric fields.

## Vacuum fluctuations: Casimir energy and the Lamb shift {#sec:vacuum}

Both the indefinite Klein–Gordon density and Klein pair creation reveal that relativistic quantum mechanics is intrinsically a many-particle theory: fields, rather than single particles, are the primary dynamical variables. Quantizing a free electromagnetic or scalar field turns every independent spatial normal mode 𝐤 into a quantum harmonic oscillator of angular frequency ω_k = c |𝐤| with energy eigenvalues E_{k,n} = ħ ω_k (n_k + ½). Even in the vacuum state |0⟩ where every occupation number n_k = 0, every mode retains a non-zero zero-point energy ½ ħ ω_k.

::: proof Canonical quantization of the free scalar Klein–Gordon field
Take the real scalar Klein–Gordon Lagrangian density L = ½ (c⁻² (∂_t φ)² − |∇φ|² − (m c / ħ)² φ²) with conjugate field momentum π(𝐱, t) = ∂L / ∂(∂_t φ) = c⁻² ∂_t φ and Hamiltonian

H = ∫ [½ c² π² + ½ |∇φ|² + ½ (m c / ħ)² φ²] d³x.

Promote φ(𝐱, t) and π(𝐱, t) to Hermitian operators obeying the equal-time canonical commutation relations

[φ̂(𝐱, t), π̂(𝐲, t)] = i ħ δ³(𝐱 − 𝐲),   [φ̂(𝐱, t), φ̂(𝐲, t)] = [π̂(𝐱, t), π̂(𝐲, t)] = 0.

Expand both fields in plane-wave Fourier modes with dispersion ω_k = √(c² k² + (m c² / ħ)²):

φ̂(𝐱, t) = ∫ [d³k / (2π)^{3/2}] √(ħ c² / (2 ω_k)) [a(𝐤) e^{i(𝐤·𝐱 − ω_k t)} + a†(𝐤) e^{−i(𝐤·𝐱 − ω_k t)}],

π̂(𝐱, t) = (−i / c²) ∫ [d³k / (2π)^{3/2}] √(ħ c² ω_k / 2) [a(𝐤) e^{i(𝐤·𝐱 − ω_k t)} − a†(𝐤) e^{−i(𝐤·𝐱 − ω_k t)}].

Inverting the Fourier integrals shows that the equal-time commutators are equivalent to the bosonic creation/annihilation algebra

[a(𝐤), a†(𝐤')] = δ³(𝐤 − 𝐤'),   [a(𝐤), a(𝐤')] = [a†(𝐤), a†(𝐤')] = 0.

Substituting the mode expansions into H and using ∫ e^{i(𝐤 + 𝐤')·𝐱} d³x = (2π)³ δ³(𝐤 + 𝐤') cancels all oscillating terms e^{±2 i ω_k t} identically, leaving

Ĥ = ∫ d³k ħ ω_k [½ (a†(𝐤) a(𝐤) + a(𝐤) a†(𝐤))] = ∫ d³k ħ ω_k [a†(𝐤) a(𝐤) + ½ δ³(0)],

where each discrete mode inside a box of volume V carries occupation number N(𝐤) = a†(𝐤) a(𝐤) (creating indistinguishable spin-0 quanta of energy ħ ω_k and momentum ħ 𝐤) plus the unavoidable vacuum zero-point energy ½ ħ ω_k!
:::

Summing ½ ħ ω_k over all modes in unbounded space diverges to infinity. In 1948, Hendrik Casimir asked a sharp operational question: what happens to the *difference* in zero-point energy when two parallel uncharged conducting plates are brought to a finite separation L inside a large cavity of total length D ≫ L? Conducting boundaries quantize the allowed standing-wave modes between the plates, shifting the discrete mode sum relative to the continuous unconfined spectrum. Although both bare sums diverge, their difference is finite, measurable, and completely independent of the high-frequency cutoff at which real metals turn transparent.

Work out the one-dimensional prototype first—a massless scalar field confined between two Dirichlet walls at x = 0 and x = L (φ(0) = φ(L) = 0)—where the standing-wave frequencies are ω_n = n π c / L for n = 1, 2, 3, …. The bare vacuum energy is the divergent sum

E_bare(L) = ∑_{n=1}^∞ ½ ħ ω_n = [π ħ c / (2 L)] ∑_{n=1}^∞ n.

To regularize the ultraviolet divergence physically, recall that any real mirror ceases to reflect above its plasma frequency Λ. Suppress modes above ω ~ Λ smoothly with an exponential regulator exp(−ω_n / Λ) = exp(−ε n), where the dimensionless cutoff parameter is

ε = π c / (L Λ) > 0.

::: proof Regulated one-dimensional Casimir energy by geometric series and Euler–Maclaurin
Define the regulated mode sum S(ε) = ∑_{n=1}^∞ n e^{−ε n}. Evaluate S(ε) in two independent ways.

Method 1: Geometric series differentiation. Start from the convergent geometric series for ε > 0:

G(ε) = ∑_{n=1}^∞ e^{−ε n} = e^{−ε} / (1 − e^{−ε}) = 1 / (e^ε − 1).

Differentiate both sides with respect to −ε:

S(ε) = −dG/dε = e^ε / (e^ε − 1)² = 1 / [4 sinh²(ε / 2)].

Expand sinh(ε / 2) = (ε / 2) + (1 / 6)(ε / 2)³ + (1 / 120)(ε / 2)⁵ + … = (ε / 2) [1 + ε² / 24 + ε⁴ / 1920 + O(ε⁶)]. Squaring gives

4 sinh²(ε / 2) = ε² [1 + ε² / 12 + ε⁴ / 360 + O(ε⁶)].

Inverting by (1 + u)⁻¹ = 1 − u + u² − … with u = ε² / 12 + ε⁴ / 360 yields

S(ε) = (1 / ε²) [1 − ε² / 12 + (1 / 144 − 1 / 360) ε⁴ + O(ε⁶)] = 1 / ε² − 1 / 12 + ε² / 240 + O(ε⁴).

Method 2: Euler–Maclaurin summation formula. For any smooth function f(x) decaying with all its derivatives as x → ∞, the difference between discrete sum and continuous integral is governed by the Bernoulli numbers B₂ = 1 / 6, B₄ = −1 / 30:

∑_{n=0}^∞ f(n) − ∫_0^∞ f(x) dx = ½ f(0) − (B₂ / 2!) f'(0) − (B₄ / 4!) f'''(0) − ….  {#eq:euler-maclaurin}

Set f(x) = x e^{−ε x}. Compute its value and derivatives at x = 0 explicitly:
- f(0) = 0;
- f'(x) = (1 − ε x) e^{−ε x} ⇒ f'(0) = 1;
- f''(x) = (−2 ε + ε² x) e^{−ε x} ⇒ f''(0) = −2 ε;
- f'''(x) = (3 ε² − ε³ x) e^{−ε x} ⇒ f'''(0) = 3 ε².

Also compute the continuum integral directly by integration by parts:

∫_0^∞ x e^{−ε x} dx = [−(x / ε) e^{−ε x}]_0^∞ + (1 / ε) ∫_0^∞ e^{−ε x} dx = 1 / ε².

Plugging these into {{num:eq:euler-maclaurin}} reproduces the exact same Laurent expansion term by term:

S(ε) − 1 / ε² = 0 − [(1 / 6) / 2](1) − [(−1 / 30) / 24](3 ε²) + O(ε⁴) = −1 / 12 + ε² / 240 + O(ε⁴).

Now multiply S(ε) by π ħ c / (2 L) and substitute ε = π c / (L Λ):

E_reg(L) = [π ħ c / (2 L)] (L² Λ² / (π² c²) − 1 / 12 + O(L⁻² Λ⁻²)) = [ħ Λ² / (2 π c)] L − π ħ c / (24 L) + O(Λ⁻²).

Look at the divergent first term: [ħ Λ² / (2 π c)] L is strictly proportional to the chamber length L—it is simply a uniform bulk vacuum energy density u_vac = ħ Λ² / (2 π c) filling space regardless of where the plate sits! If the movable plate divides a large box of fixed length D into two chambers of lengths L and D − L, the total regulated energy is

E_total(L) = E_reg(L) + E_reg(D − L) = u_vac [L + (D − L)] − π ħ c / (24 L) − π ħ c / [24 (D − L)] + O(Λ⁻²).

The divergent bulk energy u_vac D is completely independent of L and cancels identically when differentiating with respect to L (or subtracting the unconfined continuum integral). Taking D → ∞ and then removing the regulator Λ → ∞ (ε → 0⁺) leaves the finite, universal one-dimensional Casimir energy and attractive force:

E_Cas(L) = −π ħ c / (24 L),   F_Cas(L) = −dE_Cas/dL = −π ħ c / (24 L²).
:::

Now carry the identical Euler–Maclaurin procedure to three dimensions for the quantized electromagnetic field between two parallel conducting plates of area A separated by distance L. The wavevector decomposes into a continuous two-dimensional vector 𝐤_⊥ parallel to the plates and a quantized perpendicular component k_z = n π / L (n = 0, 1, 2, …). Every mode with n ≥ 1 admits two independent transverse polarizations (TE and TM), whereas the n = 0 mode permits only one polarization (TM, since the tangential electric field must vanish on the plates). Integrating over the continuous 2D density of states A d²k_⊥ / (2 π)² = (A / (2 π)) k_⊥ dk_⊥ with an exponential cutoff exp(−ε √(k_⊥² + (n π / L)²)) gives

E_reg / A = [ħ c / (2 π)] [½ f(0) + ∑_{n=1}^∞ f(n)],   f(n) = ∫_0^∞ k_⊥ √(k_⊥² + (n π / L)²) exp(−ε √(k_⊥² + (n π / L)²)) dk_⊥.

Change variables to u = √(k_⊥² + (n π / L)²) so u du = k_⊥ dk_⊥ and the lower limit becomes u = n π / L:

f(x) = ∫_{x π / L}^∞ u² e^{−ε u} du.

Notice that the single polarization of the n = 0 mode supplies the exact ½ f(0) trapezoidal endpoint weight of the Euler–Maclaurin formula {{num:eq:euler-maclaurin}}! Differentiate f(x) by the fundamental theorem of calculus:

f'(x) = −(π / L) (x π / L)² e^{−ε x π / L} = −(π / L)³ x² e^{−ε x π / L},

which vanishes at x = 0 (f'(0) = 0). Differentiating twice more gives f''(0) = 0 and f'''(0) = −2 (π / L)³. Subtracting the continuum bulk integral ∫_0^∞ f(x) dx = 6 L / (π ε⁴) via {{num:eq:euler-maclaurin}} and sending ε → 0⁺ leaves only the B₄ term:

½ f(0) + ∑_{n=1}^∞ f(n) − ∫_0^∞ f(x) dx = −(B₄ / 4!) f'''(0) = −[(−1 / 30) / 24] [−2 (π / L)³] = −π³ / (360 L³).

Multiplying by ħ c / (2 π) delivers Casimir's (1948) celebrated three-dimensional energy per unit area and attractive pressure:

E_Cas / A = −π² ħ c / (720 L³),   P_Cas = −d(E_Cas / A)/dL = −π² ħ c / (240 L⁴).  {#eq:casimir-3d}

At a plate separation of L = 1.0 μm, evaluating {{num:eq:casimir-3d}} yields P_Cas = −1.300 mPa—small on everyday scales, yet rising as L⁻⁴ to 13 Pa at 100 nm, where Steven Lamoreaux (1997) and subsequent atomic-force-microscope experiments measured the Casimir attraction to within a few per cent.

Vacuum fluctuations of the quantized electromagnetic field also perturb bound atomic electrons. In the bare Dirac theory of hydrogen, the 2S_{1/2} and 2P_{1/2} states remain strictly degenerate. In 1947, Willis Lamb and Robert Retherford drove microwave transitions between them and discovered that 2S_{1/2} lies higher than 2P_{1/2} by roughly 1057.8 MHz—because zero-point electric field fluctuations jiggle the electron across a tiny smeared radius, weakening the singular 1 / r Coulomb attraction specifically for the s-wave state whose wave function peaks at the nucleus. Hans Bethe's non-relativistic renormalization estimate (1947) accounted for the shift within weeks; modern laser spectroscopy by Bezginov et al. (2019) measured 1 057 829.8 ± 3.2 kHz and used it to extract the proton root-mean-square charge radius r_p = 0.833 ± 0.010 fm.

Similarly, virtual photon emission and reabsorption at the electron–photon vertex modify the bare Dirac gyromagnetic ratio g = 2. In 1948, Julian Schwinger calculated the leading 1-loop radiative correction to the *anomalous magnetic moment* a_ℓ = (g − 2) / 2:

a_ℓ^{(1)} = α / (2 π) = 0.001 161 41.

For the heavier muon, higher-mass virtual particles contribute more strongly through hadronic vacuum polarization and electroweak loops. The Fermilab Muon g − 2 collaboration (Aguillard et al. 2023) measured a_μ = 0.001 165 920 55 ± 2.4 × 10⁻¹⁰ (0.20 ppm), separating Schwinger's 1-loop prediction by 1.9 × 10⁴ σ and testing quantum field theory to ten significant digits.

## Renormalization-group running: QED screening, QCD asymptotic freedom, and the Higgs {#sec:rg}

::: figure qcd-asymptotic-freedom
{{svg:ch36.qcd_running_coupling}}
Two-loop QCD running coupling αₛ(μ) integrated numerically from the Z-boson mass scale M_Z = 91.1876 GeV, showing asymptotic freedom at high energy and infrared growth toward the confinement scale.
:::

In classical electrodynamics, the elementary charge e is a fixed constant independent of the distance at which it is measured. In quantum field theory, the vacuum acts as a polarizable medium teeming with virtual particle–antiparticle pairs. Probing a bare charge at higher momentum transfer μ (shorter distance r ~ ħ / μ) penetrates closer inside its screening cloud and measures a scale-dependent *running coupling* α(μ).

The dependence of a coupling α on the renormalization scale μ is governed by the Callan–Symanzik renormalization-group differential equation. At one-loop order, every renormalizable gauge theory takes the universal quadratic form

dα / d(ln μ) = β_0 α²,  {#eq:rg-1loop}

where β_0 is a pure number fixed by the gauge group and the matter content active at scale μ. Let us solve {{num:eq:rg-1loop}} explicitly by separation of variables from a reference scale μ₀ where α(μ₀) is measured to an arbitrary scale μ. Divide both sides by α² and multiply by d(ln μ):

dα / α² = β_0 d(ln μ).

Integrate both sides from μ₀ to μ:

∫_{α(μ₀)}^{α(μ)} α'⁻² dα' = β_0 ∫_{μ₀}^{μ} d(ln μ').

Evaluating the elementary antiderivative ∫ α'⁻² dα' = −1 / α' yields

−1 / α(μ) + 1 / α(μ₀) = β_0 ln(μ / μ₀).

Rearrange for the inverse coupling 1 / α(μ) and then invert to obtain α(μ) explicitly:

1 / α(μ) = 1 / α(μ₀) − β_0 ln(μ / μ₀),  {#eq:rg-inv}

α(μ) = α(μ₀) / [1 − β_0 α(μ₀) ln(μ / μ₀)].  {#eq:rg-sol}

Everything about the high-energy and low-energy fate of a fundamental force hinges on the sign of β_0 in {{num:eq:rg-inv}} and {{num:eq:rg-sol}}.

- Quantum electrodynamics (U(1) gauge theory, β_0 > 0). In QED, photons carry zero electric charge, so only virtual charged fermion–antifermion pairs polarize the vacuum. For a single Dirac fermion of unit charge (such as the electron), the 1-loop vacuum polarization bubble yields β_0^{QED} = +2 / (3 π) > 0. Like dipoles in a classical dielectric, virtual e⁺e⁻ pairs align to screen the bare charge at long distances: as μ increases (probing shorter distances), −β_0 ln(μ / μ₀) is negative, so 1 / α(μ) decreases and α(μ) *grows*! Evaluating {{num:eq:rg-inv}} from μ₀ = m_e = 0.511 MeV (α⁻¹ = 137.036) up to the Z-boson mass M_Z = 91.188 GeV (ln(M_Z / m_e) = 12.092), the electron loop alone pulls α⁻¹ down by (2 / (3 π)) × 12.092 = 2.566 to 134.47; summing over all charged leptons and quarks active below M_Z (each weighted by Q_f² and colour factor N_c) drives α⁻¹(M_Z) all the way down to 127.93, confirmed directly in LEP electron–positron collisions. Conversely, at astronomically high energy μ_L = m_e exp(3 π / (2 α₀)) ~ 10²⁸⁰ GeV, the denominator in {{num:eq:rg-sol}} hits zero—the QED *Landau pole*—signalling that pure QED cannot remain complete to arbitrarily short distances.

- Quantum chromodynamics (SU(3) gauge theory, β_0 < 0). In strong interactions, gluons themselves carry colour charge and interact directly with one another through three-gluon and four-gluon vertices. A landmark calculation by David Gross, Frank Wilczek, and David Politzer (1973) showed that for an SU(N_c) gauge theory with n_f active quark flavours, the one-loop coefficient splits into two competing pieces:

β_0^{QCD} = −(11 N_c − 2 n_f) / (6 π) = −(33 − 2 n_f) / (6 π)   (for N_c = 3).

Here the −2 n_f piece is the familiar fermionic screening (identical in sign to QED), while the +11 N_c = +33 piece arises from the paramagnetic anti-screening of self-interacting spin-1 gluons. Because nature contains at most n_f = 6 quark flavours, 33 − 2 n_f ≥ 21 > 0 always! Consequently β_0^{QCD} < 0, flipping the sign in {{num:eq:rg-sol}}:

α_s(μ) = α_s(μ₀) / [1 + ((33 − 2 n_f) / (6 π)) α_s(μ₀) ln(μ / μ₀)].

As the energy scale μ → ∞, the denominator grows logarithmically and α_s(μ) → 0: quarks and gluons inside high-energy collisions behave almost as free particles—*asymptotic freedom*. Conversely, moving downward in energy toward the infrared scale

Λ_QCD = μ₀ exp(−6 π / [(33 − 2 n_f) α_s(μ₀)]),

the denominator hits zero and the coupling becomes strong: quarks are permanently bound inside colour-neutral hadrons (*confinement*).

To achieve sub-per-cent precision at collider energies, QCD running is carried to two loops in the MS-bar renormalization scheme, written in terms of the positive dimensionless coefficients b₀ = 11 − ⅔ n_f = (33 − 2 n_f) / 3 and b₁ = 102 − (38 / 3) n_f:

μ dα_s/dμ = −(b₀ / (2 π)) α_s² − (b₁ / (8 π²)) α_s³,   b₀ = 11 − ⅔ n_f,   b₁ = 102 − (38 / 3) n_f.  {#eq:qcd-rg}

::: example ch36-ex1 Running of the strong coupling from M_Z to 1 TeV
Take the FLAG 2024 lattice QCD world average α_s(M_Z) = 0.1183 ± 0.0007 at M_Z = 91.1876 GeV with n_f = 5 active quark flavours (u, d, s, c, b), so 33 − 2 n_f = 23 and b₀ = 23 / 3 = 7.6667.

1. One-loop prediction at μ = 1000 GeV (ln(1000 / 91.1876) = 2.3948):
   (b₀ / (2 π)) α_s(M_Z) ln(μ / M_Z) = (7.6667 / (2 π))(0.1183)(2.3948) = 0.3457.
   Hence α_s^{(1)}(1 TeV) = 0.1183 / (1 + 0.3457) = 0.087 91.
2. One-loop Landau scale Λ_QCD^{(5)}:
   6 π / (23 × 0.1183) = 18.8496 / 2.7209 = 6.9277,
   Λ_QCD^{(5)} = (91.1876 GeV) exp(−6.9277) = 0.0894 GeV = 89.4 MeV.
   (Matching across the bottom and charm thresholds and including two-loop terms shifts Λ_QCD to the familiar ~200 MeV hadron scale.)
3. Integrating the two-loop equation {{num:eq:qcd-rg}} numerically from M_Z to 1 TeV with b₁ = 102 − 190 / 3 = 116 / 3 = 38.667 yields α_s(1 TeV) = 0.087 0041, showing how asymptotic freedom steadily weakens the strong force at LHC collision energies.
:::

Near the ~200 MeV confinement scale where perturbation theory breaks down, QCD is solved non-perturbatively on a discrete four-dimensional Euclidean spacetime lattice using Kenneth Wilson's (1974) gauge-invariant plaquette action

S_W = β ∑_□ (1 − (1 / N_c) Re tr U_□),

where U_□ is the ordered product of SU(N_c) link matrices around an elementary square plaquette and β = 2 N_c / g_s². Monte Carlo importance sampling of exp(−S_W) reproduces the proton, neutron, and meson mass spectrum directly from quark masses and Λ_QCD.

## Non-Abelian gauge structure and electroweak unification {#sec:yang-mills-ew}

What unites QED, QCD, and the weak interaction into a single geometric principle is local phase invariance. Promoting global U(1) rotations to a compact non-Abelian Lie group G with Hermitian generators T^a satisfying [T^a, T^b] = i f^{abc} T^c and tr(T^a T^b) = ½ δ^{ab} introduces a matrix-valued gauge connection A_μ = A_μ^a T^a and the gauge-covariant derivative D_μ ψ = (∂_μ − i g A_μ) ψ. Its commutator measures the curvature of the internal symmetry bundle:

[D_μ, D_ν] ψ = −i g F_{μν} ψ   ⇒   F_{μν}^a = ∂_μ A_ν^a − ∂_ν A_μ^a + g f^{abc} A_μ^b A_ν^c,  {#eq:ym-curvature}

giving the Yang–Mills Lagrangian density L_YM = −¼ F_{μν}^a F^{a μν} + ψ̄ (i γ^μ D_μ − m) ψ.

::: proof Explicit derivation of the Yang–Mills field strength and gauge transformation
Apply D_μ = ∂_μ − i g A_μ twice to a smooth matter multiplet ψ(x) (with matrix A_μ = A_μ^a T^a):

D_μ (D_ν ψ) = (∂_μ − i g A_μ)(∂_ν ψ − i g A_ν ψ)
= ∂_μ ∂_ν ψ − i g (∂_μ A_ν) ψ − i g A_ν ∂_μ ψ − i g A_μ ∂_ν ψ − g² A_μ A_ν ψ.

Subtract the swapped expression D_ν (D_μ ψ). The symmetric terms ∂_μ ∂_ν ψ and −i g (A_ν ∂_μ ψ + A_μ ∂_ν ψ) cancel identically, leaving a purely multiplicative matrix operator (no derivatives acting on ψ!):

[D_μ, D_ν] ψ = [−i g (∂_μ A_ν − ∂_ν A_μ) − g² [A_μ, A_ν]] ψ.

Expand the matrix commutator using [T^b, T^c] = i f^{bca} T^a = i f^{abc} T^a (totally antisymmetric structure constants):

−g² [A_μ, A_ν] = −g² A_μ^b A_ν^c [T^b, T^c] = −i g² f^{abc} A_μ^b A_ν^c T^a.

Factor out −i g T^a to read off the exact non-Abelian curvature tensor {{num:eq:ym-curvature}}:

F_{μν}^a = ∂_μ A_ν^a − ∂_ν A_μ^a + g f^{abc} A_μ^b A_ν^c.

Under a local gauge rotation ψ(x) ↦ U(x) ψ(x) with U(x) ∈ G, demanding D_μ (U ψ) ↦ U (D_μ ψ) fixes the connection transformation A_μ ↦ U A_μ U⁻¹ + (i / g) U ∂_μ U⁻¹, under which the curvature transforms *covariantly* as F_{μν} ↦ U F_{μν} U⁻¹ so that the trace tr(F_{μν} F^{μν}) = ½ F_{μν}^a F^{a μν} is strictly gauge-invariant!
:::

Unlike Maxwell's linear vacuum (where f^{abc} = 0), the cubic and quartic gluon self-couplings inside F_{μν}^a F^{a μν} drive the antiscreening behind asymptotic freedom.

::: proof Electroweak gauge-boson masses from spontaneous symmetry breaking
Couple a complex scalar Higgs doublet Φ (hypercharge Y = ½) to an SU(2)_L × U(1)_Y gauge field (W_μ^a, B_μ) via D_μ Φ = (∂_μ − i g W_μ^a τ^a / 2 − i g' Y B_μ) Φ and potential V(Φ) = −μ_H² Φ† Φ + λ_H (Φ† Φ)². Minimizing V sets Φ† Φ = v² / 2 with v = √(μ_H² / λ_H) ≈ 246.22 GeV (determined from the Fermi muon-decay constant G_F = (√2 v²)⁻¹). Choosing unitary gauge Φ(x) = (0, (v + h(x)) / √2)ᵀ and evaluating |D_μ Φ|² at the vacuum expectation value Φ₀ = (0, v / √2)ᵀ yields

D_μ Φ₀ = −(i v / (2 √2)) (g (W_μ¹ − i W_μ²), −g W_μ³ + g' B_μ)ᵀ,

|D_μ Φ₀|² = (g² v² / 4) W_μ⁺ W^{− μ} + (v² / 8) (g W_μ³ − g' B_μ)²,

where W_μ^± = (W_μ¹ ∓ i W_μ²) / √2. Defining the Weinberg mixing angle tan θ_W = g' / g rotates (W_μ³, B_μ) into the massive neutral boson Z_μ = cos θ_W W_μ³ − sin θ_W B_μ and the orthogonal massless photon A_μ = sin θ_W W_μ³ + cos θ_W B_μ, fixing the exact tree-level masses

m_W = ½ g v,   m_Z = ½ √(g² + g'²) v = m_W / cos θ_W,   m_γ = 0,   e = g sin θ_W.  {#eq:ew-masses}

With CERN's measured masses m_W = 80.377 GeV and m_Z = 91.1876 GeV, sin² θ_W = 1 − (m_W / m_Z)² = 0.2230 (shifted to 0.2312 at the Z pole by radiative electroweak loops). Expanding V((v + h)/√2) identifies m_H² = 2 λ_H v², so the 2012 LHC mass m_H = 125.20 ± 0.11 GeV (PDG 2024) fixes the tree-level quartic self-coupling directly to

λ_H = m_H² / (2 v²) = (125.20)² / [2 × (246.22)²] = 0.129 28.
:::

::: figure wilson-plaquette-fig
{{svg:ch43.wilson_plaquette_curve}}
Exact 2D U(1) Wilson lattice mean plaquette ⟨Re U_p⟩ = I₁(β)/I₀(β) bridging the linear strong-coupling confining regime (β/2) smoothly into the weak-coupling perturbative regime (1 − 1/(2β)).
:::

::: sim
Six verified `.scene` programs and three general pure-Python solvers back this chapter: `worlds/fields/RELATIVISTIC_KG_PACKET.scene`, `worlds/fields/CASIMIR_VACUUM_MODES.scene`, `worlds/fields/U1_PLAQUETTE.scene`, `worlds/equations/QED_ALPHA_RUNNING.scene`, `worlds/equations/LAMB_SHIFT_PROTON_RADIUS.scene`, `worlds/equations/QCD_ALPHA_S_RUNNING.scene`, `worlds/equations/ELECTROWEAK_HIGGS_COUPLING.scene`, `worlds/frontier/FRONTIER_SU2_LATTICE_PLAQUETTE.scene`, and `worlds/frontier/FRONTIER_SU3_LATTICE_PLAQUETTE.scene`, cross-checked against `simulation/solvers/dirac.py`, `simulation/solvers/qft_rg.py`, `simulation/solvers/gauge_ensemble.py` (`u1`, `su2`, `su3`, `GaugeHiggsEnsemble`), and datasets `CASIMIR`, `BETHE_1947`, `LAMB_SHIFT_2019`, `MUON_G2_2023`, `FLAG_QCD_2024`, and `HIGGS_LHC`.
:::

From a single requirement—that physical laws remain invariant under local transformations of spinors and internal symmetry phases—the entire Standard Model of electromagnetic, weak, and strong forces crystallizes into place, tested from the Lamb shift's kilohertz precision to the running of α_s at 1 TeV. Yet every particle created in those high-energy collisions also played out on the grandest stage imaginable: the hot, dense, expanding universe of the first three minutes. Chapter 38 lifts these quantum and nuclear laws to cosmic scales, from stellar degeneracy to the acoustic peaks frozen into the microwave sky.

## Problems

::: problem ch36-p1 estimate
Verify from {{num:eq:qcd-rg}} at one loop that α_s(μ) = α_s(μ₀) / [1 + (b₀ / (2 π)) α_s(μ₀) ln(μ / μ₀)], find the 1-loop Landau scale Λ_QCD for n_f = 5 and α_s(M_Z) = 0.1183, and determine the maximum number of quark flavours n_f for which SU(3) QCD retains asymptotic freedom.
:::

::: problem ch36-p2 derivation
Solve the 1 + 1D Dirac step-potential matching problem (with α_x = σ_x, β = σ_z) for an electron of energy E > m c² hitting a potential barrier V₀ > E + m c². Match both spinor components continuously at x = 0 and prove that the transmitted current is non-zero with transmission coefficient T = 4 r / (1 + r)² where r = √([(V₀ − E + m c²)(E + m c²)] / [(V₀ − E − m c²)(E − m c²)]).
:::

::: problem ch36-p3 derivation
Compute the exact strong-coupling (small β) expectation value of the mean plaquette ⟨(1 / 3) Re tr U_□⟩ in 2D SU(3) Wilson lattice gauge theory to O(β²) by integrating over the Haar measure of SU(3), obtaining β / 18 + β² / 216.
:::

## Notes and references

- P. A. M. Dirac, "The Quantum Theory of the Electron", *Proc. R. Soc. A* 117, 610–624 (1928); C. D. Anderson, *Phys. Rev.* 43, 491–494 (1933).
- H. B. G. Casimir, *Proc. K. Ned. Akad. Wet.* 51, 793–795 (1948); S. K. Lamoreaux, *Phys. Rev. Lett.* 78, 5–8 (1997).
- D. J. Gross and F. Wilczek, *Phys. Rev. Lett.* 30, 1343–1346 (1973); H. D. Politzer, *Phys. Rev. Lett.* 30, 1346–1349 (1973).
- N. Bezginov et al., *Science* 365, 1007–1012 (2019); D. P. Aguillard et al., *Phys. Rev. Lett.* 131, 161802 (2023).
- Y. Aoki et al. (FLAG Review 2024), arXiv:2411.04268; S. Navas et al. (PDG 2024), *Phys. Rev. D* 110, 030001 (2024).
