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
    """Map normalized signed value in [-1, 1] to linear RGB for dark-ground 3D waves."""
    v = max(-1.0, min(1.0, val))
    if v >= 0.0:
        r = 0.08 + 0.90 * (v ** 0.72)
        g = 0.14 + 0.62 * (v ** 1.05)
        b = 0.28 + 0.14 * (1.0 - v)
        return r, min(1.0, g), min(1.0, b)
    a = -v
    r = 0.06 + 0.14 * (a ** 1.2)
    g = 0.18 + 0.66 * (a ** 0.80)
    b = 0.34 + 0.64 * (a ** 0.68)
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
