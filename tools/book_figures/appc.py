"""Appendix C's figures, "Data and its uncertainty": the coverage of a normal and a
rectangular distribution, the verdicts the engine gives on the book's measured data, and a
measured range beside a proven one.

Each number is the engine's (simulation.data, the datasets of simulation/datasets/) or a
source's printed figure; the normal distribution's fractions are math.erf's.
Derivations: docs/book/src/appendix-c-data-and-its-uncertainty.md.
"""

import functools
import math

from book_figures.ch0_marks import (
    Frame,
    clipped,
    dots,
    key,
    line,
    segment,
    shade,
    svg,
    text,
    ticks,
)
from book_figures.ch07 import cavendish_numbers
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from simulation.data import DISCOVERY, SIGMAS, compare
from simulation.datasets import galileo
from simulation.datasets.galileo import GALILEO


def normal_coverage(k):
    """The share of a normal distribution within k standard deviations of its mean,
    erf(k / sqrt 2) (JCGM 100:2008, Table G.1)."""
    return math.erf(k / math.sqrt(2.0))


def rectangular_coverage(k):
    """The share of a rectangular distribution of standard deviation sigma within k sigma
    of its middle: its half-width is sqrt(3) sigma (JCGM 100:2008, 4.3.7 and Table G.1, Note)."""
    return min(k / math.sqrt(3.0), 1.0)


def coverage():
    """The normal and the rectangular distribution of one standard deviation, with the
    shares of each within 1, 2 and 3 sigma."""
    frame = Frame(46, 34, 480, 190, (-4.2, 4.2), (0, 0.45))
    body = [frame.axes(ticks(-4, 4, 1), ticks(0, 0.4, 0.1, digits=1),
                       "distance from the mean, in standard deviations σ", "density")]  # fmt: skip
    for k, opacity in ((3, 0.08), (2, 0.10), (1, 0.14)):
        xs = [-k + 2 * k * i / 120 for i in range(121)]
        top = [(x, math.exp(-x * x / 2) / math.sqrt(2 * math.pi)) for x in xs]
        area = top + [(k, 0.0), (-k, 0.0)]
        points = " ".join(f"{frame.x(x):.1f},{frame.y(y):.1f}" for x, y in area)
        body.append(
            f'<polygon points="{points}" style="fill:var(--range, #1d5fc8);fill-opacity:{opacity}"/>'
        )
    xs = [-4.2 + 8.4 * i / 240 for i in range(241)]
    body.append(
        line(frame, [(x, math.exp(-x * x / 2) / math.sqrt(2 * math.pi)) for x in xs], "range", 2.0)
    )
    edge, height = math.sqrt(3.0), 1 / (2 * math.sqrt(3.0))
    body.append(line(frame, [(-4.2, 0), (-edge, 0), (-edge, height), (edge, height), (edge, 0), (4.2, 0)],
                     "truth", 1.8, "5 3"))  # fmt: skip
    for k in (1, 2, 3):
        y = 0.40 - 0.045 * (k - 1)
        body.append(
            text(
                frame.x(k) + 4,
                frame.y(y),
                f"±{k}σ: {100 * normal_coverage(k):.2f} %",
                "start",
                "range",
                10,
            )
        )
    body.append(text(frame.x(-edge) - 4, frame.y(height) - 6,
                     f"±√3σ = ±{edge:.3f}σ: 100 %", "end", "truth", 10))  # fmt: skip
    body.append(key(70, 262, [
        ("range", "normal: a Type A mean, a stated σ, a probable error", "line"),
        ("truth", f"rectangular, a stated bound a = √3σ: ±1σ holds {100 * rectangular_coverage(1):.1f} %", "dash"),
    ]))  # fmt: skip
    return svg(560, 300, "The share of a distribution within k standard deviations", "".join(body))


def _folio_107v_read_as(first):
    """The power of the time on folio 107v with the first distance read as `first`."""
    distances = (first,) + galileo.DISTANCES_107V[1:]
    return galileo.power_law(f"Folio 107v, first read {first}", galileo.TIMES_107V, distances,
                             galileo.FOLIO_107V, "")  # fmt: skip


