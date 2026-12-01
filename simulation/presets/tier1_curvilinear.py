"""Tier 1's curvilinear presets: paths prescribed as r(t), their acceleration split along the
tangent and the normal (Tier 1's re-opening 9). Each build function calls the Scene's public
methods and nothing else, written out in full so its explainer can show the very same code.

Proof: tier1.md, "Methods and proofs", `tier1_curvilinear.py`, the module."""

from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
    sqrt,
)
from physics.kinematics import curvilinear
from mathematics.angles import PI, degrees, polar
from physics.kinematics.polygon import polygon_path
from mathematics.vector import Y_HAT2, Vector, Vector2
from simulation.data import ModelError
from simulation.datasets.huygens_centrifuga import HUYGENS_FALL, HUYGENS_G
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
    MOON_MEAN_DISTANCE,
    MOON_SIDEREAL_PERIOD,
    newton_distance,
    newton_period,
)
from simulation.presets.preset import Preset
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error


def uniform_circle(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    centre = Vector.zero(2, METRE)
    stone = curvilinear.circle(centre, decimal("2", METRE), Quantity(0.0), decimal("3", SECOND**-1))
    scene.add_path("Stone", stone, pole=centre)
    scene.stop_at_time(decimal("2.1", SECOND))


def wheel_spun_up(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    hub = Vector.zero(2, METRE)
    valve = curvilinear.circle(
        hub, decimal("0.336", METRE), Quantity(0.0), 0.0 * SECOND**-1, decimal("4", SECOND**-2)
    )
    scene.add_path("Valve", valve, pole=hub)
    scene.stop_at_time(decimal("5", SECOND))


def car_through_a_bend(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    centre = Vector2(0.0 * METRE, decimal("120", METRE))
    car = curvilinear.circle(
        centre,
        decimal("120", METRE),
        -0.5 * PI,
        decimal("0.1", SECOND**-1),
        decimal("0.0125", SECOND**-2),
    )
    scene.add_path("Car", car, pole=centre)
    scene.stop_at_time(decimal("9", SECOND))


def projectile_decomposed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("10.19", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("40.74", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = curvilinear.constant_acceleration(
        Vector.zero(2, METRE),
        polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        pull * Y_HAT2,
    )
    scene.add_path("Ball", ball)
    scene.stop_at_time(decimal("2.886", SECOND))


def cycloid_cusp(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    rim = curvilinear.cycloid(
        Vector.zero(2, METRE), decimal("0.336", METRE), decimal("20", SECOND**-1)
    )
    scene.add_path("Valve", rim)
    scene.stop_at_time(decimal("0.628", SECOND))


def moon_centripetal(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    earth = Vector.zero(2, METRE)
    moon = curvilinear.circle(
        earth, MOON_MEAN_DISTANCE, Quantity(0.0), 2.0 * PI / MOON_SIDEREAL_PERIOD
    )  # the fact sheet's figures, datasets/moon_test.py (P1)
    scene.add_path("Moon", moon, pole=earth)
    scene.stop_at_time(decimal("2361600", SECOND))


def moon_as_newton(scene):
    """Newton's Moon (Principia, Book III, Prop. IV): the 60 semidiameters he computes with, by
    Picard's radius, once round in 27 d 7 h 43 min. Read from simulation/datasets/moon_test.py (Pass 1, P2)."""
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    earth = Vector.zero(2, METRE)
    moon = curvilinear.circle(earth, newton_distance(), Quantity(0.0), 2.0 * PI / newton_period())
    scene.add_path("Moon", moon, pole=earth)
    scene.stop_at_time(decimal("2361600", SECOND))


def newtons_polygon(scene):
    """Newton's polygon (Principia, Book I, Prop. 1): four bodies without a mass kicked toward the Earth at 6, 12, 24 and
    48 equal intervals of one month's turn about the Moon's circle (Pass 1, P7)."""
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    earth = Vector.zero(2, METRE)
    for n in (6, 12, 24, 48):
        scene.add_path(f"{n} kicks a turn", polygon_path(earth, MOON_MEAN_DISTANCE, MOON_SIDEREAL_PERIOD, n),
                       pole=earth)
    scene.stop_at_time(MOON_SIDEREAL_PERIOD)


def huygens_centrifuga(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    centre = Vector.zero(2, METRE)
    speed = sqrt(HUYGENS_G * decimal("1", METRE))  # √(g r), g as Huygens printed it (P3)
    ball = curvilinear.circle(centre, decimal("1", METRE), Quantity(0.0), speed / decimal("1", METRE))
    scene.add_path("Ball on the circle", ball, pole=centre)
    stone = scene.add_object(
        "Stone let fall",
        x=Vector2(decimal("2", METRE), decimal("0.5", METRE)),
        v=Vector.zero(2, METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -HUYGENS_G),
    )
    scene.watch_position(stone.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("2.01", SECOND))


def s_bend(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    road = curvilinear.sine(
        Vector.zero(2, METRE),
        decimal("15", METRE_PER_SECOND),
        decimal("20", METRE),
        PI / decimal("100", METRE),
    )
    scene.add_path("Car", road)
    scene.stop_at_time(decimal("13.34", SECOND))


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


def _preset(key, name, description, build, focus, strobe, evidence=None, no_evidence=None):
    return Preset(key, name, description, build, focus=focus, view="plane",
                  strobe=decimal(strobe, SECOND), tier=1, evidence=evidence,
                  no_evidence=no_evidence)  # fmt: skip


TIER1_CURVILINEAR_PRESETS = [
    _preset("UNIFORM_CIRCLE", "Uniform circular motion",
            "A stone on a 2 m circle at 3 rad/s: 6 m/s, and an acceleration of 18 m/s² = v²/r "
            "toward the centre, turning with it.", uniform_circle, "Stone", "0.25", no_evidence="an idealized motion on a given curve with the scenario's own numbers: no measured motion is modelled"),
    _preset("WHEEL_SPUN_UP", "A wheel spun up",
            "A valve on a 0.336 m wheel spun up at 4 rad/s² from rest: a tangential part of "
            "1.344 m/s² throughout, a normal part of 134.4 m/s² at 5 s.", wheel_spun_up, "Valve",
            "0.5", no_evidence="an idealized motion on a given curve with the scenario's own numbers: no measured motion is modelled"),  # fmt: skip
    _preset("CAR_THROUGH_A_BEND", "A car speeding up through a bend",
            "A 120 m bend entered at 12 m/s, speeding up at 1.5 m/s²: the normal part grows from "
            "1.2 to 5.42 m/s² by 9 s.", car_through_a_bend, "Car", "1", no_evidence="an idealized motion on a given curve with the scenario's own numbers: no measured motion is modelled"),
    _preset("PROJECTILE_DECOMPOSED", "The projectile decomposed",
            "Thrown at 20 m/s and 45°: g splits into -g sin θ along the path and g cos θ across "
            "it, and the apex's radius of curvature is v_x²/g = 20.41 m.", projectile_decomposed,
            "Ball", "0.25", no_evidence="an idealized motion on a given curve with the scenario's own numbers: no measured motion is modelled"),  # fmt: skip
    _preset("CYCLOID_CUSP", "A point on a rolling wheel",
            "A valve on a wheel rolling at 6.72 m/s: at the top 13.44 m/s and ρ = 4R = 1.344 m; "
            "at the ground it stops, and ρ shrinks to zero.", cycloid_cusp, "Valve", "0.05", no_evidence="an idealized motion on a given curve with the scenario's own numbers: no measured motion is modelled"),
    _preset("MOON_CENTRIPETAL", "The Moon's centripetal acceleration",
            "384 400 km from the Earth, once round in 27.3217 days: 1.0232 km/s and 2.7233 mm/s² "
            "toward the Earth.", moon_centripetal, "Moon", "86400",
            evidence=_moon_inverse_square_evidence),
    _preset("MOON_CENTRIPETAL_AS_NEWTON", "The Moon's centripetal acceleration, as Newton had it",
            "60 Earth semidiameters by Picard's radius, once round in 27 d 7 h 43 min: about "
            "1018 m/s and 2.7086 mm/s², 0.54 % below the modern run.", moon_as_newton, "Moon",
            "86400", evidence=_newton_moon_evidence),
    _preset("NEWTONS_POLYGON", "Newton's polygon: kicks at equal intervals",
            "Four kicks toward the Earth per turn, 6, 12, 24 and 48, on the Moon's circle: each polygon's gap "
            "from the circle lies within its model error R(ωΔt)²/8, and its triangles from the centre are equal.",
            newtons_polygon, "6 kicks a turn", "86400", no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled"),
    _preset("HUYGENS_CENTRIFUGA", "Huygens's De vi centrifuga",
            "A ball on a 1 m circle at the speed a stone gains falling half the radius: its "
            "acceleration v²/r is g, 9.8 m/s².", huygens_centrifuga, "Ball on the circle",
            "0.1", evidence=_huygens_fall_evidence),  # fmt: skip
    _preset("S_BEND", "An S-bend",
            "A road y = 20 sin(πx/100) m driven at 15 m/s along: the curvature is -0.01974/m at "
            "the first crest, zero at 100 m, and +0.01974/m at the second.", s_bend, "Car", "1", no_evidence="an idealized motion on a given curve with the scenario's own numbers: no measured motion is modelled"),
]
