"""Eddington's luminosity (Eddington 1926, The Internal Constitution of the Stars): the luminosity at which the
radiation pressure on electrons balances the star's gravity.

A flux F = L / (4 pi r^2) pushes on the gas with a force per unit mass kappa F / c; gravity pulls with G M / r^2 per
unit mass. The two balance at every radius when

    L_Edd = 4 pi G M c / kappa,

which does not depend on r. The opacity is electron scattering alone (A19.2):
kappa = sigma_T / (mu_e m_u), with mu_e the mass per free electron in units of m_u. Counting one electron per m_u of
hydrogen and one per 2 m_u of helium and metals gives mu_e = 2 / (1 + X), with X the hydrogen mass fraction, so
kappa = sigma_T (1 + X) / (2 m_u) = 0.020031 (1 + X) m^2/kg, rounded to the standard form 0.02 (1 + X) m^2/kg
(0.2 (1 + X) cm^2/g).

Range: G's relative range (A5.2) carries into L_Edd, which is proportional to G. The form 0.02 (1 + X) departs from
the electron count with the atomic masses (1.00794 u for H, 4.002602 u for He, metals with Z_i/A_i down to 0.46) by
at most 0.7 per cent for any X with Z <= 0.05 (0.16 per cent from the rounding, up to 0.79 per cent from hydrogen's
mass); OPACITY_FORM_SHARE = 1e-2 bounds it and is carried into L_Edd's range.
"""

TIER = (19, "")  # the tier that introduced this module

from mathematics.core.quantity import SECOND, Quantity
from mathematics.core.units_energy import JOULE
from physics.gravitation.units import G
from physics.electromagnetism.charge.units import SPEED_OF_LIGHT

ELECTRON_SCATTERING_PER_UNIT_X = 0.02  # m^2/kg: 0.2 cm^2/g in SI, sigma_T / (2 m_u) = 0.020031 rounded
OPACITY_FORM_SHARE = 1e-2  # the bound on the form 0.02 (1 + X) against the full electron count (module docstring)


def electron_scattering_opacity(hydrogen_fraction):
    """kappa = 0.02 (1 + X) m^2/kg for a fully ionised gas of hydrogen fraction X (A19.2)."""
    if not 0.0 <= hydrogen_fraction <= 1.0:  # A19.2: the mass fraction lies in [0, 1], checked here
        raise ValueError(f"A19.2: a hydrogen mass fraction lies in [0, 1], not {hydrogen_fraction}")
    return ELECTRON_SCATTERING_PER_UNIT_X * (1.0 + hydrogen_fraction)


def eddington_luminosity(mass, hydrogen_fraction):
    """L_Edd = 4 pi G M c / kappa, in W, for a mass in kg and hydrogen fraction X (A19.2)."""
    kappa = electron_scattering_opacity(hydrogen_fraction)
    luminosity = 4.0 * 3.141592653589793 * G.value * mass * SPEED_OF_LIGHT.value / kappa
    return Quantity(luminosity, JOULE / SECOND, radius=luminosity * (G.radius / G.value + OPACITY_FORM_SHARE))
