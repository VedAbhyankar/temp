"""Mesh refinement: nested boxes, each twice as fine as its parent, stepped by Berger and Oliger's recursion.

A level is a Spacetime of its own (uniform spacing h_l = h_0 / 2^l, with its own BSSNState). One step of level l
advances it by dt_l; then the next level takes two steps of dt_l / 2, its outer ghost points taking the parent's
values, interpolated in space (tricubic) and linearly in time between the parent's old and new states at every RK
stage; then the parent's points inside the child, a margin from the child's edge, take the child's values
(restriction, by the child's tricubic interpolation). The coarsest level has Sommerfeld's outgoing condition.

Every level holds the same sources (black holes as punctures, fields, bodies); its starting data are its own,
computed by the same formulas on its own points. The error the boxes add: at each child's edge, the parent's
truncation error and the time interpolation's (second order in dt); the restriction carries the child's accuracy
back to the parent inside.
"""

from array import array

from simulation.numrel import diagnostics
from simulation.numrel.spacetime import NG, Spacetime


class Hierarchy:
    """Fixed nested-box Berger-Oliger mesh-refinement hierarchy of BSSN `Spacetime` levels."""

    def __init__(self, h0, boxes, planes="", axisymmetric=False, courant=0.25, eta=1.0, ko=0.3, gravity=True):
        """h0: the coarsest spacing; boxes: one (center, half-widths) per level, coarsest first (for a half axis the
        half-width is the extent from the plane)."""
        self.h0, self.boxes = h0, boxes
        self.kw = dict(planes=planes, axisymmetric=axisymmetric, courant=courant, eta=eta, ko=ko, gravity=gravity)
        self.sources = []
        self.t = 0.0
        self.u_source = None

    def add_black_hole(self, *a, **k):
        self.sources.append(("hole", a, k))

    def add_field(self, *a, **k):
        self.sources.append(("field", a, k))

    def add_body(self, *a, **k):
        self.sources.append(("body", a, k))

    def initial_grid(self, h_in, r_fine, h_out, extent):
        """Solve the Hamiltonian constraint once on a stretched grid over the domain (with the holes' momenta, spins,
        charges and the fields' energy); every level reads u from that global solve by interpolation."""
        g = Spacetime(h_in=h_in, r_fine=r_fine, h_out=h_out, extent=extent, private_library=True, **self.kw)
        for kind, a, k in self.sources:
            getattr(g, {"hole": "add_black_hole", "field": "add_field", "body": "add_body"}[kind])(*a, **k)
        g.build()
        self.initial_residual = g.initial_residual
        self.u_source = (g.core, g.u, (1, 1, 1), 0.9 * (max(extent) if isinstance(extent, tuple) else extent))
        self._idgrid = g

    def build(self):
        self.levels = []
        for l, (center, half) in enumerate(self.boxes):
            h = self.h0 / 2 ** l
            st = Spacetime(h_in=h, r_fine=1e9, h_out=h, extent=tuple(half), center=tuple(center),
                           private_library=True, **self.kw)
            for kind, a, k in self.sources:
                getattr(st, {"hole": "add_black_hole", "field": "add_field", "body": "add_body"}[kind])(*a, **k)
            st.u_source = self.u_source
            st.build()
            self.levels.append(st)
        for l, st in enumerate(self.levels):
            st.dt = self.levels[0].dt / 2 ** l
        for l in range(1, len(self.levels)):
            self._links(l)
        return self

    # ---- the links between a level and its parent ---------------------------------------------------------------------
    def _links(self, l):
        child, parent = self.levels[l], self.levels[l - 1]
        nx = child.nx
        ghosts = []
        j0 = nx[1] // 2
        for k in range(nx[2]):
            for j in range(nx[1]):
                if child.axisymmetric and j != j0:
                    continue
                for i in range(nx[0]):
                    ix = (i, j, k)
                    outer = any(ix[a] >= nx[a] - NG or (child.axes[a].half is False and ix[a] < NG)
                                for a in range(3) if not (child.axisymmetric and a == 1))
                    sym_ghost = any(child.axes[a].half and ix[a] < NG for a in range(3)
                                    if not (child.axisymmetric and a == 1))
                    if outer and not sym_ghost:
                        ghosts.append(child.index(i, j, k))
        n = len(ghosts)
        child.gh_idx = tuple(ghosts)
        X = [a.x for a in child.axes]
        pts = [(X[0][p % nx[0]], X[1][(p // nx[0]) % nx[1]], X[2][p // (nx[0] * nx[1])]) for p in ghosts]
        child.gh_x = array("d", (p[0] for p in pts))
        child.gh_y = array("d", (p[1] for p in pts))
        child.gh_z = array("d", (p[2] for p in pts))
        child.gh0 = array("d", [0.0]) * (n * child.nvar)
        child.gh1 = array("d", [0.0]) * (n * child.nvar)
        child.n_gh = n
        margin = 2 * NG * child.spec["h_in"]
        lo = [a.lo() + (0.0 if a.half else margin) for a in child.axes]
        hi = [a.hi() - margin for a in child.axes]
        pnx = parent.nx
        PX = [a.x for a in parent.axes]
        rest = []
        for k in range(NG, pnx[2] - NG):
            for j in range(NG, pnx[1] - NG):
                for i in range(NG, pnx[0] - NG):
                    x = (PX[0][i], PX[1][j], PX[2][k])
                    if all(lo[a] <= x[a] <= hi[a] for a in range(3) if not (child.axisymmetric and a == 1)):
                        rest.append(parent.index(i, j, k))
        m = len(rest)
        child.rs_idx = tuple(rest)
        child.rs_x = array("d", (PX[0][p % pnx[0]] for p in rest))
        child.rs_y = array("d", (PX[1][(p // pnx[0]) % pnx[1]] for p in rest))
        child.rs_z = array("d", (PX[2][p // (pnx[0] * pnx[1])] for p in rest))
        child.rs_out = array("d", [0.0]) * max(1, m * child.nvar)
        child.n_rs = m
        self._sample_parent(l, child.gh0)
        child.gh1[:] = child.gh0
        child.core.set_parent_boundary(child.gh_idx, child.gh0, child.gh1, 0.0, 1.0)

    def _sample_parent(self, l, out):
        child, parent = self.levels[l], self.levels[l - 1]
        parent.core.symmetry(parent.U)
        diagnostics.interp(parent.core, parent.U, parent.nvar, parent.par, child.gh_x, child.gh_y, child.gh_z, out)

    def _restrict(self, l):
        child, parent = self.levels[l], self.levels[l - 1]
        if child.n_rs == 0:
            return
        child.core.symmetry(child.U)
        diagnostics.interp(child.core, child.U, child.nvar, child.par, child.rs_x, child.rs_y, child.rs_z, child.rs_out)
        parent.core.scatter(parent.U, child.rs_idx, child.rs_out)
        parent.core.symmetry(parent.U)

    # ---- the recursion ------------------------------------------------------------------------------------------------
    def _advance(self, l):
        st = self.levels[l]
        child = self.levels[l + 1] if l + 1 < len(self.levels) else None
        t0 = st.t
        if child is not None:
            self._sample_parent(l + 1, child.gh0)
        st.step(1)
        if child is not None:
            self._sample_parent(l + 1, child.gh1)
            child.core.set_parent_boundary(child.gh_idx, child.gh0, child.gh1, t0, st.t)
            for _ in range(2):
                self._advance(l + 1)
            self._restrict(l + 1)

    def step(self):
        self._advance(0)
        self.t = self.levels[0].t

    def run(self, t_end, every=1.0, watch=None):
        nxt = self.t
        while self.t < t_end - 1e-12:
            if watch and self.t >= nxt - 1e-12:
                watch(self)
                nxt += every
            self.step()
            v = self.levels[-1].U[17 * self.levels[-1].npt + self.levels[-1].npt // 2]
            if v != v:
                raise ArithmeticError(f"NR4: the run went unstable at t = {self.t:.3f}")
        if watch:
            watch(self)

    # ---- readings -----------------------------------------------------------------------------------------------------
    def level_at(self, x, y, z, margin=None):
        """The finest level whose evolved box holds the point, a margin inside its edge."""
        for st in reversed(self.levels):
            m = (2 * NG * st.spec["h_in"]) if margin is None else margin
            ok = True
            for a, c in enumerate((x, y, z)):
                ax = st.axes[a]
                if st.axisymmetric and a == 1:
                    continue
                c2 = abs(c) if ax.half else c
                if not (ax.lo() - (1e9 if ax.half else 0) + (0 if ax.half else m) <= c2 <= ax.hi() - m):
                    ok = False
            if ok:
                return st
        return self.levels[0]

    def value(self, name, x, y, z):
        return self.level_at(x, y, z).value(name, x, y, z)
