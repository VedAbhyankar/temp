"""The drawing pieces of the space layout (viz/film/space.py): a wire, its charges and a test charge in 3D, drawn
by render3d.py and finished with captions and readouts in the film theme.

Everything drawn is read from plain data space.py hands over: the charges' places at a time of either frame
(simulation/observables/wire_readings.py, lab_picture and rest_picture), the test charge's path, the field lines traced through
the run's summed field, and the frame check's numbers with their ranges. This module computes no physics. A scene
unit is the wire's spacing (UM scene units per metre, set by space.py).

These are pictures: the glow, the bloom, the ground grid and its stars, the dashes that run along the field lines
(they show the field's direction; nothing moves along them), and the spheres' sizes (a point charge has none).
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen

from viz.film import render3d, theme

UM = 1e6  # scene units per metre
ION = (1.0, 0.50, 0.18)
ELECTRON = (0.22, 0.62, 1.0)
MUON = (0.86, 0.58, 1.0)
B_LINE = (0.42, 0.48, 1.0)
E_LINE = (1.0, 0.56, 0.22)
FORCE = (1.0, 0.82, 0.32)
GROUND = -8.5  # the ground grid's height, µm (a picture)
REACH = 70.0  # charges drawn within this many µm of the camera's target along x
TITLE_SECONDS = 3.2
FADE = 0.8
PALETTE = [(1.0, 0.62, 0.25), (0.35, 0.70, 1.0), (0.55, 1.0, 0.62), (1.0, 0.45, 0.62), (0.80, 0.62, 1.0),
           (1.0, 0.88, 0.40), (0.45, 1.0, 0.95)]


def _platform():
    """The offscreen Qt platform has no OpenGL on macOS: the native one is chosen there before the application is
    made (the renderer draws into its own offscreen surface, and no window opens)."""
    import os
    import sys

    from PySide6.QtGui import QGuiApplication

    if sys.platform == "darwin" and os.environ.get("QT_QPA_PLATFORM") == "offscreen" and not QGuiApplication.instance():
        os.environ["QT_QPA_PLATFORM"] = "cocoa"


def smooth(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3.0 - 2.0 * s)


def ease(a, b, s):
    s = smooth(s)
    return tuple(x + s * (y - x) for x, y in zip(a, b))


def mix(a, b, s):
    return a + (b - a) * smooth(s)


def orbit(target, radius, azimuth, elevation):
    """An eye on a sphere about `target`: azimuth from +z toward +x, elevation above the horizon, in degrees."""
    a, e = math.radians(azimuth), math.radians(elevation)
    return (target[0] + radius * math.cos(e) * math.sin(a), target[1] + radius * math.sin(e),
            target[2] + radius * math.cos(e) * math.cos(a))  # fmt: skip


def _um(p):
    return (p[0] * UM, p[1] * UM, p[2] * UM)


# --- the 3D picture ------------------------------------------------------------------------------------------------


def spheres_of(picture, centre_x, scale=1.0, muon_glow=3.5, glow=True):
    """The charges as spheres: ions, electrons and the muon, within REACH of centre_x. glow=False uses flat lighting."""
    found = []
    if not glow:
        return [(*q[:7], 0.0) for q in spheres_of(picture, centre_x, scale, muon_glow, True)]
    for x, y, z in picture["ions"]:
        if abs(x * UM - centre_x) < REACH:
            found.append((x * UM, y * UM, z * UM, 0.16 * scale, *ION, 0.45))
    for x, y, z in picture["electrons"]:
        if abs(x * UM - centre_x) < REACH:
            found.append((x * UM, y * UM, z * UM, 0.085 * scale, *ELECTRON, 1.5))
    mx, my, mz = _um(picture["charge"])
    found.append((mx, my, mz, 0.26 * scale, *MUON, muon_glow))
    return found


def morph_picture(a, b, s):
    """Two pictures of one lattice in two frames, blended: each charge slides from its place in a to its place in b."""
    s = smooth(s)

    def blend(p, q):
        return [(x + s * (u - x), y + s * (v - y), z + s * (w - z)) for (x, y, z), (u, v, w) in zip(p, q)]

    return {"ions": blend(a["ions"], b["ions"]), "electrons": blend(a["electrons"], b["electrons"]),
            "charge": ease(a["charge"], b["charge"], s), "trail": [ease(a["charge"], b["charge"], s)]}  # fmt: skip


def trail_ribbon(trail, width=0.07, colour=MUON, strength=1.0):
    """The muon's path so far: a ribbon brightest at the muon, fading back along the path."""
    places = [_um(p) for p in trail]
    if len(places) < 2:
        return []
    step = max(1, len(places) // 400)
    places = places[::step] + ([places[-1]] if (len(places) - 1) % step else [])
    n = len(places)
    return [[(p, width * (0.4 + 0.6 * k / (n - 1)), (*colour, strength * (0.15 + 0.85 * (k / (n - 1)) ** 1.5)))
             for k, p in enumerate(places)]]  # fmt: skip


def line_ribbons(lines, colour, phase, width=0.035, strength=1.0, dash=7.0, fade=None):
    """Field lines as ribbons with dashes that run along them at `phase` (the field's direction, a picture)."""
    found = []
    for line in lines:
        pts = [_um(p) for p in line]
        n = len(pts)
        ribbon = []
        for k, p in enumerate(pts):
            wave = 0.5 + 0.5 * math.cos(2.0 * math.pi * (k / dash - phase))
            alpha = strength * (0.28 + 0.72 * wave ** 3)
            if fade is not None:
                alpha *= fade(k / max(n - 1, 1), p)
            ribbon.append((p, width, (*colour, alpha)))
        found.append(ribbon)
    return found


def arrow(start, end, colour=FORCE, width=0.055, strength=1.1):
    """An arrow from start to end (µm) as ribbons: a shaft and a head of two strokes."""
    d = [b - a for a, b in zip(start, end)]
    length = math.sqrt(sum(x * x for x in d))
    if length < 1e-9:
        return []
    u = [x / length for x in d]
    side = (-u[1], u[0], 0.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)
    head = 0.28 * length
    back = [e - head * x for e, x in zip(end, u)]
    left = tuple(b + 0.55 * head * s for b, s in zip(back, side))
    right = tuple(b - 0.55 * head * s for b, s in zip(back, side))
    c = (*colour, strength)
    return [[(tuple(start), width, c), (tuple(end), width, c)], [(left, width, c), (tuple(end), width * 0.6, c)],
            [(right, width, c), (tuple(end), width * 0.6, c)]]  # fmt: skip


# --- the overlays --------------------------------------------------------------------------------------------------


def _font(pixels, weight=QFont.Weight.Normal, mono=False):
    font = QFont(theme.READOUT_FACE if mono else theme.CAPTION_FACE)
    font.setPixelSize(max(1, round(pixels)))
    font.setWeight(weight)
    return font


def caption(painter, width, height, text, alpha):
    """A caption low in the frame, light on a soft dark band."""
    if not text or alpha <= 0.0:
        return
    s = height / 1080.0
    painter.save()
    painter.setOpacity(min(1.0, alpha))
    band = QLinearGradient(0.0, height - 230 * s, 0.0, height)
    band.setColorAt(0.0, QColor(0, 0, 0, 0))
    band.setColorAt(1.0, QColor(0, 0, 0, 150))
    painter.fillRect(QRectF(0, height - 230 * s, width, 230 * s), band)
    size = 38 * s * (1.0 if width > 1.4 * height else 0.78)  # a half frame of a split film: a smaller hand
    painter.setFont(_font(size, QFont.Weight.Light))
    rect = QRectF(0.08 * width, height - 150 * s, 0.84 * width, 90 * s)
    if "$" in text:  # a formula between dollar signs is set as mathematics (viz/film/math_text.py)
        from viz.film import math_text

        math_text.draw_centred(painter, text, size, _font(size, QFont.Weight.Light), rect, QColor(240, 242, 248),
                               QColor(0, 0, 0, 160))  # fmt: skip
        painter.restore()
        return
    painter.setPen(QColor(0, 0, 0, 160))
    painter.drawText(rect.translated(0, 2 * s), Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, text)
    painter.setPen(QColor(240, 242, 248))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, text)
    painter.restore()


