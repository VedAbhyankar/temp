"""Moving mesh refinement: a tree of boxes, several to a level, that follow the black holes and merge as they meet.

Each box is a Spacetime of its own (uniform spacing h_0 / 2^l on level l, with its own BSSNState), its parent the
box of the level above that holds it. One step of a box is Berger and Oliger's recursion: the box steps by its dt,
each child takes two steps of half that with its outer ghosts set from the parent (space: tricubic; time: linear
between the parent's old and new states, at every RK stage), and the child's values are written back into the
parent inside the child (restriction).

Boxes follow their holes: a box whose hole has moved more than `shift` of its spacing-counted half-width from its
centre is rebuilt at the hole (its new points from the old box where it held them, else from the parent), and its
children are linked to the new box. Two boxes of one level that come within `gap` of each other are merged into one
box over both (from whichever old box held each point, else the parent), and their children become the merged
box's. The holes' places are read from the finest box that holds each.

Starting data: Brill-Lindquist and Bowen-York terms by their formulas on each box; the regular part u of the
conformal factor (the Hamiltonian constraint's solution) from one solve on a stretched grid over the whole domain,
interpolated to every box (`initial_grid`).
"""

from array import array
import math
import pickle

from simulation.numrel import diagnostics
from simulation.numrel.spacetime import NG, Spacetime


class Box:
    """Single uniform-grid refinement patch in a Berger-Oliger `Forest`, tracking level, centre, and half-widths."""

    def __init__(self, level, center, half, parent=None, hole=None):
        self.level, self.center, self.half, self.parent, self.hole = level, tuple(center), tuple(half), parent, hole
        self.pad = tuple(half)   # a follower's reach about each hole it follows (its half-widths when it was made)
        self.children = []
        self.st = None


