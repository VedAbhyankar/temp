### The question

The continuum passage, a lattice spacing going to zero, is made by taking the coupling to its critical value, where the correlation length in lattice units grows without bound. Does the second-moment correlation length of the saved runs reach the criterion ξ₂/a ≥ 10, and is the box large enough to read it?

### The calculator's answer

The correlation length is read from the second moment of the connected correlator on a torus of side L:

ξ₂ = √(χ/F − 1) / (2 sin(π/L)), with χ = L²⟨m²⟩_conn and F the Fourier component at the smallest non-zero momentum 2π/L, averaged over the two axes.

The criterion is ξ₂/a ≥ 10: at that ratio the O(a²) error of this action, (a/ξ)², is below 1 per cent. The reading is taken where ξ₂ is below L/4, because a torus bounds the correlation length near its side. The estimator equals the exponential decay length only as the length grows without bound. On the Gaussian model the second-moment length is 16 per cent below the exponential one at κ = 0.2, and 2 per cent below at κ = 0.45; that difference is the lattice dispersion's, a labelled model error.

### In the scene

The world is the figures of the same saved runs as [the critical coupling](preset:PHI4_CRITICAL_COUPLING), at λ = 1 on lattices of 8, 16 and 32 sites a side. Each run's second-moment samples are averaged over 20 blocks of 10 000 sweeps, and the error is the jackknife's.

### What it shows

On the disordered side the sizes agree. At κ = 0.62, ξ₂ = 4.18 ± 0.13 on 16 sites and 4.16 ± 0.22 on 32 sites. Toward the crossing it grows on 32 sites: 6.22 ± 0.39 at κ = 0.64, 10.88 ± 0.61 at κ = 0.66, and 13.5 ± 5.1 at κ = 0.68, where the chain's autocorrelation time is 840 sweeps.

At the crossing the box sets the reading. By linear interpolation, ξ₂ at κ = 0.685 is about 7.3 on 8 sites and 14.8 on 16 sites. On 32 sites the reading at κ = 0.68 is 13.5 ± 5.1. All of these lie above L/4, which is 2, 4 and 8, so none is a continuum reading. From 8 to 16 sites ξ₂ roughly doubles with the side; from 16 to 32 sites it does not grow beyond its error.

The runs above κ = 0.69 are not read as correlation lengths. On 32 sites the chain at κ = 0.70 has an autocorrelation time of 120 sweeps and stays in one of its two vacua, so the connected χ measures the sample mean and not the fluctuation. The value 1.9 there is an artefact of that, and the same holds for the larger κ.

The criterion itself is not reached on any size here. A reading of ξ₂/a = 10 with the box at least four lengths across needs a side of at least 40 sites at this coupling.

The estimator is checked on the Gaussian model (λ = 0) at κ = 0.2. There ξ₂ = √(κ/(2 − 4κ)) = 0.4082 on every torus, and the chain of 200 000 sweeps gives 0.3943 ± 0.0243 on 8 sites and 0.3881 ± 0.0950 on 16 sites, each within one standard error of the exact value. The exponential length of the same model is 1/arccosh((1 − κ)/κ) = 0.4846; a sum over the modes of a 64-site torus reproduces it to 0.3 per cent, and the difference from ξ₂ is the 16 per cent dispersion gap above.

### Try

Compare with [the critical coupling itself](preset:PHI4_CRITICAL_COUPLING), where the crossing is read.

### Build it yourself

```python
scene.stop_at_time(decimal("1e-9", SECOND))
```

### Sources

The figures are the saved runs of tools/phi4_crossing.py (simulation/presets/runs/PHI4_CRITICAL_COUPLING.json), read by engine/tier17c_lattice/phi4_analysis.py. The estimator and the Gaussian closed forms are in engine/tier17c_lattice/phi4.py, and the criterion is A17c.7 (docs/assumptions/tier17.md). The passage from discrete to continuous is in docs/plans/discrete_to_continuous.md, section 2.
