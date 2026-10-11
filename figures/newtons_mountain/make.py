"""Newton's mountain, drawn from the preset NEWTONS_MOUNTAIN.

Run: python3 -m figures.newtons_mountain.make
The script runs the preset's start, reads the planet's pull, the mountain's pull and the bob's
acceleration through simulation.readings, and writes newtons_mountain.svg (and its .html page)
beside this file. The drawing takes every number from the reading; the radius of the hemisphere
is the preset's own constant.
"""

import math
from pathlib import Path

from figures.lib import marks, runs, style
from figures.lib.bodies import ground, hemisphere, point
from figures.lib.canvas import Canvas
from figures.lib.caption import Caption
from figures.lib.geometry import Box, Frame, P
from simulation.presets import tier5_newton_2

PRESET = "NEWTONS_MOUNTAIN"
BOB = "Bob at the foot"
EXAGGERATION = 1000.0  # the mountain's pull drawn this many times its true size
PX_PER_MS2 = 10.0  # the force panel's scale: page pixels per m/s^2
WIDTH, HEIGHT = 780, 470
OUT = Path(__file__).resolve().parent / "newtons_mountain.svg"
MAGNITUDES = style.Magnitudes(1e-3, 1e2, "m/s^2", log=True)  # colour as magnitude, decades


def _reading():
    """The planet's pull, the mountain's pull and the bob's acceleration at the start (t = 0 s)."""
    snapshot = runs.start_snapshot(PRESET)
    planet = runs.field(snapshot, "planet's pull")["g"]
    mountain = runs.field(snapshot, "uniform field")["g"]
    acceleration = runs.body(snapshot, BOB)["a"]
    return planet, mountain, acceleration


def _mountain_panel(canvas, radius):
    """The hemisphere to scale, its base's dimension, the scale bar and the bob at the rim."""
    canvas.text(P(40, 34), "The mountain, to scale", style.SMALL, style.INK)
    frame = Frame(Box(40, 60, 350, 340), (-2 * radius - 800, 800), (-600, radius + 600))
    centre, rim = frame(-radius, 0), frame(0, 0)
    hemisphere(canvas, centre, frame.length(radius), "Newton's mountain", label=True)
    marks.dimension_line(canvas, rim, centre, f"a = {radius / 1000:.2f} km (3 miles)", offset=16.0)
    left_end = frame(-2 * radius - 800, 0)  # the name sits under the line's left end, away from the bob
    ground(canvas, left_end, frame(800, 0), name="ground", label=True, anchor=left_end + P(40, 0),
           prefer=((0, 1),))  # fmt: skip
    point(canvas, rim, "bob", label=True)
    marks.scale_bar(canvas, P(60, 412), frame.length(2000.0), "2 km")
    return rim


def _force_panel(canvas, planet, mountain, drawn):
    """The two pulls on the bob, the mountain's drawn 1000 times, the resultant and its angle.

    drawn: the resultant's components as drawn (the planet's pull plus the exaggerated mountain's)."""
    canvas.text(P(440, 34), "The two pulls on the bob, to the scale bar", style.SMALL, style.INK)
    at = P(610, 200)
    # The arrows are drawn before the origin's name, so the name is placed clear of every arrow.
    tip_mountain, _ = marks.vector(
        canvas, at, mountain, PX_PER_MS2, MAGNITUDES, "mountain's pull", factor=EXAGGERATION
    )
    across, up = mountain["components"][0]["value"], mountain["components"][1]["value"]
    marks.exaggeration(
        canvas,
        tip_mountain,
        EXAGGERATION,
        [
            "the mountain's pull",
            f"true {abs(across):.5f} m/s^2 across",
            f"and {up:.5f} m/s^2 up",
        ],
    )
    marks.vector(canvas, at, planet, PX_PER_MS2, MAGNITUDES, "Earth's pull, down")
    marks.arrow(
        canvas, at, at + PX_PER_MS2 * P(drawn[0], -drawn[1]), "resultant (plumb line)",
        ink=style.INK_2, dash="5 3",
    )  # fmt: skip
    marks.origin_name(canvas, at, "bob", away=(1, -1))  # the pulls' origin, after all three arrows
    marks.angle_arc(
        canvas, at, -math.pi / 2, math.atan2(drawn[1], drawn[0]), 40.0,
        f"{_degrees(drawn):.1f}° drawn",
    )  # fmt: skip
    marks.scale_bar(canvas, P(460, 412), PX_PER_MS2 * 5.0, "5 m/s^2")


def _degrees(drawn):
    """The drawn resultant's angle from the Earth's vertical, in degrees."""
    return math.degrees(math.atan2(-drawn[0], -drawn[1]))


def _true_arcseconds(acceleration):
    """The plumb line's true tilt from the Earth's vertical, from the bob's acceleration, in ″."""
    x, y = acceleration["components"][0]["value"], acceleration["components"][1]["value"]
    return math.degrees(math.atan2(-x, -y)) * 3600.0


def build():
    """The figure's canvas and its caption, from the preset's start; nothing is written."""
    planet, mountain, acceleration = _reading()
    radius = tier5_newton_2.HEMISPHERE_RADIUS.value  # metres, the preset's own constant
    drawn = _drawn(planet, mountain)
    canvas = Canvas(WIDTH, HEIGHT, "Newton's mountain: a plumb line tilts toward the rock")
    _mountain_panel(canvas, radius)
    _force_panel(canvas, planet, mountain, drawn)
    caption = Caption(
        idea="A mountain's pull tilts a plumb line by 78 arcseconds",
        look_at="Look at the angle at the bob between the Earth's pull and the dashed resultant, "
        "the plumb line.",
        shows="Left: the hemisphere of rock three miles high, to scale, its base's radius a from the "
        "bob at its rim. Right: the two pulls on the bob, to the scale bar; the mountain's pull is "
        "drawn 1000 times its true size (the red ring), so the resultant tilts "
        f"{_degrees(drawn):.1f} degrees as drawn. The run's acceleration gives "
        f"{_true_arcseconds(acceleration):.1f} arcseconds.",
        source=f"Preset {PRESET} at t = 0 s, read through simulation.readings: the planet's pull "
        f"{abs(planet['components'][1]['value']):.5f} m/s^2 down; the mountain's pull (a uniform "
        f"field) {abs(mountain['components'][0]['value']):.7f} m/s^2 across and "
        f"{mountain['components'][1]['value']:.7f} m/s^2 up; the radius a = {radius:.2f} m. Maskelyne "
        "gave 1' 18\" in 1775 (Phil. Trans. 65, p. 496).",
    )
    return canvas, caption


def _drawn(planet, mountain):
    """The drawn resultant's components: the planet's pull plus the mountain's, exaggerated."""
    x = planet["components"][0]["value"] + EXAGGERATION * mountain["components"][0]["value"]
    y = planet["components"][1]["value"] + EXAGGERATION * mountain["components"][1]["value"]
    return x, y


def main():
    canvas, caption = build()
    path = canvas.write(OUT, caption)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
