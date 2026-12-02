"""The sandbox's GPU 3D view opened beside the solid view: a window of its own that the sandbox
feeds whenever it reads the scene (viz.refresh), with the same snapshot and the same paths the
solid view is given."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout, QWidget

from viz.gpu3d.view import Gpu3DView


class Gpu3DWindow(QWidget):
    """A window holding the GPU view; it closes without ending the sandbox."""

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Window)
        self.setWindowTitle("GPU 3D view (prototype): drag to orbit, wheel to zoom")
        self.view = Gpu3DView(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.view)
        self.resize(900, 700)

    def show_state(self, *args, **kwargs):
        self.view.show_state(*args, **kwargs)
