"""The quasi-static ratio: how far 11b's fields, those of the sources' present state, can be
trusted. Light crosses a scene of size l in l/c; while that is short beside the time T over
which a source changes, the field has caught up with its source everywhere in the scene.

    epsilon = l / (c T)

The ratio is read in every run and flagged above the scene's tolerance (A11.26); 11c bounds
the error it measures.

Derivation: docs/notes/tier_notes/tier11b.md, "What the model leaves out".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal, require
from physics.electromagnetism.charge.units import SPEED_OF_LIGHT

TOLERANCE = decimal("1e-3", DIMENSIONLESS)  # the scene's default: a part in a thousand


def quasi_static_ratio(size, time_scale):
    """epsilon = l / (c T): light's crossing time over the sources' shortest time (A11.26)."""
    require(size, METRE, "a scene's size")
    require(time_scale, SECOND, "a source's time scale")
    if time_scale.lower <= 0.0:  # A11.26: a source changing in no time has no quasi-static limit
        raise ValueError(f"a source's time scale is above zero, not {time_scale!r}")
    return size / (SPEED_OF_LIGHT * time_scale)


def flagged(ratio, tolerance=TOLERANCE):
    """Whether the ratio may pass the tolerance: the run is then outside 11b's domain (A11.26)."""
    return ratio.upper > tolerance.lower


def time_scale_of_oscillation(angular_frequency):
    """1/omega: the time over which a source oscillating at omega changes by a radian."""
    return 1.0 / angular_frequency


def time_scale_of_passage(size, speed):
    """l / |v|: the time a source moving at v takes to cross a length l of its field."""
    return size / abs(speed)
