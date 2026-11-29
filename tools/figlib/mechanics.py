"""Mechanics figures: free_body, incline, pulley_and_rope, spring, pendulum, vector_sum, orbit.

Each takes computed quantities (in SI, y up) and lays itself out by its geometry in a view box
`width` wide: arrows from their points of application with lengths from the magnitudes on a stated
scale (the scale bar is drawn), every label placed by the Placer and the finished figure checked by
the overlap test (`finish`). Build a figure at two widths with page.responsive.
"""

import math

from figlib._draw import (
    Placer,
    arrow,
    circle,
    dimension,
    finish,
    label,
    number,
    polygon,
    segment,
)


def _h(width, wide, narrow):
    """The view box height: taller, for the same words, in the phone-width drawing."""
    return round(width * (narrow if width < 420 else wide))


def _unit(dx, dy):
    size = math.hypot(dx, dy) or 1.0
    return dx / size, dy / size


def _nice_bar(value):
    """A round length at or just under `value`: 1, 2 or 5 times a power of ten."""
    if value <= 0:
        return 1.0
    p = 10.0 ** math.floor(math.log10(value))
    for m in (5, 2, 1):
        if m * p <= value:
            return m * p
    return p


def _scale_bar(placer, x, y, scale, unit, longest):
    """A bar of a round number of `unit` at `scale` pixels per unit, with its words."""
    units = _nice_bar(longest * 0.5)
    px = units * scale
    words = f"scale: {number(units)} {unit}"
    placer.avoid_box((x - 2, y - 8, x + px + 2, y + 8))
    return segment(x, y, x + px, y, "ink", 2.0) + segment(x, y - 4, x, y + 4, "ink", 1.2) + segment(
        x + px, y - 4, x + px, y + 4, "ink", 1.2
    ) + placer.put(x, y - 8, words, size=10, offsets=[(0, 0, "start")])


def _forces(placer, forces, origin, scale, unit, axes=None, size=11):
    """Arrows from `origin` (or each force's own `point`, a pixel place) of length |F| * scale.
    A force is dict(name, value (fx, fy) physical with y up, label, ink, point optional, parts optional).
    `axes` = (e1, e2) unit pixel vectors along which a force with parts=True is split, dashed."""
    out, tips = [], []
    for f in forces:
        fx, fy = f["value"]
        px, py = f.get("point", origin)
        dx, dy = fx * scale, -fy * scale
        placer.avoid_path([(px, py), (px + dx, py + dy)], 6.0)
        tips.append((f, px, py, dx, dy))
    for f, px, py, dx, dy in tips:
        ink = f.get("ink", "truth")
        if f.get("parts") and axes:
            e1, e2 = axes
            for e in (e1, e2):
                k = dx * e[0] + dy * e[1]
                cx, cy = px + k * e[0], py + k * e[1]
                out.append(segment(px, py, cx, cy, ink, 1.2, "4 3", 0.8))
                out.append(segment(cx, cy, px + dx, py + dy, ink, 0.8, "2 3", 0.7))
        out.append(arrow(px, py, dx, dy, ink, 2.4))
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.4" style="fill:var(--ink)"/>')
        if f.get("parts") and axes and f.get("parts_labels"):
            for e, words in zip(axes, f["parts_labels"]):
                k = dx * e[0] + dy * e[1]
                cx, cy = px + k * e[0], py + k * e[1]
                ex, ey = _unit(cx - px, cy - py)
                out.append(placer.put(cx + ex * 4, cy + ey * 4 + 4, words, "start" if ex > 0.2 else "end" if ex < -0.2 else "middle", "ink-2", 10))
    for f, px, py, dx, dy in tips:
        ux, uy = _unit(dx, dy)
        tx, ty = px + dx + ux * 5, py + dy + uy * 5
        anchor = "start" if ux > 0.3 else "end" if ux < -0.3 else "middle"
        lift = -4 if uy < -0.3 else 12 if uy > 0.3 else 4
        out.append(placer.put(tx, ty + lift, f["label"], anchor, f.get("ink", "ink-2") if f.get("ink") == "ink" else "ink-2", size))
    return "".join(out)


