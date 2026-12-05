"""Plot-like figures: graph, energy_bars, pv_cycle, energy_levels, wave_function, spectrum_lines.

Each takes computed numbers, lays itself out in a `width`-wide view box (build at two widths with
page.responsive), places every label with the Placer (leader lines, offsets from the data, a legend
where nothing is) and is checked by the overlap test in `finish`.
"""

import math

from figlib._draw import (
    Frame, Placer, arrow, band, bar, circle, colour, dots, finish, key, label, line, number, polygon, segment,
    text, text_box, ticks,
)


def _h(width, wide, narrow):
    return round(width * (narrow if width < 420 else wide))


def nice_ticks(low, high, count=5, unit=""):
    """About `count` round ticks from low to high (1, 2 or 5 times a power of ten), labelled."""
    span = (high - low) / max(count, 1)
    p = 10.0 ** math.floor(math.log10(span))
    step = next(m * p for m in (1, 2, 5, 10) if m * p >= span)
    first = math.ceil(low / step - 1e-9) * step
    out, v = [], first
    while v <= high + 1e-9 * step:
        if abs(v) >= 1e5 or (v != 0 and abs(v) < 1e-3):
            shown = number(v, 3) + unit
        else:
            shown = f"{v:.{max(0, -math.floor(math.log10(step)))}f}{unit}".replace("-", "−")
        out.append((v, shown))
        v += step
    return out


def _margins(width):
    return (50, 26, 26, 46) if width >= 420 else (44, 24, 24, 44)  # left, top, right, bottom


def wavelength_rgb(nm):
    """The display colour of a visible wavelength (380 to 750 nm), as "#rrggbb" (Bruton's piecewise fit)."""
    if nm < 380 or nm > 750:
        return "#777777"
    if nm < 440:
        r, g, b = -(nm - 440) / 60, 0.0, 1.0
    elif nm < 490:
        r, g, b = 0.0, (nm - 440) / 50, 1.0
    elif nm < 510:
        r, g, b = 0.0, 1.0, -(nm - 510) / 20
    elif nm < 580:
        r, g, b = (nm - 510) / 70, 1.0, 0.0
    elif nm < 645:
        r, g, b = 1.0, -(nm - 645) / 65, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    fade = 0.3 + 0.7 * (nm - 380) / 40 if nm < 420 else 0.3 + 0.7 * (750 - nm) / 105 if nm > 645 else 1.0
    return "#" + "".join(f"{round(255 * (c * fade) ** 0.8):02x}" for c in (r, g, b))


def _entry_width(entry, size=10):
    return 34 + 0.64 * size * len(entry[1])


def _key_columns(entries, size, rows):
    """The key's entries in columns of `rows` each: (columns, column widths, the key's width)."""
    columns = [entries[i:i + rows] for i in range(0, len(entries), rows)]
    widths = [max(_entry_width(e, size) for e in col) for col in columns]
    return columns, widths, sum(widths) + 14 * (len(columns) - 1)


