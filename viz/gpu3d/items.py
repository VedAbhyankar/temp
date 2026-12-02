"""The two Qt Quick 3D items the GPU view draws with, registered for QML as Gpu3D 1.0.

BodyInstances: one sphere drawn once per body by GPU instancing, so a thousand bodies are one
draw call; each instance carries its place, its size and its colour.
LineGeometry: a set of line segments, each end with its own colour, for the trails and the axes.

Both only hold what the view hands them; no physics is computed here.
"""

from array import array

from PySide6.QtCore import QByteArray
from PySide6.QtGui import QVector3D
from PySide6.QtQml import QmlElement
from PySide6.QtQuick3D import QQuick3DGeometry, QQuick3DInstancing

QML_IMPORT_NAME = "Gpu3D"
QML_IMPORT_MAJOR_VERSION = 1


@QmlElement
class BodyInstances(QQuick3DInstancing):
    """Instances of the unit sphere (the built-in "#Sphere", 50 units in radius)."""

    SPHERE_RADIUS = 50.0  # Qt Quick 3D's "#Sphere", in scene units

    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = QByteArray()
        self._count = 0

    @property
    def count(self):
        """The spheres drawn."""
        return self._count

    def set_bodies(self, bodies):
        """bodies: [(x, y, z, radius, (r, g, b))], places and radii in scene units, colours 0..1.
        Each instance is a 3x4 transform in three rows of four floats, its colour and a row of
        custom data, 80 bytes in all (QQuick3DInstancing's table entry)."""
        table = array("f")
        scale = 1.0 / self.SPHERE_RADIUS
        for x, y, z, radius, (red, green, blue) in bodies:
            s = radius * scale
            table.extend((s, 0.0, 0.0, x, 0.0, s, 0.0, y, 0.0, 0.0, s, z,
                          red, green, blue, 1.0, 0.0, 0.0, 0.0, 0.0))  # fmt: skip
        self._data = QByteArray(table.tobytes())
        self._count = len(bodies)
        self.markDirty()

    def getInstanceBuffer(self):
        return self._data, self._count


@QmlElement
class LineGeometry(QQuick3DGeometry):
    """Line segments drawn from an indexed vertex list: a position and a colour per vertex, and
    two indices a segment, so a path of L places is L vertices and 2 (L - 1) indices."""

    STRIDE = 7 * 4  # three floats of position, four of colour

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStride(self.STRIDE)
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Lines)
        self.addAttribute(QQuick3DGeometry.Attribute.Semantic.PositionSemantic, 0,
                          QQuick3DGeometry.Attribute.ComponentType.F32Type)  # fmt: skip
        self.addAttribute(QQuick3DGeometry.Attribute.Semantic.ColorSemantic, 12,
                          QQuick3DGeometry.Attribute.ComponentType.F32Type)  # fmt: skip
        self.addAttribute(QQuick3DGeometry.Attribute.Semantic.IndexSemantic, 0,
                          QQuick3DGeometry.Attribute.ComponentType.U32Type)  # fmt: skip
        self.segments = 0

    def set_segments(self, vertices, indices):
        """vertices: array('f'), seven floats a vertex (x, y, z, r, g, b, a); indices: array('I'),
        two to a segment."""
        self.segments = len(indices) // 2
        self.setVertexData(QByteArray(vertices.tobytes()))
        self.setIndexData(QByteArray(indices.tobytes()))
        if len(vertices):
            xs, ys, zs = vertices[0::7], vertices[1::7], vertices[2::7]
            self.setBounds(QVector3D(min(xs), min(ys), min(zs)), QVector3D(max(xs), max(ys), max(zs)))
        self.update()
