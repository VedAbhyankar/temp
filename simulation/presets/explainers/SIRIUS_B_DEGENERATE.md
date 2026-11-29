# Sirius B held up by degenerate electrons

### The question

Sirius B has a mass of 1.018 ± 0.011 solar masses (Bond et al. 2017) and a radius of 0.008098 ± 0.000046 solar radii. What holds it up? A classical gas at a white dwarf's core temperature, or the degenerate electrons? And does the non-relativistic model of the star agree with its measured radius?

### The calculator's answer

The star's mean density is 2.70 × 10⁹ kg/m³, so its electrons number 8.14 × 10³⁵ per cubic metre. Each electron comes with mu_e m_u = 2 atomic mass units (mu_e = 2 for a carbon and oxygen core, to within 3 parts in 10⁴). The mean pressure gravity demands is 3GM²/(20πR⁴) by the virial theorem: 1.30 × 10²² Pa.

A classical gas at 1 × 10⁷ K, a model value for a white dwarf's core and not a measurement, has a pressure n k T of 1.12 × 10²⁰ Pa. That is 115 times too small. It would need 1.15 × 10⁹ K.

The electrons are degenerate, at zero temperature. Their non-relativistic pressure is (3π²)^(2/3) ħ² n^(5/3) / (5 m_e) = 1.66 × 10²² Pa. Their Fermi momentum is 1.12 m_e c: the electrons are relativistic, beyond the non-relativistic formula's expansion, which converges only for p_F < m_e c. The exact pressure, Chandrasekhar's P(x) by Simpson's rule (an estimate, its sum with half the panels differing by 1.4 × 10⁻¹⁴), is 1.216 × 10²² Pa, 0.938 of the demand.

Chandrasekhar's limit, from the n = 3 polytrope with the ultra-relativistic pressure and the mass per electron mu_e m_u, is 1.456 solar masses. The omega constant of that polytrope, 2.018236, is integrated from Lane's equation and is not taken from a table. Sirius B's mass is 0.699 of the limit, and lies 39.8 σ below it.

The n = 3/2 polytrope with the non-relativistic pressure gives a radius of 0.012687 solar radii for the star's mass. The measured radius is 1.567 times smaller. No verdict is given: the estimate comes from an expansion applied where it has broken down, so the 1.567 is the size of the model's failure, and no measured disagreement.

### In the scene

The scene holds one body, Sirius B at rest with no acceleration, so that the sandbox has something to show. The white dwarf's pressures are closed forms, and its motion plays no part in them, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("Sirius B, at rest", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The classical gas is far too weak, by a factor of 115 at 10⁷ K: heat cannot hold the star up. The Fermi gas, with no heat at all, is of the right size, 0.938 of the demand by the exact pressure. What it lacks is the relativistic softening. Its pressure at a given density is less than the non-relativistic formula's, so at a given mass the star is more compact. The model overstates the radius by 1.567. At p_F = 1.12 m_e c the non-relativistic formula is outside its range, and the model is expected to fail: the disagreement is the lesson. As p_F grows past m_e c the pressure goes from n^(5/3) towards n^(4/3), the star contracts, and at Chandrasekhar's limit its radius goes to zero.

Sirius B's mass lies below Chandrasekhar's limit. The limit is a bound, and the star's mass is no prediction of it, so the 39.8 σ states the distance from the bound, with no verdict attached.

### Try

Replace the core temperature in the calculator, from 1 × 10⁷ K to 1 × 10⁹ K, and the classical pressure becomes 1.12 × 10²², nearly the demand. A gas that hot would hold the star up, and no white dwarf's core is that hot.

### Build it yourself

The closed forms are in `physics/quantum/statistics/fermions.py`: `degeneracy_pressure_nonrelativistic(n)` checks the zero-temperature assumption A14d.2 on its line, `classical_pressure(n, t)` gives the classical gas, `virial_mean_pressure(mass, radius)` gives the demand, `chandrasekhar_mass(mu_e)` gives the limit, and `nonrelativistic_polytrope_radius(mass, mu_e)` gives the radius. The constant omega is integrated in `physics/quantum/statistics/lane_emden.py`.

### Sources

- Bond, H. E. et al. (2017), The Astrophysical Journal 840, 70 (doi:10.3847/1538-4357/aa6af8); the figures are in `simulation/datasets/sirius_b.py` and `docs/guides/data.md`.
- Chandrasekhar, S. (1931), The Astrophysical Journal 74, 81 (doi:10.1086/143324).
- Fermi (1926) and Dirac (1926), and Lane (1870) and Emden (1907), are the subject of `docs/notes/tier_notes/tier14d.md`, cited there by their titles.
