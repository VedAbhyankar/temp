# Eddington's limit for the Sun and for a 100 solar-mass star

### The question

How bright can a star be before the light of its own gas pushes off the outer layers against gravity? Eddington (1926) found the luminosity at which the radiation pressure on electrons balances the star's gravity at every radius. For the Sun, is its luminosity far below that limit, and what would the limit be for a star of 100 solar masses?

### The calculator's answer

The opacity is electron scattering alone: κ = σ_T/(μ_e m_u), with μ_e = 2/(1 + X) the mass per free electron in atomic mass units, which is κ = 0.02 (1 + X) m²/kg. The hydrogen fraction is the standard solar model's at zero age, X = 0.7077 (Bahcall et al. 2001, Table 5), the composition the Sun as a polytrope uses too; κ = 0.0342 m²/kg, or 0.342 cm²/g.

For the Sun's mass, 1.988 × 10³⁰ kg, Eddington's luminosity is L_Edd = 4πGMc/κ = 1.46 × 10³¹ W, which is 3.82 × 10⁴ solar luminosities, within 1 per cent (the form 0.02 (1 + X) against the full electron count). The Sun's luminosity, 3.828 × 10²⁶ W, is 2.61 × 10⁻⁵ of it.

For 100 solar masses the limit is a hundredfold larger: 1.46 × 10³³ W, or 3.82 × 10⁶ solar luminosities. The luminosity of a 100 solar-mass star is not measured here. The illustrative figure of 10⁶ solar luminosities, a value for a very massive main-sequence star and not a source-checked one, is 0.26 of the limit.

### In the scene

The scene holds one body, the Sun at rest at Eddington's limit, with no acceleration, so that the sandbox has something to show. The limit is a closed form, and its motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("The Sun at Eddington's limit", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The limit is proportional to the mass and inversely proportional to the opacity. The Sun is far below its limit, by a factor of 38 200, so radiation does not push its outer layers off, and gravity holds them. A star of 100 solar masses has a limit a hundredfold higher, and its luminosity can approach the limit: the illustrative 10⁶ solar luminosities is 0.26 of it, which is why the most massive stars have strong winds driven by radiation.

The limit does not depend on the radius, so it is the same at every layer of the star. That is the reason the balance is stated as a limit on the whole star's luminosity, and not as a condition on the outer layers alone.

### Try

Set the hydrogen fraction to X = 0 and then to X = 1. The opacity rises from 0.02 to 0.04 m²/kg as the hydrogen fraction rises, so the limit falls by half. Compare the Sun's luminosity with the two limits.

### Build it yourself

The limit is `eddington_luminosity(mass, hydrogen_fraction)` in `engine/tier19_stars/eddington.py`, and the opacity is `electron_scattering_opacity(hydrogen_fraction)`, which checks the range of X on its line (A19.2). The coefficient σ_T/(2 m_u) = 0.020031 m²/kg is rounded to 0.02, and the count of one electron per m_u of hydrogen ignores hydrogen's 1.00794 u; together they move κ by at most 0.7 per cent, and the code carries a bound of 1 per cent in L_Edd's range beside G's.

### Sources

- Eddington, A. S. (1926), The Internal Constitution of the Stars, Cambridge University Press (Cambridge Library Collection reissue, 1988, doi:10.1017/cbo9780511600005).
- Bahcall, J. N., Pinsonneault, M. H. and Basu, S. (2001), The Astrophysical Journal 555, 990 (doi:10.1086/321493), Table 5, for the zero-age hydrogen fraction X = 1 − 0.2735 − 0.0188.
- The solar luminosity is the IAU 2015 nominal value (Prsa et al. 2016), in `engine/tier19_stars/units.py`. The 100 solar-mass luminosity is illustrative and unsourced; it is marked so in the calculator and in `docs/tier_notes/tier19.md`.
