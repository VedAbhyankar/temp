# Modern precision cosmology

In the past thirty years cosmology has turned from order-of-magnitude astronomy into a six-parameter precision physical theory. Measurements of the cosmic microwave background (CMB) acoustic peaks, Type Ia supernova luminosity distances, baryon acoustic oscillations, and primordial light-element abundances independently converge on a spatially flat ΛCDM universe: roughly 5% baryonic matter, 26.5% cold dark matter, and 68.5% cosmological constant dark energy. This chapter derives the complete background history, thermal freeze-out of light nuclei and neutral hydrogen, and the linear perturbation equation that governs acoustic oscillations and cosmic structure growth.

## The Friedmann–Raychaudhuri system and cosmic eras {#sec:lcdm-eras}

For a homogeneous, isotropic FLRW spacetime ds² = −c² dt² + a(t)² [dr²/(1 − k r²) + r² dΩ²] filled with non-interacting fluids of energy density ρ_i and equation of state p_i = w_i ρ_i c², covariant energy conservation ∇_μ T^{μ 0} = 0 yields the continuity equation

dρ_i / dt + 3 H (1 + w_i) ρ_i = 0   ⇒   ρ_i(a) = ρ_{i,0} a^{−3(1 + w_i)},  {#eq:cosmo-cont}

where H = ȧ / a is the Hubble expansion rate. Substituting radiation (w_r = ⅓, ρ_r ∝ a⁻⁴), pressureless matter (w_m = 0, ρ_m ∝ a⁻³), and vacuum energy (w_Λ = −1, ρ_Λ = const) into the Friedmann equation H² = (8π G / 3) ∑_i ρ_i − k c² / a² in terms of present-day density fractions Ω_{i,0} = ρ_{i,0} / ρ_{crit,0} (ρ_{crit,0} = 3 H₀² / (8π G)) gives

H(z)² / H₀² = Ω_{r,0} (1 + z)⁴ + Ω_{m,0} (1 + z)³ + Ω_{k,0} (1 + z)² + Ω_{Λ,0},  {#eq:hubble-z}

with redshift 1 + z = 1 / a. Differentiating {{num:eq:hubble-z}} yields the *Raychaudhuri acceleration equation* ä / a = −(4π G / 3) ∑_i (1 + 3 w_i) ρ_i, proving that expansion decelerates during radiation and matter dominance but accelerates (ä > 0) whenever vacuum energy exceeds half the matter density: 2 Ω_{Λ,0} > Ω_{m,0} (1 + z)³, corresponding to transition redshift z_acc = (2 Ω_{Λ,0} / Ω_{m,0})^{1/3} − 1 ≈ 0.63.

::: figure cosmic-budget-fig
{{svg:ch45.cosmic_energy_budget}}
Fractional cosmic energy densities Ω_r(z), Ω_m(z), and Ω_Λ(z) across five decades of redshift from the radiation era (z = 10⁵), through matter–radiation equality (z_eq ≈ 3400) and recombination (z_* ≈ 1090), to dark-energy dominance today (z = 0).
:::

## Big-Bang nucleosynthesis and recombination {#sec:bbn-recomb}

At cosmic temperatures T > 1 MeV / k_B (t < 1 s), weak interactions (n + ν_e ↔ p + e⁻) keep the neutron-to-proton ratio in thermal equilibrium at n_n / n_p = exp(−Δm c² / (k_B T)), where Δm c² = (m_n − m_p) c² = 1.293 MeV. Once the weak rate Γ_weak ∝ G_F² T⁵ drops below the Hubble rate H ∝ T² near T_f ≈ 0.75 MeV, the ratio freezes out at n_n / n_p ≈ exp(−1.293 / 0.75) ≈ 1/6. Free neutron β-decay (τ_n ≈ 878 s) lowers this to ≈ 1/7 before deuterium photo-dissociation ceases at T_nuc ≈ 0.07 MeV (t ≈ 200 s). Virtually every surviving neutron binds into ⁴He (2 protons + 2 neutrons per nucleus), predicting a primordial helium mass fraction

Y_p = 2 (n_n / n_p) / (1 + n_n / n_p) ≈ 2 (1/7) / (8/7) = 0.25,  {#eq:yp-bbn}

in striking agreement with observed metal-poor H II regions (Y_p = 0.245 ± 0.003).

At t ≈ 380 000 yr (z_* ≈ 1090, T ≈ 3000 K), free electrons and protons combine into neutral hydrogen via the Saha–Peebles rate equations, photons decouple from baryons, and the universe becomes transparent. The surface of last scattering reaches us today redshifted to T₀ = 2.7255 ± 0.0006 K.

## Acoustic oscillations and linear structure growth {#sec:structure-growth}

Prior to recombination, tight Thomson scattering couples photons and baryons into a single relativistic fluid with sound speed c_s = c / √(3 (1 + R)), where R = 3 ρ_b / (4 ρ_γ). Gravity pulls the fluid into dark-matter potential wells while photon pressure pushes back, driving standing acoustic oscillations whose fundamental wavelength equals the *comoving sound horizon* at last scattering:

r_s(z_*) = ∫_{z_*}^{∞} [c_s(z) / H(z)] dz ≈ 144.4 Mpc.  {#eq:sound-horizon}

Observed across the comoving angular-diameter distance D_M(z_*) ≈ 13.9 Gpc, this standard ruler subtends an angle θ_* = r_s / D_M ≈ 0.01041 rad (0.597°), fixing the first CMB acoustic peak at multipole ℓ₁ ≈ π / θ_* ≈ 302 and measuring spatial flatness |Ω_{k,0}| < 0.005.

::: proof Linear sub-horizon growth equation for cold dark matter perturbations
Perturb the Newtonian fluid equations in comoving coordinates 𝐱 = 𝐫 / a with density contrast δ(𝐱, t) = (ρ − ρ̄) / ρ̄, peculiar velocity 𝐮, and perturbed potential Φ:

∂_t δ + (1 / a) ∇ · 𝐮 = 0,   ∂_t 𝐮 + H 𝐮 = −(1 / a) ∇Φ,   ∇²Φ = 4π G a² ρ̄_m δ.

Take the time derivative of the continuity equation and substitute the divergence of the Euler equation (using ∇²Φ):

∂_t² δ + 2 H ∂_t δ − 4π G ρ̄_m δ = 0.  {#eq:growth-ode}

The term 2 H ∂_t δ is *Hubble friction*, which slows gravitational collapse from exponential (static Jeans instability) to power-law growth. In an Einstein–de Sitter matter-dominated universe (a ∝ t^{2/3}, H = 2 / (3 t), 4π G ρ̄_m = 3 H² / 2 = 2 / (3 t²)), substituting δ ∝ t^p into {{num:eq:growth-ode}} gives p(p − 1) + (4/3) p − 2/3 = (p − 2/3)(p + 1) = 0, proving that the growing mode scales linearly with the scale factor: δ_+(t) ∝ t^{2/3} ∝ a(t). When dark energy dominates (H → const, ρ̄_m → 0), the driving term vanishes and structure growth freezes.
:::

::: sim
Cosmological Friedmann expansion, Saha–Peebles recombination, and Big-Bang nucleosynthesis modules live in `physics/cosmology/` and `simulation/datasets/cosmology.py`. Run `worlds/equations/SAHA_HALF_IONISED.scene` and `worlds/equations/PEEBLES_RECOMBINATION.scene` (or `worlds/frontier/FRONTIER_FRIEDMANN_LCDM.scene` when inspecting background expansion) to cross-check recombination and expansion histories against Planck 2018 measurements.
:::

## Problems

1. *(Derivation)* From {{num:eq:hubble-z}} with Ω_{r,0} = 9.2 × 10⁻⁵ and Ω_{m,0} = 0.315, calculate the exact redshift z_eq = Ω_{m,0} / Ω_{r,0} − 1 of matter–radiation equality and the redshift z_Λ = (Ω_{Λ,0} / Ω_{m,0})^{1/3} − 1 of matter–dark-energy equality.
2. *(Derivation)* Integrate the comoving distance χ(z) = c ∫_0^z dz' / H(z') numerically for flat ΛCDM (H₀ = 67.4 km/s/Mpc, Ω_{m,0} = 0.315, Ω_{Λ,0} = 0.685) to find the comoving distance to the last-scattering surface z_* = 1090.
3. *(Estimate)* Compute the shift in the first CMB acoustic peak multipole ℓ₁ if the baryon density Ω_b h² is doubled, using {{num:eq:sound-horizon}} and c_s = c / √(3(1 + R)).
