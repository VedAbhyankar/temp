# The Stark effect and parabolic perturbation theory

Episodes 32 and 33 analyze the electrical analog of Zeeman splitting: Johannes Stark's 1913 canal-ray discovery of huge linear splitting in hydrogen Balmer lines, and the exact quantum calculation (Epstein and Schwarzschild 1916; Schrödinger 1926) using parabolic coordinates (ξ, η, φ).

## Classical failure vs Stark's canal-ray observation {#sec:qm17-disc}

In a uniform static electric field 𝐄 = E 𝐳̂, a classical isotropic harmonic oscillator shifts its equilibrium position by Δz = −e E / (m ω₀²) without altering its oscillation frequency at first order in E (only producing a tiny quadratic shift proportional to E²). Yet in 1913 Stark applied fields near 10⁷ V/m to hydrogen canal rays and observed crisp, symmetrical linear splittings Δν ∝ E!

## Parabolic coordinates and linear splitting {#sec:qm17-parabolic}

Why does hydrogen display a linear Stark effect while ground-state atoms show only a quadratic effect? Because the n²-fold accidental degeneracy of the Coulomb potential mixes opposite-parity eigenstates (such as 2s and 2p_z) with a non-zero permanent electric dipole matrix element!

::: proof Exact first-order linear Stark energy shift in hydrogen
Introduce parabolic coordinates ξ = r + z, η = r − z, φ = atan2(y, x). The Coulomb-plus-Stark Hamiltonian H = p² / (2m) − e² / (4π ε₀ r) + e E z separates identically in (ξ, η, φ) into two coupled 1D equations characterized by non-negative parabolic quantum numbers n₁, n₂ ≥ 0 and magnetic number m satisfying:
n = n₁ + n₂ + |m| + 1.  (17.1)
Evaluating the first-order perturbation ΔE = ⟨n₁ n₂ m | e E z | n₁ n₂ m⟩ (equivalently diagonalizing e E z within the degenerate n = 2 subspace spanned by |2s⟩ and |2p_z⟩, where ⟨2s | z | 2p_z⟩ = −3 a₀) yields the exact Epstein–Schwarzschild formula:
ΔE^{(1)}_{n, n₁, n₂} = (3 / 2) e a₀ E · n (n₁ − n₂).  (17.2)
For n = 2:
- (n₁, n₂, m) = (1, 0, 0): ΔE = +3 e a₀ E
- (0, 0, ±1): ΔE = 0 (unshifted doublet)
- (0, 1, 0): ΔE = −3 e a₀ E.

By contrast, a non-degenerate ground state (n = 1) has vanishing diagonal dipole ⟨1s | z | 1s⟩ = 0 by parity, leaving only the negative second-order quadratic polarization shift ΔE^{(2)} = −½ α_pol E², where α_pol = (9/2) 4π ε₀ a₀³.
:::

::: figure qm17-stark
{{svg:qm17.stark_effect_levels}}
Hydrogen linear Stark splitting (n = 2 degenerate manifold) contrasted against the negative quadratic ground-state polarization shift.
:::

::: sim
Run `worlds/qm_series/QM_32_STARK_DISCOVERY.scene` and `worlds/qm_series/QM_33_STARK_QUANTUM_WELL.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_32_STARK_DISCOVERY.scene --out artifacts/qm17 --no-video`
:::


Parabolic quantization conquered the linear Stark effect in hydrogen, yet the two-electron helium atom and the anomalous Zeeman effect still defied explanation. Chapter 18 closes the historical arc with helium’s breakdown, Landé’s g-factor, and electron spin.

## Problems

1. *(★, derivation)* Diagonalize the 2 × 2 perturbation matrix H′ = e E z in the {|2s⟩, |2p_z⟩} basis using ⟨2s | z | 2p_z⟩ = −3 a₀, recovering ΔE = ±3 e a₀ E directly.
2. *(★★, estimate)* Compute the total outer wavelength spread of the Hβ Stark multiplet at E = 10⁷ V/m.
3. *(★★★, computational)* Inspect the shift of `BoundE.x` in `QM_32_STARK_DISCOVERY.scene` as the electric field term doubles.