def _geometry(width, height, slope_deg, block, wedge, fraction=0.55):
    """The surface and the body's place: (body centre, e_along, e_normal, body size, surface pixel line)."""
    th = math.radians(slope_deg)
    w, h = width, height
    x0, y0 = 0.08 * w, 0.78 * h
    length = 0.84 * w / max(math.cos(th), 0.35)
    length = min(length, 0.84 * w / max(math.cos(th), 0.35), 0.66 * h / max(math.sin(th), 0.05))
    x1, y1 = x0 + length * math.cos(th), y0 - length * math.sin(th)
    s = 0.1 * w
    along = (math.cos(th), -math.sin(th))
    normal = (-math.sin(th), -math.cos(th))
    bx, by = x0 + fraction * length * along[0], y0 + fraction * length * along[1]
    half = s / 2 if block else s * 0.6
    centre = (bx + normal[0] * half, by + normal[1] * half)
    return dict(th=th, x0=x0, y0=y0, x1=x1, y1=y1, s=s, along=along, normal=normal, centre=centre, half=half, base=(bx, by), length=length)


def free_body(forces, *, shape="block", slope_deg=0.0, scale=None, unit="N", axes_names=("along", "normal"),
              wedge=False, dims=None, width=560, caption="A free-body diagram"):
    """The forces on one body. `forces`: list of dict(label, value=(fx, fy), ink, point=(px, py) optional,
    parts=True to split along the axes). With `slope_deg` the surface is drawn at that angle with its
    angle arc and the along / normal axes; `wedge` fills the incline and `dims` ({"length": words,
    "height": words}) writes its sides. The arrows' scale (pixels per unit) is chosen so the longest
    is a fifth of the view unless `scale` says; the scale bar is drawn."""
    w, h = width, _h(width, 0.64, 0.86)
    placer = Placer(w, h)
    g = _geometry(w, h, slope_deg, shape == "block", wedge)
    body = []
    biggest = max(math.hypot(*f["value"]) for f in forces)
    if scale is None:
        scale = 0.26 * min(w, h) / biggest
    if slope_deg or wedge:
        if wedge:
            body.append(polygon([(g["x0"], g["y0"]), (g["x1"], g["y0"]), (g["x1"], g["y1"])], "ink-3", 0.12, "ink", 1.3))
        else:
            body.append(segment(g["x0"], g["y0"], g["x1"], g["y1"], "ink", 2.0))
        body.append(segment(g["x0"], g["y0"], g["x1"], g["y0"], "ink-3", 1.0, "4 3"))
        r = 0.14 * w
        arc_end = (g["x0"] + r * math.cos(g["th"]), g["y0"] - r * math.sin(g["th"]))
        body.append(f'<path d="M {g["x0"] + r:.1f},{g["y0"]:.1f} A {r:.1f} {r:.1f} 0 0 0 {arc_end[0]:.1f},{arc_end[1]:.1f}" style="fill:none;stroke:var(--ink-2);stroke-width:1.2"/>')
        placer.avoid_path([(g["x0"], g["y0"]), (g["x1"], g["y1"]), (g["x1"], g["y0"]), (g["x0"], g["y0"])])
        body.append(placer.put(g["x0"] + r + 6, g["y0"] - 4, f"θ = {slope_deg:.1f}°", size=11, offsets=[(0, 0, "start")]))
        if dims:
            body.append(placer.put((g["x0"] + g["x1"]) / 2, g["y0"] + 16, dims.get("length", ""), "middle", size=10))
            body.append(placer.put(g["x1"] + 5, (g["y0"] + g["y1"]) / 2, dims.get("height", ""), size=10, offsets=[(0, 0, "start"), (-6, 0, "end")]))
    else:
        gy = g["y0"]
        g["centre"] = (0.5 * w, 0.46 * h)
        g["half"] = g["s"] / 2 if shape == "block" else g["s"] * 0.6
        g["along"], g["normal"] = (1.0, 0.0), (0.0, -1.0)
        by = g["centre"][1] + g["half"]
        body.append(segment(0.08 * w, by, 0.92 * w, by, "ink", 2.0))
        placer.avoid_path([(0.08 * w, by), (0.92 * w, by)])
    cx, cy = g["centre"]
    if shape == "block":
        s = g["s"]
        corners = []
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px = cx + 0.5 * s * (u * g["along"][0] - v * g["normal"][0])
            py = cy + 0.5 * s * (u * g["along"][1] - v * g["normal"][1])
            corners.append((px, py))
        body.append(polygon(corners, "range", 0.28, "range", 1.6))
        placer.avoid_box((cx - s * 0.75, cy - s * 0.75, cx + s * 0.75, cy + s * 0.75))
    else:
        body.append(circle(cx, cy, g["half"], "range", 0.28, 1.6))
        placer.avoid_box((cx - g["half"], cy - g["half"], cx + g["half"], cy + g["half"]))
    axes = (g["along"], g["normal"]) if slope_deg or any(f.get("parts") for f in forces) else None
    if axes is None:
        axes = ((1.0, 0.0), (0.0, -1.0))
    body.append(_forces(placer, forces, (cx, cy), scale, unit, axes))
    body.append(_scale_bar(placer, 0.06 * w, 0.95 * h, scale, unit, biggest))
    return finish(w, h, caption, "".join(body))


