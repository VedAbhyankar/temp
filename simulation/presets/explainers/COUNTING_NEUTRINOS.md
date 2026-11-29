# Counting neutrinos through the Z's width

### The question

How many kinds of light neutrino are there? A Z boson at rest decays into every fermion pair whose rest energy lies below m_Z/2 = 45.6 GeV. Each kind of neutrino adds a channel of the same width, and the detectors see none of it. LEP measured the Z's invisible width, Γ_inv = 499.0 ± 1.5 MeV (Table 7.1 of its combined paper, Physics Reports 427, 257 (2006)). Divide it by the width of one kind and the count follows.

### The calculator's answer

At tree level one kind of neutrino has the width Γ_νν = G_F m_Z³ / (12√2 π), with G_F = 1.1663785 × 10⁻⁵ GeV⁻² and m_Z = 91.1876 GeV. That is 165.883 MeV. With N_ν kinds the invisible width is N_ν Γ_νν: 331.765 MeV for two kinds, 497.648 MeV for three and 663.530 MeV for four.

The Z's total width follows from the same count. The charged leptons and the quarks do not change with the number of neutrinos, so the total is the three-kind sum of 2480.635 MeV with (N_ν − 3) Γ_νν added: 2314.753 MeV for two kinds, 2480.635 MeV for three and 2646.518 MeV for four.

The direct quotient, Γ_inv over Γ_νν, is 499.0 ± 1.5 over 165.883, which is 3.008 ± 0.009. The ratio method takes LEP's R_inv = Γ_inv/Γ_ℓℓ = 5.943 ± 0.016 (eq. 7.7 of the paper) over the tree ratio Γ_νν/Γ_ℓℓ = 1.989143, which is (1/2)/(g_V² + g_A²) at sin²θ_eff = 0.23153 ± 0.00016. The ratio is 2.9877, and its σ is 0.00805 in quadrature from R_inv's 0.016 over the ratio and the angle's shift of 0.00028, rounded to 0.0080. So N_ν = 2.9877 ± 0.0080.

### In the scene

The scene holds one body, the Z boson at rest, with no acceleration, so that the sandbox has something to show. The widths are closed forms, and the body's motion plays no part in them, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("Z boson at rest, 91.1876 GeV", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The three-kind invisible width, 497.648 MeV, lies 1.35 MeV below LEP's 499.0 MeV, which is 0.90σ before its model error; carried as that error, the Standard Model's correction, 4.05 MeV (LEP's SM 501.7 MeV less the tree's), keeps it in agreement. The two-kind width lies 111 σ below it and the four-kind width 110 σ above. A single neutrino kind is 165.9 MeV, a third of the invisible width, so the count is a division and not a fit: each kind is a step of about 166 MeV in a measurement good to 1.5 MeV.

The ratio method gives 2.9877 with σ 0.0080. That is 1.5σ below three, 123σ from two and 126σ from four, and inside the 3σ band that counts as agreement. LEP's own N_ν = 2.9840 ± 0.0082 (eq. 7.8) is 2.0σ below three.

The ratio is the better count. The loops multiply every partial width by one common factor, so the ratio cancels it, while the direct quotient keeps it: the same Γ_inv over the Standard Model's Γ_νν of 167.2 MeV (501.7 MeV over three, LEP's Table 7.1) gives 2.984, and over the tree value 3.008.

### Try

Change the count in the code above by adding a fourth kind. The Z's total width becomes 2646.518 MeV, and its line is wider by one kind's 165.9 MeV. The total with two kinds is 2314.753 MeV. The counterfactual count changes the total but not the channels that the Standard Model fixes: the charged leptons and the quarks stay at their values in the Z width budget.

### Build it yourself

The widths are in `physics/fields/standard_model/widths.py`: `neutrino_width(z, G_F)` gives one kind, `total_width_for_kinds(z, G_F, sin²θ_eff, α_s, kinds)` gives the total with any count, and `neutrino_lepton_ratio(sin²θ_eff)` gives the tree ratio that the count divides into R_inv.

### Sources

- ALEPH, DELPHI, L3, OPAL, SLD, LEP Electroweak Working Group, SLD Electroweak and Heavy Flavour Groups, *Precision electroweak measurements on the Z resonance*, Physics Reports 427, 257 (2006), arXiv:hep-ex/0509008: Table 7.1 (Γ_inv, Γ_ℓℓ, the Standard Model's 501.7 MeV), eqs. (7.7), (7.8) and (7.11).
- Particle Data Group, Review of Particle Physics (rev. May 2026), the Electroweak model, for the couplings and G_F.
- The records and their uncertainties are in `simulation/datasets/electroweak.py`; the tier's account is in `docs/notes/tier_notes/tier17d.md`.
