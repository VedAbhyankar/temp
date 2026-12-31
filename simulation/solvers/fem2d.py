"""Pure-Python 2D unstructured Bowyer-Watson Delaunay mesher and P1 Galerkin FEM solver.

Zero third-party numeric dependencies (`numpy`/`scipy` banned); standard library only (`A0.49`).
Supports:
  - `DelaunayMesh2D`: Bowyer-Watson triangulation of arbitrary point sets, rectangles, disks,
    and SDF-carved domains (e.g. square plate with circular hole or airfoil cutout);
  - `FEMSolver2D`: linear P1 triangular Galerkin finite-element assembly (exact element area,
    constant shape-function gradients, global sparse stiffness `K` and lumped mass `M`, Dirichlet
    BC enforcement, pure-Python Jacobi-preconditioned Conjugate Gradient solver) for steady
    Poisson `-div(k grad u) = f` and backward-Euler transient diffusion `du/dt = alpha lap(u) + f`.
"""

from __future__ import annotations

import math
from typing import Callable


def _tri_area2(ax: float, ay: float, bx: float, by: float, cx: float, cy: float) -> float:
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def _circumcircle_contains(
    ax: float, ay: float, bx: float, by: float, cx: float, cy: float, px: float, py: float
) -> bool:
    """Return True if point P lies strictly inside circumcircle of CCW triangle (A, B, C)."""
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-18:
        return False
    a2 = ax * ax + ay * ay
    b2 = bx * bx + by * by
    c2 = cx * cx + cy * cy
    ux = (a2 * (by - cy) + b2 * (cy - ay) + c2 * (ay - by)) / d
    uy = (a2 * (cx - bx) + b2 * (ax - cx) + c2 * (bx - ax)) / d
    r2 = (ax - ux) * (ax - ux) + (ay - uy) * (ay - uy)
    dp2 = (px - ux) * (px - ux) + (py - uy) * (py - uy)
    return dp2 < r2 - 1e-12 * max(1.0, r2)


def _circumcircle_params(
    ax: float, ay: float, bx: float, by: float, cx: float, cy: float
) -> tuple[float, float, float, float] | None:
    """Return `(ux, uy, r2_eff, max_x)` for triangle `(A, B, C)`, or None if degenerate."""
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-18:
        return None
    a2 = ax * ax + ay * ay
    b2 = bx * bx + by * by
    c2 = cx * cx + cy * cy
    ux = (a2 * (by - cy) + b2 * (cy - ay) + c2 * (ay - by)) / d
    uy = (a2 * (cx - bx) + b2 * (ax - cx) + c2 * (bx - ax)) / d
    dx = ax - ux
    dy = ay - uy
    r2 = dx * dx + dy * dy
    r2_eff = r2 - 1e-12 * (1.0 if r2 < 1.0 else r2)
    return (ux, uy, r2_eff, ux + math.sqrt(r2))


