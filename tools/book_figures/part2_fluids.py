"""The figures of Chapter 16, "Fluids": drawn from the runs of its worlds and from the geometry of an apparatus.

The runs are reduced by part2_fluids_runs.py into part2_fluids_runs.json; a figure that shows a run reads that file
and computes nothing of the physics. The figures of Torricelli's jets, of Bernoulli's apparatus, of Euler's small
block of fluid and of the upwind scheme's stencil and growth factor compute their geometry (a parabola, a drawing to
the source's dimensions, the modulus of a complex factor) from the numbers in their captions.

ch16.py names these functions for {{svg:ch16.NAME}}; each name begins with "fluids_".
"""

import cmath
import functools
import json
import math
from pathlib import Path

from book_figures.ch0_marks import SERIES, Frame, arrow, clipped, dots, key, line, segment, svg, text, ticks

RUNS = Path(__file__).with_name("part2_fluids_runs.json")
BLUE, PINK, GREEN, AMBER, VIOLET, TEAL, GREY = SERIES
LINE = 0.0254 / 12


@functools.lru_cache(maxsize=None)
def runs():
    return json.loads(RUNS.read_text())


def _rect(x, y, w, h, ink="ink-2", width=1.4, fill="none", opacity=1.0):
    from book_figures.ch0_marks import colour

    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" style="fill:{colour(fill) if fill != "none" else "none"};'
            f'fill-opacity:{opacity};stroke:{colour(ink)};stroke-width:{width}"/>')


def _poly(points, ink="ink-2", width=1.4, fill="none", opacity=1.0, closed=False):
    from book_figures.ch0_marks import colour

    tag = "polygon" if closed else "polyline"
    drawn = " ".join(f"{a:.1f},{b:.1f}" for a, b in points)
    style = f"fill:{colour(fill) if fill != 'none' else 'none'};fill-opacity:{opacity};stroke:{colour(ink)};stroke-width:{width}"
    return f'<{tag} points="{drawn}" style="{style};stroke-linejoin:round"/>'


# --- The opening: Torricelli's jets and the draining tank --------------------------------------------------------


def fluids_tank_jets():
    """A tank 0.40 m tall standing on a table 0.20 m high, full to the brim, with holes in its side 0.10, 0.20 and
    0.30 m below the surface: each jet leaves horizontally at sqrt(2 g h) and falls to the floor along its parabola,
    reaching the distance 2 sqrt(h y), y the hole's height above the floor."""
    H, stand = 0.40, 0.20
    frame = Frame(70, 30, 520, 300, (-0.25, 0.85), (0, 0.66))
    body = [frame.axes(ticks(-0.2, 0.8, 0.2, digits=1), ticks(0, 0.6, 0.2, digits=1),
                       "distance from the tank's wall, in metres", "height above the floor, in metres")]
    # the table and the tank
    body.append(_rect(frame.x(-0.22), frame.y(stand), frame.x(0) - frame.x(-0.22), frame.y(0) - frame.y(stand),
                      "ink-3", 1.2))
    body.append(_rect(frame.x(-0.20), frame.y(stand + H), frame.x(0) - frame.x(-0.20), frame.y(stand) - frame.y(stand + H),
                      "ink-1", 1.8))
    body.append(_rect(frame.x(-0.20), frame.y(stand + H), frame.x(0) - frame.x(-0.20), frame.y(stand) - frame.y(stand + H),
                      "none", 0, BLUE, 0.12))
    for depth, ink in ((0.10, BLUE), (0.20, PINK), (0.30, GREEN)):
        y0 = stand + H - depth
        reach = 2 * math.sqrt(depth * y0)
        pts = [(reach * k / 60, y0 - y0 * (k / 60) ** 2) for k in range(61)]
        body.append(line(frame, pts, ink, 2.0))
        body.append(dots(frame, [(0, y0)], ink, 3.2))
        dy = -22 if depth == 0.20 else -6
        body.append(text(frame.x(reach), frame.y(0) + dy, f"{reach:.3f} m", "middle", ink, 11))
        body.append(text(frame.x(0) - 6, frame.y(y0) + 4, f"h = {depth:.2f} m", "end", ink, 11))
    return svg(640, 380, "Three jets from holes at three depths in the side of a full tank", "".join(body))


