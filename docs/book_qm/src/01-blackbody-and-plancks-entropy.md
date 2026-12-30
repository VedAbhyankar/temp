# Blackbody cavities and Planck's entropy curvature

Episodes 1 and 2 trace how thermal cavity radiation forced physics away from classical equipartition and introduced the action quantum h = 6.62607015 × 10⁻³⁴ J·s. We derive the cavity mode density, the Rayleigh–Jeans divergence, Wien's exponential limit, and Planck's exact entropy interpolation step by step—correcting the sign and transcription errata documented in Episode 1.

## Electromagnetic modes in a cavity {#sec:qm01-modes}

Consider a cubic reflecting cavity of side L whose electric field vanishes on every conducting wall. Standing waves satisfy k_i = π n_i / L with positive integers n₁, n₂, n₃ = 1, 2, 3, …. Each wavevector supports two independent transverse polarizations. Counting modes in the positive octant of k-space inside radius k = 2πν / c gives
N(ν) = 2 × (1/8) × (4π / 3) k³ / (π / L)³ = (8π V / 3 c³) ν³.  (1.1)
Differentiating with respect to frequency ν yields the spectral mode density per unit volume:
g(ν) = (1 / V) dN / dν = 8π ν² / c³.  (1.2)
Classical statistical mechanics assigns each quadratic degree of freedom a mean thermal energy ½ k_B T. A standing electromagnetic mode carries both electric and magnetic quadratic terms, so equipartition gives ⟨E⟩_class = k_B T, producing the Rayleigh–Jeans spectral energy density
u_RJ(ν, T) = (8π ν² / c³) k_B T.  (1.3)
Integrating u_RJ over all frequencies from 0 to ∞ diverges—the ultraviolet catastrophe—disagreeing violently with the long-wavelength and short-wavelength measurements of Rubens and Kurlbaum (1901).

## Planck's entropy interpolation {#sec:qm01-planck}

Planck parameterized a single linear resonator of frequency ν by its mean energy U and examined the second derivative of entropy ∂²S / ∂U². Wien's high-frequency law implied ∂²S / ∂U² = −1 / (α U), where α = hν. Rayleigh–Jeans at low frequencies implied ∂²S / ∂U² = −k_B / U². Joining both asymptotic regimes by the simplest rational sum gives
∂²S / ∂U² = −k_B / (U (U + ε)),   ε = hν.  (1.4)
::: proof Exact derivation of Planck's distribution from entropy curvature
1. Apply partial fractions to (1.4):
   1 / (U (U + ε)) = (1 / ε) (1 / U − 1 / (U + ε)).
2. Integrate once with respect to U using ∂S / ∂U = 1 / T (the integration constant vanishes so that 1/T → 0 as U → ∞; this fixes the sign erratum noted at 14:40 of Episode 1):
   1 / T = (k_B / ε) ln((U + ε) / U) = (k_B / ε) ln(1 + ε / U).
3. Rearrange for the dimensionless ratio (correcting the Episode 1 erratum at 20:22):
   ε / (k_B T) = ln(1 + ε / U)   ⇒   1 + ε / U = exp(ε / (k_B T)).
4. Solve explicitly for the mean resonator energy U(ν, T):
   U(ν, T) = ε / (exp(ε / (k_B T)) − 1) = hν / (exp(hν / (k_B T)) − 1).
5. Multiply by the cavity mode density g(ν) = 8π ν² / c³ to obtain Planck's blackbody law:
u(ν, T) = (8π h ν³ / c³) / (exp(hν / (k_B T)) − 1).  (1.5)
In the low-frequency limit hν ≪ k_B T, expanding exp(x) − 1 ≈ x recovers u_RJ(ν, T) = (8π ν² / c³) k_B T. In the high-frequency limit hν ≫ k_B T, exp(x) − 1 ≈ exp(x) recovers Wien's exponential decay u_W(ν, T) = (8π h ν³ / c³) exp(−hν / (k_B T)).
:::

::: figure qm01-bb
{{svg:qm01.blackbody_curves}}
Blackbody spectral radiance at T = 5000 K comparing Planck's quantized law against the Rayleigh–Jeans ultraviolet divergence and Wien's limit.
:::

::: example Numerical check of the Stefan–Boltzmann integral
Integrating (1.5) over all ν using the substitution x = hν / (k_B T) yields
u_tot(T) = (8π k_B⁴ T⁴ / (h³ c³)) ∫₀^∞ x³ / (eˣ − 1) dx.
Because ∫₀^∞ x³ / (eˣ − 1) dx = π⁴ / 15, we obtain u_tot(T) = (8π⁵ k_B⁴ / (15 h³ c³)) T⁴ = a T⁴, with radiation constant a ≈ 7.5657 × 10⁻¹⁶ J m⁻³ K⁻⁴ and Stefan–Boltzmann constant σ = c a / 4 ≈ 5.6704 × 10⁻⁸ W m⁻² K⁻⁴.
:::

## Combinatorial discretization {#sec:qm01-boltzmann}

To justify (1.4) statistically, Planck distributed P indistinguishable energy packets of size ε = hν among N distinguishable oscillators. The number of distinct microstates is the stars-and-bars count

W = (N + P − 1)! / (P! (N − 1)!).

Applying Stirling's approximation ln(m!) ≈ m ln m − m with U = P ε / N gives Boltzmann's entropy per oscillator:

S / N = k_B ((1 + U / ε) ln(1 + U / ε) − (U / ε) ln(U / ε)).

Differentiating once gives 1 / T = (k_B / ε) ln(1 + ε / U), and differentiating twice recovers (1.4) identically. Note on Episode 1 errata: "Pringscheim" is spelled Pringsheim (08:10), the extra minus sign after integration is removed (14:40), the corrected relation reads ε / (k_B T) = ln(1 + ε / U) (20:22), and "gasses" is spelled gases (23:52).

::: sim
Open `worlds/qm_series/QM_01_PLANCK_BLACKBODY_MODES.scene` to solve the discrete harmonic cavity spectrum with the pure-Python `EigenSolver1D`:
`python3 tools/world.py exec worlds/qm_series/QM_01_PLANCK_BLACKBODY_MODES.scene --out artifacts/qm01 --no-video`
:::


Discretizing oscillator energy saved the furnace spectrum, yet it left open whether the radiation field itself consists of localized quanta. Chapter 2 turns to the photoelectric threshold and Compton recoil to settle that question directly.

## Problems

1. *(★, derivation)* Show that u_λ(λ, T) = u_ν(c/λ, T) · c/λ² reaches its maximum at λ_max T = b, where x = hc / (λ_max k_B T) solves (5 − x) eˣ = 5, giving x ≈ 4.9651 and Wien's constant b ≈ 2.8978 × 10⁻³ m·K.
2. *(★★, estimate)* Estimate the mean occupation number ⟨n⟩ = 1 / (exp(hν / (k_B T)) − 1) for a visible photon (λ = 550 nm) inside a furnace at T = 1500 K and in the Solar photosphere at T = 5778 K.
3. *(★★★, computational)* Modify `QM_01_PLANCK_BLACKBODY_MODES.scene` to double `cells` and verify convergence of the ground-state energy and spacing.