def _along(px):
    """The pixel polyline with a mark every 3 px along its segments, so that a key is kept clear of the drawn line
    between sparse samples, not only of the samples."""
    out = list(px[:1])
    for (x0, y0), (x1, y1) in zip(px, px[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) // 3)
        out += [(x0 + (x1 - x0) * k / (n + 1), y0 + (y1 - y0) * k / (n + 1)) for k in range(1, n + 1)]
        out.append((x1, y1))
    return out


def _legend(placer, frame, entries, avoid_px, size=10):
    """A key at the corner of the plotting area where the fewest drawn marks lie. A key taller than the
    plotting area is laid in columns of the rows the height holds; graph lays a key too wide for the area
    below the axes (_legend_below)."""
    pad = 8
    rows = min(len(entries), max(1, int((frame.height - 2 * pad - 4) // 17)))
    columns, widths, bw = _key_columns(entries, size, rows)
    bh = 17 * rows + 4
    corners = [
        (frame.left + frame.width - bw - pad, frame.top + pad),
        (frame.left + pad, frame.top + pad),
        (frame.left + frame.width - bw - pad, frame.top + frame.height - bh - pad),
        (frame.left + pad, frame.top + frame.height - bh - pad),
        (frame.left + (frame.width - bw) / 2, frame.top + pad),
        (frame.left + (frame.width - bw) / 2, frame.top + frame.height - bh - pad),
    ]

    def score(c):
        x, y = c
        inside = sum(1 for px, py in avoid_px if x - 4 < px < x + bw + 4 and y - 4 < py < y + bh + 4)
        used = sum(1 for b in placer.boxes if b[0] < x + bw and x < b[2] and b[1] < y + bh and y < b[3])
        return inside + 1000 * used

    x, y = min(corners, key=score)
    for c, col in enumerate(columns):
        cx = x + sum(widths[:c]) + 14 * c
        for k in range(len(col)):
            placer.avoid_box((cx + 30, y + k * 17 + 2, cx + widths[c], y + k * 17 + 17))
    placer.avoid_box((x - 2, y - 2, x + bw, y + bh))
    return "".join(key(x + sum(widths[:c]) + 14 * c, y + 12, col, size=size) for c, col in enumerate(columns))


def _legend_below(entries, x, y, avail, size=10):
    """A key under the axes, from the pixel place (x, y): the fewest columns whose width fits `avail`."""
    for cols in range(1, len(entries) + 1):
        rows = -(-len(entries) // cols)
        columns, widths, bw = _key_columns(entries, size, rows)
        if bw <= avail:
            break
    return "".join(key(x + sum(widths[:c]) + 14 * c, y, col, size=size) for c, col in enumerate(columns)), rows


def _legend_row(placer, x, y, entries, limit, size=10):
    """A key laid in rows along the top of a figure (wrapping at `limit`), registered with the placer;
    returns (svg, rows)."""
    out, cx, row = [], x, 0
    for e in entries:
        need = 34 + 0.64 * size * len(e[1])
        if cx + need > limit and cx > x:
            cx, row = x, row + 1
        out.append(key(cx, y + row * 17, [e], size=size))
        placer.avoid_box((cx - 2, y + row * 17 - 12, cx + need, y + row * 17 + 4))
        cx += need + 10
    return "".join(out), row + 1


def _short(words, limit=30):
    return words if len(words) <= limit else words[: limit - 1] + "…"


def graph(curves, *, xlim, ylim, xticks, yticks, xlabel, ylabel, points=(), width=560, caption="A graph",
          legend=True, height_ratio=(0.62, 0.9)):
    """Axes with ticks and units, curves (dict(pts, ink, label, dash, band=(lows, highs) optional, key=False to keep
    a curve out of the legend)), data
    points with error bars (dict(pts=[(x, y, low, high)], ink, label)), and a legend placed where fewest
    marks lie. `xticks` / `yticks` are lists of (value, label); labels carry the units.

    The right margin holds half the last x tick's label, so that a label at the right end stays in the view box;
    a legend too wide for the plotting area is set below the axes, in as few columns as its width takes."""
    w, h = width, _h(width, *height_ratio)
    left, top, right, bottom = _margins(width)
    left = max(left, 0.64 * 11 * max(len(t[1]) for t in yticks) + 12)  # room for the widest tick label
    if xticks:
        right = max(right, text_box(0, 0, xticks[-1][1], "middle")[2] + 4)  # text_box at x = 0: its right edge is the half width
    entries = []
    for c in curves:
        if c.get("key", True):  # a curve with "key": False is in the figure and not in its legend
            entries.append((c.get("ink", "range"), _short(c["label"])) + ((c["dash"] and "dash",) if c.get("dash") else ()))
    for d in points:
        entries.append((d.get("ink", "truth"), _short(d["label"]), "dot"))
    frame = Frame(left, top, w - left - right, h - top - bottom, xlim, ylim)
    below = None
    if legend and entries:
        pad = 8
        rows = min(len(entries), max(1, int((frame.height - 2 * pad - 4) // 17)))
        if _key_columns(entries, 10, rows)[2] > frame.width - 2 * pad:
            below = True
            rows = _legend_below(entries, left, 0.0, frame.width)[1]
            h += 17 * rows + 12  # the key's rows under the axes
    placer = Placer(w, h)
    out = [frame.axes(xticks, yticks, xlabel, ylabel)]
    placer.avoid_axes(frame, xticks, yticks, xlabel, ylabel)
    drawn = []
    for c in curves:
        if "band" in c:
            xs = [p[0] for p in c["pts"]]
            out.append(band(frame, xs, c["band"][0], c["band"][1], c.get("ink", "range")))
        out.append(line(frame, c["pts"], c.get("ink", "range"), 2.0, c.get("dash")))
        drawn += _along([(frame.x(a), frame.y(b)) for a, b in c["pts"]])
    for d in points:
        for x, y, lo, hi in d["pts"]:
            out.append(bar(frame, x, lo, hi, d.get("ink", "truth")))
            drawn += [(frame.x(x), frame.y(v)) for v in (lo, hi)]
        out.append(dots(frame, [(p[0], p[1]) for p in d["pts"]], d.get("ink", "truth"), 3.2))
        drawn += [(frame.x(p[0]), frame.y(p[1])) for p in d["pts"]]
    placer.avoid_points(drawn)
    if legend and entries:
        if below:
            block, rows = _legend_below(entries, left, frame.top + frame.height + 50, frame.width)
            out.append(block)
        else:
            out.append(_legend(placer, frame, entries, drawn))
    return finish(w, h, caption, "".join(out))


def _bar_value(placer, left, width, top, value, words, size=10, row=0):
    """A bar's value written above it (below it when negative), centred on the bar's own width. `row` 1 stands one
    line higher, so that the values of neighbouring bars at one height never share a row."""
    x = left + width / 2
    y = top - 6 - 12 * row if value >= 0 else top + 14 + 12 * row
    placer.avoid_box(text_box(x, y, words, "middle", size))
    return label(x, y, words, "middle", ink="ink-2", size=size)


def energy_bars(states, parts, *, unit="J", ylim=None, width=560, caption="Energy by kind, state by state"):
    """Bars of each kind of energy (`parts`: list of (name, ink)) at each state (`states`: list of
    (label, {name: value})), the total marked by a dashed bar edge; values written above (or below) each bar."""
    w, h = width, _h(width, 0.6, 0.9)
    left, top, right, bottom = _margins(width)
    rows = 1 if width >= 420 else 2
    top += 17 * rows
    h += 17 * rows
    values = [v for _, d in states for v in d.values()]
    lo, hi = min(0.0, min(values)), max(values)
    pad = (hi - lo) * 0.15
    ylim = ylim or (lo - (pad if lo < 0 else 0), hi + pad)
    frame = Frame(left, top, w - left - right, h - top - bottom, (0, len(states)), ylim)
    placer = Placer(w, h)
    yt = nice_ticks(ylim[0], ylim[1], 4)
    out = [frame.axes([], yt, "", unit)]
    placer.avoid_axes(frame, [], yt, "", unit)
    out.append(segment(frame.left, frame.y(0), frame.left + frame.width, frame.y(0), "ink", 1.2))
    slot = frame.width / len(states)
    bw = slot * 0.9 / max(len(parts), 1)
    for i, (name_, d) in enumerate(states):
        x0 = frame.left + slot * i + slot * 0.14
        out.append(text(frame.left + slot * (i + 0.5), frame.top + frame.height + 18, name_, "middle", "ink", 11))
        for j, (kind, ink) in enumerate(parts):
            v = d.get(kind)
            if v is None:
                continue
            y0, y1 = frame.y(0), frame.y(v)
            out.append(polygon([(x0 + bw * j, y0), (x0 + bw * (j + 1) - 2, y0), (x0 + bw * (j + 1) - 2, y1), (x0 + bw * j, y1)], ink, 0.35, ink, 1.4))
            out.append(_bar_value(placer, x0 + bw * j, bw - 2, y1, v, number(v, 3), row=j % 2))
    entries = [(ink, kind, "band") for kind, ink in parts]
    row_svg, _ = _legend_row(placer, left, 16, entries, w - right)
    out.append(row_svg)
    return finish(w, h, caption, "".join(out))


LEG_INK = {"isotherm": "truth", "adiabat": "range"}  # isotherms one colour (pink), adiabats another (blue)


def _leg_ink(arc):
    """A leg's colour by its kind; an arc without a kind keeps its own `ink`."""
    return LEG_INK.get(arc.get("kind"), arc.get("ink", "range"))


def pv_cycle(arcs, *, background=(), xlabel="volume V, m³", ylabel="pressure p, Pa", area_label="", width=560,
             caption="A cycle on p–V axes"):
    """A cycle on p–V axes: `arcs` are the legs (dict(pts=[(V, p)], label, kind)) drawn in order, each coloured by its
    kind ("isotherm" or "adiabat"), with a direction arrow at each midpoint and the corner states numbered 1, 2, ...;
    `background` the isotherms and adiabats (dict(pts, label)) as light dashed curves, each labelled on its own curve;
    the enclosed area shaded and named by `area_label`. The legend has one entry per kind of leg."""
    w, h = width, _h(width, 0.68, 0.95)
    left, top, right, bottom = _margins(width)
    curves = list(arcs) + list(background)
    allv = [p[0] for c in curves for p in c["pts"]]
    allp = [p[1] for c in curves for p in c["pts"]]
    xlim = (min(allv) * 0.92, max(allv) * 1.04)
    ylim = (min(allp) * 0.9, max(allp) * 1.08)
    frame = Frame(left, top, w - left - right, h - top - bottom, xlim, ylim)
    placer = Placer(w, h)
    xt, yt = nice_ticks(*xlim, 4), nice_ticks(*ylim, 5)
    out = [frame.axes(xt, yt, xlabel, ylabel)]
    placer.avoid_axes(frame, xt, yt, xlabel, ylabel)
    out.append(polygon([(frame.x(a), frame.y(b)) for arc in arcs for a, b in arc["pts"]], "range", 0.10))
    for b in background:
        out.append(line(frame, b["pts"], "ink-3", 1.0, "4 3", 0.8))
    for arc in arcs:
        out.append(line(frame, arc["pts"], _leg_ink(arc), 2.6))
        placer.avoid_path([(frame.x(a), frame.y(c)) for a, c in arc["pts"]], 5)
    for arc in arcs:
        pts = arc["pts"]
        m = len(pts) // 2
        (xa, ya), (xb, yb) = [(frame.x(p[0]), frame.y(p[1])) for p in (pts[m - 1], pts[m + 1] if m + 1 < len(pts) else pts[-1])]
        out.append(arrow(xa, ya, xb - xa, yb - ya, _leg_ink(arc), 2.6, 8.0))
    for n_, arc in enumerate(arcs):
        sx, sy = frame.x(arc["pts"][0][0]), frame.y(arc["pts"][0][1])
        out.append(circle(sx, sy, 3.6, "ink", 1.0, 1.0))
        out.append(placer.put(sx, sy, str(n_ + 1), "middle", "ink", 12, offsets=[(-10, -8, "middle"), (10, -8, "middle"), (-10, 14, "middle"), (10, 14, "middle")], weight="600"))
    for n_, arc in enumerate(arcs):
        pts = arc["pts"]
        mx, my = frame.x(pts[len(pts) // 2][0]), frame.y(pts[len(pts) // 2][1])
        out.append(placer.put(mx, my, f"{n_ + 1}→{(n_ + 1) % len(arcs) + 1}", "middle", _leg_ink(arc), 11, offsets=[(0, -12, "middle"), (0, 20, "middle"), (24, 0, "start"), (-24, 0, "end")], weight="600"))
    for b in background:
        pixels = [(frame.x(a), frame.y(c)) for a, c in b["pts"]]
        out.append(placer.on_curve(pixels[::-1], b["label"], "ink-3", 10))
    kinds = [k for k in LEG_INK if any(arc.get("kind") == k for arc in arcs)]
    drawn = [(frame.x(a), frame.y(c)) for arc in arcs for a, c in arc["pts"]]
    out.append(_legend(placer, frame, [(LEG_INK[k], k) for k in kinds], drawn))
    if area_label:
        cx = sum(frame.x(p[0]) for a in arcs for p in a["pts"]) / sum(len(a["pts"]) for a in arcs)
        cy = sum(frame.y(p[1]) for a in arcs for p in a["pts"]) / sum(len(a["pts"]) for a in arcs)
        out.append(placer.put(cx, cy, area_label, "middle", "range", 11, offsets=[(0, 0, "middle"), (0, -14, "middle"), (0, 14, "middle")]))
    return finish(w, h, caption, "".join(out))


def _spread(ys, gap):
    """Label positions (pixels, y down) at least `gap` apart, each as near its own y as the others allow: neighbours are
    pushed apart and back, equally, until none touch. Returned in the order of `ys`."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    pos = [float(ys[i]) for i in order]
    for _ in range(2000):
        moved = False
        for k in range(1, len(pos)):
            short = gap - (pos[k] - pos[k - 1])
            if short > 1e-9:
                pos[k - 1] -= short / 2
                pos[k] += short / 2
                moved = True
        if not moved:
            break
    out = [0.0] * len(ys)
    for k, i in enumerate(order):
        out[i] = pos[k]
    return out


def energy_levels(levels, transitions=(), *, unit="eV", width=560, caption="Energy levels and the transitions between them"):
    """Horizontal levels at their energies (`levels`: list of (name, energy)), each named at the left and its energy
    written at the right; `transitions` (upper index, lower index, words, nm or None) drawn as downward arrows spread
    across the levels, coloured by wavelength when `nm` is visible, each labelled with its wavelength where nothing is.
    Where the levels crowd, the names and energies fan out in a column, each on a leader to its own level."""
    w, h = width, _h(width, 0.8, 1.15)
    placer = Placer(w, h)
    top, bottom = 34, h - 22
    es = [e for _, e in levels]
    longest = max(len(f"{number(e, 4)} {unit}") for _, e in levels)
    left, right = 0.2 * w, min(0.8 * w, w - 0.64 * 10 * longest - 12)  # the energies fit to the right
    emin, emax = min(es), max(es)
    ypx = lambda e: bottom - (e - emin) / ((emax - emin) or 1.0) * (bottom - top)  # noqa: E731
    placer.avoid_box(text_box(4, 14, f"energy, {unit}", "start", 10))
    out = [text(4, 14, f"energy, {unit}", "start", "ink-2", 10), segment(left - 8, top - 6, left - 8, bottom + 4, "ink-3", 1.0)]
    for name_, e in levels:
        out.append(segment(left, ypx(e), right, ypx(e), "ink", 2.0))
        placer.avoid_path([(left, ypx(e)), (right, ypx(e))], 5)
    count = max(len(transitions), 1)
    for k, (up, lo, words, nm) in enumerate(transitions):
        x = left + (right - left) * (k + 0.5) / count
        ink = wavelength_rgb(nm) if nm else "truth"
        y1, y2 = ypx(levels[up][1]), ypx(levels[lo][1])
        out.append(arrow(x, y1, 0, y2 - y1, ink, 2.4))
        placer.avoid_path([(x, y1), (x, y2)], 5)
    # the names and energies: each at its level's height, fanned out where the levels crowd, on a leader from the level
    base = [ypx(e) + 4 for _, e in levels]
    fanned = _spread(base, 13.0)
    for (name_, e), at0, at in zip(levels, base, fanned):
        words_e = f"{number(e, 4)} {unit}"
        for words, x, anchor, ink, size, edge, near in (
            (name_, left - 14, "end", "ink", 11, left - 2, left - 12),
            (words_e, right + 8, "start", "ink-2", 10, right + 2, right + 6),
        ):
            placer.avoid_box(text_box(x, at, words, anchor, size))
            out.append(label(x, at, words, anchor, ink=ink, size=size))
            if abs(at - at0) > 1.0:
                out.append(segment(edge, ypx(e), near, at - 3, "ink-3", 0.8))
    for k, (up, lo, words, nm) in enumerate(transitions):
        x = left + (right - left) * (k + 0.5) / count
        y1, y2 = ypx(levels[up][1]), ypx(levels[lo][1])
        ink = wavelength_rgb(nm) if nm else "truth"
        out.append(placer.put(x, (y1 + y2) / 2, words, "middle", ink if nm else "truth", 10, offsets=[(0, 0, "middle"), (7, 0, "start"), (-7, 0, "end")]))
    return finish(w, h, caption, "".join(out))


def wave_function(states, *, xlim, xticks, walls=(), ylim=None, xlabel="position", ylabel="", width=560,
                  caption="Wave functions and their probability densities"):
    """One panel a state, stacked: the amplitude ψ (blue line) and the probability density |ψ|² (pink,
    filled) from the arrays `states[i] = dict(label, energy, xs, psi, density)` in the units the caller
    states in `ylabel`; the potential's walls (`walls`: positions) drawn as thick rules with the floor, the
    state's name and energy written in the panel."""
    n = len(states)
    w = width
    left, top, right, bottom = _margins(width)
    panel = 0.22 * w if width >= 420 else 0.32 * w
    h = round(top + 4 + n * panel + (n - 1) * 26 + bottom)
    placer = Placer(w, h)
    ymax = ylim or max(max(max(abs(v) for v in s["psi"]), max(s["density"])) for s in states) * 1.12
    out = []
    for i, s in enumerate(states):
        y0 = top + 4 + i * (panel + 26)
        frame = Frame(left, y0, w - left - right, panel, xlim, (-ymax, ymax))
        last = i == n - 1
        yt = [(-round(ymax * 0.8, 1), f"{-round(ymax * 0.8, 1):g}".replace("-", "−")), (0.0, "0"), (round(ymax * 0.8, 1), f"{round(ymax * 0.8, 1):g}")]
        out.append(frame.axes(xticks if last else [], yt, xlabel if last else "", ""))
        placer.avoid_axes(frame, xticks if last else [], yt, xlabel if last else "", "")
        if i == 0 and ylabel:
            out.append(text(w - right, top - 1, ylabel, "end", "ink-2", 10))
            placer.avoid_box(text_box(w - right, top - 1, ylabel, "end", 10))
        out.append(band(frame, s["xs"], [0.0] * len(s["xs"]), s["density"], "truth", 0.25, edge=False))
        out.append(line(frame, list(zip(s["xs"], s["density"])), "truth", 1.4))
        out.append(line(frame, list(zip(s["xs"], s["psi"])), "range", 2.2))
        for wall in walls:
            out.append(segment(frame.x(wall), frame.top, frame.x(wall), frame.top + frame.height, "ink", 3.0))
        placer.avoid_path([(frame.x(a), frame.y(b)) for a, b in zip(s["xs"], s["psi"])], 5)
        placer.avoid_path([(frame.x(a), frame.y(b)) for a, b in zip(s["xs"], s["density"])], 5)
        out.append(text(frame.left, frame.top - 5, f'{s["label"]},  {s["energy"]}', "start", "ink", 11))
    return finish(w, h, caption, "".join(out))


def spectrum_lines(lines, *, lo=380.0, hi=750.0, width=560, caption="Spectral lines"):
    """A strip of the visible spectrum from `lo` to `hi` nm, a bright line at each wavelength in its own colour
    (`lines`: dict(nm, label)), the wavelength axis below, and each line's name and wavelength above the strip on a
    leader that runs up from the line. A label stands on a row above every label whose text would lie over one of
    the leaders to its right, so no leader crosses a label and no two labels overlap."""
    w, h = width, _h(width, 0.3, 0.5)
    placer = Placer(w, h)
    left, right = 16, w - 16
    x = lambda nm: left + (nm - lo) / (hi - lo) * (right - left)  # noqa: E731
    sy0, sy1 = 0.5 * h, 0.7 * h
    out = [f'<rect x="{left}" y="{sy0:.1f}" width="{right - left}" height="{sy1 - sy0:.1f}" style="fill:#111"/>']
    steps = 80
    for k in range(steps):
        a = lo + (hi - lo) * k / steps
        out.append(f'<rect x="{x(a):.1f}" y="{sy0:.1f}" width="{(right - left) / steps + 0.5:.1f}" height="{sy1 - sy0:.1f}" style="fill:{wavelength_rgb(a)};fill-opacity:0.16"/>')
    for ln in lines:
        out.append(segment(x(ln["nm"]), sy0, x(ln["nm"]), sy1, wavelength_rgb(ln["nm"]), 2.4))
        placer.avoid_path([(x(ln["nm"]), sy0), (x(ln["nm"]), sy1)], 4)
    placer.avoid_box((left, sy0 - 2, right, sy1 + 2))
    for v in nice_ticks(lo, hi, 6):
        out.append(segment(x(v[0]), sy1, x(v[0]), sy1 + 5, "ink-3", 1.0))
        out.append(text(x(v[0]), sy1 + 18, v[1], "middle", "ink-2", 10))
        placer.avoid_box(text_box(x(v[0]), sy1 + 18, v[1], "middle", 10))
    out.append(text(right, sy1 + 34, "wavelength, nm", "end", "ink-2", 10))
    placer.avoid_box(text_box(right, sy1 + 34, "wavelength, nm", "end", 10))
    # the rows: from the longest wavelength (rightmost) to the shortest; a label's text runs right from its own line,
    # so it must stand above the label of every line whose leader its text would cover
    size = 10
    placed = []  # (x of the line, row level, words)
    for ln in sorted(lines, key=lambda l: -l["nm"]):
        px = x(ln["nm"])
        reach = px + 3 + 0.64 * size * len(ln["label"])
        level = 1 + max([lv for qx, lv, _ in placed if px < qx < reach], default=-1)
        placed.append((px, level, ln["label"]))
    for px, level, words in placed:
        row = sy0 - 10 - 14 * level
        out.append(segment(px, sy0, px, row - 3, "ink-3", 0.8))
        placer.avoid_box(text_box(px + 3, row, words, "start", size))
        out.append(label(px + 3, row, words, "start", ink="ink", size=size))
    return finish(w, h, caption, "".join(out))
