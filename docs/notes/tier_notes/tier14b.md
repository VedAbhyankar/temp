# Tier 14b: the atom

## The trigger

The classical electron of Tier 11c spirals into the proton in about 1.6 x $10^{-11}$ s
(`tests/test_tier11c_classical_atom.py`, kept as a strict xfail: the record of the failure). A
standing wave has a lowest energy, so a bound electron keeps a finite radius. Tier 14b's test is
`tests/test_tier14b_atom.py`: the ground state's <r> = 1.5 a0, and levels 1, 2, 3 against
-1/(2$n^2$) hartree.

## The radial equation

For $l = 0$ in atomic units (hbar = $m_e = e = 1$, lengths in bohr radii, energies in hartree), with
$u = r R$:


$$
u'' = [-2/r - 2 \text{eps}] u, u(0) = 0, u(r) -> 0 \text{as} r -> \text{infinity}.
$$


The Frobenius start $u = r - r^2$ + (1 - eps) $r^3 / 3$ + ... follows from the equation's Taylor
series. Literature: Schrodinger, Phys. Rev. 28, 1049 (1926); MIT 8.04 Spring 2013 (Adams),
hydrogen lectures.

## Numerov's method and its error

With $f(r) = -2/r - 2$ eps, the Numerov step is


$$
u_{j+1} (1 - h^2 f_{j+1} / 12) = 2 u_j (1 + 5 h^2 f_j / 12) - u_{j-1} (1 - h^2 f_{j-1} / 12).
$$


Its local error is O($h^6$), its global error O($h^4$). The first step, $j = 1$, needs $u_0$ (1 - $h^2$ $f_0 / 12$) with
$u_0 = 0$ and $f_0$ infinite at the origin; its limit is $u_0$ - $(h^2/12)(f u)_0 = 2$ $h^2/12$, since $(f u)_0 = u'$'$(0) = -2$
from the Frobenius series $u = r - r^2$ + .... Taken as zero, the term costs two orders: the branch's first runs had
that defect and converged at order 2 (audit D1, `docs/notes/rigor/archive/tier14b_audit.md`). With it, the ground state's error is
-1.5e-9 hartree at $h = 0.02$ and -9.8e-11 at $h = 0.01$, a ratio of 15.2, the order 4 the method claims. Literature: Numerov, Mon. Not. R. Astron. Soc.
84, 592 (1924); Numerov's method is in Press et al., Numerical Recipes, section 17.4 (verify the
section number).

## Shooting and its error

The outward solution's value at $r_{\max}$, u(r_max; eps), is a rational function of eps at each grid point (each
step divides by 1 - $h^2$ f_{j+1}/12), continuous where those divisors stay positive. A sign change on [a, b] then
holds a root of the discrete problem, at that h, with a wall at $r_{\max}$. That root is not the eigenvalue of the radial
equation on the half line, and the signs are those of floats with no rounding bound, so the interval the scan returns
is no proven enclosure of the level (audit D2). The level is fixed by the nodes (Sturm oscillation): the level with
n - 1 nodes is the n-th, so the interval's ends have n - 1 and n nodes. Bisection on the sign narrows it to 1e-11
hartree.

Declared error: the bracket's final width plus |E(h/2) - E(h)|, the difference of the runs at h =
0.005 bohr and h/2. This is an estimate: in the asymptotic regime of a method of order
p >= 1 the finer run's error is about the difference divided by $2^p$ - 1, below the difference itself,
but nothing here proves the grid is in that regime. At $h = 0.005$ the grid's error is below the bisection's width,
so the declared error is the width, 9.3e-12 hartree, and the true errors lie within it (4.7e-12 at level 1). The
value and its declared error are a labelled estimate (`Eigen.estimate`).

## Results (h = 0.005 bohr, r_max = 60 bohr)

| level | computed (hartree) | -1/(2$n^2$) | declared error | eV | -13.6/$n^2$ eV |
|---|---|---|---|---|---|
| 1 | -0.5000000000 | -0.5 | 9.3e-12 | -13.60569 | -13.6 |
| 2 | -0.1250000000 | -0.125 | 9.3e-12 | -3.40142 | -3.4 |
| 3 | -0.0555555556 | -0.0555556 | 9.3e-12 | -1.51174 | -1.5111 |

Every figure in the table is an estimate computed in floats. The ground state's <r> = 1.50000 a0 (the wave is matched at 5 bohr so the growing tail stays out
of the normalisation).

## Conversion

