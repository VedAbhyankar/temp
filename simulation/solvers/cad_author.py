"""Pure-Python parametric CSG/SDF CAD authoring engine with marching tetrahedra export.

Standard library only; zero numpy, scipy, or ctypes dependencies (A0.49).
Provides:
  - CADDocument with parametric variable expressions evaluated via a safe AST walker;
  - solid primitives: BoxPart, CylinderPart, SpherePart, ExtrudeSolid, RevolveSolid;
  - boolean operations: union, subtract, intersect;
  - marching-tetrahedra surface extraction with outward gradient-oriented winding;
  - ASCII/binary .stl, Wavefront .obj, .scene emission, and JSON round-trip persistence.
"""

from __future__ import annotations

import ast
import json
import math
from pathlib import Path
import struct
from typing import Any, Mapping, Sequence

TIER = (10, "")

Vec3 = tuple[float, float, float]
Vec2 = tuple[float, float]
Tri = tuple[int, int, int]
ParamExpr = float | int | str
Bounds3 = tuple[Vec3, Vec3]

_SAFE_FUNCS: dict[str, Any] = {
    "abs": abs,
    "min": min,
    "max": max,
    "pow": pow,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "atan2": math.atan2,
    "hypot": math.hypot,
    "exp": math.exp,
    "log": math.log,
    "radians": math.radians,
    "degrees": math.degrees,
}

_SAFE_CONSTS: dict[str, float] = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}

# Six Kuhn tetrahedra per hex cell for unambiguous marching tetrahedra extraction.
_MT_KUHN_TETS: tuple[tuple[int, int, int, int], ...] = (
    (0, 1, 3, 7),
    (0, 1, 5, 7),
    (0, 2, 3, 7),
    (0, 2, 6, 7),
    (0, 4, 5, 7),
    (0, 4, 6, 7),
)


