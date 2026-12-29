"""A Euclidean action on a lattice, implemented as what it is: a sampler of the weight exp(-S_E).

The `euclidean` row (simulation/language/lowering/action.py, annex C of the specification) writes S_E as a density over the
`grid` and `field` rows' domain, in 1/m^3: S_E = sum_cells w L_E(f, D+ f, x), w the cell's volume times the section,
the same discretization as a Lagrangian density's (simulation/solvers/field_world.py, forward differences). S_E is the
action in units of hbar of a Euclidean field theory, or the energy over k T of a classical field in equilibrium (a
string, a membrane, a magnet's order parameter): the ensemble is the same, the configurations weighted by exp(-S_E). No
closed form of any theory is held here.

The sampler is Metropolis's (Metropolis, Rosenbluth, Rosenbluth, Teller and Teller, J. Chem. Phys. 21 (1953) 1087):
a sweep visits each free node of each component in order, proposes f -> f + delta (2u - 1), u uniform on [0, 1), and
accepts with probability min(1, exp(-Delta S)), Delta S the change of the cells that hold the node (the node's own
cell and the cell behind it along each axis). The chain satisfies detailed balance with exp(-S_E) for any fixed delta
(A10.39). The random numbers are xoshiro256** seeded by splitmix64 from the program's seed, so a run is reproducible.

The run (A10.39): `thermalise` sweeps from the start, delta tuned every 100 of them toward an acceptance of one half,
then `sweeps` sweeps with delta fixed, each measured: S_E, the site mean of f and of f^2, and on a periodic grid the
two-point function G(r) = < f(x) f(x + r e_k) >, averaged over the sites and the axes, r = 0 .. cells / 2.

The estimates (A10.40): each mean with its statistical error sqrt(2 tau_int var / n), tau_int the integrated
autocorrelation time summed to Sokal's automatic window, the smallest W with W >= 6 tau_int(W) (Madras and Sokal,
J. Stat. Phys. 50 (1988) 109; Wolff, Comput. Phys. Commun. 156 (2004) 143). A window that does not close within the
run's half is refused: the run is too short for its own autocorrelation.

The cell action, Metropolis sweeps, and Sokal autocorrelation estimator execute in pure Python, compiled per density
and grid into specialized Python functions.
"""

import array
import math
from operator import itemgetter, mul

from mathematics.analysis import kronrod, series
from mathematics.analysis import symbolic as S
from physics.analytical import field_theory as FT
from simulation.numrel.emit import c_expr
from simulation.solvers.field_grid import FieldWorldError, Grid, _f, _to_symbolic

WINDOW = 6.0  # A10.40: Sokal's window, W >= 6 tau_int(W)
TUNE_EVERY = 100  # A10.39: the thermalisation's sweeps between two tunings of delta
_MASK = (1 << 64) - 1


def _seed_state(seed):
    """Initialize 4-word xoshiro256** state via splitmix64."""
    x = seed & _MASK
    state = []
    for _ in range(4):
        x = (x + 0x9E3779B97F4A7C15) & _MASK
        z = x
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
        state.append(z ^ (z >> 31))
    return state


def _tau_int(vals, c):
    """Integrated autocorrelation time of vals summed to Sokal's window W >= c tau_int(W).

    Returns (failed, tau, window, var); failed is True where no window closes within n // 2.
    """
    n = len(vals)
    mean = sum(vals) / n
    d = [v - mean for v in vals]
    var = sum(map(mul, d, d)) / n
    if var <= 0.0:
        return False, 0.5, 0, var
    tau = 0.5
    half = n // 2
    for t in range(1, half):
        acc = sum(map(mul, d, d[t:]))
        tau += acc / ((n - t) * var)
        if t >= c * tau:
            return False, tau, t, var
    return True, tau, half, var