def incline(theta_deg, forces, *, length_words="", height_words="", **kw):
    """An incline drawn as a wedge with its angle and sides, and a block on it with the forces."""
    dims = {"length": length_words, "height": height_words}
    return free_body(forces, shape="block", slope_deg=theta_deg, wedge=True, dims=dims, **kw)


def _box(cx, cy, s, ink="range"):
    return polygon([(cx - s / 2, cy - s / 2), (cx + s / 2, cy - s / 2), (cx + s / 2, cy + s / 2), (cx - s / 2, cy + s / 2)], ink, 0.28, ink, 1.6)


def pulley_and_rope(m1, m2, acceleration, tension, *, g=9.8, mass_unit="kg", layout="atwood", width=560,
                    caption="Two masses on a rope over a pulley"):
    """Atwood's machine (layout "atwood") or a mass on a table pulled by a hanging one ("table"):
    the masses (sized by their mass), the rope, the pulley, the weights and the tension from their
    values on one scale, and the acceleration. `acceleration` is the magnitude; the heavier mass
    (or the hanging one) goes down."""
    w, h = width, _h(width, 0.72, 1.0)
    placer = Placer(w, h)
    out = []
    big = max(m1, m2)
    scale = 0.2 * h / (big * g)
    size = lambda m: (0.07 + 0.06 * math.sqrt(m / big)) * w  # noqa: E731
    if layout == "atwood":
        px, py, pr = 0.5 * w, 0.16 * h, 0.07 * w
        out.append(circle(px, py, pr, "ink", 0.06, 1.8))
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.5" style="fill:var(--ink)"/>')
        placer.avoid_box((px - pr - 2, py - pr - 2, px + pr + 2, py + pr + 2))
        heavy = 0 if m1 >= m2 else 1
        ms = (m1, m2)
        xs = (px - pr, px + pr)
        ys = [0.48 * h, 0.48 * h]
        ys[heavy] += 0.05 * h
        ys[1 - heavy] -= 0.05 * h
        for i in (0, 1):
            s_ = size(ms[i])
            out.append(segment(xs[i], py, xs[i], ys[i] - s_ / 2, "ink", 1.6))
            out.append(_box(xs[i], ys[i], s_))
            placer.avoid_box((xs[i] - s_ / 2, ys[i] - s_ / 2, xs[i] + s_ / 2, ys[i] + s_ / 2))
            out.append(arrow(xs[i], ys[i], 0, ms[i] * g * scale, "refuse", 2.4))
            out.append(arrow(xs[i], ys[i], 0, -tension * scale, "truth", 2.4))
            placer.avoid_path([(xs[i], ys[i] - tension * scale), (xs[i], ys[i] + ms[i] * g * scale)], 6)
        for i in (0, 1):
            side = -1 if i == 0 else 1
            anchor = "end" if side < 0 else "start"
            s_ = size(ms[i])
            x_out = xs[i] + side * (s_ / 2 + 6)
            out.append(placer.put(x_out, ys[i] - s_ / 2 + 8, f"{number(ms[i])} {mass_unit}", anchor, "ink", 12, weight="600"))
            out.append(placer.put(xs[i] + side * 6, ys[i] + ms[i] * g * scale - 2, f"m g = {number(ms[i] * g)} N", anchor, "refuse", 10))
            out.append(placer.put(xs[i] + side * 6, ys[i] - tension * scale + 4, f"T = {number(tension)} N", anchor, "truth", 10))
            direction = 1 if i == heavy else -1
            ax = xs[i] + side * (s_ / 2 + 0.11 * w)
            out.append(arrow(ax, ys[i] - direction * 20, 0, direction * 40, "pass", 2.4))
            out.append(placer.put(ax, ys[i] + direction * 20 + (14 if direction > 0 else -6), f"a = {number(acceleration)} m/s²", "middle", "pass", 10))
    else:
        s1, s2 = size(m1), size(m2)
        table_y = 0.5 * h
        rope_y = table_y - s1 / 2
        pr = 0.05 * w
        xp = 0.66 * w
        py = rope_y + pr
        out.append(polygon([(0.04 * w, table_y), (xp, table_y), (xp, table_y + 0.05 * h), (0.04 * w, table_y + 0.05 * h)], "ink-3", 0.18, "ink", 1.2))
        out.append(circle(xp, py, pr, "ink", 0.06, 1.8))
        out.append(f'<circle cx="{xp:.1f}" cy="{py:.1f}" r="2.5" style="fill:var(--ink)"/>')
        placer.avoid_box((xp - pr - 2, py - pr - 2, xp + pr + 2, py + pr + 2))
        x1 = 0.24 * w
        out.append(_box(x1, table_y - s1 / 2, s1))
        placer.avoid_box((x1 - s1 / 2, table_y - s1, x1 + s1 / 2, table_y))
        out.append(segment(x1 + s1 / 2, rope_y, xp, rope_y, "ink", 1.6))
        x2, y2 = xp + pr, 0.74 * h
        out.append(segment(x2, py, x2, y2 - s2 / 2, "ink", 1.6))
        out.append(_box(x2, y2, s2))
        placer.avoid_box((x2 - s2 / 2, y2 - s2 / 2, x2 + s2 / 2, y2 + s2 / 2))
        out.append(arrow(x2, y2, 0, m2 * g * scale, "refuse", 2.4))
        out.append(arrow(x2, y2, 0, -tension * scale, "truth", 2.4))
        out.append(arrow(x1, rope_y, tension * scale, 0, "truth", 2.4))
        placer.avoid_path([(x2, y2 - tension * scale), (x2, y2 + m2 * g * scale)], 6)
        placer.avoid_path([(x1, rope_y), (xp, rope_y)], 6)
        out.append(arrow(x1, table_y - s1 - 18, 44, 0, "pass", 2.4))
        out.append(placer.put(x1 + 50, table_y - s1 - 14, f"a = {number(acceleration)} m/s²", "start", "pass", 11))
        out.append(placer.put(x1, table_y + 0.05 * h + 14, f"{number(m1)} {mass_unit} on the table", "middle", "ink", 11, weight="600"))
        out.append(placer.put(x2 + s2 / 2 + 6, y2 - s2 / 2 + 8, f"{number(m2)} {mass_unit}", "start", "ink", 12, weight="600"))
        out.append(placer.put(x2 + 6, y2 + m2 * g * scale - 2, f"m g = {number(m2 * g)} N", "start", "refuse", 10))
        out.append(placer.put(x2 - 6, y2 - tension * scale + 4, f"T = {number(tension)} N", "end", "truth", 10))
        out.append(placer.put(x1 + tension * scale / 2, rope_y + 14, f"T = {number(tension)} N", "middle", "truth", 10))
    out.append(_scale_bar(placer, 0.05 * w, 0.95 * h, scale, "N", big * g))
    return finish(w, h, caption, "".join(out))


