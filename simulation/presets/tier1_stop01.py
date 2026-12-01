"""Tier 1's presets built at Stop 1 (build sprint t1a): the apex of a vertical throw, the drag preview, Galileo's gun on the tower, the long shot, the diagonal of YBC 7289, and the norms around the circle.

Each build function calls the Scene's public methods and nothing else, written out in full so its explainer can show the
very same code. Each carries its truncated theory's own error (A0.40, docs/guides/data.md). The specs and their sources are
docs/project/stops/stop01_specs.md, section 4.
"""

from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
    quoted,
    sqrt,
)
from mathematics.angles import degrees, polar
from mathematics.vector import Vector2
from simulation.datasets.ybc_7289 import YBC_7289
from simulation.presets.preset import Preset
from mathematics.quantity import Quantity
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error

# The drag preview's windows (T1-02): from each start, the acceleration k |v| v over the vacuum velocity (k = 0.005 per
# metre, a labelled choice), as (start, end, a_x, a_y) in m/s^2 written to four places.
DRAG_WINDOWS = (
    ("0.00", "0.25", "-1.4142", "-1.4142"),
    ("0.25", "0.50", "-1.2973", "-1.0721"),
    ("0.50", "0.75", "-1.1942", "-0.7796"),
    ("0.75", "1.00", "-1.1089", "-0.5314"),
    ("1.00", "1.25", "-1.0457", "-0.3196"),
    ("1.25", "1.50", "-1.0087", "-0.1332"),
    ("1.50", "1.75", "-1.0009", "0.0416"),
    ("1.75", "2.00", "-1.0229", "0.2201"),
    ("2.00", "2.25", "-1.0729", "0.4171"),
    ("2.25", "2.50", "-1.1473", "0.6452"),
    ("2.50", "2.75", "-1.2416", "0.9138"),
    ("2.75", "3.00", "-1.3518", "1.2296"),
)

# Galileo's four shots (T1-03), in braccia, from the Dialogo's Second Day, page 148.
BRACCIA = ("1000", "4000", "6000", "10000")


def braccio():
    """The braccio, 0.5671 m +- 0.0165 m, built from its ends as the language builds a range (A0.10)."""
    value, radius = decimal("0.5671", METRE), decimal("0.0165", METRE)
    return Quantity.from_ends(value.value, (value - radius).lower, (value + radius).upper, METRE)

# The level shots of T1-04: their ground distances in metres.
LONG_SHOTS = (("1 km", "1000"), ("10 km", "10000"), ("100 km", "100000"))

# The seven headings of T1-07, in degrees.
HEADINGS = ("0", "15", "30", "45", "60", "75", "90")


def long_shot(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    for name, distance in LONG_SHOTS:
        span = decimal(distance, METRE) / 4  # the top of a 45-degree shot is a quarter of its range
        scene.carry_model_error(
            f"the uniform field over the {name} shot's top",
            uniform_field_model_error(span, "earth"),
            "first omitted term",
            "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
        )
        scene.carry_model_error(
            f"the field's turning over the {name} shot",
            turning_model_error(decimal(distance, METRE), "earth"),
            "first omitted term",
            "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
        )
    for name, distance in LONG_SHOTS:
        speed = sqrt(decimal(distance, METRE) * surface_pull("earth"))  # the speed that lands a 45-degree shot at R
        ball = scene.add_object(
            f"Shot to {name}",
            x=Vector2(0.0 * METRE, 0.0 * METRE),
            v=polar(speed, degrees(decimal("45", DIMENSIONLESS))),
            a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
        )
        scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("150", SECOND))


def vertical_throw_apex(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("20.37", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("20", METRE_PER_SECOND)),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
    )
    scene.stop_at_time(decimal("2.0366", SECOND))


