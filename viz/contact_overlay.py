"""Contacts drawn over the plane: each point, its normal and the push on each moving body.

Drawing only. Every number is the simulation's, from readings.contact_rows as the
snapshot carries them, each body's latest contacts (A7.17). A contact's marks fade
over FADE seconds of the scene's clock, so a bounce stays visible after its step.
ContactOverlay joins the plane's overlays (viz.space_view), its switch in the Show menu.
"""

import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF

FADE = 0.25  # s of scene time over which a contact's marks fade out
NORMAL = 26.0  # pixels: the length of a normal's line
LONGEST = 60.0  # pixels: the length of the largest impulse's arrow
SHORTEST = 10.0  # pixels: the least length of an impulse's arrow
POINT_COLOUR = QColor(20, 20, 20)
NORMAL_COLOUR = QColor(90, 90, 90)
PUSH_COLOUR = QColor(200, 40, 40)


def recent(snapshot):
    """The contacts the bodies' readings carry, each once, those within FADE of now."""
    now = snapshot["time"]["value"]
    found = {}
    rows = list(snapshot.get("contacts_now", []))
    for body in snapshot["objects"]:
        rows += body.get("contacts", [])
    for row in rows:
        age = now - row["time"]["value"]
        if 0.0 <= age <= FADE:
            found[(row["time"]["value"], tuple(row["ids"]))] = (row, age)
    return list(found.values())


def _faded(colour, age):
    shade = QColor(colour)
    shade.setAlphaF(max(0.15, 1.0 - age / FADE))
    return shade


def _direction(point, to_screen, origin, vector):
    """The screen direction of a world vector at a world point, as a unit QPointF."""
    tip = to_screen(tuple(p + v for p, v in zip(point, vector)))
    dx, dy = tip.x() - origin.x(), tip.y() - origin.y()
    length = math.hypot(dx, dy)
    return QPointF(dx / length, dy / length) if length > 0.0 else None


def _arrow(painter, start, unit, length, colour):
    end = QPointF(start.x() + unit.x() * length, start.y() + unit.y() * length)
    painter.setPen(QPen(colour, 2.0))
    painter.drawLine(start, end)
    back, side = QPointF(-unit.x() * 8.0, -unit.y() * 8.0), QPointF(-unit.y() * 4.0, unit.x() * 4.0)
    head = QPolygonF([end, end + back + side, end + back - side])
    painter.setBrush(QBrush(colour))
    painter.drawPolygon(head)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    return end


def draw(painter, to_screen, contacts, ink):
    """Each contact's points as dots, its normal as a grey line from body a toward body b,
    and the impulse on each moving body as a red arrow, its length by the impulse's size
    beside the largest shown. Only the largest arrow is labelled, as the arrows' scale; the
    Contacts page lists every impulse. contacts: [(row, age)] as `recent` gives them."""
    largest = max(
        (point["impulse"]["value"] for row, _ in contacts for point in row["points"]),
        default=0.0,
    )
    labelled = False
    for row, age in contacts:
        for point in row["points"]:
            at = tuple(c["value"] for c in point["position"]["components"])
            normal = tuple(c["value"] for c in point["normal"]["components"])
            start = to_screen(at)
            unit = _direction(at, to_screen, start, normal)
            if unit is not None:
                painter.setPen(QPen(_faded(NORMAL_COLOUR, age), 1.4, Qt.PenStyle.DashLine))
                painter.drawLine(start, start + QPointF(unit.x() * NORMAL, unit.y() * NORMAL))
            j = point["impulse"]["value"]
            if j > 0.0 and largest > 0.0:
                length = max(SHORTEST, LONGEST * j / largest)
                for push in point["push"]:
                    vector = tuple(c["value"] for c in push["vector"]["components"])
                    toward = _direction(at, to_screen, start, vector)
                    if toward is None:
                        continue
                    end = _arrow(painter, start, toward, length, _faded(PUSH_COLOUR, age))
                    if j == largest and not labelled:
                        labelled = True
                        painter.setPen(_faded(ink, age))
                        painter.drawText(end + QPointF(4.0, -4.0), f"j = {j:.4g} N s")
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(_faded(POINT_COLOUR, age)))
            painter.drawEllipse(start, 3.5, 3.5)
            painter.setBrush(Qt.BrushStyle.NoBrush)


class ContactOverlay:
    """The recent contacts, kept from each snapshot and drawn over the bodies."""

    def __init__(self):
        self.contacts = []  # [(row, age)], as `recent` gives them

    def show_state(self, snapshot):
        self.contacts = recent(snapshot)

    def paint(self, painter, projection, view):
        ink = view.palette().text().color()
        draw(painter, lambda values: view._point(projection, values), self.contacts, ink)
