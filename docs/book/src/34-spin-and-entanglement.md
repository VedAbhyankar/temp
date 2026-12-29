# Spin, entanglement, and quantum statistics

In February 1922, Walther Gerlach and Otto Stern sent a collimated beam of neutral silver atoms through a 3.5 cm wedge-shaped magnet generating a sharp transverse field gradient ∂B_z/∂z and collected the deposit on a glass plate. Classical magnetic dipoles oriented isotropically should have painted a continuous vertical smear. Instead, microscope inspection revealed two sharply separated silver lips—beam width 0.11 mm split by 0.20 mm—with zero deposit at the unbent centre and an inferred magnetic moment of one Bohr magneton μ_B = e ħ / (2 m_e). Because orbital angular momentum always yields an odd number 2 l + 1 of projections, a two-valued splitting demanded an intrinsic two-state angular momentum s = ½ with g-factor 2.

## Pauli algebra and Bloch precession {#sec:pauli}

Represent the spin-½ state as a two-component complex spinor χ ∈ ℂ² and the spin operator as Ŝ = (ħ / 2) σ, where the Pauli matrices

σ_x = ((0, 1), (1, 0)),   σ_y = ((0, −i), (i, 0)),   σ_z = ((1, 0), (0, −1))  {#eq:pauli}

satisfy σ_j σ_k = δ_jk I + i ε_{jkl} σ_l. Every pure normalized spinor defines a unit Bloch vector n = ⟨χ, σ χ⟩ ∈ S². Coupling the magnetic moment μ̂ = γ Ŝ to an arbitrary time-dependent field B(t) gives the Pauli Hamiltonian Ĥ(t) = −γ B(t) · Ŝ = −(ħ/2) ω(t) · σ with Larmor vector ω = γ B.

::: proof Exact Bloch precession from SU(2) spinor evolution
Differentiating n_j(t) = ⟨χ(t), σ_j χ(t)⟩ via i ħ ∂χ/∂t = −(ħ/2) (ω · σ) χ gives

dn_j/dt = (i/2) ⟨χ, [ω_k σ_k, σ_j] χ⟩ = (i/2) ω_k (2 i ε_{kjl}) ⟨χ, σ_l χ⟩ = (n × ω)_j = (−ω × n)_j.

Thus |n(t)|² = 1 is strictly conserved and the spin expectation precesses rigidly about B(t) at the Larmor frequency |ω| = |γ B|, even for arbitrary time-dependent fields. For constant B = B₀ ẑ, the exact propagator U(t) = exp(i (ω₀ t / 2) σ_z) rotates n by angle ω₀ t while multiplying χ by −1 after a full 2π spatial rotation (4π spinor periodicity).
:::

## Entanglement and Bell's inequality {#sec:bell}

Consider two spin-½ particles prepared in the antisymmetric singlet state |Ψ⁻⟩ = (|↑↓⟩ − |↓↑⟩) / √2 and sent to distant observers Alice and Bob measuring spin along unit axes a and b. Quantum mechanics predicts the expectation E_QM(a, b) = ⟨Ψ⁻| (a · σ ⊗ b · σ) |Ψ⁻⟩ = −a · b. John Bell (1964) proved that no local hidden-variable theory—in which outcomes A(a, λ), B(b, λ) ∈ {−1, +1} are fixed by a shared variable λ distributed with probability ρ(λ)—can reproduce this correlation across all angle pairs.

::: proof The CHSH–Bell inequality and Tsirelson's quantum violation
For any four measurement directions a, a', b, b' and any single realization λ with A, A', B, B' ∈ {−1, +1}, observe that either B(b, λ) + B(b', λ) = ±2 and B(b, λ) − B(b', λ) = 0, or vice versa. Hence

|A(a, λ)[B(b, λ) + B(b', λ)] + A(a', λ)[B(b, λ) − B(b', λ)]| = 2.

Averaging over ρ(λ) ≥ 0 (∫ ρ(λ) dλ = 1) with E(a, b) = ∫ A(a, λ) B(b, λ) ρ(λ) dλ yields the Clauser–Horne–Shimony–Holt bound:

S = |E(a, b) + E(a, b') + E(a', b) − E(a', b')| ≤ 2.

In contrast, choosing coplanar angles a = 0, b = π/4, a' = π/2, b' = 3π/4 for the quantum singlet E_QM(a, b) = −cos(θ_a − θ_b) yields

S_QM = |−cos(π/4) − cos(3π/4) − cos(π/4) + cos(π/4)| = 2 √2 ≈ 2.8284 > 2.

In 2015, Hensen, Bernien et al. performed a loophole-free Bell test using entangled nitrogen-vacancy electron spins separated by 1.3 km, measuring S = 2.42 ± 0.20 across 245 trials and rejecting all local-realist models at p = 0.039.
:::

## Quantum Hall quantization and identical-particle condensation {#sec:qhe-bec}

When electrons are confined to a two-dimensional plane under a perpendicular magnetic field B, Landau quantization collapses the continuous kinetic spectrum into macroscopically degenerate Landau levels E_n = ħ ω_c (n + ½) with degeneracy B A / Φ₀ per unit area (Φ₀ = h / e). When exactly ν levels are filled, topological edge transport yields Hall resistance plateaus

R_xy(ν) = h / (ν e²) = R_K / ν,   R_K = 25 812.807 459 3045 Ω,  {#eq:qhe}

independent of sample geometry or impurity scattering—discovered by von Klitzing, Dorda, and Pepper (1980) and now an exact SI metrology constant.

Indistinguishability splits all multi-particle quantum states into symmetric bosons (integer spin) and antisymmetric fermions (half-integer spin). At temperature T and chemical potential μ, the mean occupation of a single-particle level ε_k is n̄_k = 1 / [exp((ε_k − μ)/(k_B T)) ∓ 1]. For non-interacting bosons in a 3D isotropic harmonic trap of geometric mean frequency ω̄, chemical potential μ → 0 fixes the critical condensation temperature T_c:

::: proof Bose–Einstein condensation in a three-dimensional harmonic trap
With semiclassical density of states g(ε) = ε² / (2 (ħ ω̄)³) for a 3D harmonic oscillator, the maximum number of atoms accommodated in excited states at μ = 0 is

N_exc(T) = ∫_0^∞ [ε² / (2 (ħ ω̄)³)] [e^{ε/(k_B T)} − 1]⁻¹ dε = (k_B T / (ħ ω̄))³ · ½ ∫_0^∞ x² / (e^x − 1) dx = ζ(3) (k_B T / (ħ ω̄))³,

where ζ(3) = ∑ m⁻³ (summed over all positive integers m ≥ 1) ≈ 1.202 0569. Setting N_exc(T_c) = N yields

k_B T_c = ħ ω̄ (N / ζ(3))^{1/3},   N₀(T) / N = 1 − (T / T_c)³   (T ≤ T_c).

For N = 20 000 trapped ⁸⁷Rb atoms at ω̄/(2π) = 140 Hz, T_c = 171.5 nK, matching the ~170 nK onset observed by Anderson, Ensher, Matthews, Wieman, and Cornell (1995) at JILA.
:::

In interacting liquid ⁴He, superfluidity appears at the lambda transition T_λ = 2.1768 K, where the specific heat displays a universal 3D O(2) critical cusp measured in microgravity aboard Space Shuttle Columbia by Lipa et al. (2003) as α = −0.0127 ± 0.0003.

::: sim
Four verified `.scene` programs anchor this chapter: `worlds/equations/STERN_GERLACH_DEFLECTION.scene` (tested against `STERN_GERLACH_1922`), `worlds/equations/PAULI_LARMOR_PRECESSION.scene` (Bloch precession verified to 10⁻¹⁰ alongside `simulation/solvers/dirac.py:PauliSpinSolver`), `worlds/equations/QUANTUM_HALL_PLATEAUS.scene` (tested against `QUANTUM_HALL_1980`), `worlds/equations/BEC_CONDENSATE_FRACTION.scene` (`BEC_RUBIDIUM_1995`), and `worlds/equations/HE4_LAMBDA_SCALING.scene` (`SUPERFLUID_HE4_LAMBDA`). Bell correlation data lives in `BELL_TESTS`.
:::

## Problems

::: problem ch34-p1 estimate
Compute the magnetic field gradient ∂B_z/∂z required to split a 620 m/s beam of silver atoms (atomic mass 107.87 u, μ = ±μ_B) by 0.20 mm across a 3.5 cm magnet pole.
:::

::: problem ch34-p2 derivation
Prove Tsirelson's bound: for any quantum state and any four observables Â, Â', B̂, B̂' with eigenvalues ±1 satisfying [Â, B̂] = 0, the Bell operator Ĉ = Â(B̂ + B̂') + Â'(B̂ − B̂') obeys Ĉ² = 4 I − [Â, Â'][B̂, B̂'], whence ‖Ĉ‖ ≤ 2 √2.
:::

::: problem ch34-p3 derivation
Repeat the Bose–Einstein integral for a uniform 3D box of volume V (g(ε) ∝ ε^{1/2}) and prove both that T_c = (2 π ħ² / (m k_B)) (n / ζ(3/2))^{2/3} and that in one and two spatial dimensions an ideal uniform Bose gas exhibits no finite-temperature condensation.
:::

## Notes and references

- W. Gerlach and O. Stern, *Zeitschrift für Physik* 9, 349–352 and 353–355 (1922).
- B. Hensen et al., "Loophole-free Bell inequality violation using electron spins separated by 1.3 kilometres", *Nature* 526, 682–686 (2015).
- K. v. Klitzing, G. Dorda, and M. Pepper, *Phys. Rev. Lett.* 45, 494–497 (1980).
- M. H. Anderson et al., *Science* 269, 198–201 (1995); J. A. Lipa et al., *Phys. Rev. B* 68, 174518 (2003).
