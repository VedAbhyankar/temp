"""Reusable 3D OpenGL 4.1 field-surface and hybrid cinema renderer (`layout "field3d"`).

Converts live pure-Python solver grids, discrete chains, and N-body trajectories into lit
3D heightfield triangle meshes, instanced spheres, glowing additive ribbons, camera orbits,
and crisp typographic HUD/inset overlays through `viz/film/render3d.py`.

Drawing only: imports stdlib, PySide6, and `viz/film/` siblings (zero imports from
`mathematics/` or `physics/`, zero identifiers named for microscopic bodies).
"""

from __future__ import annotations

from array import array
import colorsys
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen

from viz.film import render3d, theme
from viz.film.wire_film import _font, caption, orbit, smooth

NOTES = (
    "The field3d layout renders live 2D/3D solver grids as lit OpenGL 4.1 heightfield meshes "
    "with orbiting cameras, instanced spheres, additive ribbons, and synchronized HUD insets.",
)


def diverging_rgb01(val: float) -> tuple[float, float, float]:
    """Map normalized signed value in [-1, 1] to linear HDR RGB for dark-ground 3D waves.

    Zero maps to deep midnight sapphire so crests (ember crimson -> warm gold) and troughs
    (deep ocean teal -> vibrant electric cyan) remain vividly saturated after ACES + gamma.
    """
    v = max(-1.0, min(1.0, val))
    if v >= 0.0:
        r = 0.012 + 0.92 * (v ** 0.88)
        g = 0.026 + 0.44 * (v ** 1.35)
        b = 0.082 * ((1.0 - v) ** 1.2) + 0.04 * (v ** 2.2)
        return min(1.0, r), min(1.0, g), min(1.0, b)
    a = -v
    r = 0.012 * (1.0 - a) + 0.02 * (a ** 1.8)
    g = 0.026 + 0.54 * (a ** 0.92)
    b = 0.082 + 0.82 * (a ** 0.78)
    return min(1.0, r), min(1.0, g), min(1.0, b)


def phase_rgb01(phase_rad: float, mag01: float) -> tuple[float, float, float]:
    """Map cyclic quantum phase angle and normalized amplitude to vivid linear RGB."""
    hue = (phase_rad / (2.0 * math.pi)) % 1.0
    sat = 0.82 - 0.18 * (mag01 ** 2)
    val = 0.16 + 0.84 * (mag01 ** 0.62)
    return colorsys.hsv_to_rgb(hue, sat, val)


def heightfield_mesh(
    nx: int,
    ny: int,
    heights: list[float],
    colors: list[tuple[float, float, float]],
    *,
    x_span: float = 16.0,
    z_span: float = 16.0,
    y_offset: float = 0.0,
    glows: list[float] | None = None,
    glow_default: float = 0.22,
    upsample: int = 1,
) -> array:
    """Build a lit triangle mesh (`array('f')`, 10 floats/vertex) from an `nx x ny` grid.

    Optional bilinear `upsample` (2 or 3) produces silky smooth OpenGL surfaces from coarse
    pure-Python solver grids without altering the underlying computed physics.
    """
    if nx < 2 or ny < 2 or len(heights) < nx * ny or len(colors) < nx * ny:
        return array("f")

    if upsample > 1:
        unx = (nx - 1) * upsample + 1
        uny = (ny - 1) * upsample + 1
        u_h: list[float] = []
        u_c: list[tuple[float, float, float]] = []
        u_g: list[float] | None = [] if glows is not None else None
        for j in range(uny):
            fy = (j / (uny - 1)) * (ny - 1)
            j0 = min(ny - 2, int(fy))
            ty = fy - j0
            for i in range(unx):
                fx = (i / (unx - 1)) * (nx - 1)
                i0 = min(nx - 2, int(fx))
                tx = fx - i0
                k00 = j0 * nx + i0
                k10 = k00 + 1
                k01 = k00 + nx
                k11 = k01 + 1
                w00 = (1.0 - tx) * (1.0 - ty)
                w10 = tx * (1.0 - ty)
                w01 = (1.0 - tx) * ty
                w11 = tx * ty
                u_h.append(w00 * heights[k00] + w10 * heights[k10] + w01 * heights[k01] + w11 * heights[k11])
                c00, c10, c01, c11 = colors[k00], colors[k10], colors[k01], colors[k11]
                u_c.append(
                    (
                        w00 * c00[0] + w10 * c10[0] + w01 * c01[0] + w11 * c11[0],
                        w00 * c00[1] + w10 * c10[1] + w01 * c01[1] + w11 * c11[1],
                        w00 * c00[2] + w10 * c10[2] + w01 * c01[2] + w11 * c11[2],
                    )
                )
                if u_g is not None and glows is not None:
                    u_g.append(w00 * glows[k00] + w10 * glows[k10] + w01 * glows[k01] + w11 * glows[k11])
        nx, ny, heights, colors, glows = unx, uny, u_h, u_c, u_g

    dx = x_span / (nx - 1)
    dz = z_span / (ny - 1)
    x0 = -0.5 * x_span
    z0 = -0.5 * z_span

    # Precompute vertex positions and finite-difference normals
    verts: list[tuple[float, float, float]] = []
    norms: list[tuple[float, float, float]] = []
    for j in range(ny):
        z = z0 + j * dz
        jm = max(0, j - 1)
        jp = min(ny - 1, j + 1)
        dz_span = max(dz * (jp - jm), 1e-9)
        for i in range(nx):
            x = x0 + i * dx
            k = j * nx + i
            verts.append((x, y_offset + heights[k], z))
            im = max(0, i - 1)
            ip = min(nx - 1, i + 1)
            dx_span = max(dx * (ip - im), 1e-9)
            dhdx = (heights[j * nx + ip] - heights[j * nx + im]) / dx_span
            dhdz = (heights[jp * nx + i] - heights[jm * nx + i]) / dz_span
            nx_v, ny_v, nz_v = -dhdx, 1.0, -dhdz
            ln = math.sqrt(nx_v * nx_v + ny_v * ny_v + nz_v * nz_v)
            norms.append((nx_v / ln, ny_v / ln, nz_v / ln))

    out = array("f")
    for j in range(ny - 1):
        row = j * nx
        for i in range(nx - 1):
            a = row + i
            b = a + 1
            c = a + nx
            d = c + 1
            for idx in (a, c, b, b, c, d):
                p = verts[idx]
                n = norms[idx]
                col = colors[idx]
                glw = glows[idx] if glows is not None else glow_default
                out.extend((p[0], p[1], p[2], n[0], n[1], n[2], col[0], col[1], col[2], glw))
    return out


def extruded_obstacle_mesh(
    nx: int,
    ny: int,
    solid: list[int] | list[bool],
    *,
    x_span: float = 16.0,
    z_span: float = 16.0,
    y_base: float = -1.1,
    y_top: float = 1.55,
    top_col: tuple[float, float, float] = (0.14, 0.17, 0.23),
    wall_col: tuple[float, float, float] = (0.055, 0.072, 0.105),
) -> array:
    """Build a crisp 3D extruded solid mesh (machined titanium cap + vertical sidewalls) from a solid mask."""
    out = array("f")
    if nx < 2 or ny < 2 or not solid or len(solid) < nx * ny:
        return out
    dx = x_span / max(1, nx - 1)
    dz = z_span / max(1, ny - 1)
    x0 = -0.5 * x_span
    z0 = -0.5 * z_span
    hx, hz = 0.52 * dx, 0.52 * dz

    def _is_solid(ii: int, jj: int) -> bool:
        if ii < 0 or ii >= nx or jj < 0 or jj >= ny:
            return False
        return bool(solid[jj * nx + ii])

    def _quad(p0, p1, p2, p3, nrm, col, glw):
        for pt in (p0, p1, p2, p0, p2, p3):
            out.extend((pt[0], pt[1], pt[2], nrm[0], nrm[1], nrm[2], col[0], col[1], col[2], glw))

    for j in range(ny):
        cz = z0 + j * dz
        za, zb = cz - hz, cz + hz
        for i in range(nx):
            if not _is_solid(i, j):
                continue
            cx = x0 + i * dx
            xa, xb = cx - hx, cx + hx
            # Top cap
            _quad((xa, y_top, za), (xa, y_top, zb), (xb, y_top, zb), (xb, y_top, za), (0.0, 1.0, 0.0), top_col, 0.10)
            # Exposed sidewalls only
            if not _is_solid(i - 1, j):
                _quad((xa, y_base, za), (xa, y_base, zb), (xa, y_top, zb), (xa, y_top, za), (-1.0, 0.0, 0.0), wall_col, 0.06)
            if not _is_solid(i + 1, j):
                _quad((xb, y_base, zb), (xb, y_base, za), (xb, y_top, za), (xb, y_top, zb), (1.0, 0.0, 0.0), wall_col, 0.06)
            if not _is_solid(i, j - 1):
                _quad((xb, y_base, za), (xa, y_base, za), (xa, y_top, za), (xb, y_top, za), (0.0, 0.0, -1.0), wall_col, 0.06)
            if not _is_solid(i, j + 1):
                _quad((xa, y_base, zb), (xb, y_base, zb), (xb, y_top, zb), (xa, y_top, zb), (0.0, 0.0, 1.0), wall_col, 0.06)
    return out


