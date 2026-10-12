# Tier 17d: the standard model as calculators

## The trigger: how many kinds of light neutrino are there?

A Z boson at rest has the rest energy m_Z c² = 91.1876 GeV (Tier 13b: E₀ = m c², A13.6). It
decays into every fermion pair whose rest energy lies below m_Z/2, and each open channel takes a
share of its width. Tier 12's counting applies to the channels: the invisible width is the width of
one neutrino kind times the number of kinds, so the number of kinds is the invisible width divided
by the width of one. The measured invisible width is Γ_inv = 499.0 ± 1.5 MeV (ALEPH, DELPHI, L3,
OPAL and SLD combined, Table 7.1 of the LEP paper). The one-kind width at tree level is

    Γ_νν = G_F m_Z³ / (12 √2 π) = 165.88 MeV,

so N_ν = Γ_inv / Γ_νν = 3.008 ± 0.009. The σ is the invisible width's own 1.5 MeV over Γ_νν. It
sits 0.9σ from three, and 111σ from two and 110σ from four. The LEP paper's own determination,
N_ν = 2.9840 ± 0.0082 (its eq. 7.8), uses the ratio R_inv = Γ_inv/Γ_ℓℓ, whose error is smaller,
and the Standard Model's Γ_νν/Γ_ℓℓ, which includes the loops. The two numbers differ by 0.8%, the
size of the radiative corrections to Γ_νν that this tier leaves out.

## The electroweak couplings from T3 and Q

The Z couples to a fermion through the neutral current. With the weak isospin T3 and the charge Q
in units of e, its vector and axial couplings at tree level are

    g_V = T3 − 2 Q sin²θ_W,    g_A = T3.

Table 17d (`engine/tier17d_standard_model/fermions.py`) lists each species with these quantum
numbers. A neutrino has T3 = +1/2 and Q = 0, so g_V = g_A = 1/2. A charged lepton has T3 = −1/2 and
Q = −1, so g_A = −1/2 and g_V = −1/2 + 2 sin²θ_W, which is −0.0376 at sin²θ_W = 0.23122. A quark has
N_c = 3 colours. The up-type quarks (u, c, t) have T3 = +1/2, Q = +2/3, and the down-type (d, s, b)
have T3 = −1/2, Q = −1/3.

The input sin²θ_W = 0.23122 is the MS-bar value at m_Z (PDG 2026, its table of weak mixing angles).
The effective angle of the same table, 0.23154, carries the loops, and the tree level does not use
it. A change of 0.00006 in sin²θ_W moves Γ_Z by 0.16 MeV.

## The partial widths, derived from Fermi's constant

Take the Z vertex of the neutral current, −i (g/cos θ_W) γ^μ (g_V − g_A γ⁵)/2 per fermion, with
g_Z = g/cos θ_W. The steps are the standard ones:

1. Square the amplitude for Z → f f̄, sum over the final spins, average over the Z's three
   polarisations. The vector and axial parts give, for a massless pair, a trace proportional to
   g_V² + g_A².
2. Take the two-body phase space of massless particles, which is 1/(8π), and divide the rate by
   the Z's rest energy, Γ = (1/2m_Z) ∫ |M|² dΦ₂.
3. Multiply by the colours N_c and collect: Γ_ff = N_c g_Z² m_Z (g_V² + g_A²)/(48π).
4. Replace the coupling by Fermi's constant. The W's four-fermion limit gives G_F/√2 = g²/(8 m_W²),
   and at tree level m_W = m_Z cos θ_W, so g_Z² = 4√2 G_F m_Z². Substituting gives
   Γ_ff = N_c G_F m_Z³ (g_V² + g_A²)/(6√2 π).

Step 3 is the standard result; the algebra of steps 1 and 2 is in any textbook on the electroweak
theory, and it was not re-derived here. The check is the neutrino: at g_V = g_A = 1/2 and N_c = 1,
step 4 gives G_F m_Z³/(12√2π), the same as the formula the trigger uses.

A massive final fermion of rest energy m changes the width by the phase-space and helicity factor
with x = m²/m_Z²:

    Γ_ff = N_c G_F m_Z³ √(1 − 4x) [(1 + 2x) g_V² + (1 − 4x) g_A²] / (6√2 π).

The b quark (m_b = 4.183 GeV, MS-bar at its own scale, PDG 2024) has x = 0.00210 and a factor 0.9915,
so Γ_bb falls by 3.26 MeV. The c quark and the τ lepton fall by 0.29 and 0.19 MeV. The running
mass of the b quark at m_Z is smaller, about 2.9 GeV, which would change the factor by a few tenths
of a percent of its 3.3 MeV. That running was not sourced in this sprint, and the MS-bar value is
used with the choice stated.

## The total width, and the gap to the measurement

