"""The space layout's back end for a scene of wave planes on a table (Tier 14a, A14a.17 to A14a.21): each shot is one
run of the program in a world of the shot's own hbar (its `hbar` view line, A14a.20), drawn in 3D with render3d.py.

Each run is made once, before the film, and kept in run_<k>.json beside it (simulation/observables/plane_readings.py). The grid
steps the wave at every shot's hbar (the general path; a program opts in to Newton's limit only by naming a share,
A14a.21): its |psi|^2 is drawn as a height field over the table, a mesh of lines across and along the table whose
height and colour follow the density (the peak of the start's packet one height), and its <r> as a small bright mark
with its path. A ball handed to Newton (an opted-in share) is drawn as a lit sphere of a pool ball's size, with its
path. The walls are drawn as the outlines of their blocks, their colour by their height against the ball's kinetic
energy (amber: taller than it many times over; cyan: a thin cushion that a wave may tunnel). Each run's panel gives
hbar, the wavelength, the classical limit's parameter, the grid, the norm and <H>'s drift, and the share each ball has
put past the cushion, with the plane-wave formula of the cushion it aims at beside it as the check (a labelled
estimate: the packet holds a spread of momenta and of sideways places).

Between two kept samples the density and the places are blended linearly (a picture). The mesh's spacing, the colours
and the widths are pictures; no felt, bloom, grid or stars are drawn; the numbers are the runs'.
"""

import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter

from simulation.observables import plane_readings as readings
from viz.film import recorder, render3d
from viz.film.wire_film import _font, caption, orbit, smooth, title_card

TITLE_SECONDS = 3.6
FADE = 0.8
UNIT = 10.0  # scene units per metre
PEAK_HEIGHT = 0.16  # m: the start packet's peak drawn this high (a picture's scale)
BALL_RADIUS = 0.0286  # m, a pool ball's (World Pool-Billiard Association, 57.15 mm across)
BALL_COLOURS = [(1.0, 0.78, 0.30), (0.35, 0.85, 1.0)]
FELT = (0.02, 0.11, 0.06)
HARD, THIN = (1.0, 0.55, 0.18), (0.30, 0.95, 1.0)


COMPUTED = [  # what each element of the frame is computed from, and what is a picture (the film's README)
    ("|psi|^2 mesh", "the run: Schrodinger's equation on the grid at the shot's hbar (simulation/observables/plane_readings.py); height "
     "and colour by the density, scaled to the start's peak (a fifth of it at least)"),
    ("<r> marks and paths", "the run's expectation values; a Newtonian ball's place from its run"),
    ("Walls", "the run's potential blocks; amber or cyan by height against the ball's energy (a picture keyed to the run)"),
    ("Panel numbers", "the runs' hbar, wavelength, classical-limit parameter, norm and <H> drift, share past the cushion; "
     "the check beside it: the plane-wave transmission of the cushion at <p> (plane.barrier_transmission)"),
    ("Blending between kept samples", "picture: linear"),
    ("Tone", "one exposure and Reinhard's curve; no bloom, depth of field, felt, grid, stars or grain"),
]


def to_scene(x, y, up=0.0):
    """A table place (m) to the picture: x across, y away from the eye, up the height."""
    return (x * UNIT, up * UNIT, -y * UNIT)


def _mix(a, b, s):
    return tuple(p + (q - p) * s for p, q in zip(a, b))


class Run:
    """One run's kept samples, read at any clock by linear blending (a picture between samples)."""

    def __init__(self, record, view):
        self.r, self.view = record, view
        self.planes = record["planes"]
        self.end = record["end"]

    def at(self, name, t):
        s = self.planes[name]["samples"]
        u = min(max(t / self.end, 0.0), 1.0) * (len(s) - 1)
        k = min(int(u), len(s) - 2)
        return s[k], s[k + 1], u - k

    def place(self, name, t):
        a, b, f = self.at(name, t)
        return _mix(a["place"], b["place"], f)

    def path(self, name, t):
        s = self.planes[name]["samples"]
        last = min(max(t / self.end, 0.0), 1.0) * (len(s) - 1)
        return [x["place"] for x in s[:int(last) + 1]] + [self.place(name, t)]