def badge(painter, x, y, s, title, colour, lines, alpha=1.0):
    """A frame's badge: its name in capitals with a coloured bar, and readout lines under it."""
    painter.save()
    painter.setOpacity(alpha)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(*(round(255 * c) for c in colour)))
    painter.drawRect(QRectF(x, y + 4 * s, 5 * s, 30 * s))
    painter.setFont(_font(28 * s, QFont.Weight.DemiBold))
    painter.setPen(QColor(244, 246, 250))
    painter.drawText(QPointF(x + 18 * s, y + 30 * s), title)
    painter.setFont(_font(19 * s, mono=True))
    for k, line in enumerate(lines):
        painter.setPen(QColor(200, 206, 220) if k else QColor(225, 230, 240))
        painter.drawText(QPointF(x + 18 * s, y + 66 * s + k * 29 * s), line)
    painter.restore()


def label(painter, at, text, s, colour=(220, 226, 238), offset=(30, -40), alpha=1.0):
    """A label with a thin leader line to a projected place `at` (pixels)."""
    if at is None or alpha <= 0.0:
        return
    painter.save()
    painter.setOpacity(alpha)
    x, y = at[0], at[1]
    tx, ty = x + offset[0] * s, y + offset[1] * s
    painter.setPen(QPen(QColor(*colour, 170), 1.4 * s))
    painter.drawLine(QPointF(x, y), QPointF(tx, ty))
    painter.setFont(_font(21 * s))
    painter.setPen(QColor(*colour))
    painter.drawText(QPointF(tx + (6 * s if offset[0] >= 0 else -6 * s - painter.fontMetrics().horizontalAdvance(text)),
                             ty + 7 * s), text)  # fmt: skip
    painter.restore()