def _compile_ensemble_kernels(grid, components, density, R):
    """Compile pure-Python action(f) and sweeps(n, delta, f, meas, state) for one density and grid."""
    D = grid.axes
    nc = len(components)
    N = grid.count
    periodic = grid.boundary == "periodic"
    w = grid.weight
    inv_h = [1.0 / grid.h[k] for k in range(D)]

    active_cells = []
    is_edge = [False] * N
    fwd_axis = [[0] * N for _ in range(D)]
    coords_axis = [[0.0] * N for _ in range(D)]
    for c in range(N):
        idx = grid.index(c)
        edge = (not periodic) and any(idx[k] == grid.shape[k] - 1 for k in range(D))
        is_edge[c] = edge
        if not edge:
            active_cells.append(c)
        for k in range(D):
            coords_axis[k][c] = grid.lo[k] + idx[k] * grid.h[k]
            if idx[k] + 1 == grid.shape[k]:
                fwd_axis[k][c] = c - (grid.shape[k] - 1) * grid.strides[k]
            else:
                fwd_axis[k][c] = c + grid.strides[k]

    local_cells = []
    for i in range(N):
        idx = grid.index(i)
        cells = []
        if not is_edge[i]:
            cells.append(i)
        for k in range(D):
            if idx[k] > 0:
                bk = i - grid.strides[k]
                if not is_edge[bk]:
                    cells.append(bk)
            elif periodic:
                bk = i + (grid.shape[k] - 1) * grid.strides[k]
                if not is_edge[bk]:
                    cells.append(bk)
        local_cells.append(tuple(cells))

    free_nodes = [i for i in range(N) if not grid.held[i]]

    # Precompute itemgetter shifts for periodic two-point correlation G(r), r = 1..R
    corr_getters = []
    if periodic and R > 0:
        for r in range(1, R + 1):
            axis_getters = []
            for k in range(D):
                perm = []
                for i in range(N):
                    idx = grid.index(i)
                    idx[k] = (idx[k] + r) % grid.shape[k]
                    perm.append(grid.node(idx))
                axis_getters.append(itemgetter(*perm))
            corr_getters.append(tuple(axis_getters))

    used_syms = S.variables(density)
    ns = {
        "pow": math.pow,
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "atan": math.atan,
        "sinh": math.sinh,
        "cosh": math.cosh,
        "tanh": math.tanh,
        "exp": math.exp,
        "log": math.log,
        "_exp": math.exp,
        "_integral": kronrod.value,
        "_series": series.value,
        "_mul": mul,
        "_active": active_cells,
        "_free": free_nodes,
        "_local": local_cells,
        "_corr_getters": corr_getters,
    }

    def _cell_expr_lines(cell_var, indent):
        sym_var = {}
        lines = []
        for k in range(D):
            cname = FT.COORDS[k]
            if cname in used_syms:
                ns[f"_x{k}"] = coords_axis[k]
                sym_var[cname] = f"x_{k}"
                lines.append(f"{indent}x_{k} = _x{k}[{cell_var}]")
        for a, comp in enumerate(components):
            aoff = a * N
            cidx = cell_var if aoff == 0 else f"{aoff} + {cell_var}"
            need_f = (comp in used_syms) or any(FT.gradient(comp, k) in used_syms for k in range(D))
            if need_f:
                sym_var[comp] = f"fc_{a}"
                lines.append(f"{indent}fc_{a} = f[{cidx}]")
            for k in range(D):
                gname = FT.gradient(comp, k)
                if gname in used_syms:
                    ns[f"_fwd{k}"] = fwd_axis[k]
                    sym_var[gname] = f"g_{a}_{k}"
                    nb_expr = f"_fwd{k}[{cell_var}]" if aoff == 0 else f"{aoff} + _fwd{k}[{cell_var}]"
                    lines.append(f"{indent}g_{a}_{k} = (f[{nb_expr}] - fc_{a}) * {inv_h[k]!r}")
        expr_code = c_expr(density, sym_var.__getitem__)
        return lines, f"({w!r} * ({expr_code}))"

    act_body, act_val = _cell_expr_lines("c", "        ")
    loc_body, loc_val = _cell_expr_lines("c", "                ")
    loc_body2, loc_val2 = _cell_expr_lines("c", "                ")

    stride_m = 1 + nc * (3 + R)
    inv_N = 1.0 / N
    inv_ND = 1.0 / (N * D)
    inv_2_53 = 1.0 / 9007199254740992.0

    src_lines = [
        "def _action(f):",
        "    tot = 0.0",
        "    for c in _active:",
        *act_body,
        f"        tot += {act_val}",
        "    return tot",
        "",
        "def _sweeps(n, delta, f, meas, state):",
        "    s0, s1, s2, s3 = state",
        "    acc = 0",
        f"    MASK = {_MASK}",
        f"    INV53 = {inv_2_53!r}",
        "    exp = _exp",
        "    local_table = _local",
        "    free_nodes = _free",
        "    for s in range(n):",
    ]
    for a in range(nc):
        aoff = a * N
        fidx = "i" if aoff == 0 else f"{aoff} + i"
        src_lines.extend([
            "        for i in free_nodes:",
            "            cells = local_table[i]",
            f"            old = f[{fidx}]",
            "            s_before = 0.0",
            "            for c in cells:",
            *loc_body,
            f"                s_before += {loc_val}",
            "            t5 = (s1 * 5) & MASK",
            "            r = ((((t5 << 7) | (t5 >> 57)) & MASK) * 9) & MASK",
            "            tt = (s1 << 17) & MASK",
            "            s2 ^= s0; s3 ^= s1; s1 ^= s2; s0 ^= s3; s2 ^= tt; s3 = ((s3 << 45) | (s3 >> 19)) & MASK",
            "            u1 = (r >> 11) * INV53",
            f"            f[{fidx}] = old + delta * (2.0 * u1 - 1.0)",
            "            s_after = 0.0",
            "            for c in cells:",
            *loc_body2,
            f"                s_after += {loc_val2}",
            "            dS = s_after - s_before",
            "            if dS > 0.0:",
            "                t5 = (s1 * 5) & MASK",
            "                r = ((((t5 << 7) | (t5 >> 57)) & MASK) * 9) & MASK",
            "                tt = (s1 << 17) & MASK",
            "                s2 ^= s0; s3 ^= s1; s1 ^= s2; s0 ^= s3; s2 ^= tt; s3 = ((s3 << 45) | (s3 >> 19)) & MASK",
            "                u2 = (r >> 11) * INV53",
            "                if u2 >= exp(-dS):",
            f"                    f[{fidx}] = old",
            "                else:",
            "                    acc += 1",
            "            else:",
            "                acc += 1",
        ])

    src_lines.extend([
        "        if meas is not None:",
        f"            base = s * {stride_m}",
        "            meas[base] = _action(f)",
    ])
    for a in range(nc):
        aoff = a * N
        mbase = 1 + a * (3 + R)
        src_lines.append(f"            fa = f[{aoff}:{aoff + N}]")
        src_lines.append(f"            meas[base + {mbase}] = sum(fa) * {inv_N!r}")
        src_lines.append(f"            sq = sum(map(_mul, fa, fa))")
        src_lines.append(f"            meas[base + {mbase + 1}] = sq * {inv_N!r}")
        if periodic:
            src_lines.append(f"            meas[base + {mbase + 2}] = sq * {inv_N!r}")
            if R > 0:
                src_lines.append("            for r_idx, getters in enumerate(_corr_getters):")
                src_lines.append("                csum = 0.0")
                src_lines.append("                for gt in getters:")
                src_lines.append("                    csum += sum(map(_mul, fa, gt(fa)))")
                src_lines.append(f"                meas[base + {mbase + 3} + r_idx] = csum * {inv_ND!r}")
        else:
            for r in range(R + 1):
                src_lines.append(f"            meas[base + {mbase + 2 + r}] = 0.0")

    src_lines.extend([
        "    state[0] = s0; state[1] = s1; state[2] = s2; state[3] = s3",
        "    return acc",
    ])
    exec(compile("\n".join(src_lines), "<field_ensemble kernel>", "exec"), ns)
    return ns["_action"], ns["_sweeps"]


