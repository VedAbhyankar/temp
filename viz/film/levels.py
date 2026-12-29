"""The levels layout's back end (Tier 16b, A16b.4, A16b.5): an atom's energy ladder as the fine-structure constant is
swept, each shot's `alpha from A to B` view line the sweep (geometric where B / A > 4, else linear).

The frame is one flat figure in the manner of a journal's, dark ink on white, with one horizontal axis, Z alpha from 0
to 1.2, shared by its two panels:

- (a) each level's energy against Z alpha, in units of Bohr's ground binding, (E - m c^2) / (m c^2 (Z alpha)^2 / 2):
  Bohr's levels are dashed lines at -1/n^2; Dirac's are solid curves, one a (n, j), ending where Dirac refuses the
  level past Z alpha = j + 1/2 for a point nucleus (A16b.5); the region past Z alpha = 1, where the j = 1/2 levels are
  gone, is shaded. A vertical line marks the frame's Z alpha, a dot on each curve;
- beside (a), on the same vertical axis, the ladder at the frame's Z alpha: one column a principal number n, one
  rung a level, Bohr's dashed;
- (b) under (a): the n = 2 doublet 2p3/2 - 2p1/2 over m c^2, Dirac's solid, its leading term (Z alpha)^4 / 32 dashed,
  on a logarithmic axis.

Every level and number is simulation/atom_world.py's ladder_at, which solves the radial Dirac equation in the Coulomb
potential of a point nucleus numerically (physics/quantum/fine_structure/radial_dirac.py: the eigenvalue search on a
scaled Pruefer angle, for any potential and any kappa). Dirac's closed form, exact in Z alpha, is drawn dotted over
each solved curve as the check, and the largest difference over the figure is printed on it. The curves are ladder_at
on 240 values of Z alpha, solved in parallel processes before the first frame with every frame's own alpha. Colour
marks j and nothing else.
"""

import json
import math
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPainterPath, QPen

from simulation.mixins import atom_world
from simulation.observables import film_readings
from viz.film import math_text, recorder
from viz.film.wire_film import smooth

TITLE_SECONDS = 3.6
FADE = 0.8
INK, GREY, PAPER = QColor(25, 27, 32), QColor(120, 124, 132), QColor(255, 255, 255)
J_COLOURS = {0.5: QColor(31, 92, 168), 1.5: QColor(196, 96, 20), 2.5: QColor(110, 60, 150)}
SHADE = QColor(238, 239, 242)
LOW, HIGH = -2.15, 0.05  # panel (a)'s range in units of Bohr's ground binding
ZA_MAX = 1.2
GRID = 240
COMPUTED = [  # what each element of the figure is computed from, and what is a picture (the film's README)
    ("Dirac's levels and curves", "simulation/atom_world.py ladder_at on 240 values of Z alpha and at every frame's alpha: "
     "the radial Dirac equation in -Z alpha / r solved numerically (physics/quantum/fine_structure/radial_dirac.py, "
     "bisection of the level count on a scaled Pruefer angle, RK4 in ln r; any potential, any kappa)"),
    ("Dotted curves", "the check: Dirac's closed form for a point nucleus, exact in Z alpha (atom.dirac_level); the largest "
     "relative difference from the solved levels is printed on the figure and in run.log"),
    ("Bohr's levels", "-1/n^2 in units of Bohr's ground binding (Schrodinger's, ladder_at)"),
    ("Refused levels (crosses, shaded region)", "ladder_at's refusal past Z alpha = j + 1/2 (A16b.5)"),
    ("Doublet (b)", "ladder_at's n = 2 splitting, solved from kappa = -2 and kappa = +1; the closed form's dotted and its "
     "leading term (Z alpha)^4 / 32 dashed"),
    ("Cursor, ladder", "the frame's alpha, swept by the shot's `alpha from A to B` line"),
    ("Colours", "picture: one colour a j"),
    ("Type", "STIX Two Text; the readings' numbers"),
]