def eval_param_expr(expr: ParamExpr, params: Mapping[str, float] | None = None) -> float:
    """Safely evaluate a numeric value or arithmetic expression against params."""
    if isinstance(expr, (int, float)):
        return float(expr)
    if not isinstance(expr, str):
        raise TypeError(f"parameter expression must be number or str, got {type(expr).__name__}")
    text = expr.strip()
    if not text:
        raise ValueError("empty parameter expression")
    env = params or {}
    tree = ast.parse(text, mode="eval")

    def _walk(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id in env:
                return float(env[node.id])
            if node.id in _SAFE_CONSTS:
                return _SAFE_CONSTS[node.id]
            raise ValueError(f"unknown parameter name: {node.id!r}")
        if isinstance(node, ast.UnaryOp):
            operand = _walk(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            if isinstance(node.op, ast.USub):
                return -operand
            raise ValueError(f"unsupported unary operator: {type(node.op).__name__}")
        if isinstance(node, ast.BinOp):
            left = _walk(node.left)
            right = _walk(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.Pow):
                if abs(right) > 100.0:
                    raise ValueError(f"exponent magnitude exceeds safety limit: {right}")
                return left**right
            raise ValueError(f"unsupported binary operator: {type(node.op).__name__}")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _SAFE_FUNCS:
                raise ValueError(f"disallowed call in parameter expression: {text!r}")
            if node.keywords:
                raise ValueError("keyword arguments are disallowed in parameter expressions")
            fn = _SAFE_FUNCS[node.func.id]
            args = [_walk(a) for a in node.args]
            return float(fn(*args))
        raise ValueError(f"disallowed syntax {type(node).__name__} in expression {text!r}")

    return _walk(tree)


def _eval_vec3(raw: Sequence[ParamExpr], params: Mapping[str, float]) -> Vec3:
    return (
        eval_param_expr(raw[0], params),
        eval_param_expr(raw[1], params),
        eval_param_expr(raw[2], params),
    )


def _serialize_expr(val: ParamExpr) -> int | float | str:
    if isinstance(val, str):
        return val
    return float(val)


def _to_local(
    x: float,
    y: float,
    z: float,
    center: Vec3,
    rotation_deg: Vec3,
    axis: str = "z",
) -> Vec3:
    """Transform world point into a part's local frame (axis alignment and XYZ inverse Euler)."""
    lx = x - center[0]
    ly = y - center[1]
    lz = z - center[2]

    rx, ry, rz = rotation_deg
    if rz != 0.0:
        a = -math.radians(rz)
        ca, sa = math.cos(a), math.sin(a)
        lx, ly = ca * lx - sa * ly, sa * lx + ca * ly
    if ry != 0.0:
        a = -math.radians(ry)
        ca, sa = math.cos(a), math.sin(a)
        lx, lz = ca * lx + sa * lz, -sa * lx + ca * lz
    if rx != 0.0:
        a = -math.radians(rx)
        ca, sa = math.cos(a), math.sin(a)
        ly, lz = ca * ly - sa * lz, sa * ly + ca * lz

    if axis == "x":
        return (ly, lz, lx)
    if axis == "y":
        return (lz, lx, ly)
    return (lx, ly, lz)


def _rotated_box_bounds(center: Vec3, half: Vec3, rotation_deg: Vec3, axis: str = "z") -> Bounds3:
    """Compute world-space axis-aligned bounding box of a rotated local box."""
    if axis == "x":
        hx, hy, hz = half[2], half[0], half[1]
    elif axis == "y":
        hx, hy, hz = half[1], half[2], half[0]
    else:
        hx, hy, hz = half

    rx, ry, rz = (math.radians(a) for a in rotation_deg)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)

    # Combined rotation matrix R = Rz * Ry * Rx applied to local half-extents.
    r00 = cz * cy
    r01 = cz * sy * sx - sz * cx
    r02 = cz * sy * cx + sz * sx
    r10 = sz * cy
    r11 = sz * sy * sx + cz * cx
    r12 = sz * sy * cx - cz * sx
    r20 = -sy
    r21 = cy * sx
    r22 = cy * cx

    ex = abs(r00) * hx + abs(r01) * hy + abs(r02) * hz
    ey = abs(r10) * hx + abs(r11) * hy + abs(r12) * hz
    ez = abs(r20) * hx + abs(r21) * hy + abs(r22) * hz
    return (
        (center[0] - ex, center[1] - ey, center[2] - ez),
        (center[0] + ex, center[1] + ey, center[2] + ez),
    )


def _polygon_sdf_2d(px: float, py: float, poly: Sequence[Vec2]) -> float:
    """Exact 2D signed distance to a closed polygon (negative inside, positive outside)."""
    n = len(poly)
    if n < 3:
        raise ValueError("polygon profile requires at least 3 vertices")
    v0 = poly[0]
    d2 = (px - v0[0]) ** 2 + (py - v0[1]) ** 2
    sign = 1.0
    for i in range(n):
        a = poly[i]
        b = poly[(i - 1) % n]
        ex = b[0] - a[0]
        ey = b[1] - a[1]
        wx = px - a[0]
        wy = py - a[1]
        ee = ex * ex + ey * ey
        t = 0.0 if ee <= 1e-24 else max(0.0, min(1.0, (wx * ex + wy * ey) / ee))
        bx = wx - ex * t
        by = wy - ey * t
        cand = bx * bx + by * by
        if cand < d2:
            d2 = cand
        c1 = py >= a[1]
        c2 = py < b[1]
        c3 = ex * wy > ey * wx
        if (c1 and c2 and c3) or (not c1 and not c2 and not c3):
            sign = -sign
    return sign * math.sqrt(max(0.0, d2))


class CADNode:
    """Base node for parametric CSG/SDF parts and boolean operations."""

    kind: str = "node"

    def __init__(self, name: str) -> None:
        self.name = str(name)

    def distance(self, x: float, y: float, z: float, params: Mapping[str, float] | None = None) -> float:
        raise NotImplementedError

    def bounds(self, params: Mapping[str, float] | None = None) -> Bounds3:
        raise NotImplementedError

    def to_dict(self) -> dict[str, Any]:
        raise NotImplementedError

    def label(self) -> str:
        return f"{self.name} ({self.kind})"

    def children_names(self) -> tuple[str, ...]:
        return ()

    def union(self, other: "CADNode", name: str | None = None) -> "BooleanNode":
        return BooleanNode(name or f"{self.name}_union_{other.name}", "union", self, other)

    def subtract(self, other: "CADNode", name: str | None = None) -> "BooleanNode":
        return BooleanNode(name or f"{self.name}_sub_{other.name}", "subtract", self, other)

    def intersect(self, other: "CADNode", name: str | None = None) -> "BooleanNode":
        return BooleanNode(name or f"{self.name}_int_{other.name}", "intersect", self, other)

    def __or__(self, other: "CADNode") -> "BooleanNode":
        return self.union(other)

    def __sub__(self, other: "CADNode") -> "BooleanNode":
        return self.subtract(other)

    def __and__(self, other: "CADNode") -> "BooleanNode":
        return self.intersect(other)


class BoxPart(CADNode):
    """Parametric axis-aligned or rotated solid rectangular box."""

    kind = "box"

    def __init__(
        self,
        name: str,
        size: Sequence[ParamExpr] = (1.0, 1.0, 1.0),
        center: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
        rotation_deg: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
    ) -> None:
        super().__init__(name)
        self.size = (_serialize_expr(size[0]), _serialize_expr(size[1]), _serialize_expr(size[2]))
        self.center = (_serialize_expr(center[0]), _serialize_expr(center[1]), _serialize_expr(center[2]))
        self.rotation_deg = (
            _serialize_expr(rotation_deg[0]),
            _serialize_expr(rotation_deg[1]),
            _serialize_expr(rotation_deg[2]),
        )

    def distance(self, x: float, y: float, z: float, params: Mapping[str, float] | None = None) -> float:
        p = params or {}
        sx, sy, sz = _eval_vec3(self.size, p)
        cx, cy, cz = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        lx, ly, lz = _to_local(x, y, z, (cx, cy, cz), rot)
        qx = abs(lx) - 0.5 * abs(sx)
        qy = abs(ly) - 0.5 * abs(sy)
        qz = abs(lz) - 0.5 * abs(sz)
        outside = math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2 + max(qz, 0.0) ** 2)
        inside = min(max(qx, qy, qz), 0.0)
        return outside + inside

    def bounds(self, params: Mapping[str, float] | None = None) -> Bounds3:
        p = params or {}
        sx, sy, sz = _eval_vec3(self.size, p)
        ctr = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        return _rotated_box_bounds(ctr, (0.5 * abs(sx), 0.5 * abs(sy), 0.5 * abs(sz)), rot)

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "name": self.name,
            "size": list(self.size),
            "center": list(self.center),
            "rotation_deg": list(self.rotation_deg),
        }