def spring(natural, position, force, *, mass_size=0.05, unit="m", force_unit="N", turns=9, width=560,
           caption="A mass on a spring"):
    """A mass on a spring fixed to a wall: the coil drawn between the wall and the mass from the numbers,
    the natural length marked, the displacement dimensioned, the restoring force an arrow from the
    mass's centre (its length on a stated scale). Lengths are from the wall; `force` is signed along +x."""
    w, h = width, _h(width, 0.36, 0.56)
    placer = Placer(w, h)
    total = max(natural, position) * 1.35 + mass_size
    px = lambda v: 0.07 * w + v / total * 0.86 * w  # noqa: E731
    y = 0.46 * h
    wall = px(0)
    out = [segment(wall, 0.12 * h, wall, 0.8 * h, "ink", 3.0)]
    for k in range(7):
        out.append(segment(wall, 0.12 * h + k * 0.1 * h, wall - 7, 0.12 * h + k * 0.1 * h + 8, "ink-3", 1.0))
    x_end = px(position)
    amp = 0.07 * h
    pts = [(wall, y)]
    for k in range(1, 2 * turns):
        pts.append((wall + 0.12 * (x_end - wall) + (x_end - wall) * 0.76 * k / (2 * turns), y + (amp if k % 2 else -amp)))
    pts += [(x_end - 0.0, y)]
    out.append("".join(segment(a[0], a[1], b[0], b[1], "ink", 1.8) for a, b in zip(pts, pts[1:])))
    msz = max(mass_size / total * 0.86 * w, 0.07 * w)
    out.append(polygon([(x_end, y - msz / 2), (x_end + msz, y - msz / 2), (x_end + msz, y + msz / 2), (x_end, y + msz / 2)], "range", 0.28, "range", 1.6))
    out.append(segment(0.05 * w, y + msz / 2, 0.97 * w, y + msz / 2, "ink", 1.0))
    placer.avoid_box((wall - 8, 0.1 * h, wall + 2, 0.82 * h))
    placer.avoid_path(pts)
    placer.avoid_box((x_end, y - msz / 2, x_end + msz, y + msz / 2))
    xn = px(natural)
    out.append(segment(xn, 0.12 * h, xn, 0.84 * h, "ink-3", 1.0, "4 3"))
    out.append(placer.put(xn, 0.1 * h, f"natural length {number(natural)} {unit}", "middle", "ink-2", 10, offsets=[(0, 0, "middle"), (0, 0, "start")]))
    if abs(x_end - xn) > 10:
        out.append(dimension(xn, 0.76 * h, x_end, 0.76 * h, "range"))
        out.append(placer.put((xn + x_end) / 2, 0.76 * h + 14, f"x = {number(position - natural)} {unit}", "middle", "range", 11))
    scale = 0.2 * w / abs(force) if force else 1.0
    cx = x_end + msz / 2
    out.append(arrow(cx, y, force * scale, 0, "truth", 2.6))
    out.append(f'<circle cx="{cx:.1f}" cy="{y:.1f}" r="2.4" style="fill:var(--ink)"/>')
    out.append(placer.put(cx + force * scale / 2, y - msz / 2 - 6, f"F = {number(force)} {force_unit}", "middle", "truth", 11, offsets=[(0, 0, "middle"), (0, -6, "end")]))
    out.append(_scale_bar(placer, 0.06 * w, 0.95 * h, scale, force_unit, abs(force)))
    return finish(w, h, caption, "".join(out))


