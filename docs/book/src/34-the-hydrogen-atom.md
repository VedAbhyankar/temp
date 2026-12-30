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

By the chain rule, ∂/∂r_e = (m_e / M) ∂/∂R + ∂/∂r and ∂/∂r_p = (m_p / M) ∂/∂R − ∂/∂r. Squaring and dividing by 2 m_e and 2 m_p respectively, the cross terms (m_e / (2 m_e M) − m_p / (2 m_p M)) = 0 cancel identically. The total kinetic operator splits cleanly into free centre-of-mass motion plus relative motion with the reduced mass μ:

−(ħ² / (2 m_e)) ∇_e² − (ħ² / (2 m_p)) ∇_p² = −(ħ² / (2 M)) ∇_R² − (ħ² / (2 μ)) ∇_r²,

where

1 / μ = 1 / m_e + 1 / m_p   ⟹   μ = m_e m_p / (m_e + m_p) = m_e / (1 + m_e / m_p) = 0.999 455 68 m_e.

That tiny 0.054% reduced-mass shift immediately explains the gap between R_∞ = 1.097 373 × 10⁷ m⁻¹ and hydrogen's true R_H = (μ / m_e) R_∞ = 1.096 776 × 10⁷ m⁻¹, and it predicted the isotopic wavelength shift that led Harold Urey to discover deuterium in 1931.

::: proof Pickering's Zeta Puppis crisis and Bohr's ionized-helium rescue
In 1896 Williamina Fleming discovered peculiar spectral lines in the hot star Zeta Puppis that Edward Pickering and later Alfred Fowler (1912) fitted only by introducing forbidden *half-integer* indices into Balmer's law:

1 / λ = R_H [1 / (3/2)² − 1 / (m + 1/2)²]   (and 1 / 2² − 1 / (m + 1/2)²).

If those lines belonged to hydrogen, Bohr's integer angular-momentum quantization L = n ħ was broken. Bohr rescued the model in 1913 by multiplying and dividing the bracket by 4:

R_H [1 / (3/2)² − 1 / (m + 1/2)²] = 4 R_H [1 / 3² − 1 / (2 m + 1)²].

Setting Z = 2 in Bohr's hydrogen-like formula gives E_n = −Z² R_He⁺ h c / n² with Z² = 4: the Zeta Puppis lines were not hydrogen at all, but singly ionized helium (He⁺) ending on n₁ = 3 (odd and even k = 2m + 1, 2m + 2) and n₁ = 4! Better still, replacing the proton mass m_p by the four-times heavier helium nucleus m_He predicts a measurable shift between 4 R_H and R_He⁺:

R_He⁺ / (4 R_H) = (μ_He⁺ / μ_H) = (1 + m_e / m_p) / (1 + m_e / m_He) ≈ (1 + 5.446 × 10⁻⁴) / (1 + 1.371 × 10⁻⁴) = 1.000 407 5.

Fowler's high-precision laboratory discharge measurements gave 4 R_H = 438 710.4 cm⁻¹ versus R_He⁺ = 438 890.0 cm⁻¹, a ratio of 1.000 409—turning a lethal anomaly into the most dramatic early triumph of Bohr's model.
:::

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

::: figure hydrogen-radial-densities
{{svg:ch33.hydrogen_radial_densities}}
Numerical radial probability densities Pₙₗ(r) = |uₙₗ(r)|² for the 1s, 2s, and 2p hydrogen bound states, showing the single radial node of 2s and centrifugal suppression of 2p near r = 0.
:::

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

Now add [2/ρ − l(l+1)/ρ² − κ²] w from the radial equation. Both the l(l+1)/ρ² centrifugal term AND the κ² asymptotic term cancel identically, leaving the confluent hypergeometric (Laguerre) equation:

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

(Including the two electron spin states of {{ref:ch:35}} gives 2 n² = 2, 8, 18, 32 — the shell capacities of the periodic table.) This degeneracy across different angular momenta l is special to the exact 1/r potential: in addition to angular momentum L̂, the Coulomb Hamiltonian commutes with the Hermitian Laplace–Runge–Lenz vector Â = (p̂ × L̂ − L̂ × p̂) / (2 μ) − (e² / (4 π ε₀)) r̂ / r, which connects states of different l at fixed n and generates an SO(4) symmetry on each bound energy shell.
:::