class CylinderPart(CADNode):
    """Parametric capped finite solid cylinder oriented along x, y, or z."""

    kind = "cylinder"

    def __init__(
        self,
        name: str,
        radius: ParamExpr = 0.5,
        height: ParamExpr = 1.0,
        center: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
        axis: str = "z",
        rotation_deg: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
    ) -> None:
        super().__init__(name)
        if axis not in ("x", "y", "z"):
            raise ValueError(f"cylinder axis must be 'x', 'y', or 'z', got {axis!r}")
        self.radius = _serialize_expr(radius)
        self.height = _serialize_expr(height)
        self.center = (_serialize_expr(center[0]), _serialize_expr(center[1]), _serialize_expr(center[2]))
        self.axis = axis
        self.rotation_deg = (
            _serialize_expr(rotation_deg[0]),
            _serialize_expr(rotation_deg[1]),
            _serialize_expr(rotation_deg[2]),
        )

    def distance(self, x: float, y: float, z: float, params: Mapping[str, float] | None = None) -> float:
        p = params or {}
        r = max(1e-9, abs(eval_param_expr(self.radius, p)))
        h = max(1e-9, abs(eval_param_expr(self.height, p)))
        ctr = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        lx, ly, lz = _to_local(x, y, z, ctr, rot, axis=self.axis)
        dr = math.hypot(lx, ly) - r
        dz = abs(lz) - 0.5 * h
        outside = math.hypot(max(dr, 0.0), max(dz, 0.0))
        inside = min(max(dr, dz), 0.0)
        return outside + inside

    def bounds(self, params: Mapping[str, float] | None = None) -> Bounds3:
        p = params or {}
        r = max(1e-9, abs(eval_param_expr(self.radius, p)))
        h = max(1e-9, abs(eval_param_expr(self.height, p)))
        ctr = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        return _rotated_box_bounds(ctr, (r, r, 0.5 * h), rot, axis=self.axis)

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "name": self.name,
            "radius": self.radius,
            "height": self.height,
            "center": list(self.center),
            "axis": self.axis,
            "rotation_deg": list(self.rotation_deg),
        }


class SpherePart(CADNode):
    """Parametric solid sphere."""

    kind = "sphere"

    def __init__(
        self,
        name: str,
        radius: ParamExpr = 0.5,
        center: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
    ) -> None:
        super().__init__(name)
        self.radius = _serialize_expr(radius)
        self.center = (_serialize_expr(center[0]), _serialize_expr(center[1]), _serialize_expr(center[2]))

    def distance(self, x: float, y: float, z: float, params: Mapping[str, float] | None = None) -> float:
        p = params or {}
        r = max(1e-9, abs(eval_param_expr(self.radius, p)))
        cx, cy, cz = _eval_vec3(self.center, p)
        return math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) - r

    def bounds(self, params: Mapping[str, float] | None = None) -> Bounds3:
        p = params or {}
        r = max(1e-9, abs(eval_param_expr(self.radius, p)))
        cx, cy, cz = _eval_vec3(self.center, p)
        return ((cx - r, cy - r, cz - r), (cx + r, cy + r, cz + r))

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "name": self.name,
            "radius": self.radius,
            "center": list(self.center),
        }