def pendulum(length, amplitude, angle, mass, tension, *, g=9.8, width=560, caption="A pendulum"):
    """A pendulum at `angle` (radians) from the vertical, swinging to `amplitude`: the string, the bob,
    the arc of the swing, the angle, and the forces on the bob (the weight m g, the tension T, the
    component m g sin θ along the swing) on one scale."""
    w, h = width, _h(width, 0.78, 1.05)
    placer = Placer(w, h)
    ox, oy = 0.5 * w, 0.06 * h
    ell = 0.62 * h
    out = [segment(ox - 28, oy, ox + 28, oy, "ink", 3.0)]
    arc_pts = [(ox + ell * math.sin(a), oy + ell * math.cos(a)) for a in [amplitude * (-1 + k / 20) for k in range(41)]]
    out.append("".join(segment(a[0], a[1], b[0], b[1], "ink-3", 0.9, "2 3") for a, b in zip(arc_pts, arc_pts[1:])))
    placer.avoid_path(arc_pts)
    out.append(segment(ox, oy, ox, oy + ell * 1.02, "ink-3", 1.0, "4 3"))
    bx, by = ox + ell * math.sin(angle), oy + ell * math.cos(angle)
    out.append(segment(ox, oy, bx, by, "ink", 1.8))
    r = 0.04 * w
    out.append(circle(bx, by, r, "range", 0.35, 1.8))
    placer.avoid_box((bx - r, by - r, bx + r, by + r))
    placer.avoid_path([(ox, oy), (bx, by)], 4)
    rad = 0.16 * h
    sgn = 1 if angle >= 0 else -1
    out.append(f'<path d="M {ox:.1f},{oy + rad:.1f} A {rad:.1f} {rad:.1f} 0 0 {0 if angle >= 0 else 1} {ox + rad * math.sin(angle):.1f},{oy + rad * math.cos(angle):.1f}" style="fill:none;stroke:var(--ink-2);stroke-width:1.2"/>')
    out.append(placer.put(ox + sgn * (rad * 0.5 * math.sin(angle) + 8), oy + rad + 18, f"θ = {math.degrees(angle):.1f}°", "start" if sgn > 0 else "end", "ink", 11))
    weight = mass * g
    scale = 0.2 * h / weight
    along = (-math.sin(angle), -math.cos(angle))  # toward the pivot
    tang = (math.cos(angle), -math.sin(angle))
    t_dx, t_dy = along[0] * tension * scale, along[1] * tension * scale
    out.append(arrow(bx, by, 0, weight * scale, "refuse", 2.4))
    out.append(arrow(bx, by, t_dx, t_dy, "truth", 2.4))
    comp = weight * math.sin(angle) * scale
    # the component along the swing: m g sin θ toward the middle, perpendicular to the string
    out.append(segment(bx, by + weight * scale, bx - tang[0] * comp, by - tang[1] * comp, "ink-3", 0.8, "3 3"))
    placer.avoid_path([(bx, by), (bx, by + weight * scale)], 6)
    placer.avoid_path([(bx, by), (bx + t_dx, by + t_dy)], 6)
    placer.avoid_path([(bx, by), (bx - tang[0] * comp, by - tang[1] * comp)], 6)
    out.append(placer.put(bx + 8, by + weight * scale + 12, f"m g = {number(weight)} N", "start", "refuse", 11, offsets=[(0, 0, "start"), (-16, 0, "end")]))
    out.append(placer.put(bx + t_dx - 6 * sgn, by + t_dy - 6, f"T = {number(tension)} N", "start" if sgn < 0 else "end", "truth", 11))
    out.append(placer.put(bx - tang[0] * comp - 6 * sgn, by - tang[1] * comp + 14, f"m g sin θ = {number(weight * math.sin(angle))} N", "end" if sgn > 0 else "start", "pass", 11))
    out.append(placer.put(ox + 8, oy + ell * 0.5, f"L = {number(length)} m", "start", "ink-2", 10, offsets=[(0, 0, "start"), (-10, 0, "end")]))
    out.append(_scale_bar(placer, 0.05 * w, 0.96 * h, scale, "N", weight))
    return finish(w, h, caption, "".join(out))


