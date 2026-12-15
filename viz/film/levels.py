"""The levels layout's back end (Tier 16b, A16b.4, A16b.5): an atom's energy ladder as the fine-structure constant is
swept, each shot's `alpha from A to B` view line the sweep (geometric where B / A > 4, else linear).

Every number is simulation/atom_world.py's ladder_at at the frame's alpha. The frame is a 3D scene drawn by
render3d.py, the camera turning slowly about it:

- the ladder: one column a principal number n, each level a glowing rung at its binding in units of Bohr's ground
  binding, (E - m c^2) / (m c^2 (Z alpha)^2 / 2). Bohr's levels are faint rungs that stand still at -1/n^2; Dirac's
  (one rung a j, set one behind the other in depth) part from them and from one another as Z alpha grows. A level
  Dirac refuses (A16b.5) is a red cross at Bohr's height;
- the ground state's E / m c^2 = sqrt(1 - (Z alpha)^2) for Z alpha from 0 to 1, drawn as a glowing curve on a shaded
  sheet that has that profile, with the frame's point on it, and a red wall at Z alpha = 1;
- an inset: the n = 2 doublet over m c^2 against its leading term (Z alpha)^4 / 32, on logarithmic axes.

A panel at the top left gives alpha, 1/alpha, Z alpha, the tree's edge (v/c)^2 = (Z alpha)^2 and its verdict, and the
refusal where Dirac's 1s level is gone. The colours, the glow, the sheet and the camera's turn are pictures.
"""

import math
from array import array
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen

from simulation import atom_world
from viz.film import math_text, recorder, render3d
from viz.film.wire_film import _font, caption, orbit, smooth, title_card

TITLE_SECONDS = 3.6
FADE = 0.8
J_COLOURS = {0.5: (110, 190, 255), 1.5: (255, 190, 90), 2.5: (190, 140, 255)}
LOW, HIGH = -2.15, 0.05  # the ladder's range in units of Bohr's ground binding
RUNG = 3.0  # scene units per unit of Bohr's ground binding
COLUMNS = {1: -10.8, 2: -6.4, 3: -2.0}  # the left end of each column's rungs, scene units
WIDTH = 3.0  # a rung's length
SHEET = (3.6, 11.8, 0.0, 5.6, -1.6, 1.6)  # the sheet's x from Z alpha = 0 to 1.2, y of 0 and of 1, z from and to
DEPTH = {0.5: 1.2, 1.5: -0.4, 2.5: -2.0}  # each j's rungs in depth, scene units
SKY = ((0.012, 0.016, 0.045), (0.035, 0.030, 0.070))


def alpha_at(sweep, u):
    a, b = sweep
    return a * (b / a) ** u if b / a > 4.0 or a / b > 4.0 else a + (b - a) * u


def _rung_y(value):
    return (max(min(value, HIGH), LOW) - LOW) * RUNG


def _sheet_x(za):
    return SHEET[0] + za / 1.2 * (SHEET[1] - SHEET[0])


def _sheet_y(e):
    return SHEET[2] + e * (SHEET[3] - SHEET[2])


def _quad(data, corners, normal, colour, glow):
    for k in (0, 1, 2, 0, 2, 3):
        data.extend(corners[k])
        data.extend(normal)
        data.extend(colour)
        data.append(glow)


def _sheet_mesh():
    """The sheet E / m c^2 = sqrt(1 - (Z alpha)^2), Z alpha from 0 to 1, swept along z: shaded, a little glow."""
    data = array("f")
    x0, x1, y0, y1, z0, z1 = SHEET
    steps = 90
    for k in range(steps):
        a, b = k / steps, (k + 1) / steps
        pa, pb = (_sheet_x(a), _sheet_y(math.sqrt(1 - a * a))), (_sheet_x(b), _sheet_y(math.sqrt(max(0.0, 1 - b * b))))
        tx, ty = pb[0] - pa[0], pb[1] - pa[1]
        n = math.hypot(tx, ty) or 1.0
        normal = (-ty / n, tx / n, 0.0)
        shade = 0.5 + 0.5 * a
        _quad(data, [(pa[0], pa[1], z0), (pa[0], pa[1], z1), (pb[0], pb[1], z1), (pb[0], pb[1], z0)], normal,
              (0.10 * shade, 0.22 + 0.10 * shade, 0.48), 0.08)  # fmt: skip
    return data


