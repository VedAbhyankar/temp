### The question

The continuum passage, a lattice spacing going to zero, is made by taking the coupling to its critical value, where the correlation length in lattice units grows without bound. Does the second-moment correlation length of the saved runs reach the criterion ξ₂/a ≥ 10, and is the box large enough to read it?

### The calculator's answer

The correlation length is read from the second moment of the connected correlator on a torus of side L. The action is even in φ, so ⟨φ⟩ = 0 exactly on a finite torus and the connected correlator is the full one:

ξ₂ = √(χ/F − 1) / (2 sin(π/L)), with χ = L²⟨m²⟩ and F the Fourier component at the smallest non-zero momentum 2π/L, averaged over the two axes.

The criterion is ξ₂/a ≥ 10: at that ratio the O(a²) error of this action, (a/ξ)², is below 1 per cent. The reading is taken where ξ₂ is below L/4, because a torus bounds the correlation length near its side. The estimator equals the exponential decay length only as the length grows without bound. On the Gaussian model the second-moment length is 16 per cent below the exponential one at κ = 0.2, and 2 per cent below at κ = 0.45; that difference is the lattice dispersion's, a labelled model error.

### In the scene

The world is the figures of the same saved runs as [the critical coupling](preset:PHI4_CRITICAL_COUPLING), at λ = 1 on lattices of 8, 16 and 32 sites a side. Each run's second-moment samples are averaged over 20 blocks of 10 000 sweeps, and the error is the jackknife's.

### What it shows

On the disordered side the sizes agree. At κ = 0.62, ξ₂ = 4.18 ± 0.13 on 16 sites and 4.17 ± 0.23 on 32 sites. Toward the crossing it grows on 32 sites: 6.28 ± 0.41 at κ = 0.64, 10.88 ± 0.61 at κ = 0.66, and 25.94 ± 1.96 at κ = 0.68, where the chain's autocorrelation time is 840 sweeps.

At the crossing the box sets the reading. At κ = 0.68, ξ₂/L is 0.862 ± 0.019 on 8 sites, 0.862 ± 0.036 on 16 and 0.811 ± 0.061 on 32, equal within their errors: the ratio of the length to the box is the same at every size, which is what a critical point looks like on a finite lattice. The 16 and 32 ratios cross between κ = 0.68 and 0.70, beside the Binder crossing κ_c(16, 32) = 0.6850 ± 0.0094 of [the critical coupling](preset:PHI4_CRITICAL_COUPLING). Every reading from κ = 0.66 up lies above L/4, which is 2, 4 and 8, so none is a continuum reading.

In the ordered phase ξ₂ grows faster than the side (49 on 16 sites and 155 on 32 at κ = 0.74): there χ is the zero mode's, and ξ₂ is no correlation length. The sample mean of m is not subtracted from χ. Its ensemble value is zero, and on 32 sites above κ = 0.69 the chain stays in one vacuum, |⟨m⟩| 0.74 to 0.88; subtracting it gave readings near 1, a figure of the chain. The 32-site chain at κ = 0.76 has an autocorrelation time of 1 792 sweeps and blocks that disagree (88 ± 101), and it is not read.

The criterion itself is not reached on any size here. A reading of ξ₂/a = 10 with the box at least four lengths across needs a side of at least 40 sites at this coupling.

The estimator is checked on the Gaussian model (λ = 0) at κ = 0.2. There ξ₂ = √(κ/(2 − 4κ)) = 0.4082 on every torus. Twenty chains of 30 000 sweeps on 8 sites (seeds 1 to 20) give a mean of 0.4074 with a standard error of the mean of 0.013, and their spread, 0.059, matches the jackknife error of one chain, 0.062. The exponential length of the same model is 1/arccosh((1 − κ)/κ) = 0.4846; a sum over the modes of a 64-site torus reproduces it to 0.3 per cent, and the difference from ξ₂ is the 16 per cent dispersion gap above.

### Try

Compare with [the critical coupling itself](preset:PHI4_CRITICAL_COUPLING), where the crossing is read.

### Build it yourself

```python
scene.stop_at_time(decimal("1e-9", SECOND))
```

### Sources

The figures are the saved runs of tools/phi4_crossing.py (simulation/presets/runs/PHI4_CRITICAL_COUPLING.json), read by physics/fields/monte_carlo/phi4_analysis.py. The estimator and the Gaussian closed forms are in physics/fields/monte_carlo/phi4.py, and the criterion is A17c.7 (docs/notes/assumptions/tier17.md). The passage from discrete to continuous is in docs/project/plans/discrete_to_continuous.md, section 2.