class DelaunayMesh2D:
    """2D unstructured triangular mesh built via Bowyer-Watson Delaunay triangulation."""

    def __init__(
        self,
        nodes: list[tuple[float, float]],
        triangles: list[tuple[int, int, int]],
        boundary_nodes: set[int] | None = None,
    ) -> None:
        self.nodes: list[tuple[float, float]] = [(float(x), float(y)) for x, y in nodes]
        self.triangles: list[tuple[int, int, int]] = []
        for i, j, k in triangles:
            ax, ay = self.nodes[i]
            bx, by = self.nodes[j]
            cx, cy = self.nodes[k]
            a2 = _tri_area2(ax, ay, bx, by, cx, cy)
            if a2 > 1e-16:
                self.triangles.append((i, j, k))
            elif a2 < -1e-16:
                self.triangles.append((i, k, j))
        if boundary_nodes is not None:
            self.boundary_nodes: set[int] = set(boundary_nodes)
        else:
            edge_counts: dict[tuple[int, int], int] = {}
            for i, j, k in self.triangles:
                for u, v in ((i, j), (j, k), (k, i)):
                    e = (u, v) if u < v else (v, u)
                    edge_counts[e] = edge_counts.get(e, 0) + 1
            bset: set[int] = set()
            for (u, v), cnt in edge_counts.items():
                if cnt == 1:
                    bset.add(u)
                    bset.add(v)
            self.boundary_nodes = bset

    @classmethod
    def triangulate(
        cls,
        points: list[tuple[float, float]],
        *,
        filter_fn: Callable[[float, float], bool] | None = None,
    ) -> "DelaunayMesh2D":
        """Triangulate 2D points using sweep-line Bowyer-Watson with cached circumcircles."""
        if len(points) < 3:
            raise ValueError("DelaunayMesh2D.triangulate requires at least 3 points")
        pts = [(float(x), float(y)) for x, y in points]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span = max(max_x - min_x, max_y - min_y, 1.0)
        cx = 0.5 * (min_x + max_x)
        cy = 0.5 * (min_y + max_y)
        n_orig = len(pts)
        # Supertriangle enclosing all points generously
        xs.extend([cx - 20.0 * span, cx + 20.0 * span, cx])
        ys.extend([cy - 10.0 * span, cy - 10.0 * span, cy + 25.0 * span])

        # Sort point indices by x-coordinate so completed triangles retire permanently
        order = sorted(range(n_orig), key=lambda i: (xs[i], ys[i]))
        super_tri = (n_orig, n_orig + 1, n_orig + 2)
        super_cc = _circumcircle_params(
            xs[n_orig], ys[n_orig], xs[n_orig + 1], ys[n_orig + 1], xs[n_orig + 2], ys[n_orig + 2]
        )
        active_tris: list[tuple[int, int, int]] = [super_tri]
        active_cc: list[tuple[float, float, float, float] | None] = [super_cc]
        completed_tris: list[tuple[int, int, int]] = []

        for p_idx in order:
            px = xs[p_idx]
            py = ys[p_idx]
            x_tol = 1e-12 * (1.0 if abs(px) < 1.0 else abs(px))
            next_tris: list[tuple[int, int, int]] = []
            next_cc: list[tuple[float, float, float, float] | None] = []
            edge_cnt: dict[tuple[int, int], int] = {}

            for t_idx in range(len(active_tris)):
                tri = active_tris[t_idx]
                cc = active_cc[t_idx]
                if cc is None:
                    continue
                ux, uy, r2_eff, cc_max_x = cc
                if cc_max_x < px - x_tol:
                    if tri[0] < n_orig and tri[1] < n_orig and tri[2] < n_orig:
                        completed_tris.append(tri)
                    continue
                dx = px - ux
                dy = py - uy
                if dx * dx + dy * dy < r2_eff:
                    a, b, c = tri
                    e0 = (a, b) if a < b else (b, a)
                    e1 = (b, c) if b < c else (c, b)
                    e2 = (c, a) if c < a else (a, c)
                    edge_cnt[e0] = edge_cnt.get(e0, 0) + 1
                    edge_cnt[e1] = edge_cnt.get(e1, 0) + 1
                    edge_cnt[e2] = edge_cnt.get(e2, 0) + 1
                else:
                    next_tris.append(tri)
                    next_cc.append(cc)

            for (u, v), cnt in edge_cnt.items():
                if cnt == 1:
                    ux_p, uy_p = xs[u], ys[u]
                    vx_p, vy_p = xs[v], ys[v]
                    a2 = (vx_p - ux_p) * (py - uy_p) - (vy_p - uy_p) * (px - ux_p)
                    if a2 > 1e-18:
                        new_tri = (u, v, p_idx)
                        new_cc = _circumcircle_params(ux_p, uy_p, vx_p, vy_p, px, py)
                    elif a2 < -1e-18:
                        new_tri = (v, u, p_idx)
                        new_cc = _circumcircle_params(vx_p, vy_p, ux_p, uy_p, px, py)
                    else:
                        continue
                    next_tris.append(new_tri)
                    next_cc.append(new_cc)

            active_tris = next_tris
            active_cc = next_cc

        all_tris = completed_tris
        for a, b, c in active_tris:
            if a < n_orig and b < n_orig and c < n_orig:
                all_tris.append((a, b, c))

        if filter_fn is None:
            return cls(pts, all_tris)
        final_tris: list[tuple[int, int, int]] = []
        for a, b, c in all_tris:
            mx = (xs[a] + xs[b] + xs[c]) / 3.0
            my = (ys[a] + ys[b] + ys[c]) / 3.0
            if filter_fn(mx, my):
                final_tris.append((a, b, c))
        return cls(pts, final_tris)

    @classmethod
    def rectangle(
        cls,
        nx: int,
        ny: int,
        *,
        x0: float = 0.0,
        y0: float = 0.0,
        lx: float = 1.0,
        ly: float = 1.0,
        hole_sdf: Callable[[float, float], float] | None = None,
    ) -> "DelaunayMesh2D":
        """Build a Delaunay mesh over `[x0, x0+lx] x [y0, y0+ly]`, optionally carving an SDF hole."""
        if nx < 2 or ny < 2:
            raise ValueError("rectangle mesh requires nx, ny >= 2")
        dx = float(lx) / nx
        dy = float(ly) / ny
        if hole_sdf is None:
            # Structured regular Delaunay triangulation fast path (exact cocircular quad split)
            stride = nx + 1
            nodes: list[tuple[float, float]] = [
                (x0 + i * dx, y0 + j * dy) for j in range(ny + 1) for i in range(stride)
            ]
            triangles: list[tuple[int, int, int]] = []
            for j in range(ny):
                row = j * stride
                nxt = row + stride
                for i in range(nx):
                    v00 = row + i
                    v10 = v00 + 1
                    v01 = nxt + i
                    v11 = v01 + 1
                    triangles.append((v00, v10, v11))
                    triangles.append((v00, v11, v01))
            boundary: set[int] = set()
            for i in range(stride):
                boundary.add(i)
                boundary.add(ny * stride + i)
            for j in range(ny + 1):
                boundary.add(j * stride)
                boundary.add(j * stride + nx)
            return cls(nodes, triangles, boundary_nodes=boundary)
        pts: list[tuple[float, float]] = []
        for j in range(ny + 1):
            y = y0 + j * dy
            for i in range(nx + 1):
                x = x0 + i * dx
                if hole_sdf(x, y) < 0.0:
                    continue
                # Tiny deterministic interior jitter breaks cocircular degeneracy cleanly
                if 0 < i < nx and 0 < j < ny:
                    eps = 0.04
                    jx = eps * dx * math.sin(1.7 * i + 2.3 * j)
                    jy = eps * dy * math.cos(2.1 * i - 1.3 * j)
                    if hole_sdf(x + jx, y + jy) >= 0.0:
                        pts.append((x + jx, y + jy))
                        continue
                pts.append((x, y))
        return cls.triangulate(pts, filter_fn=lambda mx, my: hole_sdf(mx, my) >= 0.0)

    @classmethod
    def disk(cls, n_rings: int = 4, n_theta: int = 16, *, radius: float = 1.0) -> "DelaunayMesh2D":
        """Build an unstructured Delaunay mesh on a circular disk of radius `radius`."""
        pts: list[tuple[float, float]] = [(0.0, 0.0)]
        for r_idx in range(1, max(2, n_rings) + 1):
            r = float(radius) * (r_idx / max(2, n_rings))
            cnt = max(6, int(round(n_theta * (r_idx / max(2, n_rings)))))
            phase = 0.5 * (2.0 * math.pi / cnt) if (r_idx % 2 == 1) else 0.0
            for k in range(cnt):
                ang = phase + 2.0 * math.pi * k / cnt
                pts.append((r * math.cos(ang), r * math.sin(ang)))
        return cls.triangulate(pts)

    def quality_stats(self) -> dict[str, float | int]:
        """Return vertex/triangle/boundary counts, min/max area, and Euler characteristic V - E + F."""
        edges: set[tuple[int, int]] = set()
        areas: list[float] = []
        for a, b, c in self.triangles:
            ax, ay = self.nodes[a]
            bx, by = self.nodes[b]
            cx, cy = self.nodes[c]
            areas.append(0.5 * abs(_tri_area2(ax, ay, bx, by, cx, cy)))
            for u, v in ((a, b), (b, c), (c, a)):
                edges.add((u, v) if u < v else (v, u))
        v_cnt = len(self.nodes)
        e_cnt = len(edges)
        f_cnt = len(self.triangles)
        return {
            "vertices": v_cnt,
            "edges": e_cnt,
            "triangles": f_cnt,
            "boundary_nodes": len(self.boundary_nodes),
            "euler_characteristic": v_cnt - e_cnt + f_cnt,
            "total_area": sum(areas),
            "min_area": min(areas) if areas else 0.0,
            "max_area": max(areas) if areas else 0.0,
        }