def wireframe_ribbons(
    nx: int,
    ny: int,
    heights: list[float],
    *,
    x_span: float = 16.0,
    z_span: float = 16.0,
    y_offset: float = 0.04,
    stride: int = 3,
    width: float = 0.025,
    colour: tuple[float, float, float] = (0.35, 0.72, 1.0),
    alpha: float = 0.25,
) -> list[list[tuple[tuple[float, float, float], float, tuple[float, float, float, float]]]]:
    """Build subtle luminous contour ribbons along grid lines over a heightfield mesh."""
    if nx < 2 or ny < 2:
        return []
    dx = x_span / (nx - 1)
    dz = z_span / (ny - 1)
    x0 = -0.5 * x_span
    z0 = -0.5 * z_span
    rgba = (colour[0], colour[1], colour[2], alpha)
    out = []
    for j in range(0, ny, max(1, stride)):
        z = z0 + j * dz
        out.append([((x0 + i * dx, y_offset + heights[j * nx + i], z), width, rgba) for i in range(nx)])
    for i in range(0, nx, max(1, stride)):
        x = x0 + i * dx
        out.append([((x, y_offset + heights[j * nx + i], z0 + j * dz), width, rgba) for j in range(ny)])
    return out


def draw_hud_header(
    painter: QPainter,
    width: int,
    height: int,
    act_tag: str,
    title: str,
    subtitle: str,
    telemetry: list[tuple[str, str]],
    *,
    alpha: float = 1.0,
) -> None:
    """Paint crisp translucent act header and monospace physics telemetry strip."""
    if alpha <= 0.0:
        return
    s = height / 1080.0
    painter.save()
    painter.setOpacity(min(1.0, alpha))

    # Top vignette for crisp readability
    top_band = QLinearGradient(0.0, 0.0, 0.0, 175.0 * s)
    top_band.setColorAt(0.0, QColor(4, 7, 15, 210))
    top_band.setColorAt(1.0, QColor(4, 7, 15, 0))
    painter.fillRect(QRectF(0.0, 0.0, width, 175.0 * s), top_band)

    # Act pill
    pill_rect = QRectF(48 * s, 32 * s, 240 * s, 30 * s)
    painter.setPen(QPen(QColor(56, 189, 248, 210), 1.5 * s))
    painter.setBrush(QColor(14, 116, 144, 95))
    painter.drawRoundedRect(pill_rect, 15 * s, 15 * s)
    painter.setPen(QColor(186, 230, 253))
    painter.setFont(_font(14 * s, weight=theme.sans(14).weight(), mono=True))
    painter.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, act_tag)

    # Title + subtitle
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QColor(244, 247, 252))
    painter.setFont(theme.sans(38 * s, weight=theme.QFont.Weight.DemiBold))
    painter.drawText(QRectF(48 * s, 70 * s, width * 0.68, 48 * s), Qt.AlignmentFlag.AlignLeft, title)
    if subtitle:
        painter.setPen(QColor(175, 190, 212))
        painter.setFont(theme.sans(18 * s))
        painter.drawText(QRectF(48 * s, 116 * s, width * 0.68, 28 * s), Qt.AlignmentFlag.AlignLeft, subtitle)

    # Top-right telemetry card
    if telemetry:
        card_w = 420 * s
        card_h = (22 + 28 * len(telemetry)) * s
        card = QRectF(width - card_w - 46 * s, 32 * s, card_w, card_h)
        painter.setPen(QPen(QColor(148, 163, 184, 95), 1.2 * s))
        painter.setBrush(QColor(8, 13, 25, 200))
        painter.drawRoundedRect(card, 12 * s, 12 * s)
        painter.setFont(_font(15 * s, mono=True))
        for idx, (k, v) in enumerate(telemetry):
            y = card.top() + (16 + idx * 28) * s
            painter.setPen(QColor(148, 163, 184))
            painter.drawText(QRectF(card.left() + 18 * s, y, 165 * s, 24 * s), Qt.AlignmentFlag.AlignLeft, k)
            painter.setPen(QColor(248, 250, 252))
            painter.drawText(
                QRectF(card.left() + 180 * s, y, card_w - 200 * s, 24 * s),
                Qt.AlignmentFlag.AlignRight,
                v,
            )
    painter.restore()


def draw_bloch_inset(
    painter: QPainter,
    rect: QRectF,
    bloch_history: list[tuple[float, float, float]],
    purity_hist: list[float],
    s: float,
) -> None:
    """Draw a dark-glass Bloch-sphere projection with live trajectory and purity sparkline."""
    painter.save()
    painter.setPen(QPen(QColor(148, 163, 184, 110), 1.2 * s))
    painter.setBrush(QColor(8, 13, 25, 205))
    painter.drawRoundedRect(rect, 12 * s, 12 * s)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    painter.setPen(QColor(203, 213, 225))
    painter.setFont(_font(14 * s, mono=True))
    painter.drawText(QRectF(rect.left() + 14 * s, rect.top() + 10 * s, rect.width() - 28 * s, 22 * s),
                     Qt.AlignmentFlag.AlignLeft, "GKSL LINDBLAD BLOCH SPHERE")

    cx = rect.left() + rect.width() * 0.5
    cy = rect.top() + rect.height() * 0.44
    rad = min(rect.width() * 0.31, rect.height() * 0.28)
    painter.setPen(QPen(QColor(148, 163, 184, 120), 1.4 * s))
    painter.drawEllipse(QPointF(cx, cy), rad, rad)
    painter.setPen(QPen(QColor(100, 116, 139, 100), 1.0 * s, Qt.PenStyle.DashLine))
    painter.drawEllipse(QPointF(cx, cy), rad, rad * 0.32)
    painter.drawLine(QPointF(cx, cy - rad), QPointF(cx, cy + rad))

    def proj(v: tuple[float, float, float]) -> QPointF:
        bx, by, bz = v
        return QPointF(cx + (0.85 * by - 0.50 * bx) * rad, cy - bz * rad + (0.28 * bx + 0.16 * by) * rad)

    if len(bloch_history) >= 2:
        path = QPainterPath(proj(bloch_history[0]))
        for pt in bloch_history[1:]:
            path.lineTo(proj(pt))
        painter.setPen(QPen(QColor(56, 189, 248, 220), 2.2 * s))
        painter.drawPath(path)
    if bloch_history:
        tip = proj(bloch_history[-1])
        painter.setPen(QPen(QColor(251, 191, 36), 2.6 * s))
        painter.drawLine(QPointF(cx, cy), tip)
        painter.setBrush(QColor(251, 191, 36))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(tip, 5.0 * s, 5.0 * s)

    # Purity strip at bottom of inset
    strip = QRectF(rect.left() + 18 * s, rect.bottom() - 62 * s, rect.width() - 36 * s, 40 * s)
    painter.setBrush(QColor(15, 23, 42, 190))
    painter.setPen(QPen(QColor(148, 163, 184, 80), 1.0 * s))
    painter.drawRect(strip)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if len(purity_hist) >= 2:
        pp = QPainterPath()
        for k, pv in enumerate(purity_hist):
            px = strip.left() + strip.width() * k / max(1, len(purity_hist) - 1)
            py = strip.bottom() - strip.height() * max(0.0, min(1.0, (pv - 0.45) / 0.58))
            if k == 0:
                pp.moveTo(px, py)
            else:
                pp.lineTo(px, py)
        painter.setPen(QPen(QColor(52, 211, 153), 2.0 * s))
        painter.drawPath(pp)
    if purity_hist:
        painter.setPen(QColor(167, 243, 208))
        painter.setFont(_font(12 * s, mono=True))
        painter.drawText(
            QRectF(strip.left(), strip.top() - 18 * s, strip.width(), 16 * s),
            Qt.AlignmentFlag.AlignLeft,
            f"Purity Tr(rho^2) = {purity_hist[-1]:.4f}",
        )
    painter.restore()


