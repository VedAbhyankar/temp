"""Interactive PySide6 CAD Studio view for parametric CSG authoring and adaptive tet meshing.

Reads simulation.solvers.cad_author and simulation.solvers.tet_mesh3d directly,
keeping zero imports from mathematics or physics and zero reference to engine particles.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QMouseEvent,
    QPainter,
    QPen,
    QPolygonF,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QSplitter,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from simulation.solvers.cad_author import (
    BoxPart,
    CADDocument,
    CylinderPart,
    SpherePart,
)
from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D
from viz.chrome import theme

Vec3 = tuple[float, float, float]
Tri = tuple[int, int, int]


def default_cad_document() -> CADDocument:
    """Return a default parametric flange bracket model with boss and through-bore."""
    doc = CADDocument(
        name="Flange Bracket",
        params={
            "plate_w": 2.0,
            "plate_h": 1.4,
            "plate_t": 0.36,
            "boss_r": 0.48,
            "boss_h": 0.72,
            "bore_r": 0.25,
        },
    )
    plate = BoxPart("plate", ("plate_w", "plate_h", "plate_t"), (0.0, 0.0, 0.0))
    boss = CylinderPart("boss", "boss_r", "boss_h", (0.0, 0.0, "0.35 * boss_h"))
    bore = CylinderPart("bore", "bore_r", "boss_h + plate_t + 0.5", (0.0, 0.0, 0.12))
    doc.add_part(plate)
    doc.add_part(boss)
    doc.add_part(bore)
    flange = doc.union(plate, boss, name="flange_body")
    doc.subtract(flange, bore, name="flange_with_bore")
    return doc


def _camera_basis(yaw_deg: float, pitch_deg: float) -> tuple[Vec3, Vec3, Vec3]:
    """Return orthonormal right, up, and forward camera basis vectors."""
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    # Forward looks from camera toward origin; right is horizontal across screen.
    fwd = (-cp * cy, -cp * sy, -sp)
    right = (-sy, cy, 0.0)
    up = (
        right[1] * fwd[2] - right[2] * fwd[1],
        right[2] * fwd[0] - right[0] * fwd[2],
        right[0] * fwd[1] - right[1] * fwd[0],
    )
    return (right, up, fwd)


def _sub3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot3(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross3(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


class _CADCanvas3D(QWidget):
    """Interactive QPainter 3D viewport supporting orthographic and perspective projection."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumSize(460, 380)
        self.setMouseTracking(True)
        self._vertices: list[Vec3] = []
        self._triangles: list[Tri] = []
        self._tet_vertices: list[Vec3] = []
        self._tet_faces: list[Tri] = []
        self._center: Vec3 = (0.0, 0.0, 0.0)
        self._radius: float = 1.5
        self._yaw: float = -38.0
        self._pitch: float = 28.0
        self._zoom: float = 1.0
        self._perspective: bool = True
        self._show_wireframe: bool = True
        self._show_tet_overlay: bool = False
        self._hud_lines: list[str] = []
        self._drag_pos: QPointF | None = None

    def set_mesh(self, vertices: list[Vec3], triangles: list[Tri]) -> None:
        self._vertices = list(vertices)
        self._triangles = list(triangles)
        if self._vertices:
            xs = [p[0] for p in self._vertices]
            ys = [p[1] for p in self._vertices]
            zs = [p[2] for p in self._vertices]
            cx = 0.5 * (min(xs) + max(xs))
            cy = 0.5 * (min(ys) + max(ys))
            cz = 0.5 * (min(zs) + max(zs))
            self._center = (cx, cy, cz)
            rad = max(
                math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
                for x, y, z in self._vertices
            )
            self._radius = max(0.25, rad)
        self.update()

    def set_tet_overlay(self, vertices: list[Vec3], boundary_faces: list[Tri], enabled: bool) -> None:
        self._tet_vertices = list(vertices)
        self._tet_faces = list(boundary_faces)
        self._show_tet_overlay = bool(enabled)
        self.update()

    def set_perspective(self, enabled: bool) -> None:
        self._perspective = bool(enabled)
        self.update()

    def set_wireframe(self, enabled: bool) -> None:
        self._show_wireframe = bool(enabled)
        self.update()

    def set_hud_lines(self, lines: list[str]) -> None:
        self._hud_lines = list(lines)
        self.update()

    def reset_view(self) -> None:
        self._yaw = -38.0
        self._pitch = 28.0
        self._zoom = 1.0
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.position()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_pos is not None:
            delta = event.position() - self._drag_pos
            self._drag_pos = event.position()
            self._yaw += delta.x() * 0.55
            self._pitch = max(-85.0, min(85.0, self._pitch + delta.y() * 0.55))
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def wheelEvent(self, event: QWheelEvent) -> None:
        step = event.angleDelta().y() / 120.0
        self._zoom = max(0.35, min(4.0, self._zoom * (1.12**step)))
        self.update()
        event.accept()

    def _project_point(
        self,
        pt: Vec3,
        right: Vec3,
        up: Vec3,
        fwd: Vec3,
        cx_px: float,
        cy_px: float,
        scale: float,
    ) -> tuple[float, float, float]:
        rel = _sub3(pt, self._center)
        rx = _dot3(rel, right)
        ry = _dot3(rel, up)
        rz = _dot3(rel, fwd)
        if self._perspective:
            cam_dist = 3.6 * self._radius
            denom = max(0.25 * self._radius, cam_dist + rz)
            factor = cam_dist / denom
            return (cx_px + rx * scale * factor, cy_px - ry * scale * factor, rz)
        return (cx_px + rx * scale, cy_px - ry * scale, rz)

    def _draw_ground_grid(
        self,
        painter: QPainter,
        right: Vec3,
        up: Vec3,
        fwd: Vec3,
        cx_px: float,
        cy_px: float,
        scale: float,
    ) -> None:
        z_floor = self._center[2] - 0.52 * self._radius
        span = 1.6 * self._radius
        steps = 6
        grid_pen = QPen(QColor(theme.GRID_MAJOR), 1.0)
        painter.setPen(grid_pen)
        for idx in range(-steps, steps + 1):
            val = span * idx / steps
            p0 = self._project_point((val, -span, z_floor), right, up, fwd, cx_px, cy_px, scale)
            p1 = self._project_point((val, span, z_floor), right, up, fwd, cx_px, cy_px, scale)
            painter.drawLine(QPointF(p0[0], p0[1]), QPointF(p1[0], p1[1]))
            q0 = self._project_point((-span, val, z_floor), right, up, fwd, cx_px, cy_px, scale)
            q1 = self._project_point((span, val, z_floor), right, up, fwd, cx_px, cy_px, scale)
            painter.drawLine(QPointF(q0[0], q0[1]), QPointF(q1[0], q1[1]))

    def _draw_triad(self, painter: QPainter, right: Vec3, up: Vec3) -> None:
        origin_x = 46.0
        origin_y = self.height() - 46.0
        arm = 28.0
        axes = (
            ("X", (1.0, 0.0, 0.0), QColor("#d94848")),
            ("Y", (0.0, 1.0, 0.0), QColor("#2f9e44")),
            ("Z", (0.0, 0.0, 1.0), QColor("#2458e6")),
        )
        font = QFont(self.font())
        font.setPointSizeF(8.5)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        for label, vec, col in axes:
            sx = origin_x + _dot3(vec, right) * arm
            sy = origin_y - _dot3(vec, up) * arm
            painter.setPen(QPen(col, 2.0))
            painter.drawLine(QPointF(origin_x, origin_y), QPointF(sx, sy))
            painter.drawText(QRectF(sx - 6.0, sy - 8.0, 16.0, 16.0), Qt.AlignmentFlag.AlignCenter, label)

    def _draw_mesh_layer(
        self,
        painter: QPainter,
        vertices: list[Vec3],
        triangles: list[Tri],
        right: Vec3,
        up: Vec3,
        fwd: Vec3,
        cx_px: float,
        cy_px: float,
        scale: float,
        *,
        is_tet_overlay: bool = False,
    ) -> None:
        if not vertices or not triangles:
            return
        proj = [self._project_point(p, right, up, fwd, cx_px, cy_px, scale) for p in vertices]
        light1 = (0.45, -0.55, 0.70)
        l1_mag = math.sqrt(_dot3(light1, light1))
        light1 = (light1[0] / l1_mag, light1[1] / l1_mag, light1[2] / l1_mag)
        light2 = (-0.60, 0.45, 0.66)
        l2_mag = math.sqrt(_dot3(light2, light2))
        light2 = (light2[0] / l2_mag, light2[1] / l2_mag, light2[2] / l2_mag)

        draw_items: list[tuple[float, QPolygonF, QColor]] = []
        base_r, base_g, base_b = (42.0, 128.0, 178.0) if is_tet_overlay else (66.0, 114.0, 214.0)
        for a, b, c in triangles:
            pa, pb, pc = vertices[a], vertices[b], vertices[c]
            n = _cross3(_sub3(pb, pa), _sub3(pc, pa))
            nmag = math.sqrt(_dot3(n, n))
            if nmag <= 1e-18:
                continue
            nx, ny, nz = n[0] / nmag, n[1] / nmag, n[2] / nmag
            # Two-sided shading keeps cavity interior walls legible while favoring outward normals.
            facing = abs(nx * fwd[0] + ny * fwd[1] + nz * fwd[2])
            d1 = abs(nx * light1[0] + ny * light1[1] + nz * light1[2])
            d2 = abs(nx * light2[0] + ny * light2[1] + nz * light2[2])
            shade = min(1.0, 0.28 + 0.48 * d1 + 0.24 * d2 + 0.14 * facing)
            r = int(min(255, max(0, base_r * shade + 36 * (shade**3))))
            g = int(min(255, max(0, base_g * shade + 40 * (shade**3))))
            bl = int(min(255, max(0, base_b * shade + 46 * (shade**3))))
            alpha = 115 if is_tet_overlay else 245
            sa, sb, sc = proj[a], proj[b], proj[c]
            depth = (sa[2] + sb[2] + sc[2]) / 3.0
            poly = QPolygonF([QPointF(sa[0], sa[1]), QPointF(sb[0], sb[1]), QPointF(sc[0], sc[1])])
            draw_items.append((depth, poly, QColor(r, g, bl, alpha)))

        # Back-to-front painter sort: largest forward depth is farthest from camera.
        draw_items.sort(key=lambda item: item[0], reverse=True)
        edge_color = QColor("#0d3b66") if is_tet_overlay else QColor(24, 42, 78, 88)
        edge_pen = QPen(edge_color, 0.85 if is_tet_overlay else 0.55)
        no_pen = QPen(Qt.PenStyle.NoPen)
        use_edge = self._show_wireframe or is_tet_overlay
        painter.setPen(edge_pen if use_edge else no_pen)
        for _, poly, col in draw_items:
            painter.setBrush(col)
            painter.drawPolygon(poly)

    def paintEvent(self, event: Any) -> None:
        _ = event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Calm light instrument backdrop matching viz/chrome/theme.py.
        w = max(1, self.width())
        h = max(1, self.height())
        painter.fillRect(0, 0, w, h, QColor(theme.PAPER))
        painter.setPen(QPen(QColor(theme.LINE), 1.0))
        painter.drawRect(0, 0, w - 1, h - 1)

        right, up, fwd = _camera_basis(self._yaw, self._pitch)
        cx_px = 0.5 * w
        cy_px = 0.52 * h
        scale = 0.36 * min(w, h) * self._zoom / self._radius

        self._draw_ground_grid(painter, right, up, fwd, cx_px, cy_px, scale)
        if self._show_tet_overlay and self._tet_faces:
            self._draw_mesh_layer(
                painter,
                self._tet_vertices,
                self._tet_faces,
                right,
                up,
                fwd,
                cx_px,
                cy_px,
                scale,
                is_tet_overlay=True,
            )
        else:
            self._draw_mesh_layer(
                painter,
                self._vertices,
                self._triangles,
                right,
                up,
                fwd,
                cx_px,
                cy_px,
                scale,
                is_tet_overlay=False,
            )

        self._draw_triad(painter, right, up)

        # Subtle HUD readout in top-left corner.
        if self._hud_lines:
            hud_font = QFont(self.font())
            hud_font.setPointSizeF(9.0)
            painter.setFont(hud_font)
            pad = 10.0
            box_h = 16.0 * len(self._hud_lines) + 12.0
            box_w = 240.0
            painter.setBrush(QColor(255, 255, 255, 224))
            painter.setPen(QPen(QColor(theme.LINE), 1.0))
            painter.drawRoundedRect(QRectF(pad, pad, box_w, box_h), 6.0, 6.0)
            painter.setPen(QColor(theme.INK_2))
            for idx, line in enumerate(self._hud_lines):
                painter.drawText(QPointF(pad + 10.0, pad + 18.0 + idx * 16.0), line)
        painter.end()


