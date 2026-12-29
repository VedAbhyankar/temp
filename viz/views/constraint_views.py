"""Tier 8 in the sandbox: the Constraints page and the joints and friction drawn over the plane.

Drawing and tables only. Every number is the simulation's, from readings.constraints and
readings.friction as the snapshot carries them (A8.1, A8.2, A8.5, A8.10, A8.12). The overlay
draws each joint as a line between its anchors, a fixed anchor as a ringed pin, and each
contact point with friction as a dot coloured by its state, sticking green, sliding orange,
undecided grey, with its friction cone: two lines at atan mu_s on each side of the normal,
and the two forces the point puts on the second body it names, as arrows: the normal force
N n blue and the friction f t red (the first body takes their opposites, the third law).
Every arrow of a frame is scaled by the largest force drawn in it, so the arrows compare
with one another; their sizes in newtons are the panel's.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QVBoxLayout, QWidget

from viz.chrome.formatting import figure_text
from viz.chrome.widgets import caption, rows, set_row, table

STATE_COLOURS = {
    "sticks": QColor(30, 140, 60),
    "slides": QColor(225, 120, 20),
    "undecided": QColor(130, 130, 130),
}
JOINT_COLOUR = QColor(40, 40, 120)
CONE_COLOUR = QColor(90, 90, 90)
CONE = 30.0  # pixels: the length of a cone's sides
PIN = 5.0  # pixels: the radius of a fixed anchor's ring
NORMAL_COLOUR = QColor(30, 80, 190)
FRICTION_COLOUR = QColor(200, 40, 40)
ARROW = 60.0  # pixels: the length of the largest force's arrow in a frame
HEAD = 7.0  # pixels: an arrowhead's sides


def _values(figured):
    return tuple(c["value"] for c in figured["components"])


def _unit(at, to_screen, start, vector):
    tip = to_screen(tuple(p + v for p, v in zip(at, vector)))
    dx, dy = tip.x() - start.x(), tip.y() - start.y()
    size = math.hypot(dx, dy)
    return None if size == 0.0 else (dx / size, dy / size)


def _scalar(figured):
    return figured["value"] if isinstance(figured, dict) else figured


def _arrow(painter, start, unit, length, colour):
    """An arrow from `start` along the screen direction `unit`, `length` pixels long."""
    if unit is None or length < 1.0:
        return
    tip = start + QPointF(unit[0] * length, unit[1] * length)
    painter.setPen(QPen(colour, 2.2))
    painter.drawLine(start, tip)
    for side in (-1.0, 1.0):  # two sides at 25 degrees off the shaft, back from the tip
        c, s = math.cos(side * 0.436), math.sin(side * 0.436)
        bx, by = -(unit[0] * c - unit[1] * s), -(unit[0] * s + unit[1] * c)
        painter.drawLine(tip, tip + QPointF(bx * HEAD, by * HEAD))


def draw_forces(painter, to_screen, points):
    """Each point's normal force N n and friction f t on the second body it names, scaled
    by the largest of them in the frame. The readings give N along n and f along t, each
    a signed size (readings.friction); a negative size turns its arrow round."""
    sizes = [abs(_scalar(p[key])) for p in points for key in ("normal_force", "friction_force")]
    largest = max(sizes, default=0.0)
    if largest == 0.0:
        return
    for point in points:
        at = _values(point["position"])
        tangent = _values(point["tangent"])
        normal = (-tangent[1], tangent[0])  # A8.1's n, from the first body to the second
        start = to_screen(at)
        for direction, key, colour in ((normal, "normal_force", NORMAL_COLOUR),
                                       (tangent, "friction_force", FRICTION_COLOUR)):  # fmt: skip
            size = _scalar(point[key])
            unit = _unit(at, to_screen, start, direction)
            if unit is not None and size < 0.0:
                unit = (-unit[0], -unit[1])
            _arrow(painter, start, unit, ARROW * abs(size) / largest, colour)


def draw(painter, to_screen, joints, points):
    """Each joint as a line between its anchors, a fixed anchor ringed; each friction point
    as a dot coloured by its state, with its cone about the normal."""
    for joint in joints:
        a, b = (to_screen(_values(anchor)) for anchor in joint["anchors"])
        painter.setPen(QPen(JOINT_COLOUR, 2.0))
        painter.drawLine(a, b)
        painter.setBrush(QBrush(JOINT_COLOUR))
        painter.drawEllipse(a, 3.0, 3.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if joint["bodies"][1] == "a fixed point":
            painter.drawEllipse(b, PIN, PIN)
            painter.drawLine(b + QPointF(-PIN, PIN + 3.0), b + QPointF(PIN, PIN + 3.0))
    for point in points:
        at = _values(point["position"])
        tangent = _values(point["tangent"])
        normal = (-tangent[1], tangent[0])  # the tangent turned a right angle, A8.1's n
        start = to_screen(at)
        colour = STATE_COLOURS[point["state"]]
        unit = _unit(at, to_screen, start, normal)
        if unit is not None and point["cone_degrees"] is not None:
            half = math.radians(point["cone_degrees"])
            painter.setPen(QPen(CONE_COLOUR, 1.2, Qt.PenStyle.DashLine))
            for side in (-1.0, 1.0):
                c, s = math.cos(side * half), math.sin(side * half)
                ux, uy = unit[0] * c - unit[1] * s, unit[0] * s + unit[1] * c
                for sign in (-1.0, 1.0):  # the cone on both sides: n points either way
                    painter.drawLine(start, start + QPointF(sign * ux * CONE, sign * uy * CONE))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(colour))
        painter.drawEllipse(start, 6.0, 6.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)


class ConstraintOverlay:
    """The joints and the friction points of the latest step, drawn over the bodies."""

    def __init__(self):
        self.joints, self.friction_points = [], []

    def show_state(self, snapshot):
        self.joints = list(snapshot.get("constraints", []))
        self.friction_points = list(snapshot.get("friction", {}).get("points", []))

    def points(self):
        """The world places drawn, for the view's bounds: each anchor, each friction point."""
        found = [_values(anchor) for joint in self.joints for anchor in joint["anchors"]]
        return found + [_values(point["position"]) for point in self.friction_points]

    def paint(self, painter, projection, view):
        to_screen = lambda values: view._point(projection, values)  # noqa: E731
        draw(painter, to_screen, self.joints, self.friction_points)
        draw_forces(painter, to_screen, self.friction_points)


