"""Tier 11d's lesson figures: Ptolemy's table beside Snell's law, the drop's turning angle and
its least, and rays over a hot road. Every number is the engine's or the OPTICS dataset's."""

import math

from mathematics.quantity import METRE, Quantity
from physics.electromagnetism.optics import deviation
from mathematics import functions_t11d as functions
from simulation import presets
from simulation.datasets.optics import (
    PTOLEMY_INCIDENCE,
    PTOLEMY_REFRACTION,
    air,
    ptolemy_fitted_index,
    water,
)

from book_figures._draw import SERIES, Frame, bar, dots, label, legend, line, svg, ticks

VIOLET, GREEN, RED = SERIES[4], SERIES[2], SERIES[3]


def _water(nm):
    w = Quantity(nm * 1e-9, METRE)
    return water("20")(w) / air("20")(w)


def _snell(i_degrees, n):
    return math.degrees(math.asin(math.sin(math.radians(i_degrees)) / n))


def ptolemy_against_snell():
    """Ptolemy's eight readings for water, each with his translator's half degree, beside
    Snell's law with water's index against air, 1.332986 at 589.3 nm, and his own rule of
    constant second differences, r = 0.825 i - 0.0025 i^2."""
    n = _water(589.3).value
    frame = Frame(56, 20, 560, 250, (0, 90), (0, 55))
    parts = [frame.axes(ticks(0, 90, 10), ticks(0, 50, 10), "incidence in air, °",
                        "refraction in water, °")]  # fmt: skip
    snell = [(i / 2, _snell(i / 2, n)) for i in range(0, 181)]
    rule = [(i / 2, 0.825 * i / 2 - 0.0025 * (i / 2) ** 2) for i in range(0, 181)]
    parts.append(line(frame, snell, "truth", 2.0))
    parts.append(line(frame, rule, GREEN, 1.4, "5 4"))
    points = [(float(i), float(r)) for i, r in zip(PTOLEMY_INCIDENCE, PTOLEMY_REFRACTION)]
    for i, r in points:
        parts.append(bar(frame, i, r - 0.5, r + 0.5, "range"))
    parts.append(dots(frame, points, "range", 3.4))
    fitted = ptolemy_fitted_index()
    rows = [("truth", f"Snell, n = {n:.6f} (IAPWS against Edlén)"),
            (GREEN, "Ptolemy's rule, r = 0.825 i − 0.0025 i²"),
            ("range", "Ptolemy's table, ± 0.5° (Smith, n. 9)")]  # fmt: skip
    parts.append(legend(frame.x(4), frame.y(52), rows, 15))
    parts.append(label(frame.x(62), frame.y(12), f"fitted to his table: n = {fitted:.4f}",
                       ink="ink", size=10))  # fmt: skip
    return svg(640, 310, "Ptolemy's table of refraction beside Snell's law", "".join(parts))


def drop_turning():
    """The turning angle D(i) of a ray once reflected in a drop, for violet, yellow and red
    light: each curve's least is its colour's bow, 180° − D_min from the antisolar point."""
    frame = Frame(56, 20, 560, 250, (0, 90), (136, 181))
    parts = [frame.axes(ticks(0, 90, 10), ticks(140, 180, 10), "incidence on the drop, °",
                        "turned through, °")]  # fmt: skip
    rows = []
    for nm, ink in ((400.0, VIOLET), (589.3, GREEN), (700.0, RED)):
        n = _water(nm)
        curve = []
        for k in range(1, 179):
            i = Quantity(math.radians(k / 2))
            curve.append((k / 2, math.degrees(deviation.deviation(i, n, 1).value)))
        parts.append(line(frame, curve, ink, 1.8))
        i_min = math.degrees(deviation.least_incidence(n, 1).value)
        d_min = math.degrees(deviation.least_deviation(n, 1).value)
        parts.append(dots(frame, [(i_min, d_min)], ink, 3.6))
        bow = functions.degrees(deviation.bow_radius(n, 1)).value
        rows.append(
            (ink, f"{nm:g} nm: n = {n.value:.6f}, least at i = {i_min:.2f}°, bow {bow:.2f}°")
        )
    parts.append(legend(frame.x(4), frame.y(178), rows, 15))
    return svg(640, 310, "The turning angle of a ray in a drop, and its least", "".join(parts))


def hot_road():
    """Four rays from an eye 1.5 m up over air at 50 °C at the road and 30 °C from 0.1 m up,
    traced through the scene's strata; heights below 0.3 m drawn ten times taller."""
    scene = presets.load(presets.find_preset("MIRAGE_ON_A_HOT_ROAD"))
    table = scene.optical_table("Hot road")
    frame = Frame(56, 20, 560, 250, (0, 400), (0, 1.6))

    def stretched(y):
        return y * 10.0 if y < 0.1 else 1.0 + (y - 0.1) * (0.6 / 1.4)

    parts = [frame.axes(ticks(0, 400, 50), ticks(0, 1.6, 0.2), "along the road, m",
                        "height: the lowest 0.1 m below the dashed line")]  # fmt: skip
    rows = []
    for (name, traced), ink in zip(table.paths().items(), (GREEN, SERIES[1], RED, VIOLET)):
        path = traced[0][1][0]
        points = [(p[0].value, stretched(p[1].value)) for p in path.points]
        parts.append(line(frame, points, ink, 1.6))
        rows.append((ink, f"{name}: {path.events[-1]}"))
    parts.append(line(frame, [(0, 1.0), (400, 1.0)], "range", 1.0, "4 4"))
    parts.append(legend(frame.x(150), frame.y(1.55), rows, 15))
    return svg(640, 310, "Rays over a hot road", "".join(parts))
