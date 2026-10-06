"""The marks the book's figures share: the guide's frame, text, segments, arrows and
key (tools/guide_figures.py), and a few of the book's own that take any colour.

A figure places numbers the engine worked out; nothing here computes physics.
Colours: blue for a range the engine computed, pink for an exact value or the
calculator, then the series colours in SERIES for several bodies at once.
"""

import html
import math

import guide_figures as _guide

Frame = _guide._Frame
text = _guide._text
segment = _guide._segment
pointer = _guide._pointer
legend = _guide._legend
INK = dict(_guide._INK)
SERIES = ("#1d5fc8", "#c2185b", "#17734a", "#b06d00", "#6b33a6", "#0d6577", "#5a6470")


def colour(name):
    """A colour by the guide's name ("range", "truth", "ink-2"), or as written."""
    return INK.get(name, name)


def svg(width, height, label, body):
    """One drawing, scaled to the column, at most 1.2 times its own width."""
    return (
        f'<svg class="guide-figure book-figure" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{html.escape(label)}" style="font-family:var(--font-mono);'
        f'max-width:{round(width * 1.2)}px">{body}</svg>'
    )


def line(frame, points, ink, width=2.0, dash=None, opacity=None):
    """A polyline through (x, y) data points."""
    drawn = " ".join(f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in points)
    style = f"fill:none;stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if dash:
        style += f";stroke-dasharray:{dash}"
    if opacity is not None:
        style += f";stroke-opacity:{opacity}"
    return f'<polyline points="{drawn}" style="{style}"/>'


def dots(frame, points, ink, radius=2.6, hollow=False):
    fill = "var(--paper)" if hollow else colour(ink)
    return "".join(
        f'<circle cx="{frame.x(a):.1f}" cy="{frame.y(b):.1f}" r="{radius}" '
        f'style="fill:{fill};stroke:{colour(ink) if hollow else "var(--paper)"};stroke-width:1.2"/>'
        for a, b in points
    )


def band(frame, xs, lows, highs, ink="range", opacity=0.16, edge=True):
    """The region between two curves: a range, value ± radius, over time."""
    top = [f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in zip(xs, highs)]
    bottom = [f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in zip(reversed(xs), reversed(lows))]
    stroke = f";stroke:{colour(ink)};stroke-width:0.8" if edge else ""
    return (
        f'<polygon points="{" ".join(top + bottom)}" '
        f'style="fill:{colour(ink)};fill-opacity:{opacity}{stroke}"/>'
    )


def shade(frame, x0, x1, y0, y1, ink="range", opacity=0.12):
    """A rectangle in data coordinates: a window of time, a stretch of height."""
    left, right = sorted((frame.x(x0), frame.x(x1)))
    top, bottom = sorted((frame.y(y0), frame.y(y1)))
    return (
        f'<rect x="{left:.1f}" y="{top:.1f}" width="{right - left:.1f}" height="{bottom - top:.1f}" '
        f'style="fill:{colour(ink)};fill-opacity:{opacity}"/>'
    )


def bar(frame, x, low, high, ink="range", width=1.6, cap=3.0):
    """An error bar from low to high at x, capped."""
    px, top, bottom = frame.x(x), frame.y(high), frame.y(low)
    ink = colour(ink)
    return (
        f'<line x1="{px:.1f}" y1="{top:.1f}" x2="{px:.1f}" y2="{bottom:.1f}" style="stroke:{ink};stroke-width:{width}"/>'
        f'<line x1="{px - cap:.1f}" y1="{top:.1f}" x2="{px + cap:.1f}" y2="{top:.1f}" style="stroke:{ink};stroke-width:{width}"/>'
        f'<line x1="{px - cap:.1f}" y1="{bottom:.1f}" x2="{px + cap:.1f}" y2="{bottom:.1f}" style="stroke:{ink};stroke-width:{width}"/>'
    )


def polygon(points, ink, opacity=1.0, stroke=None, width=1.0):
    """A filled shape through pixel points."""
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    edge = f";stroke:{colour(stroke)};stroke-width:{width}" if stroke else ""
    return f'<polygon points="{drawn}" style="fill:{colour(ink)};fill-opacity:{opacity}{edge}"/>'


def label(x, y, words, anchor="start", ink=None, size=11, weight=None, serif=False):
    """Text at a pixel place, in any colour."""
    css = ' class="serif"' if serif else ""
    style = f"fill:{colour(ink)};" if ink else ""
    if weight:
        style += f"font-weight:{weight};"
    style_attr = f' style="{style}"' if style else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}"{css}{style_attr}>'
        f"{html.escape(words)}</text>"
    )


def group(dx, dy, body):
    return f'<g transform="translate({dx:.1f},{dy:.1f})">{body}</g>'


def ticks(low, high, step, unit="", digits=None):
    """(value, label) every `step` from low to high, labelled with the unit."""
    count = int(round((high - low) / step))
    out = []
    for k in range(count + 1):
        value = low + k * step
        shown = f"{value:.{digits}f}" if digits is not None else f"{value:g}"
        out.append((value, f"{shown}{unit}".replace("-", "−")))
    return out


def powers(low, high):
    """(10^k, "1e k") for the decades of a log axis."""
    return [
        (10.0**k, f"10^{k}" if k not in (0, 1) else ("1" if k == 0 else "10"))
        for k in range(low, high + 1)
    ]


def nice(value, digits=4):
    """A number for a label, to `digits` significant figures."""
    if value == 0:
        return "0"
    return f"{value:.{digits}g}"


def clamp(value, low, high):
    return max(low, min(high, value))


def hypot(*parts):
    return math.hypot(*parts)


def clipped(frame, name, body):
    """Marks cut to a frame's plotting area; `name` makes the clip's id unique on a page."""
    return (
        f'<clipPath id="clip-{name}"><rect x="{frame.left:.1f}" y="{frame.top:.1f}" '
        f'width="{frame.width:.1f}" height="{frame.height:.1f}"/></clipPath>'
        f'<g clip-path="url(#clip-{name})">{body}</g>'
    )


def superscript(k):
    """An integer as superscript digits: -3 as ⁻³."""
    return str(k).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))


def number(value, digits=4):
    """A number for a label, to `digits` significant figures, with a true minus sign and
    a power of ten written out: −0.01, 1.3 × 10⁻¹⁴."""
    shown = nice(value, digits)
    if "e" in shown:
        mantissa, power = shown.split("e")
        shown = f"{mantissa} × 10{superscript(int(power))}"
    return shown.replace("-", "−")
