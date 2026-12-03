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


@QmlElement
class GroundGeometry(QQuick3DGeometry):
    """A flat disc facing up, made of RINGS rings of SECTORS sectors, its colour solid out to
    SOLID of its radius and fading to nothing at its rim, so the ground melts into the sky; lit,
    it takes the bodies' shadows. Its size and height are set by set_disc."""

    RINGS, SECTORS, SOLID = 28, 72, 0.3
    STRIDE = 10 * 4  # position, normal, colour

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStride(self.STRIDE)
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Triangles)
        self.addAttribute(QQuick3DGeometry.Attribute.Semantic.PositionSemantic, 0,
                          QQuick3DGeometry.Attribute.ComponentType.F32Type)  # fmt: skip
        self.addAttribute(QQuick3DGeometry.Attribute.Semantic.NormalSemantic, 12,
                          QQuick3DGeometry.Attribute.ComponentType.F32Type)  # fmt: skip
        self.addAttribute(QQuick3DGeometry.Attribute.Semantic.ColorSemantic, 24,
                          QQuick3DGeometry.Attribute.ComponentType.F32Type)  # fmt: skip
        self.addAttribute(QQuick3DGeometry.Attribute.Semantic.IndexSemantic, 0,
                          QQuick3DGeometry.Attribute.ComponentType.U32Type)  # fmt: skip

    def set_disc(self, radius, height, colour):
        """A disc of `radius` scene units at y = `height`, in `colour` (r, g, b, 0..1)."""
        import math

        red, green, blue = colour
        table, indices = array("f"), array("I")
        table.extend((0.0, height, 0.0, 0.0, 1.0, 0.0, red, green, blue, 1.0))
        for ring in range(1, self.RINGS + 1):
            share = ring / self.RINGS
            fade = 1.0 if share <= self.SOLID else max(0.0, 1.0 - (share - self.SOLID) / (1.0 - self.SOLID))
            fade = fade * fade * (3.0 - 2.0 * fade)  # eased, so the rim has no edge
            for sector in range(self.SECTORS):
                angle = 2.0 * math.pi * sector / self.SECTORS
                table.extend((share * radius * math.cos(angle), height, share * radius * math.sin(angle),
                              0.0, 1.0, 0.0, red, green, blue, fade))  # fmt: skip
        for sector in range(self.SECTORS):
            following = (sector + 1) % self.SECTORS
            indices.extend((0, 1 + following, 1 + sector))
        for ring in range(1, self.RINGS):
            inner, outer = 1 + (ring - 1) * self.SECTORS, 1 + ring * self.SECTORS
            for sector in range(self.SECTORS):
                following = (sector + 1) % self.SECTORS
                indices.extend((inner + sector, inner + following, outer + sector,
                                inner + following, outer + following, outer + sector))  # fmt: skip
        self.setVertexData(QByteArray(table.tobytes()))
        self.setIndexData(QByteArray(indices.tobytes()))
        self.setBounds(QVector3D(-radius, height - 0.1, -radius), QVector3D(radius, height + 0.1, radius))
        self.update()


@QmlElement
class ArrowInstances(QQuick3DInstancing):
    """Instances of one built-in primitive (an arrow's shaft or its head), each a 3x4 transform, a
    colour and a row of custom data (20 floats, as BodyInstances), handed in as one flat table."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = QByteArray()
        self._count = 0

    @property
    def count(self):
        return self._count

    def set_table(self, table):
        """table: array('f') of 20 floats an instance."""
        self._data = QByteArray(table.tobytes())
        self._count = len(table) // 20
        self.markDirty()

    def getInstanceBuffer(self):
        return self._data, self._count


@QmlElement
class TrailGeometry(QQuick3DGeometry):
    """The paths as one triangle strip of camera-facing ribbons (trail.vert gives each vertex its
    width, facing the eye, so a path is a thick line however the scene is turned). A vertex is 12
    floats: its place, the direction the path runs there, its age mark and its side (-1 or +1), and
    its colour with opacity. The ribbons of the bodies are joined by degenerate triangles, so the
    geometry needs no index and a body's block is its own. Each block is held by the view and only
    its new points are written; this item takes the joined bytes."""

    STRIDE = 12 * 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStride(self.STRIDE)
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.TriangleStrip)
        floats = QQuick3DGeometry.Attribute.ComponentType.F32Type
        semantic = QQuick3DGeometry.Attribute.Semantic
        self.addAttribute(semantic.PositionSemantic, 0, floats)
        self.addAttribute(semantic.NormalSemantic, 12, floats)  # the direction of the path
        self.addAttribute(semantic.TexCoordSemantic, 24, floats)  # age, side
        self.addAttribute(semantic.ColorSemantic, 32, floats)
        self.addAttribute(semantic.IndexSemantic, 0, QQuick3DGeometry.Attribute.ComponentType.U32Type)
        self.vertices = 0

    def set_blocks(self, blocks, lows, highs):
        """blocks: the bodies' vertex blocks (bytes-like); lows, highs: the bounds, scene units."""
        data = b"".join(blocks)
        self.vertices = len(data) // self.STRIDE
        self.setVertexData(QByteArray(data))
        self.setIndexData(QByteArray(array("I", range(self.vertices)).tobytes()))
        if self.vertices:
            self.setBounds(QVector3D(*lows), QVector3D(*highs))
        self.update()