class ExtrudeSolid(CADNode):
    """Closed 2D polygon profile extruded symmetrically along axis by depth."""

    kind = "extrude"

    def __init__(
        self,
        name: str,
        profile: Sequence[Sequence[ParamExpr]],
        depth: ParamExpr = 1.0,
        center: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
        axis: str = "z",
        rotation_deg: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
    ) -> None:
        super().__init__(name)
        if len(profile) < 3:
            raise ValueError("ExtrudeSolid profile requires at least 3 points")
        if axis not in ("x", "y", "z"):
            raise ValueError(f"extrude axis must be 'x', 'y', or 'z', got {axis!r}")
        self.profile = [(_serialize_expr(pt[0]), _serialize_expr(pt[1])) for pt in profile]
        self.depth = _serialize_expr(depth)
        self.center = (_serialize_expr(center[0]), _serialize_expr(center[1]), _serialize_expr(center[2]))
        self.axis = axis
        self.rotation_deg = (
            _serialize_expr(rotation_deg[0]),
            _serialize_expr(rotation_deg[1]),
            _serialize_expr(rotation_deg[2]),
        )

    def _eval_profile(self, params: Mapping[str, float]) -> list[Vec2]:
        return [(eval_param_expr(u, params), eval_param_expr(v, params)) for u, v in self.profile]

    def distance(self, x: float, y: float, z: float, params: Mapping[str, float] | None = None) -> float:
        p = params or {}
        poly = self._eval_profile(p)
        half_d = 0.5 * max(1e-9, abs(eval_param_expr(self.depth, p)))
        ctr = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        lx, ly, lz = _to_local(x, y, z, ctr, rot, axis=self.axis)
        d_xy = _polygon_sdf_2d(lx, ly, poly)
        d_z = abs(lz) - half_d
        return min(max(d_xy, d_z), 0.0) + math.hypot(max(d_xy, 0.0), max(d_z, 0.0))

    def bounds(self, params: Mapping[str, float] | None = None) -> Bounds3:
        p = params or {}
        poly = self._eval_profile(p)
        half_d = 0.5 * max(1e-9, abs(eval_param_expr(self.depth, p)))
        ctr = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        xs = [u for u, _ in poly]
        ys = [v for _, v in poly]
        mid_u = 0.5 * (min(xs) + max(xs))
        mid_v = 0.5 * (min(ys) + max(ys))
        hu = 0.5 * (max(xs) - min(xs))
        hv = 0.5 * (max(ys) - min(ys))
        # Shift center conservatively by profile midpoint magnitude for rotated bounds.
        pad_u = hu + abs(mid_u)
        pad_v = hv + abs(mid_v)
        return _rotated_box_bounds(ctr, (pad_u, pad_v, half_d), rot, axis=self.axis)

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "name": self.name,
            "profile": [list(pt) for pt in self.profile],
            "depth": self.depth,
            "center": list(self.center),
            "axis": self.axis,
            "rotation_deg": list(self.rotation_deg),
        }


class RevolveSolid(CADNode):
    """Solid of revolution formed by spinning a closed 2D (radius, axial) profile around axis."""

    kind = "revolve"

    def __init__(
        self,
        name: str,
        profile: Sequence[Sequence[ParamExpr]],
        center: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
        axis: str = "z",
        rotation_deg: Sequence[ParamExpr] = (0.0, 0.0, 0.0),
    ) -> None:
        super().__init__(name)
        if len(profile) < 3:
            raise ValueError("RevolveSolid profile requires at least 3 (r, z) points")
        if axis not in ("x", "y", "z"):
            raise ValueError(f"revolve axis must be 'x', 'y', or 'z', got {axis!r}")
        self.profile = [(_serialize_expr(pt[0]), _serialize_expr(pt[1])) for pt in profile]
        self.center = (_serialize_expr(center[0]), _serialize_expr(center[1]), _serialize_expr(center[2]))
        self.axis = axis
        self.rotation_deg = (
            _serialize_expr(rotation_deg[0]),
            _serialize_expr(rotation_deg[1]),
            _serialize_expr(rotation_deg[2]),
        )

    def _eval_profile(self, params: Mapping[str, float]) -> list[Vec2]:
        return [(eval_param_expr(r, params), eval_param_expr(z, params)) for r, z in self.profile]

    def distance(self, x: float, y: float, z: float, params: Mapping[str, float] | None = None) -> float:
        p = params or {}
        poly = self._eval_profile(p)
        ctr = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        lx, ly, lz = _to_local(x, y, z, ctr, rot, axis=self.axis)
        rad = math.hypot(lx, ly)
        return _polygon_sdf_2d(rad, lz, poly)

    def bounds(self, params: Mapping[str, float] | None = None) -> Bounds3:
        p = params or {}
        poly = self._eval_profile(p)
        ctr = _eval_vec3(self.center, p)
        rot = _eval_vec3(self.rotation_deg, p)
        max_r = max(abs(r) for r, _ in poly)
        zs = [z for _, z in poly]
        hz = 0.5 * (max(zs) - min(zs)) + abs(0.5 * (max(zs) + min(zs)))
        return _rotated_box_bounds(ctr, (max_r, max_r, hz), rot, axis=self.axis)

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "name": self.name,
            "profile": [list(pt) for pt in self.profile],
            "center": list(self.center),
            "axis": self.axis,
            "rotation_deg": list(self.rotation_deg),
        }