def tank():
    return runs()["TORRICELLI_TANK"]


def fluids_tank_drain():
    """Left: the level against the time, from the run, with the quasi-steady law h0 (1 - t/T)^2 as rings. Right: the
    jet's speed in the first 30 ms after the hole is opened, from a run at 0.1 ms, with the closed form of a column
    accelerated at a fixed level."""
    d = tank()
    left = Frame(70, 30, 260, 230, (0, 170), (0, 0.52))
    body = [left.axes(ticks(0, 160, 40), ticks(0, 0.5, 0.1, digits=1), "time, in seconds", "level, in metres")]
    body.append(line(left, list(zip(d["t"], d["level"])), BLUE, 2.0))
    body.append(dots(left, list(zip(d["t"], d["quasi_level"]))[::24], PINK, 3.0, hollow=True))
    body.append(segment(left.x(d["empties"]), left.y(0) - 5, left.x(d["empties"]), left.y(0) + 5, "ink-1", 1.6))
    body.append(text(left.x(d["empties"]), left.y(0) - 9, f"T = {d['empties']:.1f} s", "end", "ink-2", 11))
    s = d["start"]
    right = Frame(420, 30, 250, 230, (0, 30), (0, 3.4))
    body.append(right.axes(ticks(0, 30, 10), ticks(0, 3, 1), "time after opening, in milliseconds",
                           "speed of the jet, in metres per second"))
    body.append(line(right, [(0, s["v_torricelli"]), (30, s["v_torricelli"])], "ink-3", 1.0, "5 4"))
    body.append(text(right.x(30), right.y(s["v_torricelli"]) - 6, f"√(2gh) = {s['v_torricelli']:.3f} m/s", "end",
                     "ink-3", 11))
    body.append(line(right, [(t * 1000, v) for t, v in zip(s["t"], s["speed"])], BLUE, 2.0))
    body.append(dots(right, [(t * 1000, v) for t, v in zip(s["t"], s["tanh"])][::15], PINK, 3.0, hollow=True))
    body.append(key(470, 230, [(BLUE, "run"), (PINK, "closed form", "dot")]))
    return svg(700, 300, "The draining tank: the level over the whole drain, and the jet's speed in its first "
               "milliseconds", "".join(body))


# --- 16.1: Bernoulli's tube --------------------------------------------------------------------------------------