The hartree in eV is CODATA 2018, $E_h = 27.211$ 386 245 988(53) eV (Tiesinga et al., Rev. Mod.
Phys. 93, 025010, 2021). 13.6 eV is the rounded Rydberg energy, $R_{\inf} h c = 13.605$ 693 eV, half the
hartree.

## The Balmer lines

With the run's levels eps_n (hartree, infinite nucleus), the reduced mass scales them by mu/$m_e$, mu/$m_e = 1/(1 + m_e/m_p)$, $m_p/m_e = 1836.152$ 673 43 (CODATA 2018, Rev. Mod. Phys. 93, 025010). The line from n to 2 has 1/lambda_vac = 2 $R_M$ (eps_n - eps_2), $R_M = R_{\inf}$ mu/$m_e$, $R_{\inf} = 10$ 973 731.568 160 $m^{-1}$ (CODATA 2018). Air: Edlen (1966), Metrologia 2, 71, as NIST ASD gives air wavelengths.
NIST comparison: the observed air wavelengths 656.279(3), 486.135(5) and 434.0472(6) nm are read from the record `BALMER_AIR` (`simulation/datasets/hydrogen_lines.py`), retrieved from the ASD on 2026-10-12 and saved with it. Residuals in wavenumbers, air, estimates: H-alpha -0.216, H-beta -0.126, H-gamma -0.201 cm^-1, the same to 0.001 cm^-1 as the exact levels -1/(2$n^2$) give, so the grid's share is below that; the rounding of the NIST values to 0.001 nm is about 0.02 to 0.05 cm^-1. The sign is the
one the fine structure gives: Dirac's correction binds level 2 more than level 3 (by about 0.09 to 0.46 cm^-1
over the 2s, 2p sublevels against 0.02 to 0.05 cm^-1 at $n = 3$, an estimate from E_nj = $E_n$ [1 + alpha^2/$n^2$
(n/(j + 1/2) - 3/4)]), so the measured lines lie above the Schrodinger ones. The 2p splitting is 0.366 cm^-1
(10.969 GHz). The remainder is the fine structure and the Lamb shift, which Tier 14b's Schrodinger levels do not
contain and Tier 16 supplies. Source cited for the comparison: NIST Atomic Spectra Database, version 5.12
(Kramida, Ralchenko, Reader and the NIST ASD Team, 2024), https://physics.nist.gov/asd; its help names Peck and
Reeder, J. Opt. Soc. Am. 62, 958 (1972), for the air conversion, which differs from Edlen's 1966 index by about
1e-8 in n - 1 in the visible (an estimate, 2e-4 cm^-1 here, to verify).

## 14b.2: levels for l > 0, the dipole rule, Lyman-alpha and the H-alpha components

Code: `physics/quantum/atom/radial_l.py` (the radial equation for any l, A14b.5), `selection.py` (the dipole rule
Delta l = +-1, A14b.6), `series.py` (the Schrodinger lines and the first omitted term, A14b.7); the l = 0 solver
`radial.py` is unchanged. Tests `tests/test_tier14b_l_levels.py` (the trigger, written first and failing on the missing
modules), `tests/test_tier14b_series.py`, `tests/test_tier14b_series_presets.py`. Presets `LYMAN_ALPHA_SCHRODINGER`,
`HALPHA_ALLOWED_COMPONENTS`, `HYDROGEN_LEVELS_BY_L` (`simulation/presets/tier14b_series.py`). Records
`HYDROGEN_SERIES` and `HALPHA_COMPONENTS` (`simulation/datasets/hydrogen_series.py`).

Failure that opened it: the run solved l = 0 alone and took every Balmer line from two s levels. The line 3s - 2s is
one of them; Delta l = 0 forbids it (audit 14b, D13).

