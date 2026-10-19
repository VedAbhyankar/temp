"""The spin-orbit energy with the Thomas half, and hydrogen's 2P doublet from it (Tier 16c, A16c.2 and A16c.3).

The spin-orbit term of the Pauli reduction of the Dirac equation to order alpha^4 is

    H_so = f (alpha hbar c / (m^2 c^2)) <1/r^3> L.S,     f = (g_s - 1)/2 with Thomas precession, g_s/2 without,

where g_s = 2 is the electron's moment ratio. The factor f is the Thomas half: the moment's own precession in the field
of the motion contributes g_s/2 = 1, and the Thomas precession (thomas.py) takes away -1/2, so f = 1/2 with it. A plain
sum of 13b's boosts and 14c's spins keeps g_s/2 alone, f = 1: the factor 2 of the trigger.

The orbital expectation: L.S = (hbar^2/2)[j(j+1) - l(l+1) - 3/4]; for l = 1 the j = 3/2 and j = 1/2 values are hbar^2/2
and -hbar^2, a difference 3 hbar^2/2. The 2p radial function R_21 = (1/sqrt 24) a^(-3/2) (r/a) e^(-r/2a) is normalised
(integral of R^2 r^2 dr = 1) and gives <1/r^3> = integral of R^2/r dr = (1/24) a^-3, the closed form
1/(n^3 a^3 l(l + 1/2)(l + 1)) at n = 2, l = 1 (tests/test_tier16c_spin_orbit.py integrates it). With a = hbar/(mu alpha c)
and the reduced mass mu (A16b.1),

    2P3/2 - 2P1/2 = f (3/2) alpha hbar^3 <1/r^3>/(mu^2 c) = f alpha^4 mu c^2 / (2 n^3),  at n = 2: f alpha^4 mu c^2 / 16.

With the Thomas half this is alpha^4 mu c^2 / 32, Dirac's leading order (Tier 16b); the plain sum gives twice it. The
anomaly a_e adds 2 a_e of the leading term (16b's anomaly_splitting_cm).

Ranges. alpha (CODATA 2018, its standard uncertainty 1.1e-12), R_inf (2.1e-5 m^-1) and m_p/m_e (1.1e-7) enter as
quantities whose radius is the constant's standard uncertainty: a labelled estimate of the constants' error, with no proof behind it. The arithmetic on them widens the range by its rounding (quantity.py). The spin-orbit factor f is exact.

Model error (A16c.3): the leading term is of order alpha^4 mu c^2; the next term of Dirac's exact splitting is of relative
order alpha^2 (16b's test), so the leading order's model error is alpha^2 times the leading term, 1.94e-5 cm^-1 at n = 2,
a labelled estimate (model_error_cm). next_order_cm is Dirac's exact splitting less the leading term (binary64, labelled).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Dimension, Quantity, sqrt
from engine.tier16b_fine_structure.dirac import splitting_3_2_minus_1_2
from engine.tier16b_fine_structure.fine_structure import anomaly_splitting_cm
from engine.tier16c_thomas.assumptions import ELECTRON_G_S

INVERSE_LENGTH = Dimension(length=-1)  # m^-1, cm^-1 as the units the constants are read in (the factor 0.01 is exact)
ALPHA_Q = Quantity(7.2973525693e-3, DIMENSIONLESS, radius=1.1e-12)  # CODATA 2018, alpha; standard uncertainty
RYDBERG_Q = Quantity(10973731.568160, INVERSE_LENGTH, radius=2.1e-5)  # R_inf, m^-1; standard uncertainty
MASS_RATIO_Q = Quantity(1836.15267343, DIMENSIONLESS, radius=1.1e-7)  # m_p/m_e; standard uncertainty
ANOMALY_RELATIVE_Q = 1.1e-10  # the relative standard uncertainty of a_e (CODATA 2018), applied to 16b's anomaly part


def spin_orbit_factor(*, thomas=True, g_s=ELECTRON_G_S):
    """f, the coefficient of the spin-orbit term: (g_s - 1)/2 with the Thomas half, g_s/2 without (A16c.2).

    Refused where g_s <= 1: the Thomas term is the -1/2 of the moment's (g_s - 1)/2, and that is not a positive factor
    for a moment no larger than the orbit's (A16c.2)."""
    if g_s <= 1.0:  # A16c.2
        raise ValueError(f"A16c.2: g_s = {g_s} <= 1: the spin-orbit factor (g_s - 1)/2 is not positive")
    return (g_s - 1.0) / 2.0 if thomas else g_s / 2.0


