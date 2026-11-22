### The question

How old is the universe? The age is the time since the expansion began, t₀ = ∫₀^∞ dz / ((1 + z) H(z)). Planck 2018 gives 13.797 ± 0.023 Gyr for its base ΛCDM fit (Aghanim et al. 2020, Table 2, TT,TE,EE+lowE+lensing, the column of its H₀ and Ω_m; with BAO added it prints 13.787 ± 0.020). Beside it are the ages that SH0ES's local H₀ (Riess et al. 2022) gives in flat ΛCDM with Planck's matter density, and that each H₀ gives in a matter-only universe. Each is set against the age of the oldest globular clusters, which needs no cosmological model (Valcin et al. 2020).

### The calculator's answer

The age is one integral. Substituting a = 1/(1 + z) = u² gives t₀ = (1/H₀) ∫₀¹ 2u³ / √(Ω_r + Ω_m u² + Ω_k u⁴ + Ω_Λ u⁸) du, evaluated by Gauss–Legendre quadrature. The integrand is finite at u = 0 (physics/cosmology/expansion/friedmann.py). The constant 1/H₀ is 977.79 / (H₀ in km s⁻¹ Mpc⁻¹) Gyr, with the megaparsec exact by the IAU definitions.

Four ages, in the order the calculator makes them:

1. Planck's parameters: H₀ = 67.36 km/s/Mpc, Ω_m = 0.3153, Ω_r = 9.1 × 10⁻⁵, flat. The age is 13.795 Gyr; Planck prints 13.797 ± 0.023.
2. Einstein–de Sitter at Planck's H₀: Ω_m = 1 and Ω_Λ = 0, which gives t₀ = 2/(3H₀) exactly. The age is 9.677 Gyr.
3. Flat ΛCDM at SH0ES's H₀ = 73.04 km/s/Mpc, with Planck's Ω_m and Ω_r. The age is 12.722 Gyr.
4. Einstein–de Sitter at SH0ES's H₀: 8.925 Gyr.

### In the scene

Two galaxies of Planck's Hubble flow lie on one line, at 50 and 2 000 Mpc, each moving away at H₀ times its distance and under no force. The run lasts 13.797 Gyr, Planck's age, in 400 steps. Free motion is exact at any step, and the far galaxy has moved on by a factor of 1 + H₀t₀, about 1.95, by the run's end. The scene shows the flow a galaxy takes. The expansion's history, which the age integrates, is in the calculator.

### What it shows

Each age is a model's output from a measured H₀, so its standard uncertainty is propagated from the inputs. At fixed Ω_m the age goes as 1/H₀, so σ_t/t = σ_H/H; Ω_m's ± 0.0073 adds ∂t/∂Ω_m × 0.0073 in quadrature.

| model and H₀ | age | from σ_H | from σ_Ω | combined |
|---|---|---|---|---|
| flat ΛCDM, Planck's 67.36 ± 0.54 | 13.795 Gyr | 0.111 | 0.090 | 0.142 Gyr |
| flat ΛCDM, SH0ES's 73.04 ± 1.04 | 12.722 Gyr | 0.181 | 0.083 | 0.199 Gyr |
| Einstein–de Sitter, Planck's H₀ | 9.677 Gyr | 0.078 | none | 0.078 Gyr |
| Einstein–de Sitter, SH0ES's H₀ | 8.925 Gyr | 0.127 | none | 0.127 Gyr |

Planck's own figure, 13.797 ± 0.023 Gyr, is narrower than the first row's 0.142 because Planck's H₀ and Ω_m are anticorrelated in its fit, and this calculator propagates them as independent. The calculator's 13.795 is 0.002 Gyr below Planck's: a reproduction of Planck's calculation, 0.09 of its σ, and no test of the physics, since both come from the same parameters. Part of the 0.008 Gyr is Planck's massive neutrinos, which Ω_r here leaves out.

Planck's age and the SH0ES-H₀ age are both outputs of flat ΛCDM, so neither is a measurement for the other. Their ratio, 12.722/13.795 = 0.922, is the ratio of the two H₀, 67.36/73.04: the age gap of 1.07 Gyr is the Hubble tension restated, and the HUBBLE_TENSION preset judges it in H₀.

The measurement each age is set against is the age of the universe from the oldest globular clusters, 13.5 (+0.16 −0.14 stat., ± 0.5 sys.) Gyr (Valcin et al. 2020). The clusters' ages come from their stars' colour–magnitude diagrams and stellar models, with the clusters' formation time added, and need no cosmological model. The statistical error is taken as 0.15 and added in quadrature to the systematic: σ = 0.522 Gyr. The evidence rows, with that σ alone (A0.40):

- Einstein–de Sitter at Planck's H₀, 9.677 Gyr: 7.32 σ short, disagrees. With the age's own 0.078 Gyr added in quadrature, 7.24 σ.
- Einstein–de Sitter at SH0ES's H₀, 8.925 Gyr: 8.76 σ short, disagrees (8.52 σ with its 0.127 Gyr).
- Flat ΛCDM with Planck's parameters, 13.795 Gyr: 0.57 σ, agrees.
- Flat ΛCDM at SH0ES's H₀ with Planck's Ω_m, 12.722 Gyr: 1.49 σ, agrees (1.39 σ with its 0.199 Gyr).

A matter-only universe that slowed down over its life is younger at the present than one that did not, for the same H₀: at either measured H₀ it is younger than its oldest stars. The clusters' age does not separate the two H₀: their two ΛCDM ages are 1.07 Gyr apart, and the clusters' σ is half of that.

### Try

The age goes as 1/H₀: a change of H₀ by 1 km/s/Mpc moves the Einstein–de Sitter age by about −0.14 Gyr. Setting H₀ to SH0ES's value in the Einstein–de Sitter model shortens the age to 8.925 Gyr, further from the clusters' 13.5 Gyr.

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(Quantity(PLANCK_AGE / 400, SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(False)
    scene.add_body("Far host", x=Vector2(Quantity(2000 * MEGAPARSEC_M, METRE), Quantity(0.0, METRE)),
                   v=Vector2(Quantity(H0 * 2000 * MEGAPARSEC_M, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
                   mass=Quantity(1.0, KILOGRAM))
    scene.stop_at_time(Quantity(PLANCK_AGE, SECOND))

### Sources

- Aghanim et al., Planck 2018 results VI, A&A 641, A6 (2020), DOI 10.1051/0004-6361/201833910, Table 2.
- Riess et al., ApJL 934, L7 (2022), DOI 10.3847/2041-8213/ac5c5b.
- Valcin, Bernal, Jimenez, Verde and Wandelt, 'Inferring the Age of the Universe with Globular Clusters', JCAP 12 (2020) 002, DOI 10.1088/1475-7516/2020/12/002, arXiv:2007.06594 (the abstract).
- The IAU constants, as restated in Prsa et al., AJ 152, 41 (2016), arXiv:1605.09788.