Re-opening (commit 2 of this slice): the radial equation is solved for any l, by the Numerov step of radial.py with
f(r) = l(l+1)/r^2 - 2/r - 2 eps. The start is the Frobenius series at r = h and 2h (c1 = -1/(l+1), c2 = (-2 c1 -
2 eps)/(4 l + 6)). The level with n - l - 1 nodes is where the node count rises by one (Sturm), bisected to 1e-12
hartree. The box grows with n (25 n bohr), since the tail at the wall is exp(-kappa r_max), and the first version at
60 bohr was 1.3e-6 hartree out for n = 4 (measured, the step's own difference 1e-9 did not see it). With the box at
25 n the levels agree with -1/(2 n^2) to:

| n | l | eps (hartree) | error (hartree) |
|---|---|---|---|
| 2 | 0 | -0.1249999998 | 1.8e-10 |
| 2 | 1 | -0.1250000000 | 2.9e-13 |
| 3 | 0 | -0.0555555555 | 4.4e-11 |
| 3 | 1, 2 | -0.0555555556 | 2.3e-13 |
| 4 | 0 | -0.0312500000 | 1.7e-11 |
| 4 | 1, 2, 3 | -0.0312500000 | 2.9e-13 |

The l = 0 errors are larger; the cause is not isolated here. The labelled error of each level is the larger of the
step's difference and the wall's tail (`Level.estimate`).

The dipole rule (A14b.6): between n = 3 and n = 2 six pairs of levels exist. Three are allowed, 3s - 2p, 3p - 2s and
3d - 2p, and three forbidden, 3s - 2s, 3p - 2p and 3d - 2s. The spin enters no pair; with it the three allowed pairs
make the seven allowed components of NIST's table, four of them observed and three printed only as Ritz values, and the forbidden 2s - 3s M1 line is the eighth row of NIST's table.

Schrodinger lines (no spin, reduced mass R_M = 10 967 758.3 m^-1). Lyman-alpha, 1s - 2p: 121.568446 nm, vacuum. H-alpha,
3 - 2: 656.469606 nm vacuum, 656.288315 nm air.

Against NIST (`HYDROGEN_SERIES`, `HALPHA_COMPONENTS`):

- Lyman-alpha observed, 121.56699 nm with standard uncertainty 0.00020 nm (ASD, vacuum, raw table saved as
  `simulation/datasets/files/nist_asd_h_lyman_2026-10-19.tsv`, retrieved 2026-10-19): 7.28 sigma from the
  Schrodinger line, a disagreement. With the first omitted term, the Dirac alpha^2 shift of the 1s - 2p centre,
  1.247 cm^-1 = 0.00184 nm (A14b.7, a labelled estimate), in quadrature with the measured sigma: 0.79 sigma, agreement.
  The Dirac centre lies 0.27 cm^-1 (8 GHz) above the centre of NIST's Ritz doublet; that is the order of the 1s Lamb
  shift, which no record holds. The comparison is not closed beyond it.
- H-alpha: the eight classified components (four observed: rows 27, 30, 34 and 37; four printed only as the ASD's Ritz
  values from its fitted levels: rows 31, 32, 40 and 41) lie from 656.270970 to 656.290944 nm, a span of 0.020 nm, each with a printed
  standard uncertainty of 3 to 7 x 10^-6 nm. The Schrodinger line 656.288315 nm lies inside the span. Bare, the seven
  allowed components lie 449 to 5277 sigma from it. Carrying the first omitted term of the Schrodinger line for each
  component (its Dirac position from its n = 3 and n = 2 fine-structure levels, A14b.7, 0.001 to 0.017 nm) in
  quadrature with its NIST sigma, every component agrees: the separations are 1.00, 0.91, 1.04, 0.88, 0.99, 0.99 and
  0.86 sigma, in the order of the table. The fine structure is the model error. The residuals of the Dirac positions
  from NIST are the next term: 1.5e-3 nm for the 2s components and 4.6e-4 nm for the 2p-3s one (of the size of the
  Lamb shifts of the 2S and 3S levels, which the record holds only for 2S), and 2e-5 nm for the 3d ones.
- The H-alpha rows are taken from the ASD's table as saved on 2026-10-12 (`nist_asd_h_lines_2026-10-12.tsv`, rows 27
  to 41); the Lyman rows from the table saved on 2026-10-19.

Literature: Bethe, H. A. and Salpeter, E. E. (1957), Quantum Mechanics of One- and Two-Electron Atoms (the hydrogen
atom and its dipole selection rules); Dirac, P. A. M. (1928), Proc. Roy. Soc. A 117, 610 (the fine-structure
formula, the 1s - 2p shift); Sommerfeld (1916), the fine structure of the hydrogen lines; Numerov's method (Numerov
1924), as in radial.py; Kramida, Ralchenko, Reader and the NIST ASD Team (2024), NIST Atomic Spectra Database version
5.12, https://physics.nist.gov/asd, the lines queries of 2026-10-12 and 2026-10-19. The Dirac and Sommerfeld
references are cited from their standard statements and their text was not opened in this slice.

Open: the Lyman-alpha ASD values were read through the NIST query on 2026-10-19 and saved raw; the H-alpha values are
from the table saved on 2026-10-12, which the existing record reads (`BALMER_AIR`). The 1s Lamb shift is not in the
record; the residual 0.27 cm^-1 is the open item for Tier 16.

