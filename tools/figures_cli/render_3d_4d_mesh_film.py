"""Render a 45-second 1280x720 @ 30 fps 3-act 3D/4D deformable mesh cinema film + OpenUSD `.usda`.

Outputs into `/Users/brokencryptex/Desktop/physics-engine/artifacts/films/LONGFORM_3D_4D_MESH_INTERACTION/`
(or `--out`):
  - `film.mp4`: H.264 yuv420p 3-act showcase driven 100% by `simulation/solvers/mesh_dynamics.py`
  - `scene.usda`: pure-ASCII OpenUSD (`#usda 1.0`) with animated mesh `timeSamples` for Blender

Usage:
    QT_QPA_PLATFORM=offscreen /opt/anaconda3/envs/physics-engine/bin/python \
        tools/figures_cli/render_3d_4d_mesh_film.py
"""

from __future__ import annotations

import argparse
from array import array
import math
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import (  # noqa: E402
    QColor,
    QFont,
    QGuiApplication,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)

from simulation.solvers.mesh_dynamics import ClothMesh3D, Mesh2D, Mesh4D, TetMesh3D  # noqa: E402
from viz.film import render3d  # noqa: E402

DEFAULT_OUT = Path(
    "/Users/brokencryptex/Desktop/physics-engine/artifacts/films/LONGFORM_3D_4D_MESH_INTERACTION"
)
WIDTH = 1280
HEIGHT = 720
FPS = 30
DURATION_S = 45.0
TOTAL_FRAMES = int(round(DURATION_S * FPS))  # 1350 frames
ACT1_END = 18 * FPS  # 540
ACT2_END = 31 * FPS  # 930
PANEL_X = int(WIDTH * 0.76)  # 972 px -> right 24% telemetry strip
LIGHT_DIR = (0.42, 0.86, 0.36)


def _fmt_pts(pts: list[tuple[float, float, float]]) -> str:
    return "[" + ", ".join(f"({p[0]:.4f}, {p[1]:.4f}, {p[2]:.4f})" for p in pts) + "]"


def _fmt_faces(tris: list[tuple[int, int, int]]) -> tuple[str, str]:
    counts = "[" + ", ".join("3" for _ in tris) + "]"
    idxs = "[" + ", ".join(f"{a}, {b}, {c}" for a, b, c in tris) + "]"
    return counts, idxs


