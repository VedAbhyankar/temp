# Non-Abelian gauge theory and electroweak unification

Electromagnetism arises from requiring the Dirac Lagrangian to stay invariant under local U(1) phase rotations ψ(x) → exp(i q α(x)) ψ(x). In 1954 Chen-Ning Yang and Robert Mills promoted that phase group to a non-Abelian compact Lie group G (such as SU(2) or SU(3)), forcing gauge bosons to carry gauge charge and interact directly with themselves. Combined with spontaneous symmetry breaking (the Brout–Englert–Higgs mechanism), non-Abelian gauge theory accounts for both the short-range weak force (W±, Z⁰) and the confining strong force of quarks and gluons.

## Covariant derivatives and the Yang–Mills action {#sec:yang-mills}

Let a multiplet of matter fields ψ(x) transform in a representation of a compact Lie group G with Hermitian generators T^a satisfying [T^a, T^b] = i f^{abc} T^c and tr(T^a T^b) = ½ δ^{ab}. Under a local transformation U(x) = exp(i α^a(x) T^a), the ordinary derivative ∂_μ ψ picks up an inhomogeneous term (∂_μ U) ψ. Introducing a matrix-valued *gauge connection* A_μ(x) = A_μ^a(x) T^a defines the *gauge-covariant derivative*