The presets of this tier that the sections above do not link, each a world to run: [The Balmer lines: the run's levels against NIST's air wavelengths](preset:BALMER_LINES); [Balmer's formula, 1885: one constant fits the lines to a tenth of a nanometre](preset:BALMER_1885); [The levels of hydrogen fall as 1 over n squared](preset:HYDROGEN_LEVELS_IN_N); [Mercury's 1s electron: the Schrodinger binding is 9 per cent too small](preset:MERCURY_1S); [Muonic hydrogen: a muon for the electron shrinks the atom 186 times](preset:MUONIC_HYDROGEN); [Lyman-alpha: the Schrodinger line against NIST, with and without its first omitted term](preset:LYMAN_ALPHA_SCHRODINGER); [H-alpha: the Schrodinger line against each allowed component](preset:HALPHA_ALLOWED_COMPONENTS); [The run's levels for every l below n, at the Coulomb values](preset:HYDROGEN_LEVELS_BY_L).

## Orbitals in three dimensions

The trigger. The radial function R_nl(r) depends on r alone. The density |R|^2 is the same in every direction, so
it cannot say where the electron of a 2p state is found: the density of 2p_z is zero on the plane z = 0 and has two
equal lobes on the z axis. The trigger test (`tests/test_tier14b_orbitals.py`) states exactly that.

The spherical harmonics (A14b.8). For integers l >= 0 and |m| <= l,

    Y_lm(theta, phi) = N_lm P_l^|m|(cos theta) e^{i m phi},   N_lm = sqrt((2l+1)/(4 pi) (l-|m|)!/(l+|m|)!),

with the Condon-Shortley phase (-1)^m in P_l^m (Condon and Shortley 1935, chapter 3). Derivation of P_l^m without
differentiation: P_m^m(x) = (-1)^m (2m-1)!! (1-x^2)^(m/2) from P_0 = 1 by the product rule on (x^2 - 1)^m; then
(k-m) P_k^m = (2k-1) x P_{k-1}^m - (k+m-1) P_{k-2}^m, Legendre's recurrence differentiated m times. On [0, pi],
sin theta >= 0, so (1-x^2)^(m/2) = sin^m theta, and the recurrence needs only sin and cos, which Tier 1's ranges give.
Y_{l,-m} = (-1)^m conj(Y_lm). The values are discs of complex_disc.py (M1), so each harmonic holds its exact value.

Normalisation and range. The integral over x in [-1, 1] of [P_l^m]^2 is 2 (l+m)!/((2l+1)(l-m)!), which with
dOmega = dx dphi gives int |Y_lm|^2 dOmega = 1. The addition theorem, sum over m of |Y_lm|^2 = (2l+1)/(4 pi), bounds
every |Y_lm| by sqrt((2l+1)/(4 pi)). Measured: the l <= 3 harmonics pass the addition theorem's check by their
enclosures at four angle pairs; the bound is the test `test_each_harmonic_is_bounded_by_its_addition_theorem_range`.

The ladder operators (M2). In units of hbar = 1, on the 2l+1 states |l, m> (index i = m + l):

    L+ |l,m> = sqrt(l(l+1) - m(m+1)) |l,m+1>,   L- |l,m> = sqrt(l(l+1) - m(m-1)) |l,m-1>,   L_z |l,m> = m |l,m>.

L+ and L- are Tier 14a `Operator`s, each entry a disc of the square root (Tier 0's `sqrt`). L^2 is built as
L_z^2 + (L+ L- + L- L+)/2 from `product` and `add_operators`, and the identities
[L+, L-] = 2 L_z, [L_z, L+] = L+ and L^2 = l(l+1) are checked as enclosures for l = 0 to 3. The check that L_z
and L^2 hold their eigenvalues is the identity itself, so no separate eigenvector computation is needed.

The full orbital. psi_nlm(r, theta, phi) = R_nl(r) Y_lm(theta, phi), with u = r R from `radial_l` at the level
eps = -1/(2 n^2). The eigenfunction is the outward Numerov solution matched at r_match = 2 n^2 bohr to the inward
solution from the wall, which decays into the forbidden region and is stable when stepped inward. The normalisation
is int u^2 dr = 1 by Simpson's rule on the grid (A14b.10). Normalisation of psi: int |psi|^2 dV = int u^2 dr times
int |Y|^2 dOmega = 1.

The real orbitals. p_x = sqrt(3/(4 pi)) sin theta cos phi, p_y = sqrt(3/(4 pi)) sin theta sin phi,
p_z = sqrt(3/(4 pi)) cos theta, and the d orbitals of the table in `REAL_ORBITALS`, each sqrt(2) Re or Im of Y_lm
with (-1)^m removed. They are combinations of +m and -m, so they are real and carry no phase.

The mean radius. <r> for level (n, l) is (a0/2)(3 n^2 - l(l+1)) (Bethe and Salpeter 1957, section 2), so
<r>_2p = (1/2)(12 - 2) a0 = 5 a0. Computed by the grid's Simpson sum of u^2 r, the value is 4.99999999999 a0,
within 8e-12 bohr of 5 a0. A three-dimensional check with the sphere's product rule gives unit norm and 5 a0 to the
tolerance of its test.

Passages from discrete to continuous. Three are named, each with its criterion and its error.

1. The sphere. The product rule (Gauss-Legendre in x = cos theta with 4 nodes, 8 uniform steps in phi, Davis and
   Rabinowitz 1984, section 2.7) replaces the integral. Criterion: for l <= 3 the integrand has x-degree at most 6,
   below 2 * 4 = 8, and phi-frequency at most 6, below 8, so the rule is exact in exact arithmetic. Measured: the
   worst |Gram - delta| over l <= 3 is 1.9e-15, and the carried float bound is at most 3.4e-14 (A14b.9).
2. The radial grid. Simpson's rule on the Numerov grid replaces int u^2 dr. Its error is estimated by the difference
   from the trapezoid sum, which for 2p is 1.1e-14 (A14b.10). The level itself is the labelled estimate of 14b.5 with
   error 1.4e-11 hartree.
3. The wave function between grid points is the linear interpolant of u / r, and below the first point
   R(r) = R(h)(r/h)^l, the leading power of the Frobenius series. The interpolation's error is O(h^2) of the grid's
   value; it does not enter the 2p checks above, which use the grid itself.

What is left. The H2+ molecular ion, the next sprint, uses the 1s orbitals of this module. The sandbox draws
|psi|^2 through `simulation/orbital_readings.py`; the presets and the explainer for the orbital clouds are not yet
written. The book's chapter on the hydrogen atom has no section on the spherical harmonics yet.

## H2+ by a linear combination of two 1s orbitals

The trigger is the one-proton run: the radial levels of Section 14b.5 hold one electron about one nucleus, so they cannot
say whether an electron shared between two protons is bound. The LCAO takes the gerade combination
psi = (phi_a + phi_b)/sqrt(2(1 + S)) of the 1s orbitals of exponent 1, and the closed forms (derived in elliptic
coordinates in physics/quantum/atom/h2plus.py) are

    S = e^{-R}(1 + R + R^2/3),   J = 1/R - e^{-2R}(1 + 1/R),   K = (1 + R) e^{-R}.

The one-electron Hamiltonian, with (T - 1/r_a) phi_a = -phi_a/2, gives H_aa = -1/2 - J and H_ab = -S/2 - K, so
E(R) = (H_aa + H_ab)/(1 + S) + 1/R. The minimum is by golden-section search to a width of 1e-9 bohr (A14b.12).

The quadrature that checks the three integrals is a passage from the integral over space to a sum (A14b.11): Simpson's
rule in mu with 400 and 800 intervals and 24 Gauss-Legendre nodes in nu. Its tolerance is the Richardson estimate
16/15 |S_400 - S_800|, and the tests check each closed form against it.

Figures, from the engine's run and the source's calculated values (Wind 1965, as quoted by the course notes of
web.ua.es, read 2026-10-20; the least count is the last printed digit, as the record states):

    LCAO minimum:        R_e = 2.4928305 a0, E = -0.5648310 hartree, D_e = 0.0648310 hartree = 1.764141 eV
    Wind 1965, calc.:    R_e = 1.9975 a0,    D_e = 0.1021 hartree = 2.778 eV
    model error:         R_e: +0.4953 a0 (+24.8 per cent); D_e: -0.03727 hartree = -1.014 eV (-36.5 per cent)

The gap is the single-exponent basis's error, the first omitted freedom being the variable exponent, whose size is not
computed here. The variational principle holds: the LCAO energy -0.56483 lies above -0.5 - 0.1021 = -0.6021 hartree.
The source's own experimental-derived D_e is 0.10262 hartree (2.7924 eV), 4.2e-4 hartree from its calculated 0.1021; the
record holds both, and the comparison uses the calculated one. No exact Born-Oppenheimer value with a stated
uncertainty was found in the sources read, so the exact comparison is stated with the least count only.

The 1s and 2p quadrature checks: the grid's <r> for 1s is 1.5000000084 a0 at h = 0.005 bohr, error 8.4e-9 a0, against the
Richardson estimate 8.354e-9 a0; the 2p mean radius's estimate is 2.9e-11 a0. Both are in the asymptotic range of the step.

What is left: the molecular ion's exact comparison awaits a source with the Born-Oppenheimer minimum and its uncertainty;
the energy's variable-exponent improvement (the Hylleraas or Coulson step) is a next model, and its value is left to that model.

## The Zeeman effect (14b.3)

The trigger. Tier 14b's Schrodinger levels contain no magnetic term. A uniform field B leaves each level's 2l + 1 states at
one energy, so no line of hydrogen splits. At one tesla the three m states of 2p part by mu_B B, and H-alpha splits into a
triplet. The tests in `tests/test_tier14b_zeeman.py` state both facts in 14b's vocabulary, and fail before the module
`physics/quantum/atom/zeeman.py` exists.

The normal effect. The vector potential of a uniform field is A = B x r / 2, and the Hamiltonian is (p + eA)^2 / 2 m_e
(minimal coupling). The first-order term is (e B / 2 m_e) L_z, so each state of orbital m_l is shifted by mu_B B m_l, with
mu_B = e hbar / 2 m_e. The shift of a transition is mu_B B (m_u - m_l) = mu_B B dm. The dipole's angular elements, computed
by the product rule of `angular.py` (4 Gauss points in cos theta, 8 steps in phi, exact for l <= 3), are nonzero only for
dm = 0, +-1 between the shells 3 and 2: fifteen pairs, nine from 3d to 2p, three from 3p to 2s and three from 3s to 2p. Their
l pairs are the allowed pairs of 14b.2 (A14b.15). So each component of H-alpha lies at -k, 0 or +k, with k = mu_B B / hc.
The step of the triplet in frequency is the Larmor frequency omega_L = e B / 2 m_e over 2 pi.

The bohr magneton is derived from the project's CODATA 2022 record, mu_B = e h / 4 pi m_e, with e and h exact and m_e
measured (relative standard uncertainty 3.07e-10). The derived value is 9.274010065738e-24 J/T, to be compared with NIST's
printed value (to read). The record holds no bohr magneton of its own.

The numbers at one tesla. The normal step is k = 46.686448 m^-1 = 0.46686448 cm^-1, with a relative uncertainty of 3.1e-10
from m_e. In vacuum wavelength at the Schrodinger H-alpha centre (656.4 nm, `series.py`), the step is lambda^2 k = 0.0201196
nm, and the span of the three components is 0.0402393 nm. The first omitted term, the nucleus's motion, reduces the step by the
factor g_L = 1 - m_e / m_p = 0.99945538, giving 0.46661021 cm^-1, so the omitted term is 2.5426e-4 cm^-1 (0.054 per cent).
The proton's orbital moment adds to the electron's, but is smaller by (m_e / m_p)^2, while the angular momentum grows by
1 + m_e / m_p; the atom's moment per unit of L is therefore (e / 2 m_e)(1 - m_e / m_p). The range of the normal effect
with its first omitted term is therefore 0.466610 to 0.466864 cm^-1.

The diamagnetic term. Its ratio to the normal shift of an |m| = 1 state is (B / B_0) <r^2> / 4 at most, with the atomic unit
of field B_0 = hbar / (e a0^2) = 2.35052e5 T (from the record; a0 = 5.29177e-11 m). The largest <r^2> of the levels with n <= 3
and m != 0 is that of 3p, 180 a0^2 by (n^2 / 2)(5 n^2 + 1 - 3 l (l + 1)), checked against the radial solve in the tests. The
ratio at one tesla is 1.9e-4 (an upper bound), and the one-per-cent limit refuses fields above about 52 T (A14b.13).

The spin is the model error of the normal effect (A14b.17). The electron's spin moment has g_s = 2 (1 + a_e) = 2.00231930436,
with a_e = 0.00115965218059 from Fan et al. (2023), the record of `records.py`. The normal effect takes g_L = 1 and no spin.
A level's anomaly is (g_J - 1) m_J mu_B B, where g_J is the Lande factor (Lande's formula, to read). The weak-field (Lande)
anomaly of the seven components is at most 0.80186 mu_B B for 2P_3/2 - 3D_3/2, which is 0.37436 cm^-1 at one tesla. That
weak-field figure is outside its own range at one tesla: the triplet step (0.4669 cm^-1) exceeds the 2P fine interval
(0.3658881 cm^-1, `balmer.py`), so the mixing of the levels by the field is not small, and the true pattern needs the
diagonalisation of spin-orbit and Zeeman together. That is Tier 16c's coupling, which this tier does not add. The
pattern is therefore stated as a size only.

Not in this tier: the nuclear spin and the proton's magnetic moment (absent from the Schrodinger levels, and the hyperfine
structure of 16 is not built here), the diamagnetic shifts of the levels as energies (the bound is the statement), and the
spin-orbit coupling.

