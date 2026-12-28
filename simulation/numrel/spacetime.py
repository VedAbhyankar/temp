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
import os
from pathlib import Path

from simulation.solvers.codegen import build_float_library
from simulation.numrel.grid import Axis

HERE = Path(__file__).resolve().parent

GRAVITY = ["chi", "gxx", "gxy", "gxz", "gyy", "gyz", "gzz", "K", "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz",
           "Gx", "Gy", "Gz", "alpha", "bx", "by", "bz", "Bx", "By", "Bz"]
FAR = {"chi": 1.0, "gxx": 1.0, "gyy": 1.0, "gzz": 1.0, "alpha": 1.0}
AXES = "xyz"
FLUID = ["D", "Sx", "Sy", "Sz", "tau"]   # a perfect fluid's conserved variables, each times sqrt(gamma) (hydro.c)
NG = 4   # ghost points per face: the fields' second derivatives are D1 applied twice, reaching four points out


class NumericalRelativityError(ArithmeticError):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def _parity(name, axis):
    """+1 or -1: how a variable's component changes under the reflection of one axis (count of that axis among its
    indices; chi, K, alpha and scalars are even)."""
    a = AXES[axis]
    if name in FLUID:
        return -1 if name == "S" + a else 1
    if name in ("chi", "K", "alpha"):
        return 1
    if name[0] in "gA" and len(name) == 3:
        return (-1) ** name[1:].count(a)
    if name[0] in "GbB" and len(name) == 2:
        return -1 if name[1] == a else 1
    return 1


def _kind(name):
    """For the rotation of the cartoon: 0 a scalar, 1..3 a vector's x, y, z component, 10 + a the a-th symmetric pair."""
    if name in FLUID:
        return 1 + AXES.index(name[1]) if name[0] == "S" else 0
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

    def lo(self):
        return self.x[0]

    def hi(self):
        return self.x[-1]


def _doubles(n, values=None):
    arr = (ctypes.c_double * n)()
    if values is not None:
        for i, v in enumerate(values):
            arr[i] = v
    return arr


class BlackHole:
    def __init__(self, mass, position, momentum, spin, charge=0.0):
        self.mass, self.position, self.charge = float(mass), tuple(map(float, position)), float(charge)
        self.momentum, self.spin = tuple(map(float, momentum)), tuple(map(float, spin))
        self.track = [(0.0, self.position)]


