"""The main sequence's lifetime, and its mass scaling of the luminosity (Tier 19.2), with the pp chain as the source
(Tier 14e.3).

Lifetime. Four protons become He-4, two positrons and two neutrinos, and the net energy from the atomic masses is
NET_MEV = 26.731 MeV (Tier 14e, A14e.7). The fraction of a proton's rest energy that this releases is

    eps = NET_MEV / (4 m_p c^2) = 0.0071224.

A star of mass M whose burnt hydrogen is the fraction f of its whole mass (the core's hydrogen, turned to helium)
releases E = f eps M c^2 and shines at the luminosity L for

    t = f eps M c^2 / L,

so t is proportional to M and inversely proportional to L. The burnt fraction f lies in [0.07, 0.12] (A19.4): a labelled
estimate that the Sun burns hydrogen amounting to about a tenth of its mass on the main sequence (Kippenhahn, Weigert and Weiss 2012,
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

TIER = (19, "")  # the tier that introduced this module

from physics.electromagnetism.charge.units import SPEED_OF_LIGHT
from physics.quantum.nuclei.solar import NET_MEV, PROTON_MEV
from physics.stars.eddington import eddington_luminosity
from physics.stars.units import SOLAR_INITIAL_HYDROGEN, SOLAR_LUMINOSITY, SOLAR_MASS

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


# Kramers's opacity (A19.6). The free-free opacity kappa = kappa_0 rho T^-3.5 is Kramers's law (Kramers 1923, to read).
# Radiative transport in homology, dT/dr = -3 kappa rho L / (16 pi a c r^2 T^3), has dT/dr ~ T/R and r ~ R, so
#
#     L = T^4 R / (kappa rho) = T^7.5 R / (kappa_0 rho^2).
#
# The homology of an ideal gas in hydrostatic equilibrium has P ~ M^2/R^4, rho ~ M/R^3 and T ~ mu P / rho ~ mu M/R, so
#
#     L ~ mu^7.5 (M/R)^7.5 R (R^3/M)^2 / kappa_0 = mu^7.5 M^5.5 R^-0.5 / kappa_0.
#
# At a fixed composition the power of M at a fixed radius is 5.5 and the power of R is -0.5. A mass-radius relation
# R ~ M^nu (A19.6) turns the exponent into 5.5 - 0.5 nu. The derivation assumes the whole radiative zone has the Kramers
# opacity and that the gas pressure dominates; the model error is the departure of the real opacity mix from Kramers's
# law, which the mixed opacity of the Sun does not follow (its value is not read here).
MASS_RADIUS_EXPONENT = 0.8  # nu: R ~ M^nu, a labelled estimate of the main sequence's mass-radius law (to read)
MASS_RADIUS_RANGE = (0.0, 1.0)  # A19.6: nu lies in [0, 1]; nu = 0 is a star of the same radius at every mass
KRAMERS_TEMPERATURE_POWER = 3.5  # the T^-3.5 of the free-free opacity


def kramers_luminosity_scaling(mass, radius):
    """L up to its constant, mu^7.5 M^5.5 R^-0.5 / kappa_0, as the power law T^7.5 R / rho^2 in homology (A19.6).

    The values are the scaling itself, so ratios of two stars are its exponents; the constant of the proportionality is
    not computed here."""
    if mass <= 0.0 or radius <= 0.0:
        raise ValueError("a star has a positive mass and radius")
    temperature_ratio = mass / radius  # T / (mu) up to its constant, from the ideal gas in hydrostatic equilibrium
    density = mass / radius**3  # rho up to its constant
    return temperature_ratio ** (4.0 + KRAMERS_TEMPERATURE_POWER) * radius / density**2  # T^7.5 R / rho^2


def kramers_mass_exponent(mass_radius_exponent=MASS_RADIUS_EXPONENT):
    """a_K = 5.5 - 0.5 nu: the exponent of L in M for Kramers's opacity under R ~ M^nu (A19.6, derived above)."""
    low, high = MASS_RADIUS_RANGE
    if not low <= mass_radius_exponent <= high:  # A19.6: the mass-radius exponent lies in [0, 1], checked here
        raise ValueError(f"A19.6: a mass-radius exponent lies in [{low}, {high}], not {mass_radius_exponent}")
    return 5.5 - 0.5 * mass_radius_exponent


def solar_mass_exponent_bracket():
    """(low, high): the exponent of L in M of the two opacity laws at a solar mass, electron scattering and Kramers
    (A19.5, A19.6).

    The low end is electron scattering at the solar gas share (homology_exponent of beta_from_luminosity), the high end
    Kramers's exponent at the mass-radius law nu = 0.8. A real star's radiative zone has a mixed opacity, and its
    exponent is labelled here as lying between the two limits, a heuristic and no proof; no point inside the bracket is
    preferred, and the bracket is no measurement."""
    beta = beta_from_luminosity(SOLAR_MASS, SOLAR_LUMINOSITY, SOLAR_INITIAL_HYDROGEN)
    return homology_exponent(beta), kramers_mass_exponent(MASS_RADIUS_EXPONENT)