class FieldEnsemble:
    """The fields of one grid sampled with the weight exp(-S_E), S_E = sum_cells w L_E.

    density: L_E, a symbolic expression in the components, their gradients (FT.gradient) and the place (FT.COORDS), in
    1/m^3; start: per component a function of the node's place, the chain's first configuration; units: per component
    its dimension (length, time, mass, temperature, current)."""

    def __init__(self, grid, components, density, start, sweeps, thermalise, seed=1, units=None,
                 name="the world's Euclidean action"):
        if sweeps < 100 or thermalise < 0:  # A10.39: a run of measured sweeps after its thermalisation
            raise FieldWorldError("A10.39", f"an ensemble measures at least 100 sweeps after a thermalisation of 0 or "
                                  f"more, not {sweeps} and {thermalise}")
        self.grid, self.components, self.name = grid, list(components), name
        self.bodies = []
        self.units = dict(units or {})
        self.n_sweeps, self.thermalise, self.seed = int(sweeps), int(thermalise), int(seed)
        rates = {FT.velocity(f) for f in components}
        allowed = set(components) | {FT.gradient(f, k) for f in components for k in range(grid.axes)} | \
            set(FT.COORDS[:grid.axes])
        found = S.variables(density)
        if found & rates or not found <= allowed:  # A10.39: a Euclidean density reads no rate and no time
            raise FieldWorldError("A10.39", f"a Euclidean density reads the fields, their gradients and the place "
                                  f"alone, not {sorted(found - allowed)}")
        self.density = density
        nc, N = len(components), grid.count
        self.nc, self.N = nc, N
        self.f = array.array("d", [0.0] * (nc * N))
        for a, comp in enumerate(components):
            for i in range(N):
                if comp in start:
                    self.f[a * N + i] = float(start[comp](grid.place(i)))
        self.R = min(grid.shape) // 2 if grid.boundary == "periodic" else 0
        self._build()
        self.done = False

    def _build(self):
        self._action_fn, self._sweeps_fn = _compile_ensemble_kernels(
            self.grid, self.components, self.density, self.R
        )
        self._state = _seed_state(self.seed)

    def action(self):
        return self._action_fn(self.f)

    def run(self):
        """The thermalisation, delta tuned toward an acceptance of one half, then the measured sweeps (A10.39)."""
        free = sum(1 for x in self.grid.held if not x) * self.nc
        scale = max((abs(x) for x in self.f), default=0.0)
        if scale > 0.0:
            delta = scale
        else:  # a cold start of zeros: a step of the field's natural size, read from the action's curvature
            delta = self._natural_step()
        f_list = list(self.f)
        done = 0
        while done < self.thermalise:
            n = min(TUNE_EVERY, self.thermalise - done)
            acc = self._sweeps_fn(n, delta, f_list, None, self._state)
            rate = acc / (n * free)
            delta *= min(2.0, max(0.5, rate / 0.5))  # A10.39: toward an acceptance of one half, while thermalising
            done += n
        self.delta = delta
        width = 1 + self.nc * (3 + self.R)
        meas_list = [0.0] * (self.n_sweeps * width)
        acc = self._sweeps_fn(self.n_sweeps, delta, f_list, meas_list, self._state)
        self.f[:] = array.array("d", f_list)
        self.meas = array.array("d", meas_list)
        self.acceptance = acc / (self.n_sweeps * free)
        self.width = width
        self.done = True

    def _natural_step(self):
        """The step at which a single node's change raises S by about 1: from S's change for a trial of 1e-3 of the
        field's unit at the first free node, S quadratic near the start."""
        i = next(k for k, x in enumerate(self.grid.held) if not x)
        s0 = self.action()
        for trial in (1e-6, 1e-3, 1.0, 1e3, 1e6):
            self.f[i] += trial
            ds = abs(self.action() - s0)
            self.f[i] -= trial
            if ds > 1e-9:
                return trial / math.sqrt(ds)
        return 1.0

    # ---- the estimates (A10.40) ------------------------------------------------------------------------------------
    def series(self, k):
        return self.meas[k::self.width]

    def estimate(self, k):
        """(mean, error, tau_int, window) of measurement column k."""
        if not self.done:
            self.run()
        vals = list(self.meas[k::self.width])
        failed, tau, window, var = _tau_int(vals, WINDOW)
        if failed:  # A10.40: the window closes within half the run
            raise FieldWorldError("A10.40", f"the autocorrelation window of {self.name} does not close within half of "
                                  f"its {self.n_sweeps} sweeps (tau_int {tau:.4g} so far): run more sweeps")
        n = self.n_sweeps
        mean = sum(vals) / n
        return mean, math.sqrt(2.0 * tau * var / n), tau, float(window)

    def column(self, member, comp=0, r=0):
        base = 1 + comp * (3 + self.R)
        return {"action": 0, "mean": base, "square": base + 1, "correlation": base + 2 + r}[member]

    def reading(self, f, member):
        """A field's reading of the ensemble, each a Quantity whose radius is its statistical error (one standard
        error): action (S_E, of no unit), mean (the field's unit), square (its square), correlation (a list over
        r = 0 .. cells / 2, the unit squared). None for a member an ensemble does not give."""
        from mathematics.core.quantity import Dimension, Quantity

        if member not in ("action", "mean", "square", "correlation"):
            return None
        a = self.components.index(f)
        d = self.units.get(f, (0, 0, 0, 0, 0))
        unit = Dimension(d[0], d[1], mass=d[2], temperature=d[3], current=d[4])
        if member == "action":
            mean, err, _t, _w = self.estimate(0)
            return Quantity(mean, Dimension(), err)
        if member == "mean":
            mean, err, _t, _w = self.estimate(self.column("mean", a))
            return Quantity(mean, unit, err)
        if member == "square":
            mean, err, _t, _w = self.estimate(self.column("square", a))
            return Quantity(mean, unit * unit, err)
        if not self.R:  # A10.39: the two-point function is measured on a periodic grid
            raise FieldWorldError("A10.39", "the two-point function of an ensemble is measured on a periodic grid")
        out = []
        for r in range(self.R + 1):
            mean, err, _t, _w = self.estimate(self.column("correlation", a, r))
            out.append(Quantity(mean, unit * unit, err))
        return out

    # ---- the scene's clock: an ensemble has none; it runs once, at the scene's first step --------------------------
    method = "metropolis"

    def attach(self, step):
        return self

    def advance(self, t):
        if not self.done:
            self.run()


