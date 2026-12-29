# The hydrogen atom

In 1885 Johann Balmer, a secondary-school mathematics teacher in Basel, studied the four visible spectral lines of atomic hydrogen measured by Anders Ångström: 656.21 nm (red, H-α), 486.07 nm (blue-green, H-β), 434.01 nm (violet, H-γ), and 410.12 nm (deep violet, H-δ). Working by arithmetic ratios alone, he noticed that all four wavelengths matched one elementary rational formula:

λ = h_B · n² / (n² − 4),   n = 3, 4, 5, 6,

with a single empirical length constant h_B = 364.56 nm. Five years later Johannes Rydberg inverted the equation into wavenumbers (reciprocal wavelengths) and discovered that all spectral series of hydrogen — ultraviolet Lyman (n₁ = 1), visible Balmer (n₁ = 2), infrared Paschen (n₁ = 3) — obey one universal difference law:

1 / λ = R_H (1 / n₁² − 1 / n₂²),   n₂ > n₁ ≥ 1,

with R_H ≈ 1.096 78 × 10⁷ m⁻¹. Notice what Rydberg's law is trying to say: every spectral frequency ν = c / λ is the *difference* between two discrete energy levels E_{n₂} − E_{n₁} = h ν, where E_n ∝ −1 / n².

## From Bohr's circular orbits to the three-dimensional wave equation {#sec:central-field}

In 1913 Niels Bohr derived R_H to four significant figures from three lines of elementary algebra. Assume an electron of mass m_e orbits a stationary proton in a circle of radius r at speed v under the Coulomb attraction F = e² / (4 π ε₀ r²), and postulate that orbital angular momentum comes in integer multiples of ħ:

(1) Force balance:   m_e v² / r = e² / (4 π ε₀ r²)   ⟹   m_e v² = e² / (4 π ε₀ r).
(2) Quantization:    L = m_e v r = n ħ   ⟹   v = n ħ / (m_e r).

Substitute v from (2) into (1):

m_e (n² ħ² / (m_e² r²)) = e² / (4 π ε₀ r)   ⟹   n² ħ² / (m_e r) = e² / (4 π ε₀).

Solving for the orbit radius r_n gives

r_n = n² a₀,   a₀ = 4 π ε₀ ħ² / (m_e e²) = 5.291 77 × 10⁻¹¹ m (0.529 Å).

Now compute the total energy E_n = ½ m_e v² − e² / (4 π ε₀ r_n). From (1), kinetic energy is exactly half the magnitude of potential energy (the virial theorem for a 1/r potential), so E_n = −e² / (8 π ε₀ r_n). Substituting r_n = n² a₀ yields

E_n = −[m_e e⁴ / (32 π² ε₀² ħ²)] · (1 / n²) = −13.605 7 eV / n².

Taking the difference E_{n₂} − E_{n₁} = h c / λ reproduces Rydberg's constant R_∞ = m_e e⁴ / (8 ε₀² h³ c) = 1.097 373 × 10⁷ m⁻¹.

Yet Bohr's circular model failed on three decisive points. First, it assigned the ground state (n = 1) an orbital angular momentum L = ħ, whereas magnetic measurements show hydrogen's ground state has L = 0 (spherical symmetry). Second, it gave no rule for spectral line intensities. Third, when applied to the two-electron helium atom, Bohr's quantized rings missed the measured ionization energy by more than 4 eV. To get the true geometry and spectrum of atoms, we must solve the three-dimensional Schrödinger equation in the Coulomb potential.

### Step 1: Centre-of-mass reduction and the reduced mass

A real hydrogen atom consists of two moving particles: an electron at r_e (mass m_e) and a proton at r_p (mass m_p), coupled by V(|r_e − r_p|) = −e² / (4 π ε₀ |r_e − r_p|). Introduce the centre-of-mass position R and relative vector r:

R = (m_e r_e + m_p r_p) / M,   r = r_e − r_p,   M = m_e + m_p.