@functools.lru_cache(maxsize=None)
def verdict_rows():
    """[(what is compared, Comparison)] for the book's measured data that carry a sigma,
    each judged by simulation.data.compare (A0.40)."""
    whole = decimal("1", DIMENSIONLESS)
    half, two = decimal("0.5", DIMENSIONLESS), decimal("2", DIMENSIONLESS)
    folio_116v = GALILEO["Folio 116v, the power of the height"]
    read_32, read_33 = _folio_107v_read_as("32"), _folio_107v_read_as("33")
    return [
        ("Cavendish's density: Newton's law", cavendish_numbers()[3]),
        ("folio 107v, 33 first: b = 2", compare("law of squares", two, read_33)),
        ("folio 116v: b = ½", compare("semi-parabola", half, folio_116v)),
        ("folio 107v, 32 first: b = 2", compare("law of squares", two, read_32)),
        ("folio 116v: b = 1", compare("distance as the height", whole, folio_116v)),
        ("folio 107v, 32 first: b = 1", compare("uniform speed", whole, read_32)),
    ]


def verdicts_on_data():
    """The least separation, in standard uncertainties, of each prediction from each
    measurement of the book's data, on a log scale, with the thresholds 3 and 5."""
    rows = verdict_rows()
    frame = Frame(250, 30, 290, 28 * len(rows), (0.3, 1000), (0, len(rows)), xlog=True)
    body = [frame.axes([(0.3, "0.3"), (1, "1"), (3, "3"), (5, "5"), (10, "10"), (100, "100"), (1000, "1000")],
                       [], "least separation, standard uncertainties σ (log scale)")]  # fmt: skip
    body.append(shade(frame, 0.3, SIGMAS, 0, len(rows), "pass", 0.10))
    body.append(shade(frame, SIGMAS, DISCOVERY, 0, len(rows), "refuse", 0.12))
    body.append(shade(frame, DISCOVERY, 1000, 0, len(rows), "truth", 0.06))
    marks = []
    for i, (words, verdict) in enumerate(rows):
        y = len(rows) - i - 0.5
        ink = {"agrees": "pass", "in tension": "refuse", "disagrees": "truth"}[verdict.verdict]
        marks.append(dots(frame, [(verdict.least, y)], ink, 4.0))
        body.append(text(frame.left - 8, frame.y(y) + 4, words, "end", "ink-2", 10))
        shown = f"{verdict.least:.1f}σ, {verdict.verdict}"
        body.append(text(min(frame.x(verdict.least) + 8, frame.left + frame.width - 4), frame.y(y) - 7,
                         shown, "start" if verdict.least < 100 else "end", ink, 10))  # fmt: skip
    body.append(clipped(frame, "appc-verdicts", "".join(marks)))
    return svg(560, 28 * len(rows) + 80, "The verdicts on the book's measured data, in standard uncertainties",
               "".join(body))  # fmt: skip


def two_ranges():
    """Cavendish's mean density as a measured range, the expanded uncertainty with k = 3,
    over its normal distribution; beside it the range the engine proves for the density
    Newton's law gives from CODATA's G and the IERS's GM."""
    printed, _, density, verdict = cavendish_numbers()
    mean, sigma = printed
    measured = verdict.measurement.range
    frame = Frame(50, 30, 470, 170, (5.25, 5.60), (0, 1.12))
    body = [
        frame.axes(ticks(5.25, 5.60, 0.05, digits=2), [], "the Earth's mean density, water = 1")
    ]
    xs = [5.25 + 0.35 * i / 280 for i in range(281)]
    curve = [(x, math.exp(-0.5 * ((x - mean) / sigma) ** 2)) for x in xs]
    body.append(shade(frame, measured.lower, measured.upper, 0, 1.12, "range", 0.08))
    body.append(line(frame, curve, "range", 2.0))
    body.append(
        segment(
            frame.x(mean - sigma),
            frame.y(0.6065),
            frame.x(mean + sigma),
            frame.y(0.6065),
            "range",
            1.4,
        )
    )
    body.append(text(frame.x(mean), frame.y(0.6065) - 6, "±1σ", "middle", "range", 10))
    body.append(text(frame.x(measured.lower) + 4, frame.y(1.06), f"measured, k = 3: {mean:.3f} ± {measured.radius:.3f}",
                     "start", "range", 10))  # fmt: skip
    body.append(shade(frame, density.lower, density.upper, 0, 1.12, "truth", 0.9))
    body.append(
        segment(
            frame.x(density.value), frame.y(0), frame.x(density.value), frame.y(1.12), "truth", 1.4
        )
    )
    body.append(text(frame.x(density.value) + 5, frame.y(0.3),
                     f"proven: {density.value:.4f} ± {density.radius:.4f}", "start", "truth", 10))  # fmt: skip
    body.append(text(frame.x(density.value) + 5, frame.y(0.3) + 14,
                     f"{verdict.least:.1f}σ: {verdict.verdict}", "start", "truth", 10))  # fmt: skip
    return svg(560, 240, "A measured range and a proven range", "".join(body))
