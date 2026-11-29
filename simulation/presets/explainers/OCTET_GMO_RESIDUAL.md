# The baryon octet's Gell-Mann–Okubo residual

### The question

Do the masses of the spin one-half baryon octet obey the Gell-Mann–Okubo relation 2(m_N + m_Ξ) = 3m_Λ + m_Σ? The relation follows from the flavour symmetry SU(3) with its first-order breaking by the strange quark's mass. The relation holds only if that breaking is small, and its residual measures how small.

### The calculator's answer

Each multiplet enters as the average of its members, with the σ of the average (`physics/fields/standard_model/octet.py`). The PDG 2024 masses give:

| Multiplet | Mean (MeV) | σ (MeV) |
| --- | --- | --- |
| N (p, n) | 938.919 | 0.000 |
| Ξ (Ξ⁰, Ξ⁻) | 1318.285 | 0.106 |
| Λ | 1115.683 | 0.006 |
| Σ (Σ⁺, Σ⁰, Σ⁻) | 1193.154 | 0.026 |

The half-form residual, (m_N + m_Ξ) − (3m_Λ + m_Σ)/2, is −12.898 MeV with σ 0.107 MeV. Doubled, the full form is −25.795 MeV. The sign says the left side lies below the right.

The model error is the second order of the breaking. With ε = m_s/Λ_χ, where m_s = 93.5 MeV from the PDG quark table and Λ_χ = 1.2 GeV, the labelled chiral scale, ε² = 0.00607. Times the average of the two sides, about 2264 MeV, it gives 13.743 MeV.

### In the scene

The scene holds one body, at rest, with no acceleration, so that the sandbox has something to show. The residual is a closed form of the masses, and the body's motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("baryon octet, the Gell-Mann–Okubo relation: no motion", decimal("0", METRE),
                 decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The residual's magnitude, 12.9 MeV, is 0.94 of its model error. The relation holds at the order of the breaking that its model error describes, so the residual lies inside the error and is not evidence against the relation at this order. The measured σ, 0.11 MeV, is far smaller than the model error, which is why the model error decides the verdict, as the explainer's comparison shows.

The model error is a labelled estimate. Its size depends on the chiral scale Λ_χ: with 1.0 GeV it would be 19 MeV, and with 1.4 GeV it would be 10 MeV. The second-order breaking is the leading omitted term, and its coefficient is not computed here.

### Try

Move the strange quark's mass by its σ of 0.8 MeV: the model error moves by about 0.2 MeV, far less than the residual. Move the chiral scale: the model error changes as its inverse square, so the verdict depends on Λ_χ far more than on any printed σ.

### Build it yourself

`isospin_average(names)` in `physics/fields/standard_model/octet.py` gives each multiplet's mean and σ; `gmo_residual()` gives the residual, its σ and its model error. The masses and the quark masses are the records in `MASSES_MEV`, `M_UD_MEV` and `M_S_MEV`.

### Sources

- S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), baryon and quark summary tables: the printed masses of the N, Λ, Σ and Ξ multiplets, and m_s (MS-bar at 2 GeV). The tables are at https://pdg.lbl.gov/2024/tables/rpp2024-sum-baryons.pdf.
- M. Gell-Mann (1962), and S. Okubo, Prog. Theor. Phys. 27, 949 (1962), for the relation.
- The records are in `simulation/datasets/octet.py`; the tier's account is in `docs/notes/tier_notes/tier17d.md`.