class BooleanNode(CADNode):
    """CSG boolean operation combining left and right CADNode children."""

    kind = "boolean"

    def __init__(self, name: str, op: str, left: CADNode, right: CADNode) -> None:
        super().__init__(name)
        if op not in ("union", "subtract", "intersect"):
            raise ValueError(f"unsupported boolean op {op!r}; expected union, subtract, or intersect")
        self.op = op
        self.left = left
        self.right = right

    def label(self) -> str:
        return f"{self.name} ({self.op}: {self.left.name}, {self.right.name})"

    def children_names(self) -> tuple[str, ...]:
        return (self.left.name, self.right.name)

    def distance(self, x: float, y: float, z: float, params: Mapping[str, float] | None = None) -> float:
        da = self.left.distance(x, y, z, params)
        db = self.right.distance(x, y, z, params)
        if self.op == "union":
            return da if da < db else db
        if self.op == "intersect":
            return da if da > db else db
        return da if da > -db else -db

    def bounds(self, params: Mapping[str, float] | None = None) -> Bounds3:
        ba0, ba1 = self.left.bounds(params)
        if self.op == "subtract":
            return (ba0, ba1)
        bb0, bb1 = self.right.bounds(params)
        if self.op == "union":
            return (
                (min(ba0[0], bb0[0]), min(ba0[1], bb0[1]), min(ba0[2], bb0[2])),
                (max(ba1[0], bb1[0]), max(ba1[1], bb1[1]), max(ba1[2], bb1[2])),
            )
        lo = (max(ba0[0], bb0[0]), max(ba0[1], bb0[1]), max(ba0[2], bb0[2]))
        hi = (min(ba1[0], bb1[0]), min(ba1[1], bb1[1]), min(ba1[2], bb1[2]))
        if lo[0] < hi[0] and lo[1] < hi[1] and lo[2] < hi[2]:
            return (lo, hi)
        return (
            (min(ba0[0], bb0[0]), min(ba0[1], bb0[1]), min(ba0[2], bb0[2])),
            (max(ba1[0], bb1[0]), max(ba1[1], bb1[1]), max(ba1[2], bb1[2])),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "name": self.name,
            "op": self.op,
            "left": self.left.name,
            "right": self.right.name,
        }


class _BoundSDF:
    """SDF wrapper binding a CADNode and parameter dictionary to .distance(x, y, z)."""

    def __init__(self, node: CADNode, params: Mapping[str, float]) -> None:
        self.node = node
        self.params = dict(params)

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        return self.node.distance(x, y, z, self.params)

    def contains(self, x: float, y: float, z: float = 0.0) -> bool:
        return self.distance(x, y, z) <= 0.0

    def __call__(self, x: float, y: float, z: float = 0.0) -> float:
        return self.distance(x, y, z)


def _node_from_dict(data: Mapping[str, Any], registry: Mapping[str, CADNode]) -> CADNode:
    kind = data["kind"]
    name = str(data["name"])
    if kind == "box":
        return BoxPart(name, data["size"], data.get("center", (0, 0, 0)), data.get("rotation_deg", (0, 0, 0)))
    if kind == "cylinder":
        return CylinderPart(
            name,
            data["radius"],
            data["height"],
            data.get("center", (0, 0, 0)),
            data.get("axis", "z"),
            data.get("rotation_deg", (0, 0, 0)),
        )
    if kind == "sphere":
        return SpherePart(name, data["radius"], data.get("center", (0, 0, 0)))
    if kind == "extrude":
        return ExtrudeSolid(
            name,
            data["profile"],
            data["depth"],
            data.get("center", (0, 0, 0)),
            data.get("axis", "z"),
            data.get("rotation_deg", (0, 0, 0)),
        )
    if kind == "revolve":
        return RevolveSolid(
            name,
            data["profile"],
            data.get("center", (0, 0, 0)),
            data.get("axis", "z"),
            data.get("rotation_deg", (0, 0, 0)),
        )
    if kind == "boolean":
        return BooleanNode(name, data["op"], registry[data["left"]], registry[data["right"]])
    raise ValueError(f"unknown CAD node kind: {kind!r}")


def _orient_tri_outward(
    p0: Vec3,
    p1: Vec3,
    p2: Vec3,
    grad: Vec3,
) -> bool:
    """Return True if (p0, p1, p2) already has right-hand normal aligned with grad."""
    e1x, e1y, e1z = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    e2x, e2y, e2z = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
    nx = e1y * e2z - e1z * e2y
    ny = e1z * e2x - e1x * e2z
    nz = e1x * e2y - e1y * e2x
    return (nx * grad[0] + ny * grad[1] + nz * grad[2]) >= 0.0