# ---- the build of a world of the language (simulation/language/lowering/action.py, annex C) -----------------------------------


def build(text):
    """A FieldEnsemble from a world of the language's rows with a `euclidean` row."""
    from simulation.solvers import action_ir

    world = action_ir.decode(text)
    axes = world.axes
    grids = [p for p in world.terms if p.kind == "grid"]
    fields = [p for p in world.terms if p.kind == "field"]
    if len(grids) != 1:
        raise FieldWorldError("A10.30", f"a world of fields has one grid, not {len(grids)}")
    g = grids[0].data
    lows = [_f(c) for c in g["low"].components]
    highs = [_f(c) for c in g["high"].components]
    section = _f(g["section"]) if "section" in g else 1.0
    grid = Grid(lows, highs, [g["cells"].n] * len(lows), g["boundary"].text, section)
    start, units = {}, {}
    for p in fields:
        if "unit" in p.data:
            units[p.label] = tuple(int(v) for v in p.data["unit"].text.split(","))
        e = _to_symbolic(p.data["start"]["tree"], world, axes)
        start[p.label] = (lambda e: lambda x: S.evaluate(e, {FT.COORDS[k]: x[k] for k in range(len(x))}))(e)
    rows = [p for p in world.terms if p.kind == "euclidean"]
    others = [p for p in world.terms if p.kind not in ("grid", "field", "euclidean")]
    if others or world.particles:
        raise FieldWorldError("A10.39", f"a world of a Euclidean action holds its grid, its fields and its "
                              f"`euclidean` rows alone, not {', '.join(p.kind for p in others) or 'bodies'}")
    density = S.add(*[_to_symbolic(p.data["tree"]["tree"], world, axes) for p in rows])
    first = rows[0].data
    return FieldEnsemble(grid, [p.label for p in fields], density, start, first["sweeps"].n, first["thermalise"].n,
                         first["seed"].n, units)
