### The question

Turn up the hop between the scalar and the links at β = 1. How does the decay of the gauge-invariant line change, and does the plaquette channel decay at all on a torus of 8 by 8?

### The calculator's answer

The decay length of the line, from ln C(r) = a − r/ξ over the distances where the correlator is above its noise, is a rate of the links' own angles. The tree-level estimate √(κ/β) is the leading order of a photon mass, m_γ a, and is a different quantity from the line's. Neither is identified with the other here.

### In the scene

The Scene has no view of the scalar yet, so this world is the figures alone. The chains are on 8 by 8 with the orbit moves on, since the observables are gauge invariant, 6 000 sweeps after 1 000 settling.

| κ | line decay length (sites) | error | tree level √(κ/β) |
|---|---|---|---|
| 0.25 | 0.498 | 0.035 | 0.500 |
| 0.5 | 0.796 | 0.019 | 0.707 |
| 1.0 | 1.588 | 0.022 | 1.000 |
| 1.5 | 2.981 | 0.033 | 1.225 |
| 2.0 | 4.556 | 0.041 | 1.414 |
| 3.0 | 7.204 | 0.049 | 1.732 |

### What it shows

The line's decay length grows with κ, while the tree-level length √(β/κ) falls: the two move in opposite directions, so the tree level does not describe the line. The plaquette channel's connected correlators, at distances one to four, are flat at an offset of order −var/V: each sample's mean is subtracted, so the connected correlator summed over every displacement on the torus is zero. The plaquette cos P is even under charge conjugation and the photon's field strength is odd, so this channel is not the photon's. A rate is fitted to them only where the fit has a minimum inside its grid, and at κ = 0.5 the fit returns 0.31 ± 0.08 from data that do not decay. No plaquette-channel mass is claimed.

### Try

Compare with [the closed form at β = 0](preset:HIGGS_LINE_AT_BETA_ZERO), where the same line has no plaquettes. Then check [Elitzur's zero on the ensemble](preset:HIGGS_ELITZUR_ZERO), the one-point function that the gauge symmetry forces to zero.

### Build it yourself

`python tools/higgs_runs.py` writes the record these figures are read from, with the SHA-256 of the code that made them. A slow test reruns its check chain bit for bit.

### Sources

Elitzur, S. (1975), Phys. Rev. D 12, 3978, and Fradkin, E. and Shenker, S. H. (1979), Phys. Rev. D 19, 3682: both to read (docs/project/sources/TO_READ.md). The decay and the cosh forms are fits and have no source.
