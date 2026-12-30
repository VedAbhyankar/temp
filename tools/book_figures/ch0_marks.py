"""The marks Part I's figures share: a frame from data to pixels, lines, bands, bars,
dots, labels and keys, in the book's colours.

A figure places numbers the engine worked out; nothing here computes physics. Colours
are named as the book names them: "range" (blue) for a range the engine computed,
"truth" (pink) for an exact value, the calculator or a measured figure's model, "pass"
(green), "refuse" (amber), and "ink", "ink-2", "ink-3" for text and rules. Built on the
guide's own frame and text (tools/figures_cli/guide_figures.py), so the book and the guides look alike.
"""

import html
import math

from tools.figures_cli import guide_figures as _guide

Frame = _guide._Frame
INK = dict(_guide._INK)
INK["fail"] = "var(--fail, #b3261e)"
INK["ink-1"] = INK["ink"]  # the name several chapters' figures use for the darkest ink
SERIES = ("#1d5fc8", "#c2185b", "#17734a", "#b06d00", "#6b33a6", "#0d6577", "#5a6470")


def colour(name):
    """A colour by the book's name ("range", "truth", "ink-2"), or as written."""
    return INK.get(name, name)


def svg(width, height, label, body):
    """One drawing, scaled to the column's width, expanding the viewBox gently if a label reaches an edge."""
    from book_figures._labelcheck import boxes

    probe = f'<svg viewBox="0 0 {width} {height}">{body}</svg>'
    marks = boxes(probe)
    if marks:
        max_x = max(m[2] for m in marks)
        max_y = max(m[3] for m in marks)
        if max_x > width - 1:
            width = math.ceil(max_x + 4)
        if max_y > height - 1:
            height = math.ceil(max_y + 4)
    return (
        f'<svg class="guide-figure book-figure" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{html.escape(label)}" style="font-family:var(--font-body);'
        f'max-width:{round(width * 1.25)}px">{body}</svg>'
    )


def text(x, y, words, anchor="start", ink=None, size=11, weight=None, italic=False):
    """Words at a pixel place."""
    style = f"fill:{colour(ink)};" if ink else ""
    if weight:
        style += f"font-weight:{weight};"
    if italic:
        style += "font-style:italic;"
    attr = f' style="{style}"' if style else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}"{attr}>'
        f"{html.escape(words)}</text>"
    )


def segment(x1, y1, x2, y2, ink="ink-3", width=1.2, dash=None, opacity=None):
    """A straight line between two pixel places."""
    style = f"stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    if opacity is not None:
        style += f";stroke-opacity:{opacity}"
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" style="{style}"/>'


def arrow(x, y, dx, dy, ink, width=2.0, head=7.0):
    """An arrow from the pixel place (x, y) to (x + dx, y + dy), its head drawn."""
    return _guide._pointer(x, y, dx, dy, colour(ink), width, head)


def line(frame, points, ink="range", width=2.0, dash=None, opacity=None):
    """A polyline through (x, y) data points."""
    drawn = " ".join(f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in points)
    style = f"fill:none;stroke:{colour(ink)};stroke-width:{width};stroke-linejoin:round"
    if dash:
        style += f";stroke-dasharray:{dash}"
    if opacity is not None:
        style += f";stroke-opacity:{opacity}"
    return f'<polyline points="{drawn}" style="{style}"/>'


def dots(frame, points, ink="range", radius=3.0, hollow=False):
    """A dot at each (x, y) data point; hollow ones are rings."""
    fill = "var(--paper, #fff)" if hollow else colour(ink)
    edge = colour(ink) if hollow else "var(--paper, #fff)"
    return "".join(
        f'<circle cx="{frame.x(a):.1f}" cy="{frame.y(b):.1f}" r="{radius}" '
        f'style="fill:{fill};stroke:{edge};stroke-width:1.3"/>'
        for a, b in points
    )


def band(frame, xs, lows, highs, ink="range", opacity=0.16, edge=True):
    """The region between two curves: a range, value ± radius, over time."""
    top = [f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in zip(xs, highs)]
    bottom = [f"{frame.x(a):.1f},{frame.y(b):.1f}" for a, b in zip(reversed(xs), reversed(lows))]
    stroke = f";stroke:{colour(ink)};stroke-width:0.8;stroke-opacity:0.6" if edge else ""
    return (
        f'<polygon points="{" ".join(top + bottom)}" '
        f'style="fill:{colour(ink)};fill-opacity:{opacity}{stroke}"/>'
    )


