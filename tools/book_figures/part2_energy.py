"""The figures of Chapter 13, "Vis viva and work", drawn from the runs of its worlds and from the geometry of a path.

The runs are reduced by part2_energy_runs.py into part2_energy_runs.json; a figure that shows a run reads that file
and computes nothing of the physics. The figure of the two fields computes its arrows and paths from the formulas in
its caption.

ch13.py names these functions for {{svg:ch13.NAME}}.
"""

import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, arrow, colour, dots, key, line, segment, svg, text, ticks

RUNS = Path(__file__).with_name("part2_energy_runs.json")
BLUE, PINK, GREEN, AMBER = SERIES[0], SERIES[1], SERIES[2], SERIES[3]
WEIGHT_INK = {1: BLUE, 2: PINK, 3: GREEN}  # the ball's weight, in units of the lightest


def _upto(low, high, step, **kw):
    """Ticks every `step` from low, the last at or below high, so that no tick stands above its frame."""
    return ticks(low, low + math.floor((high - low) / step + 1e-9) * step, step, **kw)


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def _circle(cx, cy, r, ink="ink-2", width=1.2, fill="none", dash=None):
    style = f"fill:{fill};stroke:{colour(ink)};stroke-width:{width}"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" style="{style}"/>'


def _polygon(points, ink, opacity=0.18):
    drawn = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{drawn}" style="fill:{colour(ink)};fill-opacity:{opacity};stroke:none"/>'


# --- The opening: 's Gravesande's drop ------------------------------------------------------------------------

def _nice(span):
    """A tick step that gives four to eight ticks over the span."""
    raw = span / 5
    mag = 10 ** math.floor(math.log10(raw))
    for f in (1, 2, 2.5, 5, 10):
        if raw <= f * mag:
            return f * mag
    return 10 * mag


def clay_drop():
    """Left: 's Gravesande's six drops to scale, the rulers e, f, g, h at 9, 18, 27 and 36 inches. Right: the hollow
    each ball leaves, from the run, enlarged, with the width of its mouth (what he measured) and its volume."""
    g = runs()["GRAVESANDE_CLAY"]
    R = g["radius"]
    balls = g["balls"]
    parts = []
    inch = 0.0254
    left = Frame(64, 30, 170, 250, (-0.05, 0.75), (-0.04, 1.0))
    parts.append(left.axes([], [(k * 9 * inch, f"{9 * k} in") for k in range(1, 5)], "", "height of the lowest point"))
    parts.append(segment(left.x(-0.05), left.y(0), left.x(0.75), left.y(0), "ink-2", 1.4))
    parts.append(text(left.x(0.35), left.y(0) + 16, "clay", "middle", "ink-3", 11))
    for k, letter in enumerate("efgh", start=1):
        yk = k * 9 * inch
        parts.append(segment(left.x(-0.05), left.y(yk), left.x(0.75), left.y(yk), "ink-3", 0.6, "3 3"))
        parts.append(text(left.x(0.75) + 4, left.y(yk) + 4, letter, "start", "ink-3", 11, italic=True))
    scale = left.x(1) - left.x(0)
    for name, b in balls.items():
        x0 = 0.1 * list(balls).index(name)
        ink = WEIGHT_INK[b["weight"]]
        cy = b["height"] + R
        parts.append(_circle(left.x(x0), left.y(cy), max(2.5, R * scale), ink, 1.6))
        parts.append(segment(left.x(x0), left.y(cy - R), left.x(x0), left.y(0), ink, 0.8, "2 3"))
        parts.append(text(left.x(x0), left.y(0) + 30, str(b["weight"]), "middle", ink, 11))
    # Right: the hollows, 1 cm = 25 px.
    ox, oy, k = 270, 170, 2500.0
    parts.append(text(ox, 40, "the hollows, enlarged; dashed, the lower part of each ball where it stopped", "start", "ink-2", 12))
    parts.append(segment(ox + 500, oy + 100, ox + 500 + 0.01 * k, oy + 100, "ink-1", 1.6))
    parts.append(text(ox + 500 + 0.005 * k, oy + 114, "1 cm", "middle", "ink-2", 11))
    for j, (name, b) in enumerate(balls.items()):
        ink = WEIGHT_INK[b["weight"]]
        z = b["depth"]
        cx = ox + 34 + j * 70
        parts.append(segment(cx - 34, oy, cx + 34, oy, "ink-2", 1.2))
        half = math.sqrt(max(0.0, 2 * R * z - z * z))
        a0 = math.asin(half / R)
        pts = [(cx - half * k, oy)]
        for i in range(41):
            a = -a0 + 2 * a0 * i / 40
            pts.append((cx + R * math.sin(a) * k, oy + (z - R + R * math.cos(a)) * k))
        pts.append((cx + half * k, oy))
        parts.append(_polygon(pts, ink, 0.3))
        arc = [(cx + R * math.sin(a) * k, oy + (z - R + R * math.cos(a)) * k)
               for a in (math.radians(-44 + 2 * i) for i in range(45))]  # the ball's lower part, where it stopped
        parts.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in arc)
                     + f'" style="fill:none;stroke:{colour(ink)};stroke-width:0.8;stroke-dasharray:4 3"/>')
        parts.append(text(cx, oy + 30, f"{b['weight']} from {b['inches']} in", "middle", ink, 11))
        parts.append(text(cx, oy + 46, f"mouth {1000 * b['mouth']:.1f} mm", "middle", "ink-2", 10))
        parts.append(text(cx, oy + 60, f"{1e6 * b['volume']:.3f} cm³", "middle", "ink-2", 10))
    return svg(840, 330, "'s Gravesande's six drops into clay to scale, and the hollows the balls leave", "".join(parts))


