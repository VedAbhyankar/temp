# Tier 17d: the standard model as calculators

## The trigger: how many kinds of light neutrino are there?

A Z boson at rest has the rest energy m_Z c² = 91.1876 GeV (Tier 13b: E₀ = m c², A13.6). It
decays into every fermion pair whose rest energy lies below m_Z/2, and each open channel takes a
share of its width. Tier 12's counting applies to the channels: the invisible width is the width of
one neutrino kind times the number of kinds, so the number of kinds is the invisible width divided
by the width of one. The measured invisible width is Γ_inv = 499.0 ± 1.5 MeV (ALEPH, DELPHI, L3,
OPAL and SLD combined, Table 7.1 of the LEP paper). The one-kind width at tree level is

    Γ_νν = G_F m_Z³ / (12 √2 π) = 165.88 MeV,

so the direct quotient is Γ_inv / Γ_νν = 3.008 ± 0.009. The σ is the invisible width's own 1.5 MeV
over Γ_νν; Γ_νν's own uncertainty, from G_F (5 parts in 10⁷) and three times m_Z's (7 parts in
10⁵), is 0.01 MeV and adds nothing. The quotient is biased: the loops multiply every partial width
by a common factor ρ, and the Standard Model's Γ_νν, 501.7/3 = 167.2 MeV (the text under Table 7.1
of the LEP paper), is 0.8% above the tree value. Divided by it, the same Γ_inv gives 2.984.

The honest count is LEP's own: the ratio R_inv = Γ_inv/Γ_ℓℓ = 5.943 ± 0.016 (eq. 7.7), measured
more precisely than Γ_inv, over Γ_νν/Γ_ℓℓ, in which the common factor cancels. At tree level the
ratio depends on the angle alone, (1/2)/(g_V² + g_A²) = 1.98915 at sin²θ_eff = 0.23153
(`neutrino_lepton_ratio`), against the Standard Model's 1.99125 ± 0.00083 of the LEP paper. Then

    N_ν = R_inv / (Γ_νν/Γ_ℓℓ) = 5.943 / 1.98915 = 2.9877 ± 0.0080 (0.00805 before rounding),

the σ from R_inv's 0.016, with the angle's ±0.00016 adding 0.0003 in quadrature. It sits 1.5σ below
three, 122σ from two and 125σ from four. LEP's N_ν = 2.9840 ± 0.0082 (eq. 7.8) differs from it by
0.0037, the 0.1% by which the loops still move the ratio. A later reanalysis of the LEP luminosity
(PDG 2026, Electroweak model, section 10.4.7, its ref. [215]) raises Γ_Z to 2495.5 ± 2.3 MeV and
gives N_ν = 2.9963 ± 0.0074.

## The electroweak couplings from T3 and Q

The Z couples to a fermion through the neutral current. With the weak isospin T3 and the charge Q
in units of e, its vector and axial couplings at tree level are

    g_V = T3 − 2 Q sin²θ_W,    g_A = T3.

Table 17d (`engine/tier17d_standard_model/fermions.py`) lists each species with these quantum
numbers. A neutrino has T3 = +1/2 and Q = 0, so g_V = g_A = 1/2. A charged lepton has T3 = −1/2 and
Q = −1, so g_A = −1/2 and g_V = −1/2 + 2 sin²θ_W, which is −0.0369 at sin²θ_W = 0.23153. A quark has
N_c = 3 colours. The up-type quarks (u, c, t) have T3 = +1/2, Q = +2/3, and the down-type (d, s, b)
have T3 = −1/2, Q = −1/3.

The angle has one value at tree level and several once the loops enter, one per scheme. PDG 2026
(Table 10.2) lists the on-shell 1 − m_W²/m_Z² = 0.22342, the MS-bar 0.23122 at m_Z and the
effective leptonic 0.23154. The effective angle is defined by the couplings at the Z pole,
g_V/g_A = 1 − 4|Q| sin²θ_eff, the form the widths take, and the loops left over sit in a common
factor ρ that cancels in ratios of widths. The input is therefore the effective angle as LEP and
SLD measured it from the asymmetries, sin²θ_eff = 0.23153 ± 0.00016 (arXiv:hep-ex/0509008,
eq. 7.11). The choice moves the total: Γ_Z at tree level is 2480.5 MeV with it, 2481.3 MeV with the
MS-bar angle, and 2502.4 MeV with the on-shell one, whose 0.0081 lower value carries the top quark's
Δρ into the couplings. A change of 0.00016 in sin²θ_eff moves Γ_Z by 0.4 MeV.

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

