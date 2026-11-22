### The question

An alpha particle inside a nucleus has less energy than the Coulomb barrier outside it, yet uranium-238 and polonium-212 decay. How long does tunnelling take? Gamow's model answers with one parameter, the radius of the well the alpha is held in. Does one parameter reproduce the half-lives of fifteen emitters that span 24 decades?

### The calculator's answer

The Q-value of each decay comes from the AME 2020 atomic mass excesses: Q = M(parent) − M(daughter) − M(⁴He). For polonium-212 Q = 8.9542 MeV, for polonium-210 5.4075 MeV, for radium-226 4.8707 MeV and for uranium-238 4.2699 MeV.

With the Gamow factor G, computed by Simpson's rule and extrapolated, the half-life is t½ = ln 2 / (ν e^(−2G)), where ν is the assault frequency, v/(2R), a labelled estimate. The one free parameter, the well's radius constant r0, is fitted by least squares on log₁₀ t½: r0 = 1.476 fm.

Each emitter's model half-life, against NUBASE 2020's measured value, in decades (log₁₀ of model over measured): polonium-210 −1.237; polonium-212 −0.339; polonium-214 −0.137; polonium-216 −0.071; radon-220 +0.107; radon-222 +0.109; radium-224 +0.065; radium-226 +0.135; thorium-228 +0.132; thorium-230 +0.189; thorium-232 +0.321; uranium-234 +0.110; uranium-236 +0.168; uranium-238 +0.294; plutonium-242 −0.006.

The measured half-lives run from polonium-212's 2.944 × 10⁻⁷ s (294.4 ns) to thorium-232's 4.418 × 10¹⁷ s (14.0 Gy): 24.2 decades of log₁₀ t½ in seconds, from −6.53 to +17.65.

### In the scene

A calculator: a plane of two axes, one step of a second, stopped at one second. One body, ²¹²Po, stands at rest at the origin with the mass of 212 u; nothing moves. Each emitter has a row: the model's half-life as the theory, NUBASE 2020's ground-state half-life as the measurement, with its uncertainty as printed.

### What it shows

The model is good to a decade over 24 decades, from polonium-212 to thorium-232: fourteen of the fifteen emitters lie within 0.34 decades of their measured half-lives, most within 0.2. The exception is polonium-210, whose measured half-life is 1.2 decades longer than the model's: 1.2 × 10⁷ s, 138.4 days.

The comparison is made in decades, where the model's error lives. The model's own standard uncertainty is the scatter of its residuals, 0.378 decades (fifteen emitters, one fitted parameter, fourteen degrees of freedom), and it enters each row in quadrature with the measured σ carried to the logarithm, σ/(t ln 10), which is below 10⁻³ decades for every emitter. Each emitter is judged against the model fitted to the other fourteen, with their scatter, since an emitter's own residual inside the scatter would shrink its distance. Fourteen emitters agree, from plutonium-242 at 0.02σ to polonium-212 at 0.94σ; polonium-210, against the others' scatter of 0.168 decades, lies 7.85σ from the model and disagrees.

The Geiger–Nuttall line, log₁₀ t½ against Z_d/√Q, has slope 1.455 in the data, with residual RMS 0.60 decades. The model's own line has slope 1.489 and RMS 0.38 decades. The leading-order Gamow slope, for a well of zero radius, is 1.703. Both fitted slopes lie below it. To first order in √(R/r_t) the closed form at finite R is G ≈ G₀ − 4√(μc² Z_d k R)/ħc, a correction that does not depend on Q, but grows with Z_d and R; among the fifteen emitters Z_d and A rise with Z_d/√Q, so the correction tilts the line.

Polonium-210 is the one emitter the model misses, and its parent is the one with a closed neutron shell: N = 126, the magic number Mayer (1948) and Haxel, Jensen and Suess (1949) identified. The liquid-drop picture the model rests on has no shell term, so the alpha's preformation in a closed-shell parent is not represented. Wang, Qian, Ren et al. (2017) deduce the alpha's preformation probability from measured and calculated decay widths across N = 124 to 130 and find the N = 126 and Z = 82 shell closures strongly affect the alpha's formation before its penetration. The sign agrees with that reading: the measured decay is slower than the model's.

### Try

Load [Binding energy per nucleon](preset:BINDING_ENERGY_CURVE): the same atomic masses give the Q-values here and the binding energies there. The alpha particle's binding in helium-4 is what makes its emission energetically possible.

### Build it yourself

```python
from physics.quantum.nuclei.alpha import fit_r0, half_life_model, q_value_mev
from simulation.datasets.alpha_decay import EMITTERS
from simulation.datasets.nuclei import mass_excess_table

masses = mass_excess_table()
helium = masses[(2, 4)][0]
rows = []
for Z, A, name, measurement in EMITTERS:
    Q = q_value_mev(masses[(Z, A)][0], masses[(Z - 2, A - 4)][0], helium)
    rows.append((name, Z, A, Q, measurement.value.value, measurement.sigma.value))
r0 = fit_r0(rows)
print("r0 in fm", round(r0, 4))
for name, Z, A, Q, t, sigma in rows:
    print(name, round(Q, 4), "%.4e s" % half_life_model(Z, A, Q, r0))
```

### Sources

- F. G. Kondev et al., "The NUBASE2020 evaluation of nuclear physics properties", Chinese Physics C 45, 030001 (2021), doi:10.1088/1674-1137/abddae: the ground-state half-lives (retrieved 2026-10-12). Uranium-238 is printed as 4.463 Gy with a standard uncertainty of 0.003 Gy.
- M. Wang et al., "The AME 2020 atomic mass evaluation (II)", Chinese Physics C 45, 030003 (2021), doi:10.1088/1674-1137/abddaf: the mass excesses for the Q-values.
- G. Gamow, "Zur Quantentheorie des Atomkernes", Zeitschrift für Physik 51, 204 (1928), doi:10.1007/BF01343196.
- R. W. Gurney and E. U. Condon, "Wave mechanics and radioactive disintegration", Nature 122, 439 (1928), doi:10.1038/122439a0.
- H. Geiger and J. M. Nuttall, "The ranges of the α particles from various radioactive substances and a relation between range and period of transformation", Philosophical Magazine 22, 613 (1911), doi:10.1080/14786441008637156: the empirical law of 1911, log λ linear in log R, the decay constant against the alpha's range in air, the origin of the name. The Z/√Q line tested here is the later form, the one Gamow's theory gives.
- R.-Y. Wang, Y.-B. Qian, Z.-Z. Ren et al., "Signatures of shell evolution in alpha decay across the N = 126 shell closure", Chinese Physics C 41, 064103 (2017), doi:10.1088/1674-1137/41/6/064103: the closed shells' effect on the alpha's preformation.
- M. G. Mayer; O. Haxel, J. H. D. Jensen and H. E. Suess: see the binding explainer's sources.
