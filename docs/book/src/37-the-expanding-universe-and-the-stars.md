# The expanding universe and the stars

Gravity governed the opening chapters on planets and falling stones; it governs the largest and densest structures in nature as well—the expanding cosmos, burning stars, degenerate white dwarfs, and colliding black holes. Across twenty orders of magnitude in density, general relativity and quantum statistics combine to fix the age of the universe, the maximum mass of a dead star, the shadow diameter of a supermassive black hole, and the gravitational-wave chirp of merging compact binaries.

## The Friedmann–Lemaître equations and the Hubble tension {#sec:friedmann}

Applying Einstein's field equations G_{μν} + Λ g_{μν} = (8 π G / c⁴) T_{μν} to a spatially homogeneous, isotropic Friedmann–Lemaître–Robertson–Walker metric

ds² = −c² dt² + a(t)² [dr² / (1 − k r²) + r² (dθ² + sin² θ dφ²)]  {#eq:flrw}

filled with a perfect fluid of energy density ε = ρ c² and isotropic pressure p yields the two Friedmann equations for the scale factor a(t) and Hubble rate H = ȧ / a:

H² = (ȧ / a)² = (8 π G / 3) ρ − k c² / a² + Λ c² / 3,  {#eq:friedmann1}

ä / a = −(4 π G / 3) (ρ + 3 p / c²) + Λ c² / 3.  {#eq:friedmann2}

::: proof Covariant energy conservation and cosmic acceleration from Λ
Differentiating a² {{num:eq:friedmann1}} with respect to t gives 2 ȧ ä = (8 π G / 3) d(ρ a²)/dt + (2 Λ c² / 3) a ȧ. Substituting {{num:eq:friedmann2}} eliminates ä and Λ identically, leaving the first law of thermodynamics for an expanding comoving volume a³:

d(ρ a³)/dt + (p / c²) d(a³)/dt = 0.

For pressureless dust (p = 0), ρ_m ∝ a⁻³; for relativistic radiation (p = ρ c² / 3), ρ_r ∝ a⁻⁴; for a cosmological constant (p_Λ = −ρ_Λ c²), ρ_Λ = const. Writing Ω_i = ρ_{i,0} / ρ_c with ρ_c = 3 H₀² / (8 π G), the age of a flat universe (k = 0) integrates directly to

t₀ = (1 / H₀) ∫_0^1 da / √(Ω_r a⁻² + Ω_m a⁻¹ + Ω_Λ a²).

With Planck 2018 CMB parameters (H₀ = 67.4 ± 0.5 km s⁻¹ Mpc⁻¹, Ω_m = 0.315 ± 0.007, Ω_Λ = 0.685), t₀ = 13.79 Gyr. Yet late-universe distance-ladder measurements from SH0ES (Riess et al. 2022) find H₀ = 73.04 ± 1.04 km s⁻¹ Mpc⁻¹—a 4.9 σ Hubble tension between early- and late-universe determinations of the expansion rate.
:::

## Hydrostatic stars, Lane–Emden polytropes, and Chandrasekhar's limit {#sec:stars}

A spherical star in hydrostatic equilibrium balances inward self-gravity against outward pressure gradient:

dP/dr = −G m(r) ρ(r) / r²,   dm/dr = 4 π r² ρ(r).  {#eq:hydrostatic-star}

For a polytropic equation of state P = K ρ^{1 + 1/n}, writing ρ = ρ_c θ^n and r = α ξ with α² = (n + 1) K ρ_c^{1/n − 1} / (4 π G) transforms {{num:eq:hydrostatic-star}} into the Lane–Emden equation

(1 / ξ²) d/dξ (ξ² dθ/dξ) + θ^n = 0,   θ(0) = 1,   θ'(0) = 0.  {#eq:lane-emden}

For Eddington's radiative standard model (n = 3), numerical integration reaches the stellar surface θ(ξ₁) = 0 at ξ₁ = 6.896 849 with ω₃ = −ξ₁² θ'(ξ₁) = 2.018 236 and central-to-mean density ratio ρ_c / ρ̄ = ξ₁³ / (3 ω₃) = 54.1825.

::: proof Chandrasekhar's relativistic electron-degeneracy mass limit
In a cold white dwarf of mass density ρ and mass per electron μ_e m_u (μ_e = 2 for carbon–oxygen), electron number density n_e = ρ / (μ_e m_u) fixes the Fermi momentum p_F = ħ (3 π² n_e)^{1/3}. In the ultra-relativistic limit p_F ≫ m_e c, electron energy is E ≈ c p and the degeneracy pressure reduces to an exact n = 3 polytrope:

P = (c / (12 π² ħ³)) p_F⁴ = K_3 ρ^{4/3},   K_3 = (ħ c / 4) (3 π²)^{1/3} (μ_e m_u)^{-4/3}.

For n = 3, the total mass M = 4 π α³ ρ_c ω₃ is completely independent of the central density ρ_c:

M_Ch = 4 π ω₃ (K_3 / (π G))^{3/2} = (ω₃ √(3 π) / 2) (ħ c / G)^{3/2} (μ_e m_u)^{-2} ≈ 1.456 M_⊙   (μ_e = 2).

No electron-degenerate star heavier than M_Ch can resist gravitational collapse; Sirius B's measured mass 1.018 ± 0.011 M_⊙ (Bond et al. 2017) lies safely beneath this ceiling.
:::

## Black hole shadows, multi-messenger mergers, and 3 + 1 spacetime evolution {#sec:compact}

In the Schwarzschild metric of {{ref:ch:26}}–{{ref:ch:27}}, photons orbit unstably at the photon sphere r_ph = 3 G M / c² with critical impact parameter b_c = 3 √3 G M / c², casting a dark shadow of angular diameter θ_shadow = 2 b_c / D = 6 √3 G M / (c² D) on the sky. For M87* (M = 6.5 × 10⁹ M_⊙, D = 16.8 Mpc), θ_shadow = 1.924 × 10⁻¹⁰ rad = 39.7 μas—agreeing within 0.77 σ with the Event Horizon Telescope's (2019) measured emission ring diameter 42 ± 3 μas; scaling down by three orders of magnitude to Sgr A* (~4 × 10⁶ M_⊙, D ≈ 8.2 kpc) matches EHT's (2022) 51.8 ± 2.3 μas ring.

When two neutron stars or black holes spiral together, quadrupole gravitational radiation drains orbital energy at rate P_GW = (32 / 5) (G⁴ / c⁵) (m₁ m₂)² (m₁ + m₂) / a⁵, driving the wave frequency upward along the Peters–Mathews chirp ODE

df/dt = (96 / 5) π^{8/3} (G 𝓜 / c³)^{5/3} f^{11/3},   𝓜 = (m₁ m₂)^{3/5} / (m₁ + m₂)^{1/5}.  {#eq:chirp}

For GW170817 (𝓜 = 1.188 M_⊙), integrating {{num:eq:chirp}} from 30 Hz over 30 s climbs smoothly to 40.040 Hz; the arrival of gamma-ray burst GRB 170817A just 1.74 ± 0.05 s after coalescence across ~40 Mpc bounded |c_GW − c| / c to parts in 10¹⁵. Beyond the weak-field post-Newtonian regime, Einstein's equations are evolved directly on three-dimensional spatial slices via the 3 + 1 Baumgarte–Shapiro–Shibata–Nakamura (BSSN) conformal decomposition, tracking moving-puncture black holes, apparent horizons, and conservative Valencia relativistic hydrodynamics while monitoring the Hamiltonian constraint norm.

::: sim
Verified `.scene` programs and pure-Python solvers supporting this chapter include `worlds/equations/LANE_EMDEN_N3.scene`, `worlds/equations/EHT_SHADOW_SCALING.scene`, `worlds/equations/GW170817_CHIRP.scene`, `worlds/equations/SAHA_HALF_IONISED.scene`, `worlds/equations/PEEBLES_RECOMBINATION.scene`, and the pure-Python 3 + 1 BSSN numerical relativity suite (`simulation/numrel/`, bridged through `simulation/solvers/spacetime_evolved.py`). Primary-source datasets live in `PLANCK_2018`, `SUN`, `SIRIUS_B`, `EHT_BLACK_HOLES`, `GW150914`, and `GW170817`.
:::

## Problems

::: problem ch37-p1 estimate
Integrate {{num:eq:friedmann1}} analytically for a flat matter-only Einstein–de Sitter universe (Ω_m = 1, Ω_Λ = 0) and show that t₀ = 2 / (3 H₀) ≈ 9.7 Gyr for H₀ = 67.4 km s⁻¹ Mpc⁻¹, contradicting the 13.5 ± 0.5 Gyr age of the oldest globular clusters.
:::

::: problem ch37-p2 derivation
Verify the exact closed-form solutions of the Lane–Emden equation {{num:eq:lane-emden}} for n = 0 (uniform sphere: θ = 1 − ξ²/6, ξ₁ = √6) and n = 1 (θ = sin ξ / ξ, ξ₁ = π), and compute the central-to-mean density ratio ρ_c / ρ̄ in each case.
:::

::: problem ch37-p3 derivation
Integrate the chirp equation {{num:eq:chirp}} analytically to find the remaining time to coalescence τ(f) = (5 / 256) (π f)^{-8/3} (G 𝓜 / c³)^{-5/3} and compute the total inspiral duration from 30 Hz to merger for GW170817 (𝓜 = 1.188 M_⊙) versus GW150914 (𝓜_det ≈ 30.6 M_⊙).
:::

## Notes and references

- N. Aghanim et al. (Planck Collaboration), *A&A* 641, A6 (2020); A. G. Riess et al. (SH0ES), *ApJL* 934, L7 (2022).
- S. Chandrasekhar, *An Introduction to the Study of Stellar Structure* (1939); H. E. Bond et al., *ApJ* 840, 70 (2017).
- Event Horizon Telescope Collaboration, *ApJL* 875, L1 (2019) and *ApJL* 930, L12 (2022).
- B. P. Abbott et al. (LIGO/Virgo), *Phys. Rev. Lett.* 119, 161101 (2017) and *ApJL* 848, L13 (2017).
