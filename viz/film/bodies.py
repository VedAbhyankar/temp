"""The space layout's back end for a world of the action's rows (decision S4, docs/project/plans/action_language.md):
the particles drawn in 3D with render3d.py, each a lit sphere with the trail of its path, under the shot's camera.

viz/film/space.py draws a scene of wires and test charges; a scene that holds an action world and no wire is drawn
here, from the same film rows: a `space` shot's clock, its camera lines (`orbit`, `follow`, `look_at`, `ease`, each
target a particle by its name or a point in metres) and the film's captions and stills. The run is made once, to the
program's stop, before the first frame; a shot replays it, each particle placed between the run's logged steps by
straight interpolation at the frame's clock.

What is drawn and what is read. A particle's place and its trail are the run's. The scale is one scene unit for a
thirtieth of the widest extent of all the paths; a sphere's radius is a picture (it grows with the cube root of the
mass, between 0.02 and 0.06 scene units, and never under 0.65 % of its distance from the eye), so bodies are drawn
far larger than they are. The badge reads the run at
the frame's clock: the time, each moving particle's speed, its distance from the heaviest particle, and the theory
it is stepped in with its margin (simulation/handover.py), so a hand-over shows on the frame where it happens.

A world of four axes is drawn as a projection: the place (x, y, z, w) is turned in the x-w plane by an angle that
grows through the film (one turn in PROJECTION_TURN film seconds) and w is dropped; the trails are turned with it,
so a path in the z-w plane opens and closes as the view turns. The angle is a picture; the badge names it.
"""

import math

from viz.film import recorder, render3d
from viz.film.space import FADE, TITLE_SECONDS, _platform  # noqa: F401  (shared constants of the space films)
from viz.film.wire_film import badge, caption, ease, orbit, sci, smooth, title_card

PROJECTION_TURN = 40.0  # film seconds for one turn of the x-w plane in a world of four axes (a picture)
TRAIL_POINTS = 1600  # the most points a trail keeps (the run's steps are thinned evenly)
PALETTE = [(1.0, 0.62, 0.25), (0.35, 0.70, 1.0), (0.55, 1.0, 0.62), (1.0, 0.45, 0.62), (0.80, 0.62, 1.0),
           (1.0, 0.88, 0.40), (0.45, 1.0, 0.95)]
THEORY_COLOUR = {"newtonian": (150, 200, 255), "post_newtonian": (255, 170, 110), "special_relativistic": (255, 120, 200)}
DAY = 86400.0


def _record(scene):
    """The scene's action world: its record in the Lagrangian systems."""
    for record in scene._lagrangian.records.values():
        if getattr(record.system, "world", None) and record.twin_of is None:
            return record
    raise ValueError("the space layout draws a scene of wires and test charges, or a world of the action's rows; "
                     "this scene holds neither")


def _mass(row):
    from simulation.action_world import quantity

    return None if row["mass"] is None else quantity(row["mass"]).value


