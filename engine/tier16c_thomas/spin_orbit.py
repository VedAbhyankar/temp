"""The spin-orbit energy with the Thomas half, and hydrogen's 2P doublet from it (Tier 16c, A16c.2 and A16c.3).

The spin-orbit term of the Pauli reduction of the Dirac equation to order alpha^4 is

    H_so = f (alpha hbar c / (m^2 c^2)) <1/r^3> L.S,     f = (g_s - 1)/2 with Thomas precession, g_s/2 without,

where g_s = 2 is the electron's moment ratio. The factor f is the Thomas half: the moment's own precession in the
field of the motion, (g_s/2) (v/c) x E / c, contributes g_s/2 = 1, and the Thomas precession takes away -1/2, so
f = 1/2 with it. Joining 13b's boosts with 14c's spins in a plain sum keeps g_s/2 alone and gives f = 1: the factor
2 of the trigger (tests/test_tier16c_trigger.py).

The orbital expectation: L.S = (hbar^2/2)[j(j+1) - l(l+1) - 3/4]; for l = 1, the 2P3/2 and 2P1/2 values are
hbar^2/2 and -hbar^2, a difference 3 hbar^2 /2. The radial function of 2p, R_21 = (1/sqrt 24) a^-3/2 (r/a) e^(-r/2a)
(normalised: integral of R^2 r^2 dr = 1), gives <1/r^3> = integral of R^2 / r dr = (1/24) a^-3, and the general
closed form 1/(n^3 a^3 l(l + 1/2)(l + 1)) gives the same at n = 2, l = 1 (the tests check it by quadrature).
With a = hbar/(mu alpha c) and the reduced mass mu (A16b.1), the splitting is

    2P3/2 - 2P1/2 = f (3/2) alpha hbar^3 <1/r^3> / (mu^2 c) = f alpha^4 mu c^2 / (2 n^3)  at n = 2: f alpha^4 mu c^2 / 16,

so with the Thomas half (f = 1/2) the splitting is alpha^4 mu c^2 / 32, 16b's Dirac value at leading order, and the
plain sum (f = 1) gives twice it. The anomaly a_e = (g_s - 2)/2 adds 2 a_e of the leading term (16b's
anomaly_splitting_cm, taken from 16b as measured).

Model error (A16c.3): the leading term is of order alpha^4 mu c^2; the next term of Dirac's exact splitting is of
relative order alpha^2 (16b's test), so the leading order's error is about alpha^2 times the leading term, 1.9e-5
cm^-1 at n = 2, labelled an estimate: next_order_cm() computes the difference from Dirac's exact splitting.
"""

from engine.tier16b_fine_structure.constants import ALPHA
from engine.tier16b_fine_structure.dirac import splitting_3_2_minus_1_2
from engine.tier16b_fine_structure.fine_structure import anomaly_splitting_cm, reduced_mass_rest_cm
from engine.tier16c_thomas.assumptions import ELECTRON_G_S


def spin_orbit_factor(*, thomas=True, g_s=ELECTRON_G_S):
    """f, the coefficient of the spin-orbit term: (g_s - 1)/2 with the Thomas half, g_s/2 without (A16c.2).

    Refused where g_s <= 1: the Thomas term is the -1/2 of the moment's (g_s - 1)/2, and that is not a
    positive factor for a moment no larger than the orbit's (A16c.2)."""
    if g_s <= 1.0:  # A16c.2
        raise ValueError(f"A16c.2: g_s = {g_s} <= 1: the spin-orbit factor (g_s - 1)/2 is not positive")
    return (g_s - 1.0) / 2.0 if thomas else g_s / 2.0


def r_minus_three_closed(n, l):
    """<1/r^3> in units of a^-3: 1/(n^3 l (l + 1/2)(l + 1)), for l > 0 (the orbit's closed form)."""
    if l <= 0:
        raise ValueError(f"the closed form needs l > 0, not {l}")
    return 1.0 / (n ** 3 * l * (l + 0.5) * (l + 1.0))


def doublet_cm(*, n=2, thomas=True, g_s=ELECTRON_G_S):
    """2P3/2 - 2P1/2 of the spin-orbit term alone, cm^-1 (n = 2): f alpha^4 mu c^2 / (2 n^3) (module docstring).

    The 2P doublet is n = 2; the other n follow from the same closed form."""
    f = spin_orbit_factor(thomas=thomas, g_s=g_s)
    return f * ALPHA**4 * reduced_mass_rest_cm() / (2.0 * n**3)


def doublet_with_anomaly_cm(*, thomas=True):
    """The doublet with the electron's anomaly, cm^-1: the leading term plus 16b's anomaly part (A16c.2, A16b.3)."""
    return doublet_cm(thomas=thomas) + anomaly_splitting_cm()


def residual_cm(nist_cm, *, thomas=True, anomaly=False):
    """The doublet less the measured splitting `nist_cm` (the record HYDROGEN_LEVELS, read by the caller), cm^-1."""
    model = doublet_with_anomaly_cm(thomas=thomas) if anomaly else doublet_cm(thomas=thomas)
    return model - nist_cm


def residual_sigma(nist_cm, sigma_cm, *, thomas=True, anomaly=False):
    """The residual in the measurement's standard uncertainties; 3 agree, 5 disagree (the owner's rule)."""
    return residual_cm(nist_cm, thomas=thomas, anomaly=anomaly) / sigma_cm


def next_order_cm():
    """Dirac's exact 2P3/2 - 2P1/2 less the leading term, cm^-1: the next order of the expansion (order alpha^6 mu c^2),
    the model error the leading term carries (A16c.3)."""
    return splitting_3_2_minus_1_2(reduced_mass_rest_cm(), n=2) - doublet_cm(thomas=True)


def model_error_cm():
    """alpha^2 times the leading term, cm^-1: the stated estimate of the leading order's relative error (A16c.3)."""
    return ALPHA * ALPHA * doublet_cm(thomas=True)


def check_leading_order(residual):
    """A16c.3: a residual beyond the leading order's model error is refused; the plain sum and a residual before the
    anomaly fail here, the Thomas half with the anomaly passes. Returns the residual."""
    if abs(residual) > model_error_cm():  # A16c.3
        raise ValueError(f"A16c.3: residual {residual:.3e} cm^-1 exceeds the leading order's model error")
    return residual
