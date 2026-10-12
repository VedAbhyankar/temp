### The question

How old is the universe? The age is the time since the expansion began, t₀ = ∫₀^∞ dz / ((1 + z) H(z)). Planck 2018 gives 13.787 ± 0.020 Gyr for its base ΛCDM fit (Aghanim et al. 2020, Table 2). Two other figures are set beside it: the age of a matter-only universe at Planck's H₀, and the age that SH0ES's local H₀ (Riess et al. 2022) gives in a flat ΛCDM universe with Planck's matter density.

### The calculator's answer

The age is one integral. Substituting a = 1/(1 + z) = u² gives t₀ = (1/H₀) ∫₀¹ 2u³ / √(Ω_r + Ω_m u² + Ω_k u⁴ + Ω_Λ u⁸) du, evaluated by Gauss–Legendre quadrature. The integrand is finite at u = 0 (engine/tier18a_cosmology/friedmann.py). The constant 1/H₀ is 977.79 / (H₀ in km s⁻¹ Mpc⁻¹) Gyr, with the megaparsec exact by the IAU definitions.

Three ages, in the order the calculator makes them:

1. Planck's parameters: H₀ = 67.36 km/s/Mpc, Ω_m = 0.3153, Ω_r = 9.1 × 10⁻⁵, flat. The age is 13.795 Gyr, 0.41 σ from Planck's 13.787 ± 0.020.
2. Einstein–de Sitter at Planck's H₀: Ω_m = 1 and Ω_Λ = 0, which gives t₀ = 2/(3H₀) exactly. The age is 9.677 Gyr.
3. Flat ΛCDM at SH0ES's H₀ = 73.04 km/s/Mpc, with Planck's Ω_m and Ω_r. The age is 12.722 Gyr.

### In the scene

Two galaxies of Planck's Hubble flow lie on one line, at 50 and 2 000 Mpc, each moving away at H₀ times its distance and under no force. The run lasts 13.787 Gyr, Planck's age, in 400 steps. Free motion is exact at any step, and the far galaxy has moved on by a factor of 1 + H₀t₀, about 1.95, by the run's end. The scene shows the flow a galaxy takes. The expansion's history, which the age integrates, is in the calculator.

### What it shows

The ages, and the verdicts against Planck's measured age (A0.40, standard uncertainties):

- Einstein–de Sitter at Planck's H₀, 9.677 Gyr: disagrees, 205 σ from Planck's age.
- Flat ΛCDM with Planck's parameters, 13.795 Gyr: agrees, 0.41 σ.
- Flat ΛCDM at SH0ES's H₀ with Planck's Ω_m, 12.722 Gyr: disagrees, 53 σ.

The matter-only universe at Planck's H₀ is 4.1 Gyr younger than Planck's universe. It is the same deceleration that the supernovae measure: a universe that slowed down over its life is younger at the present than one that did not, for the same H₀. The oldest globular clusters bound the age from below. They are taken here as illustrative, at about 12 to 13 Gyr, with no source cited in this preset, so that figure is illustrative only. At 9.7 Gyr the matter-only universe is too young for them.

The SH0ES age is 1.07 Gyr shorter than Planck's. That is the Hubble tension in the age's terms. It depends on the model: a different model with the same H₀ gives a different age, and the calculator reports only the flat ΛCDM one.

### Try

The age goes as 1/H₀: a change of H₀ by 1 km/s/Mpc moves the Einstein–de Sitter age by about −0.14 Gyr. Setting H₀ to SH0ES's value in the Einstein–de Sitter model would shorten the age to 8.8 Gyr, further from the clusters' age.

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
- The IAU constants, as restated in Prsa et al., AJ 152, 41 (2016), arXiv:1605.09788.
