# Tier 18b: Big Bang nucleosynthesis, the classic estimate (slice 8)

The estimate runs the early universe in four steps, each a named function in `engine/tier18b_nucleosynthesis/nucleosynthesis.py`.

1. The radiation era: H = sqrt(8 pi^3 g_* / 90) T^2 / M_Pl, g_* = 10.75, t = 1/(2H) (A18b.1). At T = 1 MeV, H = 0.677
   s^-1 and t = 0.74 s.
2. The weak rate, derived from Fermi's theory (A18b.2); the physics fixes it alone. The neutron decay's differential rate is
   K E p (Q - E)^2 F(E) dE, with K = G_F^2 V_ud^2 (1 + 3 g_A^2) / (2 pi^3), G_F from Tier 17d, g_A = 1.2755 +- 0.0011
   (Czarnecki et al. 2018, abstract read), |V_ud| = 0.97367 +- 0.00032 (PDG 2024 CKM review, eq. 12.7, read), and F the
   Fermi function. The thermal rate sums the three processes at T, with the electron mass kept and the bath's Fermi-Dirac
   factors, and the reverse by detailed balance.
   - The neutron's lifetime from the same K: f = 1.6917 with the point-charge Fermi function (the standard 1.6887 with
     the finite nuclear size, 0.2 per cent). 1/tau_n = 1/913.1 s = 1.0950 x 10^-3 s^-1. Against 879.4 +- 0.6 s the ratio is
     1.038. The uncertainty of the prediction from g_A and |V_ud| is 1.5 s; the difference of 33.7 s is 22 of those
     sigmas, so the check is a model-error check: the omitted radiative correction, about +3.9 per cent (to read), brings
     913.1 s to 878.9 s.
   - The massless limit: each capture channel is K T^5 (7 pi^4 / 30) = (7 pi / 60)(1 + 3 g_A^2) G_F^2 V_ud^2 T^5, and
     the four processes give four times that (tested).
   - The freeze-out: T_f = 0.6827 MeV where Gamma = H, with the total Gamma = K S(q)(1 + e^-q) T^5 (S from the three thermal
     integrals). The model errors not computed: the radiative corrections (above), the nucleon recoil and weak magnetism,
     the thermal Coulomb corrections.
3. n/p at freeze-out: exp(-Q/T_f) = 0.1504, with Q = 1.29333251 MeV (CODATA 2022, read from NIST). The neutrons decay with
   tau_n = 879.4 s, from t_f = 1/(2H(T_f)) = 1.584 s to t_D = 108.8 s, until deuterium survives.
4. The deuterium bottleneck: eta = 273.9 Omega_b h^2 x 10^-10 = 6.127 x 10^-10 (A18b.3, from the PDG 2024 BBN review's
   Planck value 0.02237 +- 0.00015), gives T_D = 0.0824 MeV, from the photon-counting criterion (A18b.4).
5. Y_p = 2(n/p)/(1 + n/p) at T_D (A18b.5): Y_p = 0.2350.