class TableFilm:
    """The film: frame(time) is the picture at a film time."""

    def __init__(self, runs, film, log=print):
        self.runs, self.film, self.log = runs, film, log
        self.width, self.height = film["size"]
        self.s = self.height / 1080.0
        self.renderer = render3d.Renderer(self.width, self.height)
        self.starts, t = [], 0.0
        for shot in film["shots"]:
            self.starts.append(t)
            t += shot["seconds"]
        self.length = t
        self.title = film.get("title") or ""
        first = next(iter(runs[0].planes.values()))["head"]
        x0, y0, x1, y1 = first["frame"]
        self.frame_box = (x0, y0, x1, y1)
        self.centre = to_scene(0.5 * (x0 + x1), 0.5 * (y0 + y1))
        self.target = None

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    def camera(self, view, u):
        how = (view or {}).get("ease")
        p = smooth(u) if how == "in_out" else (u * u if how == "in" else (1.0 - (1.0 - u) ** 2 if how == "out" else u))
        target, eye = self.centre, ("orbit", 1.25 * UNIT, -10.0 + 20.0 * p, 48.0)
        for move in (view or {}).get("camera", []):
            if move["move"] == "orbit":
                a = move["around"]
                target = to_scene(*a["point"][:2]) if "point" in a else self.centre
                e = move["elevation"] or (math.radians(50.0), math.radians(40.0))
                eye = ("orbit", move["radius"] * UNIT, math.degrees(move["from"] + (move["to"] - move["from"]) * p),
                       math.degrees(e[0] + (e[1] - e[0]) * p))
        if self.target is not None:
            target = _mix(self.target, target, 0.1)
        self.target = target
        return render3d.Camera(orbit(target, eye[1], eye[2], eye[3]), target, fov=38.0)

    # --- the picture ----------------------------------------------------------------------------------------

    def table(self):
        """The table's edge, the run's frame, as one thin line."""
        x0, y0, x1, y1 = self.frame_box
        rail = (0.55, 0.42, 0.30, 0.7)
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        return [[(to_scene(x, y, 0.0), 0.025, rail) for x, y in corners]]

    def walls(self, head):
        """Each wall of the run's potential as the outline of its block, the height drawn by its kind (amber: many times
        the ball's energy; cyan: a thin cushion a wave may tunnel)."""
        found = []
        energy = next(iter(self.current.planes.values()))["samples"][0]["energy"]  # the ball's <H> at the start
        for x_low, y_low, x_high, y_high, height in head["walls"]:
            colour = HARD if height > 4.0 * energy else THIN
            top = 0.05 if height > 4.0 * energy else 0.03
            for up in (0.0, top):
                ring = [(x_low, y_low), (x_high, y_low), (x_high, y_high), (x_low, y_high), (x_low, y_low)]
                found.append([(to_scene(x, y, up), 0.018, (*colour, 0.6)) for x, y in ring])
            for x, y in ((x_low, y_low), (x_high, y_low), (x_low, y_high), (x_high, y_high)):
                found.append([(to_scene(x, y, 0.0), 0.018, (*colour, 0.6)), (to_scene(x, y, top), 0.018, (*colour, 0.6))])
        return found

    def field(self, run, name, t, colour):
        """|psi|^2 as a glowing mesh: lines along x and along y over the coarse density, height and glow by value."""
        head = run.planes[name]["head"]
        a, b, f = run.at(name, t)
        if a.get("density") is None:
            return []
        da, db = a["density"], b["density"]
        start = max(max(row) for row in run.planes[name]["samples"][0]["density"])
        h = head["spacing"] * a["stride"]
        x0, y0 = head["frame"][0] + head["spacing"], head["frame"][1] + head["spacing"]
        ny, nx = len(da), len(da[0])
        v = [[da[j][i] + (db[j][i] - da[j][i]) * f for i in range(nx)] for j in range(ny)]
        now = max(max(row) for row in v)
        scale = max(now, 0.2 * start)  # a spread wave is drawn up to a fifth of the start's peak scale (a picture)
        z = [[max(c, 0.0) / scale for c in row] for row in v]

        def point(i, j):
            q = z[j][i]
            c = _mix(colour, (1.0, 1.0, 1.0), min(1.0, q * q))
            return (to_scene(x0 + i * h, y0 + j * h, PEAK_HEIGHT * q + 0.002), 0.008, (*c, 0.9 * q ** 1.5))

        found = []
        step = 1
        for j in range(0, ny, step):
            line = [point(i, j) for i in range(nx)]
            found.extend(_lit(line))
        for i in range(0, nx, step):
            line = [point(i, j) for j in range(ny)]
            found.extend(_lit(line))
        return found

    def frame(self, time):
        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        run = self.runs[k]
        self.current = run
        t0, t1 = shot["clock"]
        clock = t0 + (t1 - t0) * u
        camera = self.camera(shot.get("view"), u)
        head = next(iter(run.planes.values()))["head"]
        ribbons = self.table() + self.walls(head)
        spheres = []
        for n, name in enumerate(run.planes):
            colour = BALL_COLOURS[n % len(BALL_COLOURS)]
            kept = run.planes[name]
            path = run.path(name, clock)
            if kept["head"]["theory"] == "newtonian":
                x, y = run.place(name, clock)
                spheres.append((*to_scene(x, y, BALL_RADIUS), BALL_RADIUS * UNIT, *colour, 0.25))
                ribbons.append([(to_scene(px, py, 0.004), 0.02, (*colour, 0.7)) for px, py in path])
            else:
                ribbons.extend(self.field(run, name, clock, colour))
                x, y = run.place(name, clock)
                spheres.append((*to_scene(x, y, 0.006), 0.06, 1.0, 1.0, 1.0, 3.0))
                ribbons.append([(to_scene(px, py, 0.003), 0.012, (1.0, 1.0, 1.0, 0.55)) for px, py in path])
        self.renderer.draw(camera, spheres, ribbons, ground=None)  # no floor or grid beyond the table's own felt
        image = self.renderer.finish(exposure=render3d.FILM_EXPOSURE)  # one stated tone curve: no bloom, blur or grain
        return self.paint(image, time, run, clock, k)

    # --- the overlays ---------------------------------------------------------------------------------------

    def paint(self, image, time, run, clock, k):
        w, h, s = self.width, self.height, self.s
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        after = smooth((time - TITLE_SECONDS + 0.6) / 0.8)
        self.panel(painter, run, clock, k, 36 * s, 34 * s, after)
        if time < TITLE_SECONDS and self.title:
            head, _, tail = self.title.partition(":")
            title_card(painter, w, h, head.strip(), tail.strip(),
                       smooth(time / 0.6) * (1.0 - smooth((time - TITLE_SECONDS + 0.8) / 0.8)))  # fmt: skip
        captions = list(self.film.get("captions", []))
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        caption(painter, w, h, text, min(smooth(age / 0.35), smooth((end - time) / 0.35)))
        veil = min(smooth(time / FADE), smooth((self.length - time) / FADE))
        if veil < 1.0:
            painter.fillRect(QRectF(0, 0, w, h), QColor(0, 0, 0, round(255 * (1.0 - veil))))
        painter.end()
        return image

    def panel(self, painter, run, clock, k, x, y, alpha):
        if alpha <= 0.0:
            return
        s = self.s
        first = next(iter(run.planes.values()))["head"]
        edge = first["handover"]
        quantum = first["theory"] != "newtonian"
        rows = [(f"run {k + 1} of {len(self.runs)}    t = {clock:.3f} s", (225, 230, 240)),
                (f"hbar = {run.r['hbar']:.4g} J s    lambda = h / p = {_length(first['wavelength'])}", (255, 236, 190)),
                ((f"classical-limit parameter hbar t / (m L^2) = {edge['parameter']:.3g} (the grid computes every run)"
                  if edge["share"] is None else f"tree: hbar t / (m L^2) = {edge['parameter']:.3g}  "
                  f"{'>=' if quantum else '<'}  share {edge['share']:.2g} (opted in)"), (200, 214, 240)),
                (("Schrodinger on the grid: h = " + _length(first["spacing"]) + f", {first['points'][0]} x "
                  f"{first['points'][1]} points, dt = {first['tick'] * 1e3:.2f} ms") if quantum else
                 "Newton: handed over at t = 0 by r = <r>, p = <p> (Ehrenfest); model error " +
                 f"{edge['parameter']:.1g}", (160, 235, 200) if quantum else (255, 200, 150))]
        for n, (name, kept) in enumerate(run.planes.items()):
            a, b, f = run.at(name, clock)
            c = tuple(round(255 * v) for v in BALL_COLOURS[n % len(BALL_COLOURS)])
            if quantum:
                past = a["past"] + (b["past"] - a["past"]) * f
                check = kept["head"].get("check")
                rows.append((f"{name}: past the cushion {100 * past:5.1f} %   norm {a['norm']:.12f}   "
                             f"<H> drift {a['drift']:+.1e} <T>", c))
                if check:
                    rows.append((f"   check: a plane wave at <p> through its cushion {100 * check['transmission']:.1f} %"
                                 f"; the packet's momenta spread {100 * check['momentum_spread']:.0f} %", c))
            else:
                px, py = a["place"]
                rows.append((f"{name}: r = ({px:.3f}, {py:.3f}) m   p = ({a['momentum'][0]:+.3f}, "
                             f"{a['momentum'][1]:+.3f}) kg m/s", c))
        width = 900 * s
        painter.save()
        painter.setOpacity(alpha)
        shade = QLinearGradient(x - 20 * s, 0.0, x + width + 40 * s, 0.0)
        shade.setColorAt(0.0, QColor(6, 8, 20, 185))
        shade.setColorAt(1.0, QColor(6, 8, 20, 0))
        painter.fillRect(QRectF(x - 20 * s, y - 10 * s, width + 60 * s, (60 + 30 * len(rows)) * s), shade)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255))
        painter.drawRect(QRectF(x, y + 4 * s, 5 * s, 30 * s))
        painter.setFont(_font(27 * s, QFont.Weight.DemiBold))
        painter.setPen(QColor(244, 246, 250))
        painter.drawText(QPointF(x + 18 * s, y + 30 * s), "A WAVE" if quantum else "A BALL")
        painter.setFont(_font(18 * s, mono=True))
        for j, (text, colour) in enumerate(rows):
            painter.setPen(QColor(*colour))
            painter.drawText(QPointF(x + 18 * s, y + 66 * s + j * 28 * s), text)
        painter.restore()


