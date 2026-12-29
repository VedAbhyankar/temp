"""The space layout's back end for a scene of bonded particles (Tier 9's springs, dashpots and contact springs): it
executes the `space` shots of a program's film in 3D with render3d.py, one world or two side by side.

The run is made once, to the end of the film's last shot, before the first frame, and kept in run.json beside the
film (a later render of the same program reads it back). Each step's places are kept; every SAMPLE steps the
readings of simulation/observables/lattice_readings.py (run_record): each block's momentum and spin, the energy ledger with its range, each
bond's strain and each touching contact's push and friction power.

The plane of the scene is drawn as the ground of a 3D picture: x across, y away from the eye. Each particle is a lit
sphere of radius half its contacts' reach, so two spheres touch when their contact starts to push and overlap by the
contact's compression; each bond a coil from particle to particle, its colour the bond's strain (cyan compressed,
white at rest, magenta stretched); each block's edge a glowing outline and its cells a faint glass. A touching
contact glows at its middle with a size that grows with its push; a particle whose contacts rub glows hot with the
power its friction turns to heat, the glow fading over FADE_HEAT of the scene's clock. The camera: a shot's `orbit`
(around a point or a body, from one bearing to another) and `follow` (a body, at an offset), whose target eases to
the middle of the touching contacts while any touch. A film of two worlds draws each in its half of the frame at one
clock, each with its own readings.

The numbers on screen are the run's readings; the glow, the bloom, the coils, the glass, the grid and the heat's
glow are pictures.
"""

import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen

from simulation.observables import lattice_readings as readings
from viz.film import recorder, render3d
from viz.film.wire_film import _font, caption, orbit, smooth, title_card

TITLE_SECONDS = 3.2
FADE = 0.8
UNIT = 10.0  # scene units per metre
HEAT_GLOW = 4.0  # W of friction power at a particle that make most of a full glow (a picture)
FADE_HEAT = 0.06  # s of the scene's clock over which a particle's heat glow fades (a picture)
BLOCK_COLOURS = [(0.12, 0.38, 0.95), (0.95, 0.42, 0.08), (0.25, 0.80, 0.30), (0.80, 0.25, 0.70)]
HOT = (1.0, 0.62, 0.25)
SPARK = (1.0, 0.86, 0.55)
COMPRESSED, REST, STRETCHED = (0.10, 0.95, 1.0), (0.30, 0.34, 0.42), (1.0, 0.18, 0.62)


# --- the film -----------------------------------------------------------------------------------------------------

class World:
    """One world's run as the film reads it: places at any clock, the sample in force, the heat glow."""

    def __init__(self, label, record):
        self.label, self.r = label, record
        self.times, self.places, self.samples = record["times"], record["places"], record["samples"]
        self.sample_times = [s["t"] for s in self.samples]
        self.start = self.samples[0]["ledger"]["total"]
        self.heat_glow = self._heat_glow()
        self.first_touch = next((s["t"] for s in self.samples if s["contacts"]), math.inf)

    def _at(self, times, t):
        lo, hi = 0, len(times) - 1
        if t <= times[0]:
            return 0, 0.0
        if t >= times[-1]:
            return hi, 0.0
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if times[mid] <= t:
                lo = mid
            else:
                hi = mid
        return lo, (t - times[lo]) / (times[lo + 1] - times[lo])

    def place(self, k, t):
        i, u = self._at(self.times, t)
        a = self.places[i][k]
        b = self.places[min(i + 1, len(self.places) - 1)][k]
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

    def sample(self, t):
        return self.samples[self._at(self.sample_times, t)[0]]

    def _heat_glow(self):
        """Each sample's glow per particle: the friction power at its contacts, in W, averaged back over FADE_HEAT
        (a picture)."""
        glow, found, last = [0.0] * len(self.r["names"]), [], self.samples[0]["t"]
        for s in self.samples:
            fade = math.exp(-(s["t"] - last) / FADE_HEAT)
            last = s["t"]
            now = [0.0] * len(glow)
            for a, b, _, power in s["contacts"]:
                now[a] += max(power, 0.0) * 0.5
                now[b] += max(power, 0.0) * 0.5
            glow = [g * fade + p * (1.0 - fade) for g, p in zip(glow, now)]
            found.append(list(glow))
        return found

    def glow(self, t):
        return self.heat_glow[self._at(self.sample_times, t)[0]]

    def touch_centre(self, t):
        touching = self.sample(t)["contacts"]
        if not touching:
            return None
        xs = [self.place(a, t) for a, _, _, _ in touching] + [self.place(b, t) for _, b, _, _ in touching]
        return (sum(p[0] for p in xs) / len(xs), sum(p[1] for p in xs) / len(xs))


