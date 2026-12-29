"""Tier 1's curvilinear presets: paths prescribed as r(t), their acceleration split along the
tangent and the normal (Tier 1's re-opening 9). Each is built from its program, worlds/tier1/KEY.scene (Tier 1 is
cut over: language_spec.md 11.4). The evidence of three of them stays a Python function found by the key
(evidence_kept.py): the Moon's inverse square, Newton's moon test and Huygens's fall.

Proof: tier1.md, "Methods and proofs", `tier1_curvilinear.py`, the module."""

from mathematics.core.quantity import DIMENSIONLESS, SECOND, decimal
from mathematics.special.angles import PI
from simulation.epistemic.data import ModelError
from simulation.datasets.huygens_centrifuga import HUYGENS_FALL
from simulation.datasets.lunar_orbit import (
    LUNAR_ORBIT,
    centripetal_from_orbit,
    corrected_pull,
    corrected_terms,
    inverse_square_terms,
    quadrature,
    surface_pull_scaled,
)
from simulation.datasets.moon_test import (
    NEWTON_MOON,
    newton_distance,
    newton_period,
)
from simulation.presets.programs import from_programs
from simulation.mechanics.uniform_field import surface_pull


def _huygens_fall_evidence(scene):
    """Evidence: the height a body falls through in one second under the Earth's surface pull, half g,
    beside the fall Huygens printed (De vi centrifuga, Prop. V). The printed figure carries no
    uncertainty, so the comparison is undecided; its least count is the Rhineland quarter inch."""
    theory = "Huygens's g: the fall in one second at the Earth's surface pull, half g t^2"
    prediction = surface_pull("earth") * decimal("0.5", DIMENSIONLESS) * decimal("1", SECOND) ** 2
    return [(theory, prediction, HUYGENS_FALL)]


def _newton_moon_evidence(scene):
    """Evidence: the fall Newton's law gives the Moon in one minute, at 60 semidiameters by Picard's
    radius and 27 d 7 h 43 min, beside the fall Newton printed (Principia, Book III, Prop. IV)."""
    theory = "Newton's law: the Moon's pull at 60 semidiameters, its fall in one minute"
    omega = 2.0 * PI / newton_period()
    prediction = newton_distance() * omega * omega * decimal("0.5", DIMENSIONLESS) * decimal("60", SECOND) ** 2
    return [(theory, prediction, NEWTON_MOON["Newton's moon test, the Moon's fall in one minute"])]


def _moon_inverse_square_evidence(scene):
    """Evidence: the Moon's centripetal acceleration 4 pi^2 a / T^2, from JPL's mean distance and
    the IERS sidereal month, beside the surface pull g_E carried out by the inverse square,
    g_E (a_E / a)^2 (IERS Table 1.1). The bare law's model error is its omitted shares in
    quadrature: the Moon's mass, the Earth's spin and figure, the Sun's tide, the eccentricity
    (lunar_orbit.inverse_square_terms); the second row puts the first four back and keeps the
    eccentricity and the Sun's next order (A0.40, item 72)."""
    measurement = centripetal_from_orbit()
    distance = LUNAR_ORBIT["The Moon's mean distance, the semimajor axis of JPL's mean ellipse (DE405/LE405)"].value
    bare = surface_pull_scaled(distance)
    terms = inverse_square_terms()
    bare_error = ModelError(
        bare * quadrature([share for _, share in terms]),
        "first omitted term",
        "lunar_orbit.inverse_square_terms: " + "; ".join(name for name, _ in terms)
        + ", in quadrature; mu, J2 and g_E from IERS 2010 Table 1.1, the spin from Table 1.2, "
        "e from JPL's mean elements, n_E / n from IERS eqs. (5.43) and (5.44)",
    )
    corrected = corrected_pull(distance)
    corrected_error = ModelError(
        corrected * quadrature(corrected_terms()),
        "first omitted term",
        "lunar_orbit.corrected_terms: the eccentricity's (3/2) e^2 and the Sun's (n_E/n)^3, in quadrature",
    )
    return [
        ("Inverse square: g_E (a_E / a)^2, the surface pull carried to the Moon", bare, measurement,
         bare_error),
        ("Inverse square with the Moon's mass, the Earth's spin and figure, and the Sun's tide",
         corrected, measurement, corrected_error),
    ]


TIER1_CURVILINEAR_PRESETS = from_programs(
    1,
    (
        "UNIFORM_CIRCLE",
        "WHEEL_SPUN_UP",
        "CAR_THROUGH_A_BEND",
        "PROJECTILE_DECOMPOSED",
        "CYCLOID_CUSP",
        "MOON_CENTRIPETAL",
        "MOON_CENTRIPETAL_AS_NEWTON",
        "NEWTONS_POLYGON",
        "HUYGENS_CENTRIFUGA",
        "S_BEND",
    ),
)
