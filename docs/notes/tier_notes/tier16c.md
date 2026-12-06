# Tier 16c: the Wigner rotation, Thomas precession and the spin-orbit term with the Thomas half

Phase A, slice 11 (`docs/project/plans/archive/phase_a_rest.md`). Packages: `physics/quantum/thomas/` (groups.py,
wigner.py, thomas.py, spin_orbit.py, assumptions.py). Tests: `tests/test_tier16c_*.py`. Presets:
`simulation/presets/tier16c_thomas.py` with the explainers THOMAS_DOUBLET and WIGNER_SWEEP.

## Trigger

An electron's spin in hydrogen precesses, in its rest frame, under the magnetic field it sees, (v/c) x E. Tier 13b's
boosts joined with Tier 14c's spins in a plain sum give the 2P spin-orbit splitting twice the measured doublet. The
trigger test (`tests/test_tier16c_trigger.py`) came first and failed at collection.

## Numbers and their ranges

Every number is a Tier 0 quantity with its range (quantity.py). The rounding of each operation widens the range. The
physical constants enter with three standard uncertainties either side, the records' convention (A0.40). Alpha comes
from Tier 0's CODATA 2022 record. CODATA 2022 gives R_inf = 10973731.568157(12) m^-1 and m_p/m_e = 1836.152673426(32).

Ranges printed by the engine's `str()` are the display of the radius. The proven ends are `.lower` and `.upper`.

- Wigner angle, perpendicular boosts at beta = 0.6 (gamma = 5/4): theta = 2 arctan(1/9) = 0.221314442 rad, range
  within 1e-15 of that value.
- Thomas factor gamma^2/(gamma + 1) at beta = 0.6: 25/36 = 0.694444; at rest 1/2.
- Doublet 2P3/2 - 2P1/2 with the Thomas half (f = 1/2): 0.365030 cm^-1 (10 943.324 MHz).
- Plain sum (f = 1): 0.730060 cm^-1 (21 886.648 MHz).
- With the anomaly (A16b.3): 0.365876 cm^-1.
- NIST: 0.3658881 cm^-1 with standard uncertainty 5.0e-7 cm^-1.
- Model errors (A16c.3), each the first omitted term, computed: the anomaly's part, 8.457e-4 cm^-1, for the doublets
  without it. Dirac's next order, 1.215e-5 cm^-1 (about 364 kHz), for the doublet with it. alpha^2 of the leading term,
  1.944e-5 cm^-1, bounds the next order (tested).

## Comparisons with the record

The residual is the model less NIST's value. It stands in the measurement's sigma alone and in the combined sigma
sqrt(sigma^2 + model^2), with the model error beside it:

| Model | Residual, cm^-1 | In sigma alone | In combined sigma |
| --- | --- | --- | --- |
| Plain sum (f = 1), no anomaly | +0.364 | +7.28e5 | +431: disagrees |
| Thomas half (f = 1/2), no anomaly | -8.58e-4 | -1716.2 | -1.01: agrees, with the anomaly's part as its model error |
| Thomas half with the anomaly | -1.24e-5 | -24.83 | -1.02: agrees, with Dirac's next order as its model error |

Each truncation agrees with NIST once it carries its first omitted term. The plain sum does not, its error being a
factor of 2 in the physics. With the anomaly the residual is -1.24e-5 cm^-1. The next order is +1.215e-5 cm^-1
(`next_order_cm`, binary64 and labelled), with the opposite sign. Adding it would leave -2.5e-7 cm^-1, half of NIST's
sigma.

The review of 2026-10-19 replaced the first version's model error, alpha^2 of the leading term for every row. Its
refusal of a residual beyond it, by these rules of docs/guides/data.md.

## The Wigner rotation (A16c.1)

Two boosts, by beta1 and then beta2, compose to the Lorentz matrix L = B(beta2) B(beta1). Every L with a positive
time-time entry factors as L = B(beta) R, a boost times a rotation of space. The first column of L is
gamma (1, -beta) in 13b's passive convention, which gives beta; R = B(beta)^-1 L, and B(beta)^-1 = B(-beta).

Take R = exp(theta n.J), with J_i and (J_i)_jk = -eps_ijk. The antisymmetric part w = (R_21 - R_12, R_02 - R_20, R_10 -
R_01) equals 2 sin(theta) n. Also cos(theta) = (tr R - 1)/2 (`wigner_axis`, `wigner_cosine`).

For perpendicular boosts with gamma_i = 1/sqrt(1 - beta_i^2):

    cos(theta) = (gamma1 + gamma2)/(1 + gamma1 gamma2),
    tan(theta/2) = gamma1 beta1 gamma2 beta2 / ((gamma1 + 1)(gamma2 + 1)).

The second follows from 1 - cos and 1 + cos, which factor as (gamma1 - 1)(gamma2 - 1) and (gamma1 + 1)(gamma2 + 1) over
(1 + gamma1 gamma2), with (gamma - 1)/(gamma + 1) = gamma^2 beta^2/(gamma + 1)^2. The text proves its range: gamma beta
= sqrt(gamma^2 - 1) < gamma + 1, so the tangent is below 1 and 0 <= theta < pi/2.

The tests check the closed form against the matrix product for four pairs (the cosine's range contains the closed form's
cosine). They also check Tier 13b's `Boost.four_vector` against `boost(beta)` at beta = 0.6 to 1e-12.

## Thomas precession and its sense (A16c.2)

    omega_T = (gamma^2/(gamma + 1)) (a x v)/c^2.

Derivation, as the limit of the Wigner rotation over an infinitesimal step (thomas.py, the module docstring):