def fluids_bernoulli_apparatus():
    """Bernoulli's apparatus of Section XII, redrawn to scale from his dimensions in English inches: the box 14 in
    high, the water 9 in 7 lines above the tube's axis, the iron tube 4 in 2 lines long and 7 lines across with its
    cover and hole (here the third cover, 5 lines), the side tube at the middle of the iron tube, and the glass tube
    above it, in which the water stands lower than in the box by the descent ng while the water flows."""
    s = 22.0  # pixels per inch
    x0, y0 = 60.0, 360.0  # the box's lower left corner on the page
    box_w, box_h = 8.0, 14.0  # the box's 3 ft length is cut: only its end near the tube is drawn
    axis = 1.2  # the tube's axis above the box's floor, in inches (not given: chosen)
    head = 9 + 7 / 12
    tube_len, bore, hole = 4 + 2 / 12, 7 / 12, 5 / 12
    d = runs()["BERNOULLI_TUBE_1738"]["experiments"][2]
    descent = d["run_lines_at_0_2s"] / 12  # inches
    X = lambda v: x0 + v * s  # noqa: E731
    Y = lambda v: y0 - v * s  # noqa: E731
    body = []
    # the box, its water and the cut
    body.append(_poly([(X(0), Y(box_h)), (X(0), Y(0)), (X(box_w), Y(0)), (X(box_w), Y(box_h))], "ink-1", 1.8))
    body.append(_rect(X(0), Y(axis + head), box_w * s, (axis + head) * s, "none", 0, BLUE, 0.12))
    body.append(segment(X(0), Y(axis + head), X(box_w), Y(axis + head), BLUE, 1.2))
    body.append(text(X(0.3), Y(box_h) + 14, "box, 14 in high (its 3 ft length cut)", "start", "ink-3", 11))
    # the tube
    t0 = box_w
    body.append(_rect(X(t0), Y(axis + bore / 2), tube_len * s, bore * s, "ink-1", 1.6, BLUE, 0.12))
    # the cover with its hole
    body.append(segment(X(t0 + tube_len), Y(axis + bore / 2), X(t0 + tube_len), Y(axis + hole / 2), "ink-1", 3.0))
    body.append(segment(X(t0 + tube_len), Y(axis - hole / 2), X(t0 + tube_len), Y(axis - bore / 2), "ink-1", 3.0))
    # the jet, a parabola from the hole at the speed of a fall from the head
    v = math.sqrt(2 * 9.81 * head * 0.0254)
    pts = []
    for k in range(40):
        t = k * 0.006
        xx = t0 + tube_len + v * t / 0.0254
        yy = axis - 0.5 * 9.81 * t * t / 0.0254
        if yy < -1.5:
            break
        pts.append((X(xx), Y(yy)))
    body.append(_poly(pts, BLUE, 1.6))
    # the side tube and the glass tube
    mid = t0 + tube_len / 2
    glass_top = axis + head + 1.2
    body.append(_rect(X(mid - 0.08), Y(glass_top), 0.16 * s, (glass_top - axis - bore / 2) * s, "ink-2", 1.2))
    body.append(_rect(X(mid - 0.08), Y(axis + head - descent), 0.16 * s, (head - descent - bore / 2) * s, "none", 0,
                      BLUE, 0.35))
    body.append(segment(X(mid - 1.2), Y(axis + head), X(mid + 0.6), Y(axis + head), "ink-3", 1.0, "4 3"))
    body.append(segment(X(mid + 0.3), Y(axis + head), X(mid + 0.3), Y(axis + head - descent), PINK, 1.4))
    body.append(text(X(mid + 0.45), Y(axis + head - descent / 2) + 4, f"ng = {d['run_lines_at_0_2s']:.1f} lines",
                     "start", PINK, 11))
    # dimensions
    body.append(segment(X(box_w - 0.6), Y(axis), X(box_w - 0.6), Y(axis + head), "ink-3", 1.0))
    body.append(text(X(box_w - 0.75), Y(axis + head / 2), "9 in 7 lines", "end", "ink-3", 11))
    body.append(text(X(t0 + tube_len / 2), Y(axis - bore / 2) + 16, "4 in 2 lines long, 7 lines across", "middle",
                     "ink-3", 11))
    body.append(text(X(t0 + tube_len) + 6, Y(axis + bore / 2) - 6, "cover, hole 5 lines", "start", "ink-3", 11))
    body.append(text(X(mid) , Y(glass_top) - 6, "glass tube", "middle", "ink-3", 11))
    # a scale bar of 2 inches
    body.append(segment(X(0), Y(-1.2), X(2), Y(-1.2), "ink-2", 1.6))
    body.append(text(X(1), Y(-1.2) + 15, "2 inches", "middle", "ink-2", 11))
    return svg(640, 420, "Bernoulli's box, iron tube, cover and glass tube, drawn to his dimensions", "".join(body))


