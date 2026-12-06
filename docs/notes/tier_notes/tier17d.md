# Tier 17d: the standard model as calculators

## The trigger: how many kinds of light neutrino are there?

A Z boson at rest has the rest energy $m_Z c^2 = 91.1876$ GeV (Tier 13b: $E_0 = mc^2$, A13.6). It decays into every
fermion pair whose rest energy lies below $m_Z/2$. Each open channel takes a share of its width. Tier 12's counting
applies to the channels: the invisible width is the width of one neutrino kind times the number of kinds. So the number
of kinds is the invisible width divided by the width of one.

The measured invisible width is $\Gamma_{\mathrm{inv}} = 499.0 \pm 1.5$ MeV (ALEPH, DELPHI, L3, OPAL and SLD combined,
Table 7.1 of the LEP paper). The one-kind width at tree level is

$$
\Gamma_{\nu\nu} = \frac{G_F m_Z^3}{12\sqrt{2}\,\pi} = 165.88\ \mathrm{MeV},
$$

so the direct quotient is $\Gamma_{\mathrm{inv}}/\Gamma_{\nu\nu} = 3.008 \pm 0.009$. The $\sigma$ is the invisible
width's own 1.5 MeV over $\Gamma_{\nu\nu}$. The uncertainty of $\Gamma_{\nu\nu}$ itself comes from $G_F$ (5 parts in
$10^7$) and three times $m_Z$'s (7 parts in $10^5$), This is 0.01 MeV and adds nothing.

The quotient has a bias. The loops multiply every partial width by a common factor $\rho$. The Standard Model's
$\Gamma_{\nu\nu}$, $501.7/3 = 167.2$ MeV (the text under Table 7.1 of the LEP paper), is 0.8% above the tree value.
Divided by it, the same $\Gamma_{\mathrm{inv}}$ gives 2.984.

The honest count is LEP's own: the ratio $R_{\mathrm{inv}} = \Gamma_{\mathrm{inv}}/\Gamma_{\ell\ell} = 5.943 \pm 0.016$
(eq. 7.7), measured more precisely than $\Gamma_{\mathrm{inv}}$, over $\Gamma_{\nu\nu}/\Gamma_{\ell\ell}$, in which the
common factor cancels. At tree level the ratio depends on the angle alone, $(1/2)/(g_V^2 + g_A^2) = 1.98915$ at
$\sin^2\theta_{\mathrm{eff}} = 0.23153$ (`neutrino_lepton_ratio`), against the Standard Model's $1.99125 \pm 0.00083$ of
the LEP paper. Then

$$
N_\nu = \frac{R_{\mathrm{inv}}}{\Gamma_{\nu\nu}/\Gamma_{\ell\ell}} = \frac{5.943}{1.98915} = 2.9877 \pm 0.0080 \quad (0.00805 \text{ before rounding}),
$$

the $\sigma$ from $R_{\mathrm{inv}}$'s 0.016, with the angle's $\pm 0.00016$ adding 0.0003 in quadrature. It sits
1.5$\sigma$ below three, 122$\sigma$ from two and 125$\sigma$ from four.

LEP's $N_\nu = 2.9840 \pm 0.0082$ (eq. 7.8) differs from it by 0.0037, the 0.1% by which the loops still move the ratio.
A later reanalysis of the LEP luminosity (PDG 2026, Electroweak model, section 10.4.7, its ref. [215]) raises $\Gamma_Z$
to $2495.5 \pm 2.3$ MeV and gives $N_\nu = 2.9963 \pm 0.0074$.

## The electroweak couplings from $T_3$ and $Q$

The Z couples to a fermion through the neutral current. With the weak isospin $T_3$ and the charge $Q$ in units of $e$,
its vector and axial couplings at tree level are

$$
g_V = T_3 - 2Q\sin^2\theta_W, \qquad g_A = T_3.
$$