def draw_curve_inset(
    painter: QPainter,
    rect: QRectF,
    title: str,
    series: list[tuple[str, list[float], QColor]],
    s: float,
    *,
    ylabel: str = "",
) -> None:
    """Draw a sleek translucent curve/oscilloscope inset over a 3D OpenGL frame."""
    painter.save()
    painter.setPen(QPen(QColor(148, 163, 184, 110), 1.2 * s))
    painter.setBrush(QColor(8, 13, 25, 205))
    painter.drawRoundedRect(rect, 12 * s, 12 * s)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QColor(203, 213, 225))
    painter.setFont(_font(13 * s, mono=True))
    painter.drawText(QRectF(rect.left() + 14 * s, rect.top() + 8 * s, rect.width() - 28 * s, 20 * s),
                     Qt.AlignmentFlag.AlignLeft, title)
    plot = QRectF(rect.left() + 16 * s, rect.top() + 34 * s, rect.width() - 32 * s, rect.height() - 48 * s)
    painter.setPen(QPen(QColor(255, 255, 255, 25), 1.0 * s))
    painter.drawLine(QPointF(plot.left(), plot.center().y()), QPointF(plot.right(), plot.center().y()))
    vals = [v for _, ys, _ in series for v in ys if math.isfinite(v)]
    if vals:
        lo, hi = min(vals), max(vals)
        if hi - lo < 1e-12:
            lo -= 1.0
            hi += 1.0
        for _, ys, col in series:
            if len(ys) < 2:
                continue
            path = QPainterPath()
            n = len(ys)
            for i, yv in enumerate(ys):
                px = plot.left() + plot.width() * i / max(1, n - 1)
                py = plot.bottom() - plot.height() * (yv - lo) / (hi - lo)
                if i == 0:
                    path.moveTo(px, py)
                else:
                    path.lineTo(px, py)
            painter.setPen(QPen(col, 2.2 * s))
            painter.drawPath(path)
    if ylabel:
        painter.setPen(QColor(148, 163, 184))
        painter.setFont(_font(11 * s, mono=True))
        painter.drawText(QRectF(plot.left(), rect.bottom() - 18 * s, plot.width(), 16 * s),
                         Qt.AlignmentFlag.AlignRight, ylabel)
    painter.restore()


def draw_phase_inset(
    painter: QPainter,
    rect: QRectF,
    title: str,
    pts_a: list[tuple[float, float]],
    pts_b: list[tuple[float, float]],
    s: float,
    *,
    bend_index: int | None = None,
) -> None:
    """Draw a live 2D phase/orbit inset marking the exact moment of a mid-run bend."""
    painter.save()
    painter.setPen(QPen(QColor(148, 163, 184, 110), 1.2 * s))
    painter.setBrush(QColor(8, 13, 25, 205))
    painter.drawRoundedRect(rect, 12 * s, 12 * s)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QColor(203, 213, 225))
    painter.setFont(_font(13 * s, mono=True))
    painter.drawText(QRectF(rect.left() + 14 * s, rect.top() + 8 * s, rect.width() - 28 * s, 20 * s),
                     Qt.AlignmentFlag.AlignLeft, title)
    plot = QRectF(rect.left() + 16 * s, rect.top() + 34 * s, rect.width() - 32 * s, rect.height() - 48 * s)
    all_pts = pts_a + pts_b
    if len(all_pts) >= 2:
        xs = [p[0] for p in all_pts]
        ys = [p[1] for p in all_pts]
        cx = 0.5 * (min(xs) + max(xs))
        cy = 0.5 * (min(ys) + max(ys))
        span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-6) * 0.58

        def map_pt(p: tuple[float, float]) -> QPointF:
            return QPointF(plot.center().x() + (p[0] - cx) / span * (plot.width() * 0.48),
                           plot.center().y() - (p[1] - cy) / span * (plot.height() * 0.48))

        for pts, col in ((pts_a, QColor(56, 189, 248)), (pts_b, QColor(251, 146, 60))):
            if len(pts) < 2:
                continue
            path = QPainterPath(map_pt(pts[0]))
            for pt in pts[1:]:
                path.lineTo(map_pt(pt))
            painter.setPen(QPen(col, 2.0 * s))
            painter.drawPath(path)
            if bend_index is not None and 0 < bend_index < len(pts):
                bp = map_pt(pts[bend_index])
                painter.setPen(QPen(QColor(244, 63, 94), 2.0 * s))
                painter.setBrush(QColor(244, 63, 94))
                painter.drawEllipse(bp, 4.5 * s, 4.5 * s)
                painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.restore()