Check the lowest exact normalized hydrogen radial wavefunctions directly from the recurrence:
- 1s state (n = 1, l = 0, n_r = 0): κ = 1, w(ρ) = c₀ (constant), so u_{10}(ρ) = 2 ρ exp(−ρ) and ψ_{100}(r) = (π a₀³)^{−1/2} exp(−r / a₀). The radial probability density P_{10}(r) = |u_{10}(r)|² = (4 r² / a₀³) exp(−2 r / a₀) peaks where d/dr (r² exp(−2 r / a₀)) = 0, i.e., at r = a₀ — Bohr's radius reappears as the *most probable* radius of a spherical probability cloud.
- 2s state (n = 2, l = 0, n_r = 1): κ = 1/2, recurrence gives c₁ / c₀ = (2 · ½ · 1 − 2) / (1 · 2) = −½, so w(ρ) = c₀ (1 − ρ/2), giving one radial node at r = 2 a₀.
- 2p states (n = 2, l = 1, n_r = 0): κ = 1/2, w(ρ) = c₀, so u_{21}(ρ) ∝ ρ² exp(−ρ/2) with zero radial nodes.

## Sommerfeld's relativistic ellipses and fine structure {#sec:sommerfeld}

Bohr's circular orbits predicted a single sharp frequency for each transition n₂ → n₁, yet high-resolution spectroscopy already resolved hydrogen's H-α line as a narrow doublet separated by roughly 0.014 nm. In 1916 Arnold Sommerfeld generalized the model to elliptical orbits with two quantum numbers (radial n_r ≥ 0 and azimuthal k ≥ 1, total n = n_r + k) and included special-relativistic mass variation.

::: proof Sommerfeld's relativistic rosette and O(α⁴) fine-structure formula
In polar coordinates (r, φ) around a nucleus of charge Z e, the relativistic energy–momentum relation is (E + Z e² / (4 π ε₀ r))² = (p_r² + L² / r²) c² + m_e² c⁴, where the canonical angular momentum L = k ħ is conserved. Solving for the radial momentum p_r yields

p_r² = (1 / c²) [E + Z e² / (4 π ε₀ r)]² − m_e² c² − L² / r².

Expand the square on the right and collect the 1 / r² terms together. Defining the dimensionless fine-structure constant

α = e² / (4 π ε₀ ħ c) ≈ 1 / 137.035 999,

the coefficient of −1 / r² becomes L² − (Z e² / (4 π ε₀ c))² = ħ² (k² − α² Z²). Relativistic inertia weakens the effective centrifugal barrier slightly, turning the closed Keplerian ellipse into a steadily precessing *rosette* whose perihelion advances per revolution by

Δφ = 2 π [(1 − α² Z² / k²)^{−1/2} − 1] ≈ π α² Z² / k².

Evaluating the Sommerfeld phase-space integrals ∮ p_φ dφ = k h and ∮ p_r dr = n_r h by contour integration gives the exact fine-structure energy spectrum (remarkably identical to the full 1928 Dirac spectrum when k is replaced by j + ½):