def _fit(points, w, h, margin, equal=True, margin_y=None):
    my = margin if margin_y is None else margin_y
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sx = (w - 2 * margin) / ((x1 - x0) or 1.0)
    sy = (h - 2 * my) / ((y1 - y0) or 1.0)
    if equal:
        sx = sy = min(sx, sy)
    ox = margin + ((w - 2 * margin) - (x1 - x0) * sx) / 2
    oy = my + ((h - 2 * my) - (y1 - y0) * sy) / 2
    return (lambda x, y: (ox + (x - x0) * sx, h - (oy + (y - y0) * sy))), sx


def vector_sum(vectors, *, unit="N", resultant_label=None, parallelogram=False, width=560,
               caption="Vectors added tip to tail"):
    """Vectors added tip to tail from the origin: each `vectors` item is dict(label, value=(x, y), ink);
    the resultant (pink) from the origin to the last tip, drawn beneath, with its components dashed
    when `parallelogram` is set. The view is fitted to the paths, equal in both axes; the scale bar says
    the length."""
    w, h = width, _h(width, 0.6, 0.9)
    placer = Placer(w, h)
    pts, tx, ty = [(0.0, 0.0)], 0.0, 0.0
    for v in vectors:
        tx += v["value"][0]
        ty += v["value"][1]
        pts.append((tx, ty))
    to, scale = _fit(pts, w, h * 0.86, 0.14 * w, margin_y=0.1 * h)
    out = []
    px = [to(*p) for p in pts]
    for a, b in zip(px, px[1:]):
        placer.avoid_path([a, b], 5)
    for i, v in enumerate(vectors):
        (ax, ay), (bx, by) = px[i], px[i + 1]
        out.append(arrow(ax, ay, bx - ax, by - ay, v.get("ink", "range"), 2.4))
    placer.avoid_path([px[0], px[-1]], 5)
    out.append(arrow(px[0][0], px[0][1], px[-1][0] - px[0][0], px[-1][1] - px[0][1], "truth", 2.8))
    if parallelogram:
        out.append(segment(px[0][0], px[0][1], px[-1][0], px[0][1], "truth", 1.0, "4 3"))
        out.append(segment(px[-1][0], px[0][1], px[-1][0], px[-1][1], "truth", 1.0, "4 3"))
    for i, v in enumerate(vectors):
        (ax, ay), (bx, by) = px[i], px[i + 1]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        ux, uy = _unit(bx - ax, by - ay)
        # the label goes to the side away from the resultant
        rx, ry = _unit(px[-1][0] - px[0][0], px[-1][1] - px[0][1])
        sx_, sy_ = -uy, ux
        if sx_ * (mx - px[0][0]) * 0 + sy_ * ry * 0 + (sx_ * rx + sy_ * ry) > 0:
            sx_, sy_ = -sx_, -sy_
        out.append(placer.put(mx + sx_ * 10, my + sy_ * 10 + 4, v["label"], "start" if sx_ > 0.2 else "end" if sx_ < -0.2 else "middle", v.get("ink", "range"), 11))
    rl = resultant_label or "sum"
    mx, my = (px[0][0] + px[-1][0]) / 2, (px[0][1] + px[-1][1]) / 2
    ux, uy = _unit(px[-1][0] - px[0][0], px[-1][1] - px[0][1])
    out.append(placer.put(mx + uy * 12, my - ux * 12 + 4, rl, "middle", "truth", 12, weight="600"))
    out.append(f'<circle cx="{px[0][0]:.1f}" cy="{px[0][1]:.1f}" r="2.6" style="fill:var(--ink)"/>')
    out.append(_scale_bar(placer, 0.06 * w, 0.95 * h, scale, unit, max(math.hypot(*v["value"]) for v in vectors)))
    return finish(w, h, caption, "".join(out))


