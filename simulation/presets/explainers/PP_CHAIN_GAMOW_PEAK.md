### The question

Tier 14e's tunnelling gives the rate at which one nucleus of a given kind decays. A star asks a different question: does the centre of the Sun fuse hydrogen fast enough to shine at 3.828 × 10²⁶ W? The first step is the reaction at the centre. Which proton pairs fuse there, at what energy, and how much energy each fusion releases?

### The calculator's answer

The Gamow energy of two protons, E_G = 2 μc² (πα Z₁Z₂)² with μc² = m_p/2 = 469.14 MeV, is 493.1 keV. The standard solar model's centre, from Bahcall, Pinsonneault and Basu (2001), Table 5, row "Standard", is at T_c = 15.696 × 10⁶ K with ρ_c = 1.527 × 10⁵ kg m⁻³ and X_c = 0.3397. There kT = 1.3526 keV, and the Maxwell–Boltzmann distribution times the Gamow factor peaks at

E₀ = (kT/2)^(2/3) E_G^(1/3) = 6.087 keV, with width Δ = (4/√3)(E₀ kT)^(1/2) = 6.63 keV.

The peak lies 4.5 kT above the thermal energy scale, so the reaction runs on the high tail of the distribution.

The reactivity is the integral over the peak of the astrophysical S-factor times the Gamow factor: <σv> = 1.595 × 10⁻⁴³ cm³ s⁻¹. The S-factor is S(E) = S₀ (1 + (S'/S) E) with S₀ = (4.01 ± 0.04) × 10⁻²² keV b and S'/S = (11.2 ± 0.1) MeV⁻¹ (Adelberger et al. 2011, Table 1 and Eq. 19). Each range below is first order: the printed uncertainty moved alone.

- S₀: ±1.0 per cent of the reactivity.
- S'/S: ±0.07 per cent.
- The first omitted term, (S'/S)² E², taken as the model error: +0.69 per cent.
- Simpson's rule on N and 2N intervals: 1.2 × 10⁻¹³ relative, by Richardson's estimate.

Each fusion releases 13.366 MeV before its neutrino, half the chain's net 26.731 MeV, which the atomic masses give. The energy rate per unit mass is ε = ½ (X ρ/m_p)² <σv> Q_f / ρ, which gives ε_c = 10.75 erg g⁻¹ s⁻¹ at the centre, with a range from 10.65 to 10.83 (the S₀ uncertainty below, the model error above). The Sun's mean is L/M = 3.828 × 10²⁶ W over 1.98841 × 10³⁰ kg, 1.925 erg g⁻¹ s⁻¹.

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, a proton, stands at rest at the origin with the mass of a proton; nothing moves. The numbers come from `physics/quantum/nuclei/solar.py` and appear in the explainer's code.

### What it shows

The centre releases 5.6 times the Sun's mean rate: the energy is made where the density and the temperature are both high, and the rate falls steeply outward. The Gamow peak sits at 6 keV, far above the mean thermal energy of 1.35 keV, so the rate is set by the tail of the distribution and by the S-factor. The reactivity is known to about one per cent, and that uncertainty sets the luminosity's own uncertainty, as the next preset shows.

The 13.37 MeV per fusion is the chain's net energy divided by its two fusions. Most of the energy is released in the later steps of each cycle, which are not counted as separate reactions in the rate: this bookkeeping is the assumption A14e.7, and it is stated with its neutrino range.

### Try

Load [The Sun's luminosity from an n = 3 core](preset:SOLAR_CORE_LUMINOSITY): the same reaction integrated over a polytrope of the Sun's mass and radius, which gives its luminosity. Load [The pp neutrino flux the Sun's photons require](preset:PP_NEUTRINO_FLUX): the flux the photon power requires, with the neutrinos of the same fusions.

### Build it yourself

```python
from physics.quantum.nuclei import solar

kt = solar.kt_kev(15.696e6)
e_g = solar.gamow_energy_kev(1, 1)
print("E_G keV", round(e_g, 1), "kT keV", round(kt, 4))
print("E0 keV", round(solar.gamow_peak_kev(e_g, kt), 3), "width keV", round(solar.gamow_width_kev(e_g, kt), 2))
reactivity = solar.reactivity_cm3_per_s(15.696e6, with_error=True)
print("reactivity cm^3/s", "%.4e" % reactivity.value, "relative error", "%.1e" % (reactivity.error / reactivity.value))
print("model error", round(solar.quadratic_model_error(15.696e6), 5))
rate = solar.energy_rate_w_per_kg(15.696e6, 1.527e5, 0.3397)
print("centre erg/g/s", round(rate * 1e4, 2))
```

### Sources

- G. Gamow, "Zur Quantentheorie des Atomkernes", Zeitschrift für Physik 51, 204 (1928), doi:10.1007/BF01343196: the tunnelling factor, cited in Tier 14e.1.
- E. G. Adelberger et al., "Solar fusion cross sections II: the pp chain and CNO cycles", Reviews of Modern Physics 83, 195 (2011), arXiv:1004.2318: S₁₁(0) = (4.01 ± 0.04) × 10⁻²² keV b (Table 1) and S'/S = (11.2 ± 0.1) MeV⁻¹ (Eq. 19), read from the HTML version (v3), section III.
- J. N. Bahcall, M. H. Pinsonneault and S. Basu, "Solar models: current epoch and time dependences, neutrinos, and helioseismological properties", The Astrophysical Journal 555, 990 (2001), arXiv:astro-ph/0010346, Table 5, row "Standard": the centre's T_c, ρ_c and X_c, as the dataset SUN holds them.
- The Gamow-peak width formula Δ = (4/√3)(E₀ kT)^(1/2) is the usual one (Rolfs and Rodney, Cauldrons in the Cosmos, 1988): named here; unread in this build.
