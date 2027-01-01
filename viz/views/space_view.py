"""What the plane view and the solid view share: the scene as last read out, the arrows' scales,
the region a fitted view shows, and the overlays drawn over the bodies.

The drawing and the handling live in four parts, by what they do: vector_arrows (a body's arrows
and their key), body_drawing (its disc, name and shape), field_drawing (the potential and the
field) and space_pointer (selecting, dragging and naming under the pointer). Every position,
velocity and force drawn is one the simulation recorded or read out.

An overlay drawn over the bodies (contact points, say) joins a view's `overlays`. Each is an
object with two methods: show_state(snapshot), called as the view is given the scene, and
paint(painter, projection, view), called after the bodies are drawn.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QWidget

from viz.overlays.body_drawing import BODY, BodyDrawing
from viz.overlays.field_drawing import FieldDrawing
from viz.chrome.formatting import nice_ceiling, number, values_of
from viz.overlays.projection import LEAST_SPAN, bounds_of, padded
from viz.chrome.space_pointer import PointerHandling
from viz.overlays.vector_arrows import ARROW, VectorArrows

__all__ = ["ARROW", "BODY", "OVERSHOOT", "SpaceView", "dynamics_line", "force_arrows_of",
           "values_of"]  # fmt: skip

OVERSHOOT = 1.25  # the longest arrow, as a multiple of ARROW
EDGE = 60  # pixels beyond the view's edges within which lines are still drawn


def force_arrows_of(body):
    """A body's force arrows as the simulation reads them out: [(kind, name,
    figure)], each named force ("force"), then its weight ("weight", when the
    scene has a field), each force of the frame it is drawn from ("frame", A2.20),
    then the net force ("net"); none for a body without a mass."""
    if "mass" not in body:
        return []
    arrows = [("force", name, figure) for name, figure in body["forces"].items()]
    arrows += [("pull", f"pull of {name}", f) for name, f in body.get("pulls", {}).items()]
    if body["weight"] is not None:
        arrows.append(("weight", "weight", body["weight"]))
    arrows += [("frame", name, f) for name, f in body.get("frame_forces", {}).items()]  # A2.20
    return arrows + [("net", "net force", body["net_force"])]


def dynamics_line(body):
    """A body with a mass in one line of text: its mass, the net force on it and
    the acceleration that gives it, each as the simulation reads it out."""
    net, a = body["net_force"], body["a"]
    return (
        f"mass {number(body['mass']['value'], 6)} kg;  "
        f"net force ({', '.join(number(c, 5) for c in values_of(net))}) N, "
        f"|F| = {number(net['magnitude']['value'], 5)} N;  "
        f"a = F/m = ({', '.join(number(c, 5) for c in values_of(a))}) m/s²"
    )


class SpaceView(PointerHandling, VectorArrows, BodyDrawing, FieldDrawing, QWidget):
    """A view of a scene of two or three axes. Subclasses give the projection
    and the drawing; this holds the scene's state as last shown."""

    object_clicked = Signal(str)
    edit_dragged = Signal(
        str, str, str, object
    )  # id, position/velocity/acceleration/force, name, {axis: text}
    drag_started = Signal()
    drag_finished = Signal()
    add_requested = Signal(object, bool)  # [text per axis] in m, with a mass
    rest_requested = Signal(str)
    remove_requested = Signal(str)
    region_changed = Signal()  # zoomed, panned, turned or resized: the field's samples may not do
    AXES = 2

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 220)
        self.setMouseTracking(True)
        self.show_calculator = True
        self.show_ranges = True
        self.show_velocity = True
        self.show_acceleration = False
        self.show_forces = False  # calm by default: forces drawn where a program shows them
        self.show_position = False  # r, from the origin to the body (Tier 1's vector views)
        self.show_displacement = False  # Δr, from the chosen start to the body
        self.show_gap = False  # B - A, from the first body to the second
        self.show_relative_velocity = False  # v_B - v_A
        self.relative = None  # readings.relative: the two bodies' difference
        self.show_components = False  # each arrow's components drawn along the axes
        self.hidden_forces = set()  # names of forces left out ("net force" for the net force)
        self.displacements = {}  # {id: readings.displacement}, for the arrow from the start
        self.show_orbit = False  # the eccentricity vector and the angular momentum (A5.51)
        self.orbits = {}  # {id: readings.orbit}, each body's orbit about its primary
        self.force_arrows = {}  # {id: [(kind, name, figure)]}, as force_arrows_of reads them
        self._force_reference = 0.0
        self._bodies = []
        self._general_solvers = []
        self._watches = []
        self._paths = {}
        self._calculator_paths = {}
        self._strobe = {}
        self._extents = {}
        self._selected = None
        self._speed_reference = 0.0
        self._acceleration_reference = 0.0
        self.drawn_in = None  # readings.drawn_in_frame's frame, while the view is drawn from it
        self.projected = None  # readings.projection's plane and numbers, a space of four axes
        self._view = None  # the projection once a person zooms or pans; None: fitted
        self._drag = None
        self._grab = None  # a body or a ring being dragged
        self.has_ground = True
        self.focus_points = None  # the header's `zoom`: the places the fitted view holds, and no others (viz.focus)
        self.links = []  # the header's `link`: [(id, id)] drawn as dashed lines
        self.equal_arrows = False  # every arrow one length, its size given by its shade
        self._rings = []  # the rings drawn in the paint under way
        self._names = []  # where names were drawn in the paint under way
        self._arrows = []  # (tail, tip, text): the arrows drawn in the paint under way
        self._too_short = 0  # arrows to scale too short to see, in the paint under way
        self._hovered = None  # (pixel, text): the arrow under the pointer, named there
        self._sizes = {}  # quantity: ColourScale of the sizes of its arrows, for one length
        self.show_potential = False  # the potential field drawn, a setting of the sandbox
        self.show_field = False  # the vector field drawn, a setting of the sandbox
        self._field = None  # readings.field_samples, as last given
        self._field_lattice = None  # the request those samples answer
        self._field_arrows = []  # the field arrows drawn in the paint under way
        self.overlays = []  # drawn over the bodies: see the module's docstring
        self.show_values = False  # the selected body's values written at the top left
        self._pointer_inside = False  # the handling hint shows while the pointer is here

    def show_state(
        self, snapshot, watch_rows, paths, calculator_paths, strobe, selected=None, extents=None
    ):
        """Draw the scene as `snapshot` reads it. paths: {id: [(x, y[, z]), ...]},
        each body's recorded positions; calculator_paths: the calculator's
        positions for it, in the same form; strobe: {id: [(x, y[, z]), ...]};
        extents: {id: [(low, high) per axis]}, where the run previewed to its
        stop goes, so a fitted view shows the whole run from its start."""
        self._bodies = snapshot["objects"]
        self._general_solvers = snapshot.get("general_solvers") or []
        self.drawn_in = snapshot.get("drawn_in")  # the frame the scene is drawn from; None: its own
        self.projected = snapshot.get("projection")  # a space of four axes' plane, else None
        # A ground is drawn where something falls toward it: a field, or a body without a
        # mass given an upright acceleration. A table or the ice seen from above has none.
        self.has_ground = self.drawn_in is None and (  # the ground is the scene's y = 0
            snapshot.get("gravity") is not None
            or snapshot.get("planet") is not None
            or any(values_of(body["a"])[1] != 0.0 for body in self._bodies if "mass" not in body)
        )
        self._watches = [w for w in watch_rows if w["kind"] == "position"]
        self._paths, self._calculator_paths = paths or {}, calculator_paths or {}
        self._strobe, self._extents = strobe or {}, extents or {}
        self._selected = selected
        self.force_arrows = {body["id"]: force_arrows_of(body) for body in self._bodies}
        self._sizes = self._size_scales()
        for overlay in self.overlays:
            overlay.show_state(snapshot)
        if self.dragging():
            self.update()  # the scales hold still under a drag
            return
        for body in self._bodies:
            self._speed_reference = self._reference(
                self._speed_reference, body["v"]["magnitude"]["value"]
            )
            self._acceleration_reference = self._reference(
                self._acceleration_reference, body["a"]["magnitude"]["value"]
            )
            for _, _, figure in self.force_arrows[body["id"]]:
                self._force_reference = self._reference(
                    self._force_reference, figure["magnitude"]["value"]
                )
        self.update()

    def show_orbits(self, found):
        """Each body's orbit about its primary, {id: readings.orbit}, for the eccentricity
        vector and the angular momentum (A5.51)."""
        self.orbits = found or {}
        self.update()

    def show_relative(self, found):
        """The gap and the relative velocity of the first two bodies, readings.relative, or None."""
        self.relative = found
        self.update()

    def show_displacements(self, found):
        """The displacement since the chosen start of each body, {id: readings.displacement},
        for the arrow of Δr; none where the scene is drawn from a frame."""
        self.displacements = found or {}
        self.update()

    @staticmethod
    def _reference(reference, size):
        """The arrow scale's reference once a size is seen: kept while the size's
        arrow is at most OVERSHOOT times ARROW long, else the size over
        OVERSHOOT rounded up to 1, 2 or 5 times a power of ten."""
        if size > OVERSHOOT * reference:
            return nice_ceiling(size / OVERSHOOT)
        return reference

    def seed_scales(self, speed, acceleration):
        """Fix the velocity and acceleration scales to the greatest magnitudes of the whole previewed run,
        so that one arrow length stands for one size at every moment; later sizes grow them only past the run's own."""
        self._speed_reference = self._reference(self._speed_reference, speed)
        self._acceleration_reference = self._reference(self._acceleration_reference, acceleration)

    def reset_scales(self):
        """Forget the arrows' scales: a new scene sets its own."""
        self._speed_reference = self._acceleration_reference = self._force_reference = 0.0

    def fit(self):
        """Forget any zoom or pan: show everything again."""
        self._view = None
        self.update()

    @property
    def speed_reference(self):
        """The speed an arrow ARROW pixels long stands for, in m/s; 0 before any motion."""
        return self._speed_reference

    @property
    def force_reference(self):
        """The force an arrow ARROW pixels long stands for, in N; 0 before any force."""
        return self._force_reference

    def world_bounds(self):
        """[(low, high) per axis] holding every body, its path, the calculator's
        position and path, strobe marks, the run previewed and every watched
        place, padded as the track pads its line."""
        if self.focus_points:
            return self._bounds_of(list(self.focus_points))
        return self._bounds_of(self._points())

    def _points(self):
        """Every place the view must hold: each body, its path and the calculator's, strobe marks, the
        previewed run, an overlay's region."""
        points = []
        for body in self._bodies:
            points.append(values_of(body["x"]))
            if body["calculator_x"] is not None:  # none under gravitation (A5.9)
                points.append(values_of(body["calculator_x"]))
        for collection in (self._paths, self._calculator_paths, self._strobe):
            for found in collection.values():
                points += found
        for extent in self._extents.values():
            points += [tuple(low for low, _ in extent), tuple(high for _, high in extent)]
        # an overlay with a region of its own (Tier 12's gases), in the scene's own places, so
        # none while the view is drawn from a frame, where no overlay is drawn
        for overlay in self.overlays if self.drawn_in is None else ():
            found = overlay.points() if hasattr(overlay, "points") else []
            points += [tuple(p) + (0.0,) * (self.AXES - len(p)) for p in found]
        return points

    def _bounds_of(self, points):
        bounds = bounds_of(points)
        if bounds is None:
            bounds = [(-1.0, 10.0), (-1.0, 6.0), (-1.0, 6.0)][: self.AXES]
        elif not self._bodies and len(points) > 0:
            return padded(bounds, least=0.0)  # a gas a few nanometres across, shown whole
        for watch in self._watches:
            if watch["axis"] is not None and watch["axis"] < self.AXES:
                low, high = bounds[watch["axis"]]
                value = watch["target"]["value"]
                bounds[watch["axis"]] = (min(low, value), max(high, value))
        # the least span is the widest axis's, so a run of centimetres (or of light years) fills the view; a scene
        # that does not move at all shows LEAST_SPAN about it
        widest = max(high - low for low, high in bounds)
        return padded(bounds, least=widest if widest > 0.0 else LEAST_SPAN)

    @staticmethod
    def _quiet(ink, alpha):
        colour = QColor(ink)
        colour.setAlpha(alpha)
        return colour

    def _backed_text(self, painter, rect, text, colour, align=Qt.AlignmentFlag.AlignLeft):
        """A line of text in `rect` on a translucent patch of the background, so
        it stays readable over the paths and grid beneath it."""
        shown = painter.boundingRect(rect, align, text).adjusted(-2, 0, 2, 0)
        backing = QColor(self.palette().base().color())
        backing.setAlpha(200)
        painter.fillRect(shown, backing)
        painter.setPen(colour)
        painter.drawText(rect, align, text)

    def _drawn_width(self):
        """The width the scene itself is drawn in: the whole view, unless a
        subclass keeps a column beside it for something else."""
        return self.width()

    def _on_screen(self, point, edge=EDGE):
        return (
            -edge <= point.x() <= self.width() + edge and -edge <= point.y() <= self.height() + edge
        )

    def _clip_rect(self):
        return (-EDGE, -EDGE, self.width() + EDGE, self.height() + EDGE)

    def _selected_body(self):
        return next((b for b in self._bodies if b["id"] == self._selected), None)

    def _begin_paint(self):
        """Forget what the last paint drew: names, rings and arrows are drawn anew."""
        self._names, self._rings, self._arrows, self._too_short = [], [], [], 0
        self._field_arrows = []

    def _draw_overlays(self, painter, projection):
        """Each overlay's own drawing, over the bodies; none from a frame, as each draws
        the scene's own places."""
        if self.drawn_in is not None:
            return
        for overlay in self.overlays:
            overlay.paint(painter, projection, self)