Ranges (A18b.6, sprint 3). The inputs carry their records' ranges, three standard uncertainties either side: g_A = 1.2755
  +- 0.0033, |V_ud| = 0.97367 +- 0.00096, G_F = 1.1663785 x 10^-5 GeV^-2 +- 1.8 x 10^-11 (its standard uncertainty 6 x 10^-12,
  from the 6 in the last digit), and alpha = 7.2973525643 x 10^-3 +- 3.3 x 10^-12 from Tier 0's CODATA 2022 record (sigma 1.1 x
  10^-12; the module read CODATA 2018's value, quoted in Tier 14e, before this sprint). Each output is the image of the input
  box. The three inputs enter only through K, which rises with each; T_f falls as K rises; n/p, t_f and Y_p follow (A18b.6),
  so the two corners bound each output, with the numerical margin widened round them.

  | Output | Nominal | Range |
  |---|---|---|
  | T_f | 0.68266 MeV | [0.68102, 0.68431] MeV, +- 0.24 per cent |
  | n/p at freeze-out | 0.15039 | [0.14970, 0.15107], +- 0.46 per cent |
  | t_f | 1.5840 s | [1.5764, 1.5916] s, +- 0.48 per cent |
  | n/p at T_D | 0.13313 | [0.13253, 0.13374], +- 0.46 per cent |
  | t_D | 108.756 s | a point: t_D depends on eta alone, so g_A, V_ud and G_F leave it unchanged; its width is the margin (1e-9) |
  | Y_p | 0.23498 | [0.23404, 0.23593], +- 0.40 per cent |
  | tau_n (bare) | 913.06 s | [907.36, 918.81] s, +- 0.63 per cent |

  The lifetime's box is the linear sum of the three widths, +- 5.73 s. Their standard uncertainties in quadrature give the 1.44 s
  of the lifetime check above (1 sigma), so the 3 sigma box is 4.3 s on that basis; the box is the proven bound, the quadrature is
  the estimate. alpha moves tau_n by 3 x 10^-11 relative across its range: it enters the phase space only, and the freeze-out chain has no alpha.

  The numerical margins are labelled estimates. The thermal integrals have a square-root end point at E = m_e, so Simpson's rule
  converges as h^(3/2), not h^4: S(T_f) changes by 3.5 x 10^-6 relative between 2000 and 4000 panels, and the 2000-panel error
  is about 2 x 10^-6 (Richardson with the exponent 3/2). The margin is 10^-5 for the thermal chain, tested against 4000 panels
  (tests/test_tier18b_ranges.py). The phase-space factor changes by under 10^-12 between 2000 and 4000 panels, and its margin
  is 10^-9. The nominal T_f itself carries the 2000-panel error, about 1 x 10^-6 relative, inside its range.

  The monotonicity rests on d ln(n/p)/dT_f = Q/T_f^2 - 2 t_f/(tau_n T_f) > 0 over the bracket: 504 per MeV at 0.05 MeV, 2.8 at
  0.68 MeV, 0.14 at 3 MeV, all positive (tested), and on the single crossing of Gamma/H in the bracket, which the bisection
  assumes. Model errors are unchanged: the ranges carry only the inputs' widths.

Comparisons.
- The network's BBN value, Y_p = 0.2470 +- 0.0002 (Aver, Olive and Skillman 2015, arXiv:1503.08146, abstract read, from
  the Planck baryon density), differs from the estimate by 0.0120. That difference is the estimate's model error, labelled
  so (A18b.5). It is a prediction, a different quantity from the measurement.
- The measurement, Y_p = 0.2449 +- 0.0040 (the same abstract, the 2015 paper's own figure), lies 0.0099 from the estimate.
  Combining the model error with the measurement's σ in quadrature gives sqrt(0.0120^2 + 0.0040^2) = 0.0127, so the
  separation is 0.78 of it: the estimate agrees with the measurement.

The largest model errors, all named: the radiative correction of the neutron decay (the lifetime's 3.8 per cent), the
massless approximation's neglected terms (recoil, magnetism, Coulomb), the omitted reaction rates in the deuterium
bottleneck (which move T_D and so the decay), and the constant g_* = 10.75 through freeze-out (A18b.1).

Sources read: PDG 2024 review, Big-Bang nucleosynthesis, section 24 (its PDF text: Omega_b h^2 = 0.02237 +- 0.00015,
eta_10 = 6.12 +- 0.04, tau_n = 879.4 +- 0.6 s, the 273.9 conversion, the freeze-out at T ~ 1 MeV); PDG 2024 CKM review, eq.
12.7 (its PDF text: |V_ud| = 0.97367 +- 0.00032); Czarnecki et al. 2018, arXiv:1802.01804 (abstract: g_A = 1.2755 +- 0.0011,
post-2002; tau_n = 879.4 +- 0.6 s); CODATA 2022 neutron, proton, deuteron and electron masses (NIST pages); Aver, Olive and
Skillman 2015, arXiv:1503.08146 (abstract); Tier 17d's G_F (PDG 2026).
Named, unread: the radiative correction (about +3.9 per cent, Marciano and Sirlin, to read); Kolb and Turner, The Early
Universe (1990), and Dodelson, Modern Cosmology (2003), for the thermal integrals; Wagoner, Fowler and Hoyle (1967), for the
network.
