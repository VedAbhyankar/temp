# Tier 18b: Big Bang nucleosynthesis, the classic estimate (slice 8)

The estimate runs the early universe in five steps, each a named function in
`physics/cosmology/nucleosynthesis/nucleosynthesis.py`.

1. The radiation era through the electron-positron annihilation (A18b.1). The photons and the pairs share the
   temperature T. The pairs' energy density, pressure and entropy are their Fermi-Dirac integrals with the electron's
   mass,

       rho_e = (2/pi^2) T^4 int q^2 e f(e) dq,   P_e = (2/(3 pi^2)) T^4 int q^4/e f(e) dq,   s_e = (rho_e + P_e)/T,

   with q = p/T, e = sqrt((m_e/T)^2 + q^2) and f = 1/(e^e + 1) (g = 4: two spins, particle and antiparticle). The
   neutrinos have decoupled before the pairs annihilate, so T_nu a is constant. The pairs' entropy goes to the photons.
   So a T g_s^(1/3) is constant with g_s = 2 + (45/(2 pi^2)) s_e/T^3. Hence T_nu/T = (g_s/(11/2))^(1/3), which runs from
   1 to (4/11)^(1/3) = 0.7138, and g_rho = 2 + (30/pi^2) rho_e/T^4 + (7/8) 6 (T_nu/T)^4, which runs from 10.75 to 3.363.
   The expansion is H = sqrt(8 pi^3 g_rho/90) T^2/M_Pl, and from d ln a = -d ln T - (1/3) d ln g_s the age is

       t(T) = t(T0) + int_{ln T}^{ln T0} (1/H)(1 + (1/3) d ln g_s/d ln T) d ln T,   T0 = 10 MeV, t(T0) = 1/(2 H(T0)),

   with d s_e/dT = (d rho_e/dT)/T = (2/pi^2) T^2 int q^2 e^2 f(1 - f) dq giving the slope. At 1 MeV, H = 0.677 s^-1 with
   g_* = 10.75; at T_f, g_rho = 10.34; at T_D, g_rho = 3.81.
   - The review of 2026-10-19 found that the first version used t = 1/(2H) with g_* = 10.75 down to T_D, where the pairs
     are gone. That gave t_D = 108.8 s against the 186.0 s above. The 0.2350 of that version rested on two errors of
     opposite sign. The age at T_D was short by 77 s, and the sudden freeze-out (below) left n/p low.
2. The weak rate, derived from Fermi's theory (A18b.2). The physics fixes it alone. The neutron decay's differential
   rate is K E p (Q - E)^2 F(E) dE, with K = G_F^2 V_ud^2 (1 + 3 g_A^2) / (2 pi^3). G_F comes from Tier 17d. Also g_A =
   1.2755 +- 0.0011 (Czarnecki et al. 2018, abstract read).

   Also |V_ud| = 0.97367 +- 0.00032 (PDG 2024 CKM review, eq. 12.7, read). F is the Fermi function. The thermal rate
   sums the three processes at T, with the electron mass kept and the bath's Fermi-Dirac factors. Detailed balance gives
   the reverse.
   - The neutron's lifetime from the same K: f = 1.6917 with the point-charge Fermi function. The 1.6887 quoted as the
     standard value. The attribution of the 0.2 per cent between them to the finite nuclear size, are to read (Wilkinson
     1982, Nucl. Phys. A 377, 474; Czarnecki, Marciano and Sirlin 2018, body text). 1/tau_n = 1/913.1 s.

     Against 879.4 +- 0.6 s the ratio is 1.038. The uncertainty of the prediction from g_A and |V_ud| is 1.5 s. The
     difference of 33.7 s is 22 of those sigmas. So the check is a model-error check: the omitted radiative correction,
     about +3.9 per cent (to read), brings 913.1 s to 878.8 s.
   - The massless limit: each capture channel is K T^5 (7 pi^4 / 30) = (7 pi / 60)(1 + 3 g_A^2) G_F^2 V_ud^2 T^5, and
     the four processes give four times that (tested).
3. The sudden estimate. Freeze-out comes where the total rate Gamma = K S (1 + e^-q) T^5 meets H(T) of step 1. T_f =
   0.6775 MeV, at t_f = 1.645 s. n/p = exp(-Q/T_f) = 0.1482, Q = 1.29333251 MeV (CODATA 2022, read from NIST). The free
   neutrons decay with tau_n = 879.4 s to t_D = 186.0 s: n/p = 0.1202 at T_D. Below 0.06 MeV the free decay alone
   overtakes H as the expansion slows. So the freeze-out's bracket is [0.1, 5] MeV, where the ratio crosses one once.
4. The rate equation (A18b.7) drops the sudden step. It is dX_n/dt = -lambda_np X_n + lambda_pn (1 - X_n), lambda_np = K
   S(T)/hbar (the two captures and the decay), lambda_pn = e^(-Q/T) lambda_np. RK4 in ln T integrates it from
   equilibrium at 3 MeV (Gamma/H = 68 there) to T_D, with dt/d ln T from step 1. The neutrons lag behind equilibrium as
   the rates fall: X_n = 0.2165 at T_f, where equilibrium gives 0.1291. The captures keep lowering it after T_f; X_n =
   0.13228 at T_D.
5. The deuterium bottleneck: eta = 273.9 Omega_b h^2 x 10^-10 = 6.127 x 10^-10 (A18b.3, from the PDG 2024 BBN review's
   Planck value 0.02237 +- 0.00015). It gives T_D = 0.0824 MeV by the photon-counting criterion (A18b.4). All the
   surviving neutrons are bound into He-4 (A18b.5): Y_p = 2 X_n. The sudden estimate gives Y_p = 0.2146, the rate
   equation 0.2646.