def fluids_bernoulli_runs():
    """Left: the speed of the water in the iron tube after the hole is opened, for the three covers, from the run.
    Right: the descent in the glass tube for each cover: Bernoulli's observation, his law a/n^2 and the run."""
    d = runs()["BERNOULLI_TUBE_1738"]
    left = Frame(70, 30, 260, 220, (0, 0.4), (0, 1.25))
    body = [left.axes(ticks(0, 0.4, 0.1, digits=1), ticks(0, 1.2, 0.4, digits=1), "time after opening, in seconds",
                      "speed in the tube, in metres per second")]
    inks = (BLUE, PINK, GREEN)
    for e, ink in zip(d["experiments"], inks):
        pts = [(t, v) for t, v in zip(e["t"], e["speed"]) if t <= 0.4]
        body.append(line(left, pts, ink, 2.0))
        body.append(text(left.x(0.4) - 2, left.y(pts[-1][1]) - 6, f"hole {e['hole_lines']:.1f} lines", "end", ink, 11))
    right = Frame(430, 30, 230, 220, (0.5, 3.5), (0, 32))
    body.append(right.axes([(1, "2.2"), (2, "3.4"), (3, "5")], ticks(0, 30, 10), "hole, in lines",
                           "descent ng, in lines"))
    for k, (e, ink) in enumerate(zip(d["experiments"], inks), start=1):
        body.append(dots(right, [(k - 0.12, e["law_lines"])], "ink-2", 3.6, hollow=True))
        body.append(dots(right, [(k + 0.0, e["run_lines_at_0_2s"])], ink, 3.4))
        if e["observed"]["lines"] is not None:
            body.append(dots(right, [(k + 0.14, e["observed"]["lines"])], AMBER, 4.0))
        else:
            body.append(text(right.x(k + 0.14), right.y(e["law_lines"]) - 10, "> 1", "middle", AMBER, 11))
    body.append(key(450, 60, [("ink-2", "law a/n²", "dot"), (BLUE, "run", "dot"), (AMBER, "Bernoulli's reading", "dot")]))
    return svg(700, 290, "The speed in Bernoulli's tube after the hole is opened, and the descent in the glass tube "
               "for each of his three covers", "".join(body))


# --- 16.2: d'Alembert's paradox ------------------------------------------------------------------------------------


def _contours(grid, levels):
    """Marching squares on the run's stream function: segments (x1, y1, x2, y2) in metres for each level."""
    n = grid["n"]
    lo, h = grid["lo"], grid["h"]
    v = grid["values"]

    def at(i, j):
        return v[i * n + j]

    out = {lev: [] for lev in levels}
    for i in range(n - 1):
        for j in range(n - 1):
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            vals = [at(a, b) for a, b in corners]
            for lev in levels:
                pts = []
                for k in range(4):
                    (a1, b1), (a2, b2) = corners[k], corners[(k + 1) % 4]
                    f1, f2 = vals[k] - lev, vals[(k + 1) % 4] - lev
                    if (f1 < 0) != (f2 < 0):
                        s = f1 / (f1 - f2)
                        pts.append((lo[0] + (a1 + s * (a2 - a1)) * h[0], lo[1] + (b1 + s * (b2 - b1)) * h[1]))
                if len(pts) == 2:
                    out[lev].append((*pts[0], *pts[1]))
                elif len(pts) == 4:
                    out[lev].append((*pts[0], *pts[1]))
                    out[lev].append((*pts[2], *pts[3]))
    return out


def _egg(x, y, a=0.1):
    w = 0.75 + 0.25 * math.tanh(x / a)  # the world writes it 1 - 0.5 / (1 + exp(2 x / a))
    return x * x / (a * a) + y * y / (a * w) ** 2


