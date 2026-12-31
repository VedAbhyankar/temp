"""PySide6 interactive 3D mesh sculpting widget (`SculptStudioWidget`).

Strictly respects layer boundaries: zero imports from `mathematics` or `physics`.
Uses pure `QPainter` software shading so offscreen rendering works reliably everywhere.
"""

from __future__ import annotations

import math
from pathlib import Path

from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QImage,
    QLinearGradient,
    QPainter,
    QPen,
    QPolygonF,
)
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from simulation.solvers.mesh_sculpt import BRUSH_NAMES, MeshSculptor

Vec3 = tuple[float, float, float]


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _dot3(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross3(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit3(v: Vec3, fallback: Vec3 = (0.0, 1.0, 0.0)) -> Vec3:
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if ln <= 1e-18:
        return fallback
    return (v[0] / ln, v[1] / ln, v[2] / ln)


class _SculptCanvas(QWidget):
    """Software-shaded 3D viewport with camera orbit, ray-picked sculpting, and brush ring."""

    mesh_changed = Signal()

    def __init__(self, sculptor: MeshSculptor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.sculptor = sculptor
        self.brush = "inflate"
        self.radius = 0.65
        self.strength = 0.55
        self.invert = False
        self.show_wire = True

        self.yaw = 0.62
        self.pitch = 0.38
        self.distance = 4.2
        self.target: Vec3 = (0.0, 0.0, 0.0)
        self.fov_deg = 42.0

        self._hover_hit: Vec3 | None = None
        self._hover_normal: Vec3 | None = None
        self._last_pos: QPointF | None = None
        self._last_hit: Vec3 | None = None
        self._mode: str | None = None

        self.setMinimumSize(360, 280)
        self.setMouseTracking(True)

    def _camera_basis(self) -> tuple[Vec3, Vec3, Vec3, Vec3]:
        cp = math.cos(self.pitch)
        sp = math.sin(self.pitch)
        sy = math.sin(self.yaw)
        cy = math.cos(self.yaw)
        eye = (
            self.target[0] + self.distance * cp * sy,
            self.target[1] + self.distance * sp,
            self.target[2] + self.distance * cp * cy,
        )
        fwd = _unit3(
            (
                self.target[0] - eye[0],
                self.target[1] - eye[1],
                self.target[2] - eye[2],
            ),
            (0.0, 0.0, -1.0),
        )
        right = _unit3(_cross3(fwd, (0.0, 1.0, 0.0)), (1.0, 0.0, 0.0))
        up = _unit3(_cross3(right, fwd), (0.0, 1.0, 0.0))
        return eye, right, up, fwd

    def _project(
        self, p: Vec3, width: float, height: float, eye: Vec3, right: Vec3, up: Vec3, fwd: Vec3
    ) -> tuple[float, float, float] | None:
        rel = (p[0] - eye[0], p[1] - eye[1], p[2] - eye[2])
        zc = _dot3(rel, fwd)
        if zc <= 0.05:
            return None
        xc = _dot3(rel, right)
        yc = _dot3(rel, up)
        f = 0.5 * height / math.tan(math.radians(self.fov_deg) * 0.5)
        sx = 0.5 * width + (xc / zc) * f
        sy = 0.5 * height - (yc / zc) * f
        return sx, sy, zc

    def _pixel_ray(self, px: float, py: float) -> tuple[Vec3, Vec3]:
        w = max(1.0, float(self.width()))
        h = max(1.0, float(self.height()))
        eye, right, up, fwd = self._camera_basis()
        f = 0.5 * h / math.tan(math.radians(self.fov_deg) * 0.5)
        dx = (px - 0.5 * w) / f
        dy = (0.5 * h - py) / f
        direction = _unit3(
            (
                fwd[0] + right[0] * dx + up[0] * dy,
                fwd[1] + right[1] * dx + up[1] * dy,
                fwd[2] + right[2] * dx + up[2] * dy,
            ),
            fwd,
        )
        return eye, direction

    def render_into(self, painter: QPainter, width: int, height: int) -> None:
        bg = QLinearGradient(0.0, 0.0, 0.0, float(height))
        bg.setColorAt(0.0, QColor(24, 28, 38))
        bg.setColorAt(1.0, QColor(14, 16, 22))
        painter.fillRect(0, 0, width, height, bg)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        eye, right, up, fwd = self._camera_basis()
        wf, hf = float(width), float(height)

        # Subtle ground grid
        grid_pen = QPen(QColor(52, 60, 78, 95), 1.0)
        painter.setPen(grid_pen)
        gy = -1.15
        for k in range(-4, 5):
            coord = k * 0.75
            a = self._project((coord, gy, -3.0), wf, hf, eye, right, up, fwd)
            b = self._project((coord, gy, 3.0), wf, hf, eye, right, up, fwd)
            if a and b:
                painter.drawLine(QPointF(a[0], a[1]), QPointF(b[0], b[1]))
            c = self._project((-3.0, gy, coord), wf, hf, eye, right, up, fwd)
            d = self._project((3.0, gy, coord), wf, hf, eye, right, up, fwd)
            if c and d:
                painter.drawLine(QPointF(c[0], c[1]), QPointF(d[0], d[1]))

        # Painter's algorithm shaded triangles
        vs = self.sculptor.vertices
        proj = [
            self._project((p[0], p[1], p[2]), wf, hf, eye, right, up, fwd) for p in vs
        ]
        key_dir = _unit3((0.55, 0.78, 0.45))
        rim_dir = _unit3((-0.65, 0.35, -0.55))
        faces: list[tuple[float, QPolygonF, QColor]] = []

        for a, b, c in self.sculptor.triangles:
            pa_s, pb_s, pc_s = proj[a], proj[b], proj[c]
            if pa_s is None or pb_s is None or pc_s is None:
                continue
            va, vb, vc = vs[a], vs[b], vs[c]
            e1 = (vb[0] - va[0], vb[1] - va[1], vb[2] - va[2])
            e2 = (vc[0] - va[0], vc[1] - va[1], vc[2] - va[2])
            fn = _unit3(_cross3(e1, e2), (0.0, 1.0, 0.0))
            cx = (va[0] + vb[0] + vc[0]) / 3.0
            cy = (va[1] + vb[1] + vc[1]) / 3.0
            cz = (va[2] + vb[2] + vc[2]) / 3.0
            view_dir = _unit3((eye[0] - cx, eye[1] - cy, eye[2] - cz))
            if _dot3(fn, view_dir) < -0.05:
                continue

            ndotl = max(0.0, _dot3(fn, key_dir))
            rim = max(0.0, _dot3(fn, rim_dir))
            half_v = _unit3((key_dir[0] + view_dir[0], key_dir[1] + view_dir[1], key_dir[2] + view_dir[2]))
            spec = max(0.0, _dot3(fn, half_v)) ** 28.0
            hemi = 0.5 + 0.5 * fn[1]

            # Clay studio shading with cool shadow fill and warm key highlight
            r = 0.16 * hemi + 0.58 * ndotl + 0.08 * rim + 0.30 * spec + 0.10
            g = 0.18 * hemi + 0.50 * ndotl + 0.12 * rim + 0.28 * spec + 0.09
            bl = 0.24 * hemi + 0.44 * ndotl + 0.20 * rim + 0.26 * spec + 0.10
            col = QColor(
                int(_clamp(r, 0.0, 1.0) * 255.0),
                int(_clamp(g, 0.0, 1.0) * 255.0),
                int(_clamp(bl, 0.0, 1.0) * 255.0),
            )
            poly = QPolygonF(
                [QPointF(pa_s[0], pa_s[1]), QPointF(pb_s[0], pb_s[1]), QPointF(pc_s[0], pc_s[1])]
            )
            depth = (pa_s[2] + pb_s[2] + pc_s[2]) / 3.0
            faces.append((depth, poly, col))

        faces.sort(key=lambda item: item[0], reverse=True)
        wire_pen = QPen(QColor(22, 24, 30, 68), 0.7) if self.show_wire else Qt.PenStyle.NoPen
        for _depth, poly, col in faces:
            painter.setBrush(col)
            painter.setPen(wire_pen)
            painter.drawPolygon(poly)

        # Draw brush ring overlay when hovering over surface
        if self._hover_hit is not None and self._hover_normal is not None:
            hc = self._hover_hit
            hn = self._hover_normal
            ref: Vec3 = (0.0, 1.0, 0.0) if abs(hn[1]) < 0.9 else (1.0, 0.0, 0.0)
            tu = _unit3(_cross3(hn, ref))
            tv = _unit3(_cross3(hn, tu))
            ring_pts: list[QPointF] = []
            for k in range(33):
                ang = (2.0 * math.pi * k) / 32.0
                ca, sa = math.cos(ang), math.sin(ang)
                rp: Vec3 = (
                    hc[0] + self.radius * (ca * tu[0] + sa * tv[0]),
                    hc[1] + self.radius * (ca * tu[1] + sa * tv[1]),
                    hc[2] + self.radius * (ca * tu[2] + sa * tv[2]),
                )
                sp = self._project(rp, wf, hf, eye, right, up, fwd)
                if sp is not None:
                    ring_pts.append(QPointF(sp[0], sp[1]))
            if len(ring_pts) >= 2:
                painter.setPen(QPen(QColor(96, 212, 255, 220), 2.0))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawPolyline(QPolygonF(ring_pts))

        # Minimal HUD caption
        painter.setPen(QColor(200, 212, 230, 210))
        painter.drawText(
            12,
            20,
            f"Brush: {self.brush}  R={self.radius:.2f}  S={self.strength:.2f}  "
            f"SymX={'ON' if self.sculptor.symmetry_x else 'OFF'}  "
            f"Verts={len(vs)} Tris={len(self.sculptor.triangles)}",
        )

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        self.render_into(painter, self.width(), self.height())
        painter.end()

    def mousePressEvent(self, event) -> None:
        pos = event.position()
        self._last_pos = pos
        if event.button() == Qt.MouseButton.RightButton or (
            event.modifiers() & Qt.KeyboardModifier.AltModifier
        ):
            self._mode = "orbit"
            return
        if event.button() == Qt.MouseButton.LeftButton:
            origin, direction = self._pixel_ray(pos.x(), pos.y())
            picked = self.sculptor.pick_surface(origin, direction)
            if picked is not None:
                hit, nrm, _tri = picked
                self._hover_hit = hit
                self._hover_normal = nrm
                self._last_hit = hit
                self._mode = "sculpt"
                self.sculptor.begin_stroke()
                if self.brush != "grab":
                    self.sculptor.apply_brush(
                        self.brush,
                        hit,
                        radius=self.radius,
                        strength=self.strength,
                        invert=self.invert,
                        auto_snapshot=False,
                    )
                    self.mesh_changed.emit()
                self.update()
            else:
                self._mode = "orbit"

    def mouseMoveEvent(self, event) -> None:
        pos = event.position()
        if self._mode == "orbit" and self._last_pos is not None:
            dx = pos.x() - self._last_pos.x()
            dy = pos.y() - self._last_pos.y()
            self.yaw -= dx * 0.01
            self.pitch = _clamp(self.pitch + dy * 0.01, -1.35, 1.35)
            self._last_pos = pos
            self.update()
            return
        if self._mode == "sculpt" and self._last_pos is not None:
            origin, direction = self._pixel_ray(pos.x(), pos.y())
            picked = self.sculptor.pick_surface(origin, direction)
            if self.brush == "grab" and self._last_hit is not None:
                _eye, right, up, _fwd = self._camera_basis()
                scale = self.distance * 0.0022
                ddx = (pos.x() - self._last_pos.x()) * scale
                ddy = -(pos.y() - self._last_pos.y()) * scale
                delta: Vec3 = (
                    right[0] * ddx + up[0] * ddy,
                    right[1] * ddx + up[1] * ddy,
                    right[2] * ddx + up[2] * ddy,
                )
                self.sculptor.apply_brush(
                    "grab",
                    self._last_hit,
                    radius=self.radius,
                    strength=self.strength,
                    delta=delta,
                    invert=self.invert,
                    auto_snapshot=False,
                )
                self._last_hit = (
                    self._last_hit[0] + delta[0],
                    self._last_hit[1] + delta[1],
                    self._last_hit[2] + delta[2],
                )
                self._hover_hit = self._last_hit
                self.mesh_changed.emit()
            elif picked is not None:
                hit, nrm, _tri = picked
                self._hover_hit = hit
                self._hover_normal = nrm
                self._last_hit = hit
                self.sculptor.apply_brush(
                    self.brush,
                    hit,
                    radius=self.radius,
                    strength=self.strength,
                    invert=self.invert,
                    auto_snapshot=False,
                )
                self.mesh_changed.emit()
            self._last_pos = pos
            self.update()
            return

        # Hover pick for live brush ring
        origin, direction = self._pixel_ray(pos.x(), pos.y())
        picked = self.sculptor.pick_surface(origin, direction)
        if picked is not None:
            self._hover_hit, self._hover_normal, _tri = picked
        else:
            self._hover_hit = None
            self._hover_normal = None
        self.update()

    def mouseReleaseEvent(self, _event) -> None:
        if self._mode == "sculpt":
            self.sculptor.end_stroke()
            self.mesh_changed.emit()
        self._mode = None
        self._last_pos = None
        self._last_hit = None

    def wheelEvent(self, event) -> None:
        delta = event.angleDelta().y()
        factor = 0.9 if delta > 0 else 1.11
        self.distance = _clamp(self.distance * factor, 1.5, 16.0)
        self.update()


class SculptStudioWidget(QWidget):
    """Complete PySide6 mesh sculpting studio panel wrapping `MeshSculptor`."""

    def __init__(
        self, sculptor: MeshSculptor | None = None, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Mesh Sculpt Studio")
        self.sculptor = sculptor if sculptor is not None else MeshSculptor.icosphere(2, 1.0)

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        # Toolbar: brush selector buttons
        tool_row = QHBoxLayout()
        self._brush_group = QButtonGroup(self)
        self._brush_buttons: dict[str, QPushButton] = {}
        for name in BRUSH_NAMES:
            btn = QPushButton(name.capitalize())
            btn.setCheckable(True)
            if name == "inflate":
                btn.setChecked(True)
            btn.clicked.connect(lambda _checked=False, b=name: self.set_brush(b))
            self._brush_group.addButton(btn)
            self._brush_buttons[name] = btn
            tool_row.addWidget(btn)
        root.addLayout(tool_row)

        # Sliders and toggles
        ctrl_row = QHBoxLayout()
        ctrl_row.addWidget(QLabel("Radius"))
        self.radius_slider = QSlider(Qt.Orientation.Horizontal)
        self.radius_slider.setRange(10, 200)
        self.radius_slider.setValue(65)
        self.radius_slider.valueChanged.connect(self._sync_controls)
        ctrl_row.addWidget(self.radius_slider)

        ctrl_row.addWidget(QLabel("Strength"))
        self.strength_slider = QSlider(Qt.Orientation.Horizontal)
        self.strength_slider.setRange(5, 100)
        self.strength_slider.setValue(55)
        self.strength_slider.valueChanged.connect(self._sync_controls)
        ctrl_row.addWidget(self.strength_slider)

        self.symmetry_box = QCheckBox("X-Symmetry")
        self.symmetry_box.setChecked(self.sculptor.symmetry_x)
        self.symmetry_box.toggled.connect(self._sync_controls)
        ctrl_row.addWidget(self.symmetry_box)

        self.invert_box = QCheckBox("Invert")
        self.invert_box.toggled.connect(self._sync_controls)
        ctrl_row.addWidget(self.invert_box)
        root.addLayout(ctrl_row)

        # 3D canvas
        self.canvas = _SculptCanvas(self.sculptor, self)
        self.canvas.mesh_changed.connect(self._sync_history_buttons)
        root.addWidget(self.canvas, stretch=1)

        # Action row: undo, redo, reset, export
        action_row = QHBoxLayout()
        self.undo_btn = QPushButton("Undo")
        self.undo_btn.clicked.connect(self.undo)
        action_row.addWidget(self.undo_btn)

        self.redo_btn = QPushButton("Redo")
        self.redo_btn.clicked.connect(self.redo)
        action_row.addWidget(self.redo_btn)

        self.reset_btn = QPushButton("Reset")
        self.reset_btn.clicked.connect(self.reset_mesh)
        action_row.addWidget(self.reset_btn)

        action_row.addStretch(1)

        self.export_obj_btn = QPushButton("Export OBJ")
        self.export_obj_btn.clicked.connect(self._on_export_obj)
        action_row.addWidget(self.export_obj_btn)

        self.export_usda_btn = QPushButton("Export USDA")
        self.export_usda_btn.clicked.connect(self._on_export_usda)
        action_row.addWidget(self.export_usda_btn)
        root.addLayout(action_row)

        self._sync_controls()
        self._sync_history_buttons()
        self.resize(760, 560)

    def set_brush(self, name: str) -> None:
        if name not in BRUSH_NAMES:
            raise ValueError(f"unknown brush {name!r}")
        self.canvas.brush = name
        if name in self._brush_buttons:
            self._brush_buttons[name].setChecked(True)
        self.canvas.update()

    def _sync_controls(self) -> None:
        self.canvas.radius = self.radius_slider.value() / 100.0
        self.canvas.strength = self.strength_slider.value() / 100.0
        self.sculptor.symmetry_x = self.symmetry_box.isChecked()
        self.canvas.invert = self.invert_box.isChecked()
        self.canvas.update()

    def _sync_history_buttons(self) -> None:
        self.undo_btn.setEnabled(self.sculptor.can_undo)
        self.redo_btn.setEnabled(self.sculptor.can_redo)

    def undo(self) -> bool:
        ok = self.sculptor.undo()
        self._sync_history_buttons()
        self.canvas.update()
        return ok

    def redo(self) -> bool:
        ok = self.sculptor.redo()
        self._sync_history_buttons()
        self.canvas.update()
        return ok

    def reset_mesh(self) -> None:
        self.sculptor.reset()
        self._sync_history_buttons()
        self.canvas.update()

    def export_obj(self, path: str | Path) -> Path:
        return self.sculptor.export_obj(str(path))

    def export_usda(self, path: str | Path) -> Path:
        return self.sculptor.export_usda(str(path))

    def _on_export_obj(self) -> None:
        target, _ = QFileDialog.getSaveFileName(self, "Export Sculpted OBJ", "sculpt.obj", "OBJ (*.obj)")
        if target:
            self.export_obj(target)

    def _on_export_usda(self) -> None:
        target, _ = QFileDialog.getSaveFileName(
            self, "Export Sculpted USDA", "sculpt.usda", "OpenUSD (*.usda)"
        )
        if target:
            self.export_usda(target)

    def render_image(self, width: int = 640, height: int = 480) -> QImage:
        """Render the 3D preview canvas directly to an offscreen `QImage`."""
        img = QImage(width, height, QImage.Format.Format_RGBA8888)
        img.fill(QColor(18, 20, 28))
        painter = QPainter(img)
        self.canvas.render_into(painter, width, height)
        painter.end()
        return img

    def save_png(self, path: str | Path, width: int = 640, height: int = 480) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        img = self.render_image(width=width, height=height)
        img.save(str(target), "PNG")
        return target
