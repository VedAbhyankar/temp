# The Z's width, channel by channel

### The question

Where does the Z boson's width come from, and how much of the measured width do the channels account for? A Z at rest decays into each fermion pair open at its rest energy. The sum of their widths is the total, Γ_Z. LEP measured it: 2495.2 ± 2.3 MeV (its combined paper, Physics Reports 427, 257 (2006)).

### The calculator's answer

Each channel's width at tree level is Γ_ff = N_c G_F m_Z³ [(1 + 2x) g_V² + (1 − 4x) g_A²] √(1 − 4x) / (6√2 π), with x = m²/m_Z² and the couplings g_V = T3 − 2Q sin²θ_eff, g_A = T3, and sin²θ_eff = 0.23153. A quark takes the factor (1 + α_s/π), with α_s(m_Z) = 0.1180. The top quark, at 172.57 GeV, is out. The channels, in MeV:

| Channel | Γ_ff (MeV) |
| --- | --- |
| electron | 83.394 |
| muon | 83.393 |
| tau | 83.205 |
| electron neutrino | 165.883 |
| muon neutrino | 165.883 |
| tau neutrino | 165.883 |
| up | 295.959 |
| charm | 295.657 |
| down | 381.546 |
| strange | 381.544 |
| bottom | 378.290 |

The charged leptons sum to 249.992 MeV, 10.1% of the total. The neutrinos sum to 497.648 MeV, 20.1%. The up-type quarks sum to 591.616 MeV and the down-type quarks to 1141.379 MeV, 69.9% together. The total is 2480.635 MeV.

Against the measurement the tree total is short by 14.565 MeV, which is 0.587%, and 6.3σ on LEP's 2.3 MeV before its model error. Carried as the tree's model error, the full Standard Model's correction (13.925 MeV, below) brings the tree total to agreement. The charged lepton width, 83.394 MeV, is short of LEP's 83.985 ± 0.086 MeV by 0.591 MeV, which is 0.709% and 6.9σ.

### In the scene

The scene holds one body, the Z boson at rest, with no acceleration, so that the sandbox has something to show. The widths are closed forms, and the body's motion plays no part in them, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("Z boson at rest, 91.1876 GeV", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The budget is dominated by the quarks, 69.9%, and the largest single channels are the down-type quarks, whose widths carry the colour factor three. The neutrinos, at 165.9 MeV each, are a fifth of the total. Each neutrino kind is a channel of its own, which is why the width counts them (the counting preset shows it).

The measured total exceeds the tree sum by 14.565 MeV. The full Standard Model's Γ_Z, 2494.56 ± 0.73 MeV (PDG 2026, Table 10.4), lies 13.925 MeV above the tree value, and 0.27σ from LEP's measurement. The radiative corrections account for the gap, and the tree level does not compute them.

The gap is not one common factor. The charged lepton's relative gap, 0.709%, is larger than the total's, 0.587%, so the corrections differ between channels. Part of the difference is the bottom quark's mass: the calculator takes m_b(m_b) = 4.183 GeV at its own scale, and the conventional input at m_Z would close 1.6 to 1.9 MeV of the total gap (the tier's account gives the estimate and its source gap).

### Try

Move the effective angle by its uncertainty, sin²θ_eff = 0.23153 ± 0.00016: the total moves by 0.4 MeV, far less than the 14.6 MeV gap, so the angle's uncertainty does not close it. Move α_s(m_Z) by its uncertainty of 0.0009: the total moves by 0.5 MeV.

### Build it yourself

`partial_widths(z, G_F, sin²θ_eff, α_s)` in `physics/fields/standard_model/widths.py` gives each open channel with its colour factor and phase space; `total_width_for_kinds(...)` sums them with the neutrinos by count; the species and their T3, Q, N_c and masses are in `physics/fields/standard_model/fermions.py`.

### Sources

- ALEPH, DELPHI, L3, OPAL, SLD and the LEP and SLD Electroweak Working Groups, Physics Reports 427, 257 (2006), arXiv:hep-ex/0509008: the abstract (Γ_Z), Table 7.1 (Γ_ℓℓ) and eq. (7.11) (sin²θ_eff).
- Particle Data Group, Review of Particle Physics (rev. May 2026): Table 10.4 (the Standard Model's Γ_Z), the rest energies of the summary tables, and the PDG 2024 QCD review, section 9.4.8 (α_s(m_Z²) = 0.1180 ± 0.0009).
- The records are in `simulation/datasets/electroweak.py`; the tier's account of the widths and of the gap is in `docs/notes/tier_notes/tier17d.md`.
