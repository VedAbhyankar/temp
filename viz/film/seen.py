"""What an observer sees, beside what is: the `seen from PLACE` view line of a space shot of an action world
(viz/film/bodies.py). The frame is split at one lab clock t. The left half draws each body where it is at t, in the
lab frame. The right half draws each body where the light that reaches the observer at t left it: at the retarded
time t_r, the root of c (t - t_r) = |x_obs - x(t_r)|, found by bisection on the run's logged places (before the run's
start a body moves as it started). c is the world's own (a `speed_of_light` row). Each body's colour is shifted by
the Doppler factor D = sqrt(1 - beta^2) / (1 - beta . n), n the unit vector from the body toward the observer, and
its glow is scaled by D^2 (the searchlight, a picture of D^3 to D^4). Its clock, the proper time
tau = integral of sqrt(1 - v^2/c^2) dt by the trapezoid over the logged speeds, is labelled as it is at t (left) and
as the observer reads it, tau(t_r) (right).

A `box BODY (a, b, c)` line draws the body as a box of those sides in its own frame, its axes the lab's: in the lab
the box is shorter by 1/gamma along the body's velocity; in the light each corner is placed at its own retarded
time, so the box looks turned rather than shortened (Terrell, Phys. Rev. 116, 1041, 1959; Penrose, Proc. Camb. Phil.
Soc. 55, 137, 1959). The places, times and the factors are the run's and these formulas; the colours, sizes and
glow are pictures.
"""

import math

from viz.film import recorder, render3d
from viz.film.wire_film import _font, label, smooth


def speed_of_light(film):
    p = film.system.p(False)
    return float(getattr(p.c, "value", p.c)) if hasattr(p, "c") else 299792458.0


def velocity(film, j, clock):
    k, _ = film.index(clock)
    a, b = k, min(k + 1, len(film.times) - 1)
    if a == b:
        a = max(0, b - 1)
    dt = film.times[b] - film.times[a] or 1.0
    return [(q - p) / dt for p, q in zip(film.places[a][j], film.places[b][j])]


def proper_times(film):
    """[[tau at each logged step] per body]: the trapezoid of sqrt(1 - v^2/c^2) over the logged speeds."""
    c = film.light
    out = []
    for j in range(len(film.names)):
        taus = [0.0]
        for k in range(1, len(film.times)):
            r0 = math.sqrt(max(0.0, 1.0 - (film.speeds[k - 1][j] / c) ** 2))
            r1 = math.sqrt(max(0.0, 1.0 - (film.speeds[k][j] / c) ** 2))
            taus.append(taus[-1] + 0.5 * (r0 + r1) * (film.times[k] - film.times[k - 1]))
        out.append(taus)
    return out


def proper_at(film, j, t):
    if t <= film.times[0]:
        return film.taus[j][0] + (t - film.times[0])
    k, f = film.index(t)
    taus = film.taus[j]
    return taus[k] + f * (taus[min(k + 1, len(taus) - 1)] - taus[k])


def contracted(offset, v, c):
    """An offset in the body's own frame as it stands in the lab: shorter by 1/gamma along v."""
    v2 = sum(x * x for x in v)
    if v2 == 0.0:
        return list(offset)
    shrink = 1.0 - math.sqrt(max(0.0, 1.0 - min(v2 / (c * c), 0.999999)))
    along = sum(o * x for o, x in zip(offset, v)) / v2
    return [o - shrink * along * x for o, x in zip(offset, v)]


def place_at(film, j, t, offset=None):
    """(place, velocity) of body j (or of a point at `offset` from it, in its own frame) at lab time t."""
    if t < film.times[0]:
        v = velocity(film, j, film.times[0])
        place = [a + b * (t - film.times[0]) for a, b in zip(film.places[0][j], v)]
    else:
        place, v = film.at(t)[j], velocity(film, j, t)
    if offset is not None:
        place = [a + b for a, b in zip(place, contracted(offset, v, film.light))]
    return place, v


def retarded(film, j, clock, observer, offset=None):
    """(place, velocity, t_r) of body j as the light reaching `observer` at `clock` left it."""
    c = film.light

    def gap(t):
        return c * (clock - t) - math.dist(place_at(film, j, t, offset)[0], observer)

    hi, lo = clock, clock - 2.0 * math.dist(place_at(film, j, clock, offset)[0], observer) / c - 1e-9
    while gap(lo) < 0.0:
        lo -= clock - lo
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if gap(mid) > 0.0 else (lo, mid)
    t_r = 0.5 * (lo + hi)
    place, v = place_at(film, j, t_r, offset)
    return place, v, t_r


def doppler(film, place, v, observer):
    """D = sqrt(1 - beta^2) / (1 - beta . n), n from the source toward the observer."""
    c = film.light
    n = [o - x for o, x in zip(observer, place)]
    size = math.sqrt(sum(x * x for x in n)) or 1.0
    b2 = min(sum(x * x for x in v) / (c * c), 0.999999)
    return math.sqrt(1.0 - b2) / (1.0 - sum(x * y / (c * size) for x, y in zip(v, n)))


