"""Eddington's luminosity (Eddington 1926, The Internal Constitution of the Stars): the luminosity at which the
radiation pressure on electrons balances the star's gravity.

A flux F = L / (4 pi r^2) pushes on the gas with a force per unit mass kappa F / c; gravity pulls with G M / r^2 per
unit mass. The two balance at every radius when

    L_Edd = 4 pi G M c / kappa,

which does not depend on r. The opacity is electron scattering alone (A19.2): the standard form is
kappa = 0.2 (1 + X) cm^2/g, the rounded value of sigma_T (1 + X) / (2 m_p), with X the hydrogen mass fraction. In SI,
0.2 cm^2/g = 0.02 m^2/kg, so kappa = 0.02 (1 + X) m^2/kg.

Range: G's relative range (A5.2) carries into L_Edd, which is proportional to G.
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity
from engine.tier3_energy.units import JOULE
from engine.tier5_gravitation.units import G
from engine.tier11a_charge.units import SPEED_OF_LIGHT

ELECTRON_SCATTERING_PER_UNIT_X = 0.02  # m^2/kg: 0.2 cm^2/g in SI (the rounded electron-scattering coefficient)


def electron_scattering_opacity(hydrogen_fraction):
    """kappa = 0.02 (1 + X) m^2/kg for a fully ionised gas of hydrogen fraction X (A19.2)."""
    if not 0.0 <= hydrogen_fraction <= 1.0:  # A19.2: the mass fraction lies in [0, 1], checked here
        raise ValueError(f"A19.2: a hydrogen mass fraction lies in [0, 1], not {hydrogen_fraction}")
    return ELECTRON_SCATTERING_PER_UNIT_X * (1.0 + hydrogen_fraction)


def eddington_luminosity(mass, hydrogen_fraction):
    """L_Edd = 4 pi G M c / kappa, in W, for a mass in kg and hydrogen fraction X (A19.2)."""
    kappa = electron_scattering_opacity(hydrogen_fraction)
    luminosity = 4.0 * 3.141592653589793 * G.value * mass * SPEED_OF_LIGHT.value / kappa
    return Quantity(luminosity, JOULE / SECOND, radius=luminosity * G.radius / G.value)
