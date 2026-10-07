"""The quasi-static ratio: how far 11b's fields, those of the sources' present state, can be
trusted. Light crosses a scene of size l in l/c; while that is short beside the time T over
which a source changes, the field has caught up with its source everywhere in the scene.

    epsilon = l / (c T)

The ratio is read in every run and flagged above the scene's tolerance (A11.26); 11c bounds
the error it measures, epsilon^2 / (1 - epsilon^2) for a source in uniform motion.

Derivation: docs/tier_notes/tier11b.md, "What the model leaves out".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    decimal,
    require,
)
from engine.tier11a_charge.units import SPEED_OF_LIGHT

TOLERANCE = decimal("1e-3", DIMENSIONLESS)  # the scene's default: a part in a thousand


def quasi_static_ratio(size, time_scale):
    """epsilon = l / (c T): light's crossing time over the sources' shortest time (A11.26)."""
    require(size, METRE, "a scene's size")
    require(time_scale, SECOND, "a source's time scale")
    if time_scale.lower <= 0.0:  # A11.26: a source changing in no time has no quasi-static limit
        raise ValueError(f"a source's time scale is above zero, not {time_scale!r}")
    return size / (SPEED_OF_LIGHT * time_scale)


def field_error_bound(ratio):
    """epsilon^2 / (1 - epsilon^2): the relative error of the quasi-static field, the present
    state's, at quasi-static ratio epsilon = l / (c T) (A11.26).

    Re-opened at Tier 11c, which bounds it (A11.48). For a source moving uniformly across
    the scene, T = l / |v| and epsilon = |v| / c = beta exactly, and the present field errs by
    at most beta^2 / (1 - beta^2), proven (11a's magnetic.present_field_bound). For a source
    that oscillates, T = 1 / omega, the retarded field expanded in r / c has no term of first
    order: p(t - r/c) / r^3 + p'(t - r/c) / (c r^2) = p(t) / r^3 - p''(t) / (2 c^2 r) + ...,
    the two first-order terms cancelling, so the error's leading term is epsilon^2 there too,
    estimated and not bounded. A ratio not surely below 1 has no quasi-static limit."""
    if ratio.upper >= 1.0:  # A11.26: light slower than the source's change: no limit
        raise ValueError(f"a quasi-static ratio surely below 1 has a limit, not {ratio!r}")
    return ratio * ratio / (1.0 - ratio * ratio)


def flagged(ratio, tolerance=TOLERANCE):
    """Whether the ratio may pass the tolerance: the run is then outside 11b's domain (A11.26)."""
    return ratio.upper > tolerance.lower


def time_scale_of_oscillation(angular_frequency):
    """1/omega: the time over which a source oscillating at omega changes by a radian."""
    return 1.0 / angular_frequency


def time_scale_of_passage(size, speed):
    """l / |v|: the time a source moving at v takes to cross a length l of its field."""
    return size / abs(speed)
