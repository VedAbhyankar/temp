"""The space layout's back end for a scene of charged bodies in fixed sources (loops, magnets, poles): it executes
the `space` shots of a program's film (simulation/language/lowering/film.py, read_view) in 3D with render3d.py.

The run is made once, to the program's stop, before the first frame; each shot replays the charges' paths
(simulation/mechanics/charges.py, Charges.paths) at its clock, in the lab frame. Drawn: each loop as a thin copper ring where the run's source lies, each pole
and magnet as a sphere, the lines of B traced through the scene's own field, each charge as a sphere with its path
behind it, coloured by its fate in the mirror on its line of force (simulation/observables/gyration_readings.py): held (blue),
lost past a mirror (orange), outside the guiding centre's regime (violet, r_L / L_B above 0.3).

A scene unit is SCALE / L metres, where L is the span of the sources. The scene's axis along which the sources are
spread (z where they do not spread) is drawn across the screen. A shot's `plot Y over X` line draws an inset of
every charge's Y over X up to the clock (the readings of film.PLOT_READINGS). Captions quote live readings,
`{"Electron, 55°".mu}`, at the shot's clock. The numbers drawn are the run's. The colours of fate and the widths are
pictures; no bloom, grid, stars or travelling dashes are drawn, and the frame is shown by one stated tone curve.
"""

import bisect
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen

from simulation.observables import gyration_readings as gyration
from viz.film import recorder, render3d
from viz.film.wire_film import (B_LINE, _font, badge, caption, ease, label, orbit, sci, smooth,
                                title_card)  # fmt: skip

TITLE_SECONDS = 3.2
FADE = 0.8
SCALE = 20.0  # scene units across the sources' span
HELD = (0.32, 0.72, 1.0)
LOST = (1.0, 0.58, 0.22)
OUTSIDE = (0.82, 0.52, 1.0)
COPPER = (1.0, 0.52, 0.2)
POLE = (1.0, 0.28, 0.62)
ADIABATIC = 0.3  # r_L / L_B past which a charge is drawn as outside the guiding centre's regime


def _middles(vector):
    return tuple(float(c.value) for c in vector)


COMPUTED = [  # what each element of the frame is computed from, and what is a picture (the film's README)
    ("Paths of the charges", "the run: simulation/mechanics/charges.py, the Lorentz force of the sources' field, integrated"),
    ("Lines of B", "traced through the scene's own field (the sources' Biot-Savart sum) from fixed seeds"),
    ("Coils, poles", "the run's sources at their places and radii"),
    ("Colour of a charge", "picture keyed to a reading: its fate in the mirror (simulation/observables/gyration_readings.py)"),
    ("Inset plots", "the run's readings (film.PLOT_READINGS) up to the clock"),
    ("Widths, colours, camera", "picture"),
    ("Tone", "one exposure and Reinhard's curve; no bloom, depth of field, grid, stars or grain"),
]