def fluids_streamlines():
    """The streamlines of the two runs, the levels of the stream function every 0.04 m^2/s, in the middle 0.8 m of
    the duct: left the cylinder, right the egg-shaped body; the bodies' outlines as their worlds define them."""
    body = []
    for side, (name, x_left) in enumerate((("DALEMBERT_CYLINDER", 60), ("DALEMBERT_EGG", 370))):
        grid = runs()[name]["psi_grid"]
        frame = Frame(x_left, 30, 260, 260, (-0.4, 0.4), (-0.4, 0.4))
        body.append(frame.axes(ticks(-0.4, 0.4, 0.2, digits=1), ticks(-0.4, 0.4, 0.2, digits=1), "x, in metres",
                               "y, in metres"))
        levels = [round(0.04 * k, 2) for k in range(-12, 13) if k != 0] + [0.0005, -0.0005]
        segs = []
        for lev, pieces in _contours(grid, levels).items():
            for x1, y1, x2, y2 in pieces:
                segs.append(segment(frame.x(x1), frame.y(y1), frame.x(x2), frame.y(y2), BLUE, 1.0))
        body.append(clipped(frame, f"fluids-stream-{side}", "".join(segs)))
        # the outline
        if side == 0:
            outline = [(0.1 * math.cos(2 * math.pi * k / 120), 0.1 * math.sin(2 * math.pi * k / 120)) for k in range(121)]
        else:
            outline = []
            for k in range(121):
                th = 2 * math.pi * k / 120
                lo_r, hi_r = 0.0, 0.2
                for _ in range(50):
                    r = (lo_r + hi_r) / 2
                    if _egg(r * math.cos(th), r * math.sin(th)) < 1:
                        lo_r = r
                    else:
                        hi_r = r
                outline.append((lo_r * math.cos(th), lo_r * math.sin(th)))
        body.append(line(frame, outline, "ink-1", 1.8))
        body.append(arrow(frame.x(-0.38), frame.y(0.36), 30, 0, "ink-2", 1.6))
        body.append(text(frame.x(-0.38), frame.y(0.36) - 6, "1 m/s", "start", "ink-2", 11))
    return svg(680, 340, "Streamlines of the steady flow past a cylinder and past an egg-shaped body, from the runs",
               "".join(body))


def fluids_ring_pressure():
    """The pressure coefficient 1 - |v|^2/U^2 on the circle 1.5 radii from the body's centre, against the angle from
    the downstream direction. Left: the cylinder's run and the closed form. Right: the egg-shaped body's run, the
    downstream half (angles 0 to 90 degrees) and the upstream half at the mirrored angles."""
    c = runs()["DALEMBERT_CYLINDER"]["ring"]
    e = runs()["DALEMBERT_EGG"]["ring"]
    left = Frame(70, 30, 260, 220, (0, 180), (-1.3, 1.0))
    body = [left.axes(ticks(0, 180, 45), ticks(-1.2, 0.8, 0.4, digits=1), "angle from downstream, in degrees",
                      "pressure coefficient")]
    rows = [r for r in c["rows"] if r["theta_deg"] <= 180]
    body.append(line(left, [(r["theta_deg"], r["cp_closed"]) for r in rows], PINK, 1.6, "5 4"))
    body.append(dots(left, [(r["theta_deg"], r["cp"]) for r in rows][::2], BLUE, 3.0))
    body.append(key(90, 304, [(BLUE, "run", "dot"), (PINK, "closed form", "dash")]))
    right = Frame(430, 30, 230, 220, (0, 90), (-1.3, 1.0))
    body.append(right.axes(ticks(0, 90, 30), ticks(-1.2, 0.8, 0.4, digits=1), "angle from the axis, in degrees",
                           "pressure coefficient"))
    rows = {r["theta_deg"]: r["cp"] for r in e["rows"]}
    body.append(line(right, [(t, rows[t]) for t in range(0, 91, 5)], BLUE, 2.0))
    body.append(line(right, [(t, rows[180 - t]) for t in range(0, 91, 5)], GREEN, 2.0, "6 3"))
    body.append(key(450, 304, [(BLUE, "downstream half"), (GREEN, "upstream half", "dash")]))
    return svg(700, 344, "The pressure round the cylinder and round the egg-shaped body, from the runs",
               "".join(body))


