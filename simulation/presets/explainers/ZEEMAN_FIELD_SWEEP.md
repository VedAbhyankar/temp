### The question

How does the normal triplet of H-alpha grow as the field rises from 0 to 5 T, and at what field does the normal pattern stop being the answer?

### The calculator's answer

The normal step is linear in the field: k(B) = mu_B B / hc, 0.46686448 cm⁻¹ per tesla (A14b.14). The table gives the step at each field, its ratio to the 2P fine interval of 0.3658881 cm⁻¹ (balmer.py, read 2026-10-12), the reduced-mass term (A14b.16), and the weak-field anomaly of the largest H-alpha component (A14b.17).

| B (T) | step (cm⁻¹) | step (nm) | step / fine interval | reduced-mass term (cm⁻¹) | weak-field anomaly (cm⁻¹) |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 0.233432 | 0.010060 | 0.638 | 1.2713 × 10⁻⁴ | 0.18718 |
| 1.0 | 0.466864 | 0.020120 | 1.276 | 2.5426 × 10⁻⁴ | 0.37436 |
| 2.0 | 0.933729 | 0.040239 | 2.552 | 5.0852 × 10⁻⁴ | 0.74872 |
| 3.0 | 1.400593 | 0.060359 | 3.828 | 7.6279 × 10⁻⁴ | 1.12307 |
| 4.0 | 1.867458 | 0.080479 | 5.104 | 1.01705 × 10⁻³ | 1.49743 |
| 5.0 | 2.334322 | 0.100598 | 6.380 | 1.2713 × 10⁻³ | 1.87179 |

The breakdown is where the step equals the fine interval: B = 0.78371 T. Below it the weak-field (Landé) expansion is the approximation, and the anomaly of the largest component is 0.80 of the step at every field there. Above it the field's energy exceeds the fine structure, and the pattern tends to the Paschen–Back limit as the field grows.

### In the scene

The same calculator body at rest, one second. The sweep is read from the calculator's values at each field, with no moving body.

### What it shows

The splitting is linear in B: each doubling of the field doubles the step. Below 0.78371 T the normal triplet is wrong by the spin's anomaly, which is 0.80 of the step for the largest component, and the components are not three lines. Above 0.78371 T the spin decouples from the orbit: each component tends to a triplet displaced from the normal positions by a constant offset, set by the fine structure of its two levels. That offset does not vanish with the field, and the weak-field figures in the last column are not its size above the breakdown; they are shown as the weak-field extrapolation. The offsets need the spin–orbit coupling of Tier 16c, which this tier does not add.

The reduced-mass term grows with the field, but it stays at 0.054 per cent of the step at every field.

### Try

[H-alpha in one tesla: the normal triplet](preset:ZEEMAN_HALPHA_TRIPLET); [the base case: the 2p states and the bohr magneton](preset:ZEEMAN_BASE_CASE).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

- The fine interval, 0.3658881 cm⁻¹: the ASD's 2P_3/2 and 2P_1/2 levels, read 2026-10-12 (`balmer.py`).
- CODATA 2022 (`records.py`) and the anomaly of Fan, Myers, Sukra and Gabrielse (2023).
- The Paschen–Back limit and the Landé formula: to read.