History (to read). Zeeman's observation of the splitting of sodium's D lines in a field, published in 1896 and 1897, and
Lorentz's explanation of the normal triplet as the motion of charged particles in the field, from which he obtained the
ratio e/m. The figures of those papers are not recorded here; they are to be read from the originals or from an open
translation, and recorded then with their least counts (docs/guides/data.md).

Sources. CODATA 2022 (Mohr, Newell, Taylor and Tiesinga, Rev. Mod. Phys. 97, 025002, 2025), the records of
`physics/kinematics/records.py`; Fan, Myers, Sukra and Gabrielse (2023, Phys. Rev. Lett. 130, 071801), for a_e;
the Schrodinger and dipole rules as in 14b.2 above.

The Zeeman presets (14b.3, sprint 2). Three presets in the family: ZEEMAN_BASE_CASE (the 2p states at one tesla, with the
derived bohr magneton beside NIST's CODATA 2022 value), ZEEMAN_HALPHA_TRIPLET (the components and their polarisations) and
ZEEMAN_FIELD_SWEEP (0 to 5 T, the step linear in B, the breakdown at 0.78371 T where the step equals the 2P fine interval).

The bohr magneton against NIST. NIST's CODATA 2022 page for mu_B prints 9.274 010 0657(29) x 10^-24 J/T (read 2026-10-20,
`simulation/datasets/bohr_magneton.py`). The derived value, e h / 4 pi m_e from the record, is 9.274010065738 x 10^-24 J/T.
The difference is 3.8 x 10^-35 J/T, 0.013 of the printed standard uncertainty: they agree. The record of `records.py`
holds no bohr magneton of its own, so the derivation is the project's and the printed value is the check.