class FEMSolver2D:
    """Linear P1 triangular Galerkin finite-element solver on a `DelaunayMesh2D`."""

    def __init__(self, mesh: DelaunayMesh2D, *, diffusivity: float = 1.0) -> None:
        self.mesh = mesh
        self.diffusivity = float(diffusivity)
        self.n = len(mesh.nodes)
        self._k_rows: list[dict[int, float]] = [{} for _ in range(self.n)]
        self._m_lumped: list[float] = [0.0] * self.n
        self._assemble()

    def _assemble(self) -> None:
        nodes = self.mesh.nodes
        kappa = self.diffusivity
        for i, j, k in self.mesh.triangles:
            xi, yi = nodes[i]
            xj, yj = nodes[j]
            xk, yk = nodes[k]
            area2 = _tri_area2(xi, yi, xj, yj, xk, yk)
            if area2 <= 1e-18:
                continue
            area = 0.5 * area2
            b = (yj - yk, yk - yi, yi - yj)
            c = (xk - xj, xi - xk, xj - xi)
            idx = (i, j, k)
            scale = kappa / (4.0 * area)
            for a in range(3):
                ra = idx[a]
                self._m_lumped[ra] += area / 3.0
                row = self._k_rows[ra]
                for b_loc in range(3):
                    cb = idx[b_loc]
                    val = scale * (b[a] * b[b_loc] + c[a] * c[b_loc])
                    row[cb] = row.get(cb, 0.0) + val

    def _cg_solve(
        self,
        mat_rows: list[dict[int, float]],
        rhs: list[float],
        fixed: dict[int, float],
        *,
        tol: float = 1e-12,
        max_iter: int | None = None,
    ) -> list[float]:
        n = self.n
        x = [0.0] * n
        for idx, val in fixed.items():
            x[idx] = float(val)
        free = [i for i in range(n) if i not in fixed]
        if not free:
            return x
        inv_d = [1.0 / mat_rows[i][i] if mat_rows[i].get(i, 0.0) > 1e-18 else 0.0 for i in range(n)]

        def _matvec(vec: list[float]) -> list[float]:
            out = [0.0] * n
            for i in free:
                s = 0.0
                for j, val in mat_rows[i].items():
                    s += val * vec[j]
                out[i] = s
            return out

        ax0 = _matvec(x)
        r = [0.0] * n
        for i in free:
            r[i] = rhs[i] - ax0[i]
        b_norm = math.sqrt(sum(r[i] * r[i] for i in free))
        if b_norm < 1e-15:
            return x
        z = [0.0] * n
        p = [0.0] * n
        for i in free:
            z[i] = inv_d[i] * r[i]
            p[i] = z[i]
        rz = sum(r[i] * z[i] for i in free)
        iters = max_iter if max_iter is not None else max(400, 4 * n)
        for _ in range(iters):
            ap = _matvec(p)
            pap = sum(p[i] * ap[i] for i in free)
            if pap <= 1e-30:
                break
            alpha = rz / pap
            for i in free:
                x[i] += alpha * p[i]
                r[i] -= alpha * ap[i]
            if math.sqrt(sum(r[i] * r[i] for i in free)) <= tol * b_norm:
                break
            for i in free:
                z[i] = inv_d[i] * r[i]
            rz_new = sum(r[i] * z[i] for i in free)
            if rz <= 1e-30:
                break
            beta = rz_new / rz
            for i in free:
                p[i] = z[i] + beta * p[i]
            rz = rz_new
        return x

    def solve_poisson(
        self,
        rhs_fn: Callable[[float, float], float],
        dirichlet_fn: Callable[[float, float], float] | float = 0.0,
    ) -> list[float]:
        """Solve `-div(k grad u) = f` with Dirichlet BCs on `mesh.boundary_nodes`."""
        nodes = self.mesh.nodes
        rhs = [0.0] * self.n
        for i, j, k in self.mesh.triangles:
            xi, yi = nodes[i]
            xj, yj = nodes[j]
            xk, yk = nodes[k]
            area = 0.5 * abs(_tri_area2(xi, yi, xj, yj, xk, yk))
            if area <= 1e-18:
                continue
            fc = float(rhs_fn((xi + xj + xk) / 3.0, (yi + yj + yk) / 3.0))
            contrib = fc * area / 3.0
            rhs[i] += contrib
            rhs[j] += contrib
            rhs[k] += contrib
        fixed: dict[int, float] = {}
        for bi in self.mesh.boundary_nodes:
            fixed[bi] = float(dirichlet_fn(nodes[bi][0], nodes[bi][1])) if callable(dirichlet_fn) else float(dirichlet_fn)
        return self._cg_solve(self._k_rows, rhs, fixed)

    def solve_heat(
        self,
        u0_fn: Callable[[float, float], float],
        *,
        dt: float,
        steps: int,
        dirichlet_fn: Callable[[float, float], float] | float = 0.0,
    ) -> list[float]:
        """Integrate transient heat equation `du/dt = k lap(u)` using backward Euler."""
        nodes = self.mesh.nodes
        u = [float(u0_fn(x, y)) for x, y in nodes]
        fixed: dict[int, float] = {}
        for bi in self.mesh.boundary_nodes:
            val = float(dirichlet_fn(nodes[bi][0], nodes[bi][1])) if callable(dirichlet_fn) else float(dirichlet_fn)
            fixed[bi] = val
            u[bi] = val
        # Assemble implicit matrix A = M + dt * K
        a_rows: list[dict[int, float]] = []
        for i in range(self.n):
            row = {j: dt * val for j, val in self._k_rows[i].items()}
            row[i] = row.get(i, 0.0) + self._m_lumped[i]
            a_rows.append(row)
        for _ in range(max(0, int(steps))):
            rhs = [self._m_lumped[i] * u[i] for i in range(self.n)]
            u = self._cg_solve(a_rows, rhs, fixed)
        return u

    def l2_error(self, u: list[float], exact_fn: Callable[[float, float], float]) -> float:
        """Compute relative L2 error `||u - u_exact||_L2 / ||u_exact||_L2` over all elements."""
        nodes = self.mesh.nodes
        num = 0.0
        den = 0.0
        for i, j, k in self.mesh.triangles:
            xi, yi = nodes[i]
            xj, yj = nodes[j]
            xk, yk = nodes[k]
            area = 0.5 * abs(_tri_area2(xi, yi, xj, yj, xk, yk))
            if area <= 1e-18:
                continue
            for idx in (i, j, k):
                ex = float(exact_fn(nodes[idx][0], nodes[idx][1]))
                diff = u[idx] - ex
                num += (area / 3.0) * diff * diff
                den += (area / 3.0) * ex * ex
        return math.sqrt(num / max(1e-30, den))