The total sums every species whose rest energy lies below m_Z/2 = 45.6 GeV: three charged leptons,
three neutrino kinds, and five quarks (u, d, s, c, b), the quarks with the QCD factor (1 + α_s/π).
The top quark, at 172.57 GeV, is out. The QCD factor takes α_s(m_Z) = 0.1177 ± 0.0009 (PDG 2026,
eq. 10.41), a first-order correction.

| Quantity | Tree level (A17d.1) | Measured |
| --- | --- | --- |
| Γ_ℓℓ, one charged lepton | 83.41 MeV | 83.985 ± 0.086 MeV (LEP, Table 7.2 lepton-universal row) |
| Γ_νν, one neutrino kind | 165.88 MeV | 167.2 MeV (the LEP SM Γ_inv, 501.7 MeV, divided by 3) |
| Γ_Z, total | 2481.3 MeV | 2495.2 ± 2.3 MeV (LEP abstract) |

The tree total falls short of the measurement by 13.9 MeV, 0.56%, a gap of 6.0σ on the Γ_Z
standard uncertainty alone (2.3 MeV). The input uncertainties add little: α_s at ±0.0009 moves
the total by 0.5 MeV, and sin²θ_W at ±0.00006 by 0.16 MeV. The gap is the radiative corrections the
tree level leaves out. The size is of the order the Z-pole literature expects, a few tenths of a
percent, and the LEP paper states that the electroweak corrections are observed at five standard
deviations. This tier does not compute them; the gap is stated as a residual.

The test `test_the_total_falls_short_of_the_measured_z_width_by_the_radiative_gap` asserts the
short fall is between 0.3% and 0.6%, and the gap between 5σ and 7σ.

## The W mass at tree level

The same Fermi constant fixes the W mass when the W and Z exchanges are compared at tree level,
with α at m_Z in place of the on-shell α:

    m_W² (1 − m_W²/m_Z²) = π α / (√2 G_F).

The larger root, m_W² = (m_Z²/2)(1 + √(1 − 4A/m_Z²)) with A = πα/(√2 G_F), is the physical one
(`engine/tier17d_standard_model/wmass.py`). With α(m_Z) = 1/127.930 (PDG 2025, MS-bar) it gives
m_W = 79.829 GeV. With α(0) = 1/137.035999 (CODATA 2018) it gives 80.939 GeV, the familiar tree value
of the textbooks, which is a check of the formula.

The measured world average without the CDF value is 80.3625 ± 0.0077 GeV (PDG 2026, eq. 10.33). The
tree residual with α(m_Z) is −0.534 GeV, which is the loop correction Δr, a labelled residual of
69σ. The CDF measurement of 2022, 80.4335 ± 0.0094 GeV (Science 376, 170 (2022),
doi:10.1126/science.abk1781), sits 5.8σ above the world average in quadrature, and the PDG review
notes that adding it to the average lowers the p-value of the combination to 0.0006.

## What the tree level leaves out

- The electroweak radiative corrections: the Δr of the W mass, about −0.5 GeV here, and the
  corrections to the Z's couplings, which the total width's 0.56% gap measures.
- The second order of QCD in the quark factor.
- The running of α from m_Z to the value a loop calculation would use; the tree uses α(m_Z) as
  an input, which moves m_W by 1.1 GeV against α(0).
- The mass of the top quark in the loops, the largest of the loop effects, which enters only
  through Δr.

## Literature

- ALEPH, DELPHI, L3, OPAL, SLD Collaborations, LEP Electroweak Working Group, SLD Electroweak and
  Heavy Flavour Groups, *Precision electroweak measurements on the Z resonance*, Phys. Rept. 427,
  257 (2006), arXiv:hep-ex/0509008: the abstract (Γ_Z, N_ν), Table 7.1 (Γ_inv, the SM Γ_inv of
  501.7 MeV), eqs. (7.6) and (7.8). The journal reference is not in the arXiv text; it is from the
  brief and is marked unverified there.
- Particle Data Group, *Review of Particle Physics* (rev. May 2026), Electroweak model and
  constraints on new physics: eq. (10.24) for G_F, eq. (10.28) for m_Z, eq. (10.33) for m_W,
  eq. (10.41) for α_s(m_Z), and its table of weak mixing angles.
- Particle Data Group, *Review of Particle Physics* (2025), Electroweak model: α̂(5)(M_Z)⁻¹ =
  127.930 ± 0.008, in the text on the running α.
- Particle Data Group, summary tables 2024 (rpp2024-sum-leptons, rpp2024-sum-quarks): the lepton
  and quark rest energies.
- CDF Collaboration, *High-precision measurement of the W boson mass with the CDF II detector*,
  Science 376, 170 (2022), doi:10.1126/science.abk1781 (Crossref checked).
- The derivation of section 2 follows the standard electroweak textbooks, Peskin and Schroeder,
  *An Introduction to Quantum Field Theory* (1995), ch. 21; the section was not opened in this
  sprint, and the steps are written out here.

The project's Literature Map (the specification) has no entry for Tier 17, so no course lecture is
cited. The sources above are those read in the text or checked through their own records.
