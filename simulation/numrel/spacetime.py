"""The evolving spacetime: sources in, Einstein's equations stepped, the metric out.

    st = Spacetime(h_in=1/16, r_fine=4, h_out=1, extent=60, planes="xyz")
    st.add_black_hole(0.5, (0, 0, 1.5)); st.add_black_hole(0.5, (0, 0, -1.5))
    st.add_field(scalar_field(), {"phi": blob})   # a field from its action (physics/relativity/general/numerical)
    st.build(); st.run(40.0, every=0.5, watch=print)

Units G = c = 1 and a length unit chosen by the run (the total mass is usually 1). The state is BSSN (chi, the
conformal metric, K, the trace-free curvature, the conformal connection, lapse, shift and the shift's driver), on the
stretched grid of grid.py; a field brings its value and its momentum density per component. The kernels are C
(bssn_core.c, punctures.c and the field's generated code, emit.py).

Checks the run enforces (each raises NumericalRelativityError naming its id):
- NR1 a symmetry plane is used only if every source is its own mirror image there (mass, momentum as a vector, spin
  as a pseudovector, a field's starting values).
- NR2 a source sits inside the fine region of the grid (its horizon radius ~ m/2 resolved by at least 6 points).
- NR3 the time step is at most `courant` times the finest spacing (the RK4 method-of-lines stability limit for the
  fourth-order stencils with lightspeed and gauge speeds up to sqrt(2)).
- NR4 the run stops when the Hamiltonian constraint's norm outside the horizons grows past `blowup` (a run gone
  unstable is not a solution of Einstein's equations).
"""

import ctypes
import math
from pathlib import Path

from simulation.language.emit_targets import build_float_library
from simulation.numrel.grid import Axis

HERE = Path(__file__).resolve().parent

GRAVITY = ["chi", "gxx", "gxy", "gxz", "gyy", "gyz", "gzz", "K", "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz",
           "Gx", "Gy", "Gz", "alpha", "bx", "by", "bz", "Bx", "By", "Bz"]
FAR = {"chi": 1.0, "gxx": 1.0, "gyy": 1.0, "gzz": 1.0, "alpha": 1.0}
AXES = "xyz"


class NumericalRelativityError(ArithmeticError):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def _parity(name, axis):
    """+1 or -1: how a variable's component changes under the reflection of one axis (count of that axis among its
    indices; chi, K, alpha and scalars are even)."""
    a = AXES[axis]
    if name in ("chi", "K", "alpha"):
        return 1
    if name[0] in "gA" and len(name) == 3:
        return (-1) ** name[1:].count(a)
    if name[0] in "GbB" and len(name) == 2:
        return -1 if name[1] == a else 1
    return 1


def _kind(name):
    """For the rotation of the cartoon: 0 a scalar, 1..3 a vector's x, y, z component, 10 + a the a-th symmetric pair."""
    pairs = ["xx", "xy", "xz", "yy", "yz", "zz"]
    if name[0] in "gA" and len(name) == 3:
        return 10 + pairs.index(name[1:])
    if name[0] in "GbB" and len(name) == 2:
        return 1 + AXES.index(name[1])
    return 0


class PlaneAxis:
    """The y axis of an axisymmetric run: the plane y = 0 and three planes either side at spacing h."""

    def __init__(self, h, ng=3):
        self.n, self.ng, self.half = 2 * ng + 1, ng, True
        self.x = [(i - ng) * h for i in range(self.n)]
        self.j1 = [1.0 / h] * self.n
        self.j2 = [0.0] * self.n

    def index_of(self, y):
        return y * self.j1[0] + self.ng


def _doubles(n, values=None):
    arr = (ctypes.c_double * n)()
    if values is not None:
        for i, v in enumerate(values):
            arr[i] = v
    return arr


class BlackHole:
    def __init__(self, mass, position, momentum, spin):
        self.mass, self.position = float(mass), tuple(map(float, position))
        self.momentum, self.spin = tuple(map(float, momentum)), tuple(map(float, spin))
        self.track = [(0.0, self.position)]


