"""The title card and the end card of a film, drawn on the palette's paper.

The title card holds the scene's title and its description; the end card holds the title again and the scene's last
readings, one line a body: its clock, place and speed, and what stopped the run. A card fades in and out through the
paper by the `alpha` the recorder gives it (0 is the bare paper, 1 the whole card).

Drawing only: the last readings are the simulation's, read through the plane layout's sampling.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPen

from viz.film import plane, theme

WORDS_AT_MOST = 3  # lines of a description a card shows


def _lines(text, font, width):
    """`text` broken into lines no wider than `width` pixels in `font`."""
    metrics = QFontMetricsF(font)
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and metrics.horizontalAdvance(trial) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


def _wrapped(text, font, width):
    """`text` in as few lines as fit `width`, the lines as even as the words allow (no last line of one word)."""
    best = _lines(text, font, width)
    narrow = width
    while narrow > 0.45 * width:
        narrow -= 0.03 * width
        trial = _lines(text, font, narrow)
        if len(trial) != len(best):
            break
        best = trial
    return best


def _veil(painter, size, palette, alpha):
    """Paper over the card, thicker the smaller `alpha` is."""
    if alpha < 1.0:
        painter.setOpacity(1.0)
        painter.fillRect(QRectF(0, 0, *size), QColor(palette.paper.red(), palette.paper.green(),
                                                           palette.paper.blue(), round(255 * (1.0 - alpha))))


def draw_title(painter, size, title, subtitle, alpha=1.0):
    """The title card: the title large at the left of the middle, a short rule under it, the description below."""
    palette = theme.PAPER
    width, height = size
    s = height / 1080.0
    left = 0.11 * width
    painter.setPen(palette.ink)
    title_font = theme.sans(78 * s, QFont.Weight.DemiBold)
    top = 0.40 * height
    lines = _wrapped(title, title_font, 0.78 * width)[:2]
    painter.setFont(title_font)
    for k, line in enumerate(lines):
        painter.drawText(QPointF(left, top + k * 94 * s), line)
    y = top + (len(lines) - 1) * 94 * s + 44 * s
    painter.setPen(QPen(theme.PAPER.series[0], 5 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(left, y), QPointF(left + 120 * s, y))
    if subtitle:
        font = theme.sans(34 * s, QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(palette.dim)
        for k, line in enumerate(_wrapped(subtitle, font, 0.66 * width)[:WORDS_AT_MOST]):
            painter.drawText(QPointF(left, y + 66 * s + k * 48 * s), line)
    _veil(painter, size, palette, alpha)


def draw_end(painter, size, scene, title, shot, alpha=1.0):
    """The end card: the title, the scene's clock, what stopped it, and a table of each body's last place and speed."""
    from simulation.observables import film_readings, readings

    palette = theme.PAPER
    width, height = size
    s = height / 1080.0
    left = 0.11 * width
    painter.setPen(palette.dim)
    painter.setFont(theme.sans(24 * s, QFont.Weight.Medium))
    painter.drawText(QPointF(left, 0.20 * height), "END OF THE RUN")
    painter.setPen(palette.ink)
    title_text = title or ""
    title_font = theme.sans(52 * s, QFont.Weight.DemiBold)
    title_lines = _wrapped(title_text, title_font, 0.78 * width)
    if len(title_lines) > 1:
        title_font = theme.sans(42 * s, QFont.Weight.DemiBold)
        title_lines = _wrapped(title_text, title_font, 0.78 * width)[:2]
    painter.setFont(title_font)
    for k, line in enumerate(title_lines):
        painter.drawText(QPointF(left, 0.275 * height + k * 54 * s), line)
    rule_y = 0.315 * height + max(0, len(title_lines) - 1) * 54 * s
    painter.setPen(QPen(palette.series[0], 5 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(left, rule_y), QPointF(left + 120 * s, rule_y))
    clock = min(scene.time.value, shot["clock"][1])  # the film's end: the firing, inside the last step
    painter.setFont(theme.sans(28 * s))
    painter.setPen(palette.dim)
    energy = film_readings.plane_energy(scene, clock)
    stop_lbl = readings.stop_label(scene).strip()
    if "t =" in stop_lbl or stop_lbl.startswith("at "):
        stop_line = f"Stopped {stop_lbl}."
    else:
        stop_line = f"Stopped {stop_lbl}, at t = {clock:.6g} s."
    if energy is not None:
        stop_line += f"   E = {energy[2]:.4g} J  (T = {energy[0]:.4g} J, U = {energy[1]:.4g} J)"
    painter.drawText(QPointF(left, rule_y + 66 * s), stop_line)
    view = plane.View(scene, shot, size)
    axes = min(scene.axes, 3)
    names = plane.AXIS_NAMES + tuple(f"x{k}" for k in range(4, 40))
    columns = [(f"{names[a] if scene.axes > 1 else names[0]} (m)", a) for a in range(axes)] + [("speed (m/s)", None)]
    first, step = left + 0.27 * width, 0.15 * width
    y = 0.49 * height
    painter.setFont(theme.sans(22 * s, QFont.Weight.Medium))
    painter.setPen(palette.dim)
    for k, (label, _) in enumerate(columns):
        metrics = QFontMetricsF(painter.font())
        painter.drawText(QPointF(first + (k + 1) * step - metrics.horizontalAdvance(label), y), label)
    painter.setPen(QPen(palette.grid, 1.5 * s))
    painter.drawLine(QPointF(left, y + 18 * s), QPointF(first + len(columns) * step, y + 18 * s))
    y += 18 * s
    proven = {}
    if hasattr(scene.stop, "object_ids") and scene.occurrences(scene.stop):
        proven = scene.occurrences(scene.stop)[-1].calculator_states or {}
    landed = {}  # a body rested by a watch lies where that watch proves it (its calculator's place, within its radius),
    for occurrence in scene.occurrences():  # not at the step that noticed it: equal ranges then print equal
        for object_id, (place, _) in (occurrence.calculator_states or {}).items():
            landed[object_id] = [float(c.value) for c in place.components]
    obj_by_name = {obj.name: obj.id for obj in scene.objects()}
    for index, (body_name, trace) in enumerate(film_readings.plane_traces(scene)[:8]):
        place, velocity = plane.sample(trace, scene.axes, clock)
        obj_id = obj_by_name.get(body_name)
        if obj_id is not None and obj_id in proven:
            place, velocity = ([float(c.value) for c in part.components] for part in proven[obj_id])
        elif obj_id is not None and obj_id in landed:
            place = landed[obj_id]
        colour = palette.series[index % len(palette.series)]
        y += 52 * s
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(colour)
        painter.drawEllipse(QPointF(left + 9 * s, y - 9 * s), 9 * s, 9 * s)
        painter.setPen(palette.ink)
        painter.setFont(theme.sans(28 * s, QFont.Weight.Medium))
        painter.drawText(QPointF(left + 36 * s, y), body_name)
        painter.setFont(theme.readout_font(26 * s))
        metrics = QFontMetricsF(painter.font())
        for k, (_, axis) in enumerate(columns):
            value = plane._speed(velocity) if axis is None else place[axis]
            text = plane.rounded(value, view.decimals)
            painter.drawText(QPointF(first + (k + 1) * step - metrics.horizontalAdvance(text), y), text)
    painter.setFont(theme.sans(20 * s))
    painter.setPen(palette.dim)
    painter.drawText(QPointF(left, 0.93 * height), "Readings of the simulation, rounded for display.")
    _veil(painter, size, palette, alpha)
