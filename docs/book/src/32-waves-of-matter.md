# Waves of matter

In 1924 Louis de Broglie proposed that the relation E = h ν discovered for light quanta extends to massive particles through the covariant four-momentum identity p_μ = ħ k_μ, assigning every particle of momentum p a wavelength λ = h / p. Three years later, Clinton Davisson and Lester Germer directed a 54 eV beam of electrons onto a single nickel crystal of surface spacing d = 2.15 Å and observed a sharp diffraction peak at colatitude θ = 50°. Computing λ = h / √(2 m_e e V) = 1.67 Å gave d sin θ = 2.15 × sin 50° = 1.65 Å—a Bragg maximum of matter waves. The task then shifted from guessing wavelengths to finding the partial differential equation governing the complex wave amplitude ψ(x, t).

## The Schrödinger equation and probability conservation {#sec:schrodinger}

A non-relativistic free particle obeys the dispersion relation E = p² / (2 m), or ħ ω = ħ² k² / (2 m). Replacing ω → i ∂/∂t and k → −i ∇ and adding a real external potential V(x, t) yields the time-dependent Schrödinger equation:

i ħ ∂ψ/∂t = Ĥ ψ = [−(ħ² / 2 m) ∇² + V(x, t)] ψ.  {#eq:tdse}

Max Born (1926) interpreted ρ(x, t) = |ψ(x, t)|² as the probability density of locating the particle near x. For that interpretation to survive time evolution, the total norm ∫ |ψ|² d³x must remain identically unity.

::: proof Unitarity, probability current continuity, and Ehrenfest's theorem
Multiply {{num:eq:tdse}} by ψ*, subtract the complex conjugate of {{num:eq:tdse}} multiplied by ψ, and divide by i ħ. Because V(x, t) is real, the potential terms cancel identically:

∂(|ψ|²)/∂t + ∇ · J = 0,   J = (ħ / (2 m i)) (ψ* ∇ψ − ψ ∇ψ*) = (ħ / m) Im(ψ* ∇ψ).

Integrating over ℝ³ for ψ ∈ H²(ℝ³) gives (d/dt) ∫ |ψ|² d³x = 0: the evolution operator U(t) = exp(−i Ĥ t / ħ) is unitary on L²(ℝ³).

For any time-independent self-adjoint observable Â, differentiating ⟨Â⟩ = ⟨ψ, Â ψ⟩ using {{num:eq:tdse}} yields

d⟨Â⟩/dt = (1 / (i ħ)) ⟨[Â, Ĥ]⟩.

Applying the canonical commutator [x̂_j, p̂_k] = i ħ δ_jk gives [x̂, p̂²/(2m)] = i ħ p̂/m and [p̂, V(x̂)] = −i ħ ∇V(x̂), establishing Ehrenfest's theorem:

d⟨x̂⟩/dt = ⟨p̂⟩ / m,   d⟨p̂⟩/dt = −⟨∇V(x̂)⟩.

When V(x) is at most quadratic in x, ⟨∇V(x̂)⟩ = ∇V(⟨x̂⟩) exactly, so the wavepacket centroid follows the exact classical trajectory.
:::

## Uncertainty principle and Gaussian wavepacket dispersion {#sec:heisenberg}

Non-commutativity of position and momentum enforces an intrinsic lower bound on simultaneous localization.

::: proof Robertson–Schrödinger and Heisenberg uncertainty inequality
Let ΔÂ = Â − ⟨Â⟩ and ΔB̂ = B̂ − ⟨B̂⟩ be centred self-adjoint operators on a common dense domain containing ψ. By the Cauchy–Schwarz inequality in L²(ℝ³),

⟨(ΔÂ)²⟩ ⟨(ΔB̂)²⟩ = ‖ΔÂ ψ‖² ‖ΔB̂ ψ‖² ≥ |⟨ΔÂ ψ, ΔB̂ ψ⟩|².

Decompose the inner product into Hermitian and anti-Hermitian parts: ⟨ΔÂ ΔB̂⟩ = ½ ⟨{ΔÂ, ΔB̂}⟩ + ½ ⟨[Â, B̂]⟩. Since the anticommutator expectation is real and the commutator expectation is purely imaginary,

σ_A² σ_B² ≥ ¼ |⟨{ΔÂ, ΔB̂}⟩|² + ¼ |⟨[Â, B̂]⟩|² ≥ ¼ |⟨[Â, B̂]⟩|².

Setting Â = x̂ and B̂ = p̂ gives [x̂, p̂] = i ħ and therefore σ_x σ_p ≥ ħ / 2. Equality holds iff (Δp̂) ψ = −i α (Δx̂) ψ for α > 0, whose unique normalizable solutions are minimum-uncertainty Gaussian packets.
:::

A free Gaussian packet of initial width σ₀ evolves under {{num:eq:tdse}} with its Fourier modes multiplying by exp(−i ħ k² t / (2 m)), spreading its spatial width according to

σ(t) = σ₀ √(1 + (ħ t / (2 m σ₀²))²).  {#eq:spread}

## Spectral theory and the harmonic oscillator {#sec:oscillator}

For a time-independent confining potential V(x) → +∞ as |x| → ∞, separating ψ(x, t) = φ(x) exp(−i E t / ħ) reduces {{num:eq:tdse}} to the Sturm–Liouville eigenvalue problem

−(ħ² / 2 m) φ''(x) + V(x) φ(x) = E φ(x).  {#eq:tise}

Sturm's oscillation theorem guarantees that the discrete eigenvalues E₀ < E₁ < E₂ < ... are strictly non-degenerate in one dimension and that the n-th eigenfunction φ_n has exactly n interior zeros—a property that permits exact eigenvalue counting on a finite-difference tridiagonal discretization without missing any root.

::: proof Algebraic spectrum of the quantum harmonic oscillator
For V(x) = ½ m ω² x², introduce dimensionless ladder operators

â = √(m ω / (2 ħ)) (x̂ + i p̂ / (m ω)),   â† = √(m ω / (2 ħ)) (x̂ − i p̂ / (m ω)).

From [x̂, p̂] = i ħ follows [â, â†] = 1 and Ĥ = ħ ω (â† â + ½). Since N̂ = â† â is positive semi-definite (⟨ψ, â† â ψ⟩ = ‖â ψ‖² ≥ 0), every eigenvalue E satisfies E ≥ ½ ħ ω. Moreover, [Ĥ, â] = −ħ ω â and [Ĥ, â†] = +ħ ω â†, so â lowers E by ħ ω until some ground state |0⟩ is annihilated: â |0⟩ = 0, giving E₀ = ½ ħ ω and the entire equally spaced ladder

E_n = (n + ½) ħ ω,   n = 0, 1, 2, ...
:::

::: example ch32-ex1 Davisson–Germer diffraction and finite-difference harmonic levels
At accelerating potential V = 54 V (65 V), non-relativistic electrons have momentum p = √(2 m_e e V) and de Broglie wavelength λ = 1.669 Å (1.521 Å). Against nickel's 2.15 Å grating spacing, first-order Bragg diffraction predicts θ = arcsin(λ / d) = 50.9° (45.0°), agreeing with Davisson and Germer's measured 50° (44°) within their stated 4° angular beam-offset bound. Discretizing the 1D harmonic oscillator (m = ħ = ω = 1) on N = 400 grid points over [−8, 8] with second-order central differences gives Sturm-counted eigenvalues E₀ = 0.49995, E₁ = 1.49975, E₂ = 2.49935, E₃ = 3.49876—matching (n + ½) with O(Δx²) truncation error.
:::

::: sim
`worlds/fields/HARMONIC_WELL_LEVELS.scene` evolves the real and imaginary components of ψ from Schrödinger's field Lagrangian density and recovers the level spacings E_n / ħ = (n + ½) ω directly from the Fourier spectrum of the trajectory. General pure-Python unitary wavepacket evolution lives in `simulation/solvers/quantum.py` (`QuantumWave1D` Crank–Nicolson, `QuantumWave2D` Peaceman–Rachford ADI, norm drift < 10⁻¹³), and exact Sturm–Liouville eigenvalue extraction lives in `simulation/solvers/eigen_solver.py` (`EigenSolver1D`). Empirical benchmarks reside in `DAVISSON_GERMER_1927` and `TONOMURA_1989` (`simulation/datasets/electron_waves.py`).
:::

## Problems

::: problem ch32-p1 estimate
Compute the spreading time t_spread = 2 m σ₀² / ħ required for a Gaussian packet to double its variance for (a) an electron localized to σ₀ = 1 Å and (b) a 1 g marble localized to σ₀ = 1 μm.
:::

::: problem ch32-p2 derivation
Prove that for any one-dimensional finite-difference tridiagonal Hamiltonian H with negative off-diagonal couplings −ħ²/(2 m Δx²), the number of sign changes in the Sturm sequence p_k(λ) = det(H_{1..k} − λ I) equals the exact count of eigenvalues strictly below λ.
:::

::: problem ch32-p3 derivation
Prove that the Crank–Nicolson scheme (I + i Δt Ĥ / (2 ħ)) ψ^{n+1} = (I − i Δt Ĥ / (2 ħ)) ψ^n is unconditionally stable and preserves both ‖ψ^n‖₂ and the discrete energy expectation ⟨ψ^n, Ĥ ψ^n⟩ exactly for any time-independent Hermitian matrix Ĥ.
:::

## Notes and references

- C. Davisson and L. H. Germer, "Diffraction of Electrons by a Crystal of Nickel", *Phys. Rev.* 30, 705–740 (1927).
- E. Schrödinger, "Quantisierung als Eigenwertproblem", *Annalen der Physik* 384, 361–376 (1926).
- A. Tonomura et al., "Demonstration of single-electron buildup of an interference pattern", *Am. J. Phys.* 57, 117–120 (1989).
