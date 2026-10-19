# Tier 14d: the photon gas

Tier 12 counted the arrangements of classical bodies. Tier 14d counts indistinguishable quanta, and its first case is light in a closed cavity: a gas of photons in equilibrium with a black wall at temperature T. Its code is `engine/tier14d_statistics/`, and its trigger is the test `tests/test_tier14d_statistics.py`.

## The trigger: equipartition in a cavity

Take a cubic cavity of side L and volume V = L³. A standing electromagnetic wave between conducting walls has its field vanish at each wall, so its wavevector is k = (π/L)(n_x, n_y, n_z) with n_i positive integers. With ω = c|k| and ν = ω/2π, a mode has frequency ν = c|n|/(2L).

Count the modes with frequency below ν. They are the positive integer triples with |n| below 2Lν/c, an eighth of a ball of that radius, and each triple carries two polarisations:

  N(ν) = 2 × (1/8) × (4π/3) (2Lν/c)³ = (8π/3) V ν³/c³.

The number of modes per unit volume and unit frequency is therefore g(ν) = 8πν²/c³.

Equipartition (Tier 12, A12.1) gives each quadratic term of the energy ½ k T on average. A mode is a harmonic oscillator with two such terms, one electric and one magnetic, so it holds k T. The energy density per unit frequency is then

  u_RJ(ν, T) = (8πν²/c³) k T,

the Rayleigh–Jeans law (Rayleigh 1900; Jeans 1905). Its consequences are the trigger. It rises as ν², with no peak. Its energy below a cutoff ν_c is the integral 8π k T ν_c³ / (3c³), which grows without bound as the cutoff grows. At 2.72548 K the energy below 1 THz is already 1.170 × 10⁻¹¹ J/m³, which is 280 times Planck's total energy density a T⁴ at FIRAS's measured temperature (4.17 × 10⁻¹⁴ J/m³, computed, section "The numbers at 2.72548 K"; no measured energy density is in the record). At Planck's peak, about 160 GHz, the Rayleigh–Jeans density is 5.6 times Planck's (the ratio x/(e^x − 1) below, at x = 2.821).

## Bose's counting of photon states (1924)

Bose's paper is titled "Plancks Gesetz und Lichtquantenhypothese" (Z. Phys. 26, 178–181, 1924; Crossref record checked). The derivation below is the one its counting supports; the paper's own text was not read for this note, and the steps are stated from the standard reconstruction (Einstein 1924 communicated and extended the method).

Photons are counted in cells of phase space. A cell of one particle's phase space has volume h³. Photons with frequency between ν and ν + dν have momenta p = hν/c, and the phase-space volume of the shell is V × 4πp² dp, times two polarisations. The number of cells is therefore

  g(ν) dν = 2 V 4π (hν/c)² (h dν/c) / h³ = (8πV ν²/c³) dν,

the same count as the modes of the cavity. Bose's cells are the modes, and each cell is a place a quantum may occupy.

Now suppose N photons are shared among g cells of one frequency. The photons are indistinguishable, so only the number in each cell matters. Placing N identical quanta in g cells can be done in

  W = (N + g − 1)! / (N! (g − 1)!)

ways (stars and bars). Stirling's formula, ln n! ≈ n ln n − n for large n, gives the entropy S = k ln W in the form

  S / k ≈ (N + g) ln(N + g) − N ln N − g ln g.

Per cell, with the mean occupation n̄ = N/g, this is

  s(n̄) = S/(gk) = (n̄ + 1) ln(n̄ + 1) − n̄ ln n̄.

The total energy is E = N hν = g n̄ hν. The equilibrium temperature is fixed by dS/dE = 1/T, so

  (k/hν) ds/dn̄ = 1/T, that is, ds/dn̄ = ln[(n̄ + 1)/n̄] = hν/(kT) = x.

Solving for n̄ gives the mean number of photons in a mode of frequency ν:

  n̄(ν, T) = 1/(e^x − 1),  x = hν/(kT).