def _export_usda(
    out_path: Path,
    cloth_frames: list[tuple[int, list[tuple[float, float, float]]]],
    cloth_tris: list[tuple[int, int, int]],
    tet_a_frames: list[tuple[int, list[tuple[float, float, float]]]],
    tet_a_tris: list[tuple[int, int, int]],
    tet_b_frames: list[tuple[int, list[tuple[float, float, float]]]],
    tet_b_tris: list[tuple[int, int, int]],
    slab_frames: list[tuple[int, list[tuple[float, float, float]]]],
    slab_tris: list[tuple[int, int, int]],
    hyper_frames: list[tuple[int, list[tuple[float, float, float]]]],
    hyper_tris: list[tuple[int, int, int]],
) -> None:
    """Write pure-ASCII OpenUSD (`#usda 1.0`) animated scene openable in Blender."""

    def mesh_block(
        name: str,
        tris: list[tuple[int, int, int]],
        samples: list[tuple[int, list[tuple[float, float, float]]]],
        color_rgb: tuple[float, float, float],
    ) -> list[str]:
        fcounts, fidxs = _fmt_faces(tris)
        lines = [
            f'    def Mesh "{name}"',
            "    {",
            f"        int[] faceVertexCounts = {fcounts}",
            f"        int[] faceVertexIndices = {fidxs}",
            f"        color3f[] primvars:displayColor = [({color_rgb[0]:.3f}, {color_rgb[1]:.3f}, {color_rgb[2]:.3f})]",
        ]
        if samples:
            lines.append(f"        point3f[] points = {_fmt_pts(samples[0][1])}")
            lines.append("        point3f[] points.timeSamples = {")
            for f_idx, pts in samples:
                lines.append(f"            {f_idx}: {_fmt_pts(pts)},")
            lines.append("        }")
        lines.append("    }")
        return lines

    lines = [
        "#usda 1.0",
        "(",
        '    defaultPrim = "World"',
        "    metersPerUnit = 1.0",
        '    upAxis = "Y"',
        f"    startTimeCode = 0",
        f"    endTimeCode = {TOTAL_FRAMES - 1}",
        f"    timeCodesPerSecond = {FPS}",
        ")",
        "",
        'def Xform "World"',
        "{",
        '    def Mesh "StudioFloor"',
        "    {",
        "        int[] faceVertexCounts = [4]",
        "        int[] faceVertexIndices = [0, 1, 2, 3]",
        "        point3f[] points = [(-12.0, 0.0, -12.0), (12.0, 0.0, -12.0), (12.0, 0.0, 12.0), (-12.0, 0.0, 12.0)]",
        "        color3f[] primvars:displayColor = [(0.12, 0.14, 0.18)]",
        "    }",
        '    def Sphere "ObstacleSphere"',
        "    {",
        "        double radius = 1.15",
        "        double3 xformOp:translate = (-0.85, 1.25, 0.0)",
        '        uniform token[] xformOpOrder = ["xformOp:translate"]',
        "        color3f[] primvars:displayColor = [(0.65, 0.72, 0.85)]",
        "    }",
    ]
    lines.extend(mesh_block("ClothDrape", cloth_tris, cloth_frames, (0.20, 0.68, 0.85)))
    lines.extend(mesh_block("TetSoftBodyA", tet_a_tris, tet_a_frames, (0.95, 0.56, 0.22)))
    lines.extend(mesh_block("TetSoftBodyB", tet_b_tris, tet_b_frames, (0.38, 0.88, 0.62)))
    lines.extend(mesh_block("WaveSlab3D", slab_tris, slab_frames, (0.28, 0.62, 0.96)))
    lines.extend(mesh_block("Tesseract4D_Projected", hyper_tris, hyper_frames, (0.64, 0.34, 0.98)))
    lines.append("}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _draw_sparkline(
    painter: QPainter,
    rect: QRectF,
    values: list[float],
    color: QColor,
    label: str,
    val_text: str,
) -> None:
    painter.save()
    painter.setPen(QPen(QColor(56, 78, 108, 180), 1.0))
    painter.setBrush(QColor(15, 22, 34, 210))
    painter.drawRoundedRect(rect, 6.0, 6.0)

    f_lbl = QFont("Menlo", 9)
    f_lbl.setBold(True)
    painter.setFont(f_lbl)
    painter.setPen(QColor(158, 186, 218))
    painter.drawText(QRectF(rect.x() + 10, rect.y() + 5, rect.width() - 20, 16), Qt.AlignmentFlag.AlignLeft, label)
    painter.setPen(QColor(240, 246, 255))
    painter.drawText(QRectF(rect.x() + 10, rect.y() + 5, rect.width() - 20, 16), Qt.AlignmentFlag.AlignRight, val_text)

    if len(values) >= 2:
        vmin = min(values)
        vmax = max(values)
        span = max(1e-9, vmax - vmin)
        x0 = rect.x() + 10
        y0 = rect.y() + 26
        w = rect.width() - 20
        h = rect.height() - 34
        path = QPainterPath()
        for i, v in enumerate(values):
            px = x0 + (i / max(1, len(values) - 1)) * w
            py = y0 + h - ((v - vmin) / span) * h
            if i == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        painter.setPen(QPen(color, 2.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)
    painter.restore()


def _draw_colorbar(painter: QPainter, rect: QRectF, mode: str) -> None:
    painter.save()
    grad = QLinearGradient(rect.x(), rect.y(), rect.x() + rect.width(), rect.y())
    if mode == "w4d":
        grad.setColorAt(0.0, QColor(110, 32, 224))
        grad.setColorAt(0.32, QColor(36, 92, 246))
        grad.setColorAt(0.55, QColor(28, 198, 226))
        grad.setColorAt(0.78, QColor(124, 240, 134))
        grad.setColorAt(1.0, QColor(255, 170, 42))
        lo_txt, hi_txt, title = "w = -1.6", "w = +1.6", "4TH COORDINATE  w"
    else:
        grad.setColorAt(0.0, QColor(24, 42, 96))
        grad.setColorAt(0.30, QColor(22, 118, 162))
        grad.setColorAt(0.56, QColor(54, 188, 128))
        grad.setColorAt(0.80, QColor(242, 176, 38))
        grad.setColorAt(1.0, QColor(250, 58, 44))
        lo_txt, hi_txt, title = "0", "peak", "VON MISES STRESS"

    f = QFont("Menlo", 9)
    f.setBold(True)
    painter.setFont(f)
    painter.setPen(QColor(175, 200, 232))
    painter.drawText(QRectF(rect.x(), rect.y() - 18, rect.width(), 16), Qt.AlignmentFlag.AlignLeft, title)
    painter.setBrush(grad)
    painter.setPen(QPen(QColor(180, 205, 235, 160), 1.0))
    painter.drawRoundedRect(rect, 3.0, 3.0)
    painter.setFont(QFont("Menlo", 8))
    painter.setPen(QColor(212, 226, 244))
    painter.drawText(QRectF(rect.x(), rect.y() + rect.height() + 3, rect.width(), 14), Qt.AlignmentFlag.AlignLeft, lo_txt)
    painter.drawText(QRectF(rect.x(), rect.y() + rect.height() + 3, rect.width(), 14), Qt.AlignmentFlag.AlignRight, hi_txt)
    painter.restore()


def _draw_mesh2d_inset(painter: QPainter, rect: QRectF, mesh2d: Mesh2D) -> None:
    """Render live deforming 2D triangle mesh and circular anvil inside the HUD inset."""
    painter.save()
    painter.setPen(QPen(QColor(68, 108, 152, 200), 1.0))
    painter.setBrush(QColor(12, 18, 30, 230))
    painter.drawRoundedRect(rect, 6.0, 6.0)
    painter.setFont(QFont("Menlo", 8))
    painter.setPen(QColor(156, 204, 248))
    painter.drawText(QRectF(rect.x() + 8, rect.y() + 5, rect.width() - 16, 14), Qt.AlignmentFlag.AlignLeft, "COUPLED 2D MESH SLAB")

    xmin, xmax = -2.4, 2.4
    ymin, ymax = -0.1, 3.2
    pad = 12.0
    ix = rect.x() + pad
    iy = rect.y() + 22.0
    iw = rect.width() - 2 * pad
    ih = rect.height() - 30.0

    def to_px(x: float, y: float) -> QPointF:
        u = (x - xmin) / (xmax - xmin)
        v = (y - ymin) / (ymax - ymin)
        return QPointF(ix + u * iw, iy + (1.0 - v) * ih)

    # Circular obstacle
    for c in mesh2d.circles:
        ctr = to_px(c.cx, c.cy)
        rx = c.radius / (xmax - xmin) * iw
        ry = c.radius / (ymax - ymin) * ih
        painter.setBrush(QColor(90, 106, 130, 220))
        painter.setPen(QPen(QColor(175, 200, 230), 1.2))
        painter.drawEllipse(ctr, rx, ry)

    stress = mesh2d.vertex_stress()
    smax = max(max(stress, default=1.0), 120.0)
    for a, b, c_i in mesh2d.triangles:
        p0 = to_px(mesh2d.pos[a][0], mesh2d.pos[a][1])
        p1 = to_px(mesh2d.pos[b][0], mesh2d.pos[b][1])
        p2 = to_px(mesh2d.pos[c_i][0], mesh2d.pos[c_i][1])
        sn = min(1.0, (stress[a] + stress[b] + stress[c_i]) / (3.0 * smax))
        r, g, bl = render3d.colormap_stress(sn)
        poly = QPainterPath()
        poly.moveTo(p0)
        poly.lineTo(p1)
        poly.lineTo(p2)
        poly.closeSubpath()
        painter.setBrush(QColor(int(min(255, r * 255)), int(min(255, g * 255)), int(min(255, bl * 255)), 210))
        painter.setPen(QPen(QColor(215, 235, 255, 130), 0.7))
        painter.drawPath(poly)
    painter.restore()


def _paint_overlay(
    img: QImage,
    frame: int,
    act: int,
    t_sec: float,
    energy_hist: list[float],
    stress_hist: list[float],
    contact_hist: list[float],
    vol_drift: float,
    mesh2d: Mesh2D | None = None,
) -> QImage:
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

    # Right telemetry panel background
    bg = QLinearGradient(PANEL_X, 0, WIDTH, 0)
    bg.setColorAt(0.0, QColor(11, 16, 26, 232))
    bg.setColorAt(1.0, QColor(16, 24, 38, 248))
    painter.fillRect(PANEL_X, 0, WIDTH - PANEL_X, HEIGHT, bg)
    painter.setPen(QPen(QColor(72, 128, 192, 175), 1.5))
    painter.drawLine(PANEL_X, 0, PANEL_X, HEIGHT)

    px = PANEL_X + 18
    pw = WIDTH - PANEL_X - 36

    # Header badge
    f_hdr = QFont("Menlo", 10)
    f_hdr.setBold(True)
    painter.setFont(f_hdr)
    badge_colors = {1: QColor(52, 211, 153), 2: QColor(251, 191, 36), 3: QColor(192, 132, 252)}
    act_titles = {
        1: "ACT I · 3D CLOTH + TET",
        2: "ACT II · 2D/3D WAVE SLAB",
        3: "ACT III · 4D TESSERACT",
    }
    painter.setPen(badge_colors[act])
    painter.drawText(QRectF(px, 20, pw, 18), Qt.AlignmentFlag.AlignLeft, act_titles[act])

    f_big = QFont("Helvetica", 17)
    f_big.setBold(True)
    painter.setFont(f_big)
    painter.setPen(QColor(242, 247, 255))
    painter.drawText(QRectF(px, 40, pw, 26), Qt.AlignmentFlag.AlignLeft, "XPBD Mesh Lab")

    f_sub = QFont("Menlo", 9)
    painter.setFont(f_sub)
    painter.setPen(QColor(166, 188, 216))
    painter.drawText(QRectF(px, 68, pw, 16), Qt.AlignmentFlag.AlignLeft, f"t = {t_sec:05.2f} s / {DURATION_S:.0f} s")

    # Timeline bar
    bar_y = 92
    painter.setBrush(QColor(34, 46, 66))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(px, bar_y, pw, 6), 3, 3)
    frac = min(1.0, frame / max(1, TOTAL_FRAMES - 1))
    painter.setBrush(badge_colors[act])
    painter.drawRoundedRect(QRectF(px, bar_y, pw * frac, 6), 3, 3)

    # Sparklines
    e_now = energy_hist[-1] if energy_hist else 0.0
    s_now = stress_hist[-1] if stress_hist else 0.0
    c_now = contact_hist[-1] if contact_hist else 0.0

    _draw_sparkline(painter, QRectF(px, 118, pw, 86), energy_hist[-180:], QColor(56, 189, 248), "TOTAL ENERGY", f"{e_now:.1f} J")
    _draw_sparkline(painter, QRectF(px, 216, pw, 86), stress_hist[-180:], QColor(251, 146, 60), "MAX STRESS", f"{s_now:.0f} N/m")
    _draw_sparkline(painter, QRectF(px, 314, pw, 86), contact_hist[-180:], QColor(52, 211, 153), "ACTIVE CONTACTS", f"{int(c_now)}")

    if act == 2 and mesh2d is not None:
        _draw_mesh2d_inset(painter, QRectF(px, 414, pw, 160), mesh2d)
        cb_y = 610
    else:
        # Quantitative stat block
        stat_rect = QRectF(px, 416, pw, 148)
        painter.setPen(QPen(QColor(56, 78, 108, 175), 1.0))
        painter.setBrush(QColor(15, 22, 34, 210))
        painter.drawRoundedRect(stat_rect, 6.0, 6.0)
        painter.setFont(QFont("Menlo", 9))
        lines = (
            [
                ("SOLVER", "Pure-Python XPBD"),
                ("CONSTRAINTS", "Edge + Bend + Vol"),
                ("BROADPHASE", "BVH AABB Tree"),
                ("VOL DRIFT", f"{vol_drift * 100.0:.3f} %"),
                ("LIGHTING", "Smooth + Shadows"),
            ]
            if act == 1
            else [
                ("SPACE", "R^4 (x, y, z, w)"),
                ("ROTATION", "SO(4): XW + YZ"),
                ("PROJECTION", "Stereographic"),
                ("4-VOL DRIFT", f"{vol_drift * 100.0:.3f} %"),
                ("BOUNDARY", "4D Hyperbox"),
            ]
        )
        for idx, (k, v) in enumerate(lines):
            yy = stat_rect.y() + 14 + idx * 25
            painter.setPen(QColor(148, 178, 212))
            painter.drawText(QRectF(px + 10, yy, pw - 20, 18), Qt.AlignmentFlag.AlignLeft, k)
            painter.setPen(QColor(238, 244, 252))
            painter.drawText(QRectF(px + 10, yy, pw - 20, 18), Qt.AlignmentFlag.AlignRight, v)
        cb_y = 602

    _draw_colorbar(painter, QRectF(px, cb_y, pw, 14), "w4d" if act == 3 else "stress")

    # Subtle bottom-left film caption on main viewport
    captions = {
        1: "Act I — Elastic cloth drape over rigid sphere & prism + bouncing tetrahedral soft bodies (von Mises stress)",
        2: "Act II — Coupled 2D elastic triangle slab & 3D wave-impact membrane with traveling stress rings",
        3: "Act III — 4D elastic tesseract under SO(4) double-plane spin (XW + YZ), stereographically projected",
    }
    cap_rect = QRectF(22, HEIGHT - 54, PANEL_X - 44, 36)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(10, 14, 24, 176))
    painter.drawRoundedRect(cap_rect, 6.0, 6.0)
    f_cap = QFont("Helvetica", 12)
    f_cap.setBold(True)
    painter.setFont(f_cap)
    painter.setPen(QColor(236, 242, 250))
    painter.drawText(cap_rect, Qt.AlignmentFlag.AlignCenter, captions[act])

    painter.end()
    return img


