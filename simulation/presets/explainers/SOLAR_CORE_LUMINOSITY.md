### The question

Does the centre of a star of the Sun's mass and radius, burning hydrogen by the pp chain, shine at the Sun's luminosity? The question has two parts: the rate at each point of the star, and the temperature and density that the star's structure gives there. The first is the previous explainer's; this one takes the structure from the simplest model that has a centre, the polytrope of index 3.

### The calculator's answer

The model is Eddington's standard model, an n = 3 polytrope (Lane 1870; Chandrasekhar 1939, table 4), with the Sun's mass M = GM/G and radius R = 6.957 × 10⁸ m (IAU 2015), and the zero-age mean molecular weight μ = 0.6135. Its Lane–Emden solution has ξ₁ = 6.896849 and ω₃ = 2.018236, from Tier 14d's solver. The model's centre is

T_c = μ m_u G M ξ₁ / (4 k R ω₃) = 1.2026 × 10⁷ K, and ρ_c = M ξ₁³ / (4π R³ ω₃) = 7.64 × 10⁴ kg m⁻³,

so T_c is 0.77 of the standard solar model's 15.696 × 10⁶ K, and ρ_c is 0.50 of its 1.527 × 10⁵ kg m⁻³.

The nuclear power is the integral of the pp rate over the mass: L_nuc = (M / ω₃) ∫₀^ξ₁ ε(ξ) ξ² θ³ dξ, where θ is the Lane–Emden function and ε is the energy rate of the previous explainer, with the composition X = 0.7077 of the zero-age Sun. Simpson's rule on two grids gives

L_nuc = 1.7035 × 10²⁶ W = 0.4450 L_sun, with a quadrature error of 1.1 × 10¹³ W (6 × 10⁻¹⁴ relative).

Each range is first order. The reactivity's S₀ uncertainty (±1.0 per cent) and its first omitted term (+0.69 per cent) move L_nuc to between 0.4406 and 0.4481 L_sun. The photons carry less than the nuclear power, because each fusion's neutrino takes some energy: with the neutrino taking the whole endpoint of 0.4202 MeV, the photon power is 1.6499 × 10²⁶ W, 0.4310 L_sun.

At the centre's own composition, μ_c = 0.8549, the same ball has T_c = 1.676 × 10⁷ K and L_nuc = 7.092 × 10²⁶ W = 1.8527 L_sun.

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, the Sun, stands at rest at the origin with the Sun's mass; nothing moves. The luminosity comes from `polytrope_luminosity_w` in `physics/quantum/nuclei/solar.py`, and the sweep in the explainer's code.

### What it shows

The sweep in μ is the sweep in the centre's temperature, since at fixed mass and radius T_c is proportional to μ:

- μ = 0.6135 (T_c = 1.2026 × 10⁷ K): 0.4450 L_sun;
- μ = 0.6739: 0.6779 L_sun;
- μ = 0.7342: 0.9838 L_sun;
- μ = 0.7946: 1.3724 L_sun;
- μ = 0.8549 (T_c = 1.676 × 10⁷ K): 1.8527 L_sun.

The luminosity rises as μ to the power 4.30 between the zero-age composition and the centre's (the logarithmic slope of the two end values), so the luminosity is steep in the centre's temperature. The Sun's luminosity is reached at μ = 0.7370, a centre at T_c = 1.4447 × 10⁷ K (the bisection's own precision is below 10⁻⁶ in μ).

The standard model's centre is hotter than the polytrope's, 15.696 × 10⁶ K against 12.026 × 10⁶ K. With the same slope, a centre at the standard model's temperature would shine at about 0.445 × 3.14 = 1.40 L_sun, so the polytrope's shortfall, a factor of 2.2, is mostly the shortfall of its centre temperature (a sensitivity estimate; no model was run). The model's error, then, is the difference in T_c between the polytrope and the standard model. The polytrope fixes T_c from its mass, radius and μ; the standard model's centre has its own profile.

The rate law itself is not in question here: the same ε gives 10.75 erg g⁻¹ s⁻¹ at the standard centre and the mean of 1.93 erg g⁻¹ s⁻¹ over the whole Sun.

### Try

Load [The pp reaction at the Sun's centre](preset:PP_CHAIN_GAMOW_PEAK): the rate at the standard model's centre, and the Gamow peak where it is made. Load [The pp neutrino flux the Sun's photons require](preset:PP_NEUTRINO_FLUX): the neutrinos that the same photon power implies.

### Build it yourself

```python
from physics.quantum.nuclei import solar

zero_age = solar.polytrope_luminosity_w(0.6135)
print("L_nuc / L_sun", round(zero_age.value / solar.SOLAR_LUMINOSITY_W, 4))
print("photon / L_sun", round(zero_age.photon_low / solar.SOLAR_LUMINOSITY_W, 4))
for mu in (0.6135, 0.7342, 0.8549):
    print("mu", mu, round(solar.polytrope_luminosity_w(mu).value / solar.SOLAR_LUMINOSITY_W, 4))
```

### Sources

- Lane (1870) and Emden (1907) for the equation; Chandrasekhar, An Introduction to the Study of Stellar Structure (1939), table 4, for ξ₁ and ω₃, as Tier 14d's solver states them.
- J. N. Bahcall, M. H. Pinsonneault and S. Basu (2001), The Astrophysical Journal 555, 990, arXiv:astro-ph/0010346, Table 5, row "Standard": T_c = 15.696 × 10⁶ K, ρ_c = 152.7 g cm⁻³, X_c = 0.3397, and the zero-age composition Y = 0.2735, Z = 0.0188 for μ = 0.6135.
- E. G. Adelberger et al. (2011), Reviews of Modern Physics 83, 195, arXiv:1004.2318: the S-factor of the pp reaction (Table 1), as the centre's explainer states it.
- IAU 2015 Resolution B3 (A. Prsa et al. 2016, The Astronomical Journal 152, 41): the solar mass parameter, radius and luminosity, exact by definition.
