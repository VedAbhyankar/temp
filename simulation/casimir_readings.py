"""The Casimir calculator's figures, as plain rows: the 1+1 lattice's energy against
-pi hbar c / (24 L) at each N, and the 3D plates' energy and pressure (A17a.1).

Each figure is a closed form of engine/tier17a_fields and of the electromagnetic field's
plate result derived in docs/tier_notes/tier17a.md. Nothing here is fitted or measured.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity
from engine.tier1_vectors.angles import PI
from engine.tier9_oscillation.units import LIGHT
from engine.tier17a_fields import casimir
from engine.tier17a_fields.units import HBAR

LATTICE_COUNTS = (200, 400, 800)
LATTICE_SPACING = Quantity(1e-9, METRE)  # a lattice spacing of one nanometre
PLATE_SEPARATION = Quantity(1e-6, METRE)  # the plates at one micrometre


def lattice_rows(counts=LATTICE_COUNTS, spacing=LATTICE_SPACING):
    """One row per N: the box length L = (N + 1) a in m, the Casimir energy from the modes in J,
    -pi hbar c / (24 L) in J, their relative deviation, the predicted pi^2 / (240 M^2) for M = N +
    1,
    and the energy's relative radius (A0.5)."""
    rows = []
    for count in counts:
        energy = casimir.casimir_energy(count, spacing)
        length = casimir.box_length(count, spacing)
        continuum = casimir.continuum_casimir_energy(length)
        sites = count + 1
        rows.append(
            {
                "N": count,
                "length": length.value,
                "casimir": energy.value,
                "continuum": continuum.value,
                "deviation": energy.value / continuum.value - 1.0,
                "predicted": PI.value * PI.value / (240.0 * sites * sites),
                "radius": energy.radius / abs(energy.value),
            }
        )
    return rows


def plate_energy_per_area(separation):
    """E/A = -pi^2 hbar c / (720 d^3), in J/m^2: the electromagnetic field between two perfect
    conductors (two polarisations; a massless Dirichlet scalar gives half of it)."""
    return (
        (PI * PI * HBAR * LIGHT)
        * (-1.0 / 720.0)
        / (separation * separation * separation)
    )


def plate_pressure(separation):
    """F/A = -pi^2 hbar c / (240 d^4), in Pa: the attraction of the two plates per unit area."""
    return (
        (PI * PI * HBAR * LIGHT)
        * (-1.0 / 240.0)
        / (separation * separation * separation * separation)
    )


def plate_figures(separation=PLATE_SEPARATION):
    """The 3D plates at a separation: the energy per area and the pressure, both as values."""
    energy = plate_energy_per_area(separation)
    pressure = plate_pressure(separation)
    return {
        "separation": separation.value,
        "energy_per_area": energy.value,
        "pressure": pressure.value,
        "pressure_radius": pressure.radius / abs(pressure.value),
    }
