### The question

The continuum passage, a lattice spacing going to zero, is made by reading the correlation length in lattice units. Is the lattice of the critical coupling fine enough for that reading, by the criterion that ξ/a must reach 10?

### The calculator's answer

The correlation length is ξ = 1/ln(C(1)/C(2)), where C(r) is the correlator of the field at separation r along one axis, averaged over the lattice. The criterion is ξ/a ≥ 10: at that ratio the O(a²) error of this action, (a/ξ)², is below 1 per cent. Its error is a labelled order, read from the stencil's truncation, and not a fitted coefficient.

### In the scene

The world is the figures of the same saved runs as [the critical coupling](preset:PHI4_CRITICAL_COUPLING), at λ = 1 on the 32 × 32 lattice, the largest size. The correlator is averaged over each of 20 blocks of 10 000 sweeps, and its error is the jackknife's.

### What it shows

At κ = 0.68, the coupling near the crossing, ξ/a = 5.67 ± 0.14. At κ = 0.70, ξ/a = 10.13 ± 0.14, which meets the criterion. Interpolating between them, ξ/a reaches 10 at κ = 0.6994, about 0.015 above the crossing.

So the critical coupling of this lattice fails the criterion: ξ/a is about 6.8 there, not 10. The lattice size does not change this. ξ is set in lattice units by κ, and the values at κ = 0.70 are the same on 8, 16 and 32 sites within their errors (10.6, 9.8 and 10.1). A larger lattice lowers the finite-size drift of the crossing, and it does not make the spacing smaller. To reach ξ/a = 10 at finite size with the box at least four correlation lengths across, the side must be about 40 sites, at a coupling of 0.70 or more.

### Try

Compare with [the crossing itself](preset:PHI4_CRITICAL_COUPLING), which is where the criterion is judged.

### Build it yourself

```python
scene.stop_at_time(decimal("1e-9", SECOND))
```

### Sources

The figures are the saved runs of tools/phi4_crossing.py (simulation/presets/runs/PHI4_CRITICAL_COUPLING.json), read by engine/tier17c_lattice/phi4_analysis.py. The criterion is A17c.3 (docs/assumptions/tier17.md). The passage from discrete to continuous is in docs/plans/discrete_to_continuous.md, section 2.