class ConstraintsPanel(QWidget):
    """Each joint and each friction point at the latest step, as readings.constraints and
    readings.friction read them (A8.1, A8.2, A8.5, A8.10, A8.12)."""

    JOINT_HEADINGS = ["joint", "kind", "bodies", "length", "violation", "force", "power, bound",
                      "error frame"]  # fmt: skip
    POINT_HEADINGS = ["bodies", "place", "normal force", "friction", "ceiling μ_s N", "cone",
                      "state"]  # fmt: skip

    def __init__(self):
        super().__init__()
        self.heading = caption()
        self.joints = table(self.JOINT_HEADINGS)
        self.points_heading = caption()
        self.points = table(self.POINT_HEADINGS)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        for widget in (self.heading, self.joints, self.points_heading, self.points):
            layout.addWidget(widget, 1 if widget in (self.joints, self.points) else 0)

    def refresh(self, snapshot):
        joints = snapshot.get("constraints", [])
        friction = snapshot.get("friction", {"points": [], "pairs": []})
        self.heading.setText(
            f"{len(joints)} joint{'s' if len(joints) != 1 else ''}. An ideal joint does no work: "
            "its power agrees with zero within |P| |r| / dt (A8.5); its force is the impulse over "
            "the step, acting through the next (A8.10). A joint island's error is carried in "
            "Lohner's turned frame, which turns with the swing (A8.21). What remains is each "
            "step's own error, Euler's and the pull's turn within the step, added by its size: "
            "at 1 ms the bob from level reads ±9.4 mm at the bottom against a true error of "
            "3.7 mm, and the bound shrinks with the step. The ranges are first-order estimates."
        )
        self.joints.setRowCount(len(joints))
        for row, joint in enumerate(joints):
            power = "not solved yet"
            if joint["power"] is not None:
                power = f"{figure_text(joint['power'], 4)}, within {joint['power_bound']:.3g} W"
            set_row(self.joints, row, [
                joint["name"], joint["kind"], " and ".join(joint["bodies"]),
                "" if joint["length"] is None else figure_text(joint["length"], 7),
                "" if joint["violation"] is None else figure_text(joint["violation"], 3),
                "" if joint["force"] is None else figure_text(joint["force"], 5),
                power, joint.get("frame", ""),
            ])  # fmt: skip
        pairs = " ".join(
            f"{' on '.join(p['bodies'])}: N = {figure_text(p['normal_force'], 6)}, friction "
            f"{figure_text(p['friction_force'], 6)}, over {p['points']} point"
            f"{'s' if p['points'] != 1 else ''}, the split {p['split']}."
            for p in friction["pairs"]
        )
        self.points_heading.setText(
            "Each point sticks while its sliding speed's range holds zero and slides when it "
            f"excludes it (A8.2). {pairs}"
        )
        points = friction["points"]
        self.points.setRowCount(len(points))
        for row, point in enumerate(points):
            ceiling = point["ceiling"]
            cone = point["cone_degrees"]
            set_row(self.points, row, [
                " on ".join(point["bodies"]), figure_text(point["position"], 5),
                figure_text(point["normal_force"], 6), figure_text(point["friction_force"], 6),
                "" if ceiling is None else figure_text(ceiling, 6),
                "" if cone is None else f"{cone:.3f}°", point["state"],
            ])  # fmt: skip

    def rows(self):
        return rows(self.joints) + rows(self.points)