class BodiesFilm:
    """A program's space film of an action world over its run: frame(time) is the picture at a film time."""

    def __init__(self, scene, film, log=print):
        self.scene, self.film, self.log = scene, film, log
        self.width, self.height = film["size"]
        self.s = self.height / 1080.0
        record = _record(scene)
        if scene.time.value == 0.0:
            scene.run()  # the run, made once: every shot replays it
        log(f"space: the run reaches {scene.time.value:.6g} s in {len(record.history) - 1} steps")
        self.record, self.system = record, record.system
        world = self.system.world
        self.names = [p["name"] for p in world["particles"]]
        self.masses = [_mass(p) for p in world["particles"]]
        self.held = [bool(p["held"]) for p in world["particles"]]
        self.axes = int(world.get("axes", 3) or 3)
        params = self.system.p(False)
        self.times, self.places, self.speeds = [], [], []
        for t, phase, _ in record.history:
            here = self.system.places_of(list(phase.q), t, params)
            self.times.append(t)
            self.places.append([_floats(x, self.axes) for x in here])
        for k in range(len(self.times)):  # speeds by the logged places' differences (a reading of the run's path)
            a, b = max(0, k - 1), min(len(self.times) - 1, k + 1)
            dt = self.times[b] - self.times[a] or 1.0
            self.speeds.append([math.dist(p, q) / dt for p, q in zip(self.places[a], self.places[b])])
        heaviest = max(range(len(self.names)), key=lambda k: self.masses[k] or 0.0)
        self.centre_body = heaviest
        extent = max(max(abs(c) for c in place) for step in self.places for place in step) or 1.0
        self.unit = film.get("scale") or extent / 15.0  # metres per scene unit: the widest path spans 30 units
        top = max(m for m in self.masses if m) or 1.0
        self.radius = [0.02 + 0.04 * ((m or 0.0) / top) ** (1.0 / 3.0) if m else 0.02 for m in self.masses]
        self.theories = {}  # (name) -> [(t, theory, margin)] from the hand-over checks
        for t, name, theory, margin, _ in record.validity:
            self.theories.setdefault(name, []).append((t, theory, margin))
        self.handovers = [(e["t"], e["subsystem"], e["from"], e["to"]) for e in _entries(record.handovers)]
        for t, name, a, b in self.handovers:
            log(f"space: {name} handed from {a} to {b} at t = {t:.6g} s")
        self.stride = max(1, len(self.times) // TRAIL_POINTS)
        scene_rows = {}  # a space shot with no scene rows keeps the scene of the shot before it
        for shot in film["shots"]:
            view = shot.get("view")
            if not view:
                continue
            if view.get("shapes") or view.get("parts"):
                scene_rows = {"shapes": view.get("shapes") or [], "parts": view.get("parts") or []}
            elif scene_rows:
                view.update(scene_rows)
        self.renderer = render3d.Renderer(self.width, self.height)
        self.starts, t = [], 0.0
        for shot in film["shots"]:
            self.starts.append(t)
            t += shot["seconds"]
        self.length = t
        self.last_camera = None
        self.title = film.get("title") or ""
        self.checks = {}
        self.summary()

    def summary(self):
        """The run's numbers a description quotes, logged: each moving particle's start and end, its least distance
        from the heaviest particle, and its closest approach to each other particle with its speed before and after
        (the speeds a quarter of a day either side, or the run's ends)."""
        centre = self.centre_body
        for j, name in enumerate(self.names):
            if self.held[j] or j == centre:
                continue
            rs = [math.dist(step[j], step[centre]) for step in self.places]
            k = min(range(len(rs)), key=rs.__getitem__)
            self.log(f"space: {name} starts {rs[0]:.6g} m from {self.names[centre]} at {self.speeds[0][j]:.6g} m/s; "
                     f"ends {rs[-1]:.6g} m at {self.speeds[-1][j]:.6g} m/s; least {rs[k]:.6g} m at t = "
                     f"{self.times[k]:.6g} s, {self.speeds[k][j]:.6g} m/s")  # fmt: skip
            for i, other in enumerate(self.names):
                if i in (j, centre):
                    continue
                ds = [math.dist(step[j], step[i]) for step in self.places]
                m = min(range(len(ds)), key=ds.__getitem__)
                if m in (0, len(ds) - 1):
                    continue
                before, _ = self.index(self.times[m] - 21600.0)
                after, _ = self.index(self.times[m] + 21600.0)
                self.log(f"space: {name} passes {other} at t = {self.times[m]:.6g} s, {ds[m]:.4g} m; speed "
                         f"{self.speeds[before][j]:.6g} m/s before, {self.speeds[after][j]:.6g} m/s after")  # fmt: skip
        for name, rows in self.theories.items():
            up = [(t, theory, margin) for t, theory, margin in rows if theory != rows[0][1]]
            least = min(rows, key=lambda r: r[2] if r[2] is not None else math.inf)
            self.log(f"space: {name} least margin {least[2]} at t = {least[0]:.6g} s ({least[1]}); "
                     f"{len(up)} steps in a theory other than {rows[0][1]}"
                     + (f", from {up[0][0]:.6g} s to {up[-1][0]:.6g} s" if up else ""))  # fmt: skip

    def quoted(self, text, clock):
        """A caption with each quote `{Name.reading}` replaced by the run's value at the frame's clock."""
        from simulation.language import film as film_module

        k, _ = self.index(clock)
        now = self.at(clock)
        for name, reading in film_module.caption_quotes(text):
            if name not in self.names:
                raise KeyError(f"a caption quotes {name!r}, which the world does not hold")
            j = self.names.index(name)
            if reading == "speed":
                value = f"{self.speeds[k][j] / 1e3:.4g} km/s"
            elif reading == "distance":
                value = sci(math.dist(now[j], now[self.centre_body]), 3, "m")
            elif reading == "closest":
                value = sci(min(math.dist(step[j], step[self.centre_body]) for step in self.places), 3, "m")
            elif reading == "theory":
                theory, margin = self.theory_at(name, clock)
                value = theory.replace("_", "-") + (f" (margin {margin:.3g})" if margin is not None else "")
            else:
                raise ValueError(f"a caption of a world of the action's rows quotes {reading!r}; it reads speed, "
                                 "distance, closest or theory")
            text = text.replace("{" + f"{name}.{reading}" + "}", value)
        return text

    # --- the run at a clock -----------------------------------------------------------------------------------

    def index(self, clock):
        """The logged step at or before `clock` and the share of the way to the next."""
        times = self.times
        lo, hi = 0, len(times) - 1
        if clock <= times[0]:
            return 0, 0.0
        if clock >= times[-1]:
            return hi, 0.0
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if times[mid] <= clock else (lo, mid)
        return lo, (clock - times[lo]) / (times[hi] - times[lo])

    def at(self, clock):
        k, f = self.index(clock)
        here = self.places[k]
        if f == 0.0:
            return [list(p) for p in here]
        there = self.places[k + 1]
        return [[a + f * (b - a) for a, b in zip(p, q)] for p, q in zip(here, there)]

    def projected(self, place, angle):
        """A place in scene units: in four axes turned in the x-w plane by `angle` and w dropped."""
        x = list(place) + [0.0] * (3 - len(place))
        if self.axes == 4:
            c, s = math.cos(angle), math.sin(angle)
            x = [c * place[0] - s * place[3], place[1], place[2]]
        u = self.unit
        return (x[0] / u, x[2] / u, -x[1] / u)  # the run's z is the picture's up

    def angle(self, time):
        return 2.0 * math.pi * time / PROJECTION_TURN if self.axes == 4 else 0.0

    def theory_at(self, name, clock):
        found = self.theories.get(name)
        if not found:
            return getattr(self.system, "theory", "newtonian"), None
        lo, hi = 0, len(found) - 1
        if clock <= found[0][0]:
            return found[0][1], found[0][2]
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if found[mid][0] <= clock else (lo, mid)
        k = hi if found[hi][0] <= clock else lo
        return found[k][1], found[k][2]

    # --- the camera -------------------------------------------------------------------------------------------

    def place(self, target, now, angle):
        if "point" in target:
            return self.projected(target["point"], angle)
        name = target["body"]
        if name not in self.names:
            raise KeyError(f"a view line names {name!r}, which the world does not hold")
        return self.projected(now[self.names.index(name)], angle)

    def camera(self, view, now, u, angle):
        moves = view["camera"] if view else []
        how = (view or {}).get("ease")
        p = u
        if how == "in":
            p = u * u
        elif how == "out":
            p = 1.0 - (1.0 - u) ** 2
        elif how == "in_out":
            p = smooth(u)
        target, eye = None, None
        for move in moves:
            if move["move"] == "orbit":
                centre = self.place(move["around"], now, angle)
                elevation = move["elevation"] or (math.radians(24.0), math.radians(16.0))
                bearing = move["from"] + (move["to"] - move["from"]) * p
                tilt = elevation[0] + (elevation[1] - elevation[0]) * p
                target = centre
                eye = orbit(centre, move["radius"] / self.unit, math.degrees(bearing), math.degrees(tilt))
            elif move["move"] == "follow":
                body = self.place(move["target"], now, angle)
                offset = [x / self.unit for x in move["offset"]] if move["offset"] else (-4.0, 2.5, 6.0)
                offset = (offset[0], offset[2], -offset[1]) if move["offset"] else offset
                eye = tuple(b + o for b, o in zip(body, offset))
                target = body
            elif move["move"] == "look_at":
                target = self.place(move["target"], now, angle)
        if target is None:
            target = self.projected(now[self.centre_body], angle)
            eye = orbit(target, 40.0, -40.0 + 70.0 * p, 28.0)
        if eye is None:
            eye = tuple(t + o for t, o in zip(target, (0.0, 12.0, 34.0)))
        camera = render3d.Camera(eye, target, fov=44.0)
        if how in ("in", "in_out") and self.last_camera is not None and u < 0.4:
            b = smooth(u / 0.4)
            last = self.last_camera
            camera = render3d.Camera(ease(last.eye, camera.eye, b), ease(last.target, camera.target, b), fov=44.0)
        return camera

    # --- one frame --------------------------------------------------------------------------------------------

    def ribbons(self, clock, angle, now, camera):
        k, _ = self.index(clock)
        found = []
        width = 0.006 * camera.distance()
        for j, name in enumerate(self.names):
            colour = PALETTE[j % len(PALETTE)]
            steps = list(range(0, k + 1, self.stride))
            if not steps:
                continue
            points = [self.projected(self.places[i][j], angle) for i in steps] + [self.projected(now[j], angle)]
            n = len(points)
            strength = 0.55 if self.held[j] else 1.0
            found.append([(pt, width * (0.35 + 0.65 * i / n), (*colour, strength * (0.15 + 0.85 * (i / n) ** 1.5)))
                          for i, pt in enumerate(points)])
        return found

    def spheres(self, now, angle, camera):
        found = []
        for j, place in enumerate(now):
            x, y, z = self.projected(place, angle)
            seen = math.dist((x, y, z), camera.eye)
            size = max(self.radius[j], (0.011 if j == self.centre_body else 0.0065) * seen)  # kept visible far off
            r, g, b = PALETTE[j % len(PALETTE)]
            glow = 4.0 if j == self.centre_body else (2.2 if not self.held[j] and (self.masses[j] or 0) < 1e6 else 0.9)
            if j == self.centre_body:
                r, g, b = 1.0, 0.92, 0.78
            found.append((x, y, z, size, r, g, b, glow))
        return found

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    def frame(self, time):
        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        view = shot.get("view")
        t0, t1 = shot["clock"]
        clock = t0 + (t1 - t0) * u
        angle = self.angle(time)
        now = self.at(clock)
        camera = self.camera(view, now, u, angle)
        if view and view.get("seen"):  # what an observer sees beside what is (viz/film/seen.py)
            return self.seen_frame(time, clock, view, camera)
        self.renderer.draw(camera, self.spheres(now, angle, camera), self.ribbons(clock, angle, now, camera),
                           ground=(-14.0, 2.0, (0.05, 0.08, 0.20), camera.target))  # fmt: skip
        self.last_camera = camera
        image = self.renderer.finish(focus=camera.distance(), range_=max(20.0, 0.8 * camera.distance()), bokeh=0.25)
        captions = list(self.film.get("captions", []))
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        alpha = min(smooth(age / 0.35), smooth((end - time) / 0.35))
        text = self.quoted(text, clock) if text else text
        return self.paint(image, time, clock, now, angle, text, alpha)

    def seen_frame(self, time, clock, view, camera):
        from viz.film import seen

        seen._prepare(self)
        image = seen.frame(self, time, clock, view, camera, None, 0.0)
        captions = list(self.film.get("captions", []))
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        alpha = min(smooth(age / 0.35), smooth((end - time) / 0.35))
        text = self.quoted(text, clock) if text else text
        return self.paint(image, time, clock, None, 0.0, text, alpha, badge_too=False)

    def badge_lines(self, clock, now, angle):
        lines = [f"t = {clock / DAY:7.3f} days" if self.times[-1] > 5 * DAY else f"t = {clock:9.1f} s"]
        k, _ = self.index(clock)
        centre = now[self.centre_body]
        for j, name in enumerate(self.names):
            if self.held[j] or j == self.centre_body:
                continue
            r = math.dist(now[j], centre)
            theory, margin = self.theory_at(name, clock)
            lines.append(f"{name}: {self.speeds[k][j] / 1e3:7.2f} km/s, {sci(r, 3, 'm')} from {self.names[self.centre_body]}")
            if self.theories:
                lines.append(f"  {theory.replace('_', '-')}" + (f", margin {margin:.3g}" if margin is not None else ""))
        if self.axes == 4:
            lines.append(f"view: x-w plane turned {math.degrees(angle) % 360.0:5.1f}°, w dropped")
        return lines

    def paint(self, image, time, clock, now, angle, text, alpha, badge_too=True):
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QColor, QPainter

        w, h, s = self.width, self.height, self.s
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        moving = [j for j in range(len(self.names)) if not self.held[j] and j != self.centre_body]
        theory = self.theory_at(self.names[moving[0]], clock)[0] if moving and self.theories else "newtonian"
        colour = tuple(c / 255.0 for c in THEORY_COLOUR.get(theory, (150, 200, 255)))
        heading = {"post_newtonian": "POST-NEWTONIAN STEP", "special_relativistic": "SPECIAL RELATIVITY"}.get(theory, "THE RUN")
        if self.axes == 4:
            heading = "FOUR AXES, PROJECTED"
        if badge_too:
            badge(painter, 44 * s, 40 * s, s, heading, colour, self.badge_lines(clock, now, angle))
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


def _floats(place, axes):
    parts = place.components if hasattr(place, "components") else (place,)
    found = [float(getattr(x, "value", x)) for x in parts]
    return found + [0.0] * (axes - len(found))


def _entries(handovers):
    for item in handovers:
        if isinstance(item, dict) and "entries" in item:
            yield from item["entries"]
        elif isinstance(item, dict) and "subsystem" in item:
            yield item