def extract_surface_marching_tetrahedra(
    sdf: Any,
    bounds: Bounds3,
    resolution: tuple[int, int, int] | int = 20,
    *,
    iso: float = 0.0,
) -> tuple[list[Vec3], list[Tri]]:
    """Extract an outward-oriented triangular surface mesh via Kuhn marching tetrahedra."""
    if isinstance(resolution, int):
        nx = ny = nz = max(2, int(resolution))
    else:
        nx, ny, nz = (max(2, int(r)) for r in resolution)
    (x0, y0, z0), (x1, y1, z1) = bounds
    dx = (x1 - x0) / nx
    dy = (y1 - y0) / ny
    dz = (z1 - z0) / nz
    if dx <= 0.0 or dy <= 0.0 or dz <= 0.0:
        return ([], [])

    eval_fn = sdf if callable(sdf) else sdf.distance

    # Pre-sample SDF values on grid nodes.
    def gid(i: int, j: int, k: int) -> int:
        return (k * (ny + 1) + j) * (nx + 1) + i

    n_grid = (nx + 1) * (ny + 1) * (nz + 1)
    coords: list[Vec3] = [(0.0, 0.0, 0.0)] * n_grid
    vals = [0.0] * n_grid
    for k in range(nz + 1):
        z = z0 + k * dz
        for j in range(ny + 1):
            y = y0 + j * dy
            base = (k * (ny + 1) + j) * (nx + 1)
            for i in range(nx + 1):
                x = x0 + i * dx
                idx = base + i
                coords[idx] = (x, y, z)
                vals[idx] = float(eval_fn(x, y, z)) - iso

    edge_vert: dict[tuple[int, int], int] = {}
    vertices: list[Vec3] = []
    triangles: list[Tri] = []

    def interp_edge(a: int, b: int) -> int:
        key = (a, b) if a < b else (b, a)
        hit = edge_vert.get(key)
        if hit is not None:
            return hit
        va = vals[a]
        vb = vals[b]
        denom = vb - va
        t = 0.5 if abs(denom) <= 1e-18 else max(0.0, min(1.0, -va / denom))
        pa, pb = coords[a], coords[b]
        idx = len(vertices)
        vertices.append((pa[0] + t * (pb[0] - pa[0]), pa[1] + t * (pb[1] - pa[1]), pa[2] + t * (pb[2] - pa[2])))
        edge_vert[key] = idx
        return idx

    eps = 0.25 * min(dx, dy, dz)

    def add_oriented_tri(i0: int, i1: int, i2: int) -> None:
        if i0 == i1 or i1 == i2 or i0 == i2:
            return
        p0, p1, p2 = vertices[i0], vertices[i1], vertices[i2]
        cx = (p0[0] + p1[0] + p2[0]) / 3.0
        cy = (p0[1] + p1[1] + p2[1]) / 3.0
        cz = (p0[2] + p1[2] + p2[2]) / 3.0
        gx = float(eval_fn(cx + eps, cy, cz)) - float(eval_fn(cx - eps, cy, cz))
        gy = float(eval_fn(cx, cy + eps, cz)) - float(eval_fn(cx, cy - eps, cz))
        gz = float(eval_fn(cx, cy, cz + eps)) - float(eval_fn(cx, cy, cz - eps))
        if _orient_tri_outward(p0, p1, p2, (gx, gy, gz)):
            triangles.append((i0, i1, i2))
        else:
            triangles.append((i0, i2, i1))

    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                corners = (
                    gid(i, j, k),
                    gid(i + 1, j, k),
                    gid(i, j + 1, k),
                    gid(i + 1, j + 1, k),
                    gid(i, j, k + 1),
                    gid(i + 1, j, k + 1),
                    gid(i, j + 1, k + 1),
                    gid(i + 1, j + 1, k + 1),
                )
                for a, b, c, d in _MT_KUHN_TETS:
                    g = (corners[a], corners[b], corners[c], corners[d])
                    inside = [idx for idx in g if vals[idx] <= 0.0]
                    outside = [idx for idx in g if vals[idx] > 0.0]
                    n_in = len(inside)
                    if n_in == 0 or n_in == 4:
                        continue
                    if n_in == 1:
                        p = inside[0]
                        v0 = interp_edge(p, outside[0])
                        v1 = interp_edge(p, outside[1])
                        v2 = interp_edge(p, outside[2])
                        add_oriented_tri(v0, v1, v2)
                    elif n_in == 3:
                        p = outside[0]
                        v0 = interp_edge(p, inside[0])
                        v1 = interp_edge(p, inside[1])
                        v2 = interp_edge(p, inside[2])
                        add_oriented_tri(v0, v1, v2)
                    else:
                        a0, a1 = inside[0], inside[1]
                        b0, b1 = outside[0], outside[1]
                        v00 = interp_edge(a0, b0)
                        v01 = interp_edge(a0, b1)
                        v10 = interp_edge(a1, b0)
                        v11 = interp_edge(a1, b1)
                        add_oriented_tri(v00, v01, v11)
                        add_oriented_tri(v00, v11, v10)
    return (vertices, triangles)


def surface_volume_estimate(vertices: Sequence[Vec3], triangles: Sequence[Tri]) -> float:
    """Estimate enclosed volume of a closed outward-oriented triangle mesh via divergence theorem."""
    vol6 = 0.0
    for a, b, c in triangles:
        pa, pb, pc = vertices[a], vertices[b], vertices[c]
        cx = pb[1] * pc[2] - pb[2] * pc[1]
        cy = pb[2] * pc[0] - pb[0] * pc[2]
        cz = pb[0] * pc[1] - pb[1] * pc[0]
        vol6 += pa[0] * cx + pa[1] * cy + pa[2] * cz
    return abs(vol6) / 6.0


def _tri_normal(pa: Vec3, pb: Vec3, pc: Vec3) -> Vec3:
    e1x, e1y, e1z = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
    e2x, e2y, e2z = pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2]
    nx = e1y * e2z - e1z * e2y
    ny = e1z * e2x - e1x * e2z
    nz = e1x * e2y - e1y * e2x
    mag = math.sqrt(nx * nx + ny * ny + nz * nz)
    if mag <= 1e-24:
        return (0.0, 0.0, 0.0)
    return (nx / mag, ny / mag, nz / mag)