1. For a perpendicular to v, the four-acceleration has magnitude gamma^2 a. So the rest-frame velocity changes by delta
   w = gamma^2 a dtau = gamma a dt over a lab step dt.
2. The Wigner angle of the boosts beta and then epsilon = delta w / c tends to gamma beta epsilon/(gamma + 1).
3. Dividing by dt gives omega_T = (gamma^2/(gamma + 1)) (v a)/c^2.
4. Only the part of a perpendicular to v turns the frame, so a enters as a x v.

The sense. With 13b's sign, the code's R for beta1 = v x_hat and beta2 = eps y_hat is exp(theta n.J) with n along +z_hat
(`wigner_axis`; the test checks it). The boosts carry the body's rest frame. The frame's turn relative to the lab's axes
is the inverse, R^-1, whose axis is -n = -z_hat. The second boost is along a, so -z_hat is along a x v.

The Thomas vector is so the rest frame's turn per unit time, omega_T = -(theta/dt) n, with the sign of a x v. The test
`test_the_sense_of_the_precession_is_the_sense_of_the_wigner_axis` checks the code's axis against the vector formula.
For a circular orbit, a x v = -omega^3 r^2 z_hat, so omega_T points against the orbital angular velocity. The electron's
rest frame turns opposite to its orbit (`test_a_circular_orbit_precesses_against_the_orbit`). The sign of the passive
convention is fixed by 13b's boosts. Agreement with Thomas 1926's sign is to read (`docs/project/sources/TO_READ.md`).

At gamma -> 1 the factor is 1/2 (the Thomas half). It increases with gamma. So it is at least 1/2 at every speed. Gamma
- 1 is never formed.

## The spin-orbit term with the Thomas half (A16c.2, A16c.3)

    H_so = f (alpha hbar c / (m^2 c^2)) <1/r^3> L.S,    f = (g_s - 1)/2 with Thomas precession, g_s/2 without.

With g_s = 2, f = 1/2 with the Thomas half, the moment's g_s/2 = 1 less the Thomas -1/2. A plain sum of boosts and spins
keeps g_s/2 alone, f = 1: the factor 2 of the trigger.

For l = 1, L.S gives hbar^2/2 for j = 3/2 and -hbar^2 for j = 1/2, a difference of 3 hbar^2/2. The 2p radial function
R_21 = (1/sqrt 24) a^(-3/2) (r/a) e^(-r/2a) gives <1/r^3> = (1/24) a^-3, the closed form at n = 2, l = 1. The test
integrates it numerically. With the reduced mass mu (A16b.1), the doublet is f alpha^4 mu c^2/(2 n^3). At n = 2 it is f
alpha^4 mu c^2/16, so alpha^4 mu c^2/32 with the half (Tier 16b's leading order).

The constants enter with three standard uncertainties either side (CODATA 2022). The anomaly part is 16b's, with three
relative standard uncertainties of a_e, 3.3e-10, as its radius.

Model error (A16c.3): each truncation carries its first omitted term, computed (docs/guides/data.md). `check_expansion`
refuses an expansion whose omitted term is not below the term before it, where it breaks down. For hydrogen the anomaly
is 2.3e-3 of the leading term and the next order 1.4e-2 of the anomaly.

## Groups (mathematics_advanced.md, 2.4)

`groups.py` holds SO(3) (`SO3`: compose, inverse, act, `about`) and the Lorentz group (`Lorentz`: compose, inverse,
act). It holds the generators `generator(i)` (J_i) and `boost_generator(i)` (K_i, -1 in the (0, i) and (i, 0) entries).
It also holds `boost(beta)` in 13b's sign. The slice has its size: this tier does not build SU(2) and U(1).

## The checks and their criterion

A matrix passes the metric (Lorentz) or orthogonality with det +1 (SO3) in two cases. In one, each deviation's range
contains zero, the value a true Lorentz or orthogonal matrix gives. In the other, the range lies within
LORENTZ_TOLERANCE scaled by the square of the largest entry. The code refuses a range that excludes zero (A16c.1). The
width of the enclosure at high speed is honest: a product of boosts with gamma near 7 multiplies the radii of its
entries.

So the range of a composed deviation can reach 1e-8 at beta = 0.99 while its value is zero. This is the dependency
problem of interval arithmetic, a property of the enclosure. The containment criterion keeps the check sound.

## Presets

[The 2P doublet with and without the Thomas half](preset:THOMAS_DOUBLET) (base case: the doublet with and without the
half, against NIST, with the model error beside sigma). Also
[The Wigner rotation of two boosts, swept in beta](preset:WIGNER_SWEEP) (the rotation swept in beta, with the matrix
cosine's range beside the closed form). Each is a calculator preset with one body at rest. `gen_explainers` writes the
explainers' figures from the same engine functions, and `tests/test_tier16c_presets.py` checks them.

## Re-openings

None. Tier 16c uses Tier 16b's constants, dirac and fine_structure functions, and Tier 13b's `Boost` only in a test.

## Known limits

- The enclosures are proofs of the arithmetic; the constants' radii are labelled estimates of their uncertainty.
- The sign of the Thomas vector follows from 13b's passive convention and the formula; the sign convention against
  Thomas 1926 is to read.
- The text takes the spin-orbit term at leading order with the anomaly. Its model error is Dirac's next order (A16c.3),
  computed in binary64 by 16b's exact splitting.
- `docs/project/sources/TO_READ.md` lists the sources that nobody has read: Thomas 1926, Jackson's section, and Higham's
  chapter 3.