def _lit(line):
    """The stretches of a mesh line that glow at all (a picture: the flat felt between packets is left dark)."""
    found, part = [], []
    for p in line:
        if p[2][3] > 0.012:
            part.append(p)
        elif part:
            found.append(part + [p])
            part = [p]
        else:
            part = [p]
    if len(part) > 1:
        found.append(part)
    return [f for f in found if len(f) > 1]


def _length(metres):
    if metres is None:
        return "-"
    if metres >= 0.01:
        return f"{metres * 100:.3g} cm"
    if metres >= 1e-5:
        return f"{metres * 1e3:.3g} mm"
    return f"{metres:.2e} m"


def is_table_film(form):
    """Whether a program's space film is of wave planes on a table (this back end)."""
    return any(call.method == "add_wave_plane" for call in form.calls)


def render(runs, film, out, log=print):
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    space = TableFilm(runs, film, log=log)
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
    """Each shot's run at its hbar (out/run_<k>.json), then the film; the summaries in run.log."""
    from viz.film.space import _platform

    _platform()
    recorder.application()
    runs, scene = [], None
    for k, shot in enumerate(film["shots"]):
        scene = make_scene()
        view = shot.get("view") or {}
        record_ = readings.run_record(scene, shot["clock"][1], view.get("hbar"), Path(out) / f"run_{k}.json", log=log)
        for name, line in readings.summary(record_).items():
            log(f"run {k + 1}: hbar {record_['hbar']:.4g} J s, {name}: {line}")
        runs.append(Run(record_, view))
    result = render(runs, film, out, log=log)
    result.update({"clock": film["shots"][-1]["clock"][1], "scene": scene, "checks": {}})
    return result
