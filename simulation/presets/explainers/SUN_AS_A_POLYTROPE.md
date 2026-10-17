# The Sun as a polytrope

### The question

Can a ball of ideal gas with the Sun's mass and radius hold itself up, and at what central temperature and density? Three models are compared: a uniform ball (index n = 0), a polytrope of index n = 1.5, and Eddington's index n = 3, which is the standard model of the Sun's structure in its first approximation (Eddington 1926). The calculator puts each beside the central temperature of the standard solar model of Bahcall et al. (2001).

### The calculator's answer

The Sun's mass is 1.988 × 10³⁰ kg and its radius 6.957 × 10⁸ m (IAU 2015 nominal constants, with G from Tier 5). The composition is the standard solar model's at zero age (Bahcall et al. 2001, Table 5): Y = 0.2735, Z = 0.0188, so X = 0.7077, and a fully ionised gas of it has 1/μ = 2X + 3Y/4 + Z/2, μ = 0.6135. A polytrope has one μ throughout, so it is a chemically uniform Sun, and the zero-age composition is the uniform one. Today the centre has burnt half its hydrogen (X_c = 0.3397, Y_c = 0.6405, Z_c = 0.0198), and there μ_c = 0.8549.

The uniform ball has a central density equal to its mean, 1.41 × 10³ kg/m³, and a central pressure 3GM²/(8πR⁴) = 1.34 × 10¹⁴ Pa. The ideal gas gives a central temperature of 7.04 × 10⁶ K.

The n = 1.5 polytrope has ξ₁ = 3.654 and ω = 2.714. Its central density is 5.99 times the mean, 8.45 × 10³ kg/m³; its central pressure is 8.68 × 10¹⁴ Pa; its central temperature is 7.58 × 10⁶ K.

The n = 3 polytrope has ξ₁ = 6.897 and ω = 2.018. Its central density is 54.18 times the mean, 7.64 × 10⁴ kg/m³; its central pressure is 1.24 × 10¹⁶ Pa; its central temperature is 1.203 × 10⁷ K. The standard solar model's centre has T_c = 1.5696 × 10⁷ K, ρ_c = 1.527 × 10⁵ kg/m³ and P_c = 2.342 × 10¹⁶ Pa (Bahcall et al. 2001, Table 5, printed to five, four and four digits with no uncertainty). The polytrope's temperature is 0.766 of the standard value, its density 0.50 and its pressure 0.53. At today's central μ_c = 0.8549 the same n = 3 ball has T_c = 1.676 × 10⁷ K, 7 per cent above the standard model: T_c is proportional to μ, and the Sun's true μ rises from 0.61 in the envelope to 0.85 at the centre, so neither single value is the Sun's.

The radiation pressure at the centre of the n = 3 model is 4.2 × 10⁻⁴ of the gas pressure there, below the limit of 10⁻² set by A19.1, so the gas is ideal enough for the model.

### In the scene

The scene holds one body, the Sun at rest with no acceleration, so that the sandbox has something to show. The structure is a closed form, and its motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("The Sun, as a gas ball at rest", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The uniform ball is the least centrally concentrated of the three, and its centre is the coolest: its density does not rise towards the middle. Each step in the index concentrates the mass: the central density rises from 1.0 to 6.0 to 54 times the mean, and the central temperature from 7.0 × 10⁶ K to 7.6 × 10⁶ K to 1.2 × 10⁷ K.

The polytrope with n = 3 is closest to the Sun in its central temperature, within a factor of 1.31 of the standard model, and its central density is half the standard model's 1.527 × 10⁵ kg/m³. The model leaves out what the standard model has: the energy transport in its core, and the change of composition with radius. Its pressure is a single power law, P = Kρ^(4/3), that the gas does not follow in detail.

### Try

Set the index in the calculator to 2.5, between the n = 1.5 polytrope and Eddington's n = 3 (A19.1 refuses any index above 3). Then compare the n = 3 central temperature, 1.203 × 10⁷ K at the zero-age μ and 1.676 × 10⁷ K at today's central μ, with the standard model's 1.5696 × 10⁷ K, and ask which of the model's assumptions would have to change to land between them.

### Build it yourself

The structure is in `engine/tier19_stars/structure.py`: `ball(n, mass, radius, mu)` gives the central density, pressure and temperature, `uniform_ball(mass, radius, mu)` the index-0 case, and `mean_molecular_weight(X, Y, Z)` the μ of a fully ionised gas. The constants ξ₁ and ω_n are from Tier 14d's Lane–Emden solver (`engine/tier14d_statistics/lane_emden.py`), and the index 0 values are exact.

### Sources

- Lane, J. H. (1870), American Journal of Science, second series 50, 57 (on the temperature of a gas ball that keeps its volume by its own heat); Emden, R. (1907), Gaskugeln, Teubner. Neither is in Crossref; their open text was not read.
- Eddington, A. S. (1926), The Internal Constitution of the Stars, Cambridge University Press (Cambridge Library Collection reissue, 1988, doi:10.1017/cbo9780511600005).
- Bahcall, J. N., Pinsonneault, M. H. and Basu, S. (2001), The Astrophysical Journal 555, 990 (doi:10.1086/321493; [arXiv:astro-ph/0010346](https://arxiv.org/abs/astro-ph/0010346)), Table 5, row "Standard": T_c, ρ_c, P_c and the zero-age and central Y and Z. The caption prints T_c in 10⁷ K and ρ_c in 10² g cm⁻³; the ideal gas at the centre's own composition reproduces the printed P_c to 0.5 per cent only with 10⁶ K and g cm⁻³, so the caption's powers of ten are misprints (`simulation/datasets/sun.py`).
- The constants are in `engine/tier19_stars/units.py` (IAU 2015, Prsa et al. 2016); the lesson is `docs/tier_notes/tier19.md`.