def _stress_colors(mesh, scale_floor: float) -> list[tuple[float, float, float]]:
    vs = mesh.vertex_stress()
    if not vs:
        return []
    sv = sorted(vs)
    p95 = sv[min(len(sv) - 1, int(0.95 * len(sv)))]
    peak = max(p95, scale_floor)
    return [render3d.colormap_stress(min(1.0, (s / peak) ** 0.82)) for s in vs]


def _build_hyperbox_edges(bmin, bmax):
    """Build 32 projected 3D edges of a 4D bounding hyperbox for clean viewport framing."""
    verts = []
    for idx in range(16):
        x = bmax[0] if (idx & 1) else bmin[0]
        y = bmax[1] if (idx & 2) else bmin[1]
        z = bmax[2] if (idx & 4) else bmin[2]
        w = bmax[3] if (idx & 8) else bmin[3]
        fac = 5.6 / max(2.2, 5.6 - w)
        verts.append((x * fac * 0.56, 2.25 + (y - 0.35) * fac * 0.56, z * fac * 0.56))
    edges = [(i, j) for i in range(16) for j in range(i + 1, 16) if bin(i ^ j).count("1") == 1]
    return verts, edges


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render 45 s 3-act 3D/4D mesh cinema film + scene.usda")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="Output directory")
    parser.add_argument("--crf", type=int, default=19, help="x264 CRF quality")
    args = parser.parse_args(argv)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4_path = out_dir / "film.mp4"
    usda_path = out_dir / "scene.usda"

    app = QGuiApplication.instance() or QGuiApplication([])
    renderer = render3d.Renderer(WIDTH, HEIGHT, samples=4)

    # --- Act I Solvers ---
    sphere_center = (-0.85, 1.25, 0.0)
    sphere_r = 1.15
    prism_min = (1.15, 0.0, -0.75)
    prism_max = (2.55, 1.35, 0.65)
    cloth = ClothMesh3D.grid(
        nx=20,
        ny=20,
        width=4.6,
        height=4.6,
        y=3.55,
        center_xz=(-0.25, 0.0),
        mass_per_vertex=0.22,
        stiffness=7500.0,
        bend_stiffness=820.0,
        damping=0.45,
        restitution=0.18,
        friction=0.55,
        floor_y=0.0,
        contact_radius=0.055,
    )
    cloth.add_sphere_obstacle(sphere_center, sphere_r)
    cloth.add_box_obstacle(prism_min, prism_max)

    tet_a = TetMesh3D.box(
        nx=2, ny=2, nz=2, size=(1.1, 1.1, 1.1), center=(-2.65, 3.6, 2.55),
        mass_per_vertex=0.55, stiffness=5200.0, volume_stiffness=26000.0,
        damping=0.05, restitution=0.84, friction=0.22, floor_y=0.0, contact_radius=0.03,
    )
    tet_a.add_sphere_obstacle(sphere_center, sphere_r)
    tet_a.add_box_obstacle(prism_min, prism_max)
    for v in tet_a.vel:
        v[0], v[1], v[2] = 0.65, -0.5, -0.35
    tet_b = TetMesh3D.box(
        nx=2, ny=2, nz=2, size=(0.95, 0.95, 0.95), center=(2.85, 4.3, 2.45),
        mass_per_vertex=0.45, stiffness=3400.0, volume_stiffness=18000.0,
        damping=0.04, restitution=0.88, friction=0.20, floor_y=0.0, contact_radius=0.03,
    )
    tet_b.add_sphere_obstacle(sphere_center, sphere_r)
    tet_b.add_box_obstacle(prism_min, prism_max)
    for v in tet_b.vel:
        v[0], v[1], v[2] = -0.65, -0.2, -0.25

    # --- Act II Solvers (Coupled 2D Slab + 3D Wave-Impact Membrane) ---
    slab2d = Mesh2D.rectangle(
        nx=14, ny=6, width=2.8, height=0.85, center=(0.0, 2.35),
        mass_per_vertex=0.5, stiffness=6200.0, area_stiffness=14000.0,
        damping=0.02, gravity=(0.0, -7.5), restitution=0.78, friction=0.18,
        bounds=(-2.3, 0.0, 2.3, 3.6),
    )
    slab2d.add_circle_obstacle(0.0, 0.55, 0.55)
    for v in slab2d.vel:
        v[0] = 0.35

    slab_nx, slab_ny = 24, 24
    pinned_border = [
        j * slab_nx + i
        for j in range(slab_ny)
        for i in range(slab_nx)
        if i in (0, slab_nx - 1) or j in (0, slab_ny - 1)
    ]
    wave_slab = ClothMesh3D.grid(
        nx=slab_nx, ny=slab_ny, width=6.2, height=6.2, y=1.65,
        center_xz=(0.0, 0.0), mass_per_vertex=0.20, stiffness=4800.0,
        bend_stiffness=340.0, damping=0.05, gravity=(0.0, -1.2, 0.0),
        restitution=0.65, friction=0.1, floor_y=0.0, contact_radius=0.04,
    )
    for idx in pinned_border:
        wave_slab.inv_m[idx] = 0.0
        wave_slab.mass[idx] = 0.0

    # --- Act III Solvers (4D Tesseract + 4-Simplex Companion) ---
    hyper_box = ((-2.35, -1.65, -2.35, -1.75), (2.35, 2.45, 2.35, 1.75))
    tesseract = Mesh4D.tesseract(
        half_extent=0.92, center=(0.0, 0.55, 0.0, 0.0),
        initial_vel=(1.55, 1.75, -1.15, 1.25),
        mass_per_vertex=0.5, stiffness=5200.0, volume_stiffness=18000.0,
        damping=0.02, gravity=(0.0, -2.8, 0.0, 0.0),
        omega_xw=0.82, omega_yz=0.52, restitution=0.90, friction=0.08,
        hyperbox=hyper_box,
    )
    simplex4 = Mesh4D.pentachoron(
        size=1.25, center=(-1.1, 0.9, 0.8, -0.3),
        mass_per_vertex=0.4, stiffness=4600.0, volume_stiffness=16000.0,
        damping=0.02, gravity=(0.0, -2.4, 0.0, 0.0),
        omega_xw=-0.65, omega_yz=0.95, restitution=0.92, friction=0.08,
        hyperbox=hyper_box,
    )
    for v in simplex4.vel:
        v[0], v[1], v[2], v[3] = -1.2, 1.45, 0.9, -1.0

    ffmpeg_cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb32", "-r", str(FPS),
        "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mp4_path),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    energy_hist: list[float] = []
    stress_hist: list[float] = []
    contact_hist: list[float] = []

    cloth_usd: list[tuple[int, list[tuple[float, float, float]]]] = []
    tet_a_usd: list[tuple[int, list[tuple[float, float, float]]]] = []
    tet_b_usd: list[tuple[int, list[tuple[float, float, float]]]] = []
    slab_usd: list[tuple[int, list[tuple[float, float, float]]]] = []
    hyper_usd: list[tuple[int, list[tuple[float, float, float]]]] = []
    usd_stride = 6  # 5 Hz keyframes keep ASCII .usda crisp and fast in Blender

    studio_light = {
        "sun": LIGHT_DIR,
        "sunColour": (1.05, 0.96, 0.84),
        "skyColour": (0.24, 0.34, 0.56),
        "groundColour": (0.06, 0.075, 0.115),
        "fogColour": (0.022, 0.032, 0.062),
        "fogFar": 80.0,
        "rimShare": 0.32,
    }
    sky_grad = ((0.015, 0.024, 0.052), (0.042, 0.064, 0.118))
    dt = 1.0 / FPS
    hbox_verts, hbox_edges = _build_hyperbox_edges(*hyper_box)

    for frame in range(TOTAL_FRAMES):
        t_sec = frame / FPS
        mesh = array("f")
        spheres: list[tuple[float, ...]] = []
        ribbons = []
        vol_drift = 0.0

        if frame < ACT1_END:
            act = 1
            local_t = frame / ACT1_END
            cloth.step(dt, substeps=6, iterations=3)
            tet_a.step(dt, substeps=8, iterations=3)
            tet_b.step(dt, substeps=8, iterations=3)

            # Periodic gentle impulse at 6.5 s and 12.5 s so motion stays dynamic across all 18 s
            if frame in (195, 375):
                for v in tet_a.vel:
                    v[1] += 4.8
                    v[0] += 0.9 if frame == 195 else -1.1
                for v in tet_b.vel:
                    v[1] += 5.4
                    v[2] -= 0.75

            if frame % usd_stride == 0:
                cloth_usd.append((frame, cloth.positions3()))
                tet_a_usd.append((frame, tet_a.positions3()))
                tet_b_usd.append((frame, tet_b.positions3()))

            # Floor slab + obstacles + shadows
            render3d.append_floor_slab(mesh, half_size=16.0, y=0.0, base_rgb=(0.026, 0.036, 0.062))
            render3d.append_box_mesh(mesh, prism_min, prism_max, color=(0.20, 0.25, 0.35), glow=0.01)

            c_pts = cloth.positions3()
            c_cols = _stress_colors(cloth, 45.0)
            c_glows = [0.02 + 0.22 * max(0.0, c[0] - 0.35) for c in c_cols]
            render3d.append_triangle_mesh(mesh, c_pts, cloth.triangles, colors=c_cols, glows=c_glows, smooth=True)
            render3d.append_projected_shadow(mesh, c_pts, cloth.triangles, LIGHT_DIR, floor_y=0.0, shadow_rgb=(0.008, 0.011, 0.020))

            ta_pts = tet_a.positions3()
            ta_cols = _stress_colors(tet_a, 65.0)
            render3d.append_triangle_mesh(mesh, ta_pts, tet_a.surface_triangles, colors=ta_cols, default_glow=0.06, smooth=False)
            render3d.append_projected_shadow(mesh, ta_pts, tet_a.surface_triangles, LIGHT_DIR, floor_y=0.0, shadow_rgb=(0.008, 0.011, 0.020))

            tb_pts = tet_b.positions3()
            tb_cols = _stress_colors(tet_b, 65.0)
            render3d.append_triangle_mesh(mesh, tb_pts, tet_b.surface_triangles, colors=tb_cols, default_glow=0.06, smooth=False)
            render3d.append_projected_shadow(mesh, tb_pts, tet_b.surface_triangles, LIGHT_DIR, floor_y=0.0, shadow_rgb=(0.008, 0.011, 0.020))

            spheres.append((sphere_center[0], sphere_center[1], sphere_center[2], sphere_r, 0.28, 0.36, 0.50, 0.02))
            # Soft shadow disc proxy beneath sphere
            spheres.append((sphere_center[0] - LIGHT_DIR[0] * (sphere_center[1] / LIGHT_DIR[1]), 0.015,
                            sphere_center[2] - LIGHT_DIR[2] * (sphere_center[1] / LIGHT_DIR[1]),
                            sphere_r * 0.90, 0.008, 0.010, 0.018, 0.0))

            az = -0.78 + local_t * 2.15
            el = 0.44 - 0.12 * math.sin(local_t * math.pi)
            rad = 10.2 - 1.1 * math.sin(local_t * math.pi)
            cam = render3d.orbit_camera((0.0, 1.30, 0.35), rad, az, el, fov=38.0)

            e_val = cloth.energy() + tet_a.energy() + tet_b.energy()
            s_val = max(cloth.max_stress(), tet_a.max_stress(), tet_b.max_stress())
            ct_val = float(cloth.contact_count + tet_a.contact_count + tet_b.contact_count)
            vol_drift = max(tet_a.volume_drift(), tet_b.volume_drift())
            if frame == ACT1_END - 1:
                energy_hist.clear()
                stress_hist.clear()
                contact_hist.clear()

        elif frame < ACT2_END:
            act = 2
            local_f = frame - ACT1_END
            local_t = local_f / (ACT2_END - ACT1_END)

            # Timed concentric wave impacts on the 3D deformable slab
            impacts = (
                (8, 0.0, 0.0, -16.5),
                (105, -1.45, 1.15, -18.0),
                (215, 1.55, -1.25, -17.5),
                (300, 0.0, 0.0, -16.0),
            )
            for imp_f, ix, iz, iv in impacts:
                if local_f == imp_f:
                    for i, p in enumerate(wave_slab.pos):
                        if wave_slab.inv_m[i] == 0.0:
                            continue
                        d2 = (p[0] - ix) ** 2 + (p[2] - iz) ** 2
                        if d2 < 1.6:
                            wave_slab.vel[i][1] += iv * math.exp(-d2 / 0.48)
                    # Also bounce the coupled 2D slab
                    for v in slab2d.vel:
                        v[1] += 3.2
                        v[0] += 0.45 if (imp_f % 2 == 0) else -0.45

            slab2d.step(dt, substeps=8, iterations=3)
            wave_slab.step(dt, substeps=6, iterations=3)

            if frame % usd_stride == 0:
                slab_usd.append((frame, wave_slab.positions3()))

            render3d.append_floor_slab(mesh, half_size=16.0, y=0.0, base_rgb=(0.025, 0.035, 0.060))
            w_pts = wave_slab.positions3()
            w_cols = _stress_colors(wave_slab, 38.0)
            w_glows = [0.02 + 0.36 * max(0.0, c[0] - 0.30) for c in w_cols]
            render3d.append_triangle_mesh(mesh, w_pts, wave_slab.triangles, colors=w_cols, glows=w_glows, smooth=True)
            render3d.append_projected_shadow(mesh, w_pts, wave_slab.triangles, LIGHT_DIR, floor_y=0.0, shadow_rgb=(0.008, 0.011, 0.020))

            # Glowing perimeter frame bars holding the membrane slab
            frame_v = [(-3.1, 1.65, -3.1), (3.1, 1.65, -3.1), (3.1, 1.65, 3.1), (-3.1, 1.65, 3.1)]
            render3d.append_tube_segments(mesh, frame_v, [(0, 1), (1, 2), (2, 3), (3, 0)], radius=0.08, default_color=(0.24, 0.34, 0.50), glow=0.04)

            # Traveling glowing striker spheres falling through the wave impact points
            for imp_f, ix, iz, _ in impacts:
                age = (local_f - imp_f) / FPS
                if -0.4 <= age <= 1.1:
                    sy = 1.65 + 2.4 * (age ** 2) if age < 0 else max(0.55, 1.65 - 2.1 * age + 3.2 * (age ** 2))
                    spheres.append((ix, sy, iz, 0.32, 1.0, 0.72, 0.28, 0.22))

            az = 0.35 + local_t * 1.95
            el = 0.56 - 0.16 * math.sin(local_t * math.pi)
            cam = render3d.orbit_camera((0.0, 1.25, 0.0), 10.2, az, el, fov=38.0)

            e_val = wave_slab.energy() + slab2d.energy()
            s_val = max(wave_slab.max_stress(), slab2d.max_stress())
            ct_val = float(wave_slab.contact_count + slab2d.contact_count)
            vol_drift = max(wave_slab.volume_drift(), slab2d.volume_drift())
            if frame == ACT2_END - 1:
                energy_hist.clear()
                stress_hist.clear()
                contact_hist.clear()

        else:
            act = 3
            local_f = frame - ACT2_END
            local_t = local_f / (TOTAL_FRAMES - ACT2_END)

            tesseract.step(dt, substeps=6, iterations=3)
            simplex4.step(dt, substeps=6, iterations=3)

            verts3, w_vals, t_edges, t_tris = tesseract.project_stereographic(eye_w=3.9, scale=1.08)
            verts3_lifted = [(p[0], p[1] + 2.35, p[2]) for p in verts3]
            if frame % usd_stride == 0:
                hyper_usd.append((frame, verts3_lifted))

            render3d.append_floor_slab(mesh, half_size=16.0, y=0.0, base_rgb=(0.022, 0.028, 0.054))
            # Subtle projected 4D hyperbox reference cage
            render3d.append_tube_segments(mesh, hbox_verts, hbox_edges, radius=0.014, default_color=(0.14, 0.24, 0.44), glow=0.12, sides=6)

            w_cols = [render3d.colormap_w4d(w / 1.65) for w in w_vals]
            render3d.append_tube_segments(mesh, verts3_lifted, t_edges, radius=0.050, vertex_colors=w_cols, glow=0.28, sides=8)

            # Projected ground shadow of the tesseract struts
            render3d.append_projected_shadow(mesh, verts3_lifted, t_tris, LIGHT_DIR, floor_y=0.0, shadow_rgb=(0.009, 0.012, 0.024))

            # Companion 4-simplex (pentachoron) projected cleanly in the same 4D hyperbox
            s_v3, s_w, s_edges, _s_tris = simplex4.project_stereographic(eye_w=3.9, scale=0.95)
            s_v3_lifted = [(p[0], p[1] + 2.35, p[2]) for p in s_v3]
            s_cols = [render3d.colormap_w4d(w / 1.65) for w in s_w]
            render3d.append_tube_segments(mesh, s_v3_lifted, s_edges, radius=0.036, vertex_colors=s_cols, glow=0.42, sides=6)

            # Glowing vertex nodes scaled gently by stereographic depth
            for p, w, col in zip(verts3_lifted, w_vals, w_cols):
                r_node = 0.08 + 0.055 * max(0.0, min(1.0, (w + 1.6) / 3.2))
                spheres.append((p[0], p[1], p[2], r_node, col[0], col[1], col[2], 0.55))
            for p, col in zip(s_v3_lifted, s_cols):
                spheres.append((p[0], p[1], p[2], 0.075, col[0], col[1], col[2], 0.65))

            # Additive luminous energy ribbons tracing inner diagonal struts of the tesseract
            for u, v in t_edges[::2]:
                cu, cv = w_cols[u], w_cols[v]
                ribbons.append([(verts3_lifted[u], 0.024, (cu[0], cu[1], cu[2], 0.35)),
                                (verts3_lifted[v], 0.024, (cv[0], cv[1], cv[2], 0.35))])

            az = -0.45 + local_t * 2.6
            el = 0.34 + 0.12 * math.sin(local_t * 2.0 * math.pi)
            cam = render3d.orbit_camera((0.0, 2.25, 0.0), 10.6 - 0.9 * math.sin(local_t * math.pi), az, el, fov=40.0)

            e_val = tesseract.energy() + simplex4.energy()
            s_val = max(tesseract.max_stress(), simplex4.max_stress())
            ct_val = float(tesseract.contact_count + simplex4.contact_count)
            vol_drift = max(tesseract.volume_drift(), simplex4.volume_drift())

        energy_hist.append(e_val)
        stress_hist.append(s_val)
        contact_hist.append(ct_val)

        renderer.draw(
            cam,
            spheres,
            ribbons=ribbons,
            ground=(0.0, 1.0, (0.14, 0.22, 0.38), (0.0, 0.0, 0.0)),
            viewport=(0, 0, PANEL_X, HEIGHT),
            sky=sky_grad,
            mesh=mesh,
            light=studio_light,
        )
        img = renderer.finish(exposure=0.58, bloom=0.16, vignette=0.35, physical=False)
        img = _paint_overlay(
            img, frame, act, t_sec, energy_hist, stress_hist, contact_hist,
            vol_drift, mesh2d=slab2d if act == 2 else None,
        )
        raw = img.bits().tobytes() if hasattr(img.bits(), "tobytes") else bytes(img.constBits())
        proc.stdin.write(raw)

        if frame % 150 == 0 or frame == TOTAL_FRAMES - 1:
            print(f"[{frame + 1:4d}/{TOTAL_FRAMES}] act={act} t={t_sec:5.2f}s E={e_val:.1f} stress={s_val:.0f} contacts={int(ct_val)}", flush=True)

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed (rc={rc}): {stderr}")

    _export_usda(
        usda_path,
        cloth_usd, cloth.triangles,
        tet_a_usd, tet_a.surface_triangles,
        tet_b_usd, tet_b.surface_triangles,
        slab_usd, wave_slab.triangles,
        hyper_usd, tesseract.triangles,
    )
    print(f"Rendered {mp4_path} ({mp4_path.stat().st_size / (1024 * 1024):.2f} MiB)")
    print(f"Exported {usda_path} ({usda_path.stat().st_size / 1024:.1f} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
