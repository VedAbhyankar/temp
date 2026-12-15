"""The levels layout's back end (Tier 16b, A16b.4, A16b.5): an atom's energy ladder as the fine-structure constant is
swept, each shot's `alpha from A to B` view line the sweep (geometric where B / A > 4, else linear).

Every number is simulation/atom_world.py's ladder_at at the frame's alpha. The frame holds three panels:

- the ladder: each level's binding in units of Bohr's ground binding, (E - m c^2) / (m c^2 (Z alpha)^2 / 2), so Bohr's
  levels stand still at -1/n^2 (dashed) and Dirac's (solid, one line a j) part from them and from one another as
  Z alpha grows; a level Dirac refuses (A16b.5) is struck out;
- the ground state's E / m c^2 = sqrt(1 - (Z alpha)^2) over Z alpha, from 0 to 1.2, with the frame's point;
- the n = 2 doublet over m c^2 against its leading term (Z alpha)^4 / 32, on logarithmic axes.

A panel at the top left gives alpha, 1/alpha, Z alpha, the tree's edge (v/c)^2 = (Z alpha)^2 and its verdict, and the
refusal where Dirac's 1s level is gone. The colours and the glow are pictures.
"""

import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen

from simulation import atom_world
from viz.film import recorder
from viz.film.wire_film import _font, caption, smooth, title_card

TITLE_SECONDS = 3.6
FADE = 0.8
BACK = (8, 10, 22)
J_COLOURS = {0.5: (110, 190, 255), 1.5: (255, 190, 90), 2.5: (190, 140, 255)}