# --- 16.3: Euler's equations ---------------------------------------------------------------------------------------


def fluids_euler_block():
    """A block of fluid dx by dy (the third side, dz, toward the reader) with the pressure on its two faces normal to
    x: p on the left face, p + (dp/dx) dx on the right, each times the face's area dy dz."""
    body = []
    x0, y0, w, h = 220, 70, 200, 130
    body.append(_rect(x0, y0, w, h, "ink-1", 1.8, BLUE, 0.10))
    body.append(arrow(x0 - 90, y0 + h / 2, 80, 0, PINK, 2.2))
    body.append(text(x0 - 94, y0 + h / 2 - 10, "p dy dz", "start", PINK, 12))
    body.append(arrow(x0 + w + 90, y0 + h / 2, -80, 0, PINK, 2.2))
    body.append(text(x0 + w + 94, y0 + h / 2 - 10, "(p + (∂p/∂x) dx) dy dz", "end", PINK, 12))
    body.append(segment(x0, y0 + h + 18, x0 + w, y0 + h + 18, "ink-3", 1.0))
    body.append(text(x0 + w / 2, y0 + h + 34, "dx", "middle", "ink-2", 12, italic=True))
    body.append(segment(x0 - 18, y0, x0 - 18, y0 + h, "ink-3", 1.0))
    body.append(text(x0 - 24, y0 + h / 2 + 30, "dy", "end", "ink-2", 12, italic=True))
    body.append(text(x0 + w / 2, y0 + h / 2 + 4, "mass ρ dx dy dz", "middle", "ink-2", 12))
    body.append(arrow(60, 250, 50, 0, "ink-2", 1.4))
    body.append(arrow(60, 250, 0, -50, "ink-2", 1.4))
    body.append(text(116, 254, "x", "start", "ink-2", 12, italic=True))
    body.append(text(56, 194, "y", "end", "ink-2", 12, italic=True))
    return svg(640, 280, "A small block of fluid and the pressure on its two faces normal to x", "".join(body))


def fluids_sill():
    """Above: the bed and the surface of the stream over the sill at t = 200 s, from the run (lines), with the depth
    the steady flow's cubic gives for the same flux and Bernoulli sum (rings). Below: the flux u h and Bernoulli's sum
    u^2/2 + g (h + b) along the channel, each as its departure from the upstream value, in parts per thousand."""
    d = runs()["SILL_IN_A_STREAM"]["fine"]
    top = Frame(80, 30, 560, 190, (-0.6, 0.6), (0, 0.11))
    body = [top.axes(ticks(-0.6, 0.6, 0.2, digits=1), ticks(0, 0.1, 0.02, digits=2), "", "height above the bed's "
                     "level, in metres")]
    xs = d["x"]
    body.append(line(top, list(zip(xs, d["b"])), "ink-1", 2.0))
    body.append(line(top, [(x, b + h) for x, b, h in zip(xs, d["b"], d["h"])], BLUE, 2.0))
    body.append(dots(top, [(x, b + h) for x, b, h in zip(xs, d["b"], d["h_closed"])][::6], PINK, 2.8, hollow=True))
    body.append(text(top.x(0.3), top.y(0.104) , "surface", "start", BLUE, 11))
    body.append(text(top.x(0.3), top.y(0.008), "bed", "start", "ink-2", 11))
    bottom = Frame(80, 270, 560, 150, (-0.6, 0.6), (-1.0, 0.4))
    body.append(bottom.axes(ticks(-0.6, 0.6, 0.2, digits=1), ticks(-1.0, 0.4, 0.2, digits=1),
                            "distance along the channel, in metres", "departure, in parts per thousand"))
    body.append(line(bottom, [(x, 1000 * (q / d["q0"] - 1)) for x, q in zip(xs, d["q"])], GREEN, 2.0))
    body.append(line(bottom, [(x, 1000 * (e / d["E0"] - 1)) for x, e in zip(xs, d["E"])], AMBER, 2.0))
    body.append(key(400, 400, [(GREEN, "flux u h"), (AMBER, "Bernoulli's sum u²/2 + g (h + b)")]))
    return svg(680, 460, "The stream over the sill: the surface and the bed, and the flux and Bernoulli's sum along "
               "the channel", "".join(body))


