# The CKM matrix's first row against unity

### The question

Does the first row of the quark-mixing matrix sum to one? In the three-generation Standard Model the matrix is unitary, so the squares of the three elements that couple an up quark to the down, strange and bottom quarks add up to one. The Particle Data Group measures the three elements, and their sum is the test.

### The calculator's answer

The matrix is built in the standard parametrisation, with three angles and one phase, as an operator of complex discs (`physics/fields/standard_model/ckm.py`). The product V†V is formed with the operator algebra, and each entry of the product holds the identity to within the radius of its disc, about 9 × 10⁻¹⁵. So unitarity holds as an operator identity, to that bound.

The first row's elements are read from the PDG 2024 review of the CKM matrix: |V_ud| = 0.97367 ± 0.00032 (eq. 12.7), |V_us| = 0.22431 ± 0.00085 (eq. 12.8) and |V_ub| = (3.82 ± 0.20) × 10⁻³ (eq. 12.12). Their squares sum to 0.998363. The σ of the sum, propagated linearly from the three elements, is 0.00073. The sum falls short of one by 0.001637, which is 2.2 σ.

### In the scene

The scene holds one body, at rest, with no acceleration, so that the sandbox has something to show. The sum is a closed form, and the body's motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("CKM first row, tree level: no motion", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The sum of the elements' squares lies 2.2 σ below unity. The review sums the same independently measured elements to 0.9984 ± 0.0007 (section 12.4) and reports the same deficit as a 2.3 σ tension with unitarity, so the calculator's figure agrees with the review's within the rounding of the σ. The deficit is the one that the elements alone show; it makes no claim about a fourth generation.

The σ above treats the three elements as independent. The review's table does not give their correlations, so the propagated σ is a labelled estimate and not a full covariance. The largest contribution is |V_ud|, whose σ alone moves the sum by 2 × 0.97367 × 0.00032 = 0.00062.

### Try

Move |V_ud| by its uncertainty of 0.00032: the sum moves by 0.00062, about 0.85 σ of the sum. Move |V_ub| by its uncertainty of 0.00020: the sum moves by 0.00001, which is negligible. The element that decides the deficit is the one with the largest σ in the product of its value and its uncertainty.

### Build it yourself

`first_row_sum()` and `first_row_sigma()` in `physics/fields/standard_model/ckm.py` give the sum and its σ; `first_row_deficit_in_sigma()` gives the deficit in σ; `ckm_operator(s12, s23, s13, delta)` builds the matrix as an operator, and `unitarity_bound(v)` returns the proven radius of V†V.

### Sources

- S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), Quark-Mixing (CKM) Matrix review, revised April 2024 by A. Ceccucci, Z. Ligeti and Y. Sakai: eqs. 12.7, 12.8 and 12.12; section 12.4 (the first row from the independently measured elements, 0.9984 ± 0.0007). The review is at https://pdg.lbl.gov/2024/reviews/rpp2024-rev-ckm-matrix.pdf.
- The records are in `simulation/datasets/ckm.py`; the tier's account is in `docs/notes/tier_notes/tier17d.md`.