class LevelsFilm:
    def __init__(self, atoms, film, log=print):
        self.atoms, self.film, self.log = atoms, film, log
        self.width, self.height = film["size"]
        self.s = self.height / 1080.0
        self.starts, t = [], 0.0
        for shot in film["shots"]:
            self.starts.append(t)
            t += shot["seconds"]
        self.length = t
        self.title = film.get("title") or ""
        self.renderer = render3d.Renderer(self.width, self.height)
        self.mesh = _sheet_mesh()
        self.curve = []
        for k in range(121):
            za = k / 120
            self.curve.append(((_sheet_x(za), _sheet_y(math.sqrt(max(0.0, 1 - za * za))) + 0.05, 0.0), 0.06,
                               (0.45, 0.80, 1.0, 1.0)))  # fmt: skip

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    def camera(self, time):
        """A slow turn about the middle of the scene (a picture)."""
        u = time / max(self.length, 1e-9)
        target = (0.6, 3.1, 0.0)
        return render3d.Camera(orbit(target, 25.5, -16.0 + 24.0 * u, 24.0 - 4.0 * u), target, fov=38.0)

    def frame(self, time):
        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        sweep = (shot.get("view") or {}).get("alpha") or [atom_world.MEASURED_ALPHA] * 2
        alpha = alpha_at(sweep, smooth(u) if k == 0 else u)
        name, z, n_max = self.atoms[0]
        r = atom_world.ladder_at(z, alpha, n_max)
        camera = self.camera(time)
        spheres, ribbons, labels = self.scene(r, time)
        view, proj = self.renderer.draw(camera, spheres, ribbons, ground=(-0.03, 1.0, (0.06, 0.09, 0.20), camera.target),
                                        sky=SKY, mesh=self.mesh)  # fmt: skip
        image = self.renderer.finish(focus=camera.distance(), range_=30.0, bokeh=0.12, exposure=0.95, bloom=0.7)
        p = QPainter(image)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        w, h, s = self.width, self.height, self.s
        self.labels(p, view, proj, labels)
        after = smooth((time - TITLE_SECONDS + 0.6) / 0.8)
        self.doublet(p, r, QRectF(w - 560 * s, 70 * s, 500 * s, 270 * s), after)
        self.panel(p, r, name, 36 * s, 34 * s, after)
        if time < TITLE_SECONDS and self.title:
            head, _, tail = self.title.partition(":")
            title_card(p, w, h, head.strip(), tail.strip(),
                       smooth(time / 0.6) * (1.0 - smooth((time - TITLE_SECONDS + 0.8) / 0.8)))  # fmt: skip
        captions = list(self.film.get("captions", []))
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        caption(p, w, h, text, min(smooth(age / 0.35), smooth((end - time) / 0.35)))
        veil = min(smooth(time / FADE), smooth((self.length - time) / FADE))
        if veil < 1.0:
            p.fillRect(QRectF(0, 0, w, h), QColor(0, 0, 0, round(255 * (1.0 - veil))))
        p.end()
        return image

    # --- the 3D scene ---------------------------------------------------------------------------------------

    def scene(self, r, time):
        """The rungs, the curve's point and the wall as spheres and ribbons; the labels as (place, text, colour)."""
        spheres, ribbons, labels = [], [], []
        scale = r["z_alpha"] ** 2 / 2.0
        for v in (-2.0, -1.5, -1.0, -0.5, 0.0):  # the ladder's scale, faint lines behind the rungs
            y = _rung_y(v)
            ribbons.append([((-11.6, y, 0.0), 0.015, (0.5, 0.55, 0.7, 0.3)), ((-2.0 + WIDTH + 0.6, y, 0.0), 0.015,
                                                                               (0.5, 0.55, 0.7, 0.3))])  # fmt: skip
            labels.append(((-11.8, y, 0.0), f"{v:+.1f}".replace("-", "−"), (150, 158, 180), "right"))
        for n, x0 in COLUMNS.items():
            labels.append(((x0 + WIDTH / 2, -0.6, 1.6), f"n = {n}   Bohr −1/{n * n}", (200, 206, 225), "centre"))
            for x in (x0 - 0.2, x0 + WIDTH + 0.2):  # the ladder's rails, faint (a picture)
                for z in (DEPTH[0.5] + 0.3, DEPTH[2.5] - 0.3):
                    ribbons.append([((x, 0.0, z), 0.03, (0.55, 0.6, 0.8, 0.22)),
                                    ((x, _rung_y(HIGH) + 0.3, z), 0.03, (0.55, 0.6, 0.8, 0.22))])  # fmt: skip
        seen_bohr = set()
        for level in r["levels"]:
            n, j = level["n"], level["j"]
            if n not in COLUMNS:
                continue
            x0, x1 = COLUMNS[n], COLUMNS[n] + WIDTH
            yb = _rung_y(level["bohr"] / scale)
            if n not in seen_bohr:  # Bohr's rung: faint, dashed, at the front
                seen_bohr.add(n)
                for d in range(8):
                    a = x0 + d * WIDTH / 8
                    ribbons.append([((a, yb, DEPTH[0.5] + 0.5), 0.035, (0.8, 0.82, 0.9, 0.55)),
                                    ((a + WIDTH / 16, yb, DEPTH[0.5] + 0.5), 0.035, (0.8, 0.82, 0.9, 0.55))])  # fmt: skip
            depth = DEPTH.get(j, 0.0)  # one rung a j, one behind the other
            c = tuple(v / 255 for v in J_COLOURS.get(j, (220, 220, 220)))
            if level["dirac"] is None:
                flicker = 0.75 + 0.25 * math.sin(9.0 * time)
                for a, b in (((x0, yb - 0.45), (x1, yb + 0.45)), ((x0, yb + 0.45), (x1, yb - 0.45))):
                    ribbons.append([((a[0], a[1], depth), 0.07, (1.0, 0.2, 0.2, flicker)),
                                    ((b[0], b[1], depth), 0.07, (1.0, 0.2, 0.2, flicker))])  # fmt: skip
                continue
            value = level["dirac"] / scale
            yd = _rung_y(value)
            dim = 0.35 if value < LOW else 1.0
            ribbons.append([((x0, yd, depth), 0.16, (*c, 0.25 * dim)), ((x1, yd, depth), 0.16, (*c, 0.25 * dim))])
            ribbons.append([((x0, yd, depth), 0.06, (*c, 1.0 * dim)), ((x1, yd, depth), 0.06, (*c, 1.0 * dim))])
            for x in (x0, x1):
                spheres.append((x, yd, depth, 0.11, *c, 1.5 * dim))
            labels.append(((x1 + 0.25, yd, depth), f"j = {round(2 * j)}/2", J_COLOURS.get(j, (220, 220, 220)),
                           "left"))  # fmt: skip
        # the sheet: the curve, the frame's point, the wall at Z alpha = 1, the axis
        ribbons.append(self.curve)
        za = r["z_alpha"]
        wall = _sheet_x(1.0)
        ribbons.append([((wall, 0.0, 0.0), 0.05, (1.0, 0.3, 0.3, 0.8)), ((wall, _sheet_y(1.08), 0.0), 0.05,
                                                                          (1.0, 0.3, 0.3, 0.8))])  # fmt: skip
        labels.append(((wall + 0.2, _sheet_y(1.0), 0.0), "Zα = 1", (255, 130, 130), "left"))
        for v in (0.0, 0.5, 1.0):
            labels.append(((_sheet_x(v), -0.5, 1.7), f"{v:.1f}", (150, 158, 180), "centre"))
        labels.append(((_sheet_x(1.15), -0.5, 1.7), "Zα", (190, 196, 214), "centre"))
        labels.append(((_sheet_x(0.25), _sheet_y(1.0) + 0.9, 0.0), "E(1s) / mc²", (150, 200, 255),
                       "centre"))  # fmt: skip
        point = min(za, 1.2)
        ground = r["ground"]
        y = _sheet_y(ground) + 0.05 if ground is not None else 0.1
        colour = (1.0, 1.0, 1.0) if ground is not None else (1.0, 0.3, 0.3)
        spheres.append((_sheet_x(point), y, 0.0, 0.22, *colour, 4.0))
        ribbons.append([((_sheet_x(point), 0.0, 0.0), 0.02, (*colour, 0.5)), ((_sheet_x(point), y, 0.0), 0.02,
                                                                               (*colour, 0.5))])  # fmt: skip
        return spheres, ribbons, labels

    def labels(self, p, view, proj, labels):
        s = self.s
        p.setFont(_font(17 * s, mono=True))
        for place, text, colour, side in labels:
            at = render3d.project(view, proj, place, self.width, self.height)
            if at is None:
                continue
            width = p.fontMetrics().horizontalAdvance(text)
            x = at[0] - width - 6 * s if side == "right" else (at[0] - width / 2 if side == "centre" else at[0] + 6 * s)
            p.setPen(QColor(0, 0, 0, 150))
            p.drawText(QPointF(x + 1.5 * s, at[1] + 6.5 * s), text)
            p.setPen(QColor(*colour))
            p.drawText(QPointF(x, at[1] + 5 * s), text)

    # --- the overlays ---------------------------------------------------------------------------------------

    def doublet(self, p, r, box, alpha):
        if alpha <= 0.0:
            return
        s = self.s
        p.save()
        p.setOpacity(alpha)
        p.setPen(QPen(QColor(255, 255, 255, 40), 1.2 * s))
        p.setBrush(QColor(6, 8, 20, 170))
        p.drawRoundedRect(box, 10 * s, 10 * s)
        title = "The n = 2 doublet over $m c^2$: Dirac (solid), $(Z alpha)^4/32$ (dashed)"
        rows, _ = math_text.lines(title, 17 * s, _font(17 * s, QFont.Weight.DemiBold), box.width() - 30 * s)
        y = box.top() + 28 * s
        p.setPen(QColor(230, 234, 244))
        for row, _used in rows:
            x = box.left() + 15 * s
            for b in row:
                x += b.gap
                b.paint(p, x, y)
                x += b.width
            y += 24 * s
        plot = QRectF(box.left() + 60 * s, y, box.width() - 80 * s, box.bottom() - y - 34 * s)
        lx0, lx1, ly0, ly1 = math.log10(5e-3), 0.0, -11.0, 0.0
        x_of = lambda v: plot.left() + (math.log10(v) - lx0) / (lx1 - lx0) * plot.width()  # noqa: E731
        y_of = lambda v: plot.bottom() - (math.log10(v) - ly0) / (ly1 - ly0) * plot.height()  # noqa: E731
        p.setFont(_font(13 * s, mono=True))
        p.setPen(QColor(150, 158, 180))
        for e in (-10, -6, -2):
            p.drawText(QPointF(box.left() + 12 * s, y_of(10.0 ** e) + 5 * s), "10" + str(e).translate(SUPERSCRIPT))
        for v in (0.01, 0.1, 1.0):
            p.drawText(QPointF(x_of(v) - 14 * s, plot.bottom() + 20 * s), f"{v:g}")
        p.drawText(QPointF(plot.right() + 4 * s, plot.bottom() - 4 * s), "Zα")
        exact, lead = QPainterPath(), QPainterPath()
        for k in range(161):
            v = 10.0 ** (lx0 + (lx1 - lx0) * k / 160.0)
            if v >= 0.999:
                break
            d, l = atom_world.doublet(1, v)
            for path, value in ((exact, d), (lead, l)):
                point = QPointF(x_of(v), y_of(value))
                path.moveTo(point) if k == 0 else path.lineTo(point)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(200, 205, 220, 150), 2 * s, Qt.PenStyle.DashLine))
        p.drawPath(lead)
        p.setPen(QPen(QColor(255, 190, 90), 3 * s))
        p.drawPath(exact)
        if r["splitting"] is not None and r["z_alpha"] >= 5e-3:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, 70))
            p.drawEllipse(QPointF(x_of(r["z_alpha"]), y_of(r["splitting"])), 14 * s, 14 * s)
            p.setBrush(QColor(255, 255, 255))
            p.drawEllipse(QPointF(x_of(r["z_alpha"]), y_of(r["splitting"])), 6 * s, 6 * s)
        p.restore()

    def panel(self, p, r, name, x, y, alpha):
        if alpha <= 0.0:
            return
        s = self.s
        rows = [(f"{name}: Z = {r['z']}    α = {r['alpha']:.6g} = 1/{1.0 / r['alpha']:.5g}    Zα = {r['z_alpha']:.4g}",
                 (255, 236, 190)),
                (f"(v/c)² = (Zα)² = {_sci(r['correction'], 3)}:  "
                 + ("below 1 %, Bohr holds" if r["correction"] < 0.01 else "1 % or more, Bohr misses the fine structure"),
                 (200, 214, 240))]  # fmt: skip
        if r["ground"] is not None:
            ev = (r["ground"] - 1.0) * r["rest_ev"]
            rows.append((f"Dirac: E(1s) = {r['ground']:.8f} mc²   (binding {_sci(-ev, 5)} eV)", (160, 235, 200)))
        else:
            refused = r["refused"].split(":")[0].replace("Z alpha", "Zα").replace("j = 0.5", "j = 1/2")
            rows.append(("Dirac's 1s level is gone: " + refused, (255, 120, 120)))
        if r["splitting"] is not None:
            rows.append((f"2p₃/₂ − 2p₁/₂ = {_sci(r['splitting'], 4)} mc² = {_sci(r['splitting'] * r['rest_ev'], 4)} eV"
                         f"   (leading term {_sci(r['splitting_leading'], 4)})", (255, 200, 140)))  # fmt: skip
        width = 1000 * s
        p.save()
        p.setOpacity(alpha)
        shade = QLinearGradient(x - 20 * s, 0.0, x + width + 40 * s, 0.0)
        shade.setColorAt(0.0, QColor(6, 8, 20, 200))
        shade.setColorAt(1.0, QColor(6, 8, 20, 0))
        p.fillRect(QRectF(x - 20 * s, y - 10 * s, width + 60 * s, (60 + 30 * len(rows)) * s), shade)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255))
        p.drawRect(QRectF(x, y + 4 * s, 5 * s, 30 * s))
        p.setFont(_font(27 * s, QFont.Weight.DemiBold))
        p.setPen(QColor(244, 246, 250))
        p.drawText(QPointF(x + 18 * s, y + 30 * s), "A CHANGED ALPHA")
        p.setFont(_font(18 * s, mono=True))
        for j, (text, colour) in enumerate(rows):
            p.setPen(QColor(*colour))
            p.drawText(QPointF(x + 18 * s, y + 66 * s + j * 28 * s), text)
        p.restore()


SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def _sci(value, digits):
    """A number in proper notation: 0.0123 as is, 4.53 × 10⁻⁵ with a raised exponent."""
    if value == 0 or 1e-3 <= abs(value) < 1e4:
        return f"{value:.{digits}g}"
    exponent = math.floor(math.log10(abs(value)))
    mantissa = value / 10.0 ** exponent
    return f"{mantissa:.{digits - 1}f} × 10{str(exponent).translate(SUPERSCRIPT)}"


def _frac(j):
    return f"{round(2 * j)}/2"


def render(atoms, film, out, log=print):
    out = Path(out)
    (out / "stills").mkdir(parents=True, exist_ok=True)
    space = LevelsFilm(atoms, film, log=log)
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
    """The film of the scene's first atom as each shot sweeps alpha; each shot's ends read into run.log."""
    from viz.film.space import _platform

    _platform()
    recorder.application()
    scene = make_scene()
    atoms = [(a.name, a.z, a.n_max) for a in scene.systems() if getattr(a, "kind", "") == "atom"]
    if not atoms:
        raise ValueError("a levels film needs an `atom` row")
    name, z, n_max = atoms[0]
    for k, shot in enumerate(film["shots"]):
        sweep = (shot.get("view") or {}).get("alpha") or [scene.alpha_value] * 2
        for a in sweep:
            r = atom_world.ladder_at(z, a, n_max)
            log(f"shot {k + 1}: alpha {a:.6g}, Z alpha {r['z_alpha']:.4g}, (v/c)^2 {r['correction']:.3g}, E_1s/mc^2 "
                f"{r['ground']}, doublet {r['splitting']} (leading {r['splitting_leading']})"
                + (f", refused: {r['refused']}" if r["refused"] else ""))
    result = render(atoms, film, out, log=log)
    result.update({"clock": 0.0, "scene": scene, "checks": {}})
    return result