def clay_dents():
    """Left: the depth against the time from entry for each ball. Right: the volume of each hollow against the ball's
    kinetic energy at the clay, with the line p V = ½ m v²."""
    g = runs()["GRAVESANDE_CLAY"]
    balls = g["balls"]
    t_end = max(b["rest_time"] - b["entry_time"] for b in balls.values()) * 1.15
    z_max = max(b["depth"] for b in balls.values()) * 1.15
    left = Frame(70, 40, 250, 216, (0, 1000 * t_end), (0, 1000 * z_max))
    body = [left.axes(_upto(0, 1000 * t_end, _nice(1000 * t_end)), _upto(0, 1000 * z_max, _nice(1000 * z_max)),
                      "time from entry, in milliseconds", "depth, in millimetres")]  # fmt: skip
    for name, b in balls.items():
        tr = b["impact"]
        pts = [(1000 * t, 1000 * max(0.0, z)) for t, z in zip(tr["t"], tr["z"]) if 0 <= t <= t_end]
        body.append(line(left, pts, WEIGHT_INK[b["weight"]], 1.6, None if b["weight"] == 1 else "5 3"))
    k_max = max(b["kinetic_at_entry"] for b in balls.values()) * 1000 * 1.1
    vol_max = max(b["volume"] for b in balls.values()) * 1e6 * 1.15
    right = Frame(430, 40, 250, 216, (0, k_max), (0, vol_max))
    body.append(right.axes(_upto(0, k_max, _nice(k_max)), _upto(0, vol_max, _nice(vol_max)),
                           "½ m v² at the clay, in millijoules", "volume of the hollow, in cm³"))  # fmt: skip
    p = g["yield"]
    body.append(line(right, [(0, 0), (k_max, 1e3 * k_max / p)], "ink-3", 1.0, "5 4"))
    body.append(text(right.x(k_max * 0.5) - 6, right.y(1e3 * k_max * 0.5 / p) - 8, "p V = ½ m v²", "end", "ink-3", 11))
    for name, b in balls.items():
        point = [(1000 * b["kinetic_at_entry"], 1e6 * b["volume"])]
        body.append(dots(right, point, WEIGHT_INK[b["weight"]], 4.0 if b["weight"] == 1 else 6.5, b["weight"] != 1))
    body.append(key(445, 52, [(BLUE, "weight 1, from 9, 18, 27, 36 in"), (PINK, "weight 2, from 9 and 18 in", "dash"),
                              (GREEN, "weight 3, from 9 and 18 in", "dash")], size=10))  # fmt: skip
    return svg(700, 300, "The depth of six balls in clay against the time, and the volume of each hollow against the "
               "ball's kinetic energy at the clay", "".join(body))  # fmt: skip

# --- 13.1: Leibniz's two bodies -------------------------------------------------------------------------------


