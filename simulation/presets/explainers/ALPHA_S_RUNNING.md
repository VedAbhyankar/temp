# The strong coupling run from m_Z down to m_τ

### The question

How does the strong coupling α_s change between the Z mass and the τ mass, and how much of that change does a one-loop calculation carry? The coupling falls as the scale rises, and it grows as the scale falls. Below a few GeV the perturbation series is no longer small, so the one-loop running needs its model error beside it.

### The calculator's answer

The renormalisation-group equation has the one-loop coefficient β0 = 11 − (2/3) n_f, where n_f is the number of quark flavours active at the scale. The quark thresholds are the MS-bar masses m_c(m_c) = 1.2730 GeV and m_b(m_b) = 4.183 GeV, and the top quark's direct mass 172.57 GeV. So n_f is 3 below m_c, 4 between m_c and m_b, 5 between m_b and m_t, and 6 above m_t. The coupling is continuous at each threshold (`physics/fields/standard_model/running.py`).

The input is α_s(m_Z²) = 0.1180 ± 0.0009, from the PDG 2024 QCD review, section 9.4.8. The model error of the one-loop value is the two-loop value minus the one-loop value at the same scale. The two-loop solution is integrated with the coefficient β1 = 102 − (38/3) n_f. The first omitted term of the expansion is the two-loop term, so its size is the model error.

| Scale Q (GeV) | n_f | One loop | σ | Two loops | Model error |
| --- | --- | --- | --- | --- | --- |
| 91.1876 (m_Z) | 5 | 0.11800 | 0.00090 | 0.11800 | 0.00000 |
| 40 | 5 | 0.13389 | 0.00116 | 0.13480 | 0.00092 |
| 10 | 5 | 0.17308 | 0.00194 | 0.17787 | 0.00479 |
| 4.183 (m_b) | 5 | 0.21213 | 0.00291 | 0.22353 | 0.01140 |
| 1.77693 (m_τ) | 4 | 0.27944 | 0.00505 | 0.31332 | 0.03388 |
| 1 | 3 | 0.35836 | 0.00830 | 0.44447 | 0.08611 |

At the τ mass the one-loop value is 0.2794 ± 0.0050, and its model error is 0.034, so the two-loop value, 0.313, lies 12% above it. At 10 GeV the one-loop value is 0.1731 ± 0.0019 with model error 0.005, which is 2.8%.

### In the scene

The scene holds one body, at rest, with no acceleration, so that the sandbox has something to show. The running is a closed form at each segment, and the body's motion plays no part in it, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("strong coupling at m_Z, run down to m_τ: no motion", decimal("0", METRE),
                 decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The coupling is 0.118 at the Z and 0.279 at the τ, so it more than doubles over the decade and a half between them. The two-loop model error grows as the scale falls, from 0.0000 at m_Z to 0.034 at m_τ and 0.086 at 1 GeV. Below about 2 GeV the one-loop value is not reliable to better than its model error, and the calculator carries that error beside every value and does not refuse them.

Two terms are left out and not computed. The O(α_s) matching at each threshold, which joins the coupling across a flavour change, is the first omitted correction at a threshold; the coupling is taken continuous there. The α_s(m_τ) that the PDG determines from τ decays is to read, and no measured value is compared with the running here.

### Try

Move α_s(m_Z) by its σ of 0.0009: the one-loop value at m_τ moves by 0.005, the σ shown in the table. Move the charm mass by its σ of 0.0046 GeV: the thresholds change the flavour count only if the scale lies within that band, so the value at m_τ does not move.

### Build it yourself

`alpha_s(q_gev, order=1)` in `physics/fields/standard_model/running.py` gives the one-loop value with its σ and the two-loop model error; `alpha_one_loop` and `alpha_two_loop` give each order alone; `n_f(q_gev)` gives the flavour count at a scale.

### Sources

- S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), QCD review, revised August 2023 by J. Huston, K. Rabbertz and G. Zanderighi: eq. 9.3 (the β-function coefficients) and section 9.4.8 (α_s(m_Z²) = 0.1180 ± 0.0009). The review is at https://pdg.lbl.gov/2024/reviews/rpp2024-rev-qcd.pdf.
- The quark masses are from the PDG 2024 quark summary table, in `simulation/datasets/octet.py` and `physics/fields/standard_model/running.py`; the tier's account is in `docs/notes/tier_notes/tier17d.md`.