By the chain rule, ∂/∂r_e = (m_e / M) ∂/∂R + ∂/∂r and ∂/∂r_p = (m_p / M) ∂/∂R − ∂/∂r. Squaring and dividing by 2 m_e and 2 m_p respectively, the cross terms (m_e / (2 m_e M) − m_p / (2 m_p M)) = 0 cancel identically! The total kinetic operator splits cleanly into free centre-of-mass motion plus relative motion with the reduced mass μ:

−(ħ² / (2 m_e)) ∇_e² − (ħ² / (2 m_p)) ∇_p² = −(ħ² / (2 M)) ∇_R² − (ħ² / (2 μ)) ∇_r²,

where

1 / μ = 1 / m_e + 1 / m_p   ⟹   μ = m_e m_p / (m_e + m_p) = m_e / (1 + m_e / m_p) = 0.999 455 68 m_e.

That tiny 0.054% reduced-mass shift immediately explains the gap between R_∞ = 1.097 373 × 10⁷ m⁻¹ and hydrogen's true R_H = (μ / m_e) R_∞ = 1.096 776 × 10⁷ m⁻¹, and it predicted the isotopic wavelength shift that led Harold Urey to discover deuterium in 1931.

### Step 2: Separation in spherical coordinates

Because V(r) = −e² / (4 π ε₀ r) depends only on distance r, we switch from Cartesian (x, y, z) to spherical coordinates (r, θ, φ), where x = r sin θ cos φ, y = r sin θ sin φ, and z = r cos θ. In spherical coordinates the Laplacian splits into a radial derivative and an angular operator:

