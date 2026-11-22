### The question

Every pp fusion emits one neutrino, and two fusions make a cycle of four protons that releases 26.73 MeV of energy. If the Sun's photons come from the chain, how many pp neutrinos must reach the Earth? The count follows from the luminosity alone: it is the luminosity constraint (Bahcall and Ulrich 1988, named here and not read in this build). Is the constraint met by the neutrinos the detectors have measured?

### The calculator's answer

The photon power is L = 3.828 × 10²⁶ W, exact by the IAU 2015 definition. Per cycle, the photons carry 26.731 MeV minus the energies of the two neutrinos. Each neutrino takes between 0 and the endpoint of the pp spectrum, E_max = 2 m_p − m_d − m_e = 0.4202 MeV, from the masses. The number of pp neutrinos at the Earth per square centimetre per second is therefore between

Φ = 2 L / (Q_net) / (4π AU²) = 6.357 × 10¹⁰ cm⁻² s⁻¹, with the neutrinos taking no energy, and
Φ = 2 L / (Q_net − 2 E_max) / (4π AU²) = 6.563 × 10¹⁰ cm⁻² s⁻¹, with each taking the endpoint.

The astronomical unit is 1.495978707 × 10¹¹ m, exact (IAU 2012). The range is the neutrino energy's; the other branches' neutrinos (⁷Be, ⁸B, pep, CNO) are carried below as its model error.

The measured figures held beside it, in `simulation/datasets/solar_neutrinos.py`:

- SNO, 2002, the 8B flux from the charged-current reaction: 1.76 ± 0.05 (stat) ± 0.09 (syst) × 10⁶ cm⁻² s⁻¹; quadrature total 0.103 × 10⁶;
- SNO, 2002, the 8B flux from the neutral-current reaction: 5.09 (+0.44, −0.43) (stat) (+0.46, −0.43) (syst) × 10⁶ cm⁻² s⁻¹, symmetrised to 5.09 ± 0.62 × 10⁶;
- Homestake, Cleveland et al. (1998): 2.56 ± 0.16 (stat) ± 0.16 (syst) SNU, one SNU being 10⁻³⁶ captures per target atom per second; quadrature total 0.226 SNU.

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, a proton labelled "pp", stands at rest at the origin; nothing moves. The flux range comes from `pp_neutrino_flux_range` in `physics/quantum/nuclei/solar.py`.

### What it shows

The luminosity requires a pp neutrino flux of 6.36 to 6.56 × 10¹⁰ cm⁻² s⁻¹ at the Earth, with a spread of three per cent set by the neutrino energies alone. The one measured pp flux is Borexino's, (6.6 ± 0.7) × 10¹⁰ cm⁻² s⁻¹ (Borexino Collaboration 2014; its total uncertainty as a 2015 slide summary gives it, the stat and syst split not read). Its midpoint against the range's: the luminosity constraint's midpoint is 6.46 × 10¹⁰, with a standard uncertainty of the rectangular range, 0.06 × 10¹⁰ (half the width over √3). The constraint counts every cycle's two neutrinos as pp neutrinos, as if every cycle ran through pp-I. In the standard solar model a pep, ⁷Be, ⁸B, hep or CNO neutrino stands in for one pp neutrino in its cycle, and their fluxes sum to 0.56 × 10¹⁰ cm⁻² s⁻¹ (Vinyoles et al. 2017, ApJ 835, 202, Table 6, B16-GS98: ⁷Be 4.93 × 10⁹, pep 1.44 × 10⁸, ¹³N 2.78 × 10⁸, ¹⁵O 2.05 × 10⁸, ⁸B 5.46 × 10⁶), 8.6 per cent of the constraint. That share is the model error of the constraint read as the pp flux, a sourced estimate carried beside the comparison (item 72): with Borexino's 0.70 × 10¹⁰ and the range's 0.06 × 10¹⁰ in quadrature, the combined standard uncertainty is 0.90 × 10¹⁰, and the two differ by 0.14 × 10¹⁰, 0.16 standard uncertainties: they agree. Borexino's figure is UNVERIFIED against the paper: it is read from a slide summary, and the paper is to read. The range, 6.36 to 6.56, lies within 0.04 × 10¹⁰ of Borexino's central value, and inside its 1σ band.

SNO's charged-current reaction has a kinetic-energy threshold of 5 MeV, so it counts the 8B neutrinos, whose flux in the record is about 10⁻⁴ of the pp flux; SNO's figures measure other fluxes and carry no verdict here. Homestake's chlorine capture needs neutrinos above its own threshold, which lies above the pp endpoint of 0.42 MeV (the threshold's value is not read in this build).

The two SNO values give the electron-neutrino share of the 8B flux: the charged-current flux over the neutral-current flux is 1.76 / 5.09 = 0.35, about a third of the 8B neutrinos arriving at the Earth as electron neutrinos.

### Try

Load [The pp reaction at the Sun's centre](preset:PP_CHAIN_GAMOW_PEAK): the reaction whose neutrinos these are, with its energy per fusion. Load [The Sun's luminosity from an n = 3 core](preset:SOLAR_CORE_LUMINOSITY): the same photon power, from the pp chain at the centre of a polytrope.

### Build it yourself

```python
from physics.quantum.nuclei import solar

low, high = solar.pp_neutrino_flux_range(3.828e26)
print("pp flux cm^-2 s^-1", "%.4e" % low, "to", "%.4e" % high)
print("endpoint MeV", round(solar.NEUTRINO_ENDPOINT_MEV, 5), "net MeV", round(solar.net_energy_mev(), 3))
```

### Sources

- Adelberger et al. (2011) and Bahcall et al. (2001) are cited in the centre's explainer.
- A. Ahmad et al. (SNO Collaboration), "Direct evidence for neutrino flavor transformation from neutral-current interactions in the Sudbury Neutrino Observatory", arXiv:nucl-ex/0204008 (2002): the 8B charged-current and neutral-current fluxes, read from the abstract (the journal reference, Physical Review Letters 89, 011301, is not read in this build).
- B. T. Cleveland et al., "Measurement of the Solar Electron Neutrino Flux with the Homestake Chlorine Detector", The Astrophysical Journal 496, 505 (1998), doi:10.1086/305343: the chlorine rate, read from the abstract.
- J. N. Bahcall and R. K. Ulrich (1988), the luminosity constraint on the pp flux: named here; unread in this build, and its volume is not given.