E_{n, k} = m_e c² [1 + α² Z² / (n_r + √(k² − α² Z²))²]^{−1/2} − m_e c².  {#eq:sommerfeld-energy}

Expand {{num:eq:sommerfeld-energy}} in powers of α² Z² using (1 + u)^{−1/2} = 1 − ½ u + ⅜ u² + … and √(k² − α² Z²) = k − α² Z² / (2 k) + … with n = n_r + k:

E_{n, k} = −(m_e c² α² Z² / (2 n²)) [1 + (α² Z² / n²) (n / k − 3 / 4) + O(α⁴ Z⁴)].

For hydrogen's n = 2 shell (k = 1 vs k = 2, Z = 1), the leading splitting is ΔE = (m_e c² α⁴ / 32) = 4.53 × 10⁻⁵ eV (10.95 GHz), matching the observed Balmer doublet splitting to remarkable accuracy.
:::

::: figure sommerfeld-rosette-fig
{{svg:qm05.sommerfeld_rosette}}
Numerical central-force integration showing relativistic perihelion advance (Bohr–Sommerfeld rosette) arising from the −α² Z² / r² shift in the effective centrifugal barrier.
:::

## Radial moments, the virial theorem, and Hellmann–Feynman {#sec:radial-moments}

Knowing the eigenvalues E_n = −E_h / (2 n²) tells us the unperturbed spectral lines, yet as soon as hydrogen sits inside an electric field, a magnetic field, or a relativistic spin–orbit potential (proportional to 1/r³), we need exact averages of powers of r such as ⟨r⟩, ⟨1/r⟩, and ⟨1/r²⟩ across arbitrary (n, l) orbitals. Rather than wrestling with associated Laguerre polynomial integrals one by one, two general theorems deliver all of them in a few transparent lines.

### Explicit low-lying radial normalizations

Recall the elementary Gamma integral for any non-negative integer k and positive rate α:

∫_0^∞ r^k exp(−α r) dr = k! / α^(k+1).

Let us normalize the first three hydrogen radial functions R_{nl}(r) = u_{nl}(r) / r using ∫_0^∞ |u_{nl}(r)|² dr = ∫_0^∞ r² |R_{nl}(r)|² dr = 1:
- 1s (n = 1, l = 0): u₁₀(r) = C r exp(−r / a₀). Integrating C² ∫_0^∞ r² exp(−2 r / a₀) dr = C² · 2! / (2 / a₀)³ = C² a₀³ / 4 = 1 yields C = 2 / a₀^(3/2), so R₁₀(r) = 2 a₀^(−3/2) exp(−r / a₀).
- 2s (n = 2, l = 0): u₂₀(r) = C r (1 − r / (2 a₀)) exp(−r / (2 a₀)). Expanding the square gives r² − r³ / a₀ + r⁴ / (4 a₀²), and integrating against exp(−r / a₀) term by term gives C² [2! a₀³ − (3! / a₀) a₀⁴ + (4! / (4 a₀²)) a₀⁵] = C² a₀³ (2 − 6 + 6) = 2 C² a₀³ = 1, so R₂₀(r) = (1 / √2) a₀^(−3/2) (1 − r / (2 a₀)) exp(−r / (2 a₀)).
- 2p (n = 2, l = 1): u₂₁(r) = C r² exp(−r / (2 a₀)). Integrating C² ∫_0^∞ r⁴ exp(−r / a₀) dr = C² · 4! a₀⁵ = 24 C² a₀⁵ = 1 yields C = 1 / (√24 a₀^(5/2)), so R₂₁(r) = (1 / √24) a₀^(−3/2) (r / a₀) exp(−r / (2 a₀)).

Notice a subtle physical contrast between 2s and 2p: both share the exact same energy E₂ = −E_h / 8, yet 2s has an inner probability peak near r ≈ 0.5 a₀ (penetrating right to the nucleus where |ψ₂₀₀(0)|² = 1 / (8 π a₀³) > 0), whereas 2p vanishes at r = 0 because of the l = 1 centrifugal barrier. In multi-electron atoms, that inner 2s penetration experiences less screening from core electrons, pulling 2s strictly below 2p — the reason the periodic table fills 2s before 2p and 4s before 3d.

::: proof The quantum virial theorem and Hellmann–Feynman radial averages
Step 1: Quantum virial theorem. Consider any stationary normalized eigenstate |ψ⟩ of Ĥ = p̂² / (2 μ) + V(r̂) with eigenvalue E. Compute the expectation value of the commutator [r̂ · p̂, Ĥ]:

⟨ψ | [r̂ · p̂, Ĥ] | ψ⟩ = ⟨ψ | (r̂ · p̂) Ĥ − Ĥ (r̂ · p̂) | ψ⟩ = E ⟨ψ | r̂ · p̂ | ψ⟩ − E ⟨ψ | r̂ · p̂ | ψ⟩ = 0,

because Ĥ is self-adjoint and acts on both ⟨ψ| and |ψ⟩ with the same scalar E. Now evaluate [r̂ · p̂, Ĥ] explicitly using [x̂_j, p̂_k] = i ħ δ_jk:

- Kinetic part: [x̂_j p̂_j, p̂_k²] = [x̂_j, p̂_k²] p̂_j = (2 i ħ δ_jk p̂_k) p̂_j. Summing over j and k gives [r̂ · p̂, p̂² / (2 μ)] = 2 i ħ (p̂² / (2 μ)) = 2 i ħ T̂.
- Potential part: [x̂_j p̂_j, V(r̂)] = x̂_j [p̂_j, V(r̂)] = x̂_j (−i ħ ∂V / ∂x_j) = −i ħ (r̂ · ∇V).

Combining both parts and dividing by i ħ proves the quantum virial theorem:

2 ⟨T̂⟩ = ⟨r̂ · ∇V(r̂)⟩.  {#eq:virial}

For a power-law potential V(r) = c r^k, Euler's homogeneous function identity gives r · ∇V = k V, so 2 ⟨T̂⟩ = k ⟨V̂⟩. For Coulomb's law (k = −1), 2 ⟨T̂⟩ = −⟨V̂⟩. Combining with E_n = ⟨T̂⟩ + ⟨V̂⟩ yields immediately

⟨T̂⟩ = −E_n = +E_h / (2 n²),   ⟨V̂⟩ = 2 E_n = −E_h / n².

Since V(r) = −e² / (4 π ε₀ r) = −E_h a₀ / r, dividing ⟨V̂⟩ = −E_h / n² by −E_h a₀ delivers the first exact radial moment for EVERY orbital (n, l):

⟨1 / r⟩ = 1 / (n² a₀).

Step 2: Hellmann–Feynman theorem. Suppose a Hamiltonian Ĥ(λ) depends smoothly on a real parameter λ, with normalized eigenstate |ψ(λ)⟩ satisfying Ĥ(λ) |ψ(λ)⟩ = E(λ) |ψ(λ)⟩ and ⟨ψ(λ) | ψ(λ)⟩ = 1. Differentiate E(λ) = ⟨ψ(λ) | Ĥ(λ) | ψ(λ)⟩ using the product rule:

∂E/∂λ = ⟨∂ψ/∂λ | Ĥ | ψ⟩ + ⟨ψ | (∂Ĥ/∂λ) | ψ⟩ + ⟨ψ | Ĥ | ∂ψ/∂λ⟩.

Substitute Ĥ |ψ⟩ = E |ψ⟩ and ⟨ψ| Ĥ = E ⟨ψ| in the first and third terms:

∂E/∂λ = E [⟨∂ψ/∂λ | ψ⟩ + ⟨ψ | ∂ψ/∂λ⟩] + ⟨ψ | (∂Ĥ/∂λ) | ψ⟩ = E ∂/∂λ ⟨ψ | ψ⟩ + ⟨∂Ĥ/∂λ⟩.

Because ⟨ψ | ψ⟩ = 1 is constant, its derivative is zero, proving the Hellmann–Feynman theorem:

∂E / ∂λ = ⟨ψ(λ) | ∂Ĥ / ∂λ | ψ(λ)⟩.  {#eq:hellmann}

Step 3: Exact ⟨1 / r²⟩ from differentiating with respect to l. Treat the angular momentum label l in the radial Hamiltonian {{num:eq:radial}} as a continuous real parameter while holding the radial node count n_r fixed (so n(l) = n_r + l + 1 and ∂n/∂l = 1). Then:

∂Ĥ_rad / ∂l = ħ² (2 l + 1) / (2 μ r²),

while differentiating E(l) = −μ e⁴ / (32 π² ε₀² ħ² (n_r + l + 1)²) = −ħ² / (2 μ a₀² n²) gives

∂E / ∂l = +ħ² / (μ a₀² n³).

Equating the two via {{num:eq:hellmann}} and dividing by ħ² (2 l + 1) / (2 μ) gives the exact inverse-square moment in two lines:

⟨1 / r²⟩ = 1 / (n³ (l + ½) a₀²).

(A parallel Kramers recurrence gives ⟨r⟩ = (a₀ / 2) [3 n² − l(l + 1)] and ⟨r²⟩ = (n² a₀² / 2) [5 n² + 1 − 3 l(l + 1)]. Notice that at fixed n, circular states with maximal l = n − 1 have the smallest average radius ⟨r⟩ = n (n + ½) a₀ and tightest radial spread, whereas l = 0 s-states stretch out to ⟨r⟩ = (3/2) n² a₀ while still penetrating to r = 0.)
:::

## Perturbation theory: the linear Stark effect and the Zeeman splitting {#sec:perturbation}

Very few Hamiltonians in nature admit closed-form Frobenius solutions. Once an atom sits in a weak external electric field, a laboratory magnetic field, or relativistic fine-structure interactions, we split the Hamiltonian into an exactly solved unperturbed part Ĥ₀ plus a small perturbation λ Ŵ:

Ĥ(λ) = Ĥ₀ + λ Ŵ,   where Ĥ₀ |n⁰⟩ = E_n⁰ |n⁰⟩.

Rayleigh–Schrödinger perturbation theory expands both the exact eigenvalue and eigenstate as power series in the bookkeeping parameter λ (set to λ = 1 at the end):

E_n(λ) = E_n⁰ + λ E_n¹ + λ² E_n² + ...,
|n(λ)⟩ = |n⁰⟩ + λ |n¹⟩ + λ² |n²⟩ + ...,

choosing intermediate normalization ⟨n⁰ | n(λ)⟩ = 1, which forces ⟨n⁰ | n¹⟩ = ⟨n⁰ | n²⟩ = ... = 0 (all state corrections are orthogonal to |n⁰⟩).

### Non-degenerate first and second-order shifts

Substitute both series into (Ĥ₀ + λ Ŵ) |n(λ)⟩ = E_n(λ) |n(λ)⟩ and collect equal powers of λ:

- Order λ⁰:  Ĥ₀ |n⁰⟩ = E_n⁰ |n⁰⟩ (satisfied identically).
- Order λ¹:  (Ĥ₀ − E_n⁰) |n¹⟩ = (E_n¹ − Ŵ) |n⁰⟩.
- Order λ²:  (Ĥ₀ − E_n⁰) |n²⟩ = (E_n¹ − Ŵ) |n¹⟩ + E_n² |n⁰⟩.

Take the inner product of the order-λ¹ equation with ⟨n⁰|. Since ⟨n⁰ | (Ĥ₀ − E_n⁰) = 0, the left-hand side vanishes identically, leaving the first-order energy shift:

E_n¹ = ⟨n⁰ | Ŵ | n⁰⟩.  {#eq:pt1}

In words: to first order, the energy shifts simply by the expectation value of the perturbation in the unperturbed state.

Next take the inner product of the order-λ¹ equation with any other unperturbed eigenstate ⟨m⁰| (m ≠ n, assuming E_m⁰ ≠ E_n⁰). Since ⟨m⁰ | n⁰⟩ = 0 and ⟨m⁰ | (Ĥ₀ − E_n⁰) = (E_m⁰ − E_n⁰) ⟨m⁰|, we read off every expansion coefficient of |n¹⟩ immediately:

⟨m⁰ | n¹⟩ = ⟨m⁰ | Ŵ | n⁰⟩ / (E_n⁰ − E_m⁰)   ⟹   |n¹⟩ = ∑_{m ≠ n} [⟨m⁰ | Ŵ | n⁰⟩ / (E_n⁰ − E_m⁰)] |m⁰⟩.

Finally take the inner product of the order-λ² equation with ⟨n⁰|. Again the left side vanishes, and ⟨n⁰ | n¹⟩ = 0 drops the E_n¹ term, leaving E_n² = ⟨n⁰ | Ŵ | n¹⟩. Plugging in our expansion of |n¹⟩ yields the second-order energy shift:

E_n² = ∑_{m ≠ n} |⟨m⁰ | Ŵ | n⁰⟩|² / (E_n⁰ − E_m⁰).  {#eq:pt2}

Notice two structural consequences of {{num:eq:pt2}}: first, nearby levels repel one another (a higher state m with E_m⁰ > E_n⁰ pushes E_n downward, while a lower state pushes E_n upward); second, for the ground state (E₀⁰ < E_m⁰ for every m > 0), every single denominator is negative, so the second-order shift E₀² is ALWAYS strictly negative (consistent with the variational upper bound.).

### Degenerate perturbation theory and the linear Stark effect

What happens when E_m⁰ = E_n⁰ for distinct states in the same energy shell — such as hydrogen's fourfold-degenerate n = 2 manifold (|2s⟩, |2p₀⟩, |2p₊₁⟩, |2p₋₁⟩)? The denominator E_n⁰ − E_m⁰ in {{num:eq:pt2}} blows up unless the perturbation matrix W_{ab} = ⟨a⁰ | Ŵ | b⁰⟩ is diagonalized *inside* the degenerate subspace first. Projecting the order-λ¹ equation onto every basis state ⟨a⁰| inside the degenerate subspace D gives the finite secular eigenvalue problem

∑_{b ∈ D} W_{ab} c_b = E¹ c_a.

Apply this immediately to the Stark effect: place a hydrogen atom in a uniform external electric field E_ext pointing along +z, so the electron (charge −e) feels perturbation

Ŵ = +e E_ext z = +e E_ext r cos θ.

Check the 1s ground state first: since 1s is non-degenerate and spherically symmetric (even parity under r → −r), while z is odd parity, E_{1s}¹ = ⟨1s | e E_ext z | 1s⟩ = 0 identically. Hydrogen's ground state has no permanent electric dipole moment and exhibits only a tiny quadratic Stark shift E_{1s}² = −½ α_pol E_ext² (with polarizability α_pol = (9/2) (4 π ε₀) a₀³).

Now examine the fourfold-degenerate n = 2 shell {|2s⟩, |2p₀⟩, |2p₊₁⟩, |2p₋₁⟩}. Two exact symmetries eliminate 14 of the 16 entries of the 4×4 matrix W_{ab}:
1. Azimuthal symmetry: Ŵ = e E_ext r cos θ commutes with L̂_z, so ⟨n l' m' | z | n l m⟩ = 0 unless m' = m. Thus |2p₊₁⟩ and |2p₋₁⟩ do not couple to anything else and have E¹ = 0.
2. Parity selection rule: under inversion r → −r, spherical harmonics transform as Y_l^m → (−1)^l Y_l^m, while z → −z is odd. Therefore ⟨2s | z | 2s⟩ = 0 and ⟨2p₀ | z | 2p₀⟩ = 0!

Only the off-diagonal coupling between |2s⟩ (even, m = 0) and |2p₀⟩ (odd, m = 0) survives. Compute it explicitly from our normalized wavefunctions above:

⟨2s | z | 2p₀⟩ = [∫_0^∞ r² R₂₀(r) · r · R₂₁(r) dr] · [∬ (Y₀⁰)* cos θ Y₁⁰ dΩ].

Evaluate the angular integral first (with Y₀⁰ = 1/√(4 π) and Y₁⁰ = √(3 / (4 π)) cos θ, dΩ = sin θ dθ dφ):

∬ (Y₀⁰)* cos θ Y₁⁰ dΩ = (√3 / (4 π)) · (2 π) ∫_0^π cos² θ sin θ dθ = (√3 / 2) · (2 / 3) = 1 / √3.

Now evaluate the radial integral using R₂₀ R₂₁ = (1 / (4 √3 a₀⁴)) (1 − r / (2 a₀)) r exp(−r / a₀):

∫_0^∞ r³ R₂₀(r) R₂₁(r) dr = (1 / (4 √3 a₀⁴)) ∫_0^∞ (r⁴ − r⁵ / (2 a₀)) exp(−r / a₀) dr
                         = (1 / (4 √3 a₀⁴)) [4! a₀⁵ − (5! / (2 a₀)) a₀⁶]
                         = (a₀ / (4 √3)) [24 − 60] = −9 a₀ / √3 = −3 √3 a₀.

Multiply the radial and angular factors together: the √3 cancels cleanly, giving

⟨2s | z | 2p₀⟩ = (−3 √3 a₀) · (1 / √3) = −3 a₀   ⟹   W_{2s, 2p₀} = −3 e E_ext a₀.

The secular matrix in the {|2s⟩, |2p₀⟩} subspace is therefore

W = [[ 0,          −3 e E_ext a₀ ],
     [ −3 e E_ext a₀,  0         ]].

Its eigenvalues and eigenvectors are immediate:

E¹ = ±3 e E_ext a₀,   |±⟩ = (1 / √2) (|2s⟩ ∓ |2p₀⟩),

while |2p₊₁⟩ and |2p₋₁⟩ stay unshifted at E¹ = 0. An external electric field mixes 2s and 2p₀ into polarized hybrid orbitals carrying a permanent electric dipole moment ±3 e a₀, splitting the n = 2 level linearly into three distinct components — exactly as Johannes Stark observed in canal rays in 1913.

### The orbital Zeeman effect

Now place the hydrogen atom in a uniform magnetic field B = B₀ ẑ. Recall from electromagnetism that the magnetic vector potential for a uniform field in the symmetric gauge is A = ½ (B × r) (verify: ∇ × (½ B × r) = B identically, and ∇ · A = 0). Replacing the canonical momentum p̂ by the kinetic momentum p̂ + e A (for electron charge q = −e) in the kinetic Hamiltonian gives

Ĥ = (p̂ + e A)² / (2 m_e) + V(r)
  = p̂² / (2 m_e) + V(r) + (e / (2 m_e)) (p̂ · A + A · p̂) + (e² / (2 m_e)) A².

Because ∇ · A = 0, p̂ commutes with A, so p̂ · A + A · p̂ = 2 A · p̂ = (B × r) · p̂ = B · (r × p̂) = B · L̂! The Hamiltonian splits cleanly into three terms:

Ĥ = Ĥ₀ + (μ_B / ħ) B₀ L̂_z + (e² B₀² / (8 m_e)) (x² + y²),

where we defined the Bohr magneton

μ_B = e ħ / (2 m_e) = 9.274 01 × 10⁻²⁴ J/T = 5.788 38 × 10⁻⁵ eV/T.

Look at the ratio between the quadratic diamagnetic term and the linear paramagnetic term for a laboratory field B₀ = 1 T on an atomic orbital of radius a₀:
- Paramagnetic shift: μ_B B₀ = 5.79 × 10⁻⁵ eV.
- Diamagnetic shift: e² B₀² a₀² / (8 m_e) ≈ 6.1 × 10⁻¹¹ eV — six orders of magnitude smaller. (Only in the 10⁸ T magnetic fields of white dwarfs and magnetars does the diamagnetic term compete with the Coulomb potential.)

Ignoring the tiny diamagnetic term, every spherical harmonic eigenstate |n l m⟩ is ALREADY an exact eigenstate of L̂_z with eigenvalue m ħ, so first-order perturbation theory is exact for the orbital motion:

ΔE_Zeeman = m μ_B B₀,   m = −l, ..., +l.

Because electric dipole selection rules allow only Δm = 0, ±1, every spectral line splits into a symmetric Lorentz triplet of frequencies ν₀ and ν₀ ± μ_B B₀ / h — the normal Zeeman effect observed by Pieter Zeeman in 1896. Yet most spectral lines in nature — including sodium's famous yellow D doublet and hydrogen's own H-α line at weak fields — split into *even* numbers of lines (four, six, or more) with anomalous spacings that pure orbital angular momentum L̂ can never produce. Resolving that anomaly forces us to introduce intrinsic electron spin in {{ref:ch:35}}.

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

For two electrons, the one-body sum is Z_eff² − 2 Z Z_eff. Next compute the electrostatic repulsion integral J = ∬ |φ(r₁)|² |φ(r₂)|² / |r₁ − r₂| d³r₁ d³r₂ using Newton's shell theorem. The potential at radius r₁ due to the spherically symmetric charge cloud |φ(r₂)|² = (Z_eff³ / π) exp(−2 Z_eff r₂) is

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

For helium (Z = 2), Z_eff* = 2 − 5/16 = 27/16 = 1.6875 and E_min = −(27/16)² = −2.847 66 Ha = −77.49 eV — already within 1.9% of the exact non-relativistic ground-state energy −2.903 72 Ha (−79.01 eV).

Step 3: Full radial Hartree–Fock self-consistent field. Instead of restricting φ(r) to a bare exponential, allow the radial function u(r) = √(4 π) r φ(r) to vary freely subject to ∫ |u(r)|² dr = 1. Requiring δ(E[φ] − 2 ε_{1s} ∫ |φ|² d³r) = 0 yields the self-consistent radial Hartree–Fock integrodifferential equation:

[−½ d²/dr² − Z / r + V_H(r)] u(r) = ε_{1s} u(r),   V_H(r) = (1 / r) ∫_0^r |u(s)|² ds + ∫_r^∞ (|u(s)|² / s) ds.

Note carefully why the total energy is NOT 2 ε_{1s}: adding the two orbital energies ε_{1s} = ⟨h₁⟩ + J counts the electron–electron repulsion J twice. Subtracting the double-counted repulsion gives

E_HF = 2 ε_{1s} − J,   J = ∫_0^∞ |u(r)|² V_H(r) dr.

Iterating u → V_H → eigenvalue solve until convergence reaches the Hartree–Fock limit E_HF = −2.8617 Ha. The remaining 0.0420 Ha (1.14 eV) difference below E_HF is the electron correlation energy arising from the two electrons actively avoiding one another beyond a single product wavefunction.
:::

::: example ch33-ex1 Hydrogen Lyman-α, deuterium isotope shift, and helium SCF numbers
1. Lyman-α (2 → 1): With reduced-mass Rydberg energy ½ E_h = 13.598 287 eV, the 2 → 1 transition energy is ΔE = ½ E_h (1 − 1/4) = 10.198 715 eV. Converting via λ = h c / ΔE (with h c = 1239.841 98 eV nm) gives λ = 121.568 4 nm, agreeing with NIST ASD's measured vacuum wavelength 121.566 99 ± 0.000 20 nm to 1.2 parts in 10⁵ — the tiny residual is the O(α²) Dirac fine-structure splitting derived in {{ref:ch:37}}.
2. Protium vs deuterium H-α (3 → 2): Replacing the proton (m_p = 1836.15 m_e) by a deuteron (m_d = 3670.48 m_e) changes the reduced-mass factor from μ_H / m_e = 0.999 455 7 to μ_D / m_e = 0.999 727 6, a fractional increase of 2.72 × 10⁻⁴. Therefore D-α lies shorter than H-α (656.46 nm) by Δλ = −(2.72 × 10⁻⁴) × 656.46 nm = −0.179 nm — easily resolved in a grating spectrograph.
3. Helium ionization energy: Subtracting the exact He⁺ ground state (−Z² / 2 = −2.0000 Ha) from our three levels of theory gives first ionization energies of:
   - Bare unscreened product (Z_eff = 2): E = −4 + 5/4 = −2.750 Ha → I₁ = 0.750 Ha (20.41 eV, 17% too low).
   - Analytical screened product (Z_eff = 27/16): E = −2.8477 Ha → I₁ = 0.8477 Ha (23.07 eV).
   - Numerical radial Hartree–Fock (300 grid points, 25 sweeps): ε_{1s} = −0.916 Ha, J = 1.025 Ha, E_HF = −2.856 Ha → I₁ = 23.29 eV (converging to −2.8617 Ha / 23.45 eV as Δr → 0, vs measured 24.587 eV).
:::

::: sim
`worlds/equations/HYDROGEN_RADIAL_SHOOTING.scene` integrates the radial Schrödinger ODE {{num:eq:radial}} at E = −½ Ha, matching the exact bound state u(r) = r exp(−r) to 6 × 10⁻⁷ relative error at r = 8 a₀. Direct pure-Python radial eigenvalue shooting and self-consistent Helium Hartree–Fock live in `simulation/solvers/eigen_solver.py` (`radial_bound_states`, `helium_hartree_fock`), checked against `HYDROGEN_SERIES`, `HYDROGEN_LEVELS`, and `HELIUM_IONISATION` in `simulation/datasets/`. Additional runs live in `worlds/qm_series/` (`QM_07_PICKERING_HELIUM_REDUCED_MASS.scene`, `QM_10_SOMMERFELD_PRECESSION.scene`, `QM_33_STARK_QUANTUM_WELL.scene`).
:::

Hydrogen's spherical harmonics, reduced-mass shift, Sommerfeld fine structure, and Stark splittings confirm that the three-dimensional wave equation captures atomic geometry to parts in 10⁵. Yet even in hydrogen's simplest spectrum, one stark discrepancy refuses to vanish: spectral doublets split into even numbers of Zeeman lines, and silver atoms shot through an inhomogeneous magnet divide cleanly into two spots rather than an odd integer 2 l + 1. Resolving that two-valuedness forces Chapter 35 to introduce intrinsic electron spin, entanglement, and the statistics of indistinguishable particles.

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
