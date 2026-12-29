"""The Frame tab: the scene read from a frame riding one of its bodies (readings.frame).

The panel picks the rider, whether the frame's forces are counted, and whether the plane
is drawn from the frame (viz.plane_view), and whether a flat scene is stacked through time
in three axes (viz.frame_stack); the scene reads every body's motion there and
the first law's verdict (A2.20, A6.13). It computes no physics.
"""

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from viz.chrome.formatting import figure_text
from viz.controls.panels import _rows, _set_row, _table


class FramePanel(QWidget):
    """Every body with a mass as a frame riding a body reads it: place, velocity and
    acceleration there, the real net force, the frame's forces by name, what the
    forces counted leave unexplained, and whether the first two laws hold there."""

    HEADINGS = ["body", "x'", "v'", "a'", "real force", "the frame's forces", "unexplained",
                "laws hold"]  # fmt: skip

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox
        self.rider = QComboBox()
        self.rider.activated.connect(lambda i: self.sandbox.set_frame(self.rider.itemData(i)))
        self.turning = QCheckBox("turning with it")
        self.turning.clicked.connect(lambda _: self._chosen())
        self.counted = QCheckBox("count the frame's forces")
        self.counted.clicked.connect(self.sandbox.set_fictitious_forces)
        self.drawn = QCheckBox("draw the view from it")
        self.drawn.setChecked(True)
        self.drawn.setToolTip(
            "The plane draws every body's place, path and arrows as this frame reads them"
        )
        self.drawn.clicked.connect(self._drawn)
        self.stacked = QCheckBox("stack through time (3D)")
        self.stacked.setToolTip(
            "Draw the plane in three axes, x', y' and time up, from the frame chosen above: "
            "drag to turn it. A flat scene only; a scene of three axes is drawn in space already."
        )
        self.stacked.clicked.connect(self.sandbox.set_stack_mode)
        self.beside = QCheckBox("beside the scene's own frame")
        self.beside.setToolTip(
            "In the stack, drawn from the frame chosen above: the scene's own frame beside it, on "
            "one scale, so the same motion reads from both frames at once"
        )
        self.beside.clicked.connect(self.sandbox.set_stack_beside)
        self.heading = QLabel()
        self.heading.setWordWrap(True)
        self.table = _table(self.HEADINGS)
        row = QHBoxLayout()
        for widget in (QLabel("Frame:"), self.rider, self.turning, self.counted, self.drawn,
                       self.stacked, self.beside):  # fmt: skip
            row.addWidget(widget)
        row.addStretch(1)
        layout = QVBoxLayout(self)
        layout.addLayout(row)
        layout.addWidget(self.heading)
        layout.addWidget(self.table, 1)

    def _chosen(self):
        return self.sandbox.set_frame(self.rider.currentData(), self.turning.isChecked())

    def _drawn(self, on):
        """Draw the plane from the chosen frame, or in the scene's own: a setting of the view."""
        self.sandbox.draw_in_frame = bool(on)
        self.sandbox.refresh()

    def refresh(self, snapshot):
        frame = snapshot["frame"]
        bodies = [b for b in snapshot["objects"] if b.get("mass") is not None]
        self.rider.clear()
        self.rider.addItem("the scene's own", None)
        for body in bodies:
            self.rider.addItem(f"riding {body['name']}", body["id"])
        chosen = None if frame is None else frame["rider"]
        names = [None] + [b["name"] for b in bodies]
        self.rider.setCurrentIndex(names.index(chosen) if chosen in names else 0)
        self.turning.setChecked(bool(frame and frame["turning"]))
        self.turning.setEnabled(snapshot["axes"] == 2)
        self.counted.setChecked(snapshot["fictitious_forces"])
        self.drawn.setChecked(self.sandbox.draw_in_frame)
        self.drawn.setEnabled(frame is not None)
        self.stacked.setChecked(self.sandbox.stack_mode)
        self.stacked.setEnabled(snapshot["axes"] == 2)
        self.beside.setChecked(self.sandbox.stack_beside)
        self.beside.setEnabled(
            snapshot["axes"] == 2
            and frame is not None
            and self.sandbox.draw_in_frame
            and self.sandbox.stack_mode
        )  # the stack beside: only while the stack is drawn from the chosen frame
        rows = [] if frame is None else frame["bodies"]
        if frame is None:
            self.heading.setText("The scene is read in its own frame, which is inertial (A2.10).")
        else:
            failing = [r["name"] for r in rows if not r["holds"]]
            verdict = (
                "the first two laws hold for every body"
                if not failing
                else f"the first two laws fail for {', '.join(failing)}"
            )
            self.heading.setText(f"Read from a frame riding {frame['rider']}: {verdict}.")
        self.table.setRowCount(len(rows))
        for index, found in enumerate(rows):
            forces = "; ".join(f"{k} {figure_text(f, 6)}" for k, f in found["fictitious"].items())
            _set_row(
                self.table,
                index,
                [found["name"]]
                + [figure_text(found[key], 6) for key in ("x", "v", "a", "force")]
                + [forces, figure_text(found["unexplained"], 6), "yes" if found["holds"] else "no"],
            )

    def rows(self):
        return _rows(self.table)
