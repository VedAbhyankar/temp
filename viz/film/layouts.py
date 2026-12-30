"""The layouts a shot may name, each a function (painter, scene, shot, context) that draws one
frame over the whole frame from the scene's readings: LAYOUTS maps a name to its function.

context: {"size": (width, height), "fps", "clock_end" (seconds, the furthest any shot reaches),
"film_seconds"}. Drawing only; each number is read from simulation/.
"""

from PySide6.QtCore import QRectF, Qt

from viz.film import field_cinema, gas_blast, heat_engine, light, mesh_cinema, plane, reversed_gas, slinky, slinky_weight, theme


def _clock(painter, scene, shot, context):
    """The scene's clock, in the readout face, at the frame's centre."""
    width, height = context["size"]
    painter.setPen(theme.DIM)
    painter.setFont(theme.readout_font(0.03 * height))
    painter.drawText(QRectF(0, 0.45 * height, width, 0.05 * height), Qt.AlignmentFlag.AlignCenter,
                     f"t = {scene.time.value:.6g} s")  # fmt: skip


def _space(painter, scene, shot, context):
    """The space layout is drawn in 3D by viz/film/space.py, which executes the shot's view lines; no painter draws
    it."""
    raise ValueError("a space shot is drawn by viz/film/space.py (tools/world.py render dispatches it there)")


def _levels(painter, scene, shot, context):
    """The levels layout is drawn by viz/film/levels.py, which executes the shot's alpha sweep; no painter draws it."""
    raise ValueError("a levels shot is drawn by viz/film/levels.py (tools/world.py render dispatches it there)")


LEVELS_NOTES = (
    "The levels layout draws a flat figure (viz/film/levels.py): each level's energy against Z alpha, the ladder at "
    "the frame's alpha on the same axis, and the n = 2 doublet against its leading term. Every level and number is "
    "simulation/atom_world.py's ladder_at, Dirac's formula for a point nucleus (labelled as a closed form on the figure).",
)
SPACE_NOTES = (
    "The space layout draws the run in 3D (viz/film/space.py, viz/film/bodies_space.py, viz/film/render3d.py): "
    "spheres for the charges, ribbons for the paths and the traced lines of B, a glass tube for a wire, one stated "
    "tone curve. No bloom, depth of field, grid, stars or travelling dashes are drawn.",
    "A shot in a rest frame draws each charge at that frame's time (the Lorentz transformation re-times every event); "
    "the numbers on screen are the run's, the frame check's with proven ranges.",
)
LAYOUTS = {"plane": plane.draw, "clock": _clock, "field cinema": field_cinema.draw, "field3d": mesh_cinema.draw,
           "heat engine": heat_engine.draw, "gas blast": gas_blast.draw, "light": light.draw,
           "reversed gas": reversed_gas.draw, "slinky": slinky.draw, "slinky weight": slinky_weight.draw,
           "space": _space, "levels": _levels}
LAYOUT_NOTES = {
    "space": SPACE_NOTES,
    "levels": LEVELS_NOTES,
    "plane": plane.NOTES,
    "field cinema": field_cinema.NOTES,
    "field3d": mesh_cinema.NOTES,
    "clock": ("The clock layout shows the scene's clock and nothing else.",),
    "heat engine": heat_engine.NOTES,
    "gas blast": gas_blast.NOTES,
    "light": light.NOTES,
    "reversed gas": reversed_gas.NOTES,
    "slinky": slinky.NOTES,
    "slinky weight": slinky_weight.NOTES,
}