def leibniz_bodies():
    """Left: the height of each body against the time, from the run. Right: m v and m v² at the floor, as bars."""
    d = runs()["LEIBNIZ_POUND_AND_FOOT"]
    a, b = d["bodies"]["Pound"], d["bodies"]["FourPounds"]
    left = Frame(70, 26, 300, 220, (0, 1.05), (-0.05, 1.6))
    body = [left.axes(_upto(0, 1.0, 0.2, digits=1), _upto(0, 1.2, 0.2, digits=1), "time, in seconds",
                      "height, in metres")]  # fmt: skip
    for row, ink, words in ((a, BLUE, "1 lb from 4 ft"), (b, PINK, "4 lb from 1 ft")):
        pts = list(zip(row["trace"]["t"], row["trace"]["y"]))
        body.append(line(left, pts, ink, 2.0))
    body.append(key(190, 40, [(BLUE, "1 lb from 4 ft"), (PINK, "4 lb from 1 ft")]))
    # Right: two pairs of bars, each pair scaled to its larger member.
    base, top = 250, 40
    x0 = 470
    for k, (label, va, vb, unit) in enumerate((("m v", a["momentum"], b["momentum"], "kg m/s"),
                                               ("m v²", a["vis_viva"], b["vis_viva"], "kg m²/s²"))):  # fmt: skip
        big = max(va, vb)
        for j, (v, ink) in enumerate(((va, BLUE), (vb, PINK))):
            x = x0 + k * 110 + j * 34
            h = (base - top) * v / big
            body.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="28" height="{h:.1f}" '
                        f'style="fill:{colour(ink)};fill-opacity:0.75"/>')  # fmt: skip
            body.append(text(x + 14, base - h - 5, f"{v:.3f}", "middle", ink, 10))
        body.append(text(x0 + k * 110 + 31, base + 16, label, "middle", "ink-2", 12, italic=True))
        body.append(text(x0 + k * 110 + 31, base + 30, unit, "middle", "ink-3", 10))
    body.append(segment(x0 - 8, base, x0 + 210, base, "ink-2", 1.0))
    return svg(700, 300, "Leibniz's two bodies: their heights against the time, and their m v and m v² at the floor",
               "".join(body))  # fmt: skip


# --- 13.2: two measures ---------------------------------------------------------------------------------------


def two_measures():
    """The clay's push on the two balls of equal quantity of motion, against the time (left) and against the depth
    (right), from the run; the areas shaded."""
    d = runs()["EQUAL_MOMENTUM_CLAY"]["balls"]
    hv, lt = d["Heavy"], d["Light"]
    f_max = max(max(hv["trace"]["force"]), max(lt["trace"]["force"])) * 1.1
    t_max = max(hv["contact_time"], lt["contact_time"]) * 1000 * 1.15
    z_max = max(hv["depth"], lt["depth"]) * 1000 * 1.15
    left = Frame(70, 40, 250, 206, (0, t_max), (0, f_max))
    right = Frame(420, 40, 250, 206, (0, z_max), (0, f_max))
    body = [left.axes(_upto(0, t_max, _nice(t_max)), _upto(0, f_max, _nice(f_max)), "time from entry, in ms",
                      "the clay's push, in newtons"),
            right.axes(_upto(0, z_max, _nice(z_max)), _upto(0, f_max, _nice(f_max)), "depth, in millimetres",
                       "the clay's push, in newtons")]  # fmt: skip
    for row, ink in ((lt, PINK), (hv, BLUE)):
        tr = row["trace"]
        tf = [(1000 * t, f) for t, f in zip(tr["t"], tr["force"]) if t >= 0]
        zf = [(1000 * z, f) for t, z, f in zip(tr["t"], tr["z"], tr["force"]) if t >= 0]
        for frame, pts in ((left, tf), (right, zf)):
            poly = [(frame.x(pts[0][0]), frame.y(0))] + [(frame.x(a), frame.y(b)) for a, b in pts]
            poly.append((frame.x(pts[-1][0]), frame.y(0)))
            body.append(_polygon(poly, ink, 0.14))
            body.append(line(frame, pts, ink, 2.0))
    body.append(key(80, 308, [(BLUE, f"0.6 kg at 1 m/s: area {hv.get('area_time', hv['impulse']):.4f} N s"),
                              (PINK, f"0.2 kg at 3 m/s: area {lt.get('area_time', lt['impulse']):.4f} N s")]))  # fmt: skip
    body.append(key(430, 308, [(BLUE, f"area {hv.get('area_depth', hv['work']):.4f} J"),
                               (PINK, f"area {lt.get('area_depth', lt['work']):.4f} J")]))
    return svg(700, 350, "The push of clay on two balls of equal momentum, against the time and against the depth",
               "".join(body))  # fmt: skip


# --- 13.3: two wires ------------------------------------------------------------------------------------------


