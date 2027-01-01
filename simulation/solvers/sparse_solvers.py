"""Pure-Python sparse CSR linear algebra, RCM ordering, Ruge-Stuben AMG, and direct solvers.

Provides general sparse linear algebra kernels built strictly on the Python standard library
(`A0.49`, single-threaded, zero third-party numeric packages):
  - `SparseCSR`: compressed sparse row matrix with matvec, transpose, diagonal, sparse
    matrix-matrix multiply, Galerkin triple product `P^T A P`, bandwidth diagnostics, and
    2D/3D Poisson and 2D P1 FEM stiffness builders.
  - `rcm_ordering`: Reverse Cuthill-McKee graph bandwidth reduction ordering using a
    George-Liu pseudo-peripheral starting vertex.
  - `RugeStubenAMG`: classical Ruge-Stuben Algebraic Multigrid hierarchy with strength-of-
    connection graph, two-pass C/F splitting, interpolation prolongation `P`, Galerkin coarse
    operators `A_c = P^T A P`, symmetric Gauss-Seidel smoothing, V-cycle, and `amg_pcg_solve`.
  - Direct sparse solvers: `sparse_cholesky_solve` (RCM + skyline profile `L L^T` for SPD
    systems) and `sparse_lu_solve` (RCM + banded LU with partial pivoting for general sparse
    systems).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import heapq
import math
from typing import Callable

TIER = (10, "")


class SparseSolverError(ValueError):
    """Raised when a sparse solver receives invalid inputs or a singular matrix."""


@dataclass(frozen=True)
class SparseSolveResult:
    """Solution vector and diagnostic metrics from a sparse linear solver."""

    x: list[float]
    iterations: int
    relative_residual: float
    solver: str
    residual_history: tuple[float, ...] = ()
    bandwidth_before: int = 0
    bandwidth_after: int = 0
    levels: int = 0


def _vec_dot(a: list[float], b: list[float]) -> float:
    return math.fsum(x * y for x, y in zip(a, b))


def _vec_norm2(a: list[float]) -> float:
    return math.sqrt(math.fsum(x * x for x in a))


class SparseCSR:
    """Compressed Sparse Row (CSR) matrix storing sorted column indices per row."""

    def __init__(
        self,
        nrows: int,
        ncols: int,
        indptr: list[int],
        indices: list[int],
        data: list[float],
    ) -> None:
        if nrows < 0 or ncols < 0:
            raise SparseSolverError("matrix dimensions must be non-negative")
        if len(indptr) != nrows + 1:
            raise SparseSolverError("indptr length must equal nrows + 1")
        if len(indices) != len(data):
            raise SparseSolverError("indices and data lengths must match")
        self.nrows = int(nrows)
        self.ncols = int(ncols)
        self.indptr = indptr
        self.indices = indices
        self.data = data

    @property
    def nnz(self) -> int:
        return len(self.data)

    @property
    def shape(self) -> tuple[int, int]:
        return (self.nrows, self.ncols)

    def update_values_from_coo(
        self,
        rows: list[int],
        cols: list[int],
        vals: list[float],
    ) -> None:
        """Overwrite nonzero entries in-place when reusing an identical CSR sparsity pattern."""
        for i in range(len(self.data)):
            self.data[i] = 0.0
        indptr = self.indptr
        indices = self.indices
        data = self.data
        for r, c, v in zip(rows, cols, vals):
            lo, hi = indptr[r], indptr[r + 1]
            # Binary search sorted row slice for O(log nnz_row) update.
            while lo < hi:
                mid = (lo + hi) >> 1
                col_m = indices[mid]
                if col_m == c:
                    data[mid] += float(v)
                    break
                if col_m < c:
                    lo = mid + 1
                else:
                    hi = mid
            else:
                raise SparseSolverError(f"entry ({r}, {c}) missing from fixed CSR sparsity pattern")

    @classmethod
    def from_coo(
        cls,
        nrows: int,
        ncols: int,
        rows: list[int],
        cols: list[int],
        vals: list[float],
        *,
        drop_zeros: bool = True,
    ) -> SparseCSR:
        """Assemble a sorted CSR matrix from coordinate triplets, summing duplicates."""
        if not (len(rows) == len(cols) == len(vals)):
            raise SparseSolverError("COO arrays rows, cols, and vals must share length")
        row_maps: list[dict[int, float]] = [{} for _ in range(nrows)]
        for r, c, v in zip(rows, cols, vals):
            if r < 0 or r >= nrows or c < 0 or c >= ncols:
                raise SparseSolverError(f"index ({r}, {c}) out of bounds for ({nrows}, {ncols})")
            fv = float(v)
            if drop_zeros and fv == 0.0:
                continue
            rm = row_maps[r]
            rm[c] = rm.get(c, 0.0) + fv

        indptr = [0] * (nrows + 1)
        indices: list[int] = []
        data: list[float] = []
        for r, rm in enumerate(row_maps):
            for c in sorted(rm):
                val = rm[c]
                if drop_zeros and val == 0.0:
                    continue
                indices.append(c)
                data.append(val)
            indptr[r + 1] = len(indices)
        return cls(nrows, ncols, indptr, indices, data)

    def matvec(self, x: list[float]) -> list[float]:
        """Compute `y = A x`."""
        if len(x) != self.ncols:
            raise SparseSolverError(f"vector length {len(x)} differs from ncols {self.ncols}")
        indptr = self.indptr
        indices = self.indices
        data = self.data
        y = [0.0] * self.nrows
        for i in range(self.nrows):
            start = indptr[i]
            end = indptr[i + 1]
            acc = 0.0
            for k in range(start, end):
                acc += data[k] * x[indices[k]]
            y[i] = acc
        return y

    def residual(self, x: list[float], b: list[float]) -> list[float]:
        """Compute `r = b - A x`."""
        ax = self.matvec(x)
        return [bi - axi for bi, axi in zip(b, ax)]

    def relative_residual(self, x: list[float], b: list[float]) -> float:
        """Compute `||b - A x||_2 / max(||b||_2, 1e-30)`."""
        r = self.residual(x, b)
        bnorm = _vec_norm2(b)
        return _vec_norm2(r) / max(bnorm, 1e-30)

    def diagonal(self) -> list[float]:
        """Return the main diagonal entries of length `min(nrows, ncols)`."""
        n = min(self.nrows, self.ncols)
        diag = [0.0] * n
        indptr = self.indptr
        indices = self.indices
        data = self.data
        for i in range(n):
            for k in range(indptr[i], indptr[i + 1]):
                if indices[k] == i:
                    diag[i] = data[k]
                    break
        return diag

    def transpose(self) -> SparseCSR:
        """Compute the exact CSR transpose `A^T` with sorted column indices."""
        nrows, ncols = self.nrows, self.ncols
        counts = [0] * (ncols + 1)
        for c in self.indices:
            counts[c + 1] += 1
        for c in range(ncols):
            counts[c + 1] += counts[c]
        indptr_t = counts[:]
        next_pos = counts[:-1]
        indices_t = [0] * self.nnz
        data_t = [0.0] * self.nnz
        indptr = self.indptr
        indices = self.indices
        data = self.data
        for i in range(nrows):
            for k in range(indptr[i], indptr[i + 1]):
                j = indices[k]
                pos = next_pos[j]
                indices_t[pos] = i
                data_t[pos] = data[k]
                next_pos[j] = pos + 1
        return SparseCSR(ncols, nrows, indptr_t, indices_t, data_t)

    def matmul(self, other: SparseCSR, *, drop_tol: float = 0.0) -> SparseCSR:
        """Compute exact CSR sparse matrix product `self @ other` via row accumulation."""
        if self.ncols != other.nrows:
            raise SparseSolverError(
                f"cannot multiply ({self.nrows}, {self.ncols}) by ({other.nrows}, {other.ncols})"
            )
        m = self.nrows
        n = other.ncols
        a_indptr, a_indices, a_data = self.indptr, self.indices, self.data
        b_indptr, b_indices, b_data = other.indptr, other.indices, other.data

        indptr = [0] * (m + 1)
        indices: list[int] = []
        data: list[float] = []
        marker = [-1] * n
        row_vals = [0.0] * n
        row_cols: list[int] = []

        for i in range(m):
            row_cols.clear()
            for ka in range(a_indptr[i], a_indptr[i + 1]):
                j = a_indices[ka]
                aij = a_data[ka]
                for kb in range(b_indptr[j], b_indptr[j + 1]):
                    col = b_indices[kb]
                    prod = aij * b_data[kb]
                    if marker[col] != i:
                        marker[col] = i
                        row_vals[col] = prod
                        row_cols.append(col)
                    else:
                        row_vals[col] += prod
            row_cols.sort()
            for col in row_cols:
                v = row_vals[col]
                if drop_tol == 0.0:
                    if v != 0.0:
                        indices.append(col)
                        data.append(v)
                elif abs(v) > drop_tol:
                    indices.append(col)
                    data.append(v)
            indptr[i + 1] = len(indices)

        return SparseCSR(m, n, indptr, indices, data)

    def galerkin_triple(self, P: SparseCSR, *, drop_tol: float = 0.0) -> SparseCSR:
        """Compute the Galerkin coarse matrix `A_c = P^T A P`."""
        if P.nrows != self.ncols or self.nrows != self.ncols:
            raise SparseSolverError("galerkin_triple requires square A and P.nrows == A.ncols")
        ap = self.matmul(P, drop_tol=drop_tol)
        return P.transpose().matmul(ap, drop_tol=drop_tol)

    def to_dense(self) -> list[list[float]]:
        """Convert to a dense row-major Python list of lists."""
        mat = [[0.0] * self.ncols for _ in range(self.nrows)]
        for i in range(self.nrows):
            for k in range(self.indptr[i], self.indptr[i + 1]):
                mat[i][self.indices[k]] = self.data[k]
        return mat

    def bandwidth(self) -> tuple[int, int, int]:
        """Return `(lower, upper, half_bandwidth)` for non-zero entries."""
        lower = 0
        upper = 0
        for i in range(self.nrows):
            for k in range(self.indptr[i], self.indptr[i + 1]):
                if self.data[k] == 0.0:
                    continue
                j = self.indices[k]
                if i > j and i - j > lower:
                    lower = i - j
                elif j > i and j - i > upper:
                    upper = j - i
        return (lower, upper, max(lower, upper))

    def profile(self) -> int:
        """Return the lower skyline profile `sum_i (i - min_{j: A_ij != 0} j)`."""
        total = 0
        for i in range(self.nrows):
            first = i
            for k in range(self.indptr[i], self.indptr[i + 1]):
                if self.data[k] != 0.0 and self.indices[k] < first:
                    first = self.indices[k]
                    break
            total += i - first
        return total

    def permute(self, perm: list[int]) -> SparseCSR:
        """Return symmetrically permuted matrix `B[i, j] = A[perm[i], perm[j]]`."""
        n = self.nrows
        if self.nrows != self.ncols or len(perm) != n:
            raise SparseSolverError("permute requires a square matrix and permutation of length n")
        inv = [0] * n
        for new_i, old_i in enumerate(perm):
            inv[old_i] = new_i

        indptr = [0] * (n + 1)
        indices: list[int] = []
        data: list[float] = []
        for new_i in range(n):
            old_i = perm[new_i]
            pairs = [
                (inv[self.indices[k]], self.data[k])
                for k in range(self.indptr[old_i], self.indptr[old_i + 1])
            ]
            pairs.sort(key=lambda item: item[0])
            for new_j, v in pairs:
                indices.append(new_j)
                data.append(v)
            indptr[new_i + 1] = len(indices)
        return SparseCSR(n, n, indptr, indices, data)

    def is_symmetric(self, tol: float = 1e-12) -> bool:
        """Return True if `|A_ij - A_ji| <= tol * max(1, |A_ij|, |A_ji|)` for all entries."""
        if self.nrows != self.ncols:
            return False
        at = self.transpose()
        for i in range(self.nrows):
            s1, e1 = self.indptr[i], self.indptr[i + 1]
            s2, e2 = at.indptr[i], at.indptr[i + 1]
            if (e1 - s1) != (e2 - s2):
                return False
            for k1, k2 in zip(range(s1, e1), range(s2, e2)):
                if self.indices[k1] != at.indices[k2]:
                    return False
                a, b = self.data[k1], at.data[k2]
                if abs(a - b) > tol * max(1.0, abs(a), abs(b)):
                    return False
        return True

    @classmethod
    def gallery_poisson_2d(
        cls,
        nx: int,
        ny: int | None = None,
        *,
        lx: float = 1.0,
        ly: float = 1.0,
        variable_coeff: Callable[[float, float], float] | None = None,
    ) -> SparseCSR:
        """Build SPD 5-point finite-difference `-div(k grad u)` on interior `(nx, ny)` grid."""
        ny_val = nx if ny is None else int(ny)
        nx_val = int(nx)
        if nx_val < 1 or ny_val < 1:
            raise SparseSolverError("Poisson grid dimensions must be >= 1")
        hx = float(lx) / (nx_val + 1)
        hy = float(ly) / (ny_val + 1)
        inv_hx2 = 1.0 / (hx * hx)
        inv_hy2 = 1.0 / (hy * hy)

        def k_at(x: float, y: float) -> float:
            if variable_coeff is None:
                return 1.0
            return float(variable_coeff(x, y))

        n = nx_val * ny_val
        indptr = [0] * (n + 1)
        indices: list[int] = []
        data: list[float] = []
        for j in range(ny_val):
            y = (j + 1) * hy
            for i in range(nx_val):
                x = (i + 1) * hx
                row = j * nx_val + i
                kw = k_at(x - 0.5 * hx, y) * inv_hx2
                ke = k_at(x + 0.5 * hx, y) * inv_hx2
                ks = k_at(x, y - 0.5 * hy) * inv_hy2
                kn = k_at(x, y + 0.5 * hy) * inv_hy2
                diag = kw + ke + ks + kn
                if j > 0:
                    indices.append(row - nx_val)
                    data.append(-ks)
                if i > 0:
                    indices.append(row - 1)
                    data.append(-kw)
                indices.append(row)
                data.append(diag)
                if i + 1 < nx_val:
                    indices.append(row + 1)
                    data.append(-ke)
                if j + 1 < ny_val:
                    indices.append(row + nx_val)
                    data.append(-kn)
                indptr[row + 1] = len(indices)
        return cls(n, n, indptr, indices, data)

    @classmethod
    def gallery_poisson_3d(
        cls,
        nx: int,
        ny: int | None = None,
        nz: int | None = None,
        *,
        lx: float = 1.0,
        ly: float = 1.0,
        lz: float = 1.0,
    ) -> SparseCSR:
        """Build SPD 7-point finite-difference `-lap(u)` on interior `(nx, ny, nz)` grid."""
        nx_val = int(nx)
        ny_val = nx_val if ny is None else int(ny)
        nz_val = nx_val if nz is None else int(nz)
        if nx_val < 1 or ny_val < 1 or nz_val < 1:
            raise SparseSolverError("3D Poisson grid dimensions must be >= 1")
        hx = float(lx) / (nx_val + 1)
        hy = float(ly) / (ny_val + 1)
        hz = float(lz) / (nz_val + 1)
        cx = 1.0 / (hx * hx)
        cy = 1.0 / (hy * hy)
        cz = 1.0 / (hz * hz)
        diag = 2.0 * (cx + cy + cz)
        plane = nx_val * ny_val
        n = plane * nz_val

        indptr = [0] * (n + 1)
        indices: list[int] = []
        data: list[float] = []
        for k in range(nz_val):
            for j in range(ny_val):
                for i in range(nx_val):
                    row = k * plane + j * nx_val + i
                    if k > 0:
                        indices.append(row - plane)
                        data.append(-cz)
                    if j > 0:
                        indices.append(row - nx_val)
                        data.append(-cy)
                    if i > 0:
                        indices.append(row - 1)
                        data.append(-cx)
                    indices.append(row)
                    data.append(diag)
                    if i + 1 < nx_val:
                        indices.append(row + 1)
                        data.append(-cx)
                    if j + 1 < ny_val:
                        indices.append(row + nx_val)
                        data.append(-cy)
                    if k + 1 < nz_val:
                        indices.append(row + plane)
                        data.append(-cz)
                    indptr[row + 1] = len(indices)
        return cls(n, n, indptr, indices, data)

    @classmethod
    def gallery_fem_2d_stiffness(
        cls,
        nx: int,
        ny: int | None = None,
        *,
        lx: float = 1.0,
        ly: float = 1.0,
    ) -> SparseCSR:
        """Assemble P1 triangular FEM stiffness matrix on interior `(nx, ny)` grid."""
        nx_val = int(nx)
        ny_val = nx_val if ny is None else int(ny)
        if nx_val < 1 or ny_val < 1:
            raise SparseSolverError("FEM grid dimensions must be >= 1")
        hx = float(lx) / (nx_val + 1)
        hy = float(ly) / (ny_val + 1)
        mx = nx_val + 2
        my = ny_val + 2

        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []

        def interior_id(gx: int, gy: int) -> int:
            if 1 <= gx <= nx_val and 1 <= gy <= ny_val:
                return (gy - 1) * nx_val + (gx - 1)
            return -1

        def add_triangle(pts: list[tuple[int, int]]) -> None:
            coords = [(gx * hx, gy * hy) for gx, gy in pts]
            (x0, y0), (x1, y1), (x2, y2) = coords
            area2 = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if area2 <= 0.0:
                return
            b = [y1 - y2, y2 - y0, y0 - y1]
            c = [x2 - x1, x0 - x2, x1 - x0]
            scale = 1.0 / (2.0 * area2)
            ids = [interior_id(gx, gy) for gx, gy in pts]
            for a in range(3):
                ia = ids[a]
                if ia < 0:
                    continue
                for d in range(3):
                    id_ = ids[d]
                    if id_ < 0:
                        continue
                    rows.append(ia)
                    cols.append(id_)
                    vals.append((b[a] * b[d] + c[a] * c[d]) * scale)

        for gy in range(my - 1):
            for gx in range(mx - 1):
                add_triangle([(gx, gy), (gx + 1, gy), (gx + 1, gy + 1)])
                add_triangle([(gx, gy), (gx + 1, gy + 1), (gx, gy + 1)])

        return cls.from_coo(nx_val * ny_val, nx_val * ny_val, rows, cols, vals)


def _symmetric_adjacency(matrix: SparseCSR) -> list[list[int]]:
    """Build undirected adjacency list of `A + A^T` with self-loops removed."""
    n = matrix.nrows
    adj_sets: list[set[int]] = [set() for _ in range(n)]
    for i in range(n):
        for k in range(matrix.indptr[i], matrix.indptr[i + 1]):
            if matrix.data[k] == 0.0:
                continue
            j = matrix.indices[k]
            if j != i:
                adj_sets[i].add(j)
                adj_sets[j].add(i)
    return [sorted(s) for s in adj_sets]


def _bfs_levels(adj: list[list[int]], start: int) -> tuple[list[int], int]:
    """Return the last BFS level and total eccentricity starting from `start`."""
    dist = {start: 0}
    queue = deque([start])
    max_d = 0
    last_level = [start]
    while queue:
        u = queue.popleft()
        du = dist[u]
        if du > max_d:
            max_d = du
            last_level = [u]
        elif du == max_d:
            last_level.append(u)
        for v in adj[u]:
            if v not in dist:
                dist[v] = du + 1
                queue.append(v)
    return last_level, max_d


def _find_pseudo_peripheral(adj: list[list[int]], start: int) -> int:
    """George-Liu pseudo-peripheral vertex search within a connected component."""
    node = start
    _, best_ecc = _bfs_levels(adj, node)
    for _ in range(10):
        last_level, ecc = _bfs_levels(adj, node)
        best_candidate = min(last_level, key=lambda v: (len(adj[v]), v))
        _, cand_ecc = _bfs_levels(adj, best_candidate)
        if cand_ecc > best_ecc:
            node = best_candidate
            best_ecc = cand_ecc
        else:
            break
    return node


def rcm_ordering(matrix: SparseCSR) -> list[int]:
    """Compute Reverse Cuthill-McKee permutation to reduce sparse bandwidth and profile.

    Returns `perm` such that `B = matrix.permute(perm)` satisfies `B[i, j] = A[perm[i], perm[j]]`.
    """
    if matrix.nrows != matrix.ncols:
        raise SparseSolverError("rcm_ordering requires a square matrix")
    n = matrix.nrows
    if n <= 2:
        return list(range(n))

    adj = _symmetric_adjacency(matrix)
    deg = [len(adj[i]) for i in range(n)]
    visited = [False] * n
    order: list[int] = []

    for seed in range(n):
        if visited[seed]:
            continue
        start = _find_pseudo_peripheral(adj, seed)
        visited[start] = True
        queue = deque([start])
        comp: list[int] = []
        while queue:
            u = queue.popleft()
            comp.append(u)
            nbrs = [v for v in adj[u] if not visited[v]]
            nbrs.sort(key=lambda v: (deg[v], v))
            for v in nbrs:
                visited[v] = True
                queue.append(v)
        order.extend(comp)

    order.reverse()
    return order


def permute_vector(vec: list[float], perm: list[int]) -> list[float]:
    """Return `v_p[i] = vec[perm[i]]`."""
    return [vec[p] for p in perm]


def unpermute_vector(vec_p: list[float], perm: list[int]) -> list[float]:
    """Return `vec` such that `vec[perm[i]] = vec_p[i]`."""
    out = [0.0] * len(perm)
    for i, p in enumerate(perm):
        out[p] = vec_p[i]
    return out


def _skyline_cholesky_factor(
    mat: SparseCSR,
) -> tuple[list[int], list[list[float]]]:
    """Factor SPD matrix `mat = L L^T` using exact variable-profile skyline storage."""
    n = mat.nrows
    first_col = [i for i in range(n)]
    for i in range(n):
        for k in range(mat.indptr[i], mat.indptr[i + 1]):
            j = mat.indices[k]
            if j <= i and mat.data[k] != 0.0:
                if j < first_col[i]:
                    first_col[i] = j
                break

    # Allocate lower-triangular skyline rows: row[i][j - first_col[i]] holds L[i, j].
    rows: list[list[float]] = [[0.0] * (i - first_col[i] + 1) for i in range(n)]
    for i in range(n):
        f = first_col[i]
        row_i = rows[i]
        for k in range(mat.indptr[i], mat.indptr[i + 1]):
            j = mat.indices[k]
            if f <= j <= i:
                row_i[j - f] = mat.data[k]

    for i in range(n):
        fi = first_col[i]
        row_i = rows[i]
        diag_acc = row_i[i - fi]
        for j in range(fi, i):
            fj = first_col[j]
            row_j = rows[j]
            k_start = fi if fi > fj else fj
            s = 0.0
            i_off = k_start - fi
            j_off = k_start - fj
            for m in range(j - k_start):
                s += row_i[i_off + m] * row_j[j_off + m]
            val = (row_i[j - fi] - s) / row_j[j - fj]
            row_i[j - fi] = val
            diag_acc -= val * val
        if diag_acc <= 0.0:
            raise SparseSolverError(
                f"matrix is not positive definite at pivot {i} (diag={diag_acc:.3e})"
            )
        row_i[i - fi] = math.sqrt(diag_acc)

    return first_col, rows


def _skyline_cholesky_solve_factored(
    first_col: list[int],
    rows: list[list[float]],
    b: list[float],
) -> list[float]:
    """Forward and backward substitution for skyline `L L^T x = b`."""
    n = len(rows)
    y = [0.0] * n
    for i in range(n):
        fi = first_col[i]
        row_i = rows[i]
        s = b[i]
        for m in range(i - fi):
            s -= row_i[m] * y[fi + m]
        y[i] = s / row_i[i - fi]

    # Solve L^T x = y in reverse order using column accumulation into y.
    x = y
    for i in range(n - 1, -1, -1):
        fi = first_col[i]
        row_i = rows[i]
        xi = x[i] / row_i[i - fi]
        x[i] = xi
        for m in range(i - fi):
            x[fi + m] -= row_i[m] * xi
    return x


def sparse_cholesky_solve(
    A: SparseCSR,
    b: list[float],
    *,
    reorder: bool = True,
) -> SparseSolveResult:
    """Solve an SPD sparse system `A x = b` via RCM reordering and skyline Cholesky `L L^T`."""
    if A.nrows != A.ncols or len(b) != A.nrows:
        raise SparseSolverError("sparse_cholesky_solve requires square A and matching rhs length")
    _, _, bw_before = A.bandwidth()
    if reorder:
        perm = rcm_ordering(A)
        Ap = A.permute(perm)
        bp = permute_vector(b, perm)
    else:
        perm = list(range(A.nrows))
        Ap = A
        bp = list(b)
    _, _, bw_after = Ap.bandwidth()
    first_col, rows = _skyline_cholesky_factor(Ap)
    xp = _skyline_cholesky_solve_factored(first_col, rows, bp)
    x = unpermute_vector(xp, perm)
    rel_res = A.relative_residual(x, b)
    return SparseSolveResult(
        x=x,
        iterations=1,
        relative_residual=rel_res,
        solver="skyline-cholesky-rcm" if reorder else "skyline-cholesky",
        residual_history=(rel_res,),
        bandwidth_before=bw_before,
        bandwidth_after=bw_after,
        levels=1,
    )


def _banded_lu_factor(
    mat: SparseCSR,
    kl: int,
    ku: int,
    pivot_tol: float,
) -> tuple[list[list[float]], list[int], int]:
    """Factor a banded matrix with partial pivoting inside width `kl + (kl + ku) + 1`."""
    n = mat.nrows
    width = kl + ku
    ab = [[0.0] * (kl + width + 1) for _ in range(n)]
    for i in range(n):
        row_i = ab[i]
        for k in range(mat.indptr[i], mat.indptr[i + 1]):
            j = mat.indices[k]
            if j >= i - kl and j <= i + ku:
                row_i[j - i + kl] = mat.data[k]

    piv = list(range(n))
    for k in range(n):
        max_row = min(n - 1, k + kl)
        # Entry (r, col) in row-shifted banded storage is ab[r][col - r + kl].
        best_r = k
        best_val = abs(ab[k][kl])
        for r in range(k + 1, max_row + 1):
            offset = k - r + kl
            v = abs(ab[r][offset])
            if v > best_val:
                best_val = v
                best_r = r
        if best_val <= pivot_tol:
            raise SparseSolverError(
                f"banded LU encountered near-zero pivot at column {k} (|p|={best_val:.3e})"
            )
        if best_r != k:
            piv[k] = best_r
            # Swap entries for columns j in [k, min(n - 1, k + width)].
            max_col = min(n - 1, k + width)
            row_k = ab[k]
            row_p = ab[best_r]
            for j in range(k, max_col + 1):
                ok = j - k + kl
                op = j - best_r + kl
                row_k[ok], row_p[op] = row_p[op], row_k[ok]
        diag_k = ab[k][kl]
        max_col = min(n - 1, k + width)
        row_k = ab[k]
        for r in range(k + 1, max_row + 1):
            row_r = ab[r]
            or_k = k - r + kl
            factor = row_r[or_k] / diag_k
            row_r[or_k] = factor
            for j in range(k + 1, max_col + 1):
                row_r[j - r + kl] -= factor * row_k[j - k + kl]

    return ab, piv, width


def _banded_lu_solve_factored(
    ab: list[list[float]],
    piv: list[int],
    kl: int,
    width: int,
    b: list[float],
) -> list[float]:
    """Apply partial-pivot permutations and solve `L U x = P b` in banded storage."""
    n = len(ab)
    y = list(b)
    for k in range(n):
        pr = piv[k]
        if pr != k:
            y[k], y[pr] = y[pr], y[k]
        yk = y[k]
        max_row = min(n - 1, k + kl)
        for r in range(k + 1, max_row + 1):
            y[r] -= ab[r][k - r + kl] * yk

    x = y
    for i in range(n - 1, -1, -1):
        row_i = ab[i]
        s = x[i]
        max_col = min(n - 1, i + width)
        for j in range(i + 1, max_col + 1):
            s -= row_i[j - i + kl] * x[j]
        x[i] = s / row_i[kl]
    return x


def sparse_lu_solve(
    A: SparseCSR,
    b: list[float],
    *,
    reorder: bool = True,
    pivot_tol: float = 1e-14,
) -> SparseSolveResult:
    """Solve a general sparse system `A x = b` via RCM reordering and banded partial-pivot LU."""
    if A.nrows != A.ncols or len(b) != A.nrows:
        raise SparseSolverError("sparse_lu_solve requires square A and matching rhs length")
    _, _, bw_before = A.bandwidth()
    if reorder:
        perm = rcm_ordering(A)
        Ap = A.permute(perm)
        bp = permute_vector(b, perm)
    else:
        perm = list(range(A.nrows))
        Ap = A
        bp = list(b)
    kl, ku, bw_after = Ap.bandwidth()
    ab, piv, width = _banded_lu_factor(Ap, kl, ku, pivot_tol)
    xp = _banded_lu_solve_factored(ab, piv, kl, width, bp)
    x = unpermute_vector(xp, perm)
    rel_res = A.relative_residual(x, b)
    return SparseSolveResult(
        x=x,
        iterations=1,
        relative_residual=rel_res,
        solver="banded-lu-rcm" if reorder else "banded-lu",
        residual_history=(rel_res,),
        bandwidth_before=bw_before,
        bandwidth_after=bw_after,
        levels=1,
    )


@dataclass
class _AMGLevel:
    A: SparseCSR
    diag: list[float]
    diag_inv: list[float]
    P: SparseCSR | None = None
    R: SparseCSR | None = None
    cf_marker: list[int] | None = None


def _strength_of_connection(A: SparseCSR, theta: float) -> tuple[list[list[int]], list[list[int]]]:
    """Build strong dependency lists `S[i]` and transpose lists `ST[i]`."""
    n = A.nrows
    strong: list[list[int]] = [[] for _ in range(n)]
    strong_t: list[list[int]] = [[] for _ in range(n)]
    indptr, indices, data = A.indptr, A.indices, A.data
    for i in range(n):
        max_neg = 0.0
        for k in range(indptr[i], indptr[i + 1]):
            j = indices[k]
            if j != i and data[k] < 0.0 and -data[k] > max_neg:
                max_neg = -data[k]
        if max_neg > 0.0:
            thresh = theta * max_neg
            for k in range(indptr[i], indptr[i + 1]):
                j = indices[k]
                if j != i and -data[k] >= thresh:
                    strong[i].append(j)
                    strong_t[j].append(i)
        else:
            max_abs = 0.0
            for k in range(indptr[i], indptr[i + 1]):
                j = indices[k]
                if j != i and abs(data[k]) > max_abs:
                    max_abs = abs(data[k])
            if max_abs > 0.0:
                thresh = theta * max_abs
                for k in range(indptr[i], indptr[i + 1]):
                    j = indices[k]
                    if j != i and abs(data[k]) >= thresh:
                        strong[i].append(j)
                        strong_t[j].append(i)
    return strong, strong_t


def _cf_splitting(
    n: int,
    strong: list[list[int]],
    strong_t: list[list[int]],
) -> list[int]:
    """Two-pass classical Ruge-Stuben C/F splitting (`1` = C-point, `0` = F-point)."""
    # state: -1 unassigned, 0 F-point, 1 C-point
    state = [-1] * n
    lam = [len(strong_t[i]) for i in range(n)]
    heap: list[tuple[int, int]] = [(-lam[i], i) for i in range(n)]
    heapq.heapify(heap)

    # First pass: maximize independent C-set weights.
    while heap:
        neg_w, i = heapq.heappop(heap)
        if state[i] != -1:
            continue
        if -neg_w != lam[i]:
            continue
        if lam[i] == 0:
            state[i] = 1
            continue
        state[i] = 1
        new_f: list[int] = []
        for j in strong_t[i]:
            if state[j] == -1:
                state[j] = 0
                new_f.append(j)
        for j in new_f:
            for k in strong[j]:
                if state[k] == -1:
                    lam[k] += 1
                    heapq.heappush(heap, (-lam[k], k))

    # Second pass: verify every strong F-F connection shares a common C-point.
    c_sets = [set(j for j in strong[i] if state[j] == 1) for i in range(n)]
    for i in range(n):
        if state[i] != 0:
            continue
        ci = c_sets[i]
        tentative_c = -1
        for j in strong[i]:
            if state[j] != 0:
                continue
            if not (ci & c_sets[j]):
                if tentative_c == -1:
                    tentative_c = j
                else:
                    state[i] = 1
                    for k in strong_t[i]:
                        c_sets[k].add(i)
                    break
        if state[i] == 0 and tentative_c != -1:
            state[tentative_c] = 1
            for k in strong_t[tentative_c]:
                c_sets[k].add(tentative_c)

    return [1 if s == 1 else 0 for s in state]


def _build_direct_prolongation(
    A: SparseCSR,
    cf_marker: list[int],
    strong: list[list[int]],
    *,
    interp: str = "classical",
) -> SparseCSR:
    """Build Ruge-Stuben prolongation `P` (`n x n_c`) with classical or direct weights."""
    n = A.nrows
    c_index = [-1] * n
    n_c = 0
    for i, m in enumerate(cf_marker):
        if m == 1:
            c_index[i] = n_c
            n_c += 1

    indptr, indices, data = A.indptr, A.indices, A.data
    row_maps: list[dict[int, float]] = [{} for _ in range(n)]
    for i in range(n):
        rm = row_maps[i]
        for k in range(indptr[i], indptr[i + 1]):
            rm[indices[k]] = data[k]

    p_indptr = [0] * (n + 1)
    p_indices: list[int] = []
    p_data: list[float] = []

    for i in range(n):
        if cf_marker[i] == 1:
            p_indices.append(c_index[i])
            p_data.append(1.0)
            p_indptr[i + 1] = len(p_indices)
            continue

        row_i = row_maps[i]
        aii = row_i.get(i, 0.0)
        s_set = set(strong[i])
        ci = [j for j in strong[i] if cf_marker[j] == 1]
        if not ci:
            # Fallback: use all off-diagonal C-neighbors if no strong C-neighbor exists.
            ci = [j for j in row_i if j != i and cf_marker[j] == 1]
        if not ci or aii == 0.0:
            p_indptr[i + 1] = len(p_indices)
            continue

        weights: list[tuple[int, float]] = []
        if interp == "direct":
            a_neg_all = 0.0
            a_neg_c = 0.0
            a_pos_all = 0.0
            a_pos_c = 0.0
            ci_set = set(ci)
            for j, aij in row_i.items():
                if j == i:
                    continue
                if aij < 0.0:
                    a_neg_all += aij
                    if j in ci_set:
                        a_neg_c += aij
                elif aij > 0.0:
                    a_pos_all += aij
                    if j in ci_set:
                        a_pos_c += aij
            alpha = a_neg_all / a_neg_c if a_neg_c != 0.0 else 0.0
            beta = a_pos_all / a_pos_c if a_pos_c != 0.0 else 0.0
            denom = aii if a_pos_c != 0.0 else (aii + a_pos_all)
            if abs(denom) < 1e-14 * max(1.0, abs(aii)):
                denom = aii
            for j in ci:
                aij = row_i.get(j, 0.0)
                w = -(alpha * aij) / denom if aij < 0.0 else -(beta * aij) / denom
                if w != 0.0:
                    weights.append((c_index[j], w))
        else:
            ds = [j for j in strong[i] if cf_marker[j] == 0]
            dw = [j for j in row_i if j != i and j not in s_set]
            d_mod = aii + sum(row_i[m] for m in dw)
            num_map: dict[int, float] = {j: row_i.get(j, 0.0) for j in ci}
            for m in ds:
                aim = row_i.get(m, 0.0)
                row_m = row_maps[m]
                denom_m = sum(row_m.get(l_idx, 0.0) for l_idx in ci)
                if abs(denom_m) < 1e-14 * max(1.0, abs(row_m.get(m, 1.0))):
                    d_mod += aim
                else:
                    scale = aim / denom_m
                    for l_idx in ci:
                        aml = row_m.get(l_idx, 0.0)
                        if aml != 0.0:
                            num_map[l_idx] += scale * aml
            if abs(d_mod) < 1e-14 * max(1.0, abs(aii)):
                d_mod = aii
            for j in ci:
                w = -num_map[j] / d_mod
                if w != 0.0:
                    weights.append((c_index[j], w))

        weights.sort(key=lambda item: item[0])
        for col, w in weights:
            p_indices.append(col)
            p_data.append(w)
        p_indptr[i + 1] = len(p_indices)

    return SparseCSR(n, n_c, p_indptr, p_indices, p_data)


def _gauss_seidel_sweep(
    A: SparseCSR,
    diag_inv: list[float],
    x: list[float],
    b: list[float],
    *,
    backward: bool = False,
) -> None:
    """In-place forward or backward Gauss-Seidel relaxation sweep."""
    indptr, indices, data = A.indptr, A.indices, A.data
    row_range = range(A.nrows - 1, -1, -1) if backward else range(A.nrows)
    for i in row_range:
        s = b[i]
        for k in range(indptr[i], indptr[i + 1]):
            j = indices[k]
            if j != i:
                s -= data[k] * x[j]
        x[i] = s * diag_inv[i]


class RugeStubenAMG:
    """Classical Ruge-Stuben Algebraic Multigrid (AMG) hierarchy and V-cycle solver."""

    def __init__(
        self,
        A: SparseCSR,
        *,
        theta: float = 0.25,
        max_levels: int = 12,
        min_coarse: int = 24,
        smoother_sweeps: int = 1,
        interp: str = "classical",
    ) -> None:
        if A.nrows != A.ncols:
            raise SparseSolverError("RugeStubenAMG requires a square matrix")
        if not (0.0 < theta < 1.0):
            raise SparseSolverError("strength threshold theta must lie in (0, 1)")
        if interp not in ("classical", "direct"):
            raise SparseSolverError("interp must be 'classical' or 'direct'")
        self.theta = float(theta)
        self.max_levels = int(max_levels)
        self.min_coarse = int(min_coarse)
        self.smoother_sweeps = max(1, int(smoother_sweeps))
        self.interp = interp
        self.levels: list[_AMGLevel] = []

        curr = A
        for _ in range(self.max_levels - 1):
            diag = curr.diagonal()
            diag_inv = [1.0 / d if abs(d) > 1e-30 else 0.0 for d in diag]
            level = _AMGLevel(A=curr, diag=diag, diag_inv=diag_inv)
            if curr.nrows <= self.min_coarse:
                self.levels.append(level)
                break
            strong, strong_t = _strength_of_connection(curr, self.theta)
            cf = _cf_splitting(curr.nrows, strong, strong_t)
            n_c = sum(cf)
            if n_c == 0 or n_c >= curr.nrows - 1 or n_c > int(0.9 * curr.nrows):
                self.levels.append(level)
                break
            P = _build_direct_prolongation(curr, cf, strong, interp=self.interp)
            R = P.transpose()
            level.P = P
            level.R = R
            level.cf_marker = cf
            self.levels.append(level)
            curr = curr.galerkin_triple(P)
        else:
            diag = curr.diagonal()
            diag_inv = [1.0 / d if abs(d) > 1e-30 else 0.0 for d in diag]
            self.levels.append(_AMGLevel(A=curr, diag=diag, diag_inv=diag_inv))

        # Pre-factor coarsest operator for exact direct coarse solves.
        coarsest = self.levels[-1].A
        self._coarse_perm = rcm_ordering(coarsest)
        coarsest_p = coarsest.permute(self._coarse_perm)
        try:
            fc, rows = _skyline_cholesky_factor(coarsest_p)
            self._coarse_mode = "cholesky"
            self._coarse_chol = (fc, rows)
            self._coarse_lu = None
        except SparseSolverError:
            kl, ku, _ = coarsest_p.bandwidth()
            ab, piv, width = _banded_lu_factor(coarsest_p, kl, ku, 1e-14)
            self._coarse_mode = "lu"
            self._coarse_chol = None
            self._coarse_lu = (ab, piv, kl, width)

    @property
    def num_levels(self) -> int:
        return len(self.levels)

    def _solve_coarsest(self, b: list[float]) -> list[float]:
        bp = permute_vector(b, self._coarse_perm)
        if self._coarse_mode == "cholesky":
            assert self._coarse_chol is not None
            xp = _skyline_cholesky_solve_factored(self._coarse_chol[0], self._coarse_chol[1], bp)
        else:
            assert self._coarse_lu is not None
            ab, piv, kl, width = self._coarse_lu
            xp = _banded_lu_solve_factored(ab, piv, kl, width, bp)
        return unpermute_vector(xp, self._coarse_perm)

    def _vcycle_level(
        self,
        lvl: int,
        x: list[float],
        b: list[float],
        sweeps: int,
    ) -> list[float]:
        level = self.levels[lvl]
        if lvl == len(self.levels) - 1:
            return self._solve_coarsest(b)

        A = level.A
        diag_inv = level.diag_inv
        for _ in range(sweeps):
            _gauss_seidel_sweep(A, diag_inv, x, b, backward=False)

        assert level.R is not None and level.P is not None
        res = A.residual(x, b)
        res_c = level.R.matvec(res)
        err_c = self._vcycle_level(lvl + 1, [0.0] * len(res_c), res_c, sweeps)
        err_f = level.P.matvec(err_c)
        for i in range(len(x)):
            x[i] += err_f[i]

        for _ in range(sweeps):
            _gauss_seidel_sweep(A, diag_inv, x, b, backward=True)
        return x

    def vcycle(
        self,
        b: list[float],
        *,
        x0: list[float] | None = None,
        sweeps: int | None = None,
    ) -> list[float]:
        """Apply one symmetric AMG V-cycle (forward GS pre, backward GS post)."""
        n = self.levels[0].A.nrows
        if len(b) != n:
            raise SparseSolverError(f"rhs length {len(b)} differs from system size {n}")
        x = [0.0] * n if x0 is None else list(x0)
        nu = self.smoother_sweeps if sweeps is None else max(1, int(sweeps))
        return self._vcycle_level(0, x, b, nu)

    def solve(
        self,
        b: list[float],
        *,
        tol: float = 1e-10,
        max_iter: int = 200,
        x0: list[float] | None = None,
    ) -> SparseSolveResult:
        """Solve `A x = b` via standalone AMG V-cycles."""
        A = self.levels[0].A
        n = A.nrows
        x = [0.0] * n if x0 is None else list(x0)
        bnorm = max(_vec_norm2(b), 1e-30)
        history: list[float] = []
        rel = _vec_norm2(A.residual(x, b)) / bnorm
        history.append(rel)
        iters = 0
        while iters < max_iter and rel > tol:
            x = self.vcycle(b, x0=x)
            iters += 1
            rel = _vec_norm2(A.residual(x, b)) / bnorm
            history.append(rel)
        return SparseSolveResult(
            x=x,
            iterations=iters,
            relative_residual=rel,
            solver="ruge-stuben-amg-vcycle",
            residual_history=tuple(history),
            levels=self.num_levels,
        )

    def pcg_solve(
        self,
        b: list[float],
        *,
        tol: float = 1e-10,
        max_iter: int = 200,
        x0: list[float] | None = None,
    ) -> SparseSolveResult:
        """Solve SPD `A x = b` via AMG-preconditioned Conjugate Gradient."""
        A = self.levels[0].A
        n = A.nrows
        if len(b) != n:
            raise SparseSolverError(f"rhs length {len(b)} differs from system size {n}")
        x = [0.0] * n if x0 is None else list(x0)
        bnorm = max(_vec_norm2(b), 1e-30)
        r = A.residual(x, b)
        rel = _vec_norm2(r) / bnorm
        history: list[float] = [rel]
        if rel <= tol:
            return SparseSolveResult(
                x=x,
                iterations=0,
                relative_residual=rel,
                solver="ruge-stuben-amg-pcg",
                residual_history=tuple(history),
                levels=self.num_levels,
            )

        z = self.vcycle(r)
        p = list(z)
        rz = _vec_dot(r, z)
        iters = 0

        for it in range(1, max_iter + 1):
            iters = it
            Ap = A.matvec(p)
            pAp = _vec_dot(p, Ap)
            if pAp <= 0.0:
                raise SparseSolverError(f"AMG-PCG lost positive definiteness at iteration {it}")
            alpha = rz / pAp
            for i in range(n):
                x[i] += alpha * p[i]
                r[i] -= alpha * Ap[i]
            rel = _vec_norm2(r) / bnorm
            history.append(rel)
            if rel <= tol:
                break
            z = self.vcycle(r)
            rz_new = _vec_dot(r, z)
            if rz == 0.0:
                break
            beta = rz_new / rz
            for i in range(n):
                p[i] = z[i] + beta * p[i]
            rz = rz_new

        true_rel = A.relative_residual(x, b)
        return SparseSolveResult(
            x=x,
            iterations=iters,
            relative_residual=true_rel,
            solver="ruge-stuben-amg-pcg",
            residual_history=tuple(history),
            levels=self.num_levels,
        )


def amg_pcg_solve(
    A: SparseCSR,
    b: list[float],
    *,
    tol: float = 1e-10,
    max_iter: int = 200,
    x0: list[float] | None = None,
    theta: float = 0.25,
    smoother_sweeps: int = 1,
    interp: str = "classical",
    amg: RugeStubenAMG | None = None,
) -> SparseSolveResult:
    """Convenience entry point building `RugeStubenAMG` (if omitted) and running AMG-PCG."""
    hierarchy = (
        amg
        if amg is not None
        else RugeStubenAMG(A, theta=theta, smoother_sweeps=smoother_sweeps, interp=interp)
    )
    return hierarchy.pcg_solve(b, tol=tol, max_iter=max_iter, x0=x0)


__all__ = [
    "RugeStubenAMG",
    "SparseCSR",
    "SparseSolveResult",
    "SparseSolverError",
    "TIER",
    "amg_pcg_solve",
    "permute_vector",
    "rcm_ordering",
    "sparse_cholesky_solve",
    "sparse_lu_solve",
    "unpermute_vector",
]