def to_scene(p, height=0.0):
    """A place in the plane (m) as scene units: x across, y away from the eye, the plane's normal up."""
    return (p[0] * UNIT, height, -p[1] * UNIT)


def _mix(a, b, s):
    return tuple(x + (y - x) * s for x, y in zip(a, b))


def strain_colour(strain):
    """Cyan compressed, white at rest, magenta stretched, full at a strain of 12 % (a picture)."""
    s = max(-1.0, min(1.0, strain / 0.12))
    return _mix(REST, COMPRESSED, -s) if s < 0 else _mix(REST, STRETCHED, s)


class LatticeFilm:
    """A program's space film of one world or two side by side: frame(time) is the picture at a film time."""

    def __init__(self, worlds, film, log=print):
        self.worlds, self.film, self.log = worlds, film, log
        self.width, self.height = film["size"]
        self.s = self.height / 1080.0
        self.renderer = render3d.Renderer(self.width, self.height)
        self.starts, t = [], 0.0
        for shot in film["shots"]:
            self.starts.append(t)
            t += shot["seconds"]
        self.length = t
        self.title = film.get("title") or ""
        self.targets = [None] * len(worlds)
        self.reach = [None] * len(worlds)  # each eye's distance in an orbit, eased (a picture)
        self.zoom = 1.0 if len(worlds) == 1 and self.width > 1.4 * self.height else 1.55  # narrow: stand back

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    # --- the camera -----------------------------------------------------------------------------------------

    def _target(self, world, target, t):
        if "point" in target:
            p = target["point"]
            return to_scene((p[0], p[1]))
        name = target["body"]
        if name in world.r["names"]:
            return to_scene(world.place(world.r["names"].index(name), t))
        for block_name, members in world.r["blocks"]:
            if block_name == name:
                ps = [world.place(k, t) for k in members]
                return to_scene((sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)))
        raise KeyError(f"a view line names {name!r}, which the scene does not hold")

    def camera(self, n, world, view, u, t):
        how = (view or {}).get("ease")
        p = smooth(u) if how == "in_out" else (u * u if how == "in" else (1.0 - (1.0 - u) ** 2 if how == "out" else u))
        eye = target = None
        for move in (view or {}).get("camera", []):
            if move["move"] == "orbit":
                target = self._target(world, move["around"], t)
                e = move["elevation"] or (math.radians(38.0), math.radians(30.0))
                bearing = move["from"] + (move["to"] - move["from"]) * p
                tilt = e[0] + (e[1] - e[0]) * p
                eye = ("orbit", move["radius"] * UNIT * self.zoom, math.degrees(bearing), math.degrees(tilt))
            elif move["move"] == "follow":
                target = self._target(world, move["target"], t)
                off = move["offset"] or (0.1, -0.55, 0.45)  # m: across, toward the eye, up
                eye = ("offset", (off[0] * UNIT * self.zoom, off[2] * UNIT * self.zoom, -off[1] * UNIT * self.zoom))
        if target is None:
            target, eye = (0.0, 0.0, 0.0), ("orbit", 12.0, -20.0 + 30.0 * p, 34.0)
        touch = world.touch_centre(t)
        if touch is not None:  # the target eases to the middle of the touching contacts (a picture)
            target = _mix(target, to_scene(touch), 0.6)
        elif t >= world.first_touch:  # after the touch, halfway to the middle of all the particles (a picture)
            ps = [world.place(k, t) for k in range(len(world.r["names"]))]
            target = _mix(target, to_scene((sum(q[0] for q in ps) / len(ps), sum(q[1] for q in ps) / len(ps))), 0.5)
        last = self.targets[n]
        if last is not None:  # a camera that glides: the target follows with a lag
            target = _mix(last, target, 0.12)
        self.targets[n] = target
        if eye[0] == "orbit":  # after the first touch the eye stands back as far as it must to keep every particle
            half = math.atan(math.tan(math.radians(19.0)) * min(1.0, self.width / self.height))
            far = max(math.dist(target, to_scene(world.place(k, t))) for k in range(len(world.r["names"])))
            need = eye[1] if t < world.first_touch else max(eye[1], (far + 1.2) / math.tan(half))
            last = self.reach[n]
            self.reach[n] = need if last is None else last + (need - last) * 0.06
            place = orbit(target, self.reach[n], eye[2], eye[3])
        else:
            place = tuple(a + b for a, b in zip(target, eye[1]))
        return render3d.Camera(place, target, fov=38.0)

    # --- the picture ----------------------------------------------------------------------------------------

    def spheres(self, world, t):
        sample, glow = world.sample(t), world.glow(t)
        colour = {}
        for b, (_, members) in enumerate(world.r["blocks"]):
            for k in members:
                colour[k] = BLOCK_COLOURS[b % len(BLOCK_COLOURS)]
        found = []
        for k in range(len(world.r["names"])):
            heat = 1.0 - math.exp(-glow[k] / HEAT_GLOW)  # the friction power to a full glow (a picture)
            c = _mix(colour.get(k, REST), HOT, heat)
            x, y, z = to_scene(world.place(k, t), world.r["radius"][k] * UNIT)
            found.append((x, y, z, world.r["radius"][k] * UNIT, *c, 0.0))  # its colour: the friction power (a picture)
        for a, b, push, _ in sample["contacts"]:
            pa, pb = world.place(a, t), world.place(b, t)
            middle = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
            size = 0.004 + 0.008 * min(1.0, math.sqrt(push / 400.0))
            x, y, z = to_scene(middle, world.r["radius"][a] * UNIT)
            found.append((x, y, z, size * UNIT, *SPARK, 0.0))  # a touching contact, its size the push (a picture)
        return found

    def ribbons(self, world, t):
        sample = world.sample(t)
        found = []
        for (a, b), strain in zip(world.r["bonds"], sample["strains"]):
            found.append(self._coil(world.place(a, t), world.place(b, t), world.r["radius"][a], strain))
        for b, (_, members) in enumerate(world.r["blocks"]):
            found += self._glass(world, members, t, BLOCK_COLOURS[b % len(BLOCK_COLOURS)])
        return found

    def _coil(self, a, b, radius, strain):
        """A bond as a coil of 7 turns about the line from a to b, at the particles' middle height."""
        colour = strain_colour(strain)
        vivid = min(1.0, abs(strain) / 0.06)
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1e-9
        nx, ny = -dy / length, dx / length
        r = 0.22 * radius
        points = []
        count = 7 * 10
        for j in range(count + 1):
            s = j / count
            phase = 2.0 * math.pi * 7 * s
            side, up = r * math.cos(phase), r * math.sin(phase)
            fade = min(1.0, 6.0 * s, 6.0 * (1.0 - s))
            p = (a[0] + dx * s + nx * side * fade, a[1] + dy * s + ny * side * fade)
            points.append((to_scene(p, (radius + up * fade) * UNIT), 0.0035 * UNIT, (*colour, 0.9 * (0.35 + 0.65 * vivid))))
        return points

    def _glass(self, world, members, t, colour):
        """A block's outline and its cells' glass: the members taken as a square lattice in their given order."""
        side = round(math.sqrt(len(members)))
        if side * side != len(members) or side < 2:
            return []
        grid = [[world.place(members[i * side + j], t) for j in range(side)] for i in range(side)]
        height = world.r["radius"][members[0]] * UNIT * 0.05
        ring = [grid[0][j] for j in range(side)] + [grid[i][side - 1] for i in range(1, side)]
        ring += [grid[side - 1][j] for j in range(side - 2, -1, -1)] + [grid[i][0] for i in range(side - 2, -1, -1)]
        found = [[(to_scene(p, height), 0.006 * UNIT, (*colour, 0.55)) for p in ring + ring[:1]]]
        rows = 0  # no glass in the cells: the outline alone
        for i in range(side - 1):
            for j in range(side - 1):
                a, b, c, d = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
                for k in range(rows):
                    s = (k + 0.5) / rows
                    p0, p1 = _mix(a, d, s), _mix(b, c, s)
                    found.append([(to_scene(p0, height), 0.012 * UNIT, (*colour, 0.035)),
                                  (to_scene(p1, height), 0.012 * UNIT, (*colour, 0.035))])  # fmt: skip
        return found

    def frame(self, time):
        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        t0, t1 = shot["clock"]
        clock = t0 + (t1 - t0) * u
        view = shot.get("view")
        n = len(self.worlds)
        w = self.width // n
        for j, world in enumerate(self.worlds):
            camera = self.camera(j, world, view, u, clock)
            viewport = (j * w, 0, w, self.height)
            focus = camera.target
            self.renderer.draw(camera, self.spheres(world, clock), self.ribbons(world, clock),
                               ground=None, viewport=viewport)  # fmt: skip
            distance = camera.distance()
        image = self.renderer.finish(exposure=render3d.FILM_EXPOSURE)
        return self.paint(image, time, clock)

    # --- the overlays ---------------------------------------------------------------------------------------

    def paint(self, image, time, clock):
        w, h, s = self.width, self.height, self.s
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        n = len(self.worlds)
        after = smooth((time - TITLE_SECONDS + 0.6) / 0.8)
        for j, world in enumerate(self.worlds):
            self.readings(painter, world, clock, j * w / n + 36 * s, 34 * s, after)
        if n == 2:
            painter.setPen(QPen(QColor(255, 255, 255, 60), 2 * s))
            painter.drawLine(QPointF(w / 2, 0), QPointF(w / 2, h))
        if time < TITLE_SECONDS and self.title:
            head, _, tail = self.title.partition(":")
            title_card(painter, w, h, head.strip(), tail.strip(),
                       smooth(time / 0.6) * (1.0 - smooth((time - TITLE_SECONDS + 0.8) / 0.8)))  # fmt: skip
        captions = list(self.film.get("captions", []))
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        alpha = min(smooth(age / 0.35), smooth((end - time) / 0.35))
        caption(painter, w, h, text, alpha)
        veil = min(smooth(time / FADE), smooth((self.length - time) / FADE))
        if veil < 1.0:
            painter.fillRect(QRectF(0, 0, w, h), QColor(0, 0, 0, round(255 * (1.0 - veil))))
        painter.end()
        return image

    def readings(self, painter, world, clock, x, y, alpha):
        """The world's name and clock, each block's momentum and spin, and the energy ledger with a bar."""
        if alpha <= 0.0:
            return
        s = self.s
        sample = world.sample(clock)
        led = sample["ledger"]
        rows = [(f"t = {clock:.3f} s", (225, 230, 240))]
        for b, block in enumerate(sample["blocks"]):
            c = tuple(round(255 * v) for v in BLOCK_COLOURS[b % len(BLOCK_COLOURS)])
            px, py = block["momentum"]
            rows.append((f"{block['name']}  p = ({px:+.2f}, {py:+.2f}) kg m/s   spin {block['spin']:+.2f} rad/s", c))
        drift = led["total"] - world.start
        rows.append((f"kinetic {led['kinetic']:.3f}  stored {led['stored']:.3f}  heat {led['heat']:.3f} J",
                     (200, 206, 220)))  # fmt: skip
        rows.append((f"sum {led['total']:.5f} J   drift {drift:+.1e} J", (200, 206, 220)))
        width = 560 * s
        painter.save()
        painter.setOpacity(alpha)
        shade = QLinearGradient(x - 20 * s, 0.0, x + width + 40 * s, 0.0)
        shade.setColorAt(0.0, QColor(6, 8, 20, 170))
        shade.setColorAt(1.0, QColor(6, 8, 20, 0))
        painter.fillRect(QRectF(x - 20 * s, y - 10 * s, width + 60 * s, (78 + 30 * len(rows) + 24) * s), shade)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255))
        painter.drawRect(QRectF(x, y + 4 * s, 5 * s, 30 * s))
        painter.setFont(_font(27 * s, QFont.Weight.DemiBold))
        painter.setPen(QColor(244, 246, 250))
        painter.drawText(QPointF(x + 18 * s, y + 30 * s), world.label)
        painter.setFont(_font(18 * s, mono=True))
        for k, (text, colour) in enumerate(rows):
            painter.setPen(QColor(*colour))
            painter.drawText(QPointF(x + 18 * s, y + 66 * s + k * 28 * s), text)
        top = y + 66 * s + len(rows) * 28 * s - 8 * s
        total = max(world.start, led["total"], 1e-12)
        left = x + 18 * s
        for value, colour in ((led["kinetic"], (110, 180, 255)), (led["stored"], (120, 235, 200)),
                              (led["heat"], (255, 150, 70))):  # fmt: skip
            span = (width - 40 * s) * value / total
            painter.fillRect(QRectF(left, top, span, 10 * s), QColor(*colour))
            left += span
        painter.restore()


