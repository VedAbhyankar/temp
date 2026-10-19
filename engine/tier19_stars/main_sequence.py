"""The main sequence's lifetime, and its mass scaling of the luminosity (Tier 19.2), with the pp chain as the source
(Tier 14e.3).

Lifetime. Four protons become He-4, two positrons and two neutrinos, and the net energy from the atomic masses is
NET_MEV = 26.731 MeV (Tier 14e, A14e.7). The fraction of a proton's rest energy that this releases is

    eps = NET_MEV / (4 m_p c^2) = 0.0071224.

A star of mass M that burns the fraction f of its hydrogen releases E = f eps M c^2 and shines at the luminosity L for

    t = f eps M c^2 / L,

so t is proportional to M and inversely proportional to L. The burnt fraction f lies in [0.07, 0.12] (A19.4): a labelled
estimate that the Sun burns about a tenth of its hydrogen on the main sequence (Kippenhahn, Weigert and Weiss 2012,
chapter on the main sequence, to read). The model error is that range, carried beside the lifetime; the Sun's luminosity
was lower when it was young (to read), which this present-luminosity lifetime does not include.

Mass scaling. Eddington's standard model (Eddington 1926, A19.2 and A19.5): the luminosity is L = (1 - beta) L_Edd, with
L_Edd = 4 pi G M c / kappa proportional to M, and beta the share of the pressure that the gas carries, the same at every
radius. Eddington's quartic relates beta to the mass and the mean molecular weight, (1 - beta)/beta^4 = C mu^4 M^2, with a
constant C (its form from Eddington 1926; the value of C does not enter the exponent). Write g(beta) = (1 - beta)/beta^4.
Then d ln g / d ln M = 2, and d ln g / d beta = -1/(1 - beta) - 4/beta, so

    d beta / d ln M = 2 / (-1/(1 - beta) - 4/beta),
    d ln(1 - beta) / d ln M = -(1/(1 - beta)) (d beta / d ln M) = 2 / (1 + 4 (1 - beta)/beta) = 2 beta / (4 - 3 beta).

Since L = (1 - beta) L_Edd and L_Edd is proportional to M, the exponent of L in M is

    a(beta) = 1 + 2 beta / (4 - 3 beta) = (4 - beta) / (4 - 3 beta),

which is 1 in the radiation limit beta -> 0 and 3 in the gas limit beta -> 1. For the Sun, 1 - beta = L / L_Edd is about
2.6e-5, so a = 2.9998: the mass-luminosity law of solar-type stars is L proportional to M^3 in this model. The model error
is the standard model's departure from the real stars' exponent, which the observed binaries measure (Torres, Andersen
and Gimenez 2010, to read); this module carries the standard model's exponent without it.
"""

from engine.tier11a_charge.units import SPEED_OF_LIGHT
from engine.tier14e_nuclei.solar import NET_MEV, PROTON_MEV
from engine.tier19_stars.eddington import eddington_luminosity
from engine.tier19_stars.units import SOLAR_LUMINOSITY

ENERGY_FRACTION = NET_MEV / (4.0 * PROTON_MEV)  # eps: the pp chain's net energy per unit rest energy of four protons
BURNT_FRACTION_RANGE = (0.07, 0.12)  # A19.4: the share of the hydrogen a solar-type star burns on the main sequence


def _burnt_fraction(burnt_fraction):
    low, high = BURNT_FRACTION_RANGE
    if not low <= burnt_fraction <= high:  # A19.4: the labelled range of f is checked here
        raise ValueError(f"A19.4: the burnt fraction of a main-sequence star lies in [{low}, {high}], not {burnt_fraction}")
    return burnt_fraction


def main_sequence_energy_j(mass, burnt_fraction=0.10):
    """E = f eps M c^2 in joules, for a mass in kilograms and the burnt fraction f (A19.4)."""
    return _burnt_fraction(burnt_fraction) * ENERGY_FRACTION * mass * SPEED_OF_LIGHT.value**2


def main_sequence_lifetime_s(mass, burnt_fraction=0.10, luminosity=SOLAR_LUMINOSITY):
    """t = f eps M c^2 / L, in seconds, for a mass in kilograms, the burnt fraction f (A19.4) and a luminosity in watts."""
    if not luminosity > 0.0:
        raise ValueError(f"A19.5: a luminosity is positive, not {luminosity}")
    return main_sequence_energy_j(mass, burnt_fraction) / luminosity


def beta_from_luminosity(mass, luminosity, hydrogen_fraction):
    """beta = 1 - L / L_Edd, the gas pressure's share in Eddington's standard model (A19.5).

    The luminosity must lie in (0, L_Edd]: above the Eddington limit no standard model exists, and the check refuses it."""
    limit = eddington_luminosity(mass, hydrogen_fraction).value
    if not 0.0 < luminosity <= limit:  # A19.5: L lies in (0, L_Edd], checked here
        raise ValueError(f"A19.5: a luminosity lies in (0, L_Edd] = (0, {limit:.4g}] W, not {luminosity}")
    return 1.0 - luminosity / limit


def homology_exponent(beta):
    """a(beta) = (4 - beta) / (4 - 3 beta): the exponent of L in M at a gas share beta (A19.5, derived in the docstring)."""
    if not 0.0 <= beta <= 1.0:  # A19.5: the gas share lies in [0, 1], checked here
        raise ValueError(f"A19.5: a gas pressure share lies in [0, 1], not {beta}")
    return (4.0 - beta) / (4.0 - 3.0 * beta)
