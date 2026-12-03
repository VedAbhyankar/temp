"""The sandbox's GPU 3D view opened beside the solid view: a window of its own that the sandbox
feeds whenever it reads the scene (viz.refresh), with the same snapshot and the same paths the
solid view is given. The sandbox that opened it is `source`: the window reads from it the Show
switches the solid view has and the program's follow (Gpu3DView.sync), and the sandbox connects
its selection and drag handlers to the view's signals (viz.menus.open_gpu3d)."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout, QWidget

from viz.gpu3d.view import Gpu3DView


class Gpu3DWindow(QWidget):
    """A window holding the GPU view; it closes without ending the sandbox."""

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Window)
        self.setWindowTitle("3D view (GPU): drag to orbit, Shift+drag to pan, wheel to zoom, click a body to choose it")
        self.view = Gpu3DView(self)
        self.source = None  # the sandbox that feeds this window
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.view)
        self.resize(900, 700)

    def show_state(self, *args, **kwargs):
        self.view.sync(self.source)
        self.view.show_state(*args, **kwargs)
