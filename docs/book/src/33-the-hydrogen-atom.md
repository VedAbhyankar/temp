# The hydrogen atom

In 1885 Johann Balmer, a secondary-school mathematics teacher in Basel, noticed that the four visible spectral lines of atomic hydrogen measured by Ångström—656.21, 486.07, 434.01, and 410.12 nm—fit the elementary rational formula λ = h_B n² / (n² − 4) for n = 3, 4, 5, 6 with a single length constant h_B = 364.56 nm. Johannes Rydberg rewrote Balmer's law in wavenumbers as 1/λ = R_H (1/n₁² − 1/n₂²), and Niels Bohr (1913) derived R_H = m_e e⁴ / (8 ε₀² h³ c) from circular quantization of angular momentum. Yet Bohr's planetary model predicted the wrong ground-state angular momentum (L = ħ instead of 0) and failed completely on the two-electron helium atom. Schrödinger's wave equation resolves hydrogen exactly and provides a systematic variational foundation for multi-electron atoms.

## Separation of the central-field problem {#sec:central-field}

Transforming the two-body electron–proton Hamiltonian to centre-of-mass and relative coordinates leaves an effective one-particle Schrödinger equation with reduced mass μ = m_e m_p / (m_e + m_p) in the Coulomb potential V(r) = −e² / (4 π ε₀ r). Because V(r) depends only on radius, the orbital angular momentum operator L̂ = r̂ × p̂ commutes with Ĥ, and the Laplacian splits into radial and angular parts:

∇² = (1/r) ∂²/∂r² (r ·) − L̂² / (ħ² r²).  {#eq:lap-sph}

Writing ψ(r, θ, φ) = (u(r)/r) Y_l^m(θ, φ), where L̂² Y_l^m = ħ² l(l + 1) Y_l^m and L̂_z Y_l^m = ħ m Y_l^m for integers l ≥ 0 and |m| ≤ l, reduces the three-dimensional PDE to the radial Sturm–Liouville ODE on (0, ∞):

−(ħ² / 2 μ) u''(r) + [V(r) + ħ² l(l + 1) / (2 μ r²)] u(r) = E u(r),   u(0) = 0.  {#eq:radial}

::: proof Exact discrete spectrum of the hydrogen atom and accidental SO(4) degeneracy
Introduce the Bohr radius a₀ = 4 π ε₀ ħ² / (μ e²) and dimensionless coordinate ρ = r / a₀, energy ε = E / E_h where E_h = μ e⁴ / (4 π ε₀ ħ)² = 27.211 386 eV (reduced-mass Hartree). Equation {{num:eq:radial}} becomes

u''(ρ) + [2/ρ − l(l + 1)/ρ² + 2 ε] u(ρ) = 0.

For bound states (ε < 0), set κ = √(−2 ε) > 0 and factor out the short- and long-range asymptotics: u(ρ) = ρ^{l+1} exp(−κ ρ) w(ρ). Substitution produces the confluent hypergeometric equation

ρ w'' + [2(l + 1) − 2 κ ρ] w' + [2 − 2 κ (l + 1)] w = 0.

Expanding w(ρ) = ∑_{j=0}^∞ c_j ρ^j yields the two-term recurrence

c_{j+1} / c_j = [2 κ (j + l + 1) − 2] / [(j + 1)(j + 2l + 2)].

Unless the numerator vanishes for some integer n_r ≥ 0, c_{j+1}/c_j ~ 2 κ / j so w(ρ) grows like exp(+2 κ ρ) and u(ρ) ~ exp(+κ ρ) diverges. Normalizability therefore forces 2 κ (n_r + l + 1) = 2. Setting the principal quantum number n = n_r + l + 1 ∈ {1, 2, 3, ...} gives κ = 1/n and

E_n = −E_h / (2 n²) = −μ e⁴ / (32 π² ε₀² ħ² n²),

independent of l for 0 ≤ l ≤ n − 1. The total orbital degeneracy at principal number n is ∑_{l=0}^{n−1} (2 l + 1) = n². This "accidental" degeneracy across distinct angular momenta reflects the extra conserved Laplace–Runge–Lenz vector Â = (p̂ × L̂ − L̂ × p̂)/(2 μ) − (e²/(4 π ε₀)) r̂/r, whose components together with L̂ close under the Lie algebra of SO(4) on each bound energy shell.
:::

## Variational principle and the helium atom {#sec:helium}

Adding a second electron around a nucleus of charge Z e introduces the inter-electronic repulsion e² / (4 π ε₀ |r₁ − r₂|), breaking separability. No closed-form elementary wave function exists for helium, yet the Rayleigh–Ritz variational principle bounds its exact ground-state energy rigorously from above.

::: proof Rayleigh–Ritz variational theorem and the Hartree–Fock self-consistent field
Let Ĥ be a self-adjoint Hamiltonian bounded below with ground-state energy E₀. Expanding any normalized trial state ψ = ∑_k c_k φ_k in the spectral decomposition of Ĥ (with ∑_k |c_k|² = 1 and E_k ≥ E₀) gives

⟨ψ, Ĥ ψ⟩ = ∑_k |c_k|² E_k ≥ E₀ ∑_k |c_k|² = E₀.

For the two-electron singlet ground state of helium (Z = 2), taking a symmetric product spatial trial function Ψ(r₁, r₂) = φ(r₁) φ(r₂) with φ(r) = u(r) / (√(4 π) r) yields the energy functional

E[φ] = 2 ∫ φ*(r) [−½ ∇² − Z/r] φ(r) d³r + ∬ |φ(r₁)|² |φ(r₂)|² / |r₁ − r₂| d³r₁ d³r₂.

Stationarity δ(E[φ] − 2 ε ∫ |φ|² d³r) = 0 produces the radial Hartree–Fock integrodifferential equation

[−½ d²/dr² − Z/r + V_H(r)] u(r) = ε_{1s} u(r),   V_H(r) = (1/r) ∫_0^r |u(s)|² ds + ∫_r^∞ (|u(s)|² / s) ds,

whose total energy is E_HF = 2 ε_{1s} − J with Coulomb integral J = ∫ |u(r)|² V_H(r) dr. Solving self-consistently yields E_HF = −2.8617 Ha, above the exact non-relativistic energy −2.9037 Ha by the 0.0420 Ha electron-correlation energy.
:::

::: example ch33-ex1 Hydrogen Lyman-α and Helium self-consistent field
With reduced mass μ = m_e / (1 + m_e / m_p) = 0.999 455 68 m_e, the non-relativistic 2 → 1 Lyman-α transition wavelength is λ = (4 / 3) (h c / (½ E_h)) = 121.568 nm, differing from NIST ASD's measured vacuum wavelength 121.566 99 ± 0.000 20 nm by 1.25 cm⁻¹—precisely the O(α²) Dirac fine-structure splitting treated in {{ref:ch:36}}. For helium, screening Z → Z_eff = Z − 5/16 = 27/16 in a bare 1s exponential gives E_var = −(27/16)² = −2.8477 Ha, whereas numerical radial Hartree–Fock iteration converges in 25 sweeps to ε_{1s} = −0.916 Ha, J = 1.025 Ha, and E_HF = −2.856 Ha on a 300-point grid.
:::

::: sim
`worlds/equations/HYDROGEN_RADIAL_SHOOTING.scene` integrates the radial Schrödinger ODE {{num:eq:radial}} at E = −½ Ha, matching the exact bound state u(r) = r exp(−r) to 6 × 10⁻⁷ relative error at r = 8 a₀. Direct pure-Python radial eigenvalue shooting and self-consistent Helium Hartree–Fock live in `simulation/solvers/eigen_solver.py` (`radial_bound_states`, `helium_hartree_fock`), checked against `HYDROGEN_SERIES`, `HYDROGEN_LEVELS`, and `HELIUM_IONISATION` in `simulation/datasets/`.
:::

## Problems

::: problem ch33-p1 estimate
Compute the isotopic shift in wavelengths between H-α (protium) and D-α (deuterium, m_d ≈ 2 m_p) arising solely from the reduced-mass factor μ / m_e.
:::

::: problem ch33-p2 derivation
Evaluate the trial expectation value ⟨Ψ, Ĥ Ψ⟩ for helium using φ(r) = (Z_eff³/π)^{1/2} exp(−Z_eff r) and prove that minimization over Z_eff uniquely yields Z_eff = Z − 5/16 and E_min = −(Z − 5/16)² Ha.
:::

::: problem ch33-p3 derivation
Prove that the quantum Laplace–Runge–Lenz vector Â commutes with the Coulomb Hamiltonian Ĥ = p̂²/(2 μ) − k/r and verify the commutation relation [Â_i, Â_j] = (−2 i ħ / μ) Ĥ ε_{ijk} L̂_k.
:::

## Notes and references

- J. J. Balmer, "Notiz über die Spectrallinien des Wasserstoffs", *Annalen der Physik* 261, 80–87 (1885).
- N. Bohr, "On the Constitution of Atoms and Molecules", *Phil. Mag.* 26, 1–25 (1913).
- A. Kramida et al., *NIST Atomic Spectra Database (ver. 5.12)* (2024), `simulation/datasets/hydrogen_series.py`.