∇² = (1 / r²) ∂/∂r (r² ∂/∂r) − L̂² / (ħ² r²),  {#eq:lap-sph}

where the squared orbital angular momentum operator acts purely on angles:

L̂² = −ħ² [ (1 / sin θ) ∂/∂θ (sin θ ∂/∂θ) + (1 / sin² θ) ∂²/∂φ² ].

Notice a clean algebraic simplification for the radial piece. Set R(r) = u(r) / r and differentiate step by step:

dR/dr = (r u' − u) / r²,
r² dR/dr = r u' − u,
d/dr (r² dR/dr) = (u' + r u'') − u' = r u''.

Dividing by r² gives the exact identity

(1 / r²) d/dr (r² dR/dr) = u''(r) / r.

Now substitute the separated trial wavefunction ψ(r, θ, φ) = (u(r) / r) Y(θ, φ) into −(ħ² / (2 μ)) ∇²ψ + V(r) ψ = E ψ, multiply both sides by −(2 μ r² / ħ²) / (u Y), and move all r-dependent terms to one side and all angle-dependent terms to the other:

r² [ u''(r) / u(r) + (2 μ / ħ²) (E − V(r)) ] = (L̂² Y) / (ħ² Y).

Because the left side depends only on r and the right side depends only on (θ, φ), both must equal a separation constant λ. Separating Y(θ, φ) = Θ(θ) Φ(φ) once more gives Φ''(φ) = −m² Φ(φ), whose solutions Φ(φ) = exp(i m φ) are single-valued under a full 2 π turn (Φ(φ + 2 π) = Φ(φ)) if and only if m is an integer (m ∈ ℤ). The polar equation for Θ(θ) is the associated Legendre equation, whose solutions stay finite at the north and south poles (θ = 0 and θ = π) if and only if λ = l(l + 1) with integer l ≥ |m|. The resulting orthonormal angular functions are the spherical harmonics Y_l^m(θ, φ), satisfying

L̂² Y_l^m = ħ² l(l + 1) Y_l^m,   L̂_z Y_l^m = ħ m Y_l^m,   l = 0, 1, 2, ...,   m = −l, ..., +l.

The first four spherical harmonics illustrate the shapes of atomic orbitals directly:
- s-orbital (l = 0, m = 0): Y_0^0 = 1 / √(4 π) (purely spherical, zero angular momentum L = 0).
- p-orbitals (l = 1): Y_1^0 = √(3 / (4 π)) cos θ (aligned along z), and Y_1^{±1} = ∓√(3 / (8 π)) sin θ exp(±i φ).

Substituting L̂² Y_l^m = ħ² l(l + 1) Y_l^m back into the r-equation produces the radial Sturm–Liouville equation on (0, ∞):

−(ħ² / (2 μ)) u''(r) + [V(r) + ħ² l(l + 1) / (2 μ r²)] u(r) = E u(r),   u(0) = 0.  {#eq:radial}

The extra positive term ħ² l(l + 1) / (2 μ r²) is the quantum centrifugal barrier: it pushes states with higher angular momentum l away from the nucleus, while l = 0 (s-states) feel no centrifugal barrier and can have nonzero probability density |ψ(0)|² right at the proton. Notice also why u(0) = 0 is required: since ψ = u(r) / r, any nonzero value u(0) would make ψ diverge as 1/r, producing a δ-function singularity in ∇²ψ that cannot balance a finite energy E.

## Exact solution of the radial Coulomb equation {#sec:hydrogen-spectrum}

We now solve {{num:eq:radial}} step by step using the Frobenius power-series method, showing every algebraic step that forces energy quantization and the exact n² degeneracy.

::: proof Exact discrete spectrum of hydrogen and its n² degeneracy
Step 1: Dimensionless atomic units. Define the reduced-mass Bohr radius a₀ = 4 π ε₀ ħ² / (μ e²) and the reduced-mass Hartree energy E_h = μ e⁴ / (4 π ε₀ ħ)² = ħ² / (μ a₀²) = 27.211 386 eV (so ½ E_h = 13.605 693 eV). Let ρ = r / a₀ be the dimensionless radius and ε = E / E_h the dimensionless energy. Multiply {{num:eq:radial}} by −2 μ a₀² / ħ² and substitute V(r) = −e² / (4 π ε₀ a₀ ρ) = −E_h / ρ:

u''(ρ) + [2 / ρ − l(l + 1) / ρ² + 2 ε] u(ρ) = 0.

Step 2: Peel off the large-ρ and small-ρ asymptotics. For bound states, ε < 0, so let κ = √(−2 ε) > 0 (meaning 2 ε = −κ²).
- As ρ → ∞, both 2/ρ and l(l+1)/ρ² vanish, leaving u'' ≈ κ² u, whose decaying solution behaves as exp(−κ ρ).
- As ρ → 0, the centrifugal term −l(l+1)/ρ² dominates, leaving u'' ≈ l(l+1) u / ρ². Trying a power ρ^s gives s(s − 1) = l(l + 1), which factors as (s − (l + 1))(s + l) = 0, so s = l + 1 or s = −l. Only s = l + 1 satisfies u(0) = 0.

Accordingly, factor out both known behaviors and introduce an unknown smooth factor w(ρ):

u(ρ) = ρ^{l+1} exp(−κ ρ) w(ρ).

Step 3: Differentiate u(ρ) twice with the product rule. Write f(ρ) = ρ^{l+1} exp(−κ ρ). Its logarithmic derivative is f'/f = (l + 1)/ρ − κ, so

u' = f [ w' + ((l + 1)/ρ − κ) w ].

Differentiate a second time and divide through by f:

u'' / f = w'' + 2 ((l + 1)/ρ − κ) w' + [ ((l + 1)/ρ − κ)² − (l + 1)/ρ² ] w.

Expand the bracket carefully:

((l + 1)/ρ − κ)² − (l + 1)/ρ² = (l + 1)²/ρ² − 2 κ (l + 1)/ρ + κ² − (l + 1)/ρ²
                              = l(l + 1)/ρ² − 2 κ (l + 1)/ρ + κ².

Now add [2/ρ − l(l+1)/ρ² − κ²] w from the radial equation! Both the l(l+1)/ρ² centrifugal term AND the κ² asymptotic term cancel identically, leaving the confluent hypergeometric (Laguerre) equation:

ρ w'' + [2(l + 1) − 2 κ ρ] w' + [2 − 2 κ (l + 1)] w = 0.

Step 4: Power-series substitution and the two-term recurrence. Expand w(ρ) = ∑_{j=0}^∞ c_j ρ^j (with c₀ ≠ 0). Differentiating term by term gives:

ρ w'' = ∑_{j=0}^∞ j(j − 1) c_j ρ^{j−1} = ∑_{j=0}^∞ (j + 1) j c_{j+1} ρ^j,
2(l + 1) w' = ∑_{j=0}^∞ 2(l + 1)(j + 1) c_{j+1} ρ^j,
−2 κ ρ w' = ∑_{j=0}^∞ (−2 κ j) c_j ρ^j,
[2 − 2 κ (l + 1)] w = ∑_{j=0}^∞ [2 − 2 κ (l + 1)] c_j ρ^j.

Set the coefficient of ρ^j to zero for every integer j ≥ 0:

(j + 1)[j + 2(l + 1)] c_{j+1} + [2 − 2 κ (j + l + 1)] c_j = 0,

which gives the exact two-term recurrence relation

c_{j+1} / c_j = [2 κ (j + l + 1) − 2] / [(j + 1)(j + 2 l + 2)].

Step 5: Why the series must terminate. Suppose the numerator never vanishes. For large j, the ratio behaves as

c_{j+1} / c_j → (2 κ j) / j² = 2 κ / j.

Compare this with the Taylor series of exp(+2 κ ρ) = ∑_{j=0}^∞ (2 κ)^j ρ^j / j!, whose consecutive term ratio is identically 2 κ / (j + 1) → 2 κ / j! Thus an infinite series w(ρ) grows like exp(+2 κ ρ) at large ρ, turning u(ρ) = ρ^{l+1} exp(−κ ρ) w(ρ) into ρ^{l+1} exp(+κ ρ), which diverges exponentially and cannot be normalized.

Therefore the numerator MUST vanish for some radial node count n_r ∈ {0, 1, 2, ...}:

2 κ (n_r + l + 1) − 2 = 0   ⟹   κ = 1 / (n_r + l + 1).

Define the principal quantum number n = n_r + l + 1 ∈ {1, 2, 3, ...}. Then κ = 1/n, and since 2 ε = −κ² = −1/n², the exact bound-state energies are

E_n = −E_h / (2 n²) = −μ e⁴ / (32 π² ε₀² ħ² n²).

Step 6: Exact degeneracy count. For a fixed principal quantum number n, the radial node count n_r = n − l − 1 must be non-negative, so l runs from 0 up to n − 1. For each l, the magnetic number m takes 2 l + 1 values (−l, ..., +l). Summing the first n odd integers gives

g_n = ∑_{l=0}^{n−1} (2 l + 1) = 1 + 3 + 5 + ... + (2 n − 1) = n².

(Including the two electron spin states of {{ref:ch:34}} gives 2 n² = 2, 8, 18, 32 — the shell capacities of the periodic table.) This degeneracy across different angular momenta l is special to the exact 1/r potential: in addition to angular momentum L̂, the Coulomb Hamiltonian commutes with the Hermitian Laplace–Runge–Lenz vector Â = (p̂ × L̂ − L̂ × p̂) / (2 μ) − (e² / (4 π ε₀)) r̂ / r, which connects states of different l at fixed n and generates an SO(4) symmetry on each bound energy shell.
:::

Check the lowest exact normalized hydrogen radial wavefunctions directly from the recurrence:
- 1s state (n = 1, l = 0, n_r = 0): κ = 1, w(ρ) = c₀ (constant), so u_{10}(ρ) = 2 ρ exp(−ρ) and ψ_{100}(r) = (π a₀³)^{−1/2} exp(−r / a₀). The radial probability density P_{10}(r) = |u_{10}(r)|² = (4 r² / a₀³) exp(−2 r / a₀) peaks where d/dr (r² exp(−2 r / a₀)) = 0, i.e., at r = a₀ — Bohr's radius reappears as the *most probable* radius of a spherical probability cloud!
- 2s state (n = 2, l = 0, n_r = 1): κ = 1/2, recurrence gives c₁ / c₀ = (2 · ½ · 1 − 2) / (1 · 2) = −½, so w(ρ) = c₀ (1 − ρ/2), giving one radial node at r = 2 a₀.
- 2p states (n = 2, l = 1, n_r = 0): κ = 1/2, w(ρ) = c₀, so u_{21}(ρ) ∝ ρ² exp(−ρ/2) with zero radial nodes.

## The variational principle and the helium atom {#sec:helium}

As soon as we add a second electron around a nucleus of charge Z e (Z = 2 for helium), the Hamiltonian in atomic units (ħ = m_e = e = 4 π ε₀ = 1) becomes

Ĥ = [−½ ∇₁² − Z / r₁] + [−½ ∇₂² − Z / r₂] + 1 / |r₁ − r₂|.

The inter-electronic repulsion 1 / |r₁ − r₂| couples r₁ and r₂ directly, so no separation of variables exists. Yet we are not reduced to guesswork: the Rayleigh–Ritz variational principle proves that ANY normalized trial wavefunction gives a strict rigorous upper bound to the true ground-state energy E₀.

::: proof Rayleigh–Ritz variational theorem, analytical screening, and Hartree–Fock
Step 1: Upper bound proof. Let {|φ_k⟩} be the orthonormal eigenbasis of Ĥ with eigenvalues E₀ ≤ E₁ ≤ E₂ ≤ ... Expand any normalized trial state |ψ⟩ = ∑_k c_k |φ_k⟩, where normalization gives ∑_k |c_k|² = 1. Compute the expectation value of Ĥ:

⟨ψ, Ĥ ψ⟩ = ∑_k |c_k|² E_k = E₀ ∑_k |c_k|² + ∑_k |c_k|² (E_k − E₀) = E₀ + ∑_k |c_k|² (E_k − E₀) ≥ E₀,

because every term |c_k|² (E_k − E₀) ≥ 0. Lowering ⟨ψ, Ĥ ψ⟩ over a family of trial states always approaches E₀ from above, never overshooting below the truth.

Step 2: Exact analytical variational bound for helium (Z_eff screening). Choose a product of two hydrogen-like 1s orbitals with an adjustable effective nuclear charge Z_eff (treating Z_eff as a variational parameter that accounts for one electron partially screening the nucleus from the other):

Ψ(r₁, r₂) = φ(r₁) φ(r₂),   φ(r) = (Z_eff³ / π)^{1/2} exp(−Z_eff r).

Because φ is the exact 1s eigenfunction of −½ ∇² − Z_eff / r with eigenvalue −Z_eff² / 2, we can rewrite each single-electron operator by adding and subtracting Z_eff / r:

−½ ∇² − Z / r = (−½ ∇² − Z_eff / r) + (Z_eff − Z) / r.

For a 1s orbital of charge Z_eff, the expectation value of 1/r is ⟨1/r⟩ = ∫_0^∞ (4 Z_eff³ r² exp(−2 Z_eff r)) (1/r) dr = Z_eff. Therefore each electron contributes

⟨φ, (−½ ∇² − Z / r) φ⟩ = −½ Z_eff² + (Z_eff − Z) Z_eff = ½ Z_eff² − Z Z_eff.

For two electrons, the one-body sum is Z_eff² − 2 Z Z_eff. Next compute the electrostatic repulsion integral J = ∬ |φ(r₁)|² |φ(r₂)|² / |r₁ − r₂| d³r₁ d³r₂ using Newton's shell theorem! The potential at radius r₁ due to the spherically symmetric charge cloud |φ(r₂)|² = (Z_eff³ / π) exp(−2 Z_eff r₂) is

V_H(r₁) = (1 / r₁) ∫_0^{r₁} 4 π r₂² |φ(r₂)|² dr₂ + ∫_{r₁}^∞ 4 π r₂ |φ(r₂)|² dr₂
        = (1 / r₁) [1 − (1 + Z_eff r₁) exp(−2 Z_eff r₁)].

Integrating 4 π r₁² |φ(r₁)|² V_H(r₁) from 0 to ∞ with standard elementary integrals ∫_0^∞ x^n exp(−a x) dx = n! / a^{n+1} gives

J = (5 / 8) Z_eff.

Adding the one-body and two-body terms gives the exact trial energy as a quadratic in Z_eff:

E(Z_eff) = Z_eff² − 2 Z Z_eff + (5 / 8) Z_eff = Z_eff² − 2 (Z − 5/16) Z_eff.

Differentiate with respect to Z_eff and set dE/dZ_eff = 0:

2 Z_eff − 2 (Z − 5/16) = 0   ⟹   Z_eff* = Z − 5/16.

Substituting Z_eff* back gives the minimum variational energy

E_min = −(Z − 5/16)² Ha.

For helium (Z = 2), Z_eff* = 2 − 5/16 = 27/16 = 1.6875 and E_min = −(27/16)² = −2.847 66 Ha = −77.49 eV — already within 1.9% of the exact non-relativistic ground-state energy −2.903 72 Ha (−79.01 eV)!

Step 3: Full radial Hartree–Fock self-consistent field. Instead of restricting φ(r) to a bare exponential, allow the radial function u(r) = √(4 π) r φ(r) to vary freely subject to ∫ |u(r)|² dr = 1. Requiring δ(E[φ] − 2 ε_{1s} ∫ |φ|² d³r) = 0 yields the self-consistent radial Hartree–Fock integrodifferential equation:

[−½ d²/dr² − Z / r + V_H(r)] u(r) = ε_{1s} u(r),   V_H(r) = (1 / r) ∫_0^r |u(s)|² ds + ∫_r^∞ (|u(s)|² / s) ds.

Note carefully why the total energy is NOT 2 ε_{1s}: adding the two orbital energies ε_{1s} = ⟨h₁⟩ + J counts the electron–electron repulsion J twice! Subtracting the double-counted repulsion gives

E_HF = 2 ε_{1s} − J,   J = ∫_0^∞ |u(r)|² V_H(r) dr.

Iterating u → V_H → eigenvalue solve until convergence reaches the Hartree–Fock limit E_HF = −2.8617 Ha. The remaining 0.0420 Ha (1.14 eV) difference below E_HF is the electron correlation energy arising from the two electrons actively avoiding one another beyond a single product wavefunction.
:::

::: example ch33-ex1 Hydrogen Lyman-α, deuterium isotope shift, and helium SCF numbers
1. Lyman-α (2 → 1): With reduced-mass Rydberg energy ½ E_h = 13.598 287 eV, the 2 → 1 transition energy is ΔE = ½ E_h (1 − 1/4) = 10.198 715 eV. Converting via λ = h c / ΔE (with h c = 1239.841 98 eV nm) gives λ = 121.568 4 nm, agreeing with NIST ASD's measured vacuum wavelength 121.566 99 ± 0.000 20 nm to 1.2 parts in 10⁵ — the tiny residual is the O(α²) Dirac fine-structure splitting derived in {{ref:ch:36}}.
2. Protium vs deuterium H-α (3 → 2): Replacing the proton (m_p = 1836.15 m_e) by a deuteron (m_d = 3670.48 m_e) changes the reduced-mass factor from μ_H / m_e = 0.999 455 7 to μ_D / m_e = 0.999 727 6, a fractional increase of 2.72 × 10⁻⁴. Therefore D-α lies shorter than H-α (656.46 nm) by Δλ = −(2.72 × 10⁻⁴) × 656.46 nm = −0.179 nm — easily resolved in a grating spectrograph!
3. Helium ionization energy: Subtracting the exact He⁺ ground state (−Z² / 2 = −2.0000 Ha) from our three levels of theory gives first ionization energies of:
   - Bare unscreened product (Z_eff = 2): E = −4 + 5/4 = −2.750 Ha → I₁ = 0.750 Ha (20.41 eV, 17% too low).
   - Analytical screened product (Z_eff = 27/16): E = −2.8477 Ha → I₁ = 0.8477 Ha (23.07 eV).
   - Numerical radial Hartree–Fock (300 grid points, 25 sweeps): ε_{1s} = −0.916 Ha, J = 1.025 Ha, E_HF = −2.856 Ha → I₁ = 23.29 eV (converging to −2.8617 Ha / 23.45 eV as Δr → 0, vs measured 24.587 eV).
:::

::: sim
`worlds/equations/HYDROGEN_RADIAL_SHOOTING.scene` integrates the radial Schrödinger ODE {{num:eq:radial}} at E = −½ Ha, matching the exact bound state u(r) = r exp(−r) to 6 × 10⁻⁷ relative error at r = 8 a₀. Direct pure-Python radial eigenvalue shooting and self-consistent Helium Hartree–Fock live in `simulation/solvers/eigen_solver.py` (`radial_bound_states`, `helium_hartree_fock`), checked against `HYDROGEN_SERIES`, `HYDROGEN_LEVELS`, and `HELIUM_IONISATION` in `simulation/datasets/`.
:::

## Problems

::: problem ch33-p1 estimate
In muonic hydrogen, an electron is replaced by a negatively charged muon of mass m_μ = 206.768 m_e. Compute the reduced mass μ, the muonic Bohr radius a_{0,μ} in femtometres, and the 2 → 1 Lyman-α photon energy in keV. Compare a_{0,μ} with the proton charge radius r_p ≈ 0.84 fm and explain why muonic hydrogen is extraordinarily sensitive to proton size.
:::

::: problem ch33-p2 derivation
Verify explicitly by direct integration that for the 1s orbital ψ_{100}(r) = (π a₀³)^{−1/2} exp(−r / a₀), the average radius is ⟨r⟩ = (3/2) a₀ (larger than the most probable radius a₀), ⟨r²⟩ = 3 a₀², and ⟨1/r⟩ = 1 / a₀.
:::

::: problem ch33-p3 derivation
Check every step of the electrostatic shell integral J = ∬ |φ(r₁)|² |φ(r₂)|² / |r₁ − r₂| d³r₁ d³r₂ for φ(r) = (Z_eff³ / π)^{1/2} exp(−Z_eff r) to confirm that V_H(r₁) = (1 / r₁)[1 − (1 + Z_eff r₁) exp(−2 Z_eff r₁)] and J = (5 / 8) Z_eff.
:::

::: problem ch33-p4 derivation
Prove that the quantum Laplace–Runge–Lenz vector Â = (p̂ × L̂ − L̂ × p̂) / (2 μ) − (k) r̂ / r commutes with the Coulomb Hamiltonian Ĥ = p̂² / (2 μ) − k / r and verify the commutation relation [Â_i, Â_j] = (−2 i ħ / μ) Ĥ ε_{ijk} L̂_k.
:::

## Notes and references

- J. J. Balmer, "Notiz über die Spectrallinien des Wasserstoffs", *Annalen der Physik* 261, 80–87 (1885).
- N. Bohr, "On the Constitution of Atoms and Molecules", *Phil. Mag.* 26, 1–25 (1913).
- E. Schrödinger, "Quantisierung als Eigenwertproblem (Erste Mitteilung)", *Annalen der Physik* 384, 361–376 (1926).
- W. Pauli, "Über das Wasserstoffspektrum vom Standpunkt der neuen Quantenmechanik", *Z. Phys.* 36, 336–363 (1926).
- A. Kramida et al., *NIST Atomic Spectra Database (ver. 5.12)* (2024), `simulation/datasets/hydrogen_series.py`.
