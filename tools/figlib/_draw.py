"""The marks every figure shares (the book, the lessons, the lab pages, the explainers): the guide's frame, text, segments, arrows and
key (tools/figures_cli/guide_figures.py), and a few of the book's own that take any colour.

A figure places numbers the engine worked out; nothing here computes physics.
Colours: blue for a range the engine computed, pink for an exact value or the
calculator, then the series colours in SERIES for several bodies at once.
"""

import html
import math

from tools.figures_cli import guide_figures as _guide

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


# --- The library's additions: arrows, the label placer, the checked finish ----------------------

HALO = "paint-order:stroke;stroke:var(--paper, #fff);stroke-width:3;stroke-linejoin:round;"


def arrow(x, y, dx, dy, ink, width=2.0, head=7.0):
    """An arrow from the pixel place (x, y) to (x + dx, y + dy), its head drawn."""
    return _guide._pointer(x, y, dx, dy, colour(ink), width, head)


def segment(x1, y1, x2, y2, ink="ink-3", width=1.2, dash=None, opacity=None):
    """A straight line between two pixel places."""
    style = f"stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    if opacity is not None:
        style += f";stroke-opacity:{opacity}"
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" style="{style}"/>'


def circle(x, y, r, ink, fill_opacity=0.0, width=1.4, dash=None):
    """A circle at a pixel place, outlined in `ink`, filled with it at `fill_opacity`."""
    extra = f";stroke-dasharray:{dash}" if dash else ""
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" style="fill:{colour(ink)};'
        f'fill-opacity:{fill_opacity};stroke:{colour(ink)};stroke-width:{width}{extra}"/>'
    )


def text_box(x, y, words, anchor="start", size=11):
    """The box (x0, y0, x1, y1) a word takes: the check's own measure (0.64 of the size a character)."""
    width = 0.64 * size * len(words)
    left = x if anchor == "start" else x - width / 2 if anchor == "middle" else x - width
    return (left, y - 0.8 * size, left + width, y + 0.25 * size)


def _meet(a, b, pad=0.0):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


class Placer:
    """Places words by the geometry. Each word is tried at the offsets asked, then on rings of growing
    radius about its point, and takes the first place that stays inside the view, misses every word
    placed before and every mark to avoid; a word moved far from its point gets a leader line."""

    def __init__(self, width, height, pad=2.0):
        self.width, self.height, self.pad = width, height, pad
        self.boxes = []
        self.marks = []  # (x, y) pixel places of drawn marks the words keep clear of

    def avoid_points(self, points):
        self.marks.extend(points)

    def avoid_path(self, points, step=4.0):
        """A drawn polyline (pixel points): its marks every `step` pixels."""
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            self.marks.extend((x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1))

    def avoid_box(self, box):
        self.boxes.append(box)

    def avoid_axes(self, frame, xticks, yticks, xlabel="", ylabel=""):
        """The words Frame.axes writes (tick labels, axis names), so no label is placed over them."""
        bottom = frame.top + frame.height
        for value, words in yticks:
            self.boxes.append(text_box(frame.left - 6, frame.y(value) + 4, words, "end"))
        for value, words in xticks:
            self.boxes.append(text_box(frame.x(value), bottom + 16, words, "middle"))
        if xlabel:
            self.boxes.append(text_box(frame.left + frame.width / 2, bottom + 34, xlabel, "middle"))
        if ylabel:
            self.boxes.append(text_box(frame.left - 6, frame.top - 10, ylabel, "start"))

    def _free(self, box):
        if box[0] < 1 or box[2] > self.width - 1 or box[1] < 1 or box[3] > self.height - 1:
            return False
        if any(_meet(box, other, self.pad) for other in self.boxes):
            return False
        return not any(box[0] - 1 < x < box[2] + 1 and box[1] - 1 < y < box[3] + 1 for x, y in self.marks)

    def put(self, x, y, words, anchor="start", ink="ink-2", size=11, offsets=None, leader=True, weight=None):
        """The text for `words` near (x, y) and, when it had to move far, a leader line to it."""
        first = [(0, 0, anchor)] if offsets is None else list(offsets)
        rings = []
        for radius in (14, 22, 32, 44, 58, 76):
            for k in range(16):
                a = 2 * math.pi * k / 16
                dx, dy = radius * math.cos(a), radius * math.sin(a)
                rings.append((dx, dy, "start" if dx > 4 else "end" if dx < -4 else "middle"))
        for dx, dy, how in first + rings:
            box = text_box(x + dx, y + dy, words, how, size)
            if self._free(box):
                self.boxes.append(box)
                out = label(x + dx, y + dy, words, how, ink=ink, size=size, weight=weight)
                out = out.replace('style="', f'style="{HALO}', 1) if 'style="' in out else out.replace(
                    "<text ", f'<text style="{HALO}" ', 1
                )
                moved = math.hypot(dx, dy)
                if leader and moved > 16:
                    cx = min(max(x, box[0]), box[2])
                    cy = min(max(y, box[1]), box[3])
                    out = segment(x, y, cx, cy, "ink-3", 0.8) + out
                return out
        raise ValueError(f"no free place for {words!r} near ({x:.0f}, {y:.0f})")


    def on_curve(self, points, words, ink="ink-3", size=10):
        """A label centred on the first pixel point of `points` (ordered along its curve) where it lies clear of every
        word and of every mark; its own curve is not a mark, so the label sits on the curve, its halo breaking the line."""
        for x, y in points:
            box = text_box(x, y, words, "middle", size)
            if self._free(box):
                self.boxes.append(box)
                out = label(x, y, words, "middle", ink=ink, size=size)
                return out.replace('style="', f'style="{HALO}', 1)
        raise ValueError(f"no place on its curve for {words!r}")


def finish(width, height, caption, body):
    """The drawing, after the overlap test; a failing test raises an error and gives no figure."""
    from book_figures._labelcheck import problems

    out = svg(width, height, caption, body)
    found = problems(out)
    if found:
        raise ValueError(f"figure {caption!r}: " + "; ".join(found[:4]))
    return out


def dimension(x1, y1, x2, y2, ink="ink-3"):
    """A double-headed arrow between two pixel places: a length."""
    dx, dy = x2 - x1, y2 - y1
    return arrow(x1, y1, dx, dy, ink, 1.0, 5.0) + arrow(x2, y2, -dx, -dy, ink, 1.0, 5.0)


def key(x, y, entries, step=17, size=11):
    """A key of short marks from the pixel place (x, y) down: each entry is (ink, words) for a line, or
    (ink, words, "dot"), (ink, words, "band"), (ink, words, "dash"), (ink, words, "dotted")."""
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
                f'style="fill:{colour(ink)};fill-opacity:0.18;stroke:{colour(ink)};stroke-width:0.8"/>'
            )
        else:
            pattern = {"dash": "5 3", "dotted": "2 3"}.get(kind)
            parts.append(segment(x, y - 4, x + 22, y - 4, ink, 2.2, pattern))
        parts.append(label(x + 30, y, words, ink="ink-2", size=size))
        y += step
    return "".join(parts)