def _font(size, weight=None):
    """The figure's one face, STIX Two Text (a serif with distinct Greek), at a pixel size."""
    font = QFont("STIX Two Text")
    font.setPixelSize(max(1, round(size)))
    if weight is not None:
        font.setWeight(weight)
    return font


def alpha_at(sweep, u):
    a, b = sweep
    return a * (b / a) ** u if b / a > 4.0 or a / b > 4.0 else a + (b - a) * u


class LevelsFilm:
    def __init__(self, atoms, film, log=print, cache=None):
        self.atoms, self.film, self.log = atoms, film, log
        self.width, self.height = film["size"]
        self.s = self.height / 1080.0
        self.starts, t = [], 0.0
        for shot in film["shots"]:
            self.starts.append(t)
            t += shot["seconds"]
        self.length = t
        self.title = film.get("title") or ""
        name, z, n_max = atoms[0]
        grid = [ZA_MAX * k / GRID / z for k in range(1, GRID + 1)]
        frames = [self.alpha_at_time(k / film["fps"]) for k in range(round(self.length * film["fps"]))]
        wanted = sorted(set(grid) | set(frames))
        key = repr((z, n_max, wanted))
        kept = json.loads(Path(cache).read_text()) if cache is not None and Path(cache).exists() else {}
        if kept.get("key") == key:
            log(f"levels: the solved ladders at {len(wanted)} values of alpha read back from {cache}")
            solved = kept["ladders"]
        else:
            log(f"levels: solving the radial Dirac equation at {len(wanted)} values of alpha, {n_max} shells")
            solved = film_readings.atom_ladders(z, wanted, n_max)
            if cache is not None:
                Path(cache).write_text(json.dumps({"key": key, "ladders": solved}))
        self.readings = dict(zip(wanted, solved))
        self.curves = {}  # (n, j) -> [(Z alpha, solved in Bohr units or None, closed form in Bohr units or None)]
        self.doublets = []  # [(Z alpha, solved doublet / m c^2 or None, leading term, closed form or None)]
        self.worst, self.worst_doublet = 0.0, 0.0  # the largest |solved - closed| / |closed|, levels and doublet
        for alpha in grid:
            r = self.readings[alpha]
            za = r["z_alpha"]
            unit = za * za / 2.0
            for level in r["levels"]:
                d, c = level["dirac"], level["closed"]
                if d is not None and c is not None:
                    self.worst = max(self.worst, abs(d - c) / abs(c))
                self.curves.setdefault((level["n"], level["j"]), []).append(
                    (za, None if d is None else d / unit, None if c is None else c / unit))
            if r["splitting"] is not None and r["splitting_closed"]:
                self.worst_doublet = max(self.worst_doublet, abs(r["splitting"] - r["splitting_closed"])
                                         / r["splitting_closed"])
            self.doublets.append((za, r["splitting"], (za ** 4) / 32.0, r["splitting_closed"]))
        log(f"levels: solved against Dirac's closed form, largest relative difference {self.worst:.2e} over the levels, "
            f"{self.worst_doublet:.2e} over the n = 2 doublet")
        s = self.s
        w, h = self.width, self.height
        self.a = QRectF(150 * s, 150 * s, 1180 * s, 520 * s)  # panel (a)
        self.b = QRectF(150 * s, 735 * s, 1180 * s, 165 * s)  # panel (b), the same x axis
        self.ladder = QRectF(1440 * s, 150 * s, 420 * s, 520 * s)  # the ladder, the same y axis as (a)

    def shot_at(self, time):
        for k, start in enumerate(self.starts):
            if time < start + self.film["shots"][k]["seconds"] or k == len(self.starts) - 1:
                return k, (time - start) / self.film["shots"][k]["seconds"]
        return len(self.starts) - 1, 1.0

    # --- the axes --------------------------------------------------------------------------------------------------

    def x(self, za):
        return self.a.left() + za / ZA_MAX * self.a.width()

    def y(self, value):
        v = max(min(value, HIGH), LOW)
        return self.a.top() + (HIGH - v) / (HIGH - LOW) * self.a.height()

    def yb(self, value):  # panel (b): log10 from -10 to 0
        lg = max(-10.0, min(0.0, math.log10(value))) if value and value > 0 else -10.0
        return self.b.top() + (-lg) / 10.0 * self.b.height()

    def alpha_at_time(self, time):
        k, u = self.shot_at(time)
        u = min(max(u, 0.0), 1.0)
        shot = self.film["shots"][k]
        sweep = (shot.get("view") or {}).get("alpha") or [atom_world.MEASURED_ALPHA] * 2
        return alpha_at(sweep, smooth(u) if k == 0 else u)

    def frame(self, time):
        alpha = self.alpha_at_time(time)
        name, z, n_max = self.atoms[0]
        r = self.readings.get(alpha) or atom_world.ladder_at(z, alpha, n_max)
        w, h, s = self.width, self.height, self.s
        image = QImage(w, h, QImage.Format.Format_RGB32)
        image.fill(PAPER)
        p = QPainter(image)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self.header(p, r, name)
        self.panel_a(p, r)
        self.panel_b(p, r)
        self.panel_ladder(p, r)
        if time < TITLE_SECONDS and self.title:
            self.title_card(p, smooth(time / 0.6) * (1.0 - smooth((time - TITLE_SECONDS + 0.8) / 0.8)))
        captions = list(self.film.get("captions", []))
        text = recorder.caption_at(captions, time)
        age = recorder.caption_age(captions, time)
        end = min([at for at, _ in captions if at > time] + [self.length])
        self.caption(p, text, min(smooth(age / 0.35), smooth((end - time) / 0.35)))
        veil = min(smooth(time / FADE), smooth((self.length - time) / FADE))
        if veil < 1.0:
            p.fillRect(QRectF(0, 0, w, h), QColor(255, 255, 255, round(255 * (1.0 - veil))))
        p.end()
        return image

    # --- the parts of the figure -----------------------------------------------------------------------------------

    def header(self, p, r, name):
        s = self.s
        p.setPen(INK)
        p.setFont(_font(30 * s, QFont.Weight.DemiBold))
        p.drawText(QPointF(150 * s, 62 * s), "Hydrogen's levels as α grows")
        p.setFont(_font(21 * s))
        za = r["z_alpha"]
        line = f"{name}: Z = {r['z']}     α = {r['alpha']:.6g} = 1/{1.0 / r['alpha']:.5g}     Zα = {za:.4g}"
        line += f"     (v/c)² = (Zα)² = {_sci(r['correction'], 3)}"
        if r["ground"] is not None:
            line += f"     E(1s) = {r['ground']:.6f} mc²"
        else:
            line += "     no 1s level (Zα > 1)"
        p.drawText(QPointF(150 * s, 100 * s), line)
        p.setFont(_font(16 * s))
        p.setPen(GREY)
        p.drawText(QPointF(150 * s, 128 * s), "Dirac's levels solved numerically from his radial equation in −Zα/r (solid); "
                   f"his closed form dotted, the check: they differ by at most {_sci(self.worst, 2)} of a level. "
                   "Bohr's from Schrödinger's.")

    def axes_x(self, p, rect, labels):
        s = self.s
        p.setPen(QPen(INK, 1.4 * s))
        p.drawLine(QPointF(rect.left(), rect.bottom()), QPointF(rect.right(), rect.bottom()))
        p.drawLine(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))
        p.setFont(_font(17 * s))
        for v in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2):
            x = self.x(v)
            p.setPen(QPen(INK, 1.2 * s))
            p.drawLine(QPointF(x, rect.bottom()), QPointF(x, rect.bottom() + 7 * s))
            if labels:
                p.drawText(QRectF(x - 40 * s, rect.bottom() + 10 * s, 80 * s, 24 * s), Qt.AlignmentFlag.AlignCenter,
                           f"{v:.1f}")

    def panel_a(self, p, r):
        s, a = self.s, self.a
        p.fillRect(QRectF(self.x(1.0), a.top(), a.right() - self.x(1.0), a.height()), SHADE)
        self.axes_x(p, a, False)
        p.setFont(_font(17 * s))
        for v in (-2.0, -1.5, -1.0, -0.5, 0.0):
            y = self.y(v)
            p.setPen(QPen(INK, 1.2 * s))
            p.drawLine(QPointF(a.left() - 7 * s, y), QPointF(a.left(), y))
            p.drawText(QRectF(a.left() - 80 * s, y - 12 * s, 66 * s, 24 * s), Qt.AlignmentFlag.AlignRight
                       | Qt.AlignmentFlag.AlignVCenter, f"{v:.1f}".replace("-", "−"))
        p.save()
        p.translate(a.left() - 100 * s, a.center().y())
        p.rotate(-90)
        p.setPen(INK)
        p.drawText(QRectF(-260 * s, -14 * s, 520 * s, 28 * s), Qt.AlignmentFlag.AlignCenter,
                   "(E − mc²) / (mc² (Zα)² / 2)")
        p.restore()
        p.drawText(QPointF(a.left() + 10 * s, a.top() + 22 * s), "(a)")
        dash = QPen(GREY, 1.4 * s, Qt.PenStyle.DashLine)
        for n in (1, 2, 3):
            p.setPen(dash)
            p.drawLine(QPointF(a.left(), self.y(-1.0 / n**2)), QPointF(a.right(), self.y(-1.0 / n**2)))
            p.setPen(GREY)
            p.drawText(QPointF(a.right() + 8 * s, self.y(-1.0 / n**2) + 6 * s), f"Bohr n = {n}")
        za = r["z_alpha"]
        for (n, j), points in self.curves.items():
            path, started = QPainterPath(), False
            end = None
            for x, v, _ in points:
                if v is None:
                    break
                q = QPointF(self.x(x), self.y(v))
                path.lineTo(q) if started else path.moveTo(q)
                started, end = True, q
            p.setPen(QPen(J_COLOURS[j], 2.2 * s))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
            check, started = QPainterPath(), False
            for x, _, c in points:
                if c is None:
                    break
                q = QPointF(self.x(x), self.y(c))
                check.lineTo(q) if started else check.moveTo(q)
                started = True
            p.setPen(QPen(INK, 1.0 * s, Qt.PenStyle.DotLine))
            p.drawPath(check)
        x = self.x(min(za, ZA_MAX))
        p.setPen(QPen(INK, 1.2 * s))
        p.drawLine(QPointF(x, a.top()), QPointF(x, self.b.bottom()))
        unit = za * za / 2.0
        for level in r["levels"]:
            if level["dirac"] is None or za > ZA_MAX:
                continue
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(J_COLOURS[level["j"]])
            p.drawEllipse(QPointF(x, self.y(level["dirac"] / unit)), 5 * s, 5 * s)
        if r["ground"] is not None and za > 0.9:
            p.setPen(INK)
            p.drawText(QPointF(self.x(0.62), self.y(-1.95)), "at Zα = 1, E(1s) = 0: the 1s level binds all of mc²")
        self.legend(p)

    def legend(self, p):
        """The key, outside both panels: under the ladder's note."""
        s = self.s
        left, top = self.ladder.left(), self.b.top() + 10 * s
        dash = QPen(GREY, 1.4 * s, Qt.PenStyle.DashLine)
        rows = [(QPen(J_COLOURS[0.5], 2.6 * s), "Dirac, j = 1/2, solved"), (QPen(J_COLOURS[1.5], 2.6 * s),
                "Dirac, j = 3/2, solved"), (QPen(J_COLOURS[2.5], 2.6 * s), "Dirac, j = 5/2, solved"),
                (QPen(INK, 1.2 * s, Qt.PenStyle.DotLine), "Dirac's closed form (the check)"), (dash, "Bohr")]
        p.setFont(_font(17 * s))
        for i, (pen, text) in enumerate(rows):
            yy = top + 27 * i * s
            p.setPen(pen)
            p.drawLine(QPointF(left, yy), QPointF(left + 40 * s, yy))
            p.setPen(INK)
            p.drawText(QPointF(left + 52 * s, yy + 6 * s), text)
        yy = top + 27 * len(rows) * s
        p.fillRect(QRectF(left, yy - 8 * s, 40 * s, 16 * s), SHADE)
        p.setPen(INK)
        p.drawText(QRectF(left + 52 * s, yy - 11 * s, 400 * s, 60 * s), Qt.TextFlag.TextWordWrap,
                   "Zα ≥ 1: no regular solution at a point nucleus for j = 1/2; the solver refuses (A16b.5)")

    def panel_b(self, p, r):
        s, b = self.s, self.b
        self.axes_x(p, b, True)
        p.setFont(_font(17 * s))
        p.setPen(INK)
        p.drawText(QRectF(b.left(), b.bottom() + 34 * s, b.width(), 26 * s), Qt.AlignmentFlag.AlignCenter, "Zα")
        for lg in (-10, -5, 0):
            y = self.yb(10.0**lg)
            p.setPen(QPen(INK, 1.2 * s))
            p.drawLine(QPointF(b.left() - 7 * s, y), QPointF(b.left(), y))
            p.drawText(QRectF(b.left() - 90 * s, y - 12 * s, 76 * s, 24 * s), Qt.AlignmentFlag.AlignRight
                       | Qt.AlignmentFlag.AlignVCenter, "1" if lg == 0 else f"10{str(lg).translate(SUPERSCRIPT)}")
        p.drawText(QPointF(b.left() + 10 * s, b.top() + 20 * s), "(b)")
        p.drawText(QPointF(b.left(), b.top() - 14 * s), "the n = 2 doublet, 2p₃/₂ − 2p₁/₂, over mc²; solved "
                   f"against the closed form, at most {_sci(self.worst_doublet, 2)} apart")
        for which, pen in ((1, QPen(INK, 2.2 * s)), (2, QPen(GREY, 1.6 * s, Qt.PenStyle.DashLine)),
                           (3, QPen(INK, 1.0 * s, Qt.PenStyle.DotLine))):
            path, started = QPainterPath(), False
            for row in self.doublets:
                v = row[which]
                if v is None or v <= 0:
                    break
                q = QPointF(self.x(row[0]), self.yb(v))
                path.lineTo(q) if started else path.moveTo(q)
                started = True
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
        p.setPen(INK)
        p.drawText(QPointF(self.x(0.42), b.bottom() - 46 * s), "Dirac, solved (solid; the check dotted)")
        p.setPen(GREY)
        p.drawText(QPointF(self.x(0.42), b.bottom() - 20 * s), "leading term (Zα)⁴/32 (dashed)")
        if r["splitting"] is not None and r["z_alpha"] <= ZA_MAX:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(INK)
            p.drawEllipse(QPointF(self.x(r["z_alpha"]), self.yb(r["splitting"])), 5 * s, 5 * s)
            p.setPen(INK)
            p.drawText(QPointF(self.x(r["z_alpha"]) + 12 * s, self.yb(r["splitting"]) + 26 * s),
                       f"{_sci(r['splitting'], 4)} mc² = {_sci(r['splitting'] * r['rest_ev'], 4)} eV")

    def panel_ladder(self, p, r):
        s, box = self.s, self.ladder
        za = r["z_alpha"]
        unit = za * za / 2.0
        p.setFont(_font(17 * s))
        p.setPen(INK)
        p.drawText(QPointF(box.left(), box.top() - 12 * s), f"the ladder at Zα = {za:.4g}")
        col = box.width() / 3.0
        for n in (1, 2, 3):
            x0 = box.left() + (n - 1) * col + 14 * s
            x1 = x0 + col - 28 * s
            p.setPen(INK)
            p.drawText(QRectF(x0, box.bottom() + 10 * s, x1 - x0, 24 * s), Qt.AlignmentFlag.AlignCenter, f"n = {n}")
            p.setPen(QPen(GREY, 1.6 * s, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(x0, self.y(-1.0 / n**2)), QPointF(x1, self.y(-1.0 / n**2)))
            levels = [lv for lv in r["levels"] if lv["n"] == n]
            for i, lv in enumerate(levels):
                width = (x1 - x0) / max(1, len(levels))
                a0, a1 = x0 + i * width + 3 * s, x0 + (i + 1) * width - 3 * s
                if lv["dirac"] is None:
                    yy = self.y(-1.0 / n**2)
                    p.setPen(QPen(QColor(180, 30, 30), 2.0 * s))
                    m = 0.5 * (a0 + a1)
                    p.drawLine(QPointF(m - 7 * s, yy - 7 * s), QPointF(m + 7 * s, yy + 7 * s))
                    p.drawLine(QPointF(m - 7 * s, yy + 7 * s), QPointF(m + 7 * s, yy - 7 * s))
                    continue
                p.setPen(QPen(J_COLOURS[lv["j"]], 4.0 * s))
                p.drawLine(QPointF(a0, self.y(lv["dirac"] / unit)), QPointF(a1, self.y(lv["dirac"] / unit)))
        p.setPen(QPen(INK, 1.2 * s))
        p.drawLine(QPointF(box.left(), box.bottom()), QPointF(box.right(), box.bottom()))
        p.setPen(GREY)
        p.drawText(QPointF(box.left(), box.bottom() + 58 * s), "same vertical axis as (a); × a level refused")

    def title_card(self, p, alpha):
        s, w, h = self.s, self.width, self.height
        head, _, tail = self.title.partition(":")
        p.save()
        p.setOpacity(alpha)
        p.fillRect(QRectF(0, 0, w, h), PAPER)
        p.setPen(INK)
        p.setFont(_font(64 * s, QFont.Weight.Light))
        p.drawText(QRectF(0, 0.38 * h, w, 90 * s), Qt.AlignmentFlag.AlignCenter, head.strip())
        p.setFont(_font(28 * s, QFont.Weight.Light))
        p.setPen(GREY)
        p.drawText(QRectF(0, 0.38 * h + 100 * s, w, 50 * s), Qt.AlignmentFlag.AlignCenter, tail.strip())
        p.restore()

    def caption(self, p, text, alpha):
        if not text or alpha <= 0.0:
            return
        s, w, h = self.s, self.width, self.height
        p.save()
        p.setOpacity(min(1.0, alpha))
        size = 30 * s
        rect = QRectF(0.08 * w, h - 112 * s, 0.84 * w, 90 * s)
        if "$" in text:
            math_text.draw_centred(p, text, size, _font(size), rect, INK)
        else:
            p.setFont(_font(size))
            p.setPen(INK)
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, text)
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
    space = LevelsFilm(atoms, film, log=log, cache=out / "ladders.json")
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
                f"{r['ground']} (closed form {r['ground_closed']}), doublet {r['splitting']} (closed form "
                f"{r['splitting_closed']}, leading {r['splitting_leading']})"
                + (f", refused: {r['refused']}" if r["refused"] else ""))
    dive, at_one = atom_world.finite_nucleus_dive()
    log(f"the same solver in a uniformly charged sphere of the proton's rms radius {atom_world.PROTON_RMS_RADIUS_FM} fm: "
        f"E(1s) = {at_one:.4f} mc^2 at Z alpha = 1, and the 1s level reaches -mc^2 at Z alpha = {dive:.4f}")
    result = render(atoms, film, out, log=log)
    result.update({"clock": 0.0, "scene": scene, "checks": {}})
    return result
