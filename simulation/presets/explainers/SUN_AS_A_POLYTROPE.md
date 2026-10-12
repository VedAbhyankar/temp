# The Sun as a polytrope

### The question

Can a ball of ideal gas with the Sun's mass and radius hold itself up, and at what central temperature and density? Three models are compared: a uniform ball (index n = 0), a polytrope of index n = 1.5, and Eddington's index n = 3, which is the standard model of the Sun's structure in its first approximation (Eddington 1926). The calculator puts each beside the central temperature of the standard solar model of Bahcall et al. (2001).

### The calculator's answer

The Sun's mass is 1.989 × 10³⁰ kg and its radius 6.957 × 10⁸ m (IAU 2015 nominal constants, with G from Tier 5). The mean molecular weight is μ = 0.6, a fully ionised gas of solar composition.

The uniform ball has a central density equal to its mean, 1.41 × 10³ kg/m³, and a central pressure 3GM²/(8πR⁴) = 1.34 × 10¹⁴ Pa. The ideal gas gives a central temperature of 6.88 × 10⁶ K.

The n = 1.5 polytrope has ξ₁ = 3.654 and ω = 2.714. Its central density is 5.99 times the mean, 8.45 × 10³ kg/m³; its central pressure is 8.68 × 10¹⁴ Pa; its central temperature is 7.41 × 10⁶ K.

The n = 3 polytrope has ξ₁ = 6.897 and ω = 2.018. Its central density is 54.18 times the mean, 7.64 × 10⁴ kg/m³; its central pressure is 1.24 × 10¹⁶ Pa; its central temperature is 1.18 × 10⁷ K. The standard solar model's central temperature is 1.5696 × 10⁷ K (Bahcall et al. 2001). The polytrope is 25 per cent below it: 0.749 of the standard value.

The radiation pressure at the centre of the n = 3 model is 3.9 × 10⁻⁴ of the gas pressure there, below the limit of 10⁻² set by A19.1, so the gas is ideal enough for the model.

### In the scene

The scene holds one body, the Sun at rest with no acceleration, so that the sandbox has something to show. The structure is a closed form, and its motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("The Sun, as a gas ball at rest", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The uniform ball is the least centrally concentrated of the three, and its centre is the coolest: its density does not rise towards the middle. Each step in the index concentrates the mass: the central density rises from 1.0 to 6.0 to 54 times the mean, and the central temperature from 6.9 × 10⁶ K to 7.4 × 10⁶ K to 1.2 × 10⁷ K.

The polytrope with n = 3 is closest to the Sun in its central temperature, within a factor of 1.34 of the standard model, and it is far from the Sun's central density of order 10⁵ kg/m³ (the standard model's value, to be confirmed against Bahcall et al.'s table). The model leaves out what the standard model has: the energy transport in its core, and the change of composition with radius. Its pressure is a single power law, P = Kρ^(4/3), that the gas does not follow in detail.

### Try

Set the index in the calculator to 2.5, between the n = 1.5 polytrope and Eddington's n = 3 (A19.1 refuses any index above 3). Then compare the n = 3 central temperature, 1.18 × 10⁷ K, with the standard model's 1.5696 × 10⁷ K, and ask which of the model's assumptions would have to change to close the 25 per cent gap.

### Build it yourself

The structure is in `engine/tier19_stars/structure.py`: `ball(n, mass, radius, mu)` gives the central density, pressure and temperature, and `uniform_ball(mass, radius, mu)` the index-0 case. The constants ξ₁ and ω_n are from Tier 14d's Lane–Emden solver (`engine/tier14d_statistics/lane_emden.py`), and the index 0 values are exact.

### Sources

- Lane, J. H. (1870), American Journal of Science, second series 50, 57 (on the temperature of a gas ball that keeps its volume by its own heat); Emden, R. (1907), Gaskugeln, Teubner. Neither is in Crossref; their open text was not read in this sprint.
- Eddington, A. S. (1926), The Internal Constitution of the Stars, Cambridge University Press (Cambridge Library Collection reissue, 1988, doi:10.1017/cbo9780511600005).
- Bahcall, J. N., Pinsonneault, M. H. and Basu, S. (2001), The Astrophysical Journal 555, 990 (doi:10.1086/321493). The central temperature, 1.5696 × 10⁷ K, is taken from the brief for this tier and is to be confirmed against the paper's table.
- The constants are in `engine/tier19_stars/units.py` (IAU 2015, Prsa et al. 2016); the lesson is `docs/tier_notes/tier19.md`.