The polarisation. The angular strengths of the three Delta m in each sub-line are one third each (computed from the dipole
elements, `zeeman.polarisation_fractions`); the radial integrals are not computed, so the sub-lines' strengths against one
another are not stated.

Tier 11a: not re-opened. This slice changes no code of tier 11a, and the plan's entry for 11a is not taken.

## Orbitals, the Zeeman sweep and H2+: the presets

[The 1s cloud](preset:ORBITAL_1S) draws |ψ|² of the 1s state on a plane through the nucleus: a disc with no node, its density the same in every direction. [The 2p_z cloud](preset:ORBITAL_2PZ) has two lobes along the z axis with a node on the plane z = 0; [the 2p_x cloud](preset:ORBITAL_2PX) is the same pair turned onto the x axis, and [the 2p_y cloud](preset:ORBITAL_2PY) lies along y, so the xz-plane shows nothing. [The 3d_z2 cloud](preset:ORBITAL_3DZ2) has no radial node, its radial function's n − l − 1 being 0, and its angular part two cones. The orbital runs print only the position of their single body at the origin, so the clouds are the picture, drawn from the wave functions.

[H2+: two protons share one electron](preset:H2PLUS_LCAO) shows the LCAO energy of the two 1s orbitals against the separation of the protons; its run prints only the body's position at the origin. [Zeeman base case](preset:ZEEMAN_BASE_CASE) reads the Bohr magneton from the record, e h / 4π m_e = 9.27401e-24 against the CODATA 2022 value 9.27401e-24 ± 2.9e-33 (standard): 0.01σ, agrees. [H-alpha in one tesla](preset:ZEEMAN_HALPHA_TRIPLET) shows the normal triplet and its polarisations at one tesla, and [the field sweep from 0 to 5 T](preset:ZEEMAN_FIELD_SWEEP) shows the triplet's step linear in the field, with the breakdown to the Paschen-Back limit at the higher fields.