The b quark (m_b(m_b) = 4.183 ± 0.004 GeV, MS-bar at its own scale, PDG 2026, eq. 10.38) has
x = 0.00210 and a factor 0.9915, so Γ_bb falls by 3.26 MeV. The c quark and the τ lepton fall by
0.29 and 0.19 MeV. The conventional input is the mass run to m_Z, which no source opened here
prints; an unsourced estimate of 2.7 to 3.0 GeV halves the fall, raising Γ_bb and
Γ_Z by 1.6 to 1.9 MeV. The mass at its own scale is kept, with this size of the difference stated.

## The total width, and the gap to the measurement

The total sums every species whose rest energy lies below m_Z/2 = 45.6 GeV: three charged leptons,
three neutrino kinds, and five quarks (u, d, s, c, b), the quarks with the QCD factor (1 + α_s/π).
The top quark, at 172.57 GeV, is out. The QCD factor takes α_s(m_Z) = 0.1177 ± 0.0009 (PDG 2026,
eq. 10.41), a first-order correction.

| Quantity | Tree level (A17d.1) | Measured |
| --- | --- | --- |
| Γ_ℓℓ, one charged lepton | 83.39 MeV | 83.985 ± 0.086 MeV (LEP, Table 7.1, lepton universality) |
| Γ_νν, one neutrino kind | 165.88 MeV | not measured; the SM value is 167.2 MeV (LEP's SM Γ_inv, 501.7 MeV, over 3) |
| Γ_Z, total | 2480.5 MeV | 2495.2 ± 2.3 MeV (LEP abstract) |

The tree total falls short of the measurement by 14.7 MeV, 0.59%, a gap of 6.4σ on the Γ_Z
standard uncertainty alone (2.3 MeV). The input uncertainties add little: α_s at ±0.0009 moves
the total by 0.5 MeV, and sin²θ_eff at ±0.00016 by 0.4 MeV; the b quark's mass run to m_Z would
close 1.6 to 1.9 MeV of it. The gap is the radiative corrections the tree level leaves out. The
full Standard Model gives Γ_Z = 2494.56 ± 0.73 MeV (PDG 2026, Table 10.4), 14.1 MeV above the tree
value and within 0.3σ of the measurement. This tier does not compute the corrections; the gap is
stated as a residual.

The test `test_the_total_falls_short_of_the_measured_z_width_by_the_radiative_gap` asserts the
short fall is between 0.5% and 0.65%, and the gap between 5σ and 7σ.

## The W mass at tree level

The same Fermi constant fixes the W mass when the W and Z exchanges are compared at tree level,
with α at m_Z in place of the on-shell α:

    m_W² (1 − m_W²/m_Z²) = π α / (√2 G_F).

The larger root, m_W² = (m_Z²/2)(1 + √(1 − 4A/m_Z²)) with A = πα/(√2 G_F), is the physical one
(`engine/tier17d_standard_model/wmass.py`). With α(m_Z) = 1/127.930 (PDG 2024, MS-bar) it gives
m_W = 79.829 GeV. With α(0) = 1/137.035999177 (CODATA 2022) it gives 80.939 GeV, the familiar tree value
of the textbooks, which is a check of the formula.

The measured world average without the CDF value is 80.3625 ± 0.0077 GeV (PDG 2026, eq. 10.33). The
tree residual with α(m_Z) is −0.534 GeV, a labelled residual of 69σ. The loops enter the relation
as m_W²(1 − m_W²/m_Z²) = A₀²/(1 − Δr), with A₀ = (πα(0)/√2 G_F)^½ = 37.28038 GeV (PDG 2026,
eq. 10.42b). The measured m_W gives Δr = 0.0364, 3.6%. PDG 2026 (eq. 10.18 and its text) splits it
into the running of α, Δα ≈ +6%, and the top quark's −(c_W²/s_W²)Δρ ≈ −3%, with a small remainder.
Taking α at m_Z absorbs the running; the residual of −0.534 GeV is the rest, mostly Δρ. The CDF measurement of 2022, 80.4335 ± 0.0094 GeV (Science 376, 170 (2022),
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

## The presets

[Counting neutrinos](preset:COUNTING_NEUTRINOS) runs the Z at rest with two, three and four kinds of light neutrino. The reader sees the Z's total width step by one neutrino's 165.9 MeV, to 2314.6, 2480.5 and 2646.4 MeV, and the invisible width, 331.8, 497.6 and 663.5 MeV, beside LEP's 499.0 ± 1.5 MeV: the three-kind value lies 0.9σ from it, and the two- and four-kind values lie more than 100σ away. The ratio method's N_ν = 2.9877 ± 0.0080 is the count the argument rests on, because the loops cancel in the ratio. Its numbers are in its explainer.

[The Z's width, channel by channel](preset:Z_WIDTH_BUDGET) lists the eleven open channels at tree level, which sum to 2480.5 MeV: the quarks carry 69.9% of it, the neutrinos 20.1% and the charged leptons 10.1%. It sets the total beside LEP's 2495.2 ± 2.3 MeV and shows the 14.7 MeV gap, 6.4σ, that the radiative corrections account for: the full Standard Model's 2494.56 ± 0.73 MeV lies 0.3σ from the measurement. The charged lepton's own gap, 0.71%, is larger than the total's, 0.59%, so the corrections are not one common factor for every channel. Its numbers are in its explainer.

[The W mass at tree level](preset:W_MASS_AT_TREE_LEVEL) computes m_W = 79.83 GeV from G_F, α(m_Z) and m_Z, and 80.94 GeV with α at zero. The reader sees the two tree values lie about 0.55 GeV from the world average, 80.3625 ± 0.0077 GeV, on opposite sides, with CDF's 80.4335 ± 0.0094 GeV beside them: the tree value with α(m_Z) is 69σ below the world average and 64σ below CDF. The measured mass implies a loop correction Δr = 0.0364 from the world average and 0.0321 from CDF, so the tree relation has the right form and not yet the right size. Its numbers are in its explainer.

## Literature

- ALEPH, DELPHI, L3, OPAL, SLD Collaborations, LEP Electroweak Working Group, SLD Electroweak and
  Heavy Flavour Groups, *Precision electroweak measurements on the Z resonance*, Phys. Rept. 427,
  257 (2006), arXiv:hep-ex/0509008: the abstract (Γ_Z, N_ν), Table 7.1 (Γ_inv, Γ_ℓℓ, the SM Γ_inv
  of 501.7 MeV), eqs. (7.6) to (7.8) and (7.11). The journal reference is not in the arXiv text; it is from the
  brief and is marked unverified there.
- Particle Data Group, *Review of Particle Physics* (rev. May 2026), Electroweak model and
  constraints on new physics, https://pdg.lbl.gov/2026/reviews/rpp2026-rev-standard-model.pdf:
  eq. (10.24) for G_F, eq. (10.28) for m_Z, eq. (10.33) for m_W, eq. (10.38) for m_b, eq. (10.41)
  for α_s(m_Z), eqs. (10.18) and (10.42b) for Δr, Table 10.2 (the angles), Table 10.4 (the SM widths).
- Particle Data Group, *Review of Particle Physics* (2024), Electroweak model, section 10.2:
  α̂(5)(M_Z)⁻¹ = 127.930 ± 0.008, https://pdg.lbl.gov/2024/reviews/rpp2024-rev-standard-model.pdf.
- Particle Data Group, summary tables 2024 (rpp2024-sum-leptons, rpp2024-sum-quarks): the lepton
  and quark rest energies.
- CDF Collaboration, *High-precision measurement of the W boson mass with the CDF II detector*,
  Science 376, 170 (2022), doi:10.1126/science.abk1781 (Crossref checked).
- The derivation of section 2 follows the standard electroweak textbooks, Peskin and Schroeder,
  *An Introduction to Quantum Field Theory* (1995), ch. 21; the section was not opened in this
  sprint, and the steps are written out here.

The project's Literature Map (the specification) has no entry for Tier 17, so no course lecture is
cited. The sources above are those read in the text or checked through their own records.

## Neutrino oscillations in vacuum, two flavours (17d.2)

Trigger, in 17d's vocabulary: the standard model's three neutrinos are massless (`fermions.py`, NEUTRINO_MASS = 0), so a
flavour superposition has the same flavour content at every distance and the vacuum probability of a change is zero.
The Daya Bay far hall sees the electron antineutrino flux fall: R = 0.940 ± 0.011 (stat) ± 0.004 (syst) (Daya Bay
collaboration, Phys. Rev. Lett. 108, 171803 (2012), arXiv:1203.1669, abstract read), a disappearance of 0.060 ± 0.012,
5.1σ from the massless prediction of zero (`tests/test_tier17d_oscillation.py`).

Derivation (`engine/tier17d_standard_model/oscillation.py`, docstring). Mass states ν_1, ν_2, flavour states
|ν_a⟩ = cos θ |ν_1⟩ + sin θ |ν_2⟩, |ν_b⟩ = −sin θ |ν_1⟩ + cos θ |ν_2⟩. Plane waves of one momentum p have energies
E_i ≈ pc + m_i²c⁴/(2pc) (A17d.8). The amplitude after L = ct is A(a → b) = Σ_i U_ai* U_bi exp(−iE_i L/ħc), so the mass-dependent
phase difference is Δφ = Δm² c⁴ L/(2ħcE), and |A|² = sin²2θ sin²(Δφ/2):

    P(a → b) = sin²2θ sin²Δ,    Δ = Δm² c⁴ L/(4ħcE) = K Δm² [eV²] L [km] / E [GeV].

The constant K = 10⁻⁶/(4ħc[eV·m]) comes from ħc = hc/(2πe) in eV·m, from the exact SI values (h, c and e are exact): ħc =
1.97326980 × 10⁻⁷ eV·m, K = 1.266933. The literature's 1.267 is this value rounded to four figures; the code does not write it in.
The test checks the closed form against the direct superposition of the two mass states in complex arithmetic: the two agree
to 10⁻¹².

The Daya Bay figure. sin²2θ₁₃ = 0.092 ± 0.016 (stat) ± 0.005 (syst), a rate-only fit in a three-neutrino framework (the abstract,
read). The two uncertainties combine in quadrature, σ = 0.016763; the range is three σ either side, [0.0417, 0.1423].

The far hall, at the point (L, E) = (1.65 ± 0.05 km, 4 ± 1 MeV). The baseline and the energy are illustrative values (the brief's "about"),
and their widths are labelled estimates, to read against the paper. The Δm²₃₁ is not read here: the PDG review's text did not come through
(the fetched PDF was compressed bytes), so no value is recorded. At the illustrative atmospheric splitting Δm² = 2.5 × 10⁻³ eV²
(to read), Δ = 1.30652, the disappearance at the point is 0.0857 and the survival P_ee = 0.9143, with the range [0.6994, 0.9905]
from the sin²2θ₁₃ box and the widths of L and E. The range is proven but loose: Δ runs over [1.0135, 1.7948], and Tier 1's
sine of that interval reaches 1.454; with |sin Δ| ≤ 1 the disappearance is at most the upper end of sin²2θ₁₃, 0.1423,
so the survival is at least 0.8577, and over the interval sin²Δ is at least sin²(1.0135) = 0.7207, so the survival is at
most 0.9699 (a reading of the bounds; the code does not yet apply them). Across the band Δm² ∈ [2.0, 3.0] × 10⁻³ eV² the survival at the point runs 0.9312 to 0.9080. The
observed R = 0.940 is a flux average over the reactor spectrum and the baselines, where the figure above is the point value; the gap between 0.914
and 0.940 is that averaging and the solar term, both model errors (A17d.9).

Assumptions registered: A17d.8 (vacuum, two mass states, ultra-relativistic: the (m/E)² terms, 1.6 × 10⁻¹⁶ for m ~ 0.05 eV and
E = 4 MeV), A17d.9 (two flavours at a point: the solar term cos⁴θ₁₃ sin²2θ₁₂ sin²Δ₂₁, of order 10⁻³ at this baseline, an estimate
from Δm²₂₁ = 7.5 × 10⁻⁵ eV² and sin²2θ₁₂ ≈ 0.85, both to read; the spectrum average), A17d.10 (the Daya Bay input, rate-only
in a three-neutrino framework; vacuum, the matter potential being negligible at reactor baselines and large for the Sun).

Named, to read: Super-Kamiokande (Fukuda et al., Phys. Rev. Lett. 81, 1562 (1998), the atmospheric deficit), SNO (Ahmad et al.,
Phys. Rev. Lett. 89, 011301 (2002)), KamLAND (Eguchi et al., Phys. Rev. Lett. 90, 021802 (2003), Δm²₂₁), the PDG 2024 neutrino
mixing review (Δm²₃₁ and the mixing angles). None is recorded as a value here. The three-flavour and matter cases are the sprint's
next steps (17d.2 continues with the solar term and the Mikheyev–Smirnov–Wolfenstein potential).
