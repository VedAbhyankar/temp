### The question

Two measurements give two values of the Hubble constant. Planck 2018 gives H₀ = 67.36 ± 0.54 km s⁻¹ Mpc⁻¹ from the cosmic microwave background, under flat ΛCDM. SH0ES 2022 gives H₀ = 73.04 ± 1.04 km s⁻¹ Mpc⁻¹ from Cepheid variables and type Ia supernovae nearby, on the distance ladder. Do the two agree? In standard uncertainties, how far apart are they?

### The calculator's answer

Each value is in km/s/Mpc, converted to 1/s with the exact megaparsec (physics/cosmology/expansion/units.py). The calculator takes the difference, SH0ES less Planck: 73.04 − 67.36 = 5.68 km s⁻¹ Mpc⁻¹. The two uncertainties are independent, so they add in quadrature: √(1.04² + 0.54²) = 1.17 km s⁻¹ Mpc⁻¹. The difference in standard uncertainties is 5.68 / 1.17 = 4.85 σ.

The verdict follows the convention of docs/guides/data.md (A0.40): agreement if some value the difference allows lies within 3 σ, disagreement if every value it allows lies beyond 5 σ, and "in tension" between. The calculator's least separation is 4.847 σ, so the verdict is "in tension", short of the five sigma that physics asks before it calls a discovery.

### In the scene

Two flows of galaxies lie on one line, each with its own H₀: SH0ES's on the left, at 100 and 1 000 Mpc, and Planck's on the right, at 100 and 1 000 Mpc. Both run for one Hubble time of Planck's H₀, 1/H₀ = 14.5 Gyr, in 400 steps. Each galaxy moves at its flow's H₀ times its distance and no force acts on it, so the run is exact. At the end Planck's far galaxy is at 1 000 × (1 + 1) = 2 000 Mpc and SH0ES's at 1 000 × (1 + 73.04/67.36) = 2 084 Mpc: each flow has stretched by 1 + H₀t, and the two stretches differ by the ratio of the H₀, 1.084.

### What it shows

The figure the two measurements share, stated as the difference of their Hubble constants in standard uncertainties: 4.85 σ, in tension. The two measure different things. Planck's H₀ is inferred from the acoustic scale of the cosmic microwave background, and under flat ΛCDM it is a prediction of the model fitted to the early universe: it holds only if the model does. SH0ES's H₀ is measured now, from the distances to nearby galaxies along a chain of standard candles, Cepheids calibrating supernovae; the cosmological model enters it only through a low-redshift series of the distance law. Planck's fit assumes the whole history. A difference of 4.85 σ between them is a statement about two measurements, each with its own systematic errors. It is not a verdict that either is wrong.

The sandbox's evidence row gives the comparison in the standard uncertainties above.

### Try

The tension in σ falls as the uncertainties grow. With SH0ES's error doubled to 2.08 km s⁻¹ Mpc⁻¹, the difference is 2.6 σ. With Planck's error raised to 1.0 km s⁻¹ Mpc⁻¹, it is 3.9 σ.

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(Quantity(1 / (400 * H0_PLANCK), SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(False)
    scene.add_body("SH0ES far", x=Vector2(Quantity(-1000 * MEGAPARSEC_M, METRE), Quantity(0.0, METRE)),
                   v=Vector2(Quantity(H0_SHOES * -1000 * MEGAPARSEC_M, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
                   mass=Quantity(1.0, KILOGRAM))
    scene.add_body("Planck far", x=Vector2(Quantity(1000 * MEGAPARSEC_M, METRE), Quantity(0.0, METRE)),
                   v=Vector2(Quantity(H0_PLANCK * 1000 * MEGAPARSEC_M, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
                   mass=Quantity(1.0, KILOGRAM))
    scene.stop_at_time(Quantity(1 / H0_PLANCK, SECOND))

### Sources

- Aghanim et al., Planck 2018 results VI, A&A 641, A6 (2020), DOI 10.1051/0004-6361/201833910, Table 2 (TT,TE,EE+lowE+lensing).
- Riess et al., ApJL 934, L7 (2022), DOI 10.3847/2041-8213/ac5c5b; arXiv:2112.04510 (baseline H₀ = 73.04 ± 1.04).
- The verdict convention: docs/guides/data.md (A0.40).