class BodiesFilm:
    """A program's space film over its run of charges in fixed sources: frame(time) is the picture at a film time."""

    def __init__(self, scene, film, log=print):
        self.scene, self.film, self.log = scene, film, log
        self.width, self.height = film["size"]
        self.s = self.height / 1080.0
        if scene.time.value == 0.0:
            scene.run()  # the run, made once: every shot replays it
        log(f"space: the run reaches {scene.time.value:.4g} s")
        charges = scene._charges
        self.bodies = [o for o in scene.objects() if o.id in charges.charges and len(gyration.path(scene, o.id)) > 1]
        if not self.bodies or not charges.magnetic:
            raise ValueError("the space layout draws charges in fixed magnetic sources, or a scene of wires and test "
                             "charges; this scene holds neither")
        self.sources = dict(charges.magnetic)
        self._layout()
        self.read = {o.name: gyration.readings(scene, o.id) for o in self.bodies}
        self.times = {name: [r["t"] for r in read] for name, read in self.read.items()}
        step = self.span / 100.0
        self.fate, self.outcomes = {}, {}
        for o in self.bodies:
            out = gyration.outcome(scene, o.id, step)
            self.outcomes[o.name] = out
            scale = out.get("scale")
            if scale and out["r_L"] / scale > ADIABATIC:
                self.fate[o.name] = OUTSIDE
            else:
                self.fate[o.name] = LOST if out["run"] == "lost" else HELD
        self.past = {o.name: self._past_flags(o.name) for o in self.bodies}
        self.lines = self._field_lines()
        log(f"space: {len(self.lines)} lines of B traced")
        self.renderer = render3d.Renderer(self.width, self.height)
        self.starts, t = [], 0.0
        for shot in film["shots"]:
            self.starts.append(t)
            t += shot["seconds"]
        self.length = t
        self.last_camera = None
        self.title = film.get("title") or ""

    # --- the scene's layout -----------------------------------------------------------------------------------

    def _layout(self):
        """The axis drawn across the screen, the span of the sources and the scale."""
        places = []
        for source in self.sources.values():
            if hasattr(source, "centre"):
                places.append((_middles(source.centre), float(source.radius.value)))
            elif hasattr(source, "at"):
                places.append((_middles(source.at), 0.0))
        spread = [max(p[k] for p, _ in places) - min(p[k] for p, _ in places) for k in range(3)]
        self.axis = max(range(3), key=lambda k: (spread[k], k == 2))
        size = max([r for _, r in places] + [0.0])
        self.span = max(spread[self.axis] + 2.0 * size, 2.0 * size, 1e-9)
        self.unit = SCALE / self.span
        self.centre = tuple(0.5 * (max(p[k] for p, _ in places) + min(p[k] for p, _ in places)) for k in range(3))
        self.ground = -0.62 * self.span * self.unit

    def to_scene(self, x):
        """A place in metres as scene units: the sources' axis across the screen, the next axis up."""
        a = self.axis
        b, c = (a + 1) % 3, (a + 2) % 3
        d = [x[k] - self.centre[k] for k in range(3)]
        return (d[a] * self.unit, d[b] * self.unit, d[c] * self.unit)

    def _field_lines(self):
        """Lines of B from seeds on two rings about the sources' axis through the middle, traced both ways."""
        a = self.axis
        b, c = (a + 1) % 3, (a + 2) % 3
        radii = (0.06, 0.11)
        lines = []
        step = self.span / 70.0
        for ring, count in zip(radii, (6, 10)):
            for k in range(count):
                phi = 2.0 * math.pi * (k + 0.5 * (ring > 0.1)) / count
                seed = list(self.centre)
                seed[b] += ring * self.span * math.cos(phi)
                seed[c] += ring * self.span * math.sin(phi)
                back = self._trace(seed, -step)
                ahead = self._trace(seed, step)
                lines.append(back[::-1] + ahead[1:])
        return lines

    def _trace(self, start, step, count=160):
        here = tuple(start)
        found = [here]
        reach = 1.3 * self.span
        for _ in range(count):
            b = gyration.field(self.scene, here)
            if b is None:
                break
            size = math.sqrt(sum(x * x for x in b))
            middle = tuple(h + 0.5 * step * x / size for h, x in zip(here, b))
            b = gyration.field(self.scene, middle)
            if b is None:
                break
            size = math.sqrt(sum(x * x for x in b))
            here = tuple(h + step * x / size for h, x in zip(here, b))
            if math.dist(here, self.centre) > reach or any(
                    hasattr(s, "at") and math.dist(here, _middles(s.at)) < abs(step) for s in self.sources.values()):
                break
            found.append(here)
        return found

    def _past_flags(self, name):
        """For each sample: whether the guiding centre lies past a mirror's place along its line (lost by then)."""
        out = self.outcomes[name]
        read = self.read[name]
        first = read[0]["centre"]
        axes = []
        for side in out["mirror"]["sides"]:
            if side is not None:
                axis = tuple(p - c for p, c in zip(side[1], first))
                axes.append((axis, sum(x * x for x in axis)))
        flags = []
        for r in read:
            offset = tuple(x - c for x, c in zip(r["centre"], first))
            flags.append(any(sum(o * x for o, x in zip(offset, axis)) / size > 1.0 for axis, size in axes))
        return flags

    # --- readings at a clock ----------------------------------------------------------------------------------

    def index(self, name, t):
        times = self.times[name]
        return max(0, min(len(times) - 1, bisect.bisect_right(times, t) - 1))

    def place(self, name, t):
        """The body's place in metres at the clock t, between its samples."""
        times, read = self.times[name], self.read[name]
        k = self.index(name, t)
        if k + 1 >= len(read) or t <= times[k]:
            return read[k]["x"]
        f = (t - times[k]) / (times[k + 1] - times[k])
        return tuple(a + f * (b - a) for a, b in zip(read[k]["x"], read[k + 1]["x"]))

    def reading(self, name, word, t):
        """(value, unit) of a quoted or plotted reading of a body at the clock t."""
        k = self.index(name, t)
        r = self.read[name][k]
        out = self.outcomes[name]
        axis = "xyz"
        if word in axis:
            return r["x"][axis.index(word)], "m"
        if word == "t":
            return r["t"], "s"
        if word == "v_parallel":
            return r["v_par"], "m/s"
        if word == "mu_ratio":
            return r["mu"] / self.read[name][0]["mu"], ""
        if word == "pitch":
            return math.degrees(r["pitch"]), "deg"
        if word in ("mu", "B", "v_perp", "r_L", "speed"):
            return r[word], {"mu": "J/T", "B": "T", "v_perp": "m/s", "r_L": "m", "speed": "m/s"}[word]
        if word == "turns":
            return sum(1 for a, b in zip(self.read[name][:k], self.read[name][1 : k + 1])
                       if a["v_par"] * b["v_par"] < 0.0), ""  # fmt: skip
        if word == "loss_cone":
            cone = out["mirror"]["loss_cone"]
            return (math.degrees(cone) if cone is not None else float("nan")), "deg"
        if word == "mirror_ratio":
            return out["mirror"]["ratio"] or float("nan"), ""
        if word == "mu_drift":
            turns = [mu for when, _x, mu in gyration.turning_points(self.read[name]) if when <= r["t"]]
            if len(turns) < 2:
                return float("nan"), ""
            return (max(turns) - min(turns)) / (sum(turns) / len(turns)), ""
        if word == "fate":
            return ("lost" if self.past[name][k] else "held"), ""
        if word in ("L_swing", "J_drift"):
            from simulation.language.analysis import principles_magnetic

            if not hasattr(self, "_poincare"):
                self._poincare = principles_magnetic.poincare(self.scene)
            found = self._poincare.get(name)
            return (found[word] if found else float("nan")), "kg m²/s"
        raise KeyError(f"no reading {word!r} of a body")

    # --- the camera -------------------------------------------------------------------------------------------

    def target_place(self, target, t):
        if "point" in target:
            return self.to_scene(target["point"])
        name = target["body"]
        if name in self.read:
            return self.to_scene(self.place(name, t))
        if name in self.sources:
            source = self.sources[name]
            return self.to_scene(_middles(getattr(source, "centre", None) or source.at))
        raise KeyError(f"a view line names {name!r}, which the scene does not hold")

    def camera(self, view, u, t):
        moves = view["camera"] if view else []
        how = (view or {}).get("ease")
        p = u
        if how in ("in", "in_out"):
            p = p * p
        if how in ("out", "in_out"):
            p = smooth(u) if how == "in_out" else 1.0 - (1.0 - u) ** 2
        target, eye = None, None
        for move in moves:
            if move["move"] == "orbit":
                centre = self.target_place(move["around"], t)
                elevation = move["elevation"] or (math.radians(18.0), math.radians(12.0))
                bearing = move["from"] + (move["to"] - move["from"]) * p
                tilt = elevation[0] + (elevation[1] - elevation[0]) * p
                target = centre
                eye = orbit(centre, move["radius"] * self.unit, math.degrees(bearing), math.degrees(tilt))
            elif move["move"] == "follow":
                body = self.target_place(move["target"], t)
                offset = move["offset"] or (0.0, 0.1 * self.span, 0.45 * self.span)
                d = self.to_scene(tuple(c + o for c, o in zip(self.centre, offset)))
                eye = tuple(b + o for b, o in zip(body, d))
                target = body
            elif move["move"] == "look_at":
                target = self.target_place(move["target"], t)
        if target is None:
            target = (0.0, 0.0, 0.0)
            eye = orbit(target, 1.6 * SCALE, -30.0 + 40.0 * p, 16.0)
        if eye is None:
            eye = tuple(x + o for x, o in zip(target, (0.0, 0.25 * SCALE, 1.4 * SCALE)))
        camera = render3d.Camera(eye, target, fov=40.0)
        if how in ("in", "in_out") and self.last_camera is not None and u < 0.4:
            b = smooth(u / 0.4)
            last = self.last_camera
            camera = render3d.Camera(ease(last.eye, camera.eye, b), ease(last.target, camera.target, b), fov=40.0)
        return camera

    # --- the 3D picture ---------------------------------------------------------------------------------------

    def spheres(self, t):
        found = []
        size = 0.0095 * SCALE
        for name in self.read:
            x, y, z = self.to_scene(self.place(name, t))
            found.append((x, y, z, 0.7 * size, *self.fate[name], 1.6))
        for source in self.sources.values():
            if getattr(source, "kind", "") == "monopole":
                x, y, z = self.to_scene(_middles(source.at))
                found.append((x, y, z, 0.016 * SCALE, *POLE, 1.2))
            elif hasattr(source, "moment") and hasattr(source, "at"):
                x, y, z = self.to_scene(_middles(source.at))
                found.append((x, y, z, 0.018 * SCALE, 0.85, 0.85, 0.95, 1.5))
        return found

    def ribbons(self, t, phase):
        found = []
        for source in self.sources.values():
            if hasattr(source, "radius") and hasattr(source, "centre"):
                found += self._ring(source)
        for line in self.lines:
            pts = [self.to_scene(p) for p in line]
            n = len(pts)
            ribbon = []
            for k, p in enumerate(pts):
                fade = math.exp(-((math.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2) / (0.9 * SCALE)) ** 4))
                ribbon.append((p, 0.0010 * SCALE, (*B_LINE, 0.12 * fade)))  # a line of B, traced from the field: plain
            if n > 1:
                found.append(ribbon)
        for name in self.read:
            found += self._trail(name, t)
        return found

    def _ring(self, loop):
        centre, a = _middles(loop.centre), float(loop.radius.value)
        n = _middles(loop.axis) if hasattr(loop, "axis") else (0.0, 0.0, 1.0)
        u = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
        e1 = _unit(_cross(n, u))
        e2 = _cross(n, e1)
        rings = []
        for shift in (0.0,):  # the loop's wire, where the run's source places it
            ring = []
            for k in range(97):
                phi = 2.0 * math.pi * k / 96
                x = tuple(c + shift * self.span * m + a * (math.cos(phi) * p + math.sin(phi) * q)
                          for c, m, p, q in zip(centre, n, e1, e2))  # fmt: skip
                ring.append((self.to_scene(x), 0.0028 * SCALE, (*COPPER, 0.5)))
            rings.append(ring)
        return rings

    def _trail(self, name, t):
        read = self.read[name]
        k = self.index(name, t)
        places = [self.to_scene(r["x"]) for r in read[: k + 1]] + [self.to_scene(self.place(name, t))]
        if len(places) < 2:
            return []
        step = max(1, len(places) // 700)
        places = places[::step] + ([places[-1]] if (len(places) - 1) % step else [])
        n = len(places)
        colour = self.fate[name]
        return [[(p, 0.0014 * SCALE, (*colour, 0.15 + 0.6 * (j / (n - 1)) ** 2))  # the run's path, thin
                 for j, p in enumerate(places)]]  # fmt: skip

    # --- one frame --------------------------------------------------------------------------------------------

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    def frame(self, time):
        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        view = shot.get("view") or {"frame": {"from": {"kind": "lab"}, "to": None}, "split": None, "camera": [],
                                    "ease": None, "table": None, "plot": None}  # fmt: skip
        if view.get("split") or view["frame"]["to"] is not None or view["frame"]["from"]["kind"] != "lab":
            raise ValueError("this back end draws the lab frame alone: a scene of charges in fixed sources has no "
                             "rest frame of a test charge")
        t0, t1 = shot["clock"]
        clock = t0 + (t1 - t0) * u
        camera = self.camera(view, u, clock)
        view_matrix, proj = self.renderer.draw(camera, self.spheres(clock), self.ribbons(clock, 0.6 * time),
                                               ground=None)  # no floor or grid: the run's charges, coils and lines alone
        self.last_camera = camera
        image = self.renderer.finish(exposure=render3d.FILM_EXPOSURE)  # one stated tone curve: no bloom, blur or grain
        overlays = [("badge", self.badge_lines(clock))]
        if k == 0 or (shot["clock"][1] - shot["clock"][0]) < 1e-15:
            overlays += self.labels(view_matrix, proj, clock, u, smooth(time - TITLE_SECONDS))
        if view.get("plot"):
            overlays.append(("plot", view["plot"], clock, smooth(u / 0.08)))
        captions = list(self.film.get("captions", []))
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        alpha = min(smooth(age / 0.35), smooth((end - time) / 0.35))
        text = self.quoted(text, clock) if text else text
        return self.paint(image, time, overlays, text, alpha)

    def badge_lines(self, clock):
        held = sum(1 for name in self.read if not self.past[name][self.index(name, clock)])
        lines = [f"t = {clock * 1e6:6.3f} µs", f"{held} of {len(self.read)} charges inside the mirrors"]
        poles = [s for s in self.sources.values() if getattr(s, "kind", "") == "monopole"]
        if poles:
            lines.append(f"magnetic pole: g = {sci(float(poles[0].strength.value), 3, 'A m')}")
        return lines

    def labels(self, view, proj, clock, u, after):
        w, h = self.width, self.height
        fade = smooth((u - 0.05) / 0.08) * (1.0 - smooth((u - 0.75) / 0.1)) * after
        anchors = []
        for name in self.read:
            at = render3d.project(view, proj, self.to_scene(self.place(name, clock)), w, h)
            if at is not None:
                anchors.append((at, name))
        if not anchors:
            return []
        anchors.sort(key=lambda item: item[0][1])  # top to bottom, so the leaders do not cross
        column = min(at[0] for at, _ in anchors) - 230 * self.s  # a column of labels left of the charges
        top = sum(at[1] for at, _ in anchors) / len(anchors) - 0.5 * 38 * self.s * (len(anchors) - 1)
        found = []
        for j, (at, name) in enumerate(anchors):
            colour = tuple(round(255 * c) for c in self.fate[name])
            offset = ((column - at[0]) / self.s, (top + 38 * self.s * j - at[1]) / self.s - 7)
            found.append(("label", at, name, colour, offset, fade))
        return found

    def quoted(self, text, clock):
        from simulation.language.lowering import film as film_module

        def value_of(name, word):  # a number and its unit kept on one line of the caption
            return _number(*self.reading(name, word, clock)).replace(" ", "\u00a0") if name in self.read else None

        return film_module.replace_quotes(text, value_of)

    def paint(self, image, time, overlays, text, alpha):
        w, h, s = self.width, self.height, self.s
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        for item in overlays:
            if item[0] == "badge":
                shade = QLinearGradient(0.0, 0.0, 520 * s, 0.0)  # keeps the badge legible over a glowing coil
                shade.setColorAt(0.0, QColor(6, 8, 20, 150))
                shade.setColorAt(1.0, QColor(6, 8, 20, 0))
                painter.fillRect(QRectF(0.0, 20 * s, 520 * s, (60 + 30 * len(item[1])) * s), shade)
                badge(painter, 44 * s, 40 * s, s, "LAB FRAME", B_LINE, item[1])
            elif item[0] == "label":
                label(painter, item[1], item[2], s, item[3], item[4], item[5])
            elif item[0] == "plot":
                self.plot(painter, item[1], item[2], item[3])
        if time < TITLE_SECONDS and self.title:
            head, _, tail = self.title.partition(":")
            title_card(painter, w, h, head.strip(), tail.strip(),
                       smooth(time / 0.6) * (1.0 - smooth((time - TITLE_SECONDS + 0.8) / 0.8)))  # fmt: skip
        caption(painter, w, h, text, alpha)
        veil = min(smooth(time / FADE), smooth((self.length - time) / FADE))
        if veil < 1.0:
            painter.fillRect(QRectF(0, 0, w, h), QColor(0, 0, 0, round(255 * (1.0 - veil))))
        painter.end()
        return image

    # --- the inset plot ---------------------------------------------------------------------------------------

    def _range(self, word):
        if word in "xyz":
            k = "xyz".index(word)
            half = 0.62 * self.span if k == self.axis else 0.32 * self.span
            return self.centre[k] - half, self.centre[k] + half
        if word == "mu_ratio":
            return 0.6, 1.4
        values = [self.reading(name, word, r["t"])[0] for name, read in self.read.items()
                  for r in read[:: max(1, len(read) // 300)]]  # fmt: skip
        values = [v for v in values if isinstance(v, float) and math.isfinite(v)]
        low, high = min(values), max(values)
        if word in ("v_parallel",):
            reach = max(abs(low), abs(high))
            return -1.08 * reach, 1.08 * reach
        pad = 0.06 * (high - low or abs(high) or 1.0)
        return (0.0 if low >= 0.0 and word in ("mu", "B", "speed", "v_perp", "r_L") else low - pad), high + pad

    def plot(self, painter, plot, clock, alpha):
        """The inset: each body's Y against X up to the clock, with axes, ticks and the current state as a dot."""
        s, w, h = self.s, self.width, self.height
        rect = QRectF(w - 0.335 * w, 0.075 * h, 0.305 * w, 0.40 * h)
        if not hasattr(self, "_ranges"):
            self._ranges = {}
        for word in (plot["x"], plot["y"]):
            if word not in self._ranges:
                self._ranges[word] = self._range(word)
        (x0, x1), (y0, y1) = self._ranges[plot["x"]], self._ranges[plot["y"]]
        painter.save()
        painter.setOpacity(alpha)
        painter.setPen(QPen(QColor(255, 255, 255, 40), 1.0 * s))
        painter.setBrush(QColor(8, 10, 22, 200))
        painter.drawRoundedRect(rect, 14 * s, 14 * s)
        inner = rect.adjusted(78 * s, 46 * s, -20 * s, -52 * s)

        def at(x, y):
            return QPointF(inner.left() + (x - x0) / (x1 - x0) * inner.width(),
                           inner.bottom() - (y - y0) / (y1 - y0) * inner.height())  # fmt: skip

        painter.setFont(_font(20 * s, QFont.Weight.DemiBold))
        painter.setPen(QColor(236, 238, 246))
        ux, uy = _unit_of(self, plot["x"]), _unit_of(self, plot["y"])
        painter.drawText(QPointF(rect.left() + 22 * s, rect.top() + 32 * s),
                         f"{_axis_name(plot['y'])}{f' ({uy})' if uy else ''} over "
                         f"{_axis_name(plot['x'])}{f' ({ux})' if ux else ''}")  # fmt: skip
        painter.setPen(QPen(QColor(150, 160, 185, 160), 1.2 * s))
        painter.drawRect(inner)
        if x0 < 0.0 < x1:
            painter.drawLine(at(0.0, y0), at(0.0, y1))
        if y0 < 0.0 < y1:
            painter.drawLine(at(x0, 0.0), at(x1, 0.0))
        painter.setFont(_font(15 * s, mono=True))
        painter.setPen(QColor(170, 178, 200))
        for f in (0.0, 0.5, 1.0):
            x = x0 + f * (x1 - x0)
            p = at(x, y0)
            painter.drawText(QPointF(p.x() - 30 * s, p.y() + 22 * s), _tick(x))
            y = y0 + f * (y1 - y0)
            q = at(x0, y)
            painter.drawText(QPointF(q.x() - 74 * s, q.y() + 5 * s), _tick(y))
        painter.setClipRect(inner)
        for name, read in self.read.items():
            k = self.index(name, clock)
            colour = QColor(*(round(255 * c) for c in self.fate[name]))
            path = QPainterPath()
            stride = max(1, k // 900)
            for j, r in enumerate(read[: k + 1 : stride]):
                x, y = self.reading(name, plot["x"], r["t"])[0], self.reading(name, plot["y"], r["t"])[0]
                (path.moveTo if j == 0 else path.lineTo)(at(x, y))
            colour.setAlpha(200)
            painter.setPen(QPen(colour, 1.5 * s))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(path)
            x, y = self.reading(name, plot["x"], clock)[0], self.reading(name, plot["y"], clock)[0]
            colour.setAlpha(255)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(colour)
            painter.drawEllipse(at(x, y), 5 * s, 5 * s)
        painter.restore()


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    size = math.sqrt(sum(x * x for x in a))
    return tuple(x / size for x in a)


AXIS_NAMES = {"v_parallel": "v∥", "v_perp": "v⊥", "mu": "μ", "mu_ratio": "μ / μ₀", "pitch": "pitch", "r_L": "r_L"}


def _axis_name(word):
    return AXIS_NAMES.get(word, word)


def _unit_of(film, word):
    return {"x": "m", "y": "m", "z": "m", "t": "s", "v_parallel": "m/s", "v_perp": "m/s", "speed": "m/s",
            "mu": "J/T", "B": "T", "pitch": "deg", "r_L": "m"}.get(word, "")  # fmt: skip


def _tick(x):
    if x == 0.0:
        return "0"
    if 0.01 <= abs(x) < 1000.0:
        return f"{x:.2f}".rstrip("0").rstrip(".").replace("-", "−")
    return f"{x:.1e}".replace("e+0", "e").replace("e-0", "e−").replace("-", "−")


def _number(value, unit):
    if isinstance(value, str):
        return value
    if isinstance(value, float) and not math.isfinite(value):
        return "-"
    if unit == "deg":
        return f"{value:.1f}°"
    if unit == "" and float(value).is_integer():
        return str(int(value))
    if unit == "" and abs(value) < 1.0:
        return f"{100.0 * value:.2f} %"
    if unit == "m" and abs(value) < 1.0:
        return f"{value * 100.0:.1f} cm"
    return sci(value, 3, unit)


def is_bodies_film(form):
    """Whether a program's space film is of charges in fixed sources (this back end), else of wires and test charges,
    or of a world of the action's rows (viz/film/space.py, viz/film/bodies.py): bodies given a charge, and no wire, test
    charge or action system."""
    methods = {call.method for call in form.calls}
    return "set_charge" in methods and not methods & {"add_charged_wire", "add_test_charge", "add_action_system"}


def record(make_scene, film, out, log=print):
    """Render a program's space film into `out`: film.mp4 and stills/. Returns a summary dict like the recorder's."""
    from pathlib import Path

    from viz.film.space import _platform

    _platform()
    recorder.application()
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    scene = make_scene()
    space = BodiesFilm(scene, film, log=log)
    fps = film["fps"]
    count = round(space.length * fps)
    marks = {round(t * fps): t for t in film.get("stills", [])}
    pipe = recorder._pipe(out / "film.mp4", fps, (space.width, space.height))
    stills = []
    try:
        for k in range(count):
            image = space.frame(k / fps)
            pipe.stdin.write(recorder._bytes(image))
            if k in marks:
                path = out / "stills" / f"still_{marks[k]:06.2f}s.png"
                image.save(str(path), "PNG")
                stills.append((marks[k], str(path), scene.time.value))
            if k % 300 == 0:
                log(f"frame {k} of {count}, film time {k / fps:.2f} s")
    finally:
        pipe.stdin.close()
        error = pipe.stderr.read().decode(errors="replace")
        code = pipe.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {error}")
    log(f"film: {count} frames at {fps} fps, {count / fps:g} s")
    return {"frames": count, "steps": 0, "clock": scene.time.value, "stills": stills, "seconds": count / fps,
            "scene": scene, "checks": {}}  # fmt: skip


def still(make_scene, film, times, out, log=print):
    """Only the frames at `times` (film seconds), saved as PNGs in out/stills."""
    from pathlib import Path

    from viz.film.space import _platform

    _platform()
    recorder.application()
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    space = BodiesFilm(make_scene(), film, log=log)
    for t in times:
        space.frame(t).save(str(out / "stills" / f"still_{t:06.2f}s.png"), "PNG")
    return space