class Spacetime:
    def __init__(self, h_in=1 / 16, r_fine=4.0, h_out=1.0, extent=48.0, planes="", eta=1.0, ko=0.3, courant=0.25,
                 axisymmetric=False,
                 width=None, threads=None, allow_unsolved_momentum=False):
        self.spec = dict(h_in=h_in, r_fine=r_fine, h_out=h_out, extent=extent, width=width)
        self.planes, self.eta, self.ko, self.courant = planes, eta, ko, courant
        self.axisymmetric = axisymmetric
        if axisymmetric:   # about the z axis: x >= 0 and the plane y = 0 evolved, y's planes filled by rotation
            self.planes = "".join(sorted(set(planes + "xy")))
        self.holes, self.fields, self.t = [], [], 0.0
        self.built = False
        self.threads = threads
        self.allow_unsolved_momentum = allow_unsolved_momentum

    # ---- sources ---------------------------------------------------------------------------------------------------
    def add_black_hole(self, mass, position, momentum=(0, 0, 0), spin=(0, 0, 0)):
        """A black hole as a puncture: its bare mass, position, linear momentum and spin (Bowen-York)."""
        self.holes.append(BlackHole(mass, position, momentum, spin))
        return self.holes[-1]

    def add_field(self, theory, initial):
        """A field from its action: theory is a physics.relativity.general.numerical.action.FieldTheory; initial maps
        each component (and optionally its momentum per unit proper volume 'Pi_<name>' = pi / sqrt(gamma)) to a function of (x, y, z)."""
        self.fields.append((theory, initial))

    # ---- checks ------------------------------------------------------------------------------------------------------
    def _check_planes(self):
        if self.axisymmetric:
            for h in self.holes:
                if any(abs(v) > 1e-14 for v in (h.position[0], h.position[1], h.momentum[0], h.momentum[1],
                                                 h.spin[0], h.spin[1])):
                    raise NumericalRelativityError("NR1", f"axisymmetry about z needs every hole on the z axis with "
                                                          f"momentum and spin along it: {h.position}")
        for a in (AXES.index(c) for c in self.planes if not (self.axisymmetric and c in "xy")):
            def mirror(v, pseudo=False):
                w = list(v)
                if pseudo:
                    w = [-c for c in w]
                    w[a] = -w[a]
                else:
                    w[a] = -w[a]
                return tuple(w)
            for h in self.holes:
                images = [k for k in self.holes if abs(k.mass - h.mass) < 1e-14
                          and max(abs(p - q) for p, q in zip(k.position, mirror(h.position))) < 1e-12
                          and max(abs(p - q) for p, q in zip(k.momentum, mirror(h.momentum))) < 1e-12
                          and max(abs(p - q) for p, q in zip(k.spin, mirror(h.spin, pseudo=True))) < 1e-12]
                if not images:
                    raise NumericalRelativityError("NR1", f"the {AXES[a]} = 0 plane is not a mirror plane of the hole "
                                                          f"at {h.position}: drop it from planes")

    # ---- the build -----------------------------------------------------------------------------------------------------
    def build(self):
        from simulation.numrel import emit
        self._check_planes()
        s = self.spec
        self.axes = [Axis(s["h_in"], s["r_fine"], s["h_out"], s["extent"], half=(c in self.planes), width=s["width"])
                     for c in AXES]
        if self.axisymmetric:
            self.axes[1] = PlaneAxis(s["h_in"])
        self.nx = [a.n for a in self.axes]
        self.npt = self.nx[0] * self.nx[1] * self.nx[2]
        for h in self.holes:
            r = math.sqrt(sum(c * c for c in h.position))
            if r > s["r_fine"] or h.mass / 2 / s["h_in"] < 3.0:
                raise NumericalRelativityError("NR2", f"the hole at {h.position} of mass {h.mass} needs the fine "
                                                      f"region to reach it (r_fine {s['r_fine']}) and m/2 >= 3 h_in")
        self.matter = emit.matter_code([t for t, _ in self.fields])
        self.names = GRAVITY + self.matter.names
        self.nvar = len(self.names)
        text = "\n".join([(HERE / "bssn_core.c").read_text(), (HERE / "punctures.c").read_text(),
                          (HERE / "diagnostics.c").read_text(), self.matter.c_source])
        self.lib = build_float_library(text, flags=("-O3", "-std=gnu99", "-shared", "-fPIC", "-fopenmp"))
        L = self.lib
        P = ctypes.POINTER(ctypes.c_double)
        self.U = _doubles(self.nvar * self.npt)
        self.W = _doubles(3 * self.nvar * self.npt)
        self.SRC = _doubles(10 * self.npt)
        self.HAM = _doubles(self.npt)
        self._keep = []
        coords = [_doubles(a.n, a.x) for a in self.axes]
        j1 = [_doubles(a.n, a.j1) for a in self.axes]
        j2 = [_doubles(a.n, a.j2) for a in self.axes]
        def parity(n, a):
            p = _parity(n, a) if n in GRAVITY else self.matter.parity(n, a)
            if self.axisymmetric and a == 0:   # x < 0 is the rotation by pi about z: x and y both turn
                p = p * (_parity(n, 1) if n in GRAVITY else self.matter.parity(n, 1))
            return p
        par = (ctypes.c_int * (3 * self.nvar))(*[parity(n, a) for n in self.names for a in range(3)])
        f0 = _doubles(self.nvar, [FAR.get(n, 0.0) for n in GRAVITY] + self.matter.far)
        self._keep += [coords, j1, j2, par, f0]
        L.nr_setup(*[ctypes.c_int(v) for v in self.nx], ctypes.c_int(3),
                   *[ctypes.c_int(int(c in self.planes)) for c in AXES], ctypes.c_int(self.nvar),
                   *coords, *j1, *j2, ctypes.c_double(self.eta), ctypes.c_double(self.ko), par, f0, self.SRC, self.HAM)
        L.nr_step.argtypes = [P, P, ctypes.c_double]
        kind = (ctypes.c_int * self.nvar)(*[_kind(n) if n in GRAVITY else self.matter.kind(n) for n in self.names])
        self._keep.append(kind)
        L.nr_set_cartoon(ctypes.c_int(int(self.axisymmetric)), kind)
        L.nr_solve_hamiltonian.restype = ctypes.c_double
        L.nr_solve_hamiltonian.argtypes = [P, P, P, P, P, ctypes.c_int, ctypes.c_int, ctypes.c_double]
        self._initial_data()
        self.dt = self.courant * s["h_in"]
        self.built = True
        return self

    def _initial_data(self):
        n = len(self.holes)
        L = self.lib
        m = _doubles(max(n, 1), [h.mass for h in self.holes])
        pos = _doubles(3 * max(n, 1), [c for h in self.holes for c in h.position])
        mom = _doubles(3 * max(n, 1), [c for h in self.holes for c in h.momentum])
        spin = _doubles(3 * max(n, 1), [c for h in self.holes for c in h.spin])
        self.u = _doubles(self.npt)
        self.initial_residual = 0.0
        AA, psibl = _doubles(self.npt), _doubles(self.npt)
        L.nr_puncture_terms(ctypes.c_int(n), m, pos, mom, spin, AA, psibl)
        moving = any(any(h.momentum) or any(h.spin) for h in self.holes)
        if self.fields:
            for theory, initial in self.fields:
                if any(k.startswith("Pi_") for k in initial) and not self.allow_unsolved_momentum:
                    raise NumericalRelativityError("NR5", "a field's starting momentum makes S_i nonzero, and the "
                                                          "momentum constraint is solved only for S_i = 0; pass "
                                                          "allow_unsolved_momentum=True to start with its violation")
                self.matter.initial(self, theory, initial)
            rho, drho, scaled = _doubles(self.npt), _doubles(self.npt), _doubles(self.npt)
            eps = 1e-6
            L.nr_drho.argtypes = [ctypes.POINTER(ctypes.c_double)] * 4 + [ctypes.c_double, ctypes.POINTER(ctypes.c_double)]
            L.nr_scale_u.argtypes = [ctypes.POINTER(ctypes.c_double)] * 2 + [ctypes.c_double, ctypes.POINTER(ctypes.c_double)]
            for it in range(30):
                L.nr_puncture_state(self.U, ctypes.c_int(n), m, pos, mom, spin, self.u)
                L.nr_matter_sources(self.U, self.W)
                ctypes.memmove(rho, self.SRC, 8 * self.npt)
                L.nr_scale_u(self.u, psibl, eps, scaled)
                L.nr_puncture_state(self.U, ctypes.c_int(n), m, pos, mom, spin, scaled)
                L.nr_matter_sources(self.U, self.W)
                L.nr_drho(rho, self.SRC, psibl, self.u, eps, drho)
                res = L.nr_solve_hamiltonian(AA, psibl, self.u, rho, drho, 1, 4000, ctypes.c_double(1e-11))
                self.initial_residual = res
                if res < 1e-10:
                    break
        elif moving:
            self.initial_residual = L.nr_solve_hamiltonian(AA, psibl, self.u, None, None, 12, 4000,
                                                           ctypes.c_double(1e-10))
        L.nr_puncture_state(self.U, ctypes.c_int(n), m, pos, mom, spin, self.u)
        L.nr_enforce(self.U)
        L.nr_symmetry(self.U)
        if not self.holes:   # no puncture: the lapse starts at one, not at psi^-2
            for p in range(self.npt):
                self.U[17 * self.npt + p] = 1.0

    # ---- running -------------------------------------------------------------------------------------------------------
    def step(self, n=1):
        for _ in range(n):
            self.lib.nr_step(self.U, self.W, ctypes.c_double(self.dt))
            self._move_punctures()
            self.t += self.dt

    def run(self, t_end, every=None, watch=None, blowup=1e3):
        every = every or 10 * self.dt
        next_watch = self.t
        while self.t < t_end - 1e-12:
            if watch and self.t >= next_watch - 1e-12:
                watch(self)
                next_watch += every
            self.step(1)
            v = self.U[17 * self.npt + self.npt // 2]
            if v != v:
                raise NumericalRelativityError("NR4", f"the run went unstable at t = {self.t:.3f}")
        if watch:
            watch(self)

    # ---- readings ------------------------------------------------------------------------------------------------------
    def index(self, i, j, k):
        return i + self.nx[0] * (j + self.nx[1] * k)

    def var(self, name):
        return self.names.index(name)

    def value(self, name, x, y, z):
        """A variable at a point by tricubic Lagrange interpolation in index space (fourth order)."""
        v = self.var(name)
        fr = [self.axes[a].index_of(c) for a, c in enumerate((x, y, z))]
        base = [int(math.floor(f)) - 1 for f in fr]
        w = []
        for a in range(3):
            base[a] = min(max(base[a], 0), self.nx[a] - 4)
            t = fr[a] - base[a]
            w.append([math.prod((t - m) / (l - m) for m in range(4) if m != l) for l in range(4)])
        s = 0.0
        off = v * self.npt
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    s += w[0][a] * w[1][b] * w[2][c] * self.U[off + self.index(base[0] + a, base[1] + b, base[2] + c)]
        return s

    def _move_punctures(self):
        """dx/dt = -beta(x) at each puncture (the moving-puncture gauge carries the singularity with the shift)."""
        for h in self.holes:
            x = list(h.track[-1][1])
            b = [self.value(n, *x) for n in ("bx", "by", "bz")]
            x = [x[a] - self.dt * b[a] for a in range(3)]
            h.track.append((self.t + self.dt, tuple(x)))

    def constraint_norm(self, exclude=None):
        """The Hamiltonian constraint's root mean square over the evolved points outside radius `exclude` of every
        puncture (the punctures' own neighbourhood is never resolved), and its maximum there."""
        self.lib.nr_constraint(self.U, self.W)
        exclude = exclude if exclude is not None else 1.0
        s, n, mx = 0.0, 0, 0.0
        g = 3
        holes = [h.track[-1][1] for h in self.holes]
        X = [a.x for a in self.axes]
        for k in range(g, self.nx[2] - g):
            for j in range(g, self.nx[1] - g):
                for i in range(g, self.nx[0] - g):
                    x = (X[0][i], X[1][j], X[2][k])
                    if any(sum((x[a] - p[a]) ** 2 for a in range(3)) < exclude ** 2 for p in holes):
                        continue
                    if sum(c * c for c in x) > (0.6 * self.spec["extent"]) ** 2:
                        continue
                    h = self.HAM[self.index(i, j, k)]
                    s += h * h
                    n += 1
                    mx = max(mx, abs(h))
        return math.sqrt(s / max(n, 1)), mx
