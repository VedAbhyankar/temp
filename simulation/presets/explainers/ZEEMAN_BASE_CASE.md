### The question

Hydrogen's levels in a magnetic field. Tier 14b's Schrödinger levels carry no magnetic term, so a uniform field leaves the 2l + 1 states of each level at one energy. How far does a field of one tesla shift the 2p states, which bohr magneton sets the shift, and does the value derived from the project's record agree with NIST's?

### The calculator's answer

The first-order term of the minimal coupling is mu_B B m_l per state (A14b.13). The bohr magneton is derived from the CODATA 2022 record as e h / 4 pi m_e, mu_B = 9.274010065738 × 10⁻²⁴ J/T, with a relative standard uncertainty of 3.1 × 10⁻¹⁰ from m_e. NIST's printed CODATA 2022 value is 9.2740100657(29) × 10⁻²⁴ J/T. The two differ by 3.8 × 10⁻³⁵ J/T, which is 0.013 of NIST's standard uncertainty, so they agree.

At one tesla the shift per unit of m_l is k = mu_B B / hc = 0.46686448 cm⁻¹. The three 2p states m_l = −1, 0, +1 lie at −k, 0 and +k from the unshifted level.

### In the scene

The same calculator body at rest, one second. The evidence row sets the derived bohr magneton beside NIST's value.

### Look

At t = 1.000 s, the derived bohr magneton lies 0.013 standard uncertainties from NIST's printed value, a separation of 3.8 × 10⁻³⁵ J/T against a standard uncertainty of 2.9 × 10⁻³³ J/T.

At t = 1.000 s, the m_l = +1 state of 2p is raised by 9.274010 × 10⁻²⁴ J, which is 0.46686448 cm⁻¹, and the m_l = −1 state is lowered by the same amount.

At t = 1.000 s, the m_l = 0 state keeps its place; it is the one level of the three that the field does not move.

### What it shows

The field breaks the 2l + 1 degeneracy that 14b's levels have, and the splitting is mu_B B per unit of m_l. The bohr magneton of the record is NIST's value, to 0.013 of its standard uncertainty.

The model errors carried beside the shift are two. The nucleus moves too, and its motion multiplies the shift by g_L = 1 − m_e / m_p = 0.99945538, so each unit of m_l carries 2.5426 × 10⁻⁴ cm⁻¹ less at one tesla (0.054 per cent); this is A14b.16's first omitted term. The spin's anomalous part is the other: at one tesla the weak-field anomaly of the largest H-alpha component is 0.37436 cm⁻¹, which is outside the weak-field range there (ZEEMAN_FIELD_SWEEP shows where that range ends). Neither is in the 0.46686 cm⁻¹ quoted above.

### Try

[H-alpha in one tesla: the normal triplet](preset:ZEEMAN_HALPHA_TRIPLET); [the field sweep from 0 to 5 T](preset:ZEEMAN_FIELD_SWEEP); [the H-alpha components at zero field](preset:HALPHA_ALLOWED_COMPONENTS).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1", SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

- Mohr, Newell, Taylor and Tiesinga, CODATA 2022, Rev. Mod. Phys. 97, 025002 (2025): the record of `records.py` (e, h and m_e), and NIST's page for mu_B, 9.274 010 0657(29) × 10⁻²⁴ J/T, read 2026-10-20 (`simulation/datasets/bohr_magneton.py`).
- Fan, Myers, Sukra and Gabrielse (2023), for a_e in the anomalous part (`records.py`).
- Zeeman's observations of 1896 to 1897, and Lorentz's account of them: to read.