def orbit(points, *, semi_major, eccentricity, position=None, unit="AU", per_unit=1.0, body_label="body",
          focus_label="Sun", width=560, caption="An orbit about its focus"):
    """A closed path (`points`, (x, y) with the focus at the origin) drawn in equal scale; the focus, the
    empty focus, the centre, the perihelion and the aphelion marked, the radius vector from the focus
    to `position` labelled, the semi-major axis a dimensioned. Numbers in the labels are divided by
    `per_unit` (metres per `unit`)."""
    w, h = width, _h(width, 0.62, 0.92)
    placer = Placer(w, h)
    c = semi_major * eccentricity
    pts = list(points)
    if pts[0] != pts[-1]:
        pts.append(pts[0])
    to, scale = _fit(pts + [(-2 * c, 0.0)], w, h, 0.1 * w, margin_y=0.16 * h)
    out = []
    px = [to(*p) for p in pts]
    out.append("".join(segment(a[0], a[1], b[0], b[1], "range", 2.0) for a, b in zip(px, px[1:])))
    placer.avoid_path(px)
    fx, fy = to(0, 0)
    f2x, f2y = to(-2 * c, 0)
    cxp, cyp = to(-c, 0)
    peri, apo = to(semi_major * (1 - eccentricity), 0), to(-semi_major * (1 + eccentricity), 0)
    out.append(segment(apo[0], apo[1], peri[0], peri[1], "ink-3", 0.9, "4 3"))
    out.append(circle(fx, fy, 6, "refuse", 0.8, 1.2))
    out.append(f'<circle cx="{f2x:.1f}" cy="{f2y:.1f}" r="2.8" style="fill:var(--paper, #fff);stroke:var(--ink);stroke-width:1.2"/>')
    out.append(f'<circle cx="{cxp:.1f}" cy="{cyp:.1f}" r="2" style="fill:var(--ink-3)"/>')
    for pxy in (peri, apo):
        out.append(f'<circle cx="{pxy[0]:.1f}" cy="{pxy[1]:.1f}" r="3" style="fill:var(--range)"/>')
    placer.avoid_box((fx - 8, fy - 8, fx + 8, fy + 8))
    placer.avoid_box((f2x - 5, f2y - 5, f2x + 5, f2y + 5))
    out.append(placer.put(fx + 4, fy + 20, focus_label + " (focus)", "start", "ink", 11, offsets=[(0, 0, "start"), (0, 0, "end")]))
    out.append(placer.put(f2x, f2y + 18, "empty focus", "middle", "ink-2", 10))
    rp = semi_major * (1 - eccentricity) / per_unit
    ra = semi_major * (1 + eccentricity) / per_unit
    out.append(placer.put(peri[0] + 6, peri[1] - 8, f"perihelion {number(rp)} {unit}", "end", "ink-2", 10, offsets=[(0, 0, "end"), (0, 0, "start")]))
    out.append(placer.put(apo[0] - 6, apo[1] - 8, f"aphelion {number(ra)} {unit}", "start", "ink-2", 10, offsets=[(0, 0, "start"), (0, 0, "end")]))
    out.append(placer.put(cxp - 14, cyp + 14, f"a = {number(semi_major / per_unit)} {unit}", "end", "ink", 11, offsets=[(0, 0, "end"), (0, 0, "start")]))
    out.append(placer.put(cxp + 14, cyp - 6, f"e = {number(eccentricity)}", "start", "ink", 11, offsets=[(0, 0, "start"), (0, 0, "end")]))
    if position is not None:
        bx, by = to(*position)
        out.append(arrow(fx, fy, bx - fx, by - fy, "truth", 2.0))
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4.5" style="fill:var(--truth);stroke:var(--paper, #fff);stroke-width:1.2"/>')
        placer.avoid_box((bx - 6, by - 6, bx + 6, by + 6))
        r = math.hypot(*position) / per_unit
        mx, my = (fx + bx) / 2, (fy + by) / 2
        out.append(placer.put(mx, my - 8, f"r = {number(r)} {unit}", "middle", "truth", 11))
        out.append(placer.put(bx + 8, by - 8, body_label, "start", "ink", 11))
    return finish(w, h, caption, "".join(out))