def write_stl_ascii(
    path: str | Path,
    vertices: Sequence[Vec3],
    triangles: Sequence[Tri],
    *,
    solid_name: str = "cad_solid",
) -> Path:
    """Write a triangle mesh to ASCII STL format."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    safe = solid_name.replace(" ", "_")
    lines = [f"solid {safe}"]
    for a, b, c in triangles:
        pa, pb, pc = vertices[a], vertices[b], vertices[c]
        nx, ny, nz = _tri_normal(pa, pb, pc)
        lines.append(f"  facet normal {nx:.9g} {ny:.9g} {nz:.9g}")
        lines.append("    outer loop")
        lines.append(f"      vertex {pa[0]:.9g} {pa[1]:.9g} {pa[2]:.9g}")
        lines.append(f"      vertex {pb[0]:.9g} {pb[1]:.9g} {pb[2]:.9g}")
        lines.append(f"      vertex {pc[0]:.9g} {pc[1]:.9g} {pc[2]:.9g}")
        lines.append("    endloop")
        lines.append("  endfacet")
    lines.append(f"endsolid {safe}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def write_stl_binary(
    path: str | Path,
    vertices: Sequence[Vec3],
    triangles: Sequence[Tri],
    *,
    header: str = "physics-engine CADDocument",
) -> Path:
    """Write a triangle mesh to standard little-endian binary STL format."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    hdr = header.encode("ascii", errors="replace")[:80].ljust(80, b"\x00")
    buf = bytearray(hdr)
    buf.extend(struct.pack("<I", len(triangles)))
    for a, b, c in triangles:
        pa, pb, pc = vertices[a], vertices[b], vertices[c]
        nx, ny, nz = _tri_normal(pa, pb, pc)
        buf.extend(
            struct.pack(
                "<12fH",
                nx,
                ny,
                nz,
                pa[0],
                pa[1],
                pa[2],
                pb[0],
                pb[1],
                pb[2],
                pc[0],
                pc[1],
                pc[2],
                0,
            )
        )
    target.write_bytes(bytes(buf))
    return target