class Forest:
    """Moving-mesh adaptive refinement hierarchy of nested BSSN `Box` patches following black holes."""

    def __init__(self, h0, planes="z", courant=0.25, eta=1.0, ko=0.3, shift=0.25, gap=2.0, after_merger=None):
        """after_merger: {level: pad} for the boxes that follow holes once those holes have met (their places within
        0.3): each listed level takes that pad (the final hole's horizon, about its mass across in these coordinates,
        must lie inside its finest box), and the following boxes of finer levels are removed."""
        self.after_merger = after_merger or {}
        self.h0, self.planes = h0, planes
        self.kw = dict(planes=planes, courant=courant, eta=eta, ko=ko)
        self.shift, self.gap = shift, gap
        self.holes, self.t = [], 0.0
        self.boxes = []          # all boxes, coarsest first
        self.u_source = None

    def add_black_hole(self, mass, position, momentum=(0, 0, 0), spin=(0, 0, 0), charge=0.0):
        self.holes.append(dict(mass=mass, position=tuple(position), momentum=tuple(momentum), spin=tuple(spin),
                               charge=float(charge)))
        self.positions = [h["position"] for h in self.holes]

    def add_box(self, level, center, half, hole=None):
        """A box: its level, centre, half-widths (for an axis with a mirror plane, its extent from the plane), and the
        index of the hole it follows (None: it stays)."""
        b = Box(level, center, half, hole=hole)
        self.boxes.append(b)
        return b

    # ---- building -----------------------------------------------------------------------------------------------------
    def _spacetime(self, box):
        h = self.h0 / 2 ** box.level
        st = Spacetime(h_in=h, r_fine=1e9, h_out=h, extent=box.half, center=box.center, private_library=True,
                       **self.kw)
        for hh in self.holes:
            st.add_black_hole(hh["mass"], hh["position"], hh["momentum"], hh["spin"], hh.get("charge", 0.0))
        st.u_source = self.u_source
        return st

    def _parent_of(self, box):
        cands = [b for b in self.boxes if b.level == box.level - 1 and self._inside(box, b)]
        if box.level > 0 and not cands:
            raise ValueError(f"no box of level {box.level - 1} holds the box at {box.center} of level {box.level}")
        return cands[0] if cands else None

    def _inside(self, box, outer):
        """Whether `outer` can feed `box`'s outer ghosts: the child's last ghost point, NG + 1 of its spacings past its
        half-width, lies one parent spacing inside the parent's evolved points."""
        h_in, h_out = self.h0 / 2 ** box.level, self.h0 / 2 ** outer.level
        reach = (NG + 1) * h_in
        for a in range(3):
            half_axis = "xyz"[a] in self.planes
            hi_in = (box.half[a] if half_axis else box.center[a] + box.half[a]) + reach
            hi_out = (outer.half[a] if half_axis else outer.center[a] + outer.half[a]) - h_out
            if hi_in > hi_out:
                return False
            if not half_axis and box.center[a] - box.half[a] - reach < outer.center[a] - outer.half[a] + h_out:
                return False
        return True

    def initial_grid(self, h_in, r_fine, h_out, extent):
        """Solve the Hamiltonian constraint once on a stretched grid over the domain; every box interpolates u."""
        if not any(any(h["momentum"]) or any(h["spin"]) or h.get("charge") for h in self.holes):
            return
        g = Spacetime(h_in=h_in, r_fine=r_fine, h_out=h_out, extent=extent, planes=self.planes, private_library=True,
                      axisymmetric=self.kw.get("axisymmetric", False))
        for hh in self.holes:
            g.add_black_hole(hh["mass"], hh["position"], hh["momentum"], hh["spin"], hh.get("charge", 0.0))
        g.build()
        self.initial_residual = g.initial_residual
        self.u_source = (g.core, g.u, (1, 1, 1), 0.9 * extent)
        self._idgrid = g

    def build(self):
        self.boxes.sort(key=lambda b: b.level)
        for b in self.boxes:
            b.parent = self._parent_of(b)
            if b.parent:
                b.parent.children.append(b)
            b.st = self._spacetime(b)
            b.st.build()
        for b in self.boxes:
            b.st.dt = self.boxes[0].st.dt / 2 ** b.level
            if b.parent:
                self._link(b)
        return self

    # ---- checkpoints --------------------------------------------------------------------------------------------------
    def save(self, path):
        """Write the state at a step of the coarsest level (every level at the same time): the tree, each box's
        variables and the holes' places. `load` on a world built by the same program continues the run."""
        ix = {id(b): n for n, b in enumerate(self.boxes)}
        rec = dict(t=self.t, positions=self.positions,
                   boxes=[dict(level=b.level, center=b.center, half=b.half, pad=b.pad, hole=b.hole, t=b.st.t,
                               dt=b.st.dt, parent=ix[id(b.parent)] if b.parent else None, U=b.st.U.tobytes())
                          for b in self.boxes])
        with open(path, "wb") as f:
            pickle.dump(rec, f, protocol=pickle.HIGHEST_PROTOCOL)

    def load(self, path):
        """Restore a `save`d state into this Forest (its holes added as for the run that saved it; `build` not called)."""
        with open(path, "rb") as f:
            rec = pickle.load(f)
        self.t, self.positions, self.boxes = rec["t"], rec["positions"], []
        for r in rec["boxes"]:
            b = Box(r["level"], r["center"], r["half"], hole=r["hole"])
            b.pad = r["pad"]
            b.st = self._spacetime(b)
            b.st.build(initial=False)
            buf = array("d")
            buf.frombytes(r["U"])
            b.st.U[:] = buf
            b.st.t, b.st.dt = r["t"], r["dt"]
            for k, h in enumerate(b.st.holes):
                h.track = [(b.st.t, self.positions[k])]
            self.boxes.append(b)
        for b, r in zip(self.boxes, rec["boxes"]):
            if r["parent"] is not None:
                b.parent = self.boxes[r["parent"]]
                b.parent.children.append(b)
        for b in self.boxes:
            if b.parent:
                self._link(b)
        return self

    # ---- links --------------------------------------------------------------------------------------------------------
    def _link(self, b):
        child, parent = b.st, b.parent.st
        nx = child.nx
        ghosts = []
        for k in range(nx[2]):
            for j in range(nx[1]):
                for i in range(nx[0]):
                    ix = (i, j, k)
                    outer = any(ix[a] >= nx[a] - NG or (not child.axes[a].half and ix[a] < NG) for a in range(3))
                    sym = any(child.axes[a].half and ix[a] < NG for a in range(3))
                    if outer and not sym:
                        ghosts.append(child.index(i, j, k))
        n = len(ghosts)
        X = [a.x for a in child.axes]
        b.gh_idx = tuple(ghosts)
        b.gh_x = array("d", (X[0][p % nx[0]] for p in ghosts))
        b.gh_y = array("d", (X[1][(p // nx[0]) % nx[1]] for p in ghosts))
        b.gh_z = array("d", (X[2][p // (nx[0] * nx[1])] for p in ghosts))
        b.gh0 = array("d", [0.0]) * (n * child.nvar)
        b.gh1 = array("d", [0.0]) * (n * child.nvar)
        b.n_gh = n
        margin = 2 * NG * child.spec["h_in"]
        pnx, PX = parent.nx, [a.x for a in parent.axes]
        rest = []
        for k in range(NG, pnx[2] - NG):
            for j in range(NG, pnx[1] - NG):
                for i in range(NG, pnx[0] - NG):
                    if child.contains((PX[0][i], PX[1][j], PX[2][k]), margin):
                        rest.append(parent.index(i, j, k))
        m = len(rest)
        b.rs_idx = tuple(rest)
        b.rs_x = array("d", (PX[0][p % pnx[0]] for p in rest))
        b.rs_y = array("d", (PX[1][(p // pnx[0]) % pnx[1]] for p in rest))
        b.rs_z = array("d", (PX[2][p // (pnx[0] * pnx[1])] for p in rest))
        b.rs_out = array("d", [0.0]) * max(1, m * child.nvar)
        b.n_rs = m
        self._sample(b, b.gh0)
        b.gh1[:] = b.gh0
        child.core.set_parent_boundary(b.gh_idx, b.gh0, b.gh1, 0.0, 1.0)

    def _sample(self, b, out):
        p = b.parent.st
        p.core.symmetry(p.U)
        diagnostics.interp(p.core, p.U, p.nvar, p.par, b.gh_x, b.gh_y, b.gh_z, out)

    def _restrict(self, b):
        c, p = b.st, b.parent.st
        if b.n_rs == 0:
            return
        c.core.symmetry(c.U)
        diagnostics.interp(c.core, c.U, c.nvar, c.par, b.rs_x, b.rs_y, b.rs_z, b.rs_out)
        p.core.scatter(p.U, b.rs_idx, b.rs_out)
        p.core.symmetry(p.U)

    # ---- the recursion ------------------------------------------------------------------------------------------------
    def _advance(self, b):
        t0 = b.st.t
        for c in b.children:
            self._sample(c, c.gh0)
        b.st.step(1)
        for c in b.children:
            self._sample(c, c.gh1)
            c.st.core.set_parent_boundary(c.gh_idx, c.gh0, c.gh1, t0, b.st.t)
            for _ in range(2):
                self._advance(c)
            self._restrict(c)

    def step(self):
        roots = [b for b in self.boxes if b.parent is None]
        for r in roots:
            self._advance(r)
        self.t = roots[0].st.t
        self._read_holes()
        self._regrid()

    def _read_holes(self):
        """Each hole's place from the finest box that holds it (with the tracker's interpolation stencil, NG points,
        inside its evolved region)."""
        for k in range(len(self.holes)):
            best = None
            for b in self.boxes:
                x = b.st.holes[k].track[-1][1]
                if b.st.contains(x, margin=NG * b.st.spec["h_in"]) and (best is None or b.level > best.level):
                    best = b
            if best is not None:
                x = best.st.holes[k].track[-1][1]
                self.positions[k] = x
                for b in self.boxes:
                    b.st.holes[k].track[-1] = (b.st.holes[k].track[-1][0], x)

    # ---- moving and merging -------------------------------------------------------------------------------------------
    def _rebuild(self, old_boxes, level, center, half, hole, parent):
        new = Box(level, center, half, parent=parent, hole=hole)
        new.pad = tuple(max(ob.pad[k] for ob in old_boxes) for k in range(3))
        new.st = self._spacetime(new)
        new.st.build(initial=False)
        st = new.st
        st.t = old_boxes[0].st.t
        st.dt = old_boxes[0].st.dt
        for k, h in enumerate(st.holes):
            h.track = [(st.t, self.positions[k])]
        nx, X = st.nx, [a.x for a in st.axes]
        pts = [(X[0][p % nx[0]], X[1][(p // nx[0]) % nx[1]], X[2][p // (nx[0] * nx[1])]) for p in range(st.npt)]
        groups = [[] for _ in old_boxes] + [[]]
        for p, x in enumerate(pts):
            for g, ob in enumerate(old_boxes):
                if ob.st.contains(x, margin=NG * ob.st.spec["h_in"]):
                    groups[g].append(p)
                    break
            else:
                groups[-1].append(p)
        sources = [ob.st for ob in old_boxes] + [parent.st]
        for idx, src in zip(groups, sources):
            if not idx:
                continue
            n = len(idx)
            xs = array("d", (pts[p][0] for p in idx))
            ys = array("d", (pts[p][1] for p in idx))
            zs = array("d", (pts[p][2] for p in idx))
            out = array("d", [0.0]) * (n * st.nvar)
            src.core.symmetry(src.U)
            diagnostics.interp(src.core, src.U, src.nvar, src.par, xs, ys, zs, out)
            st.core.scatter(st.U, idx, out)
        st.core.enforce(st.U)
        st.core.symmetry(st.U)
        for ob in old_boxes:
            self.boxes.remove(ob)
            if ob.parent:
                ob.parent.children.remove(ob)
            for c in ob.children:
                c.parent = new
                new.children.append(c)
        self.boxes.append(new)
        self.boxes.sort(key=lambda b: b.level)
        parent.children.append(new)
        self._link(new)
        for c in new.children:
            self._link(c)
        return new

    def _remove(self, b):
        for c in list(b.children):
            self._remove(c)
        if b.parent and b in b.parent.children:
            b.parent.children.remove(b)
        self.boxes.remove(b)

    def _merged_holes(self):
        """After the holes met: the finest levels dropped, the listed levels' pads widened (`after_merger`)."""
        if not self.after_merger:
            return
        top = max(self.after_merger)
        for b in list(self.boxes):
            hs = self._followed(b)
            if len(hs) < 2 or b not in self.boxes:
                continue
            xs = [self.positions[k] for k in hs]
            if max(math.dist(x, xs[0]) for x in xs) > 0.3:
                continue
            if b.level > top:
                self._remove(b)
            elif b.level in self.after_merger:
                b.pad = (self.after_merger[b.level],) * 3

    def _regrid(self):
        self._merged_holes()
        changed = True
        while changed:
            changed = False
            for lev in sorted({b.level for b in self.boxes if b.level > 0}):
                bs = [b for b in self.boxes if b.level == lev]
                for i in range(len(bs)):
                    for j in range(i + 1, len(bs)):
                        if self._near(bs[i], bs[j]):
                            self._merge(bs[i], bs[j])
                            changed = True
                            break
                    if changed:
                        break
                if changed:
                    break
            if changed:
                continue
            for b in list(self.boxes):
                target = self._target(b)
                if target is None:
                    continue
                c, half = target
                if not self._inside(Box(b.level, c, half), b.parent):
                    par = b.parent
                    pt = self._target(par, force=True) if par.hole is not None and par.level > 0 else None
                    if pt is None or (tuple(pt[0]), tuple(pt[1])) == (tuple(par.center), tuple(par.half)) or not self._inside(Box(par.level, pt[0], pt[1]), par.parent):
                        continue
                    self._rebuild([par], par.level, pt[0], pt[1], par.hole, par.parent)
                    changed = True
                    break
                self._rebuild([b], b.level, c, half, b.hole, b.parent)
                changed = True
                break

    def _near(self, a, b):
        for k in range(3):
            if "xyz"[k] in self.planes:
                continue
            if abs(a.center[k] - b.center[k]) > a.half[k] + b.half[k] + self.gap:
                return False
        return True

    def _merge(self, a, b):
        lo = [min(a.center[k] - a.half[k], b.center[k] - b.half[k]) for k in range(3)]
        hi = [max(a.center[k] + a.half[k], b.center[k] + b.half[k]) for k in range(3)]
        center = tuple(0.0 if "xyz"[k] in self.planes else 0.5 * (lo[k] + hi[k]) for k in range(3))
        half = tuple(a.half[k] if "xyz"[k] in self.planes else 0.5 * (hi[k] - lo[k]) for k in range(3))
        h = self.h0 / 2 ** a.level
        center = tuple(round(c / h) * h for c in center)
        parent = a.parent
        if not self._inside(Box(a.level, center, half), parent):
            return
        follows = sorted(set(self._followed(a)) | set(self._followed(b)))
        self._rebuild([a, b], a.level, center, half, tuple(follows) if follows else None, parent)

    @staticmethod
    def _followed(b):
        """The holes a box follows: none, one (an index) or several (a merged box, a tuple)."""
        if b.hole is None:
            return ()
        return tuple(b.hole) if isinstance(b.hole, tuple) else (b.hole,)

    def _target(self, b, force=False):
        """Where a following box should be, or None if it may stay."""
        hs = self._followed(b)
        if not hs or b.level == 0:
            return None
        h = self.h0 / 2 ** b.level
        free = [a for a in range(3) if "xyz"[a] not in self.planes]
        if len(hs) == 1:
            x = self.positions[hs[0]]
            if not force and max(abs(x[a] - b.center[a]) for a in free) <= self.shift * min(b.half[a] for a in free):
                return None
            return tuple(round(x[a] / h) * h if a in free else 0.0 for a in range(3)), b.half
        xs = [self.positions[k] for k in hs]
        lo = [min(x[a] for x in xs) for a in range(3)]
        hi = [max(x[a] for x in xs) for a in range(3)]
        inner = 1.0 - self.shift
        planar = [a for a in range(3) if a not in free]
        if not force and all(b.center[a] - b.half[a] <= lo[a] - inner * b.pad[a] and hi[a] + inner * b.pad[a] <= b.center[a] + b.half[a]
               for a in free) and all(b.half[a] >= b.pad[a] for a in planar):
            return None
        center = tuple(round(0.5 * (lo[a] + hi[a]) / h) * h if a in free else 0.0 for a in range(3))
        half = tuple(math.ceil((0.5 * (hi[a] - lo[a]) + b.pad[a]) / h) * h if a in free else max(b.half[a], b.pad[a])
                     for a in range(3))
        return center, half

    # ---- running ------------------------------------------------------------------------------------------------------
    def run(self, t_end, every=1.0, watch=None):
        nxt = self.t
        while self.t < t_end - 1e-12:
            if watch and self.t >= nxt - 1e-12:
                watch(self)
                nxt += every
            self.step()
        if watch:
            watch(self)

    def finest_at(self, x):
        best = None
        for b in self.boxes:
            if b.st.contains(x, margin=2 * NG * b.st.spec["h_in"]) and (best is None or b.level > best.level):
                best = b
        return best or self.boxes[0]