class CADStudioWidget(QWidget):
    """GUI CAD Studio combining feature tree, parametric sliders, CSG builder, 3D view, and exporters."""

    geometryChanged = Signal()
    meshRefined = Signal(dict)

    def __init__(
        self,
        document: CADDocument | None = None,
        parent: QWidget | None = None,
        *,
        surface_resolution: int = 18,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("CAD Studio")
        self.resize(1280, 760)
        self.document: CADDocument = document if document is not None else default_cad_document()
        self._surface_resolution = max(8, int(surface_resolution))
        self._vertices: list[Vec3] = []
        self._triangles: list[Tri] = []
        self.tet_mesh: AdaptiveTetMesh3D | None = None
        self.tet_quality: dict[str, Any] = {}
        self._param_ranges: dict[str, tuple[float, float]] = {}
        self._part_counter = 1
        self._status_label = QLabel("Ready")

        self._build_ui()
        self.setStyleSheet(theme.sheet())
        self._rebuild_param_controls()
        self._refresh_tree_and_combos()
        self.rebuild_geometry()

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(10, 10, 10, 8)
        root_layout.setSpacing(8)

        # Top toolbar header.
        header = QHBoxLayout()
        title = QLabel(f"CAD Studio — {self.document.name}")
        title.setObjectName("Title")
        self._title_label = title
        header.addWidget(title)
        header.addStretch(1)

        self._proj_combo = QComboBox()
        self._proj_combo.addItems(["Perspective", "Orthographic"])
        self._proj_combo.currentTextChanged.connect(self._on_projection_changed)
        header.addWidget(QLabel("Projection:"))
        header.addWidget(self._proj_combo)

        self._wire_check = QCheckBox("Wireframe")
        self._wire_check.setChecked(True)
        self._wire_check.toggled.connect(self._on_wireframe_toggled)
        header.addWidget(self._wire_check)

        self._tet_overlay_check = QCheckBox("Show Tet Mesh")
        self._tet_overlay_check.setChecked(False)
        self._tet_overlay_check.toggled.connect(self._on_tet_overlay_toggled)
        header.addWidget(self._tet_overlay_check)

        reset_btn = QPushButton("Reset View")
        reset_btn.clicked.connect(self._on_reset_view)
        header.addWidget(reset_btn)
        root_layout.addLayout(header)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root_layout.addWidget(splitter, 1)

        # Left panel: feature tree + primitives + CSG boolean builder.
        left_panel = QWidget()
        left_panel.setMinimumWidth(265)
        left_panel.setMaximumWidth(320)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 6, 0)
        left_layout.setSpacing(8)

        tree_group = QGroupBox("Feature Tree")
        tree_layout = QVBoxLayout(tree_group)
        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(["Feature", "Type"])
        self._tree.setColumnWidth(0, 168)
        tree_layout.addWidget(self._tree)
        left_layout.addWidget(tree_group, 1)

        add_group = QGroupBox("Add Primitive")
        add_layout = QHBoxLayout(add_group)
        add_box_btn = QPushButton("+ Box")
        add_box_btn.clicked.connect(self.add_box_primitive)
        add_cyl_btn = QPushButton("+ Cylinder")
        add_cyl_btn.clicked.connect(self.add_cylinder_primitive)
        add_sph_btn = QPushButton("+ Sphere")
        add_sph_btn.clicked.connect(self.add_sphere_primitive)
        add_layout.addWidget(add_box_btn)
        add_layout.addWidget(add_cyl_btn)
        add_layout.addWidget(add_sph_btn)
        left_layout.addWidget(add_group)

        csg_group = QGroupBox("CSG Boolean Builder")
        csg_form = QFormLayout(csg_group)
        self._csg_op = QComboBox()
        self._csg_op.addItems(["union", "subtract", "intersect"])
        self._csg_left = QComboBox()
        self._csg_right = QComboBox()
        csg_form.addRow("Operation:", self._csg_op)
        csg_form.addRow("Target A:", self._csg_left)
        csg_form.addRow("Target B:", self._csg_right)
        csg_btn_row = QHBoxLayout()
        apply_csg_btn = QPushButton("Apply CSG")
        apply_csg_btn.setObjectName("Primary")
        apply_csg_btn.clicked.connect(self._on_apply_csg_clicked)
        remove_btn = QPushButton("Remove")
        remove_btn.clicked.connect(self._on_remove_selected)
        csg_btn_row.addWidget(apply_csg_btn)
        csg_btn_row.addWidget(remove_btn)
        csg_form.addRow(csg_btn_row)
        left_layout.addWidget(csg_group)

        splitter.addWidget(left_panel)

        # Center panel: 3D preview canvas.
        self._canvas = _CADCanvas3D()
        splitter.addWidget(self._canvas)

        # Right panel: parametric sliders + adaptive tet refinement + exports.
        right_panel = QWidget()
        right_panel.setMinimumWidth(260)
        right_panel.setMaximumWidth(320)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(6, 0, 0, 0)
        right_layout.setSpacing(8)

        param_group = QGroupBox("Parameters")
        param_outer = QVBoxLayout(param_group)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        self._param_container = QWidget()
        self._param_layout = QVBoxLayout(self._param_container)
        self._param_layout.setContentsMargins(2, 2, 2, 2)
        self._param_layout.setSpacing(6)
        scroll.setWidget(self._param_container)
        param_outer.addWidget(scroll)
        right_layout.addWidget(param_group, 1)

        tet_group = QGroupBox("Adaptive Tet Mesher")
        tet_form = QFormLayout(tet_group)
        self._tet_subdiv = QSpinBox()
        self._tet_subdiv.setRange(2, 16)
        self._tet_subdiv.setValue(5)
        self._tet_passes = QSpinBox()
        self._tet_passes.setRange(0, 3)
        self._tet_passes.setValue(1)
        tet_form.addRow("Base grid:", self._tet_subdiv)
        tet_form.addRow("Refine passes:", self._tet_passes)
        self._refine_btn = QPushButton("Refine Tet Mesh")
        self._refine_btn.setObjectName("Primary")
        self._refine_btn.clicked.connect(self.refine_tet_mesh)
        tet_form.addRow(self._refine_btn)
        self._tet_summary = QLabel("No tet mesh generated")
        self._tet_summary.setWordWrap(True)
        tet_form.addRow(self._tet_summary)
        right_layout.addWidget(tet_group)

        export_group = QGroupBox("Export")
        exp_layout = QVBoxLayout(export_group)
        row1 = QHBoxLayout()
        btn_stl = QPushButton("Export .stl")
        btn_stl.clicked.connect(lambda: self._prompt_export("stl"))
        btn_msh = QPushButton("Export .msh")
        btn_msh.clicked.connect(lambda: self._prompt_export("msh"))
        row1.addWidget(btn_stl)
        row1.addWidget(btn_msh)
        row2 = QHBoxLayout()
        btn_vtu = QPushButton("Export .vtu")
        btn_vtu.clicked.connect(lambda: self._prompt_export("vtu"))
        btn_scene = QPushButton("Export .scene")
        btn_scene.clicked.connect(lambda: self._prompt_export("scene"))
        row2.addWidget(btn_vtu)
        row2.addWidget(btn_scene)
        exp_layout.addLayout(row1)
        exp_layout.addLayout(row2)
        right_layout.addWidget(export_group)

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 0)

        self._status_label.setObjectName("Summary")
        root_layout.addWidget(self._status_label)

    def _rebuild_param_controls(self) -> None:
        while self._param_layout.count():
            item = self._param_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        self._param_sliders: dict[str, QSlider] = {}
        self._param_value_labels: dict[str, QLabel] = {}
        self._param_ranges.clear()

        for key, val in self.document.params.items():
            lo = max(0.05, round(val * 0.35, 3))
            hi = max(lo + 0.5, round(val * 2.1, 3))
            self._param_ranges[key] = (lo, hi)

            row_widget = QWidget()
            row_layout = QVBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(2)

            top_line = QHBoxLayout()
            name_lbl = QLabel(key)
            val_lbl = QLabel(f"{val:.3f} m")
            val_lbl.setObjectName("Unit")
            top_line.addWidget(name_lbl)
            top_line.addStretch(1)
            top_line.addWidget(val_lbl)
            row_layout.addLayout(top_line)

            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(0, 100)
            frac = (val - lo) / max(1e-9, hi - lo)
            slider.setValue(int(round(max(0.0, min(1.0, frac)) * 100)))
            slider.valueChanged.connect(lambda v, k=key: self._on_param_slider_changed(k, v))
            row_layout.addWidget(slider)

            self._param_sliders[key] = slider
            self._param_value_labels[key] = val_lbl
            self._param_layout.addWidget(row_widget)
        self._param_layout.addStretch(1)

    def _refresh_tree_and_combos(self) -> None:
        self._tree.clear()
        params_root = QTreeWidgetItem(["Parameters", f"{len(self.document.params)}"])
        for k, v in self.document.params.items():
            params_root.addChild(QTreeWidgetItem([k, f"{v:.3f}"]))
        self._tree.addTopLevelItem(params_root)

        parts_root = QTreeWidgetItem(["Geometry", f"{len(self.document.nodes)}"])
        names = list(self.document.nodes.keys())
        for name, node in self.document.nodes.items():
            tag = f"{node.kind} *" if name == self.document.root_name else node.kind
            item = QTreeWidgetItem([name, tag])
            item.setData(0, Qt.ItemDataRole.UserRole, name)
            parts_root.addChild(item)
        self._tree.addTopLevelItem(parts_root)
        self._tree.expandAll()

        prev_a = self._csg_left.currentText()
        prev_b = self._csg_right.currentText()
        self._csg_left.blockSignals(True)
        self._csg_right.blockSignals(True)
        self._csg_left.clear()
        self._csg_right.clear()
        self._csg_left.addItems(names)
        self._csg_right.addItems(names)
        if prev_a in names:
            self._csg_left.setCurrentText(prev_a)
        elif names:
            self._csg_left.setCurrentIndex(len(names) - 1)
        if prev_b in names:
            self._csg_right.setCurrentText(prev_b)
        elif len(names) >= 2:
            self._csg_right.setCurrentIndex(len(names) - 2)
        self._csg_left.blockSignals(False)
        self._csg_right.blockSignals(False)

    def _update_hud(self) -> None:
        mode = "Perspective" if self._proj_combo.currentText() == "Perspective" else "Orthographic"
        lines = [
            f"Root: {self.document.root_name or 'none'}",
            f"Parts: {len(self.document.nodes)}  |  Tris: {len(self._triangles)}",
            f"Projection: {mode}",
        ]
        if self.tet_quality:
            lines.append(
                f"Tets: {self.tet_quality['num_tets']}  |  "
                f"Min dih: {self.tet_quality['min_dihedral_deg']:.1f} deg"
            )
        self._canvas.set_hud_lines(lines)

    def rebuild_geometry(self) -> None:
        """Re-evaluate the active CSG document via marching tetrahedra and refresh the viewport."""
        try:
            self._vertices, self._triangles = self.document.extract_surface(
                resolution=self._surface_resolution
            )
        except ValueError as exc:
            self._vertices, self._triangles = ([], [])
            self._status_label.setText(f"Geometry error: {exc}")
        self._canvas.set_mesh(self._vertices, self._triangles)
        self._update_hud()
        self._status_label.setText(
            f"Built surface mesh: {len(self._vertices)} vertices, {len(self._triangles)} triangles"
        )
        self.geometryChanged.emit()

    def set_parameter(self, key: str, value: float) -> None:
        """Update a parametric variable, sync its slider, and rebuild geometry."""
        self.document.set_param(key, value)
        if key in self._param_value_labels:
            self._param_value_labels[key].setText(f"{value:.3f} m")
        if key in self._param_sliders and key in self._param_ranges:
            lo, hi = self._param_ranges[key]
            frac = (value - lo) / max(1e-9, hi - lo)
            slider = self._param_sliders[key]
            slider.blockSignals(True)
            slider.setValue(int(round(max(0.0, min(1.0, frac)) * 100)))
            slider.blockSignals(False)
        self._refresh_tree_and_combos()
        self.rebuild_geometry()

    def _on_param_slider_changed(self, key: str, raw_val: int) -> None:
        lo, hi = self._param_ranges[key]
        val = lo + (hi - lo) * (raw_val / 100.0)
        self.document.set_param(key, val)
        if key in self._param_value_labels:
            self._param_value_labels[key].setText(f"{val:.3f} m")
        self.rebuild_geometry()

    def _on_projection_changed(self, mode: str) -> None:
        self._canvas.set_perspective(mode == "Perspective")
        self._update_hud()

    def _on_wireframe_toggled(self, checked: bool) -> None:
        self._canvas.set_wireframe(checked)

    def _on_tet_overlay_toggled(self, checked: bool) -> None:
        if checked and self.tet_mesh is None:
            self.refine_tet_mesh()
            return
        faces = self.tet_mesh.boundary_faces() if self.tet_mesh is not None else []
        nodes = self.tet_mesh.nodes if self.tet_mesh is not None else []
        self._canvas.set_tet_overlay(nodes, faces, checked)

    def _on_reset_view(self) -> None:
        self._canvas.reset_view()

    def add_box_primitive(self) -> None:
        name = f"box_{self._part_counter}"
        self._part_counter += 1
        part = BoxPart(name, (0.6, 0.6, 0.5), (0.7, 0.0, 0.2))
        self.document.add_part(part, make_root=False)
        self._refresh_tree_and_combos()
        self._status_label.setText(f"Added {name}")

    def add_cylinder_primitive(self) -> None:
        name = f"cyl_{self._part_counter}"
        self._part_counter += 1
        part = CylinderPart(name, 0.24, 0.9, (0.7, 0.0, 0.2))
        self.document.add_part(part, make_root=False)
        self._refresh_tree_and_combos()
        self._status_label.setText(f"Added {name}")

    def add_sphere_primitive(self) -> None:
        name = f"sphere_{self._part_counter}"
        self._part_counter += 1
        part = SpherePart(name, 0.32, (0.7, 0.0, 0.3))
        self.document.add_part(part, make_root=False)
        self._refresh_tree_and_combos()
        self._status_label.setText(f"Added {name}")

    def apply_csg(self, op: str, left_name: str, right_name: str) -> str:
        """Apply a CSG boolean operation and rebuild the viewport mesh."""
        if op == "union":
            node = self.document.union(left_name, right_name)
        elif op == "subtract":
            node = self.document.subtract(left_name, right_name)
        elif op == "intersect":
            node = self.document.intersect(left_name, right_name)
        else:
            raise ValueError(f"unsupported CSG operation: {op}")
        self._refresh_tree_and_combos()
        self.rebuild_geometry()
        return node.name

    def _on_apply_csg_clicked(self) -> None:
        left_name = self._csg_left.currentText()
        right_name = self._csg_right.currentText()
        if not left_name or not right_name:
            self._status_label.setText("Select two features for CSG.")
            return
        op = self._csg_op.currentText()
        self.apply_csg(op, left_name, right_name)

    def _on_remove_selected(self) -> None:
        item = self._tree.currentItem()
        if item is None:
            return
        name = item.data(0, Qt.ItemDataRole.UserRole)
        if not name or len(self.document.nodes) <= 1:
            return
        self.document.remove_node(str(name))
        self._refresh_tree_and_combos()
        self.rebuild_geometry()

    def refine_tet_mesh(
        self,
        *,
        subdivisions: int | None = None,
        refine_passes: int | None = None,
    ) -> dict[str, Any]:
        """Generate an adaptive SDF-conforming tetrahedral mesh and display its metrics."""
        sub = self._tet_subdiv.value() if subdivisions is None else int(subdivisions)
        passes = self._tet_passes.value() if refine_passes is None else int(refine_passes)
        self.tet_mesh = self.document.to_tet_mesh(subdivisions=sub, refine_passes=passes)
        self.tet_quality = self.tet_mesh.quality_report()
        self._tet_summary.setText(
            f"Nodes: {self.tet_quality['num_nodes']}\n"
            f"Tets: {self.tet_quality['num_tets']}\n"
            f"Boundary faces: {self.tet_quality['num_boundary_faces']}\n"
            f"Min dihedral: {self.tet_quality['min_dihedral_deg']:.2f} deg\n"
            f"Mean radius ratio: {self.tet_quality['mean_radius_ratio']:.3f}\n"
            f"All positive vol: {self.tet_quality['all_positive_volume']}"
        )
        self._canvas.set_tet_overlay(
            self.tet_mesh.nodes,
            self.tet_mesh.boundary_faces(),
            self._tet_overlay_check.isChecked(),
        )
        self._update_hud()
        self._status_label.setText(
            f"Refined tet mesh: {self.tet_quality['num_tets']} tets, "
            f"min dihedral {self.tet_quality['min_dihedral_deg']:.2f} deg"
        )
        self.meshRefined.emit(dict(self.tet_quality))
        return dict(self.tet_quality)

    def _ensure_tet_mesh(self) -> AdaptiveTetMesh3D:
        if self.tet_mesh is None:
            self.refine_tet_mesh()
        assert self.tet_mesh is not None
        return self.tet_mesh

    def export_stl(self, path: str | Path, *, binary: bool = True) -> Path:
        out = self.document.export_stl(path, resolution=self._surface_resolution, binary=binary)
        self._status_label.setText(f"Exported STL to {out.name}")
        return out

    def export_msh(self, path: str | Path, *, version: str = "4.1") -> Path:
        out = self._ensure_tet_mesh().to_msh(path, version=version)
        self._status_label.setText(f"Exported Gmsh .msh v{version} to {out.name}")
        return out

    def export_vtu(self, path: str | Path) -> Path:
        out = self._ensure_tet_mesh().to_vtu(path)
        self._status_label.setText(f"Exported VTU to {out.name}")
        return out

    def export_scene(self, path: str | Path) -> Path:
        target = Path(path)
        self.document.emit_scene(target, resolution=self._surface_resolution)
        self._status_label.setText(f"Exported .scene to {target.name}")
        return target

    def _prompt_export(self, fmt: str) -> None:
        filters = {
            "stl": "STL Mesh (*.stl)",
            "msh": "Gmsh Mesh (*.msh)",
            "vtu": "VTK Unstructured Grid (*.vtu)",
            "scene": "Physics Engine Scene (*.scene)",
        }
        chosen, _ = QFileDialog.getSaveFileName(
            self,
            f"Export .{fmt}",
            f"cad_model.{fmt}",
            filters[fmt],
        )
        if not chosen:
            return
        if fmt == "stl":
            self.export_stl(chosen)
        elif fmt == "msh":
            self.export_msh(chosen)
        elif fmt == "vtu":
            self.export_vtu(chosen)
        elif fmt == "scene":
            self.export_scene(chosen)
