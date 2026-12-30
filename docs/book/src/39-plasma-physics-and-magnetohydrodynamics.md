# Plasma physics and magnetohydrodynamics

When a gas is heated until thermal collisions strip electrons from atoms, long-range Coulomb interactions replace short-range binary impacts. Every charge simultaneously interacts with thousands of neighbors, and moving currents generate magnetic fields that steer the charges in return. Two complementary descriptions govern this fourth state of matter: kinetic theory (the Vlasov–Poisson equation in six-dimensional phase space), which captures wave–particle resonance and collisionless damping, and magnetohydrodynamics (MHD), which treats the conducting fluid and magnetic field as one coupled continuum.

## Debye shielding and the plasma frequency {#sec:debye}

Place a test charge +Q inside a quasineutral electron–ion plasma of mean number density n₀ and electron temperature T. In thermal equilibrium the mobile electrons follow a Boltzmann distribution n_e(𝐫) = n₀ exp(+e φ(𝐫) / (k_B T)), while heavier ions remain nearly uniform at n₀. Expanding the exponential for e|φ| ≪ k_B T and substituting into Poisson's equation ∇²φ = −(e/ε₀)(n₀ − n_e) − (Q/ε₀) δ³(𝐫) yields the screened Helmholtz equation

(∇² − λ_D⁻²) φ(𝐫) = −(Q / ε₀) δ³(𝐫),   λ_D = √(ε₀ k_B T / (n₀ e²)).  {#eq:debye}

Its spherically symmetric decaying solution is the Yukawa-screened potential φ(r) = (Q / (4π ε₀ r)) exp(−r / λ_D). Beyond one *Debye length* λ_D, the surrounding electron cloud neutralizes the test charge. Collective plasma behavior requires many particles inside one Debye sphere, N_D = (4π/3) n₀ λ_D³ ≫ 1.

If a slab of electrons is displaced rigidly by a small distance ξ relative to the fixed ion background, a restoring surface charge density σ = ±n₀ e ξ creates an electric field E = n₀ e ξ / ε₀. Newton's second law m_e d²ξ/dt² = −e E = −(n₀ e² / ε₀) ξ gives harmonic oscillations at the *electron plasma frequency*

ω_p = √(n₀ e² / (ε₀ m_e)),  {#eq:plasma-freq}

related to the electron thermal speed v_th = √(k_B T / m_e) by the exact identity v_th = ω_p λ_D.

## The Vlasov–Poisson equation and Landau damping {#sec:vlasov}

When N_D ≫ 1, binary collisions occur on a slow timescale compared to ω_p⁻¹, and the one-particle electron distribution function f(x, v, t) satisfies the collisionless *Vlasov–Poisson system* (in 1D1V with immobile neutralizing ion background n₀):

∂_t f + v ∂_x f − (e / m_e) E(x, t) ∂_v f = 0,   ∂_x E = (e / ε₀) (n₀ − ∫ f(x, v, t) dv).  {#eq:vlasov}

Although {{num:eq:vlasov}} is strictly time-reversible and conserves both total energy and the fine-grained entropy −∫ f ln f dx dv, Lev Landau proved in 1946 that a macroscopic electrostatic wave E(x, t) decays exponentially even with zero collisions!

::: proof Linear dispersion relation and collisionless Landau damping
Perturb a spatially uniform equilibrium f₀(v) by f(x, v, t) = f₀(v) + δf(v) exp(i(k x − ω t)) and E(x, t) = E₁ exp(i(k x − ω t)). Linearizing {{num:eq:vlasov}} drops the quadratic term E₁ ∂_v δf and gives

−i(ω − k v) δf = (e / m_e) E₁ f₀'(v)   ⇒   δf(v) = (i e / m_e) E₁ f₀'(v) / (ω − k v).

Substitute δf into Poisson's equation i k E₁ = −(e / ε₀) ∫ δf dv and cancel E₁ to obtain the kinetic dielectric function ε(k, ω) = 0:

1 + (e² / (ε₀ m_e k)) ∫_{−∞}^{∞} [f₀'(v) / (ω − k v)] dv = 0.  {#eq:landau-disp}

Evaluating the initial-value Laplace transform moves the integration contour below the resonant pole v = ω / k (the Landau prescription). For weak damping |γ| ≪ ω_r, the Sokhotski–Plemelj identity 1/(ω − k v) = P.V.(1/(ω − k v)) − i π δ(ω − k v) separates real and imaginary parts. For a Maxwellian f₀(v) = n₀ (2π v_th²)⁻¹/² exp(−v² / (2 v_th²)) at long wavelengths k λ_D ≪ 1:
- Expanding the principal-value integral in powers of k v / ω gives the Bohm–Gross frequency ω_r² ≈ ω_p² (1 + 3 k² λ_D²).
- Setting Im ε(k, ω_r + i γ) = 0 gives the damping rate

γ = −√(π / 8) [ω_p / (k λ_D)³] exp(−1 / (2 k² λ_D²) − 3/2) < 0.  {#eq:landau-gamma}

Because f₀'(v) < 0 at the phase velocity v_φ = ω_r / k, slightly more electrons move slower than the wave (gaining energy from E) than faster than the wave (losing energy to E). Electrostatic energy transfers irreversibly into fine-scale filamentation of f(x, v, t) in velocity space. When f₀(v) instead has two counter-streaming beams (f₀' > 0 between peaks), γ switches sign and drives the *two-stream instability*.
:::

::: figure vlasov-landau-decay
{{svg:ch39.vlasov_landau_damping}}
Logarithmic electrostatic energy log₁₀ E_elec(t) computed directly by the 1D1V Cheng–Knorr Strang-split semi-Lagrangian Vlasov–Poisson solver, showing damped Langmuir oscillations at ω ≈ ω_p.
:::

## Ideal and resistive magnetohydrodynamics (MHD) {#sec:mhd}

On macroscopic scales L ≫ λ_D and slow timescales ω ≪ ω_p, summing the electron and ion fluid momentum equations produces *single-fluid MHD*. Combining mass continuity, momentum balance with the Lorentz force 𝐉 × 𝐁, Faraday's law ∂_t 𝐁 = −∇ × 𝐄, Ampère's law without displacement current ∇ × 𝐁 = μ₀ 𝐉, and resistive Ohm's law 𝐄 + 𝐯 × 𝐁 = η 𝐉 yields the coupled conservative MHD system:

∂_t ρ + ∇ · (ρ 𝐯) = 0,

∂_t (ρ 𝐯) + ∇ · [ρ 𝐯 𝐯 + (p + B²/(2μ₀)) I − 𝐁 𝐁 / μ₀] = 0,

∂_t 𝐁 = ∇ × (𝐯 × 𝐁) + (η / μ₀) ∇²𝐁,   ∇ · 𝐁 = 0.  {#eq:mhd}

In the ideal limit (η → 0), Alfvén's theorem guarantees that magnetic flux Φ_B = ∫_S 𝐁 · d𝐒 through any surface moving with the fluid is frozen in time: magnetic field lines behave like elastic strings of tension B²/μ₀ embedded in a fluid of density ρ. Perturbing a uniform field 𝐁₀ = B₀ 𝐱̂ transversely produces incompressible *Alfvén waves* propagating along 𝐁₀ at the exact phase speed

v_A = B₀ / √(μ₀ ρ₀).  {#eq:alfven}

Coupling magnetic pressure B²/(2μ₀) with gas compressibility c_s² = γ p₀ / ρ₀ splits magnetosonic waves into fast and slow branches with speeds v_{f,s}² = ½ [c_s² + v_A² ± √((c_s² + v_A²)² − 4 c_s² v_A² cos²θ)].

::: figure mhd-brio-wu
{{svg:ch39.mhd_brio_wu_shock}}
1D Brio–Wu magnetohydrodynamic shock tube solved by the conservative Rusanov finite-volume MHD solver (`MHD1D`), resolving the fast rarefaction, compound slow shock, contact discontinuity, and transverse magnetic field reversal Bᵧ(x).
:::

::: sim
Pure-Python plasma solvers `MHD1D` and `VlasovPoisson1D` live in `simulation/solvers/plasma.py`. Run `worlds/frontier/FRONTIER_PLASMA_MHD_ALFVEN.scene` to verify Alfvén wave energy conservation and resistive decay, and `worlds/frontier/FRONTIER_VLASOV_LANDAU_DAMPING.scene` for kinetic Landau damping in 1D1V phase space.
:::

## Problems

1. *(Estimate)* Compute λ_D, ω_p, and N_D for the solar corona (n₀ = 10¹⁵ m⁻³, T = 10⁶ K) and for a tokamak core (n₀ = 10²⁰ m⁻³, T = 10⁸ K).
2. *(Derivation)* Linearize the ideal MHD equations {{num:eq:mhd}} (η = 0) around uniform (ρ₀, p₀, 𝐁₀ = B₀ 𝐱̂, 𝐯₀ = 0) for a plane wave exp(i(k x − ω t)) and derive both the transverse Alfvén mode ω² = k² v_A² and the acoustic mode ω² = k² c_s².
3. *(Computational)* Switch `mode two_stream` in `VlasovPoisson1D` and measure the exponential growth rate of `electric_energy()` before nonlinear vortex trapping saturates the instability.