# --- 16.4: Poiseuille's tube --------------------------------------------------------------------------------------


def fluids_poiseuille():
    """Left: the speed across the tube's diameter at 0.2, 0.5, 1, 2, 4 and 20 ms after the pressure is applied, from
    the run (lines), with the series of Bessel functions for a flow started from rest (rings). Right: the speed on
    the axis against the time, run and series."""
    d = runs()["POISEUILLE_TUBE_1846"]
    xs = [x * 1e6 for x in d["x"]]
    left = Frame(70, 30, 280, 230, (-75, 75), (0, 1.05))
    body = [left.axes(ticks(-60, 60, 30), ticks(0, 1.0, 0.2, digits=1), "distance from the axis, in micrometres",
                      "speed along the tube, in metres per second")]
    inks = (TEAL, VIOLET, GREEN, AMBER, PINK, BLUE)
    for prof, ink in zip(d["profiles"], inks):
        body.append(line(left, list(zip(xs, prof["u"])), ink, 1.8))
        body.append(dots(left, list(zip(xs, prof["closed"]))[::4], ink, 2.4, hollow=True))
        mid = len(xs) // 2
        if abs(prof["t"] * 1000 - 4.0) < 0.2:
            body.append(text(left.x(38), left.y(prof["u"][mid]) + 10, "4 ms", "start", ink, 10))
        else:
            body.append(text(left.x(0), left.y(prof["u"][mid]) - 4, f"{prof['t'] * 1000:g} ms", "middle", ink, 10))
    right = Frame(440, 30, 230, 230, (0, 8), (0, 1.05))
    body.append(right.axes(ticks(0, 8, 2), ticks(0, 1.0, 0.2, digits=1), "time, in milliseconds",
                           "speed on the axis, in metres per second"))
    body.append(line(right, [(0, 0)] + [(t * 1000, u) for t, u, _c in d["centre"]], BLUE, 2.0))
    body.append(dots(right, [(t * 1000, c) for t, u, c in d["centre"]][::2], PINK, 2.8, hollow=True))
    body.append(key(520, 230, [(BLUE, "run"), (PINK, "series", "dot")]))
    return svg(700, 300, "The flow in Poiseuille's tube starting from rest: profiles across the tube, and the speed "
               "on the axis", "".join(body))


# --- 16.5: advection on a grid ------------------------------------------------------------------------------------


def fluids_upwind_pulses():
    """The pulse after 1 s, carried 1 m: the exact solution (dashed), the upwind scheme at Courant numbers 0.25, 0.5
    and 0.8, and central differences stepped by RK4 at 0.5, each from its run."""
    d = runs()["ADVECTION"]
    xs = d["x"]
    frame = Frame(70, 30, 560, 250, (1.1, 1.9), (-0.15, 1.05))
    body = [frame.axes(ticks(1.1, 1.9, 0.1, digits=1), ticks(0, 1.0, 0.2, digits=1), "place in the channel, in "
                       "metres", "dye, in kilograms per cubic metre")]
    keep = [i for i, x in enumerate(xs) if 1.1 <= x <= 1.9]
    body.append(line(frame, [(xs[i], d["exact"][i]) for i in keep], "ink-1", 1.4, "5 4"))
    entries = [("ink-1", "exact: the start moved 1 m", "dash")]
    for run, ink in zip(d["upwind"], (GREEN, AMBER, BLUE)):
        body.append(line(frame, [(xs[i], run["dye"][i]) for i in keep], ink, 2.0))
        entries.append((ink, f"upwind, C = {run['C']}"))
    body.append(line(frame, [(xs[i], d["centred_rk4"]["dye"][i]) for i in keep], PINK, 1.6))
    entries.append((PINK, "central differences, RK4, C = 0.5"))
    body.append(key(420, 60, entries))
    return svg(680, 320, "A pulse carried 1 m by the upwind scheme at three Courant numbers and by central "
               "differences", "".join(body))