class CADDocument:
    """Parametric CSG/SDF document holding variables, parts, boolean tree, and exporters."""

    def __init__(
        self,
        name: str = "CAD Model",
        params: Mapping[str, float] | None = None,
    ) -> None:
        self.name = str(name)
        self.params: dict[str, float] = {str(k): float(v) for k, v in (params or {}).items()}
        self.nodes: dict[str, CADNode] = {}
        self.root_name: str | None = None

    def set_param(self, key: str, value: float) -> None:
        self.params[str(key)] = float(value)

    def add_node(self, node: CADNode, *, make_root: bool = True) -> CADNode:
        self.nodes[node.name] = node
        if make_root:
            self.root_name = node.name
        return node

    def add_part(self, part: CADNode, *, make_root: bool = True) -> CADNode:
        return self.add_node(part, make_root=make_root)

    def remove_node(self, name: str) -> None:
        if name in self.nodes:
            del self.nodes[name]
            if self.root_name == name:
                self.root_name = next(reversed(self.nodes), None)

    def _combine(self, op: str, left: CADNode | str, right: CADNode | str, name: str | None) -> BooleanNode:
        left_node = self.nodes[left] if isinstance(left, str) else left
        right_node = self.nodes[right] if isinstance(right, str) else right
        if left_node.name not in self.nodes:
            self.nodes[left_node.name] = left_node
        if right_node.name not in self.nodes:
            self.nodes[right_node.name] = right_node
        node_name = name or f"{op}_{left_node.name}_{right_node.name}"
        bnode = BooleanNode(node_name, op, left_node, right_node)
        self.nodes[node_name] = bnode
        self.root_name = node_name
        return bnode

    def union(self, left: CADNode | str, right: CADNode | str, name: str | None = None) -> BooleanNode:
        """Register and set as root the CSG union of two parts or nodes."""
        return self._combine("union", left, right, name)

    def subtract(self, base: CADNode | str, cut: CADNode | str, name: str | None = None) -> BooleanNode:
        """Register and set as root the CSG subtraction base minus cut."""
        return self._combine("subtract", base, cut, name)

    def intersect(self, left: CADNode | str, right: CADNode | str, name: str | None = None) -> BooleanNode:
        """Register and set as root the CSG intersection of two parts or nodes."""
        return self._combine("intersect", left, right, name)

    def root(self) -> CADNode:
        if self.root_name is None or self.root_name not in self.nodes:
            raise ValueError("CADDocument has no active root geometry")
        return self.nodes[self.root_name]

    def evaluate_sdf(self) -> _BoundSDF:
        """Return an SDF callable bound to the current root node and parameter values."""
        return _BoundSDF(self.root(), self.params)

    def bounds(self, padding_frac: float = 0.08) -> Bounds3:
        """Return padded world-space bounding box of the active root node."""
        lo, hi = self.root().bounds(self.params)
        dx = max(1e-4, hi[0] - lo[0])
        dy = max(1e-4, hi[1] - lo[1])
        dz = max(1e-4, hi[2] - lo[2])
        px = padding_frac * dx
        py = padding_frac * dy
        pz = padding_frac * dz
        return ((lo[0] - px, lo[1] - py, lo[2] - pz), (hi[0] + px, hi[1] + py, hi[2] + pz))

    def extract_surface(
        self,
        resolution: tuple[int, int, int] | int = 20,
        *,
        padding_frac: float = 0.08,
    ) -> tuple[list[Vec3], list[Tri]]:
        """Extract surface triangle mesh of the active root via marching tetrahedra."""
        sdf = self.evaluate_sdf()
        bnds = self.bounds(padding_frac=padding_frac)
        return extract_surface_marching_tetrahedra(sdf, bnds, resolution)

    def to_tet_mesh(
        self,
        subdivisions: tuple[int, int, int] | int = 6,
        *,
        refine_passes: int = 1,
        padding_frac: float = 0.08,
    ) -> Any:
        """Generate an AdaptiveTetMesh3D conforming to the active root SDF."""
        from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D

        return AdaptiveTetMesh3D.from_sdf(
            self.evaluate_sdf(),
            self.bounds(padding_frac=padding_frac),
            subdivisions=subdivisions,
            refine_passes=refine_passes,
        )

    def export_stl(
        self,
        path: str | Path,
        *,
        resolution: tuple[int, int, int] | int = 20,
        binary: bool = True,
    ) -> Path:
        """Export active root surface mesh as binary or ASCII STL."""
        verts, tris = self.extract_surface(resolution=resolution)
        if binary:
            return write_stl_binary(path, verts, tris, header=self.name)
        return write_stl_ascii(path, verts, tris, solid_name=self.name)

    def export_obj(
        self,
        path: str | Path,
        *,
        resolution: tuple[int, int, int] | int = 20,
    ) -> Path:
        """Export active root surface mesh to Wavefront .obj."""
        from simulation.solvers._mesh_io import export_obj_mesh

        verts, tris = self.extract_surface(resolution=resolution)
        return export_obj_mesh(verts, tris, path, title=self.name)

    def emit_scene(
        self,
        path: str | Path | None = None,
        *,
        density_kg_m3: float = 2700.0,
        step_s: float = 0.001,
        stop_s: float = 2.0,
        resolution: int = 16,
    ) -> str:
        """Emit a readable .scene program for the CAD solid and optionally write it to path."""
        verts, tris = self.extract_surface(resolution=resolution)
        est_vol = surface_volume_estimate(verts, tris) if tris else 0.0
        est_mass = max(1e-6, est_vol * float(density_kg_m3))
        lo, hi = self.root().bounds(self.params)
        cx = 0.5 * (lo[0] + hi[0])
        cy = 0.5 * (lo[1] + hi[1])
        cz = 0.5 * (lo[2] + hi[2])
        sx = hi[0] - lo[0]
        sy = hi[1] - lo[1]
        sz = hi[2] - lo[2]

        body_name = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in self.name).strip("_") or "CADBody"
        if body_name[0].isdigit():
            body_name = f"Part_{body_name}"

        lines = [
            f'scene "{self.name}"',
            f'  description "Generated from CADDocument ({self.root().label()}), volume {est_vol:.6g} m^3."',
            "",
            "tier 0",
            "axes 3",
            f"step {step_s:.6g} s",
            "",
        ]
        for k, v in self.params.items():
            lines.append(f"# param {k} = {v:.8g}")
        lines.append(f"# bounds size=({sx:.6g}, {sy:.6g}, {sz:.6g}) m triangles={len(tris)}")
        lines.extend(
            [
                "",
                f"body {body_name}",
                f"  place ({cx:.6g}, {cy:.6g}, {cz:.6g}) m",
                "  velocity (0.0, 0.0, 0.0) m/s",
                f"  mass {est_mass:.6g} kg",
                "",
                f"stop at {stop_s:.6g} s",
                "",
            ]
        )
        source = "\n".join(lines)
        if path is not None:
            target = Path(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, encoding="utf-8")
        return source

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": 1,
            "name": self.name,
            "params": dict(self.params),
            "root": self.root_name,
            "nodes": [node.to_dict() for node in self.nodes.values()],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "CADDocument":
        doc = cls(name=str(data.get("name", "CAD Model")), params=data.get("params", {}))
        registry: dict[str, CADNode] = {}
        for entry in data.get("nodes", []):
            node = _node_from_dict(entry, registry)
            registry[node.name] = node
            doc.nodes[node.name] = node
        root = data.get("root")
        doc.root_name = str(root) if root in doc.nodes else next(reversed(doc.nodes), None)
        return doc

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_json(cls, text: str) -> "CADDocument":
        return cls.from_dict(json.loads(text))

    def save_json(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.to_json(), encoding="utf-8")
        return target

    @classmethod
    def load_json(cls, path: str | Path) -> "CADDocument":
        return cls.from_json(Path(path).read_text(encoding="utf-8"))
