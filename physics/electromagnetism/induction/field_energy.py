"""The energy kept in a magnetic field, and the perfect ring at the model's edge.

    u = B^2 / (2 mu0) per unit volume;  a long solenoid: (1/2) L I^2 = (B^2 / (2 mu0)) A l

A ring with no resistance keeps its flux, L I + Phi_ext (A11.22). Started with no current and no
flux, it carries I = -Phi/L as a magnet comes near, and the magnet feels

    F = I dPhi/dz = -(Phi/L) dPhi/dz,

a push away from the ring, largest at z = a/sqrt(7) for a dipole on its axis. That is all 11b
claims of a superconductor: the Meissner effect, the critical field and the critical current are
the physics of the material, outside 11b.

Derivation: docs/notes/tier_notes/tier11b.md, "Where the energy goes".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import METRE, Quantity, require, sqrt
from mathematics.core.units_energy import JOULE
from physics.electromagnetism.charge.units import AMPERE, MU0, TESLA
from physics.electromagnetism.induction.flux import dipole_flux_on_axis, slope

JOULE_PER_CUBIC_METRE = JOULE / (METRE * METRE * METRE)


def energy_density(field):
    """B^2 / (2 mu0), the energy per unit volume of a magnetic field."""
    if hasattr(field, "dot"):
        squared = field.dot(field)
    else:
        require(field, TESLA, "a field")
        squared = field * field
    return squared / (2.0 * MU0)


def long_solenoid(turns_per_metre, current, area, length):
    """(L, B, the energy as (1/2) L I^2, the energy as u A l) of a long solenoid.

    L = mu0 n^2 A l,  B = mu0 n I inside, zero outside: the two energies are one number."""
    require(current, AMPERE, "a current")
    inductance = MU0 * turns_per_metre * turns_per_metre * area * length
    field = MU0 * turns_per_metre * current
    return (
        inductance,
        field,
        0.5 * inductance * current * current,
        energy_density(field) * area * length,
    )


def perfect_ring_push(moment, ring, offset):
    """The push on a magnet on a perfect ring's axis, -(Phi/L) dPhi/dz, the ring having started
    with no current and no flux (A11.22): positive pushes the magnet away along +z."""
    if not ring.perfect:  # A11.22: only a ring with no resistance keeps its flux
        raise ValueError("a ring with resistance keeps no flux")

    def flux(z):
        return dipole_flux_on_axis(moment, ring.radius, z)

    return -(flux(offset) / ring.inductance) * slope(flux, offset)


def place_of_largest_push(radius):
    """z = a / sqrt(7): where Phi dPhi/dz, as z (a^2 + z^2)^-4, peaks."""
    return radius / sqrt(Quantity(7.0))