def bracket(painter, a, b, text, s, colour, alpha=1.0, below=True):
    """A dimension line between two projected places, with its text."""
    if a is None or b is None or alpha <= 0.0:
        return
    painter.save()
    painter.setOpacity(alpha)
    off = 26 * s if below else -26 * s
    pa, pb = QPointF(a[0], a[1] + off), QPointF(b[0], b[1] + off)
    painter.setPen(QPen(QColor(*colour), 2.0 * s))
    painter.drawLine(pa, pb)
    for p in (pa, pb):
        painter.drawLine(QPointF(p.x(), p.y() - 7 * s), QPointF(p.x(), p.y() + 7 * s))
    painter.setFont(_font(20 * s, mono=True))
    w = painter.fontMetrics().horizontalAdvance(text)
    mid = QPointF(0.5 * (pa.x() + pb.x()) - 0.5 * w, pa.y() + (34 * s if below else -18 * s))
    chip = QRectF(mid.x() - 10 * s, mid.y() - 21 * s, w + 20 * s, 29 * s)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(6, 8, 18, 200))
    painter.drawRoundedRect(chip, 6 * s, 6 * s)
    painter.setPen(QColor(*colour))
    painter.drawText(mid, text)
    painter.restore()


def panel(painter, rect, rows, s, alpha=1.0, title=None):
    """A translucent table: rows of cells, the first row a header."""
    painter.save()
    painter.setOpacity(alpha)
    painter.setPen(QPen(QColor(255, 255, 255, 40), 1.0 * s))
    painter.setBrush(QColor(8, 10, 22, 205))
    painter.drawRoundedRect(rect, 14 * s, 14 * s)
    y = rect.top() + 46 * s
    if title:
        painter.setFont(_font(26 * s, QFont.Weight.DemiBold))
        painter.setPen(QColor(244, 246, 250))
        painter.drawText(QPointF(rect.left() + 30 * s, y), title)
        y += 44 * s
    columns = [rect.left() + 30 * s, rect.left() + 0.33 * rect.width(), rect.left() + 0.64 * rect.width()]
    for k, row in enumerate(rows):
        for j, cell in enumerate(row):
            painter.setFont(_font(20 * s, QFont.Weight.DemiBold if k == 0 else QFont.Weight.Normal, mono=j > 0))
            painter.setPen(QColor(150, 160, 185) if k == 0 else QColor(228, 232, 242))
            painter.drawText(QPointF(columns[j], y), cell)
        y += 36 * s
    painter.restore()


def title_card(painter, width, height, title, subtitle, alpha):
    s = height / 1080.0
    painter.save()
    painter.setOpacity(alpha)
    shade = QLinearGradient(0.0, 0.26 * height, 0.0, 0.62 * height)
    for stop, a in ((0.0, 0), (0.3, 150), (0.7, 150), (1.0, 0)):
        shade.setColorAt(stop, QColor(2, 3, 10, a))
    painter.fillRect(QRectF(0, 0.26 * height, width, 0.36 * height), shade)
    painter.setFont(_font(84 * s, QFont.Weight.Light))
    painter.setPen(QColor(246, 247, 252))
    painter.drawText(QRectF(0, 0.36 * height, width, 110 * s), Qt.AlignmentFlag.AlignCenter, title)
    painter.setFont(_font(30 * s, QFont.Weight.Light))
    painter.setPen(QColor(190, 198, 222))
    painter.drawText(QRectF(0, 0.36 * height + 120 * s, width, 50 * s), Qt.AlignmentFlag.AlignCenter, subtitle)
    painter.restore()


def sci(value, digits=4, unit=""):
    """A number as a × 10^n with a true minus sign, for the screen."""
    if value == 0.0:
        return f"0 {unit}".strip()
    exponent = math.floor(math.log10(abs(value)))
    mantissa = value / 10.0**exponent
    text = f"{mantissa:.{digits - 1}f}"
    if exponent == 0:
        body = text
    else:
        sup = str(exponent).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
        body = f"{text} × 10{sup}"
    return (body + (" " + unit if unit else "")).replace("-", "−")


def divider(painter, width, height, s):
    painter.save()
    painter.setPen(QPen(QColor(255, 255, 255, 90), 2.0 * s))
    painter.drawLine(QPointF(0.5 * width, 0), QPointF(0.5 * width, height))
    painter.restore()


def path_of(points):
    path = QPainterPath()
    for k, p in enumerate(points):
        if k == 0:
            path.moveTo(QPointF(*p))
        else:
            path.lineTo(QPointF(*p))
    return path
