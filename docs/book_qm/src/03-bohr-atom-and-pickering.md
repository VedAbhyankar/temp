# Bohr's hydrogen atom and the Pickering helium rescue

Episodes 6 and 7 show how Niels Bohr stabilized Rutherford's nuclear atom by quantizing angular momentum L = nħ, reproduced the Balmer and Rydberg spectral lines from fundamental constants, and rescued his model against the mysterious Zeta Puppis spectral lines by accounting for finite nuclear mass.

## Quantization of circular Coulomb orbits {#sec:qm03-bohr}

An electron of mass m_e and charge −e orbiting a stationary nucleus of charge +Ze at radius r obeys radial force balance:
m_e v² / r = Z e² / (4π ε₀ r²).  (3.1)
Imposing Bohr's angular momentum postulate L = m_e v r = nħ (n = 1, 2, 3, …) allows us to solve for v = nħ / (m_e r) and substitute directly into (3.1):
r_n = (4π ε₀ ħ² / (m_e e²)) (n² / Z) = a₀ (n² / Z),   a₀ ≈ 5.29177 × 10⁻¹¹ m.  (3.2)
The total mechanical energy E_n = ½ m_e v_n² − Z e² / (4π ε₀ r_n) = −½ Z e² / (4π ε₀ r_n) simplifies to
E_n = −(m_e e⁴ / (32π² ε₀² ħ²)) (Z² / n²) = −R_∞ h c (Z² / n²),  (3.3)
with R_∞ h c ≈ 13.60569 eV. Emitting a photon during a downward transition n_i → n_f produces wavenumber

1 / λ = R_∞ Z² (1 / n_f² − 1 / n_i²).

## The Pickering series and finite nuclear mass {#sec:qm03-pickering}

Astronomers observing the hot star Zeta Puppis discovered the Pickering series of lines lying halfway between the Balmer lines of hydrogen—matching half-integer values of n in Balmer's formula. Critics claimed Bohr's model was already falsified. Bohr realized that the lines belonged to singly ionized helium He⁺ (Z = 2):

Z² (1 / 4² − 1 / n_i²) = 1 / 2² − 1 / (n_i / 2)².

For even n_i = 2k, the lines nearly coincide with hydrogen Balmer lines, while for odd n_i = 2k + 1 they fall precisely midway between them!

::: proof Reduced-mass shift separating hydrogen and ionized helium
When a nucleus of finite mass M moves together with an electron of mass m_e about their common center of mass, the two-body problem reduces identically to a single effective mass

μ = m_e M / (m_e + M) = m_e / (1 + m_e / M).

Every energy level (3.3) scales linearly with μ, so the effective Rydberg constant of a nucleus of mass M is
R_M = R_∞ / (1 + m_e / M).  (3.4)
Taking the ratio for He⁺ (M_He ≈ 4 m_p) and H (M_H = m_p) gives

R_He / R_H = (1 + m_e / m_p) / (1 + m_e / (4 m_p)) ≈ 1.000408.

This tiny 4.08 × 10⁻⁴ fractional shift matched Fowler's precision laboratory measurements of He⁺ to five significant figures, turning a near-refutation into Bohr's most decisive early triumph.
:::

::: figure qm03-bohr
{{svg:qm03.bohr_levels}}
Bohr energy ladder comparing hydrogen (Z = 1, finite proton mass) against scaled ionized helium He⁺/4 (Z = 2, finite alpha mass).
:::

::: sim
Run `worlds/qm_series/QM_06_BOHR_HYDROGEN_ORBIT.scene` and `worlds/qm_series/QM_07_PICKERING_HELIUM_REDUCED_MASS.scene` to watch finite nuclear recoil in the two-body solver:
`python3 tools/world.py exec worlds/qm_series/QM_07_PICKERING_HELIUM_REDUCED_MASS.scene --out artifacts/qm03 --no-video`
:::


Bohr’s integer orbits and reduced-mass rescue explained hydrogen and Zeta Puppis alike, yet they offered no clue to how discrete jumps recover classical radiation at large scales. Chapter 4 takes up the correspondence principle and Franck–Hertz collisions.

## Problems

1. *(★, derivation)* Derive the Bohr speed ratio v₁ / c = Z α, where α = e² / (4π ε₀ ħ c) ≈ 1 / 137.036 is the fine-structure constant.
2. *(★★, estimate)* Compute the exact wavelength difference in angstroms between Hα (n = 3 → 2) and the nearly coincident He⁺ line (n = 6 → 4) from (3.4).
3. *(★★★, computational)* Test the counterfactual inverse-cube force law in `worlds/qm_series/QM_BEND_BOHR_INV_CUBE.scene` and observe how Bertrand's theorem breaks closed quantized orbits.
