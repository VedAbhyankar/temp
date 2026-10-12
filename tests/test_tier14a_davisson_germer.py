"""Tier 14a's trigger to leave: Davisson and Germer's electron beams on a nickel crystal, whose
directions move with the beam's energy.

In Tier 11d's vocabulary the grating condition d sin(theta) = n lambda describes light. A beam of
classical particles (Tiers 1, 2 and 7) carries no wavelength: a particle that meets a rigid facet
leaves it along the mirror image of its velocity, v' = v - 2 (v . n) n (Tier 1's reflect), and
scaling v by any speed scales v' by the same factor, so its direction is the same at every
energy. Whatever facets a surface holds, the classical directions do not move with the voltage.
Davisson and Germer's beams do: a plane grating beam in the {100}-azimuth rose from colatitude
85 degrees at 32.0 V to 60 degrees at 42.5 V (Phys. Rev. 30, 705 (1927), Table II, p. 725), and
the strongest space lattice beam lies at 50 degrees for 54 V and its {100} companion at 44 degrees
for 65 V (Table I, p. 722). The figures are traced in docs/tier_notes/tier14a.md, "The trigger".
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    Quantity,
)
from engine.tier1_vectors.angles import PI, polar
from engine.tier1_vectors.handedness import reflect
from engine.tier1_vectors.vector import Vector2
from engine.tier14a_waves_of_matter import diffraction

ANGSTROM = 1e-10
ELECTRON_MASS = 9.1093837015e-31  # kg, CODATA 2018
VOLT = 1.602176634e-19  # J per volt for one electron, exact by the SI of 2019
TABLE_II_100 = ((32.0, 85.0), (42.5, 60.0))  # (V, colatitude in degrees), Table II, {100}
BOUND_DEGREES = 4.0  # the paper's offsets of a beam from its grating line, 0 to 4 degrees (p. 730)


def classical_colatitude_degrees(volts, facet_tilt):
    """The colatitude of a classical electron of energy e V, incident along the normal, after
    it meets a rigid facet tilted by facet_tilt (radians) from the surface: the angle of the
    mirror image of its velocity to the reversed beam (Tier 1's reflect)."""
    speed = math.sqrt(2.0 * volts * VOLT / ELECTRON_MASS)  # m/s, below c
    incoming = Vector2(Quantity(0.0, METRE_PER_SECOND), Quantity(-speed, METRE_PER_SECOND))
    normal = polar(Quantity(1.0, DIMENSIONLESS), 0.5 * PI - Quantity(facet_tilt, DIMENSIONLESS))
    across, up = reflect(incoming, normal).components
    return math.degrees(math.atan2(abs(across.value), up.value))


def test_classical_particles_leave_a_facet_at_one_angle_whatever_the_voltage():
    # The measured beam moved by 25 degrees between 32.0 V and 42.5 V; the classical direction
    # off every facet tilt from 0 to 45 degrees moves by nothing (to rounding).
    (low_v, low_theta), (high_v, high_theta) = TABLE_II_100
    for tilt_degrees in range(0, 46, 5):
        tilt = math.radians(tilt_degrees)
        moved = classical_colatitude_degrees(high_v, tilt) - classical_colatitude_degrees(low_v, tilt)
        assert abs(moved) < 1e-9
        assert abs((high_theta - low_theta) - moved) > 2.0 * BOUND_DEGREES  # the classical miss


def test_a_beam_of_54_ev_electrons_peaks_at_fifty_degrees_on_nickel():
    # The first order of the row, sin(theta) = lambda / d, with lambda from de Broglie (A14a.5),
    # within the paper's 4 degree bound on a beam's angle.
    row = Quantity(2.15 * ANGSTROM, METRE)
    first = [theta for m, theta in diffraction.beam_orders(row, 54.0 * diffraction.ELECTRON_VOLT)
             if m == 1]
    assert abs(math.degrees(first[0].value) - 50.0) <= BOUND_DEGREES


def test_the_first_order_moves_with_the_voltage_as_the_beams_do():
    # de Broglie's first order falls from 50.9 degrees at 54 V to 45.0 degrees at 65 V; the
    # measured beams lie at 50 and 44 degrees (Table I), each inside the 4 degree bound.
    row = Quantity(2.15 * ANGSTROM, METRE)
    for volts, measured in ((54.0, 50.0), (65.0, 44.0)):
        orders = diffraction.beam_orders(row, volts * diffraction.ELECTRON_VOLT)
        first = [theta for m, theta in orders if m == 1][0]
        assert abs(math.degrees(first.value) - measured) <= BOUND_DEGREES