This is the Bose–Einstein occupation, derived from the count and not assumed. It rests on A14d.1: photons are a gas with no conserved number, so no chemical potential enters the count.

Planck's 1900 counting had the same combinatorial form, for energy elements hν shared among oscillators (Planck 1900; this note did not read it). The difference Bose's paper makes is in what is counted: the quanta are photons, indistinguishable and placed in phase cells of h³, with no oscillator model. The occupation follows from the photon count alone, and the Planck law follows from it with the mode count above.

## Planck's law

Multiply the mode count by the energy per photon and by the occupation:

  u(ν, T) = (8πν²/c³) · hν · n̄ = (8πhν³/c³) / (e^x − 1).

Planck proposed this law in 1900 and published its derivation in 1901: "Über das Gesetz der Energieverteilung im Normalspectrum", Ann. Phys. 309, 553–563 (Crossref record checked; the issue is 3 in Crossref's record, where the owner's note gives 4). The two limits are checks.

- Low frequency, x → 0. Expanding e^x − 1 gives n̄ = 1/x − 1/2 + x/12 − …, so u → (8πν²/c³)(kT − hν/2 + …). The leading term is Rayleigh–Jeans, Tier 12's equipartition. The term −hν/2 is the Bose correction, and the difference n̄ − (1/x − 1/2) lies between 0 and x/12 for x > 0, the bound the test uses.
- High frequency, x → ∞. u → (8πhν³/c³) e^(−x): the exponential cutoff that the classical count does not have.

## Wien's peak

The peak of u in ν solves du/dν = 0. Write u = (8πh/c³) ν³/(e^x − 1) with x = hν/kT. Differentiating,

  3(e^x − 1) = x e^x, so 3(1 − e^(−x)) = x.

Its root is x* = 2.821439372122… This root is a number, and it fixes the peak in frequency at ν_peak = x* kT/h = 2.821439 kT/h. Newton's method on f(x) = 3(1 − e^(−x)) − x, with f′(x) = 3e^(−x) − 1, starting from x = 3, converges to it in a handful of steps; the engine stops when a step is below 10⁻¹⁵ and gives the root's range from the residual.