def draw_heatmap_inset(
    painter: QPainter,
    rect: QRectF,
    title: str,
    data: list[float],
    nx: int,
    ny: int,
    s: float,
    *,
    signed: bool = False,
) -> None:
    """Draw a compact 2D solver heatmap inset (e.g. Vlasov f(x,v) or Maxwell Ez)."""
    painter.save()
    painter.setPen(QPen(QColor(148, 163, 184, 110), 1.2 * s))
    painter.setBrush(QColor(8, 13, 25, 205))
    painter.drawRoundedRect(rect, 12 * s, 12 * s)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QColor(203, 213, 225))
    painter.setFont(_font(13 * s, mono=True))
    painter.drawText(QRectF(rect.left() + 14 * s, rect.top() + 8 * s, rect.width() - 28 * s, 20 * s),
                     Qt.AlignmentFlag.AlignLeft, title)
    plot = QRectF(rect.left() + 14 * s, rect.top() + 34 * s, rect.width() - 28 * s, rect.height() - 48 * s)
    if nx >= 2 and ny >= 2 and len(data) >= nx * ny:
        peak = max((abs(v) for v in data[: nx * ny]), default=1.0) or 1.0
        img = QImage(nx, ny, QImage.Format.Format_RGB32)
        for j in range(ny):
            py = ny - 1 - j
            row = j * nx
            for i in range(nx):
                val = data[row + i] / peak
                if signed:
                    r, g, b = diverging_rgb01(val)
                else:
                    r, g, b = phase_rgb01(4.2 * (1.0 - max(0.0, min(1.0, val))), max(0.0, min(1.0, val)))
                img.setPixelColor(i, py, QColor(int(255 * r), int(255 * g), int(255 * b)))
        scaled = img.scaled(
            max(1, int(plot.width())),
            max(1, int(plot.height())),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        painter.drawImage(plot.topLeft(), scaled)
        painter.setPen(QPen(QColor(148, 163, 184, 90), 1.0 * s))
        painter.drawRect(plot)
    painter.restore()


def render_field3d_frame(
    renderer: render3d.Renderer,
    *,
    width: int,
    height: int,
    cam_target: tuple[float, float, float],
    cam_radius: float,
    cam_az: float,
    cam_el: float,
    mesh: array | None = None,
    spheres: list[tuple[float, ...]] | None = None,
    ribbons: list | None = None,
    ground: tuple | None = None,
    sky: tuple = ((0.015, 0.024, 0.055), (0.004, 0.007, 0.018)),
    light: dict | None = None,
    exposure: float = 1.2,
    bloom: float = 0.72,
    vignette: float = 0.48,
    fade: float = 1.0,
) -> tuple[QImage, object, object]:
    """Render one HDR OpenGL 4.1 frame via `render3d.Renderer` with ACES filmic tone + bloom."""
    eye = orbit(cam_target, cam_radius, cam_az, cam_el)
    cam = render3d.Camera(eye, cam_target, fov=40.0)
    view, proj = renderer.draw(
        cam,
        spheres or [],
        ribbons=ribbons or (),
        ground=ground,
        sky=sky,
        mesh=mesh,
        light=light,
    )
    img = renderer.finish(
        focus=cam_radius,
        range_=cam_radius * 1.6,
        bokeh=0.0,
        exposure=exposure,
        bloom=bloom,
        vignette=vignette,
        fade=fade,
        physical=False,
    )
    return img, view, proj


def draw(painter, scene, shot, context):
    """Fallback 2D layout wrapper so `LAYOUTS['field3d']` is valid inside `viz/film/layouts.py`."""
    from viz.film import field_cinema

    field_cinema.draw(painter, scene, shot, context)


# --- Declarative `.scene`-driven 3D OpenGL 4.1 HDR cinema recorder --------------------------------------------------

TITLE_SECONDS = 2.0
END_SECONDS = 2.5
_FADE_SECONDS = 0.55


def _lerp_list(a: list[float], b: list[float], w: float) -> list[float]:
    if not a or len(a) != len(b):
        return a if w < 0.5 else b
    om = 1.0 - w
    return [om * x + w * y for x, y in zip(a, b)]


def _interp_snapshots(snaps: list[tuple[float, dict]], t: float) -> tuple[dict, dict, float]:
    """Return `(snap_a, snap_b, frac)` bracketing clock time `t`."""
    if len(snaps) == 1 or t <= snaps[0][0]:
        return snaps[0][1], snaps[0][1], 0.0
    if t >= snaps[-1][0]:
        return snaps[-1][1], snaps[-1][1], 0.0
    lo, hi = 0, len(snaps) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if snaps[mid][0] <= t:
            lo = mid
        else:
            hi = mid
    t0, s0 = snaps[lo]
    t1, s1 = snaps[hi]
    span = t1 - t0
    w = (t - t0) / span if span > 1e-15 else 0.0
    return s0, s1, max(0.0, min(1.0, w))


def _camera_from_shot(shot: dict, u: float) -> tuple[float, float, float, tuple[float, float, float]]:
    """Compute `(radius, azimuth_deg, elevation_deg, target)` from a shot's `view.camera` orbit or smooth default."""
    view = shot.get("view") or {}
    ease_kind = view.get("ease") or "in_out"
    if ease_kind == "in_out":
        ue = smooth(u)
    elif ease_kind == "in":
        ue = u * u
    elif ease_kind == "out":
        ue = 1.0 - (1.0 - u) * (1.0 - u)
    else:
        ue = u
    cams = view.get("camera") or []
    for entry in cams:
        if entry.get("move") == "orbit":
            rad = float(entry.get("radius") or 22.0)
            a0 = math.degrees(float(entry.get("from", -0.7)))
            a1 = math.degrees(float(entry.get("to", 0.85)))
            elev = entry.get("elevation")
            if elev and len(elev) == 2:
                e0, e1 = math.degrees(float(elev[0])), math.degrees(float(elev[1]))
            else:
                e0, e1 = 32.0, 26.0
            around = entry.get("around") or {}
            pt = around.get("point")
            tgt = (float(pt[0]), float(pt[1]), float(pt[2])) if (pt and len(pt) == 3) else (0.0, 0.25, 0.0)
            return rad * 1.24, a0 + (a1 - a0) * ue, (e0 + 4.0) + (e1 - e0) * ue, (tgt[0], tgt[1] - 0.35, tgt[2])
    return 27.5 - 3.0 * math.sin(math.pi * ue), -42.0 + 92.0 * ue, 36.0 - 6.0 * math.sin(math.pi * ue), (0.0, -0.35, 0.0)


def _draw_dark_title_card(size: tuple[int, int], title: str, subtitle: str | None, alpha: float) -> QImage:
    width, height = size
    s = height / 1080.0
    img = theme.blank(width, height, theme.NIGHT)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    # Subtle deep navy radial/linear studio backdrop
    grad = QLinearGradient(0.0, 0.0, 0.0, float(height))
    grad.setColorAt(0.0, QColor(12, 20, 42))
    grad.setColorAt(0.55, QColor(6, 10, 20))
    grad.setColorAt(1.0, QColor(3, 5, 11))
    p.fillRect(QRectF(0, 0, width, height), grad)
    p.setOpacity(max(0.0, min(1.0, alpha)))
    left = 0.095 * width
    pill = QRectF(left, 0.34 * height, 280 * s, 32 * s)
    p.setPen(QPen(QColor(56, 189, 248, 220), 1.5 * s))
    p.setBrush(QColor(14, 116, 144, 80))
    p.drawRoundedRect(pill, 16 * s, 16 * s)
    p.setPen(QColor(186, 230, 253))
    p.setFont(_font(14 * s, mono=True))
    p.drawText(pill, Qt.AlignmentFlag.AlignCenter, "PHYSICS ENGINE  /  3D")
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QColor(244, 247, 252))
    p.setFont(theme.sans(68 * s, weight=theme.QFont.Weight.DemiBold))
    p.drawText(QRectF(left, 0.39 * height, 0.81 * width, 190 * s), Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap, title)
    p.setPen(QPen(QColor(56, 189, 248), 5 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(QPointF(left, 0.60 * height), QPointF(left + 150 * s, 0.60 * height))
    if subtitle:
        p.setPen(QColor(175, 190, 212))
        p.setFont(theme.sans(28 * s))
        p.drawText(QRectF(left, 0.635 * height, 0.72 * width, 120 * s), Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap, subtitle)
    p.end()
    return img


def _draw_dark_end_card(size: tuple[int, int], title: str, t_end: float, metrics: list[tuple[str, str]], alpha: float) -> QImage:
    width, height = size
    s = height / 1080.0
    img = theme.blank(width, height, theme.NIGHT)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    grad = QLinearGradient(0.0, 0.0, 0.0, float(height))
    grad.setColorAt(0.0, QColor(10, 16, 34))
    grad.setColorAt(1.0, QColor(3, 5, 10))
    p.fillRect(QRectF(0, 0, width, height), grad)
    p.setOpacity(max(0.0, min(1.0, alpha)))
    left = 0.095 * width
    p.setPen(QColor(56, 189, 248))
    p.setFont(_font(18 * s, mono=True))
    p.drawText(QPointF(left, 0.25 * height), f"END OF VERIFIED RUN   |   t = {t_end:.5g} s")
    p.setPen(QColor(244, 247, 252))
    p.setFont(theme.sans(50 * s, weight=theme.QFont.Weight.DemiBold))
    p.drawText(QRectF(left, 0.30 * height, 0.81 * width, 100 * s), Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap, title)
    p.setPen(QPen(QColor(148, 163, 184, 90), 1.5 * s))
    p.drawLine(QPointF(left, 0.43 * height), QPointF(width - left, 0.43 * height))
    p.setFont(_font(22 * s, mono=True))
    for idx, (k, v) in enumerate(metrics[:6]):
        y = 0.49 * height + idx * 50 * s
        p.setPen(QColor(148, 163, 184))
        p.drawText(QRectF(left, y, 360 * s, 36 * s), Qt.AlignmentFlag.AlignLeft, k)
        p.setPen(QColor(248, 250, 252))
        p.drawText(QRectF(left + 380 * s, y, 420 * s, 36 * s), Qt.AlignmentFlag.AlignLeft, v)
    p.end()
    return img


def _capture_bssn_slice(spacetime, nx: int = 24, ny: int = 24, extent: float = 3.0) -> list[float]:
    """Sample the live 3+1 BSSN lapse field `alpha(x, y, 0)` on a uniform slice."""
    vals: list[float] = []
    span = max(0.5, float(extent))
    sampler = getattr(spacetime, "value", None) or getattr(spacetime, "field_value", None)
    for j in range(ny):
        y = -span + 2.0 * span * j / max(1, ny - 1)
        for i in range(nx):
            x = -span + 2.0 * span * i / max(1, nx - 1)
            try:
                v = float(sampler("alpha", x, y, 0.0)) if sampler is not None else 1.0
            except Exception:  # noqa: BLE001
                v = 1.0
            vals.append(v if math.isfinite(v) else 1.0)
    return vals


def _capture_snapshot(scene) -> dict:
    """Capture one compact plain-float snapshot from all live general/field solvers on `scene`."""
    gs_map = getattr(scene, "_general_solvers", None) or {}
    snap: dict = {"t": float(getattr(getattr(scene, "time", 0.0), "value", 0.0)), "solvers": {}}
    for name, gs in gs_map.items():
        kind = getattr(gs, "kind", "")
        sol = getattr(gs, "solver", None)
        entry: dict = {"kind": kind}
        if hasattr(gs, "trace") and gs.trace:
            entry["trace_last"] = list(gs.trace[-1])
        if kind == "acoustic_box":
            entry["grid"] = list(sol.pressure_field())
            entry["nx"], entry["ny"] = int(sol.nx), int(sol.ny)
            entry["lx"], entry["ly"] = float(sol.lx), float(sol.ly)
            entry["solid"] = list(sol.solid_mask) if hasattr(sol, "solid_mask") else None
        elif kind == "acoustic_3d":
            entry["grid"] = list(sol.midplane_pressure())
            entry["nx"], entry["ny"] = int(sol.nx), int(sol.ny)
            entry["lx"], entry["ly"] = float(sol.lx), float(sol.ly)
        elif kind == "fluid_box":
            entry["grid"] = [float(v) for v in sol.vorticity()]
            entry["nx"], entry["ny"] = int(sol.nx), int(sol.ny)
            entry["div"] = float(sol.max_divergence()) if hasattr(sol, "max_divergence") else 0.0
            entry["solid"] = [1 if f else 0 for f in sol.solid] if getattr(sol, "solid", None) else None
        elif kind == "maxwell_fdtd":
            entry["grid"] = [float(v) for v in gs._slice()]
            entry["nx"], entry["ny"] = int(sol.nx), int(sol.ny)
            entry["c0"] = float(getattr(sol, "c0", 1.0))
        elif kind == "gpe_field":
            entry["dens"] = [float(v) for v in gs._dens()]
            entry["nx"], entry["ny"], entry["nz"] = int(gs.nx), int(gs.ny), int(gs.nz)
            raw_psi = getattr(getattr(sol, "_linear", sol), "psi", None)
            if raw_psi is not None and len(raw_psi) >= entry["nx"] * max(1, entry["ny"]):
                n_s = entry["nx"] * max(1, entry["ny"])
                entry["phase"] = [math.atan2(z.imag, z.real) for z in list(raw_psi)[:n_s]]
            entry["norm"] = float(sol.norm().value) if hasattr(sol.norm(), "value") else float(sol.norm())
        elif kind == "lindblad_system":
            sx, sy, sz = sol.bloch()
            entry["bloch"] = [float(sx), float(sy), float(sz)]
            entry["purity"] = float(sol.purity())
            entry["entropy"] = float(sol.entropy())
        elif kind == "elastic_solid":
            entry["grid"] = [float(v) for v in sol.speed_field()]
            entry["nx"], entry["ny"] = int(sol.nx), int(sol.ny)
            entry["c_p"], entry["c_s"] = float(sol.c_p), float(sol.c_s)
        elif kind == "plasma_mhd":
            entry["by"] = [float(v) for v in sol.by]
            entry["rho"] = [float(v) for v in sol.rho]
        elif kind == "vlasov_plasma":
            entry["grid"] = [float(v) for v in sol.f]
            entry["nx"], entry["ny"] = int(sol.nx), int(sol.nv)
        elif kind == "dirac_field":
            entry["up"] = [abs(z) ** 2 for z in sol.psi1]
            entry["dn"] = [abs(z) ** 2 for z in sol.psi2]
        elif kind == "bridge":
            bk = getattr(gs, "bridge_kind", "spring_wave")
            entry["bridge_kind"] = bk
            if bk == "spring_wave":
                entry["disc"] = [float(v) for v in sol.u_disc]
                entry["cont"] = [float(v) for v in sol.u_cont]
                entry["err"] = float(sol.discrepancy_l2())
                entry["disp"] = float(getattr(sol, "dispersion_error", 0.0))
            elif bk == "gas_fluid":
                entry["u"] = [float(v) for v in sol.coarse_grained_velocity()[0]]
                entry["nx"], entry["ny"] = int(sol.nx), int(sol.ny)
                entry["kn"] = float(getattr(sol, "knudsen", 0.0))
            elif bk == "lattice_field":
                entry["grid"] = [float(v) for v in sol.spins]
                entry["nx"] = entry["ny"] = int(sol.size)
                entry["mag"] = float(sol.mean_magnetization())
            elif bk == "charge_pic":
                entry["grid"] = [float(v) for v in sol.field.ez]
                entry["nx"], entry["ny"] = int(sol.field.nx), int(sol.field.ny)
                entry["pos"] = [float(sol.x), float(sol.y)]
        elif kind == "microphone":
            _, ps = gs.history()
            entry["mic"] = [float(v) for v in ps[-240:]]
            entry["x"], entry["y"] = float(gs.x), float(gs.y)
        elif kind == "bssn_spacetime":
            st = gs.spacetime
            nx = ny = 22
            ext = float(getattr(st, "extent", 3.0) or 3.0)
            entry["grid"] = _capture_bssn_slice(st, nx, ny, min(ext, 3.0))
            entry["nx"], entry["ny"] = nx, ny
            if gs.trace:
                entry["lapse_min"] = float(gs.trace[-1][1])
                entry["ham_l2"] = float(gs.trace[-1][2])
        snap["solvers"][name] = entry
    return snap


def _pick_primary(snaps_a: dict) -> tuple[str, dict] | tuple[None, None]:
    solvers = snaps_a.get("solvers") or {}
    preferred = (
        "acoustic_box", "acoustic_3d", "fluid_box", "maxwell_fdtd", "gpe_field",
        "elastic_solid", "bssn_spacetime", "bridge", "vlasov_plasma", "plasma_mhd",
        "dirac_field", "lindblad_system",
    )
    for kind in preferred:
        for name, s in solvers.items():
            if s.get("kind") == kind:
                return name, s
    for name, s in solvers.items():
        if s.get("kind") not in ("microphone", "couple"):
            return name, s
    return None, None


def _compose_3d_scene(
    snaps: list[tuple[float, dict]],
    snap_idx_t: float,
    full_traces: dict[str, list[tuple[float, float, float]]],
    bloch_full: list[tuple[float, float, float]],
    purity_full: list[float],
    mic_full: list[float],
    peak_scale: dict[str, float],
):
    """Build `(mesh, spheres, ribbons, act_tag, title, subtitle, telemetry, inset_spec)` at clock `snap_idx_t`."""
    sa, sb, w = _interp_snapshots(snaps, snap_idx_t)
    name, pa = _pick_primary(sa)
    if name is None or pa is None:
        return None, [], [], "FIELD 3D", "Physics Engine", "", [("t", f"{snap_idx_t:.4g} s")], None
    pb = sb["solvers"].get(name, pa)
    kind = pa["kind"]
    progress_frac = 0.0
    if snaps[-1][0] > snaps[0][0]:
        progress_frac = max(0.0, min(1.0, (snap_idx_t - snaps[0][0]) / (snaps[-1][0] - snaps[0][0])))

    def _trace_slice(key: str, col: int) -> list[float]:
        tr = full_traces.get(key) or []
        if not tr:
            return []
        end_i = max(2, int(round(progress_frac * (len(tr) - 1))) + 1)
        return [row[col] for row in tr[:end_i]]

    spheres: list[tuple[float, ...]] = []
    ribbons = []
    mesh = None
    act_tag = kind.upper().replace("_", " ")
    title = name
    subtitle = ""
    telemetry: list[tuple[str, str]] = [("t (sim)", f"{snap_idx_t:.4g} s")]
    inset: dict | None = None

    if kind in ("acoustic_box", "acoustic_3d"):
        ga, gb = pa.get("grid") or [], pb.get("grid") or []
        vals = _lerp_list(ga, gb, w)
        nx, ny = pa["nx"], pa["ny"]
        sc = peak_scale.get(name, max((abs(v) for v in vals), default=1.0) or 1.0)
        frame_pk = max((abs(v) for v in vals), default=sc) or sc
        eff_sc = max(1e-12, 0.65 * max(frame_pk, 0.16 * sc) + 0.35 * (0.42 * sc))
        solid = pa.get("solid")
        heights = [0.0 if (solid and k < len(solid) and solid[k]) else 3.4 * math.tanh(1.25 * (v / eff_sc)) for k, v in enumerate(vals)]
        colors = [
            (0.05, 0.07, 0.10) if (solid and k < len(solid) and solid[k]) else diverging_rgb01(math.tanh(1.45 * (v / eff_sc)))
            for k, v in enumerate(vals)
        ]
        glows = [0.03 if (solid and k < len(solid) and solid[k]) else (0.06 + 0.40 * min(1.0, abs(math.tanh(1.35 * (v / eff_sc))))) for k, v in enumerate(vals)]
        up = 1 if max(nx, ny) >= 80 else 2
        mesh = heightfield_mesh(nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=-0.8, glows=glows, upsample=up)
        if solid:
            obs_mesh = extruded_obstacle_mesh(nx, ny, solid, x_span=16.0, z_span=16.0, y_base=-1.05, y_top=1.75)
            mesh.extend(obs_mesh)
        ribbons = wireframe_ribbons(nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=-0.76, stride=max(4, nx // 10), width=0.018, alpha=0.09)
        for mname, ms in sa["solvers"].items():
            if ms.get("kind") == "microphone":
                lx, ly = pa.get("lx", 1.0), pa.get("ly", 1.0)
                mx = -8.0 + 16.0 * (ms.get("x", 0.65) / max(1e-6, lx))
                mz = -8.0 + 16.0 * (ms.get("y", 0.5) / max(1e-6, ly))
                spheres.append((mx, 1.85, mz, 0.32, 0.98, 0.78, 0.22, 2.0))
                ribbons.append([((mx, -0.7, mz), 0.036, (0.98, 0.78, 0.22, 0.78)), ((mx, 1.85, mz), 0.036, (0.98, 0.78, 0.22, 0.95))])
        act_tag = "ACOUSTICS 3D" if kind == "acoustic_3d" else f"ACOUSTICS  {nx}x{ny}"
        subtitle = "High-res FDTD pressure wavefield p(x,y,t)  |  Extruded SDF reflector & baffles  |  Calibrated PCM microphone"
        e_series = _trace_slice(name, 2)
        if e_series:
            telemetry.append(("Energy", f"{e_series[-1]:.4g} J"))
        p_series = _trace_slice(name, 1)
        if p_series:
            telemetry.append(("Probe p", f"{p_series[-1]:+.4g} Pa"))
        if mic_full:
            end_m = max(2, int(round(progress_frac * (len(mic_full) - 1))) + 1)
            inset = {"kind": "curve", "title": "VIRTUAL MICROPHONE p(t)  [PCM WAV]", "series": [("p(t)", mic_full[:end_m][-260:], QColor(251, 191, 36))], "ylabel": "audio waveform"}
        elif p_series:
            inset = {"kind": "curve", "title": "ACOUSTIC PROBE PRESSURE", "series": [("p(t)", p_series, QColor(56, 189, 248))], "ylabel": "Pa"}

    elif kind == "fluid_box":
        vals = _lerp_list(pa.get("grid") or [], pb.get("grid") or [], w)
        nx, ny = pa["nx"], pa["ny"]
        sc = peak_scale.get(name, max((abs(v) for v in vals), default=1.0) or 1.0)
        eff_sc = max(1e-12, 0.16 * sc)
        solid = pa.get("solid")
        heights = [0.0 if (solid and k < len(solid) and solid[k]) else 2.8 * math.tanh(1.35 * (v / eff_sc)) for k, v in enumerate(vals)]
        colors = [
            (0.05, 0.07, 0.10) if (solid and k < len(solid) and solid[k]) else diverging_rgb01(math.tanh(1.65 * (v / eff_sc)))
            for k, v in enumerate(vals)
        ]
        glows = [0.03 if (solid and k < len(solid) and solid[k]) else (0.06 + 0.42 * min(1.0, abs(math.tanh(1.5 * (v / eff_sc))))) for k, v in enumerate(vals)]
        up = 1 if max(nx, ny) >= 80 else 2
        mesh = heightfield_mesh(nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=-0.8, glows=glows, upsample=up)
        if solid:
            mesh.extend(extruded_obstacle_mesh(nx, ny, solid, x_span=16.0, z_span=16.0, y_base=-1.05, y_top=1.65))
        ribbons = wireframe_ribbons(nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=-0.76, stride=max(4, nx // 10), width=0.018, colour=(0.42, 0.86, 1.0), alpha=0.09)
        act_tag = f"NAVIER-STOKES  {nx}x{ny}"
        subtitle = "Chorin projection CFD  |  3D machined airfoil obstacle  |  Vorticity omega(x,y,t) shedding"
        ke = _trace_slice(name, 1)
        ens = _trace_slice(name, 2)
        if ke:
            telemetry.append(("Kinetic E", f"{ke[-1]:.4g} J"))
        if ens:
            telemetry.append(("Enstrophy", f"{ens[-1]:.4g} 1/s^2"))
        telemetry.append(("Max |div u|", f"{pa.get('div', 0.0):.2e}"))
        inset = {"kind": "curve", "title": "FLOW INVARIANTS (KE & ENSTROPHY)", "series": [("KE", ke, QColor(56, 189, 248)), ("Ens", ens, QColor(251, 146, 60))], "ylabel": "MAC-PCG"}

    elif kind == "maxwell_fdtd":
        vals = _lerp_list(pa.get("grid") or [], pb.get("grid") or [], w)
        nx, ny = pa["nx"], pa["ny"]
        sc = peak_scale.get(name, max((abs(v) for v in vals), default=1.0) or 1.0)
        heights = [4.4 * (v / sc) for v in vals]
        colors = [diverging_rgb01(v / sc) for v in vals]
        glows = [0.16 + 0.72 * min(1.0, abs(v) / sc) for v in vals]
        mesh = heightfield_mesh(nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=-0.8, glows=glows, upsample=2)
        ribbons = wireframe_ribbons(nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=-0.76, stride=max(2, nx // 7), width=0.025, colour=(0.56, 0.92, 1.0), alpha=0.18)
        act_tag = "MAXWELL FDTD 3D"
        subtitle = "Yee staggered-grid electromagnetic pulse  |  Drude dispersion & Poynting balance"
        em_e = _trace_slice(name, 2)
        if em_e:
            telemetry.append(("EM Energy", f"{em_e[-1]:.4g} J"))
        telemetry.append(("Wave speed", f"{pa.get('c0', 1.0):.4g} m/s"))
        inset = {"kind": "curve", "title": "ELECTROMAGNETIC FIELD ENERGY", "series": [("U_em", em_e, QColor(52, 211, 153))], "ylabel": "J"}

    elif kind == "gpe_field":
        dens = _lerp_list(pa.get("dens") or [], pb.get("dens") or [], w)
        nx, ny = pa["nx"], max(1, pa["ny"])
        sc = peak_scale.get(name, max(dens, default=1.0) or 1.0)
        if ny > 1:
            phases = pa.get("phase") or [0.0] * len(dens)
            heights = [5.0 * max(0.0, d / sc) for d in dens]
            colors = [phase_rgb01(ph, max(0.0, min(1.0, d / sc))) for d, ph in zip(dens, phases)]
            glows = [0.16 + 0.80 * (max(0.0, min(1.0, d / sc)) ** 1.1) for d in dens]
            mesh = heightfield_mesh(nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=-1.2, glows=glows, upsample=2)
            ribbons = wireframe_ribbons(nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=-1.16, stride=max(2, nx // 6), width=0.024, alpha=0.15)
        else:
            # Extrude 1D wavepacket across z as a luminous 3D ribbon curtain
            nz_ext = 12
            h_2d = []
            c_2d = []
            for j in range(nz_ext):
                fade_z = math.sin(math.pi * (j + 0.5) / nz_ext)
                for i, d in enumerate(dens):
                    m01 = max(0.0, min(1.0, d / sc))
                    h_2d.append(4.6 * m01 * fade_z)
                    c_2d.append(phase_rgb01(2.2 * (i / max(1, nx)), m01))
            mesh = heightfield_mesh(nx, nz_ext, h_2d, c_2d, x_span=17.0, z_span=8.0, y_offset=-1.0, upsample=1)
        act_tag = "QUANTUM GPE"
        subtitle = "Height = |psi(x,y,t)|^2  |  Color = cyclic quantum phase arg(psi)"
        telemetry.append(("Norm ||psi||^2", f"{pa.get('norm', 1.0):.5f}"))
        if bloch_full:
            end_b = max(1, int(round(progress_frac * (len(bloch_full) - 1))) + 1)
            telemetry.append(("Qubit Purity", f"{purity_full[min(end_b - 1, len(purity_full) - 1)]:.4f}"))
            inset = {"kind": "bloch", "history": bloch_full[:end_b], "purity": purity_full[:end_b]}
        else:
            pk = _trace_slice(name, 1)
            inset = {"kind": "curve", "title": "CONDENSATE PEAK |psi|^2", "series": [("peak", pk, QColor(56, 189, 248))], "ylabel": "1/m^d"}

    elif kind == "elastic_solid":
        vals = _lerp_list(pa.get("grid") or [], pb.get("grid") or [], w)
        nx, ny = pa["nx"], pa["ny"]
        sc = peak_scale.get(name, max((abs(v) for v in vals), default=1.0) or 1.0)
        heights = [4.6 * max(0.0, v / sc) for v in vals]
        colors = [phase_rgb01(4.2 * (1.0 - max(0.0, min(1.0, v / sc))), max(0.0, min(1.0, v / sc))) for v in vals]
        glows = [0.16 + 0.72 * max(0.0, min(1.0, v / sc)) for v in vals]
        mesh = heightfield_mesh(nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=-1.0, glows=glows, upsample=2)
        ribbons = wireframe_ribbons(nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=-0.96, stride=max(2, nx // 7), width=0.024, alpha=0.16)
        act_tag = "SEISMIC ELASTODYNAMICS"
        subtitle = "2D Navier-Cauchy Lame stress-velocity wavefield  |  Fast P-wave & shear S-wave fronts"
        telemetry.append(("c_P (long.)", f"{pa.get('c_p', 0.0):.0f} m/s"))
        telemetry.append(("c_S (shear)", f"{pa.get('c_s', 0.0):.0f} m/s"))
        ee = _trace_slice(name, 2)
        if ee:
            telemetry.append(("Elastic E", f"{ee[-1]:.4g} J"))
        inset = {"kind": "curve", "title": "ELASTIC ENERGY CONSERVATION", "series": [("E", ee, QColor(251, 146, 60))], "ylabel": "J"}

    elif kind == "bssn_spacetime":
        vals = _lerp_list(pa.get("grid") or [], pb.get("grid") or [], w)
        nx, ny = pa["nx"], pa["ny"]
        heights = [-6.2 * max(0.0, 1.0 - min(1.2, v)) for v in vals]
        colors = [diverging_rgb01(-max(0.0, min(1.0, 1.4 * (1.0 - v)))) for v in vals]
        glows = [0.18 + 0.65 * max(0.0, min(1.0, 1.2 * (1.0 - v))) for v in vals]
        mesh = heightfield_mesh(nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=2.2, glows=glows, upsample=2)
        ribbons = wireframe_ribbons(nx, ny, heights, x_span=16.0, z_span=16.0, y_offset=2.24, stride=max(2, nx // 7), width=0.028, colour=(0.65, 0.78, 1.0), alpha=0.22)
        spheres.append((0.0, -1.6, 0.0, 1.15, 0.03, 0.04, 0.08, 0.0))
        act_tag = "3+1 BSSN RELATIVITY"
        subtitle = "Moving-puncture Schwarzschild 1+log lapse funnel  |  Hamiltonian constraint audit"
        lmin = _trace_slice(name, 1)
        ham = _trace_slice(name, 2)
        if lmin:
            telemetry.append(("lapse min", f"{lmin[-1]:.4f}"))
        if ham:
            telemetry.append(("Ham L2", f"{ham[-1]:.3e}"))
        inset = {"kind": "curve", "title": "HAMILTONIAN CONSTRAINT L2 NORM", "series": [("||H||_2", ham, QColor(244, 114, 182))], "ylabel": "BSSN"}

    elif kind == "bridge":
        bk = pa.get("bridge_kind", "spring_wave")
        act_tag = "DISCRETE <-> CONTINUOUS"
        if bk == "spring_wave":
            disc = _lerp_list(pa.get("disc") or [], pb.get("disc") or [], w)
            cont = _lerp_list(pa.get("cont") or [], pb.get("cont") or [], w)
            sc = peak_scale.get(name, max((abs(v) for v in disc + cont), default=1.0) or 1.0)
            n = max(2, len(disc))
            # Continuum translucent wave ribbon surface at z in [-3.5, 3.5]
            h_2d = []
            c_2d = []
            for j in range(8):
                for i, v in enumerate(cont):
                    nv = v / sc
                    h_2d.append(3.2 * nv)
                    c_2d.append((0.12, 0.45 + 0.35 * abs(nv), 0.92))
            mesh = heightfield_mesh(n, 8, h_2d, c_2d, x_span=17.0, z_span=5.0, y_offset=0.0, upsample=1)
            # Discrete glowing lattice masses riding in front along z = 3.2
            pts_line = []
            for i, v in enumerate(disc):
                wx = -8.5 + 17.0 * i / max(1, n - 1)
                wy = 3.2 * (v / sc)
                spheres.append((wx, wy, 3.2, 0.24, 0.98, 0.72, 0.18, 1.35))
                pts_line.append(((wx, wy, 3.2), 0.055, (0.98, 0.78, 0.24, 0.85)))
            ribbons.append(pts_line)
            subtitle = "Gold spheres = discrete N-mass atomic lattice  |  Cyan surface = continuum wave PDE"
            telemetry.append(("Dispersion err", f"{pa.get('disp', 0.0):.4e}"))
            err_s = _trace_slice(name, 1)
            if err_s:
                telemetry.append(("L2 discrepancy", f"{err_s[-1]:.4e}"))
            inset = {"kind": "curve", "title": "MICRO vs MACRO L2 DISCREPANCY", "series": [("||u_d - u_c||", err_s, QColor(251, 191, 36))], "ylabel": "m"}
        else:
            vals = _lerp_list(pa.get("grid") or pa.get("u") or [], pb.get("grid") or pb.get("u") or [], w)
            nx, ny = pa.get("nx", 1), pa.get("ny", 1)
            if nx >= 2 and ny >= 2 and len(vals) >= nx * ny:
                sc = peak_scale.get(name, max((abs(v) for v in vals), default=1.0) or 1.0)
                heights = [3.6 * (v / sc) for v in vals]
                colors = [diverging_rgb01(v / sc) for v in vals]
                mesh = heightfield_mesh(nx, ny, heights, colors, x_span=16.0, z_span=16.0, y_offset=-0.8, upsample=2)
            subtitle = f"Bridge mode: {bk} — microscopic vs continuum comparison"
            tr_s = _trace_slice(name, 1)
            inset = {"kind": "curve", "title": "BRIDGE DISCREPANCY TRACE", "series": [("delta", tr_s, QColor(56, 189, 248))], "ylabel": bk}

    elif kind == "lindblad_system" and bloch_full:
        end_b = max(1, int(round(progress_frac * (len(bloch_full) - 1))) + 1)
        act_tag = "LINDBLAD OPEN QUANTUM"
        subtitle = "GKSL master equation decoherence & driven Rabi precession"
        telemetry.append(("Purity", f"{purity_full[min(end_b - 1, len(purity_full) - 1)]:.4f}"))
        bx, by, bz = bloch_full[min(end_b - 1, len(bloch_full) - 1)]
        spheres.append((0.0, 0.0, 0.0, 3.8, 0.14, 0.25, 0.45, 0.12))
        spheres.append((bx * 4.0, bz * 4.0, by * 4.0, 0.42, 0.98, 0.78, 0.22, 1.8))
        ribbons.append([((x * 4.0, z * 4.0, y * 4.0), 0.06, (0.35, 0.78, 1.0, 0.9)) for x, y, z in bloch_full[:end_b]])
        inset = {"kind": "bloch", "history": bloch_full[:end_b], "purity": purity_full[:end_b]}

    else:
        tr_s = _trace_slice(name, 1)
        inset = {"kind": "curve", "title": f"{name.upper()} EVOLUTION", "series": [("value", tr_s, QColor(56, 189, 248))], "ylabel": kind}

    return mesh, spheres, ribbons, act_tag, title, subtitle, telemetry, inset


def record(make_scene, film, out, log=print):
    """Run the compiled `Scene` once to gather exact solver snapshots, then render smooth 3D OpenGL 4.1 HDR MP4.

    Falls back cleanly to `viz.film.recorder.record` with the 2D `'field cinema'` layout if OpenGL
    context creation fails (e.g., headless environments without GL drivers).
    """
    import subprocess
    from pathlib import Path

    from PySide6.QtGui import QGuiApplication

    from viz.film import recorder, wire_film

    wire_film._platform()
    if not QGuiApplication.instance():
        QGuiApplication([])

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if film.get("stills"):
        (out / "stills").mkdir(parents=True, exist_ok=True)
    fps = int(film["fps"])
    width, height = tuple(film["size"])
    title = film.get("title") or "Physics Engine Simulation"
    subtitle = film.get("subtitle")
    audio_path = film.get("audio")

    try:
        renderer = render3d.Renderer(width, height)
    except Exception as exc:  # noqa: BLE001
        log(f"field3d: OpenGL unavailable ({exc}); falling back to 2D 'field cinema'")
        fb_film = dict(film)
        fb_film["shots"] = [{**sh, "layout": "field cinema"} for sh in film["shots"]]
        return recorder.record(make_scene, fb_film, out, log=log)

    # Run the compiled Scene forward once (using high-res C99 PDE snapshot accelerator when nx >= 48)
    scene = make_scene()
    end_clock = max(float(sh["clock"][1]) for sh in film["shots"])
    gs_map = getattr(scene, "_general_solvers", None) or {}
    c99_used = False
    snaps: list[tuple[float, dict]] = []
    steps = 0
    full_traces: dict[str, list[tuple[float, float, float]]] = {}
    mic_full: list[float] = []

    source_text = film.get("source_text")
    source_file = film.get("source_file") or "cinema.scene"
    primary_hi_res = any(
        getattr(gs, "kind", "") in ("acoustic_box", "fluid_box", "maxwell_fdtd")
        and max(int(getattr(getattr(gs, "solver", None), "nx", 0)), int(getattr(getattr(gs, "solver", None), "ny", 0))) >= 48
        for gs in gs_map.values()
    )
    if source_text and primary_hi_res:
        from simulation.api.engineering import run_pde_c99_snapshots

        snap_res = run_pde_c99_snapshots(source_text, target_frames=220, file=str(source_file))
        if snap_res.get("ok") and snap_res.get("frames"):
            c99_used = True
            steps = int(snap_res["steps"])
            sname = snap_res["name"]
            skind = snap_res["kind"]
            nx_c, ny_c = int(snap_res["nx"]), int(snap_res["ny"])
            solid_c = snap_res.get("solid_mask")
            # Preserve any microphone placement from the initial scene
            mic_entries = {}
            for m_k, m_gs in gs_map.items():
                if getattr(m_gs, "kind", "") == "microphone":
                    mic_entries[m_k] = {"kind": "microphone", "x": float(m_gs.x), "y": float(m_gs.y)}
            lx_v = float(getattr(getattr(gs_map.get(sname), "solver", None), "lx", getattr(getattr(gs_map.get(sname), "solver", None), "Lx", 1.0)))
            ly_v = float(getattr(getattr(gs_map.get(sname), "solver", None), "ly", getattr(getattr(gs_map.get(sname), "solver", None), "Ly", 1.0)))
            tr_rows: list[tuple[float, float, float]] = []
            for t_f, arr in zip(snap_res["times"], snap_res["frames"]):
                en = sum(v * v for v in arr) / max(1, len(arr))
                pk = max((abs(v) for v in arr), default=0.0)
                tr_rows.append((float(t_f), pk, en))
                solv_d = {
                    sname: {
                        "kind": skind,
                        "grid": arr,
                        "nx": nx_c,
                        "ny": ny_c,
                        "lx": lx_v,
                        "ly": ly_v,
                        "solid": solid_c,
                        "div": 0.0,
                    },
                    **mic_entries,
                }
                snaps.append((float(t_f), {"t": float(t_f), "solvers": solv_d}))
            full_traces[sname] = tr_rows
            if snap_res.get("mic_pressures"):
                mic_full = [float(v) for v in snap_res["mic_pressures"]]
            log(f"field3d: C99 accelerated {skind} {nx_c}x{ny_c} ({len(snaps)} snaps in {snap_res['run_ms']} ms)")

    if not c99_used:
        snaps = [(0.0, _capture_snapshot(scene))]
        while scene.time.value < end_clock - 1e-15 * max(end_clock, 1e-300) and not scene.stopped:
            scene.step()
            steps += 1
            if len(snaps) < 220:
                snaps.append((float(scene.time.value), _capture_snapshot(scene)))
        if snaps[-1][0] < float(scene.time.value) - 1e-15:
            snaps.append((float(scene.time.value), _capture_snapshot(scene)))
        full_traces = {k: list(getattr(v, "trace", ())) for k, v in gs_map.items()}

    # Precompute full traces and global color normalization scales so waves never flicker
    bloch_full: list[tuple[float, float, float]] = []
    purity_full: list[float] = []
    for k, v in gs_map.items():
        if getattr(v, "kind", "") == "lindblad_system":
            bh = getattr(v, "bloch_history", ())
            bloch_full = [(float(r[1]), float(r[2]), float(r[3])) for r in bh]
            purity_full = [float(r[4]) for r in bh]
        elif getattr(v, "kind", "") == "microphone" and not mic_full:
            _, ps = v.history()
            mic_full = [float(x) for x in ps]
    if not mic_full:
        for v in gs_map.values():
            if getattr(v, "kind", "") in ("acoustic_box", "acoustic_3d") and hasattr(v.solver, "probe_history"):
                try:
                    _, ps = v.solver.probe_history("_default")
                    mic_full = [float(x) for x in ps]
                    if mic_full:
                        break
                except Exception:  # noqa: BLE001
                    pass
    peak_scale: dict[str, float] = {}
    for _, sn in snaps:
        for sname, sdata in sn["solvers"].items():
            arr = sdata.get("grid") or sdata.get("dens") or sdata.get("disc") or sdata.get("u") or ()
            if arr:
                pk = max((abs(float(x)) for x in arr), default=0.0)
                if pk > peak_scale.get(sname, 0.0):
                    peak_scale[sname] = pk

    # Open ffmpeg H.264 encoder (with optional muxed PCM microphone audio)
    mp4_path = out / "film.mp4"
    audio_args = (
        ["-i", str(audio_path), "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest"]
        if audio_path is not None and Path(audio_path).is_file()
        else ["-an"]
    )
    cmd = [
        recorder.FFMPEG, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", recorder.FRAME_FORMAT,
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
        *audio_args,
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(mp4_path),
    ]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert pipe.stdin is not None
    written = 0
    frame = 0
    stills = []
    marks = {round(float(t) * fps): float(t) for t in film.get("stills", [])}
    s_scale = height / 1080.0
    captions = sorted(film.get("captions", []))
    total_shot_frames = sum(round(float(sh["seconds"]) * fps) for sh in film["shots"])
    fade_n = max(1, round(_FADE_SECONDS * fps))
    last_telemetry: list[tuple[str, str]] = []

    def write_img(img: QImage) -> None:
        nonlocal written
        if img.format() != QImage.Format.Format_RGB32 and img.format() != QImage.Format.Format_ARGB32:
            img = img.convertToFormat(QImage.Format.Format_RGB32)
        pipe.stdin.write(bytes(img.constBits()))
        written += 1

    try:
        if film.get("title"):
            n_title = round(TITLE_SECONDS * fps)
            log(f"field3d title card: {n_title} frames")
            for k in range(n_title):
                a = min(1.0, (k + 1) / max(1, round(0.45 * fps)), (n_title - k) / max(1, round(0.45 * fps)))
                write_img(_draw_dark_title_card((width, height), title, subtitle, a))

        for idx, shot in enumerate(film["shots"]):
            c0, c1 = float(shot["clock"][0]), float(shot["clock"][1])
            n_frames = max(1, round(float(shot["seconds"]) * fps))
            log(f"field3d shot {idx}: clock {c0:g} -> {c1:g} s, {n_frames} frames ({width}x{height}@{fps})")
            for k in range(n_frames):
                u = k / max(1, n_frames - 1)
                clock = c0 + (c1 - c0) * u
                t_film = frame / fps
                rad, az, el, tgt = _camera_from_shot(shot, u)
                mesh, spheres, ribbons, act_tag, p_title, p_sub, telemetry, inset = _compose_3d_scene(
                    snaps, clock, full_traces, bloch_full, purity_full, mic_full, peak_scale
                )
                last_telemetry = telemetry
                fade = 1.0
                if film.get("title"):
                    fade = min(1.0, (frame + 1) / fade_n, (total_shot_frames - frame) / fade_n)
                img, _, _ = render_field3d_frame(
                    renderer,
                    width=width,
                    height=height,
                    cam_target=tgt,
                    cam_radius=rad,
                    cam_az=az,
                    cam_el=el,
                    mesh=mesh,
                    spheres=spheres,
                    ribbons=ribbons,
                    ground=(-3.1, 2.0, (0.12, 0.22, 0.38), (0.0, 0.0, 0.0)),
                    sky=((0.016, 0.025, 0.062), (0.004, 0.007, 0.018)),
                    exposure=1.08,
                    bloom=0.28,
                    vignette=0.38,
                    fade=max(0.0, fade),
                )
                painter = QPainter(img)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
                draw_hud_header(painter, width, height, act_tag, title, p_sub, telemetry, alpha=max(0.0, fade))
                if inset is not None:
                    ir = QRectF(48 * s_scale, height - 415 * s_scale, 395 * s_scale, 255 * s_scale)
                    if inset["kind"] == "bloch":
                        draw_bloch_inset(painter, ir, inset["history"], inset["purity"], s_scale)
                    elif inset["kind"] == "curve":
                        draw_curve_inset(painter, ir, inset["title"], inset["series"], s_scale, ylabel=inset.get("ylabel", ""))
                cap_text = recorder.caption_at(captions, t_film)
                if cap_text:
                    cap_age = recorder.caption_age(captions, t_film)
                    caption(painter, width, height, cap_text, min(1.0, cap_age / 0.35) * max(0.0, fade))
                painter.end()
                write_img(img)
                if frame in marks:
                    sp = out / "stills" / f"still_{marks[frame]:06.2f}s.png"
                    img.save(str(sp), "PNG")
                    stills.append((marks[frame], str(sp), clock))
                if frame % 120 == 0:
                    log(f"field3d frame {frame}/{total_shot_frames}: film {t_film:.2f}s, clock {clock:.4g}s")
                frame += 1

        if film.get("title"):
            n_end = round(END_SECONDS * fps)
            log(f"field3d end card: {n_end} frames")
            for k in range(n_end):
                a = min(1.0, (k + 1) / max(1, round(0.45 * fps)), (n_end - k) / max(1, round(0.45 * fps)))
                write_img(_draw_dark_end_card((width, height), title, float(scene.time.value), last_telemetry, a))
    finally:
        pipe.stdin.close()
        err = pipe.stderr.read().decode(errors="replace")
        code = pipe.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {err}")
    log(f"field3d film: {written} frames at {fps} fps, {written / fps:.2f} s, {steps} solver steps")
    return {"frames": written, "steps": steps, "clock": scene.time.value, "stills": stills, "seconds": written / fps, "scene": scene}