Table 17d (`physics/fields/standard_model/fermions.py`) lists each species with these quantum numbers. A neutrino has
$T_3 = +\tfrac12$ and $Q = 0$, so $g_V = g_A = \tfrac12$. A charged lepton has $T_3 = -\tfrac12$ and $Q = -1$, so
$g_A = -\tfrac12$ and $g_V = -\tfrac12 + 2\sin^2\theta_W$, which is $-0.0369$ at $\sin^2\theta_W = 0.23153$. A quark has
$N_c = 3$ colours. The up-type quarks (u, c, t) have $T_3 = +\tfrac12$, $Q = +\tfrac23$, and the down-type (d, s, b)
have $T_3 = -\tfrac12$, $Q = -\tfrac13$.

The angle has one value at tree level and several once the loops enter, one per scheme. PDG 2026 (Table 10.2) lists the
on-shell $1 - m_W^2/m_Z^2 = 0.22342$, the $\overline{\mathrm{MS}}$ 0.23122 at $m_Z$ and the effective leptonic 0.23154.
The effective angle is defined by the couplings at the Z pole,
$g_V/g_A = 1 - 4\lvert Q\rvert\sin^2\theta_{\mathrm{eff}}$, the form the widths take. The loops left over sit in a
common factor $\rho$ that cancels in ratios of widths. The input is so the effective angle as LEP and SLD
measured it from the asymmetries, $\sin^2\theta_{\mathrm{eff}} = 0.23153 \pm 0.00016$ (arXiv:hep-ex/0509008, eq. 7.11).

The choice moves the total. $\Gamma_Z$ at tree level is 2480.5 MeV with it, 2481.3 MeV with the $\overline{\mathrm{MS}}$
angle, and 2502.4 MeV with the on-shell one. The on-shell value is 0.0081 lower and carries the top quark's $\Delta\rho$
into the couplings. A change of 0.00016 in $\sin^2\theta_{\mathrm{eff}}$ moves $\Gamma_Z$ by 0.4 MeV.

## The partial widths, derived from Fermi's constant

Take the Z vertex of the neutral current, $-i(g/\cos\theta_W)\,\gamma^\mu(g_V - g_A\gamma^5)/2$ per fermion, with
$g_Z = g/\cos\theta_W$. The steps are the standard ones:

1. Square the amplitude for $Z \to f\bar f$, sum over the final spins, average over the Z's three polarisations. The
   vector and axial parts give, for a massless pair, a trace proportional to $g_V^2 + g_A^2$.
2. Take the two-body phase space of massless particles, which is $1/(8\pi)$. Divide the rate by the Z's rest energy,
   $\Gamma = (1/2m_Z)\int \lvert\mathcal M\rvert^2\,d\Phi_2$.
3. Multiply by the colours $N_c$ and collect: $\Gamma_{ff} = N_c\,g_Z^2\,m_Z(g_V^2 + g_A^2)/(48\pi)$.
4. Replace the coupling by Fermi's constant. The W's four-fermion limit gives $G_F/\sqrt2 = g^2/(8m_W^2)$, and at tree
   level $m_W = m_Z\cos\theta_W$, so $g_Z^2 = 4\sqrt2\,G_F m_Z^2$. Substituting gives

$$
\Gamma_{ff} = \frac{N_c\,G_F\,m_Z^3\,(g_V^2 + g_A^2)}{6\sqrt{2}\,\pi}.
$$

Step 3 is the standard result; the algebra of steps 1 and 2 is in any textbook on the electroweak theory, and it was not
re-derived here. The check is the neutrino: at $g_V = g_A = \tfrac12$ and $N_c = 1$, step 4 gives
$G_F m_Z^3/(12\sqrt{2}\pi)$, the same as the formula the trigger uses.

A massive final fermion of rest energy $m$ changes the width by the phase-space and helicity factor with
$x = m^2/m_Z^2$:

$$
\Gamma_{ff} = \frac{N_c\,G_F\,m_Z^3\,\sqrt{1 - 4x}\,\bigl[(1 + 2x)\,g_V^2 + (1 - 4x)\,g_A^2\bigr]}{6\sqrt{2}\,\pi}.
$$

The b quark ($m_b(m_b) = 4.183 \pm 0.004$ GeV, $\overline{\mathrm{MS}}$ at its own scale, PDG 2026, eq. 10.38) has
$x = 0.00210$ and a factor 0.9915, so $\Gamma_{bb}$ falls by 3.26 MeV. The c quark and the $\tau$ lepton fall by 0.29
and 0.19 MeV.

The conventional input is the mass run to $m_Z$, which no source opened here prints. An unsourced estimate of 2.7 to 3.0
GeV halves the fall, raising $\Gamma_{bb}$ and $\Gamma_Z$ by 1.6 to 1.9 MeV. The text keeps the mass at its own scale
and states the size of the difference.

## The total width, and the gap to the measurement

The total sums every species whose rest energy lies below $m_Z/2 = 45.6$ GeV. They are three charged leptons, three
neutrino kinds, and five quarks (u, d, s, c, b). The quarks carry the QCD factor $(1 + \alpha_s/\pi)$. The top quark, at
172.57 GeV, is out. The QCD factor takes $\alpha_s(m_Z) = 0.1177 \pm 0.0009$ (PDG 2026, eq. 10.41), a first-order
correction.