def bar(frame, x, low, high, ink="range", width=1.6, cap=3.5):
    """An error bar from low to high at x, capped."""
    px, top, bottom = frame.x(x), frame.y(high), frame.y(low)
    return (
        segment(px, top, px, bottom, ink, width)
        + segment(px - cap, top, px + cap, top, ink, width)
        + segment(px - cap, bottom, px + cap, bottom, ink, width)
    )


def shade(frame, x0, x1, y0, y1, ink="range", opacity=0.12):
    """A rectangle in data coordinates: a window of time, a stretch of height."""
    left, right = sorted((frame.x(x0), frame.x(x1)))
    top, bottom = sorted((frame.y(y0), frame.y(y1)))
    return (
        f'<rect x="{left:.1f}" y="{top:.1f}" width="{right - left:.1f}" '
        f'height="{bottom - top:.1f}" style="fill:{colour(ink)};fill-opacity:{opacity}"/>'
    )


def key(x, y, entries, step=17, size=11):
    """A key of short marks from the pixel place (x, y) down: each entry is
    (ink, words) for a line, or (ink, words, "dot"), (ink, words, "band"),
    (ink, words, "dash"), (ink, words, "dotted")."""
    parts = []
    for entry in entries:
        ink, words = entry[0], entry[1]
        kind = entry[2] if len(entry) > 2 else "line"
        if kind == "dot":
            parts.append(
                f'<circle cx="{x + 11:.1f}" cy="{y - 4:.1f}" r="3.2" '
                f'style="fill:{colour(ink)};stroke:var(--paper, #fff);stroke-width:1.2"/>'
            )
        elif kind == "band":
            parts.append(
                f'<rect x="{x:.1f}" y="{y - 9:.1f}" width="22" height="10" '
                f'style="fill:{colour(ink)};fill-opacity:0.18;stroke:{colour(ink)};'
                f'stroke-width:0.8"/>'
            )
        else:
            pattern = {"dash": "5 3", "dotted": "2 3"}.get(kind)
            parts.append(segment(x, y - 4, x + 22, y - 4, ink, 2.2, pattern))
        parts.append(text(x + 30, y, words, ink="ink-2", size=size))
        y += step
    return "".join(parts)


def clipped(frame, name, body):
    """Marks cut to a frame's plotting area; `name` makes the clip's id unique on a page."""
    return (
        f'<clipPath id="clip-{name}"><rect x="{frame.left:.1f}" y="{frame.top:.1f}" '
        f'width="{frame.width:.1f}" height="{frame.height:.1f}"/></clipPath>'
        f'<g clip-path="url(#clip-{name})">{body}</g>'
    )


def ticks(low, high, step, unit="", digits=None):
    """(value, label) every `step` from low to high, a true minus in each label."""
    count = int(round((high - low) / step))
    out = []
    for k in range(count + 1):
        value = low + k * step
        shown = f"{value:.{digits}f}" if digits is not None else f"{value:g}"
        out.append((value, f"{shown}{unit}".replace("-", "−")))
    return out


def decades(low, high, every=1):
    """(10^k, "10ᵏ") for the decades of a log axis, k from low to high."""
    return [(10.0**k, "10" + superscript(k)) for k in range(low, high + 1, every)]


def superscript(k):
    """An integer as superscript digits: -3 as ⁻³."""
    return str(k).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))


def power_of_ten(value):
    """A power of ten written as one, 10⁻⁴ for 1e-4; refused for any other number, which `number`
    writes."""
    k = round(math.log10(value))
    if not math.isclose(value, 10.0**k, rel_tol=1e-12):
        raise ValueError(f"{value!r} is no power of ten")
    return "10" + superscript(k)


def number(value, digits=4):
    """A number for a label, to `digits` significant figures, with a true minus sign and
    a power of ten written out: −0.01, 1.3 × 10⁻¹⁴."""
    if value == 0:
        return "0"
    shown = f"{value:.{digits}g}"
    if "e" in shown:
        mantissa, power = shown.split("e")
        shown = f"{mantissa} × 10{superscript(int(power))}"
    return shown.replace("-", "−")


def group(dx, dy, body):
    """Marks moved by (dx, dy) pixels."""
    return f'<g transform="translate({dx:.1f},{dy:.1f})">{body}</g>'


def title(x, y, words, size=12):
    """A panel's title, in the ink of text."""
    return text(x, y, words, ink="ink", size=size, weight="600")


def hypot(*parts):
    return math.hypot(*parts)