class Spacetime:
    def __init__(self, h_in=1 / 16, r_fine=4.0, h_out=1.0, extent=48.0, planes="", eta=1.0, ko=0.3, courant=0.25,
                 axisymmetric=False,
                 width=None, threads=None, allow_unsolved_momentum=False, gravity=True, center=(0.0, 0.0, 0.0),
                 private_library=False, excise=None):
        self.spec = dict(h_in=h_in, r_fine=r_fine, h_out=h_out, extent=extent, width=width)
        self.planes, self.eta, self.ko, self.courant = planes, eta, ko, courant
        self.axisymmetric = axisymmetric
        if axisymmetric:   # about the z axis: x >= 0 and the plane y = 0 evolved, y's planes filled by rotation
            self.planes = "".join(sorted(set(planes + "xy")))
        self.holes, self.fields, self.bodies, self.t = [], [], [], 0.0
        self.fluid = None
        self.built = False
        self.threads = threads
        self.allow_unsolved_momentum = allow_unsolved_momentum
        self.center, self.private_library = tuple(center), private_library
        self.excise = excise     # the fields' excision lapse (None: 0.1 with a charged hole, else none)
        self.gravity = gravity   # False: the metric is held at its starting slice (fields on a fixed background)

    # ---- sources ---------------------------------------------------------------------------------------------------
    def add_black_hole(self, mass, position, momentum=(0, 0, 0), spin=(0, 0, 0), charge=0.0):
        """A black hole as a puncture: its bare mass, position, linear momentum and spin (Bowen-York), and its electric
        charge Q (Reissner-Nordstrom's, geometric units: |Q| = M is extremal). A charged hole brings Maxwell's field
        with it: its Coulomb field on the slice, evolved with the geometry (the world's own electromagnetism theory if
        it has one, else one added in the temporal gauge), the fields excised where the lapse falls below `excise`. A single charged hole of bare mass m has ADM mass
        sqrt(m^2 + Q^2)."""
        self.holes.append(BlackHole(mass, position, momentum, spin, charge))
        return self.holes[-1]

    def add_body(self, mass, position, momentum=(0, 0, 0), charge=0.0, radius=0.5):
        """A point body: rest mass, charge, position and kinetic momentum pi_i = m u_i, spread over a kernel of coordinate radius `radius` on the grid. It
        moves by its action's Hamilton equations, feels the metric and the gauge field, and sources both."""
        self.bodies.append({"mass": float(mass), "charge": float(charge), "position": tuple(map(float, position)),
                            "momentum": tuple(map(float, momentum)), "radius": float(radius)})
        return self.bodies[-1]

    def add_fluid(self, initial, gamma=2.0, rho_atm=1e-10, k_atm=100.0, metric=None):
        """A perfect fluid with the ideal-gas law p = (gamma - 1) rho eps: initial(x, y, z) -> (rho, v^x, v^y, v^z, p),
        the rest-mass density, the Eulerian velocity and the pressure. metric(x, y, z) -> (psi, alpha), optional: a
        conformally flat starting slice gamma_ij = psi^4 delta_ij with lapse alpha that already solves the
        constraints for this fluid (a TOV star's); without it the slice is flat (no gravity) or solved for the
        fluid's energy density (gravity on, the fluid at rest). The atmosphere: rho_atm with p = k_atm rho_atm^gamma."""
        self.fluid = {"initial": initial, "gamma": float(gamma), "rho_atm": float(rho_atm), "k_atm": float(k_atm),
                      "metric": metric}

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
    def build(self, initial=True):
        """Compile, allocate and set the starting data (initial=False: leave the state at zero for the caller to fill,
        as a mesh-refinement box rebuilt from its old self does)."""
        from simulation.numrel import emit
        self._check_planes()
        s = self.spec
        self.axes = [Axis(s["h_in"], s["r_fine"], s["h_out"], s["extent"][a] if isinstance(s["extent"], tuple)
                          else s["extent"], half=(c in self.planes), width=s["width"], ng=NG, center=self.center[a])
                     for a, c in enumerate(AXES)]
        if self.axisymmetric:
            self.axes[1] = PlaneAxis(s["h_in"], ng=NG)
        self.nx = [a.n for a in self.axes]
        self.npt = self.nx[0] * self.nx[1] * self.nx[2]
        for h in self.holes:
            r = math.sqrt(sum(c * c for c in h.position))
            if not self.private_library and (r > s["r_fine"] or h.mass / 2 / s["h_in"] < 3.0):
                raise NumericalRelativityError("NR2", f"the hole at {h.position} of mass {h.mass} needs the fine "
                                                      f"region to reach it (r_fine {s['r_fine']}) and m/2 >= 3 h_in")
        self._maxwell = None
        if any(h.charge for h in self.holes):
            self._maxwell = self._maxwell_theory()
        if self.excise is None:
            self.excise = 0.1 if self._maxwell is not None else 0.0
        self.matter = emit.matter_code([t for t, _ in self.fields])
        self.names = GRAVITY + self.matter.names + (FLUID if self.fluid else [])
        self.nvar = len(self.names)
        text = "\n".join([(HERE / "bssn_core.c").read_text(), (HERE / "punctures.c").read_text(),
                          (HERE / "diagnostics.c").read_text(), (HERE / "particles.c").read_text(),
                          (HERE / "hydro.c").read_text(),
                          self.matter.c_source])
        self.lib = build_float_library(text, flags=("-O3", "-std=gnu99", "-shared", "-fPIC", "-fopenmp"))
        if self.private_library:   # a mesh-refinement level: its own copy, so its grid globals are its own
            import shutil
            import tempfile
            path = Path(tempfile.mkdtemp(prefix="numrel_level_")) / "level.so"
            shutil.copy(self.lib._name, path)
            self.lib = ctypes.CDLL(str(path))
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
            p = _parity(n, a) if n in GRAVITY or n in FLUID else self.matter.parity(n, a)
            if self.axisymmetric and a == 0:   # x < 0 is the rotation by pi about z: x and y both turn
                p = p * (_parity(n, 1) if n in GRAVITY or n in FLUID else self.matter.parity(n, 1))
            return p
        par = (ctypes.c_int * (3 * self.nvar))(*[parity(n, a) for n in self.names for a in range(3)])
        f0 = _doubles(self.nvar, [FAR.get(n, 0.0) for n in GRAVITY] + self.matter.far + ([0.0] * 5 if self.fluid else []))
        self._keep += [coords, j1, j2, par, f0]
        L.nr_setup(*[ctypes.c_int(v) for v in self.nx], ctypes.c_int(NG),
                   *[ctypes.c_int(int(c in self.planes)) for c in AXES], ctypes.c_int(self.nvar),
                   *coords, *j1, *j2, ctypes.c_double(self.eta), ctypes.c_double(self.ko), par, f0, self.SRC, self.HAM)
        L.nr_step.argtypes = [P, P, ctypes.c_double]
        kind = (ctypes.c_int * self.nvar)(*[_kind(n) if n in GRAVITY or n in FLUID else self.matter.kind(n)
                                            for n in self.names])
        L.nr_set_fluid.argtypes = [ctypes.c_int] + [ctypes.c_double] * 3
        if self.fluid:
            fl = self.fluid
            L.nr_set_fluid(self.names.index("D"), fl["gamma"], fl["rho_atm"], fl["k_atm"])
        else:
            L.nr_set_fluid(-1, 2.0, 1e-10, 100.0)
        self._keep.append(kind)
        L.nr_set_cartoon(ctypes.c_int(int(self.axisymmetric)), kind)
        L.nr_set_gravity(ctypes.c_int(int(self.gravity)))
        L.nr_set_excision.argtypes = [ctypes.c_double]
        L.nr_set_excision(self.excise)
        if not self.gravity and self.holes:
            raise NumericalRelativityError("NR6", "a fixed background is flat space here: a puncture's starting slice is "
                                                  "not static in these coordinates, so holding it fixed is not a "
                                                  "solution; keep gravity on with black holes")
        L.nr_solve_hamiltonian.restype = ctypes.c_double
        L.nr_solve_hamiltonian.argtypes = [P, P, P, P, P, ctypes.c_int, ctypes.c_int, ctypes.c_double]
        nb = len(self.bodies)
        self.PS = _doubles(max(1, 6 * nb), [c for b in self.bodies for c in b["position"] + b["momentum"]])
        self.PQ = _doubles(max(1, nb), [b["charge"] for b in self.bodies])
        self.PM = _doubles(max(1, nb), [b["mass"] for b in self.bodies])
        self.PR = _doubles(max(1, nb), [b["radius"] for b in self.bodies])
        self.EXT = _doubles(4 * self.npt)
        aidx = [self.names.index(n) if n in self.names else -1 for n in ("A_x", "A_y", "A_z")]
        vidx = [-1, -1, -1]
        for theory, _ in self.fields:
            for j, n in enumerate(("A_x", "A_y", "A_z")):
                if n in theory.dynamical and theory.route != "hamiltonian":
                    vidx[j] = self.matter.voff[theory.name] + theory.dynamical.index(n)
        L.nr_set_particles(ctypes.c_int(nb), self.PS, self.PQ, self.PM, self.PR, *[ctypes.c_int(i) for i in aidx],
                           self.EXT, *[ctypes.c_int(i) for i in vidx])
        L.nr_set_potential_index(ctypes.c_int(self.names.index("A_t") if "A_t" in self.names else -1))
        for b in self.bodies:
            if b["radius"] < 2.5 * s["h_in"]:
                raise NumericalRelativityError("NR7", f"a body's kernel radius {b['radius']} must span at least 2.5 grid "
                                                      f"spacings ({2.5 * s['h_in']}) to be resolved")
            for a, c in enumerate(AXES):   # a kernel cut by a mirror plane would lose its image's share
                if c in self.planes and not (self.axisymmetric and c in "xy") and abs(b["position"][a]) < b["radius"]:
                    raise NumericalRelativityError("NR1", f"a body's kernel (radius {b['radius']}) crosses the {c} = 0 "
                                                          f"mirror plane: keep it at least its radius away")
            if self.axisymmetric and (abs(b["position"][0]) > 1e-14 or abs(b["position"][1]) > 1e-14
                                      or abs(b["momentum"][0]) > 1e-14 or abs(b["momentum"][1]) > 1e-14):
                raise NumericalRelativityError("NR1", "axisymmetry needs every body on the z axis moving along it")
        self.u_source = getattr(self, "u_source", None)
        if initial:
            self._initial_data()
        self.dt = self.courant * s["h_in"]
        self.built = True
        return self

    def _maxwell_theory(self):
        """The theory whose field a charged hole carries: the world's own Maxwell field (A_x, A_y, A_z among its
        components), or a new one in the temporal gauge. The holes' field starts with A_mu = 0 and the momenta of
        E^i. Measured on one hole (m = 1, Q = 0.6, spacing 1/16): without excision both gauges went unstable at the
        puncture (temporal t = 3.0, Lorenz t = 0.5); with the fields excised where alpha < 0.1 the temporal gauge ran
        to t = 15 (M_irr within 0.1 %, the Gauss flux at r = 4 within 0.6 %) and the Lorenz gauge to t = 6.1, so
        the temporal gauge is the one added."""
        for theory, _ in self.fields:
            if {"A_x", "A_y", "A_z"} <= set(theory.components):
                return theory
        from physics.relativity.general.numerical import theories
        theory = theories.electromagnetism()
        self.fields.append((theory, {}))
        return theory

    def _charge_field(self, base=None):
        """Write the charged holes' Coulomb field E^i = psi^-6 Et^i to the Maxwell momenta (punctures.c,
        nr_charged_field), psi read from the slice as it stands."""
        if self._maxwell is None:
            return
        n = len(self.holes)
        q = _doubles(n, [h.charge for h in self.holes])
        pos = _doubles(3 * n, [c for h in self.holes for c in h.position])
        i0 = self.matter.var_index(self._maxwell, "Pi_A_x")
        P = ctypes.POINTER(ctypes.c_double)
        self.lib.nr_charged_field.argtypes = [P, ctypes.c_int, P, P, ctypes.c_int, P]
        self.lib.nr_charged_field(self.U, ctypes.c_int(n), q, pos, ctypes.c_int(i0), base)

    def _fluid_initial(self):
        """The fluid's conserved variables from its primitives on the slice as it stands (sqrt(gamma) D, S_j, tau)."""
        fl = self.fluid
        X = [a.x for a in self.axes]
        o = self.names.index("D") * self.npt
        gam = fl["gamma"]
        for k in range(self.nx[2]):
            for j in range(self.nx[1]):
                for i in range(self.nx[0]):
                    p = self.index(i, j, k)
                    rho, vx, vy, vz, P = fl["initial"](X[0][i], X[1][j], X[2][k])
                    if rho < fl["rho_atm"]:
                        rho, vx, vy, vz, P = fl["rho_atm"], 0.0, 0.0, 0.0, fl["k_atm"] * fl["rho_atm"] ** gam
                    chi = self.U[p]
                    g = [self.U[(1 + a) * self.npt + p] / chi for a in range(6)]   # gamma_ij = gt_ij / chi
                    gm = [[g[0], g[1], g[2]], [g[1], g[3], g[4]], [g[2], g[4], g[5]]]
                    det = (gm[0][0] * (gm[1][1] * gm[2][2] - gm[1][2] ** 2) - gm[0][1] * (gm[0][1] * gm[2][2] - gm[1][2] * gm[0][2])
                           + gm[0][2] * (gm[0][1] * gm[1][2] - gm[1][1] * gm[0][2]))
                    sg = math.sqrt(det)
                    v = (vx, vy, vz)
                    vd = [sum(gm[a][b] * v[b] for b in range(3)) for a in range(3)]
                    v2 = sum(vd[a] * v[a] for a in range(3))
                    W = 1.0 / math.sqrt(1.0 - v2)
                    eps = P / ((gam - 1.0) * rho)
                    h = 1.0 + eps + P / rho
                    D = rho * W
                    self.U[o + p] = sg * D
                    for a in range(3):
                        self.U[o + (1 + a) * self.npt + p] = sg * rho * h * W * W * vd[a]
                    self.U[o + 4 * self.npt + p] = sg * (rho * h * W * W - P - D)

    def _metric_initial(self, metric):
        """A conformally flat slice gamma_ij = psi^4 delta_ij, K_ij = 0, with lapse alpha, from metric(x, y, z)."""
        X = [a.x for a in self.axes]
        for k in range(self.nx[2]):
            for j in range(self.nx[1]):
                for i in range(self.nx[0]):
                    p = self.index(i, j, k)
                    psi, alpha = metric(X[0][i], X[1][j], X[2][k])
                    for v in range(len(GRAVITY)):
                        self.U[v * self.npt + p] = 0.0
                    self.U[p] = psi ** -4
                    for v in ("gxx", "gyy", "gzz"):
                        self.U[GRAVITY.index(v) * self.npt + p] = 1.0
                    self.U[GRAVITY.index("alpha") * self.npt + p] = alpha

    def _initial_data(self):
        if self.fluid and (self.fluid["metric"] or not self.gravity):
            if self.holes or self.fields or self.bodies:
                raise NumericalRelativityError("NR8", "a fluid with a given starting metric is alone on its slice here: "
                                                      "add the other sources to a slice solved for all of them")
            self._metric_initial(self.fluid["metric"] or (lambda x, y, z: (1.0, 1.0)))
            self._fluid_initial()
            self.u = _doubles(self.npt)
            self.initial_residual = 0.0
            self.lib.nr_enforce(self.U)
            self.lib.nr_symmetry(self.U)
            return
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
        base = None   # the Maxwell momenta the world set itself, under the charged holes' field
        moving = any(any(h.momentum) or any(h.spin) for h in self.holes)
        if self.fields and not self.gravity:   # flat space: no gravitational constraint to solve
            for theory, initial in self.fields:
                self.matter.initial(self, theory, initial)
        elif (self.fields or self.fluid) and self.u_source is None:
            for theory, initial in self.fields:
                if any(k.startswith("Pi_") for k in initial) and not self.allow_unsolved_momentum:
                    raise NumericalRelativityError("NR5", "a field's starting momentum makes S_i nonzero, and the "
                                                          "momentum constraint is solved only for S_i = 0; pass "
                                                          "allow_unsolved_momentum=True to start with its violation")
                self.matter.initial(self, theory, initial)
            base = None
            if self._maxwell is not None:   # the momenta the world set, kept under the holes' field
                i0 = self.matter.var_index(self._maxwell, "Pi_A_x") * self.npt
                base = _doubles(3 * self.npt, self.U[i0:i0 + 3 * self.npt])
            rho, drho, scaled = _doubles(self.npt), _doubles(self.npt), _doubles(self.npt)
            eps = 1e-6
            L.nr_drho.argtypes = [ctypes.POINTER(ctypes.c_double)] * 4 + [ctypes.c_double, ctypes.POINTER(ctypes.c_double)]
            L.nr_scale_u.argtypes = [ctypes.POINTER(ctypes.c_double)] * 2 + [ctypes.c_double, ctypes.POINTER(ctypes.c_double)]
            for it in range(30):
                L.nr_puncture_state(self.U, ctypes.c_int(n), m, pos, mom, spin, self.u)
                self._charge_field(base)
                if self.fluid:   # the primitives held, the conserved variables rewritten on this pass's slice
                    self._fluid_initial()
                L.nr_matter_sources(self.U, self.W)
                ctypes.memmove(rho, self.SRC, 8 * self.npt)
                L.nr_scale_u(self.u, psibl, eps, scaled)
                L.nr_puncture_state(self.U, ctypes.c_int(n), m, pos, mom, spin, scaled)
                self._charge_field(base)
                if self.fluid:
                    self._fluid_initial()
                L.nr_matter_sources(self.U, self.W)
                L.nr_drho(rho, self.SRC, psibl, self.u, eps, drho)
                res = L.nr_solve_hamiltonian(AA, psibl, self.u, rho, drho, 1, 4000, ctypes.c_double(1e-11))
                self.initial_residual = res
                if os.environ.get("NR_VERBOSE"):
                    print(f"constraint solve pass {it}: residual {res:.3e}", flush=True)
                if res < 1e-10:
                    break
        elif (moving or self.fields) and self.u_source is not None:   # u solved on another grid (a box's): interpolated
            for theory, initial in self.fields:
                self.matter.initial(self, theory, initial)
            src_lib, src_u, src_par = self.u_source[:3]
            reach = self.u_source[3] if len(self.u_source) > 3 else None
            X = [a.x for a in self.axes]
            nx = self.nx
            pts = [(X[0][p % nx[0]], X[1][(p // nx[0]) % nx[1]], X[2][p // (nx[0] * nx[1])]) for p in range(self.npt)]
            if self.axisymmetric:   # u is a scalar: read at the point turned into the plane y = 0
                pts = [(math.hypot(q[0], q[1]), 0.0, q[2]) for q in pts]
            scale = [1.0] * self.npt
            if reach:   # past the solve's grid u falls off as 1 / r (its monopole): read on the grid's edge, scaled
                for p, q in enumerate(pts):
                    edge = max(abs(c) for c in q)
                    if edge > reach:
                        scale[p] = reach / edge
                        pts[p] = tuple(c * reach / edge for c in q)
            xs = _doubles(self.npt, [q[0] for q in pts])
            ys = _doubles(self.npt, [q[1] for q in pts])
            zs = _doubles(self.npt, [q[2] for q in pts])
            src_lib.nr_interp(src_u, ctypes.c_int(1), src_par, ctypes.c_long(self.npt), xs, ys, zs, self.u)
            for p in range(self.npt):
                self.u[p] *= scale[p]
        elif moving:
            self.initial_residual = L.nr_solve_hamiltonian(AA, psibl, self.u, None, None, 12, 4000,
                                                           ctypes.c_double(1e-10))
        L.nr_puncture_state(self.U, ctypes.c_int(n), m, pos, mom, spin, self.u)
        if self.fields and self.gravity and self._maxwell is not None:
            self._charge_field(base)
        if self.fluid and self.gravity:
            self._fluid_initial()
        L.nr_enforce(self.U)
        L.nr_symmetry(self.U)
        if not self.holes:   # no puncture: the lapse starts at one, not at psi^-2
            for p in range(self.npt):
                self.U[17 * self.npt + p] = 1.0

    # ---- gauge constraints (Gauss's law) -------------------------------------------------------------------------------
    def diagnostics(self):
        """Per gauge-fixed component of each theory: (constraint, source) arrays, the constraint per unit proper volume
        (Gauss's law: its residual) and the source (the charge density, dL/dA_t per unit proper volume)."""
        nd = len(self.matter.diag_names)
        out = _doubles(max(1, 2 * nd) * self.npt)
        self.lib.matter_diag(self.U, out)
        return {name: (out[2 * k * self.npt:(2 * k + 1) * self.npt], out[(2 * k + 1) * self.npt:(2 * k + 2) * self.npt])
                for k, name in enumerate(self.matter.diag_names)}

    def solve_gauss(self, theory, gauge="A_t", momenta=("Pi_A_x", "Pi_A_y", "Pi_A_z")):
        """Make the starting slice satisfy a gauge field's constraint: with the field's momentum Pi = grad Phi added,
        the constraint C changes by kappa lap Phi on a flat slice (kappa read off from a test potential: +1 or -1 for
        Maxwell's field), so Phi solves lap Phi = -C0 / kappa (C0 the constraint as the slice stands). Exact on flat
        space; on a curved slice the residual is the curvature's (reported). Returns the constraint's max before and after."""
        L = self.lib
        P = ctypes.POINTER(ctypes.c_double)
        L.nr_poisson.restype = ctypes.c_double
        L.nr_poisson.argtypes = [P, P, ctypes.c_int]
        name = (theory.name, gauge)
        idx = [self.matter.var_index(theory, m) for m in momenta]

        def constraint():
            return self.diagnostics()[name][0]

        def interior(fn):
            g = NG
            vals = []
            for k in range(g, self.nx[2] - g):
                for j in range(g, self.nx[1] - g):
                    for i in range(g, self.nx[0] - g):
                        vals.append(fn(self.index(i, j, k)))
            return vals
        C0 = constraint()
        before = max(abs(c) for c in interior(lambda p: C0[p]))
        saved = [self.U[i * self.npt:(i + 1) * self.npt] for i in idx]
        # kappa from a test potential Phi = exp(-r^2/s): lap Phi = Phi (4 r^2 / s^2 - 6 / s)
        sc = 4.0 * max(self.spec["h_in"], 0.25) ** 2 * 16
        test = _doubles(self.npt)
        X = [a.x for a in self.axes]
        for k in range(self.nx[2]):
            for j in range(self.nx[1]):
                for i in range(self.nx[0]):
                    r2 = X[0][i] ** 2 + X[1][j] ** 2 + X[2][k] ** 2
                    test[self.index(i, j, k)] = __import__("math").exp(-r2 / sc)
        gx, gy, gz = _doubles(self.npt), _doubles(self.npt), _doubles(self.npt)
        L.nr_gradient(test, gx, gy, gz)
        for i, g in zip(idx, (gx, gy, gz)):
            for p in range(self.npt):
                self.U[i * self.npt + p] += g[p]
        C1 = constraint()
        p0 = min(range(self.npt), key=lambda p: abs(X[0][p % self.nx[0]]) + abs(X[2][p // (self.nx[0] * self.nx[1])])
                 + abs(X[1][(p // self.nx[0]) % self.nx[1]]))
        lap0 = test[p0] * (-6.0 / sc)
        kappa = (C1[p0] - C0[p0]) / lap0
        kappa = 1.0 if kappa > 0 else -1.0
        for i, sv in zip(idx, saved):
            for p in range(self.npt):
                self.U[i * self.npt + p] = sv[p]
        rhs = _doubles(self.npt, [-c / kappa for c in C0])
        phi = _doubles(self.npt)
        self.gauss_residual = L.nr_poisson(rhs, phi, ctypes.c_int(20000))
        L.nr_gradient(phi, gx, gy, gz)
        for i, g in zip(idx, (gx, gy, gz)):
            for p in range(self.npt):
                self.U[i * self.npt + p] += g[p]
        L.nr_symmetry(self.U)
        C2 = constraint()
        after = max(abs(c) for c in interior(lambda p: C2[p]))
        if after > before:   # the test's sign read wrong: the other sign is the solution (the problem is linear)
            for i, g in zip(idx, (gx, gy, gz)):
                for p in range(self.npt):
                    self.U[i * self.npt + p] -= 2 * g[p]
            L.nr_symmetry(self.U)
            C2 = constraint()
            after = max(abs(c) for c in interior(lambda p: C2[p]))
        self.potential = phi
        return before, after

    def solve_static(self, theory, component="A_t", passes=4):
        """Set a component to the static solution of its own equation with every velocity zero: the momentum's
        right-hand side R is affine in the component's value, R = R0 + kappa lap(value) on a flat slice (kappa read
        from a test function), so the value solves lap = -R0 / kappa (the Coulomb potential of the charges for
        Maxwell's A_t in the Lorenz gauge). Returns R's max before and after."""
        L = self.lib
        P = ctypes.POINTER(ctypes.c_double)
        L.nr_poisson.restype = ctypes.c_double
        L.nr_poisson.argtypes = [P, P, ctypes.c_int]
        vi = self.matter.var_index(theory, component)
        pi = self.matter.var_index(theory, "Pi_" + component)

        def rate():
            L.matter_rest(self.U)                    # every velocity zero: the momenta at their resting values
            self.lib.nr_constraint(self.U, self.W)   # the full right-hand side into W
            return self.W[pi * self.npt:(pi + 1) * self.npt]
        g = NG
        inner = [self.index(i, j, k) for k in range(g, self.nx[2] - g) for j in range(g, self.nx[1] - g)
                 for i in range(g, self.nx[0] - g)]
        if self.axisymmetric:
            inner = [p for p in inner if (p // self.nx[0]) % self.nx[1] == self.nx[1] // 2]
        R0 = rate()
        before = max(abs(R0[p]) for p in inner)
        import math as _m
        sc = 16.0
        X = [a.x for a in self.axes]
        saved = self.U[vi * self.npt:(vi + 1) * self.npt]
        p0 = min(inner, key=lambda p: X[0][p % self.nx[0]] ** 2 + X[1][(p // self.nx[0]) % self.nx[1]] ** 2
                 + X[2][p // (self.nx[0] * self.nx[1])] ** 2)
        for k in range(self.nx[2]):
            for j in range(self.nx[1]):
                for i in range(self.nx[0]):
                    r2 = X[0][i] ** 2 + X[1][j] ** 2 + X[2][k] ** 2
                    self.U[vi * self.npt + self.index(i, j, k)] = saved[self.index(i, j, k)] + _m.exp(-r2 / sc)
        R1 = rate()
        x0 = (X[0][p0 % self.nx[0]], X[1][(p0 // self.nx[0]) % self.nx[1]], X[2][p0 // (self.nx[0] * self.nx[1])])
        r2 = sum(c * c for c in x0)
        lap = _m.exp(-r2 / sc) * (4 * r2 / sc ** 2 - 6 / sc)
        kappa = (R1[p0] - R0[p0]) / lap
        L.nr_poisson_multipole.argtypes = [ctypes.c_int]
        L.nr_poisson_multipole(1)   # the outer ghosts from the source's multipoles (a neutral pair falls off as a dipole)
        rhs = _doubles(self.npt, [-r / kappa for r in R0])
        phi = _doubles(self.npt)
        self.static_residual = L.nr_poisson(rhs, phi, ctypes.c_int(20000))
        for p in range(self.npt):
            self.U[vi * self.npt + p] = saved[p] + phi[p]
        L.nr_symmetry(self.U)
        # defect correction: the Poisson solve's Laplacian is the second-order one; the evolution's is D1 D1 at fourth
        # order. Each pass solves the second-order problem for the evolution's own residual and adds the correction,
        # so the slice becomes static under the operator that steps it (smooth modes converge; the grid's Nyquist mode,
        # which D1 D1 does not see, is left as it is).
        self.static_history = []
        for _ in range(passes):
            R2 = rate()
            after = max(abs(R2[p]) for p in inner)
            self.static_history.append(after)
            rhs = _doubles(self.npt, [-r / kappa for r in R2])
            dphi = _doubles(self.npt)
            L.nr_poisson(rhs, dphi, ctypes.c_int(20000))
            for p in range(self.npt):
                self.U[vi * self.npt + p] += dphi[p]
            L.nr_symmetry(self.U)
        L.nr_poisson_multipole(0)
        R2 = rate()
        after = max(abs(R2[p]) for p in inner)
        self.static_history.append(after)
        self.static_kappa = kappa
        return before, after

    # ---- running -------------------------------------------------------------------------------------------------------
    def step(self, n=1):
        for _ in range(n):
            self.lib.nr_set_time(ctypes.c_double(self.t))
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
    def body_state(self, k):
        """(position, kinetic momentum pi_i) of body k now."""
        return tuple(self.PS[6 * k:6 * k + 3]), tuple(self.PS[6 * k + 3:6 * k + 6])

    def index(self, i, j, k):
        return i + self.nx[0] * (j + self.nx[1] * k)

    def var(self, name):
        return self.names.index(name)

    def value(self, name, x, y, z):
        """A variable at a point by tricubic Lagrange interpolation in index space (fourth order)."""
        v = self.var(name)
        pos, sign = [x, y, z], 1.0
        for a in range(3):   # a point across a mirror plane: its image inside, with the variable's parity
            if getattr(self.axes[a], "half", False) and not (self.axisymmetric and a == 1) and pos[a] < 0:
                pos[a] = -pos[a]
                sign *= self._keep[3][3 * v + a]
        x, y, z = pos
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
        return sign * s

    def contains(self, x, margin=0.0):
        """Whether the evolved box holds the point (with a margin inside its faces; a mirror plane is no face)."""
        for a in range(3):
            ax = self.axes[a]
            if self.axisymmetric and a == 1:
                continue
            c = abs(x[a]) if ax.half else x[a]
            if ax.half:
                if c > ax.hi() - margin:
                    return False
            elif not (ax.lo() + margin <= c <= ax.hi() - margin):
                return False
        return True

    def _move_punctures(self):
        """dx/dt = -beta(x) at each puncture (the moving-puncture gauge carries the singularity with the shift); a
        puncture outside this box keeps its place here (a finer box follows it)."""
        for h in self.holes:
            x = list(h.track[-1][1])
            if not self.contains(x, margin=NG * self.spec["h_in"]):   # the interpolation stencil inside
                h.track.append((self.t + self.dt, tuple(x)))
                continue
            b = [self.value(n, *x) for n in ("bx", "by", "bz")]
            if any(c != c for c in b):   # the shift unreadable there (a grid's edge): the place is kept
                h.track.append((self.t + self.dt, tuple(x)))
                continue
            x = [x[a] - self.dt * b[a] for a in range(3)]
            h.track.append((self.t + self.dt, tuple(x)))

    def scan(self):
        """{variable: (largest magnitude over the evolved points, its place)}; infinity where a value is not a number."""
        out = _doubles(2 * self.nvar)
        self.lib.nr_scan(self.U, out)
        X, nx = [a.x for a in self.axes], self.nx
        res = {}
        for v, name in enumerate(self.names):
            p = int(out[2 * v + 1])
            res[name] = (out[2 * v], (X[0][p % nx[0]], X[1][(p // nx[0]) % nx[1]], X[2][p // (nx[0] * nx[1])]))
        return res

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
