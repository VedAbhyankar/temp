### The question

The scalar carries a gauge charge, so its one-point function Re φ is gauge variant. Elitzur's theorem says that such a function has zero expectation value in a lattice gauge theory. Does the ensemble show it?

### The calculator's answer

The theorem says the average of Re φ over the ensemble is zero. The code's orbit average, over copies of one configuration shifted by a constant gauge angle, is zero by the identity Σₖ cos(φ + 2πk/n) = 0 for n ≥ 2. It is zero by construction and tests nothing about the ensemble.

### In the scene

The Scene has no view of the scalar yet, so this world is the figures alone. The chains are on 8 by 8 at κ = 1.5 and β = 1, 6 000 sweeps after 1 000 settling.

- Single flips only: ⟨Re φ⟩ = −0.0008 ± 0.0092. This is the ensemble's test.
- Orbit moves: ⟨Re φ⟩ = +0.0008 ± 0.0012. A constant gauge angle is added after every sweep, which holds the average at zero by construction, so this row is not a test.

The gauge-invariant link, Re(φ* U φ), is 0.6941 ± 0.0016 with single flips and 0.6971 ± 0.0016 with orbit moves.

### What it shows

With single flips the zero holds within one standard error, which is the ensemble's test. The gauge-invariant link is not zero: it is the measurable object of the model, and the two chains differ by 0.0030, 1.3 combined standard errors.

### Try

Compare with [the decay of the open line](preset:HIGGS_KAPPA_SWEEP), which is gauge invariant and not zero at any κ above zero.

### Build it yourself

`python tools/higgs_runs.py --analyse` prints the Elitzur rows from the saved record.

### Sources

Elitzur, S. (1975), Phys. Rev. D 12, 3978: to read (docs/project/sources/TO_READ.md). The identity used for the orbit average is elementary trigonometry.
