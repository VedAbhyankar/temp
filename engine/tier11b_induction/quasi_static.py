"""The quasi-static ratio: how far 11b's fields, those of the sources' present state, can be
trusted. Light crosses a scene of size l in l/c; while that is short beside the time T over
which a source changes, the field has caught up with its source everywhere in the scene.

    epsilon = l / (c T)

The ratio is read in every run and flagged above the scene's tolerance (A11.26); 11c bounds
the error it measures: proven for a point charge, a point magnet and a loop on its axis in
uniform motion, estimated of order epsilon^2 for a loop elsewhere and for a changing source.

Derivation: docs/tier_notes/tier11b.md, "What the model leaves out".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    decimal,
    require,
)
from engine.tier5_gravitation.calculus import sqrt
from engine.tier11a_charge.units import SPEED_OF_LIGHT

TOLERANCE = decimal("1e-3", DIMENSIONLESS)  # the scene's default: a part in a thousand


def quasi_static_ratio(size, time_scale):
    """epsilon = l / (c T): light's crossing time over the sources' shortest time (A11.26)."""
    require(size, METRE, "a scene's size")
    require(time_scale, SECOND, "a source's time scale")
    if time_scale.lower <= 0.0:  # A11.26: a source changing in no time has no quasi-static limit
        raise ValueError(f"a source's time scale is above zero, not {time_scale!r}")
    return size / (SPEED_OF_LIGHT * time_scale)


SOURCES = ("charge", "magnet", "ring on its axis", "ring", "changing")


def field_error(ratio, source):
    """The relative error of the quasi-static field, the present state's, at quasi-static
    ratio epsilon = l / (c T), for a `source` of SOURCES (A11.26): {"size", "proven",
    "source", "field"}. "proven" says whether `size` is a proven bound or an estimate of the
    error's order.

    Re-opened at Tier 11c (A11.48). For a source moving uniformly across the scene, T = l / |v|
    and epsilon = |v| / c = beta exactly, and the exact field is the rest field carried by
    Lorentz's transformation (11c's retarded.boosted_floats):

    - "charge": a point charge's E and B, proven within beta^2 / (1 - beta^2) (11a's
      magnetic.present_field_bound);
    - "magnet": a point magnet's B, proven within (gamma - 1)(1 + 6 gamma), near 3.5 beta^2
      (magnetic.present_dipole_bound). On the axis of a magnet moving along its moment the
      error is exactly 1 - gamma^-3, near 1.5 beta^2, above the point charge's bound;
    - "ring on its axis": a loop's B at places on its axis, the loop moving along it, proven
      within 1 - gamma^-3 (magnetic.ring_axis_bound);
    - "ring": a loop's B off its axis, estimated of order epsilon^2: beside the wire its field
      has no floor from which a relative bound would follow;
    - "changing": a source that changes in place at the rate 1 / T, as a ring whose current
      changes. The retarded field expanded in r / c has no term of first order: p(t - r/c) /
      r^3 + p'(t - r/c) / (c r^2) = p(t) / r^3 - p''(t) / (2 c^2 r) + ..., the two first-order
      terms cancelling, so the error is of order epsilon^2, estimated.

    Each bound is on B ("field"). A carried magnet's E, 11b's (v . grad) A, leaves out the
    electric dipole v x m / c^2 a moving magnet carries: its field, of the size of E itself,
    has no curl, so its work round every closed loop is zero and no EMF, current or push
    changes. A ratio not surely below 1 has no quasi-static limit."""
    if ratio.upper >= 1.0:  # A11.26: light slower than the source's change: no limit
        raise ValueError(f"a quasi-static ratio surely below 1 has a limit, not {ratio!r}")
    if source not in SOURCES:  # A11.26: a bound is proven for a named kind of source alone
        raise ValueError(f"a source is one of {SOURCES}, not {source!r}")
    beta2 = ratio * ratio
    s = sqrt(1.0 - beta2)
    if source == "charge":  # A11.26, A11.48: Heaviside's field, proven
        size, proven = beta2 / (1.0 - beta2), True
    elif source == "magnet":  # A11.26, A11.48: the carried dipole, proven at every place
        excess = beta2 / (s * (1.0 + s))  # gamma - 1
        size, proven = excess * (7.0 + 6.0 * excess), True
    elif source == "ring on its axis":  # A11.26: the carried loop on its axis, proven
        size, proven = beta2 * (1.0 + s + s * s) / (1.0 + s), True
    else:  # A11.26: a ring off its axis, or a changing source: the order, estimated
        size, proven = beta2, False
    return {"size": size, "proven": proven, "source": source, "field": "B"}


def flagged(ratio, tolerance=TOLERANCE):
    """Whether the ratio may pass the tolerance: the run is then outside 11b's domain (A11.26)."""
    return ratio.upper > tolerance.lower


def time_scale_of_oscillation(angular_frequency):
    """1/omega: the time over which a source oscillating at omega changes by a radian."""
    return 1.0 / angular_frequency


def time_scale_of_passage(size, speed):
    """l / |v|: the time a source moving at v takes to cross a length l of its field."""
    return size / abs(speed)