def is_lattice_film(form):
    """Whether a program's space film is of bonded particles (this back end): springs and contact springs, and no
    charge, wire or action system."""
    methods = {call.method for call in form.calls}
    return {"add_spring", "add_contact_spring"} <= methods and not methods & {
        "set_charge", "add_charged_wire", "add_test_charge", "add_action_system"}


def label_of(scene):
    """The name a world's panel carries: its metric."""
    return {"euclidean": "EUCLID'S WORLD", "manhattan": "TAXICAB WORLD  |dx| + |dy|",
            "chebyshev": "CHEBYSHEV WORLD  max(|dx|, |dy|)"}.get(scene.metric.name, scene.metric.name.upper())


def end_clock(film):
    return max(shot["clock"][1] for shot in film["shots"])


def render(worlds, film, out, log=print):
    """Render the film of `worlds` ([World]) into `out`: film.mp4 and stills/. Returns the recorder's summary."""
    from viz.film.space import _platform

    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    space = LatticeFilm(worlds, film, log=log)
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
                stills.append((marks[k], str(path), None))
            if k % 150 == 0:
                log(f"frame {k} of {count}, film time {k / fps:.2f} s")
    finally:
        pipe.stdin.close()
        error = pipe.stderr.read().decode(errors="replace")
        code = pipe.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {error}")
    log(f"film: {count} frames at {fps} fps, {count / fps:g} s")
    return {"frames": count, "steps": 0, "stills": stills, "seconds": count / fps}


def record(make_scene, film, out, log=print):
    """Render a program's space film of one world into `out`, its run kept in out/run.json."""
    from viz.film.space import _platform

    _platform()
    recorder.application()
    scene = make_scene()
    end = end_clock(film)
    kept = readings.run_record(scene, end, Path(out) / "run.json", log=log)
    if scene.time.value < end - 0.5 * scene.step_size.value:  # read back: the scene stands at its start
        log(f"lattice: the run was read back; the scene's clock stays at {scene.time.value} s")
    result = render([World(label_of(scene), kept)], film, out, log=log)
    result.update({"clock": kept["times"][-1], "scene": scene, "checks": {}})
    return result
