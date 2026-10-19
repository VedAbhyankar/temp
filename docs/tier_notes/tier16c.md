# Tier 16c: the Wigner rotation, Thomas precession and the spin-orbit term with the Thomas half

Phase A, slice 11 (`docs/plans/phase_a_rest.md`). Packages: `engine/tier16c_thomas/` (groups.py, wigner.py,
thomas.py, spin_orbit.py, assumptions.py). Tests: `tests/test_tier16c_*.py`.

## Trigger

An electron's spin in hydrogen precesses, in its rest frame, under the magnetic field it sees, (v/c) x E. Tier 13b's
boosts joined with Tier 14c's spins in a plain sum give the 2P spin-orbit splitting twice the measured doublet. The
trigger test (`tests/test_tier16c_trigger.py`) was written first and failed at collection.

## Literature

- Thomas, L. H. (1926), Nature 117, 514: the precession of the electron's axis. To read; no statement of it here is
  taken from that paper.
- Jackson, J. D., Classical Electrodynamics, its section on Thomas precession. To read.
- Dirac, P. A. M. (1928), the levels of the one-electron atom, and Sommerfeld (1916), as cited in Tier 16b.
- Eides, M. I., Grotch, H., Shelyuto, V. A. (2001), Phys. Rep. 342, 63, as cited in Tier 16b (the recoil and QED
  scales).
- Kramida, A. et al., NIST Atomic Spectra Database, H I (2024), through the record `HYDROGEN_LEVELS`, and Lundeen and
  Pipkin (1981) for the Lamb shift, as Tier 16b reads them.
- Higham, N. J., Accuracy and Stability of Numerical Algorithms, its chapter 3 (the bound on a product's rounding). To
  read.

## The Wigner rotation (A16c.1)

Two boosts, by beta1 and then beta2, compose to the Lorentz matrix L = B(beta2) B(beta1). Every L with a positive
time-time entry factors as L = B(beta) R, a boost times a rotation of space. The first column of L is gamma (1, -beta)
in 13b's passive convention (13b's `Boost` describes the frame that moves at v, so its time-space entries carry a
minus sign); that gives beta, and R = B(beta)^-1 L.

The angle of R comes from its trace and antisymmetric part, `atan2(|w|/2, (tr R - 1)/2)`, with
w = (R_32 - R_23, R_13 - R_31, R_21 - R_12). The atan2 form has no cancellation near zero angle.

For perpendicular boosts with gamma_i = 1/sqrt(1 - beta_i^2):

    cos theta = (gamma1 + gamma2) / (1 + gamma1 gamma2),
    tan(theta/2) = gamma1 beta1 gamma2 beta2 / ((gamma1 + 1)(gamma2 + 1)).

The second follows from 1 - cos and 1 + cos, which factor as (gamma1 - 1)(gamma2 - 1) and (gamma1 + 1)(gamma2 + 1)
over (1 + gamma1 gamma2), together with (gamma - 1)/(gamma + 1) = gamma^2 beta^2/(gamma + 1)^2. Its range is proved:
gamma beta = sqrt(gamma^2 - 1) < gamma + 1, so tan(theta/2) < 1 and 0 <= theta < pi/2.

At beta1 = beta2 = 0.6 (gamma = 5/4), tan(theta/2) = (0.75)^2 / (9/4)^2 = (9/16)/(81/16) = 1/9, so

    theta = 2 arctan(1/9) = 0.221314 rad = 12.68 degrees.

The matrix product and the closed form agree to 1e-9 for four pairs (the tests). Tier 13b's `Boost.four_vector`
agrees with `boost(beta)` at beta = 0.6 to 1e-12 in the tests.

## Thomas precession (A16c.2)

    omega_T = (gamma^2/(gamma + 1)) (a x v)/c^2.

Derivation, as the limit of the Wigner angle over an infinitesimal step (thomas.py, the module docstring):

1. For a perpendicular to v, the four-acceleration has magnitude gamma^2 a, so the rest-frame velocity changes by
   delta w = gamma^2 a dtau = gamma a dt over a lab step dt.
2. The Wigner angle of boosts by beta and then epsilon = delta w / c (epsilon << 1) is
   theta -> gamma beta epsilon/(gamma + 1).
3. Dividing by dt gives omega_T = (gamma beta/(gamma + 1)) (gamma a/c) = (gamma^2/(gamma + 1)) (v a)/c^2.
4. Only the part of a perpendicular to v turns the frame (collinear boosts compose to a pure boost), so a enters as
   a x v. The sign of the axis is the standard convention; its check against Thomas 1926 is to read.

At gamma -> 1 the factor is 1/2 (the Thomas half). At beta = 0.6 it is 25/36 = 0.694444. The factor increases with
gamma, so it is at least 1/2 at every speed, with no subtraction of nearly equal numbers (gamma - 1 is not formed).