The peak in wavelength is a different point of the same spectrum. Because u(λ) = u(ν) c/λ², the peak of u per unit wavelength lies at λT = 2.8977719 × 10⁻³ m K (Wien's displacement law, CODATA value as recalled; unchecked here). At 2.72548 K that wavelength is 1.0632 mm, a frequency of 281.97 GHz, not 160.23 GHz. Each spectrum has one peak in its own variable, and the two differ because the density is taken per unit frequency or per unit wavelength.

## Stefan–Boltzmann: the total energy density

Integrate Planck's law over all frequencies, and substitute x = hν/(kT):

  ∫₀^∞ u dν = (8πk⁴T⁴ / (h³c³)) ∫₀^∞ x³ / (e^x − 1) dx.

Expand 1/(e^x − 1) = Σ_{m≥1} e^(−mx), for x > 0. Each term integrates to ∫₀^∞ x³ e^(−mx) dx = 6/m⁴, so the integral is

  6 Σ_{m≥1} 1/m⁴ = 6 ζ(4) = 6 π⁴/90 = π⁴/15.

Therefore the total is aT⁴ with

  a = (8π/ (h³c³)) k⁴ · π⁴/15 = 8π⁵k⁴ / (15 h³ c³) ≈ 7.5657 × 10⁻¹⁶ J m⁻³ K⁻⁴.

The energy flux from a black surface is σ = ac/4 = 2π⁵k⁴/(15h³c²), which evaluates to 5.670374 × 10⁻⁸ W m⁻² K⁻⁴, the Stefan–Boltzmann constant as the 2019 SI fixes its inputs. The mean energy per photon is π⁴/(30 ζ(3)) kT = 2.7012 kT, and the number density is n = (2ζ(3)/π²)(kT/ħc)³.

The engine computes ∫ u dν by Simpson's rule, with 4000 panels from 0 to 60 kT/h (the part beyond x = 60 is below 2 × 10⁻²¹ of the total). Its error is estimated by Richardson's rule as |S_N − S_(N/2)|/15. The two agree: the sum differs from a T⁴ by 5.4 × 10⁻²⁴ J/m³, the Richardson estimate, and the relative error is 1.3 × 10⁻¹⁰.

## The numbers at 2.72548 K

The temperature is COBE FIRAS's, T = 2.72548 ± 0.00057 K (Fixsen 2009), with the range at three standard uncertainties (A0.40).

- kT/h = 56.7898 GHz; the peak root is x* = 2.821439.
- ν_peak = 160.229 GHz, σ = 0.034 GHz, range 160.128 to 160.329 GHz.
- The Rayleigh–Jeans density at ν_peak is 5.6 times Planck's (x/(e^x − 1) = 0.1786 at the peak).
- a T⁴ = 4.1747 × 10⁻¹⁴ J/m³, range 4.1642 to 4.1852 × 10⁻¹⁴ J/m³.
- The photon number density is 4.107 × 10⁸ m⁻³, which is 411 cm⁻³.
- The Rayleigh–Jeans energy below 1 THz is 1.170 × 10⁻¹¹ J/m³, 280 times a T⁴.

The FIRAS spectrum has 43 points. This tier does not fit them, and the record holds the temperature only (`simulation/datasets/firas.py`).

## Fermions and the white dwarf

Trigger, in Tier 14d's vocabulary: Sirius B packs 1.018 ± 0.011 M_sun (Bond et al. 2017) into a radius of 0.008098 R_sun,
about the size of the Earth. A Maxwell-Boltzmann gas at a white dwarf's core temperature (a model value, 1e7 K) has a
pressure of 1.12e20 Pa, and gravity demands a mean pressure of 1.30e22 Pa: the classical gas is short by a factor 115,
and would need 1.2e9 K to hold the star up. The Fermi gas's degeneracy pressure does not depend on the temperature:
at the star's mean density the non-relativistic formula gives 1.66e22 Pa, but there p_F = 1.12 m_e c, beyond that formula's expansion (it converges for p_F < m_e c, audit section 4.1); the exact pressure, Chandrasekhar's P(x) by Simpson's rule on (8π/3h³)∫p³v dp (an estimate; its sum with half the panels differs by 1.4 × 10⁻¹⁴), is 1.216 × 10²² Pa, 0.938 of the demand, the same order (the demand is a uniform sphere's, itself a model, audit D3).

The derivation is in the docstring of `engine/tier14d_statistics/fermions.py`. Electrons are spin-1/2: two per cell
h³ in momentum space, so n = 8π p_F³ / (3h³) and p_F = ħ(3π²n)^(1/3). The pressure integral P = (8π / 3h³) ∫ p³ v dp
with v = pc²/E gives P = (2/5) n E_F in the non-relativistic limit, P_NR = (3π²)^(2/3) ħ² n^(5/3) / (5 m_e), and
P = n p_F c / 4 in the ultra-relativistic limit. The test of the closed forms is Simpson's rule on the integral.

Chandrasekhar's limit is the n = 3 polytrope's mass, M = 4π ω₃ (K / πG)^(3/2) with the ultra-relativistic K. The constant
ω₃ = −ξ₁² θ'(ξ₁) is integrated in `lane_emden.py` (RK4, step 1e-3, bisection at the surface): ξ₁ = 6.896849 and
ω₃ = 2.018236, against Chandrasekhar's table 6.89685 and 2.01824 (1939). The mass per electron is μ_e m_u, with μ_e = 2
and m_u = 1.66054 × 10⁻²⁷ kg the atomic mass unit (A14d.2): a carbon and oxygen core has 2 m_u per electron to within 3
parts in 10⁴, since ¹²C holds 12 u for six electrons. The limit is M_Ch = 1.456298 M_sun, and Sirius B, at 0.699 of it,
is below it. As a comparison only: taking the hydrogen atom's mass, m_H = 1.00782503 u, for the mass per electron
gives 1.43377 M_sun. M_Ch scales as the inverse square of the mass per
electron, and (m_H / m_u)² = 1.0157 moves it by 1.5 per cent. The hydrogen mass is not the mass per electron of a carbon
and oxygen core; the literature's 1.44 is not derived here (audit D13).

The non-relativistic n = 3/2 polytrope gives R = 0.012687 R_sun for 1.018 M_sun, 1.567 times the measured radius. A
polytrope's radius for a given mass is set by its equation of state, and the electrons of a star this heavy have
p_F ≈ m_e c, so the non-relativistic pressure overstates the pressure at a given density and the star is more compact
than the estimate. At the mean density p_F = 1.12 m_e c, and more at the centre, so the
non-relativistic polytrope is applied outside its range and is expected to fail. No verdict is set beside the measured
radius: where the expansion has broken down the comparison has no meaning (DATA.md), and the 1.567 is the size of
the failure, a model's estimate. The lesson is the failure's cause. The direction of the correction is known: as p_F grows past
m_e c the pressure goes from n^(5/3) towards n^(4/3), the star contracts, and at M_Ch the radius goes to zero. The
test asserts only that the estimate lies within a factor of two of the measurement; a model with the full
relativistic pressure is open work.

A14d.2: zero-temperature degenerate electrons, with the ions supplying the mass. Its check is on the line of
`degeneracy_pressure_nonrelativistic`: a temperature with kT above 1e-2 of the Fermi energy raises an error. At
1e7 K the ratio is 3e-3 at the star's density, so the check passes for a white dwarf's core.

Literature: Chandrasekhar, S. (1931), "The Maximum Mass of Ideal White Dwarfs", ApJ 74, 81 (Crossref
10.1086/143324, checked 2026-10-12). Chandrasekhar, S. (1939), "An Introduction to the Study of Stellar Structure",
chapter IV, table of ω_n (book; not checked against a catalogue). Bond, H. E. et al. (2017), ApJ 840, 70
(Crossref 10.3847/1538-4357/aa6af8; arXiv:1703.10625). Fermi (1926) and Dirac (1926), on the statistics of electrons,
and Lane (1870) and Emden (1907), on the polytrope, are cited by their titles and not checked against Crossref.

## Re-openings (owner ruling note 125)

1. Saha's equation (S), the partition function's cut (A19.3) and the neutral fraction (N) moved here from
   `engine/tier19_stars/saha.py` in a logged re-opening of this tier. Tier 19 imports them from here, and Tier 18c will. The
   A19.3 entry moved with its id and its checks; its paths now name `engine.tier14d_statistics.saha`, and its tests stay
   in `tests/test_tier19_saha.py`.
2. The Balmer functions (Boltzmann's n = 2 share, the Balmer share and its peak) and Payne's abundances, which came with
   the move, return to Tier 19 (its re-opening 2): they are a star's, and this tier keeps the law alone.

## Assumptions

A14d.2: zero-temperature degenerate electrons, the ions supplying the mass. The check is on the line of
`degeneracy_pressure_nonrelativistic`, which refuses a temperature with kT above 1e-2 of the Fermi energy.

A14d.1: an ideal photon gas in equilibrium, with no chemical potential. Photons do not interact, and their number is not conserved, so the count of Bose's section has no chemical-potential term. The check is on the line of `bose_einstein_occupation`, which raises an error for any nonzero μ.

## Sources

| Source | Status | Used for |
|---|---|---|
| Fixsen, ApJ 707, 916–920 (2009), doi:10.1088/0004-637X/707/2/916; arXiv:0911.1955 | Crossref and the arXiv abstract read, 2026-10-12 | T = 2.72548 ± 0.00057 K |
| Bose, Z. Phys. 26, 178–181 (1924), "Plancks Gesetz und Lichtquantenhypothese", doi:10.1007/BF01327326 | Crossref record checked; text not read | the photon count and the occupation |
| Planck, Ann. Phys. 309, 553–563 (1901), "Über das Gesetz der Energieverteilung im Normalspectrum", doi:10.1002/andp.19013090310 | Crossref record checked (issue 3; the owner's note gives 4); text not read | the law |
| Rayleigh (1900), Jeans (1905) | not checked | equipartition in the cavity |
| Planck (1900), Verh. Dtsch. Phys. Ges. 2 | not checked | the 1900 counting |
| Wien's displacement constant, 2.8977719 × 10⁻³ m K | CODATA value as recalled; not checked | the wavelength peak |
| Susskind, *The Theoretical Minimum*, statistical mechanics (the spec's Literature Map, Tiers 10 to 13) | lecture numbers not checked | the counting of states in Tier 12's terms |

The spec's Literature Map has no entry for quantum statistics, so the lecture cite that CLAUDE.md rule 7 asks for is open: a source for Bose's counting in lecture form needs choosing, and the owner should choose it.

## Presets

[The black body at FIRAS's temperature](preset:BLACK_BODY_FIRAS) runs Planck's spectrum at 2.72548 K beside Rayleigh and Jeans's line: the peak at 160.229 GHz, with its range, and the total energy density 4.1747 × 10⁻¹⁴ J/m³, with its range. Its numbers are in its explainer.

[Sirius B held up by degenerate electrons](preset:SIRIUS_B_DEGENERATE) sets the classical gas at 10⁷ K, 115 times too weak, beside the degenerate pressure, 0.938 of the demand by the exact P(x). It shows Chandrasekhar's limit, 1.456 solar masses, the mass lying 39.8 σ below it, and the non-relativistic radius, 1.567 times the measured one, with no verdict (the expansion has broken down). Its numbers are in its explainer.

## Slice 7 (14d.2): Bose–Einstein condensation of atoms

Photons are not conserved, so their chemical potential is zero (A14d.1). Atoms are conserved. In a box of volume V,
with n the number density and λ_T = h / √(2π m k T), the mean occupations of the free states must add to N:

  n λ_T³ = g_{3/2}(z),   g_{3/2}(z) = Σ_{k≥1} z^k / k^{3/2},   z = e^{μ/kT}.

Since g_{3/2}(1) = ζ(3/2), the excited states at μ ≤ 0 hold at most ζ(3/2) per cell of λ_T³. Above that density the
counting has no root (the trigger, `tests/test_tier14d_condensation.py`), and the rest of the atoms form the
condensate in the ground state. The critical temperature is where n λ_T³ = ζ(3/2):

  k T_c = (2π ħ² / m) (n / ζ(3/2))^{2/3},   N_0/N = 1 − (T/T_c)^{3/2} below T_c.

In an isotropic harmonic trap of mean angular frequency ω̄ the density of states is E²/(2(ħω̄)³), and the excited
atoms at μ = 0 number (kT/ħω̄)³ ζ(3). Hence

  k T_c = ħω̄ (N/ζ(3))^{1/3},   N_0/N = 1 − (T/T_c)³ below T_c.

Both critical temperatures are computed from the zeta enclosures of `engine/tier14d_statistics/zeta.py`. ζ(3/2) lies in
[2.6123753328, 2.6123753645] (width 3.2 × 10⁻⁸, 1e5 terms; the integral-test tail bounds the rest), and ζ(3) in
[1.2020569027, 1.2020569037] (width 1.0 × 10⁻⁹, 1e3 terms). The rounding of the partial sum is bounded by (N+3)u(1.01)
relative, u = 2⁻⁵³, and the tails by 4u each, outward.

The numbers, as computed: For ⁸⁷Rb (mass 86.909180529(6) u, read from the AME 2020 row of the saved table, with 3σ carried) at
n = 10²⁰ m⁻³, T_c = 398.33069 nK, with range 398.330689 to 398.330694 nK (width 1 × 10⁻⁸ relative). At half T_c the box's condensate
fraction is 0.6464466094 (range 0.6464466073 to 0.6464466116). For 10⁵ atoms at ω̄ = 2π × 100 Hz, T_c = 209.5 nK, and
the trap fraction at T = T_c/2 is 0.875 exactly. The ratio ħω̄/kT_c is 0.0225 there, below the derived bound of A14d.4.

Not yet: The Anderson et al. 1995 comparison (⁸⁷Rb, T_c near 170 nK, Science 269, 198, DOI 10.1126/science.269.5221.198):
its figures are to read from the paper, and no record holds them, so the comparison waits for the next sprint. The
finite-size shift of T_c in a trap (the next order, of order N^(-2/3) ln N, estimated, with its coefficient to read from Ketterle and van Druten 1996,
Phys. Rev. A 54, 656). Davis et al. 1995 (sodium) also to read. The Bose function above z = 0.99. The Scene, presets
and the explainers.

Sources: Einstein, Sitzungsberichte der Preussischen Akademie, 1924 and 1925; Bose, Z. Phys. 26, 178 (1924); Pathria
and Beale, Statistical Mechanics, 3rd ed., section 7.2 (the box and the trap); Maclaurin's integral test (Treatise
of Fluxions, 1742), used for the tails of zeta.py.

### Slice 7, second sprint: the trap's finite-size shift and the derived bound

The trap's leading-order T_c has a model error, the first correction of its level sum. Expanding
N_ex(t) = Σ_{n≥1} (n+1)(n+2)/2 / (e^{n/t} − 1) for large t = kT/ħω̄ gives ζ(3) t³ + (3/2) ζ(2) t² + O(t ln t). Solving
N = N_ex(t_c) to first order in the second term yields

  ΔT_c / T_c = −(ζ(2) / (2 ζ(3)^{2/3})) N^{−1/3} = −0.727504 N^{−1/3}  (Grossmann and Holthaus 1995; Dalfovo et al. 1999,
  eq. 21, to read),

which is the carried model error (`trap_model_error`, with its range from the two enclosures). The first omitted term
of N_ex is relatively (3ζ(2)/(2ζ(3))) ħω̄/kT, so the expansion breaks down where ħω̄/kT_c reaches 2ζ(3)/(3ζ(2)) = 0.4872;
A14d.4 refuses at that derived bound and at no other.

The exact discrete sum, solved by bisection (`critical_temperature_trap_discrete`), gives at N = 10⁵ and 100 Hz:
T_c(leading) = 209.5066 nK, the model error 3.2837 nK, and T_c(discrete) = 206.1672 nK. The discrete shift is
−3.3394 nK, so the next order is 0.0557 nK, about 1.7 per cent of the shift, which the test checks against the carried
error. At N = 11 the leading-order ratio is 0.478, the last admitted size.

Anderson et al. 1995 remains to read: the Science page returned HTTP 403 to the reader, so no figure from it is recorded.

### Slice 7, third sprint: the presets of the Bose gas

Two calculator presets, in the pattern of Tier 14d's first two (one body at rest, a one-second horizon, the numbers from the
closed forms), are registered in `simulation/presets/tier14d_statistics.py`. Their explainers are
`BOSE_CONDENSATE_RB87_BOX` (a box of 87Rb through T_c, its condensate fraction at four temperatures, with the mass from the
AME 2020 row) and `BOSE_TRAP_FINITE_SIZE` (100000 atoms in a 100 Hz trap: the leading T_c, its model error, the exact level
sum, and the fractions). Each number in an explainer is the engine's, and the tests recompute them.

The historical apparatus, Anderson et al. (1995), is not yet a preset. Its atom number, trap frequencies and T_c are to read
from the paper or from an account of its run. The Cornell and Wieman lecture (Rev. Mod. Phys. 74, 875, 2002) and the Ketterle
lecture were sought, and neither was reached through the open sources of this session.

The two presets are [the box of 87Rb through its condensation](preset:BOSE_CONDENSATE_RB87_BOX), with its condensate fraction at four temperatures, and [a trap of 100000 atoms and the shift its size makes](preset:BOSE_TRAP_FINITE_SIZE), with the leading order, its model error and the exact level sum.