D_μ ψ = (∂_μ − i g A_μ) ψ,  {#eq:cov-deriv}

which transforms covariantly (D'_μ ψ' = U D_μ ψ) if and only if the gauge field transforms as

A'_μ = U A_μ U† + (i / g) U (∂_μ U†).

The commutator of two covariant derivatives measures the curvature of the gauge bundle and defines the *Yang–Mills field-strength tensor* F_{μν} = F_{μν}^a T^a:

[D_μ, D_ν] ψ = −i g F_{μν} ψ   ⇒   F_{μν}^a = ∂_μ A_ν^a − ∂_ν A_μ^a + g f^{abc} A_μ^b A_ν^c.  {#eq:ym-curvature}

Because the transformed field strength F' = U F U† transforms homogeneously, the trace tr(F_{μν} F^{μν}) = ½ F_{μν}^a F^{a μν} is strictly gauge invariant and yields the *Yang–Mills Lagrangian density*

L_YM = −¼ F_{μν}^a F^{a μν} + ψ̄ (i γ^μ D_μ − m) ψ.  {#eq:ym-action}

Varying {{num:eq:ym-action}} with respect to A_ν^a produces the nonlinear Yang–Mills field equations D_μ F^{a μν} = ∂_μ F^{a μν} + g f^{abc} A_μ^b F^{c μν} = g J^{a ν}. Unlike Maxwell's linear vacuum equations (where f^{abc} = 0), the cubic and quartic self-couplings in F_{μν}^a F^{a μν} cause gluons to antiscreen color charge, reversing the sign of the beta function and producing asymptotic freedom (Chapter 36).

## Spontaneous symmetry breaking and the electroweak sector {#sec:higgs}

A bare mass term ½ m² A_μ^a A^{a μ} breaks local gauge invariance explicitly. Instead, couple a complex scalar doublet Φ to an SU(2)_L × U(1)_Y gauge field (W_μ^a, B_μ) via D_μ Φ = (∂_μ − i g W_μ^a τ^a / 2 − i g' Y B_μ) Φ and the Mexican-hat potential V(Φ) = −μ² Φ† Φ + λ (Φ† Φ)².

::: proof Generation of W± and Z⁰ masses and the massless photon
The potential V(Φ) reaches its minimum along the vacuum manifold Φ† Φ = v² / 2 with v = √(μ² / λ) ≈ 246 GeV. Choosing unitary gauge Φ(x) = (0, (v + h(x)) / √2)ᵀ (hypercharge Y = ½) and evaluating |D_μ Φ|² at the vacuum expectation value Φ₀ = (0, v / √2)ᵀ gives

D_μ Φ₀ = −(i v / (2 √2)) (g (W_μ¹ − i W_μ²), −g W_μ³ + g' B_μ)ᵀ.

Taking the squared norm |D_μ Φ₀|² yields the gauge-boson mass terms:

|D_μ Φ₀|² = (g² v² / 4) W_μ⁺ W^{− μ} + (v² / 8) (g W_μ³ − g' B_μ)²,

where W_μ^± = (W_μ¹ ∓ i W_μ²) / √2. Defining the Weinberg mixing angle tan θ_W = g' / g rotates (W_μ³, B_μ) into the massive neutral boson Z_μ = cos θ_W W_μ³ − sin θ_W B_μ and the orthogonal massless photon A_μ = sin θ_W W_μ³ + cos θ_W B_μ, yielding exact tree-level masses

m_W = ½ g v,   m_Z = ½ √(g² + g'²) v = m_W / cos θ_W,   m_γ = 0,   e = g sin θ_W.  {#eq:ew-masses}

Three of the four real components of the complex doublet Φ become the longitudinal polarizations of W⁺, W⁻, and Z⁰, while the remaining radial excitation h(x) is the physical Higgs boson of mass m_h = √(2 λ) v ≈ 125.1 GeV.
:::

## Wilson's lattice gauge action and confinement {#sec:wilson-lattice}

At low energies where α_s(μ) ∼ O(1), perturbation theory fails. In 1974 Kenneth Wilson formulated non-Abelian gauge theory non-perturbatively on a four-dimensional Euclidean lattice of spacing a by placing group-valued *link variables* U_μ(x) = exp(i a g A_μ(x)) ∈ G on every directed edge and defining the gauge-invariant *plaquette* U_{μν}(x) = U_μ(x) U_ν(x + a μ̂) U_μ†(x + a ν̂) U_ν†(x):

S_W[U] = β ∑_p (1 − (1 / N_c) Re tr U_p),   β = 2 N_c / g².  {#eq:wilson-action}

Expanding U_p = exp(i a² g F_{μν} + O(a³)) recovers the continuum Euclidean Yang–Mills action ¼ ∫ F_{μν}^a F^{a μν} d⁴x as a → 0. At strong coupling (small β), expanding exp(−S_W) around U_p = I proves that the expectation value of an R × T rectangular Wilson loop decays exponentially with its *area*, ⟨W(R, T)⟩ ∼ exp(−σ R T), establishing a linear confining static quark–antiquark potential V(R) = σ R.

::: figure wilson-plaquette-fig
{{svg:ch43.wilson_plaquette_curve}}
Exact 2D U(1) Wilson lattice mean plaquette ⟨Re U_p⟩ = I₁(β)/I₀(β) bridging the linear strong-coupling confining regime (β/2) smoothly into the weak-coupling perturbative regime (1 − 1/(2β)).
:::

::: sim
Pure-Python Metropolis lattice gauge samplers for U(1), Z(N), SU(2), SU(3), and Gauge–Higgs ensembles live in `simulation/solvers/gauge_ensemble.py`. Run `worlds/fields/U1_PLAQUETTE.scene`, `worlds/frontier/FRONTIER_SU2_LATTICE_PLAQUETTE.scene`, and `worlds/frontier/FRONTIER_SU3_LATTICE_PLAQUETTE.scene` to measure mean plaquettes with Sokal autocorrelation errors directly.
:::

## Problems

1. *(Derivation)* Verify directly from {{num:eq:ym-curvature}} that the Yang–Mills Bianchi identity D_λ F_{μν} + D_μ F_{νλ} + D_ν F_{λμ} = 0 follows from the Jacobi identity for covariant derivatives [D_λ, [D_μ, D_ν]] + cyclic = 0.
2. *(Estimate)* Using {{num:eq:ew-masses}} with m_W = 80.377 GeV and m_Z = 91.1876 GeV, compute sin² θ_W = 1 − (m_W / m_Z)² and compare with the precision Z-pole value 0.2312.
3. *(Computational)* Run `worlds/frontier/FRONTIER_SU3_LATTICE_PLAQUETTE.scene` and verify that the SU(3) average plaquette rises monotonically with coupling parameter β.
