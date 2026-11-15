### The question

What does H-alpha, the 3 → 2 line of hydrogen, become in a field of one tesla? How many components are there, what is the spacing, and how is each component polarised?

### The calculator's answer

The Schrödinger line sits at 656.469606 nm in vacuum. The dipole rule allows fifteen pairs of sublevels between the shells 3 and 2 (A14b.15): nine from 3d to 2p, three from 3p to 2s and three from 3s to 2p, all with Δm = 0 or ±1. Each sub-line splits into the same three components, at −k, 0 and +k, with k = mu_B B / hc = 0.46686448 cm⁻¹ = 0.0201196 nm. The span of the three is 0.0402393 nm. In frequency the step is the Larmor frequency over 2 pi, 13.996245 GHz.

The angular strengths of the three Δm are equal in each sub-line: one third for Δm = 0 and one third for each of Δm = ±1. The radial integrals of the sub-lines are not in the calculator, so the strengths of the three sub-lines against one another are not stated here.

The model errors are the nucleus's motion, which reduces the step by the factor 0.99945538 to 0.46661021 cm⁻¹ (its omitted term 2.5426 × 10⁻⁴ cm⁻¹, 0.054 per cent), and the spin's anomaly, whose weak-field size is 0.37436 cm⁻¹ for the largest component, at one tesla outside its range.

### In the scene

The same calculator body at rest, one second. The three components are read at the one moment.

### Look

At t = 1.000 s, the Δm = −1 component lies at −0.46686448 cm⁻¹, which is −0.0201196 nm from the centre. It is a σ line: circularly polarised along the field, linearly polarised across it.

At t = 1.000 s, the Δm = 0 component is at the centre, 656.469606 nm in vacuum. It is a π line: linearly polarised parallel to the field, and seen only across it, since it does not radiate along the field.

At t = 1.000 s, the Δm = +1 component lies at +0.46686448 cm⁻¹, which is +0.0201196 nm from the centre. It is a σ line of the opposite circular handedness to the Δm = −1 component.

### What it shows

One line becomes a triplet, with the spacing set by mu_B B alone in the normal effect. Viewed across the field the triplet shows all three components, with π linear and σ linear and perpendicular to π; viewed along the field only the two σ components are seen, with opposite circular handedness. The shifts are exact in the normal effect with its two omitted terms carried: the reduced mass, 2.5426 × 10⁻⁴ cm⁻¹, and the spin, whose full pattern needs the spin–orbit coupling of Tier 16c and is not computed here.

### Try

[The base case: the 2p states and the bohr magneton](preset:ZEEMAN_BASE_CASE); [the field sweep from 0 to 5 T](preset:ZEEMAN_FIELD_SWEEP).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

- The Schrödinger H-alpha centre from `physics/quantum/atom/series.py`; the dipole pairs from `physics/quantum/atom/zeeman.py` (A14b.14, A14b.15).
- CODATA 2022 and the record of `records.py`, as in ZEEMAN_BASE_CASE.
- Zeeman's observations of 1896 to 1897, and Lorentz's account of them: to read.
