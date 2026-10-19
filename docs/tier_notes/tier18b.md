# Tier 18b: Big Bang nucleosynthesis, the classic estimate (slice 8)

The estimate runs the early universe in four steps, each a named function in `engine/tier18a_cosmology/nucleosynthesis.py`.

1. The radiation era: H = sqrt(8 pi^3 g_* / 90) T^2 / M_Pl, with g_* = 10.75 and t = 1/(2H) (A18b.1). At T = 1 MeV,
   H = 0.677 s^-1 and t = 0.74 s.
2. Freeze-out: the weak rate, C G_F^2 T^5 with C = 1 (A18b.2), meets H at T_f = 1.485 MeV. There n/p = exp(-Q/T_f) =
   0.419, with Q = 1.29333251 MeV (CODATA 2022, read from NIST).
3. The deuterium bottleneck: eta = 273.9 Omega_b h^2 x 10^-10 = 6.127 x 10^-10 (A18b.3, from the PDG 2024 BBN review's
   Planck value 0.02237 +- 0.00015), gives T_D = 0.0824 MeV at t = 108.8 s (A18b.4).
4. Y_p = 2(n/p)/(1 + n/p) with n/p decayed by tau_n = 879.4 s from t_f to t_D (A18b.5).

Results.
- With C = 1: n/p at T_D is 0.37 (after the decay), and Y_p = 0.540.
- With the prefactor C = 8.7, the freeze-out is at n/p = 1/6, T_f = 0.722 MeV, and Y_p = 0.257.
- The network's value, Y_p = 0.2470 +- 0.0002 (Aver, Olive and Skillman 2015, arXiv:1503.08146, abstract read, citing
  the Planck baryon density), differs from the classic estimate at C = 8.7 by 0.010. That difference is the estimate's
  model error here (A18b.5). It is not a sigma, since the classic estimate has no error bar of its own.

The largest model error is the prefactor C. It is not read here: the full rate's value (Kolb and Turner, Dodelson) is to
read. The classic form C = 1 overshoots Y_p by a factor near 2; C = 8.7 reproduces the textbook's n/p = 1/6 and gives
0.257, within 0.010 of the network. The reaction rates of the deuterium bottleneck are also omitted (A18b.4), which
moves T_D and so the decay.

Sources read: PDG 2024 review, Big-Bang nucleosynthesis, section 24 (its text, from the PDF: Omega_b h^2 = 0.02237 +-
0.00015, eta_10 = 6.12 +- 0.04, tau_n = 879.4 +- 0.6 s, the freeze-out at T ~ 1 MeV with n/p ~ 1/6, the 273.9 conversion);
CODATA 2022 neutron, proton and deuteron masses (NIST pages); Aver, Olive and Skillman, arXiv:1503.08146 (abstract);
PDG 2026's G_F as Tier 17d reads it. Named, unread: Kolb and Turner, The Early Universe (1990), the weak-rate prefactor;
Dodelson, Modern Cosmology (2003), the same; Wagoner, Fowler and Hoyle (1967), the first network.