def r_minus_three_closed(n, l):
    """<1/r^3> in units of a^-3: 1/(n^3 l (l + 1/2)(l + 1)), for l > 0 (the orbit's closed form)."""
    if l <= 0:
        raise ValueError(f"the closed form needs l > 0, not {l}")
    return 1.0 / (n ** 3 * l * (l + 0.5) * (l + 1.0))


def reduced_mass_rest():
    """mu c^2 / h c in cm^-1 as a quantity: 2 R_inf / alpha^2 (in cm^-1) times mu/m = M/(m + M) (A16b.1)."""
    electron_rest = 2.0 * RYDBERG_Q / (ALPHA_Q * ALPHA_Q) * 0.01
    return electron_rest * (MASS_RATIO_Q / (1.0 + MASS_RATIO_Q))


def doublet(*, n=2, thomas=True, g_s=ELECTRON_G_S):
    """2P3/2 - 2P1/2 of the spin-orbit term alone, cm^-1, a quantity with its range: f alpha^4 mu c^2/(2 n^3)."""
    f = spin_orbit_factor(thomas=thomas, g_s=g_s)
    alpha2 = ALPHA_Q * ALPHA_Q
    return f * (alpha2 * alpha2) * reduced_mass_rest() / (2.0 * n**3)


def doublet_with_anomaly(*, thomas=True):
    """The doublet with the electron's anomaly, cm^-1: the leading term plus 16b's anomaly part (A16c.2, A16b.3), the
    anomaly part carrying its own relative standard uncertainty."""
    anomaly = anomaly_splitting_cm()
    return doublet(thomas=thomas) + Quantity(anomaly, INVERSE_LENGTH, radius=abs(anomaly) * ANOMALY_RELATIVE_Q)


def model_error():
    """alpha^2 times the leading term, cm^-1, a quantity: the leading order's relative error estimate (A16c.3)."""
    return ALPHA_Q * ALPHA_Q * doublet(thomas=True)


def next_order_cm():
    """Dirac's exact 2P3/2 - 2P1/2 less the leading term, cm^-1 (binary64, labelled): the next order, of order alpha^6."""
    exact = splitting_3_2_minus_1_2(reduced_mass_rest().value, n=2)
    return exact - doublet(thomas=True).value


def residual(nist_cm, *, thomas=True, anomaly=False):
    """The doublet less the measured splitting `nist_cm` (the record HYDROGEN_LEVELS, read by the caller), a quantity
    in cm^-1, with its range."""
    model = doublet_with_anomaly(thomas=thomas) if anomaly else doublet(thomas=thomas)
    return model - Quantity(nist_cm, INVERSE_LENGTH)


def sigma_units(nist_cm, sigma_cm, *, thomas=True, anomaly=False, with_model_error=True):
    """The residual in units of the combined standard uncertainty sqrt(sigma^2 + model^2), where the model error alpha^2
    times the leading term is carried beside the measured sigma (A16c.3, the owner's rule: 3 agree, 5 disagree).
    Returned as a quantity in sigma units; with_model_error=False gives the residual in the measurement's sigma alone."""
    r = residual(nist_cm, thomas=thomas, anomaly=anomaly)
    sigma = Quantity(sigma_cm, INVERSE_LENGTH)
    if not with_model_error:
        return r / sigma
    combined = sqrt(sigma * sigma + model_error() * model_error())
    return r / combined


def check_leading_order(residual_q):
    """A16c.3: a residual whose range reaches beyond the leading order's model error is refused; the plain sum and a
    residual before the anomaly fail here, the Thomas half with the anomaly passes. Returns the residual."""
    limit = model_error().value
    if max(abs(residual_q.lower), abs(residual_q.upper)) > limit:  # A16c.3
        raise ValueError(f"A16c.3: residual {residual_q} cm^-1 reaches beyond the leading order's model error {limit:.3e}")
    return residual_q