def two_wires():
    """Left: the two wires from A to B with the balls' places every 0.05 s. Right: kinetic energy against the drop."""
    d = runs()["TWO_WIRES_WORK"]
    beads = d["beads"]
    left = Frame(70, 26, 220, 220, (-0.1, 1.1), (0.9, 2.1))
    body = [left.axes(_upto(0, 1, 0.25, digits=2), _upto(1, 2, 0.25, digits=2), "across, in metres",
                      "height, in metres")]  # fmt: skip
    inks = {"along": AMBER, "turn": GREEN, "along_air": AMBER, "turn_air": GREEN}
    for key_, b in beads.items():
        tr = b["trace"]
        if not b["air"]:
            body.append(line(left, list(zip(tr["x"], tr["y"])), inks[key_], 1.6))
        marks = []
        nxt = 0.0
        for t, x, y in zip(tr["t"], tr["x"], tr["y"]):
            if t >= nxt - 1e-9:
                marks.append((x, y))
                nxt += 0.05
        body.append(dots(left, marks, inks[key_], 3.0 if not b["air"] else 3.4, hollow=b["air"]))
    body.append(text(left.x(0) - 6, left.y(2) - 6, "A", "end", "ink-1", 12))
    body.append(text(left.x(1) + 6, left.y(1) + 14, "B", "start", "ink-1", 12))
    m = d["mass"]
    k_max = d["weight_work_closed"] * 1000 * 1.1
    right = Frame(410, 26, 260, 220, (0, 1.0), (0, k_max))
    body.append(right.axes(_upto(0, 1, 0.25, digits=2), _upto(0, k_max, _nice(k_max)), "drop from A, in metres",
                           "kinetic energy, in millijoules"))  # fmt: skip
    for key_, b in beads.items():
        tr = b["trace"]
        pts = [(2.0 - y, 1000 * 0.5 * m * v * v) for y, v in zip(tr["y"], tr["speed"])]
        body.append(line(right, pts, inks[key_], 2.0, "5 3" if b["air"] else None))
    body.append(key(430, 60, [(AMBER, "straight line"), (GREEN, "quarter circle"), ("ink-3", "dashed: in air", "dash")]))
    return svg(700, 300, "Four balls on two wires, in a vacuum and in air: the paths and the kinetic energy against "
               "the drop", "".join(body))  # fmt: skip


# --- 13.4: a conservative force and one that is not ------------------------------------------------------------


def fields():
    """Arrows of a pull toward a centre below both paths, −𝐫/r³ from it (left) and of the turning force (−y, x) (right) on a grid, with two paths
    from A to B in each; the area between the paths shaded on the right."""
    parts = []
    A, B = (-1.0, -0.4), (1.0, -0.4)
    CENTRE = (0.0, -1.15)  # the centre of the pull, below both paths

    def path_upper(u):  # an arc of a circle above the chord AB
        return (math.cos(math.pi * (1 - u)), -0.4 + 1.0 * math.sin(math.pi * u))

    def path_lower(u):  # the chord itself, bent a little below
        return (-1.0 + 2.0 * u, -0.4 - 0.35 * math.sin(math.pi * u))

    for side, x_left in ((0, 40), (1, 380)):
        frame = Frame(x_left, 30, 280, 230, (-1.5, 1.5), (-1.25, 1.25))
        parts.append(f'<rect x="{frame.left:.1f}" y="{frame.top:.1f}" width="{frame.width:.1f}" '
                     f'height="{frame.height:.1f}" style="fill:none;stroke:{colour("ink-3")};stroke-width:0.8"/>')  # fmt: skip
        up = [path_upper(i / 60) for i in range(61)]
        lo = [path_lower(i / 60) for i in range(61)]
        if side == 1:
            poly = [(frame.x(x), frame.y(y)) for x, y in up] + [(frame.x(x), frame.y(y)) for x, y in reversed(lo)]
            parts.append(_polygon(poly, PINK, 0.12))
        for i in range(-3, 4):
            for j in range(-2, 3):
                x, y = i * 0.45, j * 0.5
                if side == 0:
                    dx, dy = x - CENTRE[0], y - CENTRE[1]
                    r = math.hypot(dx, dy)
                    if r < 0.3:
                        continue
                    fx, fy = -dx / r**3, -dy / r**3
                    s = 0.12 * min(1.0, 0.5 / math.hypot(fx, fy)) * math.hypot(fx, fy) ** 0.5
                    n = math.hypot(fx, fy)
                    fx, fy = fx / n * s * 2.2, fy / n * s * 2.2
                else:
                    fx, fy = -y * 0.16, x * 0.16
                if math.hypot(fx, fy) < 1e-9:
                    continue
                parts.append(arrow(frame.x(x), frame.y(y), frame.x(x + fx) - frame.x(x), frame.y(y + fy) - frame.y(y),
                                   "ink-3", 1.0, 4.0))  # fmt: skip
        if side == 0:
            parts.append(_circle(frame.x(CENTRE[0]), frame.y(CENTRE[1]), 6, "ink-1", 1.2, fill=colour("ink-2")))
        parts.append(line(frame, up, BLUE, 2.0))
        parts.append(line(frame, lo, AMBER, 2.0))
        parts.append(dots(frame, [A, B], "ink-1", 3.4))
        parts.append(text(frame.x(A[0]) - 6, frame.y(A[1]) + 4, "A", "end", "ink-1", 12))
        parts.append(text(frame.x(B[0]) + 6, frame.y(B[1]) + 4, "B", "start", "ink-1", 12))
        words = "a pull toward a centre: equal work" if side == 0 else "the turning force c(−y, x): unequal work"
        parts.append(text(frame.left + frame.width / 2, frame.top + frame.height + 20, words, "middle", "ink-2", 12))
    return svg(700, 290, "A central pull and a turning force, each with two paths between the same points",
               "".join(parts))  # fmt: skip
