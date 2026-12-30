# Einstein's A and B coefficients and pre-Schrödinger wave equations

Episodes 18 and 19 bridge de Broglie's early relativistic wave equation directly to Einstein's 1917 quantum derivation of Planck's law via spontaneous emission (A), stimulated absorption (B₁₂), and stimulated emission (B₂₁)—establishing the exact transition-rate foundation that launched matrix mechanics.

## Pre-Schrödinger relativistic wave equation {#sec:qm09-kg}

Squaring the relativistic energy–momentum relation E² = p² c² + m₀² c⁴ and promoting E → iħ ∂_t and 𝐩 → −iħ ∇ yields the Lorentz-covariant wave equation (discovered by de Broglie before Schrödinger, later named Klein–Gordon):
(1 / c²) ∂²ψ / ∂t² − ∇²ψ + (m₀ c / ħ)² ψ = 0.  (9.1)
In the non-relativistic limit ψ(𝐫, t) = exp(−i m₀ c² t / ħ) φ(𝐫, t) with |iħ ∂_t φ| ≪ m₀ c² |φ|, the second time derivative ∂²φ / ∂t² drops out and (9.1) reduces directly to the free Schrödinger equation iħ ∂_t φ = −(ħ² / 2 m₀) ∇² φ!

## Einstein's 1917 A and B coefficients {#sec:qm09-ab}

Consider an ensemble of two-level atoms with energies E₁ < E₂ (E₂ − E₁ = hν) in thermal equilibrium with cavity radiation u(ν, T). Let N₁ and N₂ denote populations obeying the Boltzmann ratio N₂ / N₁ = exp(−hν / (k_B T)). Detailed balance equates upward and downward transition rates:
N₁ B₁₂ u(ν, T) = N₂ (A₂₁ + B₂₁ u(ν, T)).  (9.2)
::: proof Exact derivation of Planck's law and the A/B ratio from detailed balance
Solve (9.2) for the equilibrium spectral energy density u(ν, T):
u(ν, T) = A₂₁ / (B₁₂ (N₁ / N₂) − B₂₁) = (A₂₁ / B₂₁) / ((B₁₂ / B₂₁) exp(hν / (k_B T)) − 1).
1. As T → ∞, exp(hν / (k_B T)) → 1 and u(ν, T) must diverge; therefore B₁₂ = B₂₁ (for non-degenerate levels).
2. In the low-frequency limit hν ≪ k_B T, expanding exp(hν / (k_B T)) − 1 ≈ hν / (k_B T) must match Rayleigh–Jeans u_RJ = (8π ν² / c³) k_B T; therefore:
A₂₁ / B₂₁ = 8π h ν³ / c³.  (9.3)
Substituting both relations back reproduces Planck's exact radiation law (1.5) purely from quantum atomic transitions—without counting standing cavity modes!
:::

::: figure qm09-ab
{{svg:qm09.einstein_ab_population}}
Driven two-level open quantum atom under spontaneous emission (Einstein A) and coherent stimulation (Einstein B) via pure-Python GKSL Lindblad evolution.
:::

::: sim
Run `worlds/qm_series/QM_18_PRE_SCHRODINGER_DIRAC_WAVE.scene` and `worlds/qm_series/QM_19_EINSTEIN_AB_RATES.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_19_EINSTEIN_AB_RATES.scene --out artifacts/qm09 --no-video`
:::


Einstein’s transition rates and de Broglie’s relativistic phase equations pointed straight toward a systematic atomic mechanics. Chapter 10 follows the spectral-dispersion clues that led directly to Heisenberg’s matrices.

## Problems

1. *(★, derivation)* Generalize (9.3) to energy levels with statistical degeneracies g₁ and g₂, proving g₁ B₁₂ = g₂ B₂₁.
2. *(★★, estimate)* Compute the ratio of stimulated to spontaneous emission B₂₁ u / A₂₁ at T = 300 K for both a visible transition (λ = 500 nm) and a microwave transition (λ = 1 cm).
3. *(★★★, computational)* Vary `gamma_relax` in `QM_19_EINSTEIN_AB_RATES.scene` and verify steady-state inversion shifts toward the ground state.
