"""The layouts a shot may name, each a function (painter, scene, shot, context) that draws one
frame over the whole frame from the scene's readings: LAYOUTS maps a name to its function.

context: {"size": (width, height), "fps", "clock_end" (seconds, the furthest any shot reaches),
"film_seconds"}. Drawing only; each number is read from simulation/.
"""

from PySide6.QtCore import QRectF, Qt

from viz.film import gas_blast, heat_engine, light, plane, reversed_gas, slinky, slinky_weight, theme


def _clock(painter, scene, shot, context):
    """The scene's clock, in the readout face, at the frame's centre."""
    width, height = context["size"]
    painter.setPen(theme.DIM)
    painter.setFont(theme.readout_font(0.03 * height))
    painter.drawText(QRectF(0, 0.45 * height, width, 0.05 * height), Qt.AlignmentFlag.AlignCenter,
                     f"t = {scene.time.value:.6g} s")  # fmt: skip


LAYOUTS = {"clock": _clock, "heat engine": heat_engine.draw, "gas blast": gas_blast.draw,
           "light": light.draw, "plane": plane.draw, "reversed gas": reversed_gas.draw, "slinky": slinky.draw,
           "slinky weight": slinky_weight.draw}
LAYOUT_NOTES = {
    "clock": ("The clock layout shows the scene's clock and nothing else.",),
    "heat engine": heat_engine.NOTES,
    "gas blast": gas_blast.NOTES,
    "light": light.NOTES,
    "plane": plane.NOTES,
    "reversed gas": reversed_gas.NOTES,
    "slinky": slinky.NOTES,
    "slinky weight": slinky_weight.NOTES,
}