def air_preview(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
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
    scene.carry_model_error(
        "the preview's drag set from the vacuum velocity",
        quoted("1.19", METRE),
        "first omitted term",
        "the windowed drag less the full quadratic drag at k = 0.005 per metre, a standard-library "
        "integration at step 1e-4 s (the sprint's figures, docs/project/stops/stop01_specs.md, T1-02)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
    )
    for start, end, ax, ay in DRAG_WINDOWS:
        scene.schedule_acceleration(
            ball.id,
            decimal(start, SECOND),
            Vector2(decimal(ax, METRE_PER_SECOND_SQUARED), decimal(ay, METRE_PER_SECOND_SQUARED)),
            until=decimal(end, SECOND),
        )
    scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def galileos_cannon_on_the_tower(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    fall = sqrt(decimal("2", DIMENSIONLESS) * decimal("50", METRE) / surface_pull("earth"))  # the fall from 50 m
    scene.carry_model_error(
        "the uniform field over the fall",
        uniform_field_model_error(decimal("50", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the far shot",
        turning_model_error(decimal("5836", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    landing = None
    for braccia in BRACCIA:
        speed = decimal(braccia, DIMENSIONLESS) * braccio() / fall  # n braccia in the fall's time
        ball = scene.add_object(
            f"Shot {braccia} braccia",
            x=Vector2(0.0 * METRE, decimal("50", METRE)),
            v=Vector2(speed, 0.0 * METRE_PER_SECOND),
            a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
        )
        landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)


def ybc_7289_diagonal(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.add_object(
        "Corner",
        x=Vector2(decimal("30", METRE), decimal("30", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
    scene.stop_at_time(decimal("0.001", SECOND))


def _ybc_7289_evidence(scene):
    """Evidence: the tablet's diagonals beside Euclid's metric. The length of the place (1, 1) is
    sqrt 2, of (30, 30) is 30 sqrt 2, each worked as a Vector2's magnitude, beside 1;24,51,10 and
    42;25,35 as YBC 7289 writes them, sigma half the last sexagesimal place over sqrt 3 (A0.40)."""
    one, thirty = decimal("1", DIMENSIONLESS), decimal("30", DIMENSIONLESS)
    return [
        ("Euclid's metric: the diagonal of the unit square, sqrt 2", Vector2(one, one).magnitude(),
         YBC_7289["YBC 7289: the diagonal of the unit square, 1;24,51,10"]),
        ("Euclid's metric: the diagonal of the square of side 30, 30 sqrt 2",
         Vector2(thirty, thirty).magnitude(),
         YBC_7289["YBC 7289: the diagonal of the square of side 30, 42;25,35"]),
    ]


def norms_around_the_circle(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    for heading in HEADINGS:
        scene.add_object(
            f"Heading {heading}",
            x=Vector2(0.0 * METRE, 0.0 * METRE),
            v=polar(decimal("10", METRE_PER_SECOND), degrees(decimal(heading, DIMENSIONLESS))),
            a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
        )
    scene.stop_at_time(decimal("1", SECOND))



TIER1_STOP01_PRESETS = [
    Preset(
        "VERTICAL_THROW_APEX",
        "A ball thrown straight up, at its apex",
        "Thrown straight up at 20 m/s: at 2.0366 s the top, 20.366 m up, where the velocity's "
        "direction has no value; 0.4 ms later the ball is falling.",
        vertical_throw_apex,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=1,
        shows=("velocity", "components"),
        no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled",
    ),
    Preset(
        "AIR_PREVIEW",
        "An air preview: a drag that grows with the speed",
        "Thrown at 20 m/s and 45 degrees with a drag of 0.005 per metre times the speed, set in "
        "twelve windows from the vacuum velocity: the ball lands at 34.09 m, 0.16 s before the "
        "vacuum ball.",
        air_preview,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=1,
        shows=("velocity", "components"),
        no_evidence="a method case: a drag of the scenario's own coefficient, set in windows; no measured drag is modelled",
    ),
    Preset(
        "GALILEOS_CANNON_ON_THE_TOWER",
        "Galileo's gun on the tower",
        "Four level shots from 50 m, of 1000, 4000, 6000 and 10 000 braccia: all four land in "
        "3.19 s, 567 m, 2268 m, 3403 m and 5671 m out.",
        galileos_cannon_on_the_tower,
        focus="Shot 1000 braccia",
        view="plane",
        strobe=decimal("0.4", SECOND),
        tier=1,
        shows=("velocity", "components", "time graphs"),
        no_evidence="a thought experiment: Galileo's level shots from a tower, idealized; no measured shot is modelled",
    ),
    Preset(
        "LONG_SHOT",
        "A long shot: the field's turning",
        "Level shots at 45 degrees to 1, 10 and 100 km in the uniform field: the field's turning "
        "over the ground carries an error that grows with the range.",
        long_shot,
        focus="Shot to 100 km",
        view="plane",
        tier=1,
        shows=("velocity", "components"),
        no_evidence="a method case: the field's turning over the ground, idealized; no measured shot is modelled",
    ),
    Preset(
        "YBC_7289_DIAGONAL",
        "The diagonal of a square of side 30",
        "A corner at (30, 30) m: its place's length is 42.4264 m in Euclid's metric, the diagonal "
        "the Babylonian tablet gives as 42;25,35.",
        ybc_7289_diagonal,
        focus="Corner",
        view="plane",
        tier=1,
        shows=("position", "components"),
        evidence=_ybc_7289_evidence,
    ),
    Preset(
        "NORMS_AROUND_THE_CIRCLE",
        "Ten metres a second at seven headings",
        "Seven bodies, each at 10 m/s on a heading from 0 to 90 degrees: at 1 s they stand on "
        "a circle of radius 10 m in Euclid's norm.",
        norms_around_the_circle,
        focus="Heading 45",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=1,
        shows=("velocity", "components"),
        no_evidence="a method case: it shows what the step, the ranges or the arithmetic do, and no measured motion is modelled",
    ),
]