def alpha_at(sweep, u):
    a, b = sweep
    return a * (b / a) ** u if b / a > 4.0 or a / b > 4.0 else a + (b - a) * u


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
        self.trail = []

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    def frame(self, time):
        from PySide6.QtGui import QImage

        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        sweep = (shot.get("view") or {}).get("alpha") or [atom_world.MEASURED_ALPHA] * 2
        alpha = alpha_at(sweep, smooth(u) if k == 0 else u)
        name, z, n_max = self.atoms[0]
        r = atom_world.ladder_at(z, alpha, n_max)
        image = QImage(self.width, self.height, QImage.Format.Format_RGB32)
        image.fill(QColor(*BACK))
        p = QPainter(image)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        w, h, s = self.width, self.height, self.s
        self.ladder(p, r, QRectF(90 * s, 300 * s, 900 * s, 620 * s))
        self.ground(p, r, QRectF(1120 * s, 110 * s, 720 * s, 360 * s))
        self.doublet(p, r, QRectF(1120 * s, 560 * s, 720 * s, 360 * s))
        self.panel(p, r, name, 36 * s, 34 * s, smooth((time - TITLE_SECONDS + 0.6) / 0.8))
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

    # --- the panels -----------------------------------------------------------------------------------------

    def _frame(self, p, box, title):
        s = self.s
        p.setPen(QPen(QColor(255, 255, 255, 40), 1.2 * s))
        p.setBrush(QColor(255, 255, 255, 8))
        p.drawRoundedRect(box, 10 * s, 10 * s)
        p.setFont(_font(20 * s, QFont.Weight.DemiBold))
        p.setPen(QColor(230, 234, 244))
        p.drawText(QPointF(box.left() + 18 * s, box.top() - 12 * s), title)

    def ladder(self, p, r, box):
        s = self.s
        self._frame(p, box, "The ladder: binding over Bohr's ground binding, m c^2 (Z alpha)^2 / 2")
        low, high = -2.15, 0.05
        y_of = lambda v: box.top() + (high - v) / (high - low) * box.height()  # noqa: E731
        p.setFont(_font(15 * s, mono=True))
        for v in (-2.0, -1.5, -1.0, -0.5, 0.0):
            y = y_of(v)
            p.setPen(QPen(QColor(255, 255, 255, 25), 1 * s))
            p.drawLine(QPointF(box.left() + 70 * s, y), QPointF(box.right() - 10 * s, y))
            p.setPen(QColor(150, 158, 180))
            p.drawText(QPointF(box.left() + 14 * s, y + 5 * s), f"{v:+.1f}")
        scale = r["z_alpha"] ** 2 / 2.0
        columns = {1: 0, 2: 1, 3: 2}
        width = (box.width() - 100 * s) / 3.0
        for level in r["levels"]:
            n, j = level["n"], level["j"]
            if n not in columns:
                continue
            x0 = box.left() + 90 * s + columns[n] * width
            x1 = x0 + width - 30 * s
            yb = y_of(level["bohr"] / scale)
            p.setPen(QPen(QColor(200, 205, 220, 130), 2 * s, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(x0, yb), QPointF(x1, yb))
            c = J_COLOURS.get(j, (220, 220, 220))
            span = (x1 - x0) / n
            a, b = x0 + (j - 0.5) * span + 4 * s, x0 + (j + 0.5) * span - 4 * s
            if level["dirac"] is None:
                p.setPen(QPen(QColor(255, 80, 80), 3 * s))
                p.drawLine(QPointF(a, yb - 14 * s), QPointF(b, yb + 14 * s))
                p.drawLine(QPointF(a, yb + 14 * s), QPointF(b, yb - 14 * s))
                continue
            yd = max(y_of(level["dirac"] / scale), box.top() + 2 * s) if level["dirac"] / scale > low else box.bottom()
            glow = QPen(QColor(*c, 60), 10 * s)
            p.setPen(glow)
            p.drawLine(QPointF(a, yd), QPointF(b, yd))
            p.setPen(QPen(QColor(*c), 3 * s))
            p.drawLine(QPointF(a, yd), QPointF(b, yd))
            p.setPen(QColor(*c))
            p.drawText(QPointF(a, yd - 8 * s), f"j = {_frac(j)}")
        p.setPen(QColor(170, 178, 200))
        for n, col in columns.items():
            x0 = box.left() + 90 * s + col * width
            p.drawText(QPointF(x0, box.bottom() - 12 * s), f"n = {n}   Bohr -1/{n * n}")

    def ground(self, p, r, box):
        s = self.s
        self._frame(p, box, "The Dirac ground state: E_1s / m c^2 = sqrt(1 - (Z alpha)^2)")
        x_of = lambda v: box.left() + 60 * s + v / 1.2 * (box.width() - 80 * s)  # noqa: E731
        y_of = lambda v: box.bottom() - 40 * s - v * (box.height() - 70 * s)  # noqa: E731
        p.setFont(_font(14 * s, mono=True))
        for v in (0.0, 0.5, 1.0):
            p.setPen(QColor(150, 158, 180))
            p.drawText(QPointF(box.left() + 14 * s, y_of(v) + 5 * s), f"{v:.1f}")
            p.drawText(QPointF(x_of(v) - 10 * s, box.bottom() - 14 * s), f"{v:.1f}")
        p.drawText(QPointF(x_of(1.2) - 70 * s, box.bottom() - 14 * s), "Z alpha")
        path = QPainterPath()
        for k in range(201):
            v = k / 200.0
            point = QPointF(x_of(v), y_of(math.sqrt(1.0 - v * v)))
            path.moveTo(point) if k == 0 else path.lineTo(point)
        p.setPen(QPen(QColor(110, 190, 255), 3 * s))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
        p.setPen(QPen(QColor(255, 80, 80, 160), 2 * s, Qt.PenStyle.DashLine))
        p.drawLine(QPointF(x_of(1.0), y_of(0.0)), QPointF(x_of(1.0), y_of(1.05)))
        p.setPen(QColor(255, 120, 120))
        p.drawText(QPointF(x_of(1.0) + 8 * s, y_of(0.9)), "Z alpha = 1")
        za = min(r["z_alpha"], 1.2)
        y = y_of(r["ground"]) if r["ground"] is not None else y_of(0.0)
        colour = QColor(255, 255, 255) if r["ground"] is not None else QColor(255, 80, 80)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(colour.red(), colour.green(), colour.blue(), 70))
        p.drawEllipse(QPointF(x_of(za), y), 16 * s, 16 * s)
        p.setBrush(colour)
        p.drawEllipse(QPointF(x_of(za), y), 7 * s, 7 * s)

    def doublet(self, p, r, box):
        s = self.s
        self._frame(p, box, "The n = 2 doublet over m c^2: Dirac (solid), (Z alpha)^4 / 32 (dashed)")
        lx0, lx1, ly0, ly1 = math.log10(5e-3), 0.0, -11.0, 0.0
        x_of = lambda v: box.left() + 70 * s + (math.log10(v) - lx0) / (lx1 - lx0) * (box.width() - 90 * s)  # noqa
        y_of = lambda v: box.bottom() - 40 * s - (math.log10(v) - ly0) / (ly1 - ly0) * (box.height() - 70 * s)  # noqa
        p.setFont(_font(14 * s, mono=True))
        p.setPen(QColor(150, 158, 180))
        for e in (-10, -6, -2):
            p.drawText(QPointF(box.left() + 10 * s, y_of(10.0 ** e) + 5 * s), f"1e{e}")
        for v in (0.01, 0.1, 1.0):
            p.drawText(QPointF(x_of(v) - 14 * s, box.bottom() - 14 * s), f"{v:g}")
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
            p.setBrush(QColor(255, 255, 255))
            p.drawEllipse(QPointF(x_of(r["z_alpha"]), y_of(r["splitting"])), 7 * s, 7 * s)

    def panel(self, p, r, name, x, y, alpha):
        if alpha <= 0.0:
            return
        s = self.s
        rows = [(f"{name}: Z = {r['z']}    alpha = {r['alpha']:.6g} = 1/{1.0 / r['alpha']:.5g}    Z alpha = "
                 f"{r['z_alpha']:.4g}", (255, 236, 190)),
                (f"tree: (v/c)^2 = (Z alpha)^2 = {r['correction']:.3g}  "
                 + ("< 1 %: Bohr holds" if r["correction"] < 0.01 else ">= 1 %: Bohr misses the fine structure"),
                 (200, 214, 240))]
        if r["ground"] is not None:
            ev = (r["ground"] - 1.0) * r["rest_ev"]
            rows.append((f"Dirac: E_1s = {r['ground']:.8f} m c^2  (binding {-ev:.5g} eV)", (160, 235, 200)))
        else:
            rows.append(("Dirac's 1s level is gone: " + r["refused"].split(":")[0], (255, 120, 120)))
        if r["splitting"] is not None:
            rows.append((f"2P3/2 - 2P1/2 = {r['splitting']:.4g} m c^2 = {r['splitting'] * r['rest_ev']:.4g} eV  "
                         f"(leading {r['splitting_leading']:.4g})", (255, 200, 140)))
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
