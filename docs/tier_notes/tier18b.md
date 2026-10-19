# Tier 18b: Big Bang nucleosynthesis, the classic estimate (slice 8)

The estimate runs the early universe in four steps, each a named function in `engine/tier18a_cosmology/nucleosynthesis.py`.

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
