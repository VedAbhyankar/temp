# Sommerfeld's relativistic ellipses and fine structure

Episode 10 develops Arnold Sommerfeld's 1916 generalization of Bohr's circular atom to elliptical orbits governed by special relativity. Combining separate radial and azimuthal action integrals with relativistic mass variation reproduces the exact hydrogen fine-structure energy formula—years before the Dirac equation derived the identical spectrum from spin-1/2 fields.

## Bohr–Sommerfeld action quantization {#sec:qm05-bs}

For a multi-periodic separable mechanical system with canonical coordinates (q_i, p_i), the Wilson–Sommerfeld quantization rules require each closed phase-space loop integral to be an integer multiple of Planck's constant h:
∮ p_r dr = n_r h,   ∮ p_φ dφ = k h,   n = n_r + k,  (5.1)
where n_r ≥ 0 is the radial quantum number, k ≥ 1 is the azimuthal quantum number, and n is the principal quantum number. In non-relativistic Coulomb dynamics, evaluating both integrals yields E_n ∝ −1 / (n_r + k)² = −1 / n², leaving all elliptical eccentricities degenerate with the circular orbit.

## Relativistic perihelion precession and fine structure {#sec:qm05-rel}

Under special relativity, the kinetic-plus-rest energy of an electron in the Coulomb potential V(r) = −Z e² / (4π ε₀ r) satisfies
(E + Z e² / (4π ε₀ r))² = c² (p_r² + p_φ² / r²) + m_e² c⁴.  (5.2)
Because p_φ = kħ is conserved, the radial momentum takes the exact form

p_r² = (E² − m_e² c⁴) / c² + (2 E Z α ħ) / (c r) − (k² − Z² α²) ħ² / r²,

where α = e² / (4π ε₀ ħ c) ≈ 1 / 137.036 is Sommerfeld's fine-structure constant. Notice that the angular barrier coefficient k² is lowered to k² − Z² α²!

::: proof Exact Sommerfeld fine-structure energy formula
The relativistic radial equation generates an orbit u(φ) = 1 / r(φ) obeying
d²u / dφ² + γ² u = const,   γ = √(1 − (Z α / k)²).
Because γ < 1, the orbit fails to close after Δφ = 2π and executes a precessing rosette advancing by Δφ_prec ≈ π (Z α / k)² per revolution. Evaluating the radial contour integral ∮ p_r dr = n_r h by residues yields:
E_{n,k} = m_e c² [ 1 + (Z α / (n_r + √(k² − Z² α²)))² ]^(−1/2).  (5.3)
Expanding (5.3) in powers of (Z α)² gives the rest mass m_e c², the Bohr binding term −½ m_e c² (Z α)² / n², and the leading fine-structure splitting:

ΔE_{n,k} = −(m_e c² (Z α)⁴ / (2 n³)) (1 / k − 3 / (4 n)).
:::

Remarkably, replacing the old azimuthal number k with Dirac's total angular momentum quantum number j + ½ yields the exact relativistic Dirac energy formula for a point nucleus—an extraordinary mathematical coincidence that concealed the electron's intrinsic spin for nearly a decade.

::: figure qm05-rosette
{{svg:qm05.sommerfeld_rosette}}
Precessing relativistic Bohr-Sommerfeld rosette integrated numerically from the modified radial potential.
:::

::: sim
Execute `worlds/qm_series/QM_10_SOMMERFELD_PRECESSION.scene` (uses live assumption bend `A5.3 3` to break closed Kepler ellipses into rosettes):
`python3 tools/world.py exec worlds/qm_series/QM_10_SOMMERFELD_PRECESSION.scene --out artifacts/qm05 --no-video`
:::


Sommerfeld’s fine-structure formula hit the doublet spacing precisely, yet it still left space quantization untested in a real magnetic field. Chapter 6 puts neutral silver atoms through an inhomogeneous magnet.

## Problems

1. *(★, derivation)* Expand (5.3) to order (Z α)⁴ step by step and verify both the −1/k and +3/(4n) coefficients.
2. *(★★, estimate)* Evaluate the n = 2 fine-structure splitting of hydrogen (k = 1 vs k = 2) in both eV and cm⁻¹.
3. *(★★★, computational)* Compare the precession angle per orbit in `QM_10_SOMMERFELD_PRECESSION.scene` against `QM_06_BOHR_HYDROGEN_ORBIT.scene`.