def shifted(colour, d):
    """A colour by the Doppler factor: toward blue above 1, toward red below (a picture of the shift)."""
    t = max(-1.0, min(1.0, math.log2(max(d, 1e-6)) / 1.5))
    target = (0.45, 0.65, 1.0) if t > 0 else (1.0, 0.28, 0.15)
    return tuple(a + abs(t) * (b - a) for a, b in zip(colour, target))


def box_ribbons(film, view, clock, observer=None):
    """Each boxed body's twelve edges: in the lab at `clock`, or each corner at its own retarded time."""
    from viz.film.bodies import PALETTE

    out = []
    for name, sides in (view.get("boxes") or {}).items():
        if name not in film.names:
            continue
        j = film.names.index(name)
        corners = []
        for sx in (-0.5, 0.5):
            for sy in (-0.5, 0.5):
                for sz in (-0.5, 0.5):
                    offset = [sx * sides[0], sy * sides[1], sz * sides[2]]
                    if observer is None:
                        corners.append(place_at(film, j, clock, offset)[0])
                    else:
                        corners.append(retarded(film, j, clock, observer, offset)[0])
        d = 1.0
        if observer is not None:
            centre, v, _ = retarded(film, j, clock, observer)
            d = doppler(film, centre, v, observer)
        colour = shifted(PALETTE[j % len(PALETTE)], d)
        for a in range(8):
            for b in range(a + 1, 8):
                if bin(a ^ b).count("1") == 1:
                    out.append([(film.projected(corners[a], 0.0), 0.05, (*colour, 1.4)),
                                (film.projected(corners[b], 0.0), 0.05, (*colour, 1.4))])  # fmt: skip
    return out


def frame(film, time, clock, view, camera, text, alpha):
    """The split frame: the lab at `clock` (left), the light at the observer (right)."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QColor, QFont, QPainter, QPen

    from viz.film.bodies import PALETTE

    w, h, s = film.width, film.height, film.s
    observer = view["seen"]
    halves = (0, 0, w // 2, h), (w // 2, 0, w - w // 2, h)
    boxed = set((view.get("boxes") or {}).keys())
    now = film.at(clock)
    lab, light, notes = [], [], []
    for j, name in enumerate(film.names):
        r = 0.06 if name in boxed else max(0.12, 1.5 * film.radius[j])
        colour = PALETTE[j % len(PALETTE)]
        x, y, z = film.projected(now[j], 0.0)
        lab.append((x, y, z, r, *colour, 1.4))
        there, v, t_r = retarded(film, j, clock, observer)
        d = doppler(film, there, v, observer)
        sx, sy, sz = film.projected(there, 0.0)
        light.append((sx, sy, sz, r, *shifted(colour, d), 1.4 * min(4.0, d * d)))
        notes.append((name, (x, y, z), proper_at(film, j, clock), (sx, sy, sz), proper_at(film, j, t_r), d))
    eye = film.projected(observer, 0.0)
    ahead = film.projected([observer[0], observer[1] + 60.0, observer[2] + 3.0], 0.0)  # she faces the street, +y
    seen_camera = render3d.Camera(eye, ahead, fov=100.0)
    ground = (-0.2 / film.unit, 1.0, (0.05, 0.08, 0.20), camera.target)
    left = film.renderer.draw(camera, lab, film.ribbons(clock, 0.0, now, camera) + box_ribbons(film, view, clock),
                              ground=ground, viewport=halves[0])  # fmt: skip
    right = film.renderer.draw(seen_camera, light, box_ribbons(film, view, clock, observer), ground=ground,
                               viewport=halves[1])  # fmt: skip
    film.last_camera = camera
    image = film.renderer.finish(focus=camera.distance(), range_=max(60.0, camera.distance()), bokeh=0.0)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    after = smooth((time - 3.2) / 0.8)
    def inside(at, half):  # a label only where its body is drawn in that half
        return at if at is not None and half[0] + 10 * s < at[0] < half[0] + half[2] - 220 * s and 0 < at[1] < h else None

    for name, here, tau, there, tau_seen, d in notes:
        label(painter, inside(render3d.project(left[0], left[1], here, w, h, halves[0]), halves[0]),
              f"{name} {tau:.2f} s", s, offset=(16, -24), alpha=0.85 * after)  # fmt: skip
        label(painter, inside(render3d.project(right[0], right[1], there, w, h, halves[1]), halves[1]),
              f"{name} {tau_seen:.2f} s, D {d:.2f}", s, offset=(16, -24), alpha=0.85 * after)  # fmt: skip
    painter.setOpacity(after)
    painter.setFont(_font(26 * s, QFont.Weight.DemiBold))
    painter.setPen(QColor(240, 242, 250))
    painter.drawText(QPointF(40 * s, 56 * s), "AS IT IS: the lab frame at one instant")
    painter.drawText(QPointF(w / 2 + 40 * s, 56 * s), "AS SEEN: the light now reaching the observer")
    painter.setFont(_font(22 * s, mono=True))
    painter.drawText(QPointF(40 * s, 92 * s), f"t = {clock:.2f} s    c = {film.light:g} m/s    labels: each clock")
    painter.setPen(QPen(QColor(255, 255, 255, 90), 2.0 * s))
    painter.drawLine(QPointF(w / 2, 0), QPointF(w / 2, h))
    painter.setOpacity(1.0)
    painter.end()
    return image
