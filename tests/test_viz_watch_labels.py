"""Watch labels (viz.watch_labels): merged by line and reading, shortened in a crowd, and kept non-overlapping."""

import pytest
from PySide6 import QtWidgets
from PySide6.QtCore import QRectF
from PySide6.QtGui import QFont, QImage, QPainter

from viz.overlays import watch_labels


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def _watches():
    rows = []
    for index in range(10):
        rows.append({"label": f"Ball {index} reaches y = 0 m", "id": index})
    rows.append({"label": "Ball 0 reaches x = 6.8052 m", "id": 0})
    return rows


def test_short_text_drops_the_body():
    assert watch_labels.short_text("Ball reaches x = 6.8052 m") == "x = 6.8052 m"
    assert watch_labels.short_text("Dart meets Monkey along x") == "Dart meets Monkey along x"


def test_watches_on_one_line_reading_alike_share_one_chip():
    grouped = watch_labels.groups(_watches(), lambda w: 0 if "y" in w["label"] else 1, lambda w: str(w["id"]))
    assert [(line, short, len(fulls)) for line, short, fulls, _ in grouped] == [
        (0, "y = 0 m", 10),
        (1, "x = 6.8052 m", 1),
    ]
    assert watch_labels.variants(grouped[0])[0][0] == "y = 0 m: 10 bodies"  # past MOST_KEYS: counted
    assert watch_labels.variants(grouped[1])[0][0] == "Ball 0 reaches x = 6.8052 m"
    assert watch_labels.variants(grouped[1], crowded=True)[0][0] == "x = 6.8052 m"


def test_no_two_placed_chips_overlap(app):
    image = QImage(400, 300, QImage.Format.Format_ARGB32)
    painter = QPainter(image)
    painter.setFont(QFont())
    grouped = [
        (k, f"x = {k} m", [f"A long name for ball {k} reaches x = {k} m"], ["#336699"]) for k in range(30)
    ]

    def slots(line, wide, high):
        for row in range(25):
            yield QRectF(10 + 3 * line, 4 + row * (high + 1), wide, high)

    taken = []
    placed = watch_labels.place_groups(painter, grouped, slots, taken, QRectF(0, 0, 400, 300))
    painter.end()
    assert placed
    for first in range(len(placed)):
        for second in range(first + 1, len(placed)):
            assert not placed[first].place.intersects(placed[second].place)
