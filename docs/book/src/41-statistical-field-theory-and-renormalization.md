# Statistical field theory and renormalization

Near a continuous phase transition—water at its critical point or iron at its Curie temperature—fluctuations correlate across every length scale from the atomic spacing a up to a diverging correlation length ξ ∼ |T − T_c|⁻ᵛ. Microscopic details wash out: fluids, uniaxial magnets, and binary alloys share identical critical exponents to four decimal places. This chapter derives that universality from the Ising transfer matrix, the coarse-grained Landau–Ginzburg–Wilson φ⁴ field theory, and Wilson's momentum-shell renormalization group.

## The Ising model and the transfer matrix {#sec:ising-transfer}

Assign a spin s_i ∈ {−1, +1} to every site i of a d-dimensional hypercubic lattice with ferromagnetic nearest-neighbor coupling J > 0 and external field h:

H[s] = −J ∑_{⟨i,j⟩} s_i s_j − h ∑_i s_i,   Z = ∑_s exp(−β H[s]).  {#eq:ising-ham}

In d = 1 on a periodic ring of N sites, the partition function factors exactly via a 2 × 2 *transfer matrix* T with entries T(s, s') = exp(β J s s' + ½ β h (s + s')):

Z_N = ∑_{s₁, …, s_N} T(s₁, s₂) T(s₂, s₃) … T(s_N, s₁) = tr(T^N) = λ₊^N + λ₋^N.

Diagonalizing T gives the two eigenvalues

λ_± = e^{β J} cosh(β h) ± √(e^{2 β J} sinh²(β h) + e^{−2 β J}).

At zero field (h = 0), λ₊ = 2 cosh(β J) and λ₋ = 2 sinh(β J). Because λ₊ > λ₋ strictly for every finite β > 0, the free energy per spin f = −(1/β) ln(2 cosh(β J)) is smooth for all T > 0: no phase transition occurs at finite temperature in 1D, and the spin–spin correlation decays exponentially with correlation length ξ = a / ln(coth(β J)).

In d = 2, Lars Onsager's exact solution (1944) proves a sharp second-order phase transition at sinh(2 β_c J) = 1 (β_c J = ½ ln(1 + √2) ≈ 0.440687), below which spontaneous magnetization grows with the exact non-mean-field critical exponent β_mag = ⅛:

⟨|M|⟩ = (1 − sinh⁻⁴(2 β J))^{1/8}   (β > β_c).  {#eq:onsager}

::: figure ising-onsager-mc
{{svg:ch41.ising_phase_transition}}
Spontaneous magnetization ⟨|M|⟩ of the 2D square-lattice Ising model: Onsager's exact thermodynamic limit {{num:eq:onsager}} compared against finite-size 10 × 10 Metropolis Monte Carlo runs from `LatticeFieldBridge`, showing finite-size rounding near β_c ≈ 0.441.
:::

## Coarse-graining to Landau–Ginzburg–Wilson φ⁴ theory {#sec:lgw}

Averaging spins over blocks of side b a (with a ≪ b a ≪ ξ) replaces discrete spins s_i by a smooth real order-parameter field φ(𝐱) weighted by the Euclidean action

S_E[φ] = ∫ d^d x [½ (∇φ)² + ½ r φ² + (u / 4!) φ⁴ − h φ],   Z = ∫ Dφ exp(−S_E[φ]).  {#eq:phi4-action}

Minimizing S_E for uniform φ (mean-field or saddle-point approximation) sets r φ + (u/6) φ³ = h. At h = 0, φ = 0 for r > 0 (disordered phase) and φ = ±√(−6 r / u) ∼ |r|^{1/2} for r < 0, predicting mean-field exponents β_MF = ½, γ_MF = 1, ν_MF = ½.

When does mean-field theory fail? Compare the variance of fluctuations ⟨(δφ)²⟩ integrated over one correlation volume ξ^d against the squared order parameter φ₀² ∼ |r| / u (the *Ginzburg criterion*). In Fourier space, the Gaussian two-point propagator is G(𝐪) = (q² + r)⁻¹, so integrating d^d q / (q² + ξ⁻²) up to q ∼ ξ⁻¹ gives ⟨(δφ)²⟩ ∼ ξ^{2 − d} ∼ |r|^{(d − 2)/2}. Fluctuations overwhelm the saddle point whenever

⟨(δφ)²⟩ / φ₀² ∼ u |r|^{(d − 4)/2} ≫ 1,

which diverges as r → 0 in every spatial dimension below the *upper critical dimension* d_c = 4. In d = 2 and d = 3, fluctuations renormalize every coupling and shift the critical exponents away from mean-field values.

## Wilson's momentum-shell renormalization group {#sec:wilson-rg}

Split the Fourier modes of φ(𝐪) with |𝐪| < Λ into slow modes φ_<(𝐪) (|𝐪| < Λ / b, b > 1) and fast modes φ_>(𝐪) (Λ / b < |𝐪| < Λ). Integrating out the fast modes and rescaling lengths 𝐱' = 𝐱 / b and fields φ'(𝐱') = b^{(d − 2 + η)/2} φ_<(𝐱) maps S_E[φ] to a new effective action with running couplings (r(b), u(b)).

::: proof One-loop RG flow equations and the Wilson–Fisher fixed point in d = 4 − ε
At tree level (dimensional scaling under 𝐱 → b 𝐱, φ → b^{−(d − 2)/2} φ), the couplings scale as r' = b² r and u' = b^{4 − d} u = b^ε u (where ε = 4 − d). Expanding exp(−S_int) to second order in u and contracting fast propagators G_>(𝐪) = (q² + r)⁻¹ across the thin momentum shell Λ / b < |𝐪| < Λ (with b = e^{δℓ}) produces one-loop tadpole and bubble diagrams with shell factor K_d = S_d / (2π)^d (where S_d is the area of the unit sphere in d dimensions):

dr / dℓ = 2 r + ½ K_d Λ^d u / (Λ² + r),

du / dℓ = ε u − (3 / 2) K_d Λ^d u² / (Λ² + r)².  {#eq:wilson-fisher}

Setting du/dℓ = 0 and dr/dℓ = 0 for small ε > 0 yields two fixed points:
1. The Gaussian fixed point (r* = 0, u* = 0), which is unstable along u for d < 4 (ε > 0).
2. The nontrivial *Wilson–Fisher fixed point* at u* = (2 ε / (3 K₄)) + O(ε²), r* = −(ε / 6) Λ² + O(ε²).

Linearizing {{num:eq:wilson-fisher}} around (r*, u*) gives the thermal eigenvalue y_t = 2 − ε / 3 + O(ε²) and therefore the correlation-length exponent

ν = 1 / y_t = ½ + ε / 12 + O(ε²).

At d = 3 (ε = 1), even this first-order expansion gives ν ≈ 0.583 (moving dramatically from mean-field 0.50 toward the high-precision value ν = 0.62997).
:::

::: sim
Euclidean lattice path-integral sampling (`FieldEnsemble`) lives in `simulation/solvers/field_ensemble.py` and the discrete-to-continuum Ising/RG bridge `LatticeFieldBridge` lives in `simulation/solvers/bridges.py`. Run `worlds/frontier/FRONTIER_EUCLIDEAN_PHI4_LATTICE.scene` and `worlds/frontier/FRONTIER_Z2_ISING_GAUGE_PLAQUETTE.scene` to measure lattice correlations and autocorrelation times directly.
:::

## Problems

1. *(Derivation)* For the 1D Ising ring in zero field, prove that the two-point correlation function obeys ⟨s_0 s_r⟩ = (λ₋ / λ₊)^r = (tanh(β J))^r in the thermodynamic limit N → ∞.
2. *(Derivation)* Verify that in d = 4 − ε the second eigenvalue of the linearized matrix of {{num:eq:wilson-fisher}} at the Wilson–Fisher fixed point is y_u = −ε + O(ε²), confirming that u is infrared-irrelevant there and explaining universality.
3. *(Computational)* Run `LatticeFieldBridge` at sizes L = 6, 10, 14 across β ∈ [0.35, 0.55] and observe the sharpening of ⟨|M|⟩ toward β_c = 0.4407 as L grows.