## Helium by a variational estimate (14b.4)

### The trigger

The one-electron atom of this tier holds one electron. Helium has two, and its ground-state energy has no value in the engine until the trial state holds both. The first estimate takes the product of two hydrogenic 1s orbitals of one exponent zeta, phi = zeta^{3/2} e^{-zeta r} / sqrt(pi), so Psi(1, 2) = phi(1) phi(2). Its energy in hartree, with the nucleus of charge Z at the origin, is a sum of three terms, derived in `physics/quantum/atom/helium.py`:

### The kinetic term

For one electron, nabla^2 phi = (zeta^2 - 2 zeta / r) phi, so <-(1/2) nabla^2> = -(1/2) zeta^2 + zeta <1/r>. With <1/r> = int 4 zeta^3 r^2 (1/r) e^{-2 zeta r} dr = zeta, one electron gives zeta^2 / 2 and two give zeta^2.
### The nuclear attraction

<-Z/r_1 - Z/r_2> = -2 Z zeta, since each electron's <1/r> = zeta.
### The repulsion

<1/r_12> = (5/8) zeta. Averaging 1/r_12 over the direction of r_2 at fixed r_1 gives 1/max(r_1, r_2). With f(r) = 4 zeta^3 r^2 e^{-2 zeta r}, which has unit integral, and Q(r) = int_0^r f = 1 - e^{-x}(1 + x + x^2/2) in x = 2 zeta r, the symmetry of the double integral gives J = 2 int g Q dr with g = f / r. In x, J = 2 zeta int_0^inf x e^{-x} Q dx, and the integral is 1 - 11/16 = 5/16, so J = (5/8) zeta.