| Quantity | Tree level (A17d.1) | Measured |
| --- | --- | --- |
| $\Gamma_{\ell\ell}$, one charged lepton | 83.39 MeV | 83.985 ± 0.086 MeV (LEP, Table 7.1, lepton universality) |
| $\Gamma_{\nu\nu}$, one neutrino kind | 165.88 MeV | not measured; the SM value is 167.2 MeV (LEP's SM $\Gamma_{\mathrm{inv}}$, 501.7 MeV, over 3) |
| $\Gamma_Z$, total | 2480.5 MeV | 2495.2 ± 2.3 MeV (LEP abstract) |

The tree total falls short of the measurement by 14.7 MeV, 0.59%, a gap of 6.4$\sigma$ on the $\Gamma_Z$ standard
uncertainty alone (2.3 MeV). The input uncertainties add little: $\alpha_s$ at $\pm 0.0009$ moves the total by 0.5 MeV,
and $\sin^2\theta_{\mathrm{eff}}$ at $\pm 0.00016$ by 0.4 MeV. The b quark's mass run to $m_Z$ would close 1.6 to 1.9
MeV of it.

The gap is the radiative corrections the tree level leaves out. The full Standard Model gives
$\Gamma_Z = 2494.56 \pm 0.73$ MeV (PDG 2026, Table 10.4), 14.1 MeV above the tree value and within 0.3$\sigma$ of the
measurement. This tier does not compute the corrections; the gap is stated as a residual.

The test `test_the_total_falls_short_of_the_measured_z_width_by_the_radiative_gap` asserts the short fall is between
0.5% and 0.65%, and the gap between 5$\sigma$ and 7$\sigma$.

## The W mass at tree level

The same Fermi constant fixes the W mass when the text compares the W and Z exchanges at tree level. It uses $\alpha$ at
$m_Z$ in place of the on-shell $\alpha$:

$$
m_W^2\left(1 - \frac{m_W^2}{m_Z^2}\right) = \frac{\pi\alpha}{\sqrt{2}\,G_F}.
$$

The larger root,

$$
m_W^2 = \frac{m_Z^2}{2}\left(1 + \sqrt{1 - \frac{4A}{m_Z^2}}\right), \qquad A = \frac{\pi\alpha}{\sqrt{2}\,G_F},
$$

is the physical one (`physics/fields/standard_model/wmass.py`). With $\alpha(m_Z) = 1/127.930$ (PDG 2024,
$\overline{\mathrm{MS}}$) it gives $m_W = 79.829$ GeV. With $\alpha(0) = 1/137.035999177$ (CODATA 2022) it gives 80.939
GeV, the familiar tree value of the textbooks, which is a check of the formula.

The measured world average without the CDF value is $80.3625 \pm 0.0077$ GeV (PDG 2026, eq. 10.33). The tree residual
with $\alpha(m_Z)$ is $-0.534$ GeV, a labelled residual of 69$\sigma$.

The loops enter the relation as

$$
m_W^2\left(1 - \frac{m_W^2}{m_Z^2}\right) = \frac{A_0^2}{1 - \Delta r}, \qquad A_0 = \left(\frac{\pi\alpha(0)}{\sqrt{2}\,G_F}\right)^{1/2} = 37.28038\ \mathrm{GeV}
$$

(PDG 2026, eq. 10.42b). The measured $m_W$ gives $\Delta r = 0.0364$, 3.6%. PDG 2026 (eq. 10.18 and its text) splits it
into the running of $\alpha$, $\Delta\alpha \approx +6\%$, and the top quark's
$-(c_W^2/s_W^2)\,\Delta\rho \approx -3\%$, with a small remainder. Taking $\alpha$ at $m_Z$ absorbs the running; the
residual of $-0.534$ GeV is the rest, mostly $\Delta\rho$.

The CDF measurement of 2022, $80.4335 \pm 0.0094$ GeV (Science 376, 170 (2022), doi:10.1126/science.abk1781), sits
5.8$\sigma$ above the world average in quadrature. The PDG review notes that adding it to the average lowers the p-value
of the combination to 0.0006.

## What the tree level leaves out

- The electroweak radiative corrections: the $\Delta r$ of the W mass, about $-0.5$ GeV here. The corrections to the Z's
  couplings, which the total width's 0.56% gap measures.
- The second order of QCD in the quark factor.
- The running of $\alpha$ from $m_Z$ to the value a loop calculation would use. The tree uses $\alpha(m_Z)$ as an input,
  which moves $m_W$ by 1.1 GeV against $\alpha(0)$.
- The mass of the top quark in the loops, the largest of the loop effects, which enters only through $\Delta r$.

## The presets

[Counting neutrinos](preset:COUNTING_NEUTRINOS) runs the Z at rest with two, three and four kinds of light neutrino. The
reader sees the Z's total width step by one neutrino's 165.9 MeV, to 2314.6, 2480.5 and 2646.4 MeV. The invisible width,
331.8, 497.6 and 663.5 MeV, beside LEP's 499.0 ± 1.5 MeV: the three-kind value lies 0.9$\sigma$ from it. The two- and
four-kind values lie more than 100$\sigma$ away. The ratio method's $N_\nu = 2.9877 \pm 0.0080$ is the count the
argument rests on, because the loops cancel in the ratio. Its numbers are in its explainer.

[The Z's width, channel by channel](preset:Z_WIDTH_BUDGET) lists the eleven open channels at tree level, which sum to
2480.5 MeV. The quarks carry 69.9% of it, the neutrinos 20.1% and the charged leptons 10.1%. It sets the total beside
LEP's 2495.2 ± 2.3 MeV and shows the 14.7 MeV gap, 6.4$\sigma$, that the radiative corrections explain. The full
Standard Model's 2494.56 ± 0.73 MeV lies 0.3$\sigma$ from the measurement. The charged lepton's own gap, 0.71%, is
larger than the total's, 0.59%.

So the corrections are not one common factor for every channel. Its numbers are in its explainer.

[The W mass at tree level](preset:W_MASS_AT_TREE_LEVEL) computes $m_W = 79.83$ GeV from $G_F$, $\alpha(m_Z)$ and $m_Z$,
and 80.94 GeV with $\alpha$ at zero. The reader sees the two tree values lie about 0.55 GeV from the world average,
$80.3625 \pm 0.0077$ GeV, on opposite sides. CDF's $80.4335 \pm 0.0094$ GeV stands beside them. The tree value with
$\alpha(m_Z)$ is 69$\sigma$ below the world average and 64$\sigma$ below CDF. The measured mass implies a loop
correction $\Delta r = 0.0364$ from the world average and $0.0321$ from CDF.

So the tree relation has the right form and not yet the right size. Its numbers are in its explainer.

## Literature

- ALEPH, DELPHI, L3, OPAL, SLD Collaborations, LEP Electroweak Working Group, SLD Electroweak and Heavy Flavour Groups,
  *Precision electroweak measurements on the Z resonance*, Phys. Rept. 427, 257 (2006), arXiv:hep-ex/0509008: the
  abstract ($\Gamma_Z$, $N_\nu$), Table 7.1 ($\Gamma_{\mathrm{inv}}$, $\Gamma_{\ell\ell}$, the SM
  $\Gamma_{\mathrm{inv}}$ of 501.7 MeV), eqs. (7.6) to (7.8) and (7.11). The arXiv text does not hold the journal
  reference. It comes from the brief, which marks it unverified.
- Particle Data Group, *Review of Particle Physics* (rev. May 2026), Electroweak model and constraints on new physics,
  https://pdg.lbl.gov/2026/reviews/rpp2026-rev-standard-model.pdf: eq. (10.24) for $G_F$, eq. (10.28) for $m_Z$, eq.
  (10.33) for $m_W$, eq.

  (10.38) for $m_b$, eq. (10.41) for $\alpha_s(m_Z)$, eqs. (10.18) and (10.42b) for $\Delta r$, Table 10.2 (the angles),
  Table 10.4 (the SM widths).
- Particle Data Group, *Review of Particle Physics* (2024), Electroweak model, section 10.2:
  $\hat\alpha_{(5)}(M_Z)^{-1} = 127.930 \pm 0.008$, https://pdg.lbl.gov/2024/reviews/rpp2024-rev-standard-model.pdf.
- Particle Data Group, summary tables 2024 (rpp2024-sum-leptons, rpp2024-sum-quarks): the lepton and quark rest
  energies.
- CDF Collaboration, *High-precision measurement of the W boson mass with the CDF II detector*, Science 376, 170 (2022),
  doi:10.1126/science.abk1781 (Crossref checked).
- The derivation of section 2 follows the standard electroweak textbooks, Peskin and Schroeder, *An Introduction to
  Quantum Field Theory* (1995), ch. 21. Nobody opened the section in this sprint. The text writes out the steps.

The project's Literature Map (the specification) has no entry for Tier 17, so the text cites no course lecture. The
sources above are those read in the text or checked through their own records.

## Neutrino oscillations in vacuum, two flavours (17d.2)

Trigger, in 17d's vocabulary: the standard model's three neutrinos are massless (`fermions.py`, NEUTRINO_MASS = 0). So a
flavour superposition has the same flavour content at every distance and the vacuum probability of a change is zero. The
Daya Bay far hall sees the electron antineutrino flux fall: $R = 0.940 \pm 0.011$ (stat) $\pm 0.004$ (syst) (Daya Bay
collaboration, Phys. Rev. Lett. 108, 171803 (2012), arXiv:1203.1669, abstract read), a disappearance of
$0.060 \pm 0.012$, $5.1\sigma$ from the massless prediction of zero (`tests/test_tier17d_oscillation.py`).

Derivation (`physics/fields/standard_model/oscillation.py`, docstring). Mass states $\nu_1$, $\nu_2$, flavour states
$|\nu_a\rangle = \cos \theta \, |\nu_1\rangle + \sin \theta \, |\nu_2\rangle$,
$|\nu_b\rangle = -\sin \theta \, |\nu_1\rangle + \cos \theta \, |\nu_2\rangle$. Plane waves of one momentum $p$ have
energies $E_i \approx pc + m_i^2 c^4/(2pc)$ (A17d.8). The amplitude after $L = ct$ is
$A(a \to b) = \sum_i U_{ai}^* U_{bi} \exp(-iE_i L/\hbar c)$, so the mass-dependent phase difference is
$\Delta\varphi = \Delta m^2 c^4 L/(2\hbar c E)$, and $|A|^2 = \sin^2 2\theta \sin^2(\Delta\varphi/2)$:

$$P(a \to b) = \sin^2 2\theta \, \sin^2 \Delta, \quad \Delta = \frac{\Delta m^2 c^4 L}{4 \hbar c E} = K \, \Delta m^2
[\mathrm{eV}^2] \, L [\mathrm{km}] / E [\mathrm{GeV}]$$

The constant $K = 10^{-6}/(4\hbar c [\mathrm{eV} \cdot \mathrm{m}])$ comes from $\hbar c = hc/(2\pi e)$ in eV·m, from
the exact SI values (h, c and e are exact): $\hbar c = 1.97326980 \times 10^{-7}$ eV·m, $K = 1.266933$. The literature's
1.267 is this value rounded to four figures; the code does not write it in. The test checks the closed form against the
direct superposition of the two mass states in complex arithmetic: the two agree to $10^{-12}$.

The Daya Bay figure. $\sin^2 2\theta_{13} = 0.092 \pm 0.016$ (stat) $\pm 0.005$ (syst), a rate-only fit in a
three-neutrino framework (the abstract, read). The two uncertainties combine in quadrature, $\sigma = 0.016763$; the
range is three σ either side, $[0.0417, 0.1423]$.

The far hall, at the point $(L, E) = (1.65 \pm 0.05 \mathrm{km}, 4 \pm 1 \mathrm{MeV})$. The baseline and the energy are
illustrative values (the brief's "about"). Their widths are labelled estimates, to read against the paper. The
$\Delta m^2_{31}$ has no reading here. The PDG review's text did not come through, because the fetched PDF held
compressed bytes. So the text records no value.

At the illustrative atmospheric splitting $\Delta m^2 = 2.5 \times 10^{-3} \mathrm{eV}^2$ (to read), $\Delta = 1.30652$.
The disappearance at the point is $0.0857$ and the survival is $P_{ee} = 0.9143$. The range is $[0.6994, 0.9905]$ from
the $\sin^2 2\theta_{13}$ box and the widths of $L$ and $E$.

The range is proven but loose: $\Delta$ runs over $[1.0135, 1.7948]$, and Tier 1's sine of that interval reaches 1.454.
With $|\sin \Delta| \le 1$ the disappearance is at most the upper end of $\sin^2 2\theta_{13}$, 0.1423. So the survival
is at least 0.8577, and over the interval $\sin^2 \Delta$ is at least $\sin^2(1.0135) = 0.7207$. So the survival is at
most 0.9699 (a reading of the bounds; the code does not yet apply them). Across the band
$\Delta m^2 \in [2.0, 3.0] \times 10^{-3} \mathrm{eV}^2$ the survival at the point runs 0.9312 to 0.9080.

The observed $R = 0.940$ is a flux average over the reactor spectrum and the baselines, where the figure above is the
point value. The gap between 0.914 and 0.940 is that averaging and the solar term, both model errors (A17d.9).

Assumptions registered: A17d.8 (vacuum, two mass states, ultra-relativistic: the $(m/E)^2$ terms, $1.6 \times 10^{-16}$
for $m \sim 0.05$ eV and $E = 4$ MeV), A17d.9 (two flavours at a point: the solar term
$\cos^4\theta_{13} \sin^2 2\theta_{12} \sin^2 \Delta_{21}$, of order $10^{-3}$ at this baseline, an estimate from
$\Delta m^2_{21} = 7.5 \times 10^{-5}$ eV² and $\sin^2 2\theta_{12} \approx 0.85$, both to read; the spectrum average),
A17d.10 (the Daya Bay input, rate-only in a three-neutrino framework; vacuum, the matter potential being negligible at
reactor baselines and large for the Sun).

Named, to read: Super-Kamiokande (Fukuda et al., Phys. Rev. Lett. 81, 1562 (1998), the atmospheric deficit), SNO (Ahmad
et al., Phys. Rev. Lett. 89, 011301 (2002)), KamLAND (Eguchi et al., Phys.

Rev. Lett. 90, 021802 (2003), $\Delta m^2_{21}$), the PDG 2024 neutrino mixing review ($\Delta m^2_{31}$ and the mixing
angles). The text records none as a value. The three-flavour and matter cases are the sprint's next steps (17d.2
continues with the solar term and the Mikheyev–Smirnov–Wolfenstein potential).

## Slice 21: the CKM matrix, the octet relation and the running of α_s (17d.3)

- The CKM matrix in the standard parametrisation (three angles and one phase) is an M2 operator of complex discs
  (`physics/fields/standard_model/ckm.py`). The code checks V†V against the identity entry by entry to the discs' radii.
  Source: S. Navas et al. (Particle Data Group), Phys.

  Rev. D 110, 030001 (2024), Quark-Mixing (CKM) Matrix review, revised April 2024 by A. Ceccucci, Z. Ligeti and Y.
  Sakai, eqs. 12.2, 12.7, 12.8, 12.12 and section 12.4.

  The standard parametrisation is that review's and Chau and Keung (1984).
- The first row, |V_ud|² + |V_us|² + |V_ub|² = 0.998363 with σ 0.00073 from the elements' σ, falls short of one by about
  2.2 σ. The review sums the same independently measured elements to 0.9984 ± 0.0007 and calls it a 2.3 σ tension
  (section 12.4). The run is [FIRST_ROW_UNITARITY](preset:FIRST_ROW_UNITARITY).
- Gell-Mann (1962) and Okubo (1962) for the octet relation 2(m_N + m_Ξ) = 3 m_Λ + m_Σ, with the masses of the PDG 2024
  baryon summary table (`physics/fields/standard_model/octet.py`). The half-form residual is −12.90 ± 0.11 MeV; its
  labelled model error, (m_s/Λ_χ)² times the half-sum, is 13.7 MeV with Λ_χ = 1.2 GeV (an order-of-magnitude estimate).
  The run is [OCTET_GMO_RESIDUAL](preset:OCTET_GMO_RESIDUAL).
- The running of α_s (`physics/fields/standard_model/running.py`) uses the renormalisation-group equation. Its b0 and b1
  are eq. 9.3 of the PDG 2024 QCD review (revised August 2023, Huston, Rabbertz and Zanderighi). The value is α_s(m_Z²)
  = 0.1180 ± 0.0009 from section 9.4.8 of the same review. The thresholds are the MS-bar masses m_c(m_c) = 1.2730 GeV
  and m_b(m_b) = 4.183 GeV and the top quark's direct mass 172.57 GeV (PDG 2024 quark summary). Leading-order matching
  at each threshold. One loop: α_s(m_τ) = 0.2794 ± 0.0050 with the two-loop model error 0.034. Α_s(10 GeV) = 0.1731 ±
  0.0019 with the model error 0.005. The run is [ALPHA_S_RUNNING](preset:ALPHA_S_RUNNING).
- The α_s(m_Z) record: constants.py held 0.1177 ± 0.0009, citing PDG 2026 eq. (10.41) (commit fa4f702ad); nobody could
  read the 2026 document. The PDG 2024 QCD review, section 9.4.8, prints 0.1180 ± 0.0009. The engine now reads 0.1180 ±
  0.0009 from one record in constants.py. Its effect on the Z's widths: the total moves from 2480.476 to 2480.635 MeV
  (gap to LEP 14.724 to 14.565 MeV), the quark channels up by 0.03 to 0.06 MeV each.
