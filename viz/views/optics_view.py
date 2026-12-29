"""The drawing of an optical table: its elements, its rays coloured by wavelength, each ray's
front, and the closed forms beside them. A table in space is drawn as seen along z.

Every number is read from simulation.optics_readings; this module draws and computes no
physics. A wavelength's colour comes from a table of hues for the eye: drawing alone.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainterPath, QPen

from viz.chrome.formatting import number

MARGIN = 28
FACTS_SHOWN = 6
SHAPE_FACTS = ("least deviation", "primary bow", "secondary bow", "focal length")
TINTS = {"water": "#d6ebf7", "N-BK7": "#e3e7ee", "air": "#f4f4f4", "vacuum": "#ffffff"}
CHOSEN_TINT = "#efe3f2"  # a typed index, labelled chosen
# Hues for the eye at each wavelength, nm: violet, blue, cyan, green, yellow, orange, red.
HUES = ((380, "#6a0dad"), (440, "#2335d6"), (490, "#008fb3"), (530, "#1b9e2f"),
        (580, "#c9a400"), (610, "#e06900"), (650, "#d1001f"), (750, "#7a0010"))  # fmt: skip


def wavelength_colour(metres):
    """A wavelength's colour for drawing, blended between the nearest hues of the table."""
    nm = metres * 1e9
    if nm <= HUES[0][0]:
        return QColor(HUES[0][1])
    for (a, ca), (b, cb) in zip(HUES, HUES[1:]):
        if nm <= b:
            share = (nm - a) / (b - a)
            one, two = QColor(ca), QColor(cb)
            return QColor(
                round(one.red() + share * (two.red() - one.red())),
                round(one.green() + share * (two.green() - one.green())),
                round(one.blue() + share * (two.blue() - one.blue())),
            )
    return QColor(HUES[-1][1])


def frame(row):
    """The square region of the table drawn: every outline and every ray's corners."""
    xs, ys = [], []
    for element in row["elements"]:
        for x, y in element["outline"]:
            xs.append(x)
            ys.append(y)
    for ray in row["rays"]:
        for path in ray["paths"]:
            for point in path["points"]:
                xs.append(point[0])
                ys.append(point[1])
    for found in row.get("fermat", ()):
        for x, y in (found["start"], found["end"], *found["boundary"]):
            xs.append(x)
            ys.append(y)
    if not xs:
        return (-1.0, 1.0, -1.0, 1.0)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    if row.get("road"):
        return (x0, x1, min(y0, 0.0), y1)  # a road is drawn stretched: its scene is long
    half = 0.5 * max(x1 - x0, y1 - y0, 1e-12) * 1.05
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    return (cx - half, cx + half, cy - half, cy + half)


def fitted(row, area):
    """The region drawn in `area`: one scale on both axes, the frame widened to the area's
    shape; a road keeps its stretched heights."""
    x0, x1, y0, y1 = frame(row)
    if row.get("road") or area.width() <= 0 or area.height() <= 0:
        return (x0, x1, y0, y1)
    scale = max((x1 - x0) / area.width(), (y1 - y0) / area.height())
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, h = 0.5 * scale * area.width(), 0.5 * scale * area.height()
    return (cx - w, cx + w, cy - h, cy + h)


def place(box, region, x, y):
    """A point of the table on the screen, y up."""
    x0, x1, y0, y1 = region
    u = box.left() + (x - x0) / ((x1 - x0) or 1.0) * box.width()
    v = box.bottom() - (y - y0) / ((y1 - y0) or 1.0) * box.height()
    return QPointF(u, v)


def drawing_box(box):
    """The part of a panel the table is drawn in: below the title, above the facts."""
    return QRectF(box.left() + MARGIN, box.top() + 40, box.width() - 2 * MARGIN,
                  box.height() - 40 - 18 * (FACTS_SHOWN + 1))  # fmt: skip


def paint_table(painter, box, row, ink):
    """Draw one table in `box`."""
    area = drawing_box(box)
    region = fitted(row, area)
    painter.setPen(ink)
    seen = " seen along z" if row["axes"] == 3 else ""
    flags = f"; what if: {', '.join(row['what ifs'])}" if row["what ifs"] else ""
    title = f"{row['name']}: {row['ambient']}{seen}{flags}; t = {number(row['elapsed'] * 1e9)} ns"
    painter.drawText(QRectF(box.left() + 6, box.top() + 4, box.width() - 12, 34),
                     Qt.TextFlag.TextWordWrap, title)  # fmt: skip
    if row.get("road"):
        _road(painter, area, region, row["road"], ink)
    for found in row.get("fermat", ()):
        _fermat(painter, area, region, found, ink)
    for element in row["elements"]:
        _element(painter, area, region, element, ink)
    for ray in row["rays"]:
        for path in ray["paths"]:
            _path(painter, area, region, path)
    _facts(painter, box, row, ink)