So E(zeta) = zeta^2 - 2 Z zeta + (5/8) zeta. Its derivative 2 zeta - 2 Z + 5/8 vanishes at zeta = Z - 5/16. For helium that is zeta = 27/16, where E = -(27/16)^2 = -2.84765625 hartree, which is -77.4887 eV (CODATA's 27.211386245988 eV per hartree). Setting zeta = Z gives the first-order estimate -Z^2 + (5/8) Z = -2.75 hartree, -74.8313 eV. The minimum lies 0.0977 hartree below it.

### The variational principle

The trial energy is a Rayleigh quotient, so no zeta gives a value below the true ground energy. The tests check that the family's least value over a grid lies at the minimum, and that the model's energy lies above the measured total (below).

### The quadrature check of 5/8

The 5/8 is a passage from a sum to an integral, named as A14b.20. The outer Simpson sum runs over [0, 60 / (2 zeta)] in 400 intervals, and the enclosed charge is a Simpson sum in 200. Its criterion is the step: 0.15 in x. Its model error is the Richardson estimate, |V_h - V_2h| / 15 for the outer sum and (16/15) |V_m - V_m/2| for the inner, a labelled estimate of order h^4 and not a proven bound. At zeta = 1, J = 0.6249995021, a deviation of -5.0e-7 from 5/8, against an estimate of 1.8e-6. At zeta = 27/16, J = 1.0546866598, a deviation of -8.4e-7, against 3.1e-6. The estimate is conservative at these steps, and on halving them it falls by about 33, faster than h^4. The test holds the deviation to the estimate and asserts only a fall of at least h^3.

### Against NIST

The first and second ionisation energies, read from NIST's Atomic Spectra Database ionisation page for helium on 2026-10-20 (`simulation/datasets/helium.py`):

| Quantity | Value (eV) | Standard uncertainty (eV) | Reference code |
| --- | --- | --- | --- |
| He I, first ionisation | 24.587389011 | 0.000000025 | L17714 |
| He II, second ionisation | 54.4177655282 | 0.0000000010 | L19200 |
| Total binding, IE1 + IE2 | 79.0051545 | 0.000000025 | sum |

The model's binding, -E(27/16) = 77.48867 eV, lies below the measured 79.00515 eV. The variational principle bounds the ground energy of the model's own Hamiltonian, with the nucleus fixed and no relativity; the measured sum also holds the recoil and relativistic terms, so the comparison is of two Hamiltonians, and the order holds here with a margin of 1.5 eV. The gap, 1.51648 eV, is the model error, labelled: it is the electrons' correlation, which a product of orbitals leaves out, together with the terms of the recoil and the relativity that the infinite-mass model does not contain. This note does not split the gap among them. Its size against the measured sum, 1.9 per cent, is recorded as the first omitted freedom's error, and no tolerance is chosen for it. The CRC Handbook's values of 24.58738 and 54.41776 eV, as the Wikipedia data page reports them, agree with NIST's to the digits printed there.

### Citations

The derivation above is the reference for the three terms. Szabo and Ostlund's chapter 2 is not read and is not cited here; it is in `docs/project/sources/TO_READ.md`.