Ranges (A18b.6). The inputs carry their records' ranges, three standard uncertainties either side. They are g_A = 1.2755
+- 0.0033, |V_ud| = 0.97367 +- 0.00096, G_F = 1.1663785 x 10^-5 GeV^-2 +- 1.8 x 10^-11, alpha = 7.2973525643 x 10^-3 +-
3.3 x 10^-12 from Tier 0's CODATA 2022 record, and Omega_b h^2 = 0.02237 +- 0.00045. The first three enter only through
K, which rises with each. T_f falls as K rises, and the rate equation's X_n falls (tested along K). eta enters through
T_D alone.

A larger eta opens the bottleneck earlier. So the corners (K low, eta high) and (K high, eta low) bound each output,
with the numerical margin widened round them.

  | Output | Nominal | Range |
  |---|---|---|
  | T_f | 0.67754 MeV | [0.67588, 0.67920] MeV |
  | n/p at freeze-out (sudden) | 0.14825 | [0.14756, 0.14894] |
  | t_f | 1.6446 s | [1.6364, 1.6529] s |
  | T_D | 0.082386 MeV | [0.082319, 0.082452] MeV, from eta alone |
  | t_D | 185.994 s | [185.662, 186.333] s, from eta alone |
  | n/p at T_D (sudden) | 0.12021 | [0.11961, 0.12082] |
  | Y_p (sudden) | 0.21462 | [0.21366, 0.21559] |
  | X_n at T_f (rate equation) | 0.21652 | [0.21593, 0.21711] |
  | X_n at T_D (rate equation) | 0.13228 | [0.13163, 0.13293] |
  | Y_p (rate equation) | 0.26456 | [0.26326, 0.26586] |
  | tau_n (bare) | 913.06 s | [907.36, 918.81] s |

  The lifetime's box is the linear sum of the three widths, +- 5.73 s. Their standard uncertainties in quadrature give
  the 1.44 s of the lifetime check (1 sigma). alpha moves tau_n by 3 x 10^-11 relative across its range.

  The numerical margins are labelled estimates. Each is several times the change on doubling the panels or the steps
  (tested). The thermal integrals have a square-root end point at E = m_e, so Simpson's rule converges as h^(3/2).
  S(T_f) changes by 3.5 x 10^-6 between 2000 and 4000 panels, and the margin is 10^-5. The pair integrals leave 1.5 x
  10^-6 in the massless limit, and the age's margin is 10^-5.

  The rate equation uses 400 panels for its thermal integrals: doubling them moves X_n(T_D) by 6.9 x 10^-5 relative.
  Doubling its 300 steps moves it by under 10^-9. Its margin is 4 x 10^-4.

Comparisons. The network's BBN value and the measurement are both from Aver, Olive and Skillman 2015 (arXiv:1503.08146,
abstract read). The prediction Y_p = 0.2470 +- 0.0002 from the Planck baryon density, The measurement is Y_p = 0.2449 +-
0.0040. The network is the full theory of which both estimates are truncations. So its gap to each is that estimate's
model error, carried beside it (docs/guides/data.md).
- The rate equation: 0.2646, 0.0176 above the network. Against the measurement the separation is 0.0197. The model error
  and the measured σ in quadrature give sqrt(0.0176^2 + 0.0040^2) = 0.0180, and the separation is 1.09 of that. This is
  agreement, but it tests little, because the model error is four times the measured σ.
- The sudden estimate: 0.2146, 0.0324 below the network; against the measurement 0.0303, which is 0.93 of sqrt(0.0324^2
  + 0.0040^2) = 0.0326. The same remark holds, more strongly.
- The rate equation has these model errors. The radiative correction of the rates: scaling K until the lifetime is the
  measured 879.4 s estimates its effect as -0.0066 in Y_p (tested). The neutrinos' Fermi factors taken at T where T_nu/T
  = 0.987 at T_f. The bottleneck's criterion, which ignores the reaction rates (A18b.4). And the instantaneous
  decoupling of A18b.1. The first leaves 0.011 of the gap to the network, which the bottleneck and the remaining terms
  share.

The largest model errors are these. First, the radiative correction of the neutron decay (the lifetime's 3.8 per cent).
Second, the neglected terms of the rates (recoil, weak magnetism, the thermal Coulomb corrections). Third, the omitted
reaction rates in the deuterium bottleneck, which move T_D and so the decay. The instantaneous decoupling of the
neutrinos (A18b.1).

Sources read: PDG 2024 review, Big-Bang nucleosynthesis, section 24 (its PDF text: Omega_b h^2 = 0.02237 +- 0.00015,
eta_10 = 6.12 +- 0.04, tau_n = 879.4 +- 0.6 s, the 273.9 conversion, the freeze-out at T ~ 1 MeV). PDG 2024 CKM review,
eq. 12.7 (its PDF text: |V_ud| = 0.97367 +- 0.00032); Czarnecki et al. 2018, arXiv:1802.01804 (abstract: g_A = 1.2755 +-
0.0011, post-2002; tau_n = 879.4 +- 0.6 s). CODATA 2022 neutron, proton, deuteron and electron masses (NIST pages).
Aver, Olive and Skillman 2015, arXiv:1503.08146 (abstract). Tier 17d's G_F (PDG 2026).

Named, unread: the radiative correction (about +3.9 per cent, Marciano and Sirlin, to read). Kolb and Turner, The Early
Universe (1990), and Dodelson, Modern Cosmology (2003), for the thermal integrals and the age through the annihilation.
Bernstein, Brown and Feinberg (1989), Rev. Mod. Phys. 61, 25, for the rate equation.

Wagoner, Fowler and Hoyle (1967), for the network.
