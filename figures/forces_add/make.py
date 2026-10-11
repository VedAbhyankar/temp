"""Forces add as vectors, drawn from the preset FORCES_ADD (Tier 2).

Run: python3 -m figures.forces_add.make
The script runs the preset's start and reads the box's two pulls, its net force and its
acceleration through simulation.readings. It writes forces_add.svg (and its .html page) beside
this file. Every length on the page is the reading's value times one stated scale.
"""

import math
from pathlib import Path

from figures.lib import marks, runs, style
from figures.lib.canvas import Canvas
from figures.lib.caption import Caption
from figures.lib.geometry import P

PRESET = "FORCES_ADD"
BOX = "Box"  # the body the preset names
PX_PER_NEWTON = 30.0  # the scale of every force arrow: page pixels per newton
WIDTH, HEIGHT = 560, 400
OUT = Path(__file__).resolve().parent / "forces_add.svg"
MAGNITUDES = style.Magnitudes(1.0, 6.0, "N")  # colour as magnitude, in newtons


def _components(figure):
    """A reading's components as floats."""
    return [c["value"] for c in figure["components"]]


def _reading():
    """The box's pulls, its net force and its acceleration at the start of the run."""
    body = runs.body(runs.start_snapshot(PRESET), BOX)
    return body["forces"]["east"], body["forces"]["north"], body["net_force"], body["a"], body["mass"]


def _range(figure):
    """A reading's largest component radius, as the range it carries: '0' or '± r'."""
    radius = max(c["radius"] for c in figure["components"])
    return "0" if radius == 0.0 else f"± {radius:.1e}"


def build():
    """The figure's canvas and its caption, from the preset's start; nothing is written."""
    east, north, net, acceleration, mass = _reading()
    east_v, north_v, net_v = _components(east), _components(north), _components(net)
    angle = math.degrees(math.atan2(net_v[1], net_v[0]))  # the net's angle from the east pull
    origin = P(170, 290)
    canvas = Canvas(WIDTH, HEIGHT, "Forces add as vectors: two pulls on a box and their net")
    east_tip, _ = marks.vector(canvas, origin, east, PX_PER_NEWTON, MAGNITUDES, "east: 3 N")
    north_tip, _ = marks.vector(canvas, origin, north, PX_PER_NEWTON, MAGNITUDES, "north: 4 N")
    net_tip = origin + PX_PER_NEWTON * P(net_v[0], -net_v[1])
    marks.reference_line(canvas, east_tip, net_tip, "north pull moved", label=True)
    marks.reference_line(canvas, north_tip, net_tip, "east pull moved", label=True)
    net_magnitude = math.hypot(*net_v)
    marks.arrow(canvas, origin, net_tip, f"net: {net_magnitude:.0f} N", ink=MAGNITUDES.colour(net_magnitude))
    marks.origin_name(canvas, origin, f"box, {mass['value']:.0f} kg", away=(-1, 1))
    marks.angle_arc(canvas, origin, 0.0, math.radians(angle), 52.0, f"{angle:.1f}°")
    marks.colour_bar(canvas, P(410, 330), MAGNITUDES, [(1.0, "1 N"), (6.0, "6 N")], length=120.0, title="force")
    marks.scale_bar(canvas, P(40, 370), PX_PER_NEWTON * 2.0, "2 N")
    caption = Caption(
        idea="Forces add as vectors: the net of two pulls is the diagonal of their parallelogram",
        look_at="Look at the dashed parallelogram: its diagonal from the box is the net force, "
        f"{math.hypot(*net_v):.0f} N at {angle:.1f} degrees to the east pull.",
        shows=f"An east pull of {east_v[0]:.0f} N and a north pull of {north_v[1]:.0f} N on a "
        f"{mass['value']:.0f} kg box give a net force of {net_v[0]:.0f} N east and "
        f"{net_v[1]:.0f} N north. The box's acceleration reads ({acceleration['components'][0]['value']:.0f}, "
        f"{acceleration['components'][1]['value']:.0f}) m/s^2, the net divided by the mass.",
        source=f"Preset {PRESET} at t = 0 s, read through simulation.readings. Ranges (value ± radius) "
        f"of the east pull {_range(east)}, the north pull {_range(north)} and the net force {_range(net)}; "
        "the preset sets whole-number inputs.",
    )
    return canvas, caption


def main():
    canvas, caption = build()
    path = canvas.write(OUT, caption)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
