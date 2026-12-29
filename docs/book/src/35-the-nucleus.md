# The nucleus

In 1909 Hans Geiger and Ernest Marsden aimed alpha particles from a radon source at a gold foil 400 nm thick and found roughly one in eight thousand bouncing back into the forward hemisphere. Ernest Rutherford (1911) recognized that a diffuse Thomson sphere of positive charge could never produce a large-angle deflection in a single encounter: the entire positive charge Z e and almost all the mass of the atom had to sit inside a compact nucleus of radius below 10⁻¹⁴ m. Understanding the nucleus required three tools: Coulomb scattering kinematics, quantum barrier penetration for alpha decay, and the interplay of short-range strong attraction, Coulomb repulsion, and Pauli exclusion across the nuclide chart.

## Rutherford's differential cross section {#sec:rutherford}

Consider a projectile of charge z e, mass m, and asymptotic kinetic energy E = ½ m v₀² approaching a fixed target nucleus of charge Z e with impact parameter b. The trajectory is a repulsive hyperbolic Kepler orbit ({{ref:ch:10}}) with eccentricity e_orb = √(1 + (b / d₀)²), where d₀ = z Z e² / (4 π ε₀ (2 E)) is half the distance of closest approach in a head-on collision.

::: proof Exact Rutherford scattering formula
On a hyperbolic orbit, the asymptotes lie at angles ±ψ where cos ψ = −1 / e_orb, so the deflection angle θ = π − 2 ψ satisfies

cot(θ/2) = tan ψ = √(e_orb² − 1) = b / d₀,   b(θ) = d₀ cot(θ/2).

Particles entering the annular impact-parameter ring 2 π b |db| scatter into the solid angle dΩ = 2 π sin θ |dθ|. Differentiating b(θ) gives |db/dθ| = d₀ / (2 sin²(θ/2)), whence

dσ/dΩ = (b / sin θ) |db/dθ| = [d₀ cot(θ/2) / (2 sin(θ/2) cos(θ/2))] · [d₀ / (2 sin²(θ/2))] = (d₀/2)² / sin⁴(θ/2) = [z Z e² / (16 π ε₀ E)]² csc⁴(θ/2).

Remarkably, the exact quantum Coulomb scattering amplitude reproduces this same csc⁴(θ/2) angular distribution identically.
:::

## Nuclear binding and the semi-empirical mass formula {#sec:semf}

Atomic mass measurements (AME 2020) show that a nucleus of Z protons and N = A − Z neutrons weighs less than its separated constituents by the binding energy B(Z, A) = [Z m_p + N m_n − M(Z, A)] c². Across heavy nuclei, B/A stays nearly flat near 8.5 MeV/nucleon—proving that the nuclear force saturates over short distances (~1.5 fm) rather than growing as A² like long-range gravity. Treating the nucleus as an incompressible degenerate Fermi liquid drop of radius R = r₀ A^{1/3} (r₀ ≈ 1.2 fm) yields the Bethe–Weizsäcker formula:

B(Z, A) = a_V A − a_S A^{2/3} − a_C Z(Z − 1) A^{-1/3} − a_A (A − 2 Z)² / A + δ(Z, A).  {#eq:semf}

Here a_V ≈ 15.6 MeV is volume cohesion, −a_S A^{2/3} corrects unsaturated surface nucleons, −a_C Z(Z − 1) A^{-1/3} is the electrostatic self-energy (3/5) Z(Z − 1) e² / (4 π ε₀ R), −a_A (A − 2 Z)² / A penalizes neutron–proton asymmetry via the Pauli exclusion principle, and δ captures spin-pairing between like nucleons.

## Alpha decay as quantum tunnelling (Gamow 1928) {#sec:gamow}

Alpha-emitting nuclei span more than twenty-four orders of magnitude in half-life—from 3 × 10⁻⁷ s (²¹²Po, Q_α = 8.95 MeV) to 1.4 × 10¹⁰ yr (²³²Th, Q_α = 4.08 MeV)—while their alpha energies vary by barely a factor of two. George Gamow (1928) and Gurney–Condon (1928) explained this dramatic sensitivity by tunnelling across the Coulomb barrier V(r) = 2 Z_d e² / (4 π ε₀ r) between nuclear contact R and the outer classical turning point b = 2 Z_d e² / (4 π ε₀ Q_α).

::: proof WKB Gamow tunnelling integral and the Geiger–Nuttall law
In the Wentzel–Kramers–Brillouin approximation, the barrier transmission probability is T ≈ exp(−2 G), where the Gamow exponent is

G = (1/ħ) ∫_R^b √(2 μ [V(r) − Q_α]) dr = (√(2 μ Q_α) b / ħ) ∫_{R/b}^1 √(1/x − 1) dx.

Substitute x = cos² u (dx = −2 cos u sin u du) with cos² u₀ = R / b:

∫_{R/b}^1 √(1/x − 1) dx = 2 ∫_0^{u₀} sin² u du = u₀ − sin u₀ cos u₀ = arccos(√(R/b)) − √((R/b)(1 − R/b)).

For R ≪ b, u₀ ≈ π/2 − √(R/b), so the leading term is π/2 − 2 √(R/b) and

2 G ≈ (2 π Z_d z e² / (4 π ε₀ ħ v)) − 4 √(2 μ Z_d z e² R / (4 π ε₀ ħ²)).

Taking logarithms yields the Geiger–Nuttall linear relation log₁₀ t_{1/2} = A Z_d / √Q_α + B. Because the prefactor 2 G lies near 50–90, a 10 per cent change in Q_α shifts t_{1/2} by several orders of magnitude.
:::

## Radioactive decay chains and Bateman's rate equations {#sec:bateman}

When an isotope N₁ decays with rate constant λ₁ = ln(2)/t_{1/2,1} into a daughter N₂ (decay constant λ₂), which in turn feeds N₃, ..., the coupled populations obey the linear first-order system

dN₁/dt = −λ₁ N₁,   dN_k/dt = λ_{k−1} N_{k−1} − λ_k N_k   (k ≥ 2).  {#eq:bateman}

::: proof Exact Bateman solution and secular equilibrium
Write the system in lower-bidiagonal matrix form dN/dt = L N with initial condition N(0) = (N₁(0), 0, ..., 0)ᵀ. When all decay constants λ_j are distinct, taking Laplace transforms gives Ñ_k(s) = N₁(0) (∏_{j=1}^{k−1} λ_j) / ∏_{j=1}^k (s + λ_j). Partial-fraction decomposition and inversion yield Bateman's (1910) closed form:

N_k(t) = N₁(0) (∏_{j=1}^{k−1} λ_j) ∑_{i=1}^k [exp(−λ_i t) / ∏_{m ≠ i} (λ_m − λ_i)].

When the parent is vastly longer-lived than its daughter (λ₁ ≪ λ₂), for times λ₂⁻¹ ≪ t ≪ λ₁⁻¹ the transient exp(−λ₂ t) vanishes while exp(−λ₁ t) ≈ 1, so λ₂ N₂(t) / (λ₁ N₁(t)) → 1 − exp(−λ₂ t) → 1: secular equilibrium of activities.
:::

::: example ch35-ex1 Secular ingrowth of radon-222 from radium-226
From NUBASE 2020, ²²⁶Ra has t_{1/2} = 5.049 22 × 10¹⁰ s (~1600 yr) and ²²²Rn has t_{1/2} = 330 177.6 s (3.8215 d), so λ₁/λ₂ = 6.539 × 10⁻⁶. After exactly ten radon half-lives (t = 3.3018 × 10⁶ s), secular equilibrium predicts activity ratio λ₂ N₂ / (λ₁ N₁) = 1 − 2⁻¹⁰ = 0.999 023; integrating the full four-species chain ²²⁶Ra → ²²²Rn → ²¹⁸Po → ²¹⁴Pb yields 0.998 985, differing only by the tiny 3.8 × 10⁻⁵ depletion of radium.
:::

::: sim
`worlds/equations/RADON_INGROWTH.scene` integrates the stiff four-species Bateman system using `equation` rows and NUBASE 2020 half-lives (`DECAY_CHAINS`), reproducing the activity ratio 0.998 985 at t = 10 t_{1/2}(Rn). `worlds/films/FLAGSHIP_RUTHERFORD_SCATTERING.scene` renders a four-probe Coulomb scattering fan at 60 fps. Nuclear binding masses and 15 even-even alpha emitters live in `NUCLEI` (AME 2020) and `ALPHA_DECAY` (NUBASE 2020).
:::

## Problems

::: problem ch35-p1 estimate
Compute the valley of beta stability Z*(A) by setting ∂B/∂Z = 0 in {{num:eq:semf}} (ignoring pairing δ) and verify that heavy stable nuclei must have N > Z.
:::

::: problem ch35-p2 derivation
Using the Gamow integral of Section {{ref:sec:gamow}}, calculate the ratio of alpha-decay half-lives for ²¹²Po (Q_α = 8.95 MeV, Z_d = 82) and ²³⁸U (Q_α = 4.27 MeV, Z_d = 90) assuming equal pre-exponential assault frequencies and R = 1.2 (A_d^{1/3} + 4^{1/3}) fm.
:::

::: problem ch35-p3 derivation
Evaluate the degenerate limit λ₁ = λ₂ = λ in Bateman's chain by taking the limit of the two-species formula or solving directly via integrating factors, and locate the exact time t_max at which the daughter population peaks.
:::

## Notes and references

- E. Rutherford, "The Scattering of α and β Particles by Matter and the Structure of the Atom", *Phil. Mag.* 21, 669–688 (1911).
- G. Gamow, "Zur Quantentheorie des Atomkernes", *Zeitschrift für Physik* 51, 204–212 (1928).
- M. Wang et al. (AME 2020), *Chinese Physics C* 45, 030003 (2021); F. G. Kondev et al. (NUBASE 2020), *Chinese Physics C* 45, 030001 (2021).