def fluids_courant():
    """Left: the stencil of the upwind scheme on the plane of place and time at C = 0.6 and C = 1.4, the
    characteristic x - U t = constant through the new value, and its foot one step back. Right: the factor by which
    one step multiplies a wave of phase theta per cell, |1 - C (1 - exp(-i theta))| for the upwind scheme at C = 0.5,
    1 and 1.05, and |1 - i C sin theta| for central differences under forward Euler at C = 0.5."""
    body = []
    for k, (C, ink) in enumerate(((0.6, GREEN), (1.4, AMBER))):
        x_left = 60 + k * 170
        frame = Frame(x_left, 50, 140, 140, (-2.5, 0.5), (0, 1.2))
        for i in (-2, -1, 0):
            body.append(segment(frame.x(i), frame.y(0), frame.x(i), frame.y(1), "ink-3", 0.6, "2 3"))
            body.append(text(frame.x(i), frame.y(0) + 14, ["i−2", "i−1", "i"][i + 2], "middle", "ink-2", 10))
        body.append(segment(frame.x(-2.4), frame.y(0), frame.x(0.4), frame.y(0), "ink-3", 1.0))
        body.append(segment(frame.x(-2.4), frame.y(1), frame.x(0.4), frame.y(1), "ink-3", 1.0))
        body.append(segment(frame.x(0), frame.y(1), frame.x(-C), frame.y(0), PINK, 1.6, "5 3"))
        body.append(segment(frame.x(0), frame.y(1), frame.x(0), frame.y(0), BLUE, 2.0))
        body.append(segment(frame.x(0), frame.y(1), frame.x(-1), frame.y(0), BLUE, 2.0))
        body.append(dots(frame, [(0, 0), (-1, 0)], BLUE, 3.2))
        body.append(dots(frame, [(0, 1)], "ink-1", 3.6, hollow=True))
        body.append(dots(frame, [(-C, 0)], ink, 3.6))
        body.append(text(frame.x(-1.1), frame.y(1.2), f"C = {C}", "middle", "ink-1", 12))
    body.append(text(60, 230, "n + 1 above, n below; the foot of the characteristic", "start", "ink-3", 10))
    right = Frame(430, 40, 240, 200, (0, math.pi), (0.0, 1.25))
    body.append(right.axes([(0, "0"), (math.pi / 2, "π/2"), (math.pi, "π")], ticks(0, 1.2, 0.2, digits=1),
                           "phase per cell θ", "factor per step"))
    curves = []
    for C, ink, dash in ((0.5, GREEN, None), (1.0, "ink-1", "5 4"), (1.05, AMBER, None)):
        pts = [(t, abs(1 - C * (1 - cmath.exp(-1j * t)))) for t in [math.pi * j / 100 for j in range(101)]]
        curves.append(line(right, pts, ink, 2.0, dash))
    pts = [(t, abs(1 - 0.5j * math.sin(t))) for t in [math.pi * j / 100 for j in range(101)]]
    curves.append(line(right, pts, PINK, 2.0))
    body.append(clipped(right, "fluids-growth", "".join(curves)))
    body.append(key(450, 296, [(GREEN, "upwind, C = 0.5"), (AMBER, "upwind, C = 1.05"), ("ink-1", "upwind, C = 1", "dash"),
                               (PINK, "central, forward Euler, C = 0.5")], step=15, size=10))
    return svg(700, 368, "The upwind stencil and the foot of the characteristic at two Courant numbers, and the "
               "factor per step of each scheme", "".join(body))