def _element(painter, area, region, element, ink):
    points = [place(area, region, x, y) for x, y in element["outline"]]
    if len(points) < 2:
        return
    outline = QPainterPath(points[0])
    for p in points[1:]:
        outline.lineTo(p)
    if element["kind"] in ("mirror", "screen"):
        width = 3 if element["kind"] == "mirror" else 4
        painter.setPen(QPen(ink if element["kind"] == "screen" else QColor("#555555"), width))
        painter.drawPath(outline)
    else:
        tint = TINTS.get(element["medium"], CHOSEN_TINT)
        painter.fillPath(outline, QColor(tint))
        painter.setPen(QPen(QColor("#7d8796"), 1))
        painter.drawPath(outline)
    painter.setPen(ink)
    label = f"{element['name']} ({element['medium']})"
    painter.drawText(points[0] + QPointF(4, -4), label)


def _fermat(painter, area, region, found, ink):
    """A path of least time: the boundary dashed, the straight line grey, the path in ink,
    its two ends marked and its time written beside it."""
    a, b = (place(area, region, *p) for p in found["boundary"])
    painter.setPen(QPen(QColor("#7d8796"), 1, Qt.PenStyle.DashLine))
    painter.drawLine(a, b)
    start, end = place(area, region, *found["start"]), place(area, region, *found["end"])
    painter.drawLine(start, end)
    cross = place(area, region, *found["crossing"])
    painter.setPen(QPen(ink, 2))
    painter.drawLine(start, cross)
    painter.drawLine(cross, end)
    painter.setBrush(ink)
    for p in (start, end):
        painter.drawEllipse(p, 4.0, 4.0)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    time = next(f for f in found["facts"] if f["label"] == "time of the path of least time")
    painter.drawText(cross + QPointF(6, -6), f"{found['name']}: {number(time['value'])} s")


def _path(painter, area, region, path):
    colour = wavelength_colour(path["wavelength"])
    colour.setAlphaF(max(0.15, min(1.0, path["power"] ** 0.5)))
    painter.setPen(QPen(colour, 1.6))
    points = [place(area, region, p[0], p[1]) for p in path["points"]]
    for a, b in zip(points, points[1:]):
        painter.drawLine(a, b)
    front = path.get("front")
    if front is not None:
        painter.setBrush(colour)
        painter.drawEllipse(place(area, region, front[0], front[1]), 3.0, 3.0)
        painter.setBrush(Qt.BrushStyle.NoBrush)


def _road(painter, area, region, road, ink):
    top = place(area, region, 0.0, road["thickness"])
    ground = place(area, region, road["length"], 0.0)
    painter.fillRect(QRectF(QPointF(area.left(), top.y()), ground), QColor("#fbe3cf"))
    painter.setPen(QPen(ink, 2))
    painter.drawLine(QPointF(area.left(), ground.y()), ground)
    painter.drawText(QPointF(area.left() + 4, ground.y() - 4),
                     f"road at {road['celsius'][0]:g} °C; air at {road['celsius'][1]:g} °C "
                     f"from {road['thickness']:g} m up (heights stretched)")  # fmt: skip


def _facts(painter, box, row, ink):
    first, rest = [], []
    for element in row["elements"]:
        for f in element["facts"]:
            text = f"{element['name']}: {_fact(f)}"
            if f["label"].startswith(SHAPE_FACTS):
                first.append(text)
            else:
                rest.append(text)
    facts = first + rest
    if row.get("road"):
        facts.extend(_fact(f) for f in row["road"]["facts"])
    painter.setPen(ink)
    y = box.bottom() - 18 * FACTS_SHOWN
    for text in facts[:FACTS_SHOWN]:
        painter.drawText(QPointF(box.left() + 8, y), text)
        y += 18


def _fact(f):
    unit = f["unit"] if f["unit"] == "°" else f" {f['unit']}" if f["unit"] else ""
    return f"{f['label']} = {number(f['value'])}{unit}"


def handles(row, box):
    """The draggable points of a table on the screen: (kind, name, screen point) for each
    ray's source, each end of a path of least time and each element's first outline point."""
    area = drawing_box(box)
    region = fitted(row, area)
    found = []
    for ray in row["rays"]:
        if ray["paths"]:
            start = ray["paths"][0]["points"][0]
            found.append(("ray", ray["name"], place(area, region, start[0], start[1])))
    for path in row.get("fermat", ()):
        for which in ("start", "end"):
            found.append((f"fermat {which}", path["name"], place(area, region, *path[which])))
    for element in row["elements"]:
        xs = [x for x, _ in element["outline"]]
        ys = [y for _, y in element["outline"]]
        if xs:
            centre = (0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)))
            found.append(("element", element["name"], place(area, region, *centre)))
    return found


def table_point(row, box, screen):
    """A screen point as a point of the table, y up."""
    area = drawing_box(box)
    x0, x1, y0, y1 = fitted(row, area)
    x = x0 + (screen.x() - area.left()) / (area.width() or 1.0) * (x1 - x0)
    y = y0 + (area.bottom() - screen.y()) / (area.height() or 1.0) * (y1 - y0)
    return x, y
