# Review of build/phase-a-s8 (18b, the classic estimate of Big Bang nucleosynthesis), 2026-10-19

Verdict: fail. Re-run at the same rung (Haiku `worker`) with these notes, which give every equation.

## What holds (re-derived by the reviewer)

- The rate. K = G_F² V_ud² (1 + 3 g_A²)/(2π³); each capture integral in the massless limit is ∫ x⁴ f(1 − f) dx = 4 · (7/8) Γ(4) ζ(4) = 7π⁴/30, so one
  channel is (7π/60)(1 + 3 g_A²) G_F² V_ud² T⁵, and n → p (two captures) plus p → n (two, by detailed balance) is four times
  that. The code's integrals, limits (E_ν = E ± Q, the ν-capture from E = Q) and Pauli factors are right.
- τ_n = 913.06 s [907.36, 918.81] before the radiative correction, against 879.4 ± 0.6 s: rerun, as stated.
- Y_p = 0.23498 [0.23404, 0.23593] within the module's model: rerun, as stated.
- The tuned prefactor (C = 8.7 for n/p = 1/6) is gone from the tree; only the history of the branch holds it.
- Done by the reviewer (commit on the branch): the module and A18b.1 to A18b.6 moved to a package of their own,
  `physics/cosmology/nucleosynthesis/` (TIER = "18b"), like every other sub-tier (14a to 14e, 15a to 15d, 17a to 17d, and
  18c in build/phase-a-s9). The tests' imports and the tables follow; docs/notes/ASSUMPTIONS.md's Tier 18 count is 8 (it read 7).

## Defects, with the exact fix

1. The age at the deuterium bottleneck is wrong by more than the estimate's whole stated model error.
   `nucleosynthesis.time_s` uses t = 1/(2H) with g_* = 10.75 down to T_D = 0.0824 MeV (A18b.1, and
   `neutron_proton_ratio_at_deuterium`). The e± pairs are gone by T_D: g_* = 2 + (21/4)(4/11)^(4/3) = 3.3626. With the photon
   temperature T, ρ ∝ g_*(T) g_*s(T)^(−4/3) a⁻⁴, and g_*/g_*s^(4/3) rises from 0.453 before the annihilation to 0.545 after it,
   so the true ρ at every a is at most that of a universe with g_* = 3.36 throughout, and the true age at T_D is at least
   1/(2H) with g_* = 3.3626: 194.45 s, not 108.76 s. With 194.45 s the module's own chain gives n/p = 0.12077 and Y_p = 0.2155,
   a shift of at least −0.0195, larger than the 0.0120 gap to the network that the texts carry as the whole model error. The
   0.2350's nearness to 0.2470 is a cancellation (see 2), and A18b.1's text, "between the freeze-out and the deuterium
   bottleneck ... g_* = 10.75", is false below about 0.2 MeV.
   Fix: add `age_s(t_mev)` through the annihilation. With x = m_e/T and g = 4 (e⁻ and e⁺, two spins each), the pairs' energy
   density and pressure are ρ_e = (2/π²) T⁴ ∫_x^∞ y² √(y² − x²)/(e^y + 1) dy and P_e = (2/(3π²)) T⁴ ∫_x^∞ (y² − x²)^(3/2)/(e^y + 1) dy
   (Simpson, as `_simpson`; in the massless limit ρ_e = (7/8)·4·(π²/30) T⁴, a test), and s_e = (ρ_e + P_e)/T. After the
   neutrinos decouple the entropy of photons and pairs is conserved, so a T g_γe(T)^(1/3) is constant with
   g_γe = 2 + (45/(2π²)) s_e/T³, and T_ν a is constant: T_ν/T = (g_γe(T)/(11/2))^(1/3). Then ρ = (π²/15)T⁴ + ρ_e + (7/8)(6)(π²/30) T_ν⁴, H = √(8πGρ/3)
   (in the module's units, M_Pl), and t(T) = t(T_0) + ∫_T^{T_0} (1/H)(1/T' + (1/3) d ln g_γe/dT') dT', from T_0 = 10 MeV with
   t(T_0) = 1/(2H(T_0)) (its error, the pairs' mass at 10 MeV, labelled and bounded). Tests: T_ν/T → (4/11)^(1/3) to 10⁻⁶ at
   T = 0.01 MeV; g_γe → 11/2 at 10 MeV to 10⁻⁴; age_s(T_D) ≥ 194.45 s (the bound above); age_s equals time_s to 10⁻² at
   T = 3 MeV. Use age_s for t_f and t_D, and give the ranges again.
2. The freeze-out criterion. `freeze_out_temperature_mev` sets the total Γ_{n→p} + Γ_{p→n} equal to H; the textbook form sets
   Γ_{n→p} = H. The sudden freeze-out is itself the largest model error: n/p = 0.150 here against about 1/6 in the
   literature's estimate. Fix: keep the sudden estimate, and add the rate equation dX_n/dt = −Γ_{n→p} X_n + Γ_{p→n}(1 − X_n)
   (Γ_{n→p} the module's K S/ħ, which includes the free decay; Γ_{p→n} = e^(−Q/T) Γ_{n→p}), integrated in T from 3 MeV
   (X_n = 1/(1 + e^(Q/T))) to T_D with dt/dT from item 1, by RK4 with a step-halving check whose difference is the labelled
   numerical margin. Report both: the sudden estimate's Y_p and the rate equation's, each beside the network's 0.2470 ± 0.0002,
   the differences carried as the model error (item 72 of docs/guides/data.md), and the comparison with Aver's 0.2449 ± 0.0040 redone
   with that model error in quadrature. Name the omitted terms that remain (the bottleneck's reaction rates, A18b.4; the
   radiative and recoil corrections).
3. The texts: rewrite A18b.1 (g_* through the annihilation, the age by item 1), A18b.5 and A18b.6 (the new numbers), the
   notes' steps 1, 3 to 5, the ranges table and "Comparisons", and say in the notes that the earlier 0.2350 rested on two
   errors of opposite sign (the age at T_D short by at least 86 s; the total-rate freeze-out late).
4. The phase-space factor. The 1.6887 is quoted as "the standard" and its 0.2 per cent gap to 1.6917 put on the finite
   nuclear size, with no source read. Label both "to read" (Wilkinson 1982, Nucl. Phys. A 377, 474; Czarnecki, Marciano and
   Sirlin 2018, body text) in the test comment (tests/test_tier18b_nucleosynthesis.py, line 46), A18b.2 and the notes, or read
   them and cite the page.

Then: `python tools/assumptions_table.py`, `python tools/style.py scan` (0 hits), and the 18b tests, architecture, style and
registry-discovery tests after merging origin/main.

## Correction and the fix (the reviewer, 2026-10-19, later the same day)

The bound in defect 1 is wrong. It compared the two universes at the same scale factor; the age is read at the same photon
temperature, and at T_D = 0.0824 MeV the pairs are not quite gone (g_s = 2.21), so the true universe reaches T_D at a smaller
scale factor than the universe with g_* = 3.36 throughout. The computed age through the annihilation is 186.0 s, below the
194.45 s the note called a lower bound. The defect stands: 186.0 s against the 108.8 s of the first version.

The coordinator assigned the fix to the reviewer, made on the branch: A18b.1 rewritten (the age through the annihilation),
the freeze-out against H(T) through it, the rate equation A18b.7, the ranges carried over eta as well, the texts and the
numbers, and the 1.6887's attribution held as to read. See docs/notes/tier_notes/tier18b.md.