The test `test_the_thomas_rate_is_the_limit_of_the_wigner_angle_per_unit_time` checks the derivation's last line
against the closed form of the Wigner angle at a finite small step, to 1e-6.

## The spin-orbit term with the Thomas half (A16c.2, A16c.3)

    H_so = f (alpha hbar c / (m^2 c^2)) <1/r^3> L.S,    f = (g_s - 1)/2 with Thomas precession, g_s/2 without.

The moment's own term g_s/2 = 1 and the Thomas precession's -1/2 make f = 1/2 with g_s = 2 (Dirac). A plain sum of
boosts and spins keeps g_s/2 alone, f = 1, which is the factor 2 of the trigger.

For l = 1: L.S = (hbar^2/2)[j(j+1) - 2 - 3/4] gives hbar^2/2 for j = 3/2 and -hbar^2 for j = 1/2, a difference of
3 hbar^2/2. The 2p radial function R_21 = (1/sqrt 24) a^(-3/2) (r/a) e^(-r/2a) gives <1/r^3> = (1/24) a^-3, which is the
closed form 1/(n^3 a^3 l(l + 1/2)(l + 1)) at n = 2, l = 1. The test integrates R_21^2 / r numerically.

With a = hbar/(mu alpha c) and the reduced mass mu (A16b.1), the doublet is

    2P3/2 - 2P1/2 = f alpha^4 mu c^2 / (2 n^3),  at n = 2: f alpha^4 mu c^2 / 16.

With the Thomas half this is alpha^4 mu c^2 / 32 = 0.365030 cm^-1, Dirac's leading order (Tier 16b). The plain sum gives
0.730060 cm^-1. The electron's anomaly enters as Tier 16b takes it (16b's `anomaly_splitting_cm`, 2 a_e of the
leading term, with its mu^3/m^2): 0.365876 cm^-1 with the Thomas half.

## Against the record (A16c.3)

NIST's 2P3/2 - 2P1/2 = 0.3658881 cm^-1, standard uncertainty 5.0e-7 cm^-1 (quadrature of the two levels, the
record's `NIST_SPLITTING_SIGMA_CM`).

| Model | Model less record, cm^-1 | In sigma |
| --- | --- | --- |
| plain sum (f = 1), no anomaly | +0.365 | +7.3e5 |
| Thomas half (f = 1/2), no anomaly | -8.56e-4 | -1716 |
| Thomas half with the anomaly | -1.24e-5 | -24.8 |

Ratios to the record: the plain sum is 1.9953 of it, the Thomas half 0.99765 (the anomaly's 2 a_e = 2.3e-3).

Model error. The leading order carries alpha^2 of itself as its relative error, the next term of Dirac's exact splitting:
alpha^2 x 0.365030 = 1.94e-5 cm^-1 (labelled estimate, `model_error_cm`). The exact Dirac splitting less the leading
term is +1.215e-5 cm^-1 (`next_order_cm`), inside that bound. The residual with the anomaly, -1.24e-5 cm^-1, is therefore
the leading order's truncation and leaves the Thomas half standing: against sigma alone it is 24.8 sigma; combined with the
model error, sqrt(sigma^2 + model^2) = 1.94e-5 cm^-1, it is 0.64 of that combined sigma and agrees. Tier 16b's exact
Dirac splitting with the anomaly is 8 kHz (2.7e-7 cm^-1, 0.5 sigma) from the record; the difference is the order
alpha^6 mu c^2 that this tier does not carry.

`check_leading_order` refuses a residual beyond the model error. The plain sum and the residual before the anomaly are
refused; the Thomas half with the anomaly passes.

## Groups (mathematics_advanced.md, 2.4)

`groups.py` holds SO(3) (`SO3`: compose, inverse, act, `about(axis, angle)`) and the Lorentz group (`Lorentz`: compose,
inverse, act), with the generators `generator(i)` (J_i, (J_i)_jk = -eps_ijk) and `boost_generator(i)` (K_i, -1 in the
(0, i) and (i, 0) entries), and `boost(beta)` in 13b's sign. Sized to this slice: SU(2) and U(1) are not built here.
Each matrix checks the metric (Lorentz) or orthogonality with det +1 (SO3) to 1e-9, A16c.1.

## Re-openings

None. Tier 16c uses Tier 16b's constants and Tier 16b's dirac and fine_structure functions, and Tier 13b's `Boost` only
in a test. No earlier tier's code changes.

## Known limits

- The arithmetic is binary64. Ranges are not carried (the Tier 0 quantity type is not used here); the checks are on the
  metric and orthogonality to 1e-9, and the rounding of a product of n factors is bounded by about n u (u = 2^-53).
- The sign of the Thomas axis is the standard convention, to be checked against Thomas 1926 (to read).
- The spin-orbit term is taken at leading order; its model error is alpha^2 of itself (A16c.3), a labelled estimate and no proven enclosure.
