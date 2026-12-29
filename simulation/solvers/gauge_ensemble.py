"""A lattice gauge action, sampled: the `euclidean` row over a `gauge` field (annex C.6 of the specification).

A gauge field on a lattice lives on its links: one group element U_mu(x) for each site x and axis mu (Wilson, Phys.
Rev. D 10 (1974) 2445). The plaquette of a site and a plane mu < nu is the product around the square,
U_p = U_mu(x) U_nu(x + mu) U_mu(x + nu)^-1 U_nu(x)^-1, and a gauge-invariant action is a sum over the plaquettes of a
function of P = Re tr U_p / n, the plaquette's normalized trace. The program writes that function as the Euclidean
density of the row, in 1/m^3, reading `NAME.plaquette` for P; each plaquette carries the weight w of a cell (its
volume times the section), as a site field's cell does (simulation/solvers/field_ensemble.py). Wilson's action is
beta (1 - P) per plaquette.

The groups (A10.44):

- u1: U = exp(i theta), P = cos(theta_p), theta_p the sum of the four angles around the square with their signs;
- zN (z2, z3, ...): the angles theta = 2 pi k / N alone;
- su2: U a unit quaternion (a0, a), P = a0 of the product, half the trace;
- su3: U a 3x3 special unitary complex matrix stored row-major as 18 binary64 values, P = Re tr(U_p) / 3.

The samplers (A10.44): a sweep visits each link in order. For u1 and su2 it is Metropolis's: it proposes U -> R U, R
near the identity (an angle step delta (2u - 1) for u1, a rotation by an angle up to delta about a random axis for
su2); the proposal is symmetric, so the chain keeps detailed balance with exp(-S_E). For su3 each link runs
Cabibbo-Marinari updates (Phys. Lett. B 119 (1982) 387) across the three embedded SU(2) subgroups (0, 1), (0, 2) and
(1, 2), followed by Gram-Schmidt re-unitarization to hold U^dagger U = I and det U = +1. Delta is tuned toward an
acceptance of one half during the thermalisation and fixed while measuring. For zN it is the heat-bath: the link takes
each of the N values with probability exp(-S_k) / sum_j exp(-S_j), S_k the action of its plaquettes. A Metropolis flip
of z2 is deterministic, and a fixed sweep order then keeps the chain in one class. The random numbers are a
xoshiro256** generator seeded by splitmix64 in pure Python, so a run is reproducible.

`GaugeHiggsEnsemble` couples a fixed-length site Higgs field phi(x) to link gauge fields U_mu(x) for u1 and su2 under
the Wilson-Higgs action S_E = beta sum_p (1 - P) - kappa sum_{x,mu} Re tr(phi(x)^dagger U_mu(x) phi(x + mu)) / n.

Each sweep measures the mean P over the plaquettes and S_E over the plaquettes' count (or per site for
GaugeHiggsEnsemble). The estimates carry the error sqrt(2 tau_int var / n), tau_int summed to Sokal's window
(mathematics/spectral/montecarlo.py); a window that does not close within half the run is refused (A10.40).
"""

from __future__ import annotations

import math

from mathematics.analysis import symbolic as S
from mathematics.spectral import montecarlo
from simulation.solvers.field_grid import FieldWorldError, _f, _py, _to_symbolic

GROUPS = ("u1", "su2", "su3")  # and zN for any N >= 2
HIGGS_GROUPS = ("u1", "su2")
PLAQUETTE = "plaquette_trace"  # the symbol of P in the compiled density
MASK = (1 << 64) - 1
SU3_ID = (
    1.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 1.0, 0.0,
)
_SU3_SUBGROUPS = ((0, 1), (0, 2), (1, 2))


def _splitmix(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return x, z ^ (z >> 31)


class _Random:
    """xoshiro256** (Blackman and Vigna 2018), seeded by splitmix64."""

    def __init__(self, seed):
        x, self.s = seed & MASK, []
        for _ in range(4):
            x, z = _splitmix(x)
            self.s.append(z)

    def next(self):
        s0, s1, s2, s3 = self.s
        t5 = (s1 * 5) & MASK
        r = ((((t5 << 7) | (t5 >> 57)) & MASK) * 9) & MASK
        t = (s1 << 17) & MASK
        s2 ^= s0
        s3 ^= s1
        s1 ^= s2
        s0 ^= s3
        s2 ^= t
        s3 = ((s3 << 45) | (s3 >> 19)) & MASK
        self.s = [s0, s1, s2, s3]
        return r

    def uniform(self):
        return (self.next() >> 11) * (1.0 / 9007199254740992.0)


def _qmul(a, b):
    a0, a1, a2, a3 = a
    b0, b1, b2, b3 = b
    return (
        a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
        a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
        a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
        a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
    )


def _qinv(a):
    return (a[0], -a[1], -a[2], -a[3])


def _propose_su2(rng, old, delta):
    u, v, w = rng.uniform(), rng.uniform(), rng.uniform()
    z = 2.0 * v - 1.0
    phi = 2.0 * math.pi * w
    q = math.sqrt(max(0.0, 1.0 - z * z))
    angle = delta * (2.0 * u - 1.0)
    c, s = math.cos(angle), math.sin(angle)
    rot = (c, s * q * math.cos(phi), s * q * math.sin(phi), s * z)
    new = _qmul(rot, old)
    norm = math.sqrt(sum(t * t for t in new))
    return tuple(t / norm for t in new)


def _su3_mul(a, b):
    out = [0.0] * 18
    for i in range(3):
        for j in range(3):
            sr = si = 0.0
            for k in range(3):
                ar, ai = a[2 * (3 * i + k)], a[2 * (3 * i + k) + 1]
                br, bi = b[2 * (3 * k + j)], b[2 * (3 * k + j) + 1]
                sr += ar * br - ai * bi
                si += ar * bi + ai * br
            out[2 * (3 * i + j)] = sr
            out[2 * (3 * i + j) + 1] = si
    return tuple(out)


def _su3_dag(a):
    out = [0.0] * 18
    for i in range(3):
        for j in range(3):
            out[2 * (3 * i + j)] = a[2 * (3 * j + i)]
            out[2 * (3 * i + j) + 1] = -a[2 * (3 * j + i) + 1]
    return tuple(out)


def _su3_re_trace_mul(a, b):
    s = 0.0
    for i in range(3):
        for j in range(3):
            ar, ai = a[2 * (3 * i + j)], a[2 * (3 * i + j) + 1]
            br, bi = b[2 * (3 * j + i)], b[2 * (3 * j + i) + 1]
            s += ar * br - ai * bi
    return s / 3.0


def _su3_reunitarize(m):
    """Project a 3x3 complex matrix (18 floats) back onto SU(3) by Gram-Schmidt and conjugate cross product."""
    v = list(m)
    inv0 = 1.0 / math.sqrt(sum(v[j] * v[j] for j in range(6)))
    for j in range(6):
        v[j] *= inv0
    dr = di = 0.0
    for j in range(3):
        r0r, r0i = v[2 * j], v[2 * j + 1]
        r1r, r1i = v[6 + 2 * j], v[6 + 2 * j + 1]
        dr += r0r * r1r + r0i * r1i
        di += r0r * r1i - r0i * r1r
    for j in range(3):
        r0r, r0i = v[2 * j], v[2 * j + 1]
        v[6 + 2 * j] -= dr * r0r - di * r0i
        v[6 + 2 * j + 1] -= dr * r0i + di * r0r
    inv1 = 1.0 / math.sqrt(sum(v[6 + j] * v[6 + j] for j in range(6)))
    for j in range(6):
        v[6 + j] *= inv1
    for c in range(3):
        a, b = (c + 1) % 3, (c + 2) % 3
        a0r, a0i = v[2 * a], v[2 * a + 1]
        b0r, b0i = v[2 * b], v[2 * b + 1]
        a1r, a1i = v[6 + 2 * a], v[6 + 2 * a + 1]
        b1r, b1i = v[6 + 2 * b], v[6 + 2 * b + 1]
        xr = (a0r * b1r - a0i * b1i) - (b0r * a1r - b0i * a1i)
        xi = (a0r * b1i + a0i * b1r) - (b0r * a1i + b0i * a1r)
        v[12 + 2 * c] = xr
        v[12 + 2 * c + 1] = -xi
    inv2 = 1.0 / math.sqrt(sum(v[12 + j] * v[12 + j] for j in range(6)))
    for j in range(6):
        v[12 + j] *= inv2
    return tuple(v)


def su3_unitarity_error(u):
    """Maximum entrywise magnitude of U^dagger U - I for an 18-float SU(3) matrix."""
    prod = _su3_mul(_su3_dag(u), u)
    err = 0.0
    for i in range(3):
        for j in range(3):
            re = prod[2 * (3 * i + j)] - (1.0 if i == j else 0.0)
            im = prod[2 * (3 * i + j) + 1]
            err = max(err, math.hypot(re, im))
    return err


def su3_det(u):
    """Complex determinant of an 18-float 3x3 matrix."""
    c = [complex(u[2 * k], u[2 * k + 1]) for k in range(9)]
    return (
        c[0] * (c[4] * c[8] - c[5] * c[7])
        - c[1] * (c[3] * c[8] - c[5] * c[6])
        + c[2] * (c[3] * c[7] - c[4] * c[6])
    )


class GaugeEnsemble:
    """Links of one periodic lattice, sampled with exp(-S_E), S_E = sum over the plaquettes of w L_E(P)."""

    method = "metropolis"

    def __init__(
        self,
        side,
        dims,
        group,
        density,
        weight,
        sweeps,
        thermalise,
        seed=1,
        name="the lattice gauge field",
        link="U",
        *,
        use_c=False,
    ):
        if dims < 2:  # A10.44: a plaquette needs two axes
            raise FieldWorldError("A10.44", f"a lattice gauge field needs two axes or more (got {dims})")
        if sweeps < 100 or thermalise < 0:  # A10.39: a run of measured sweeps after its thermalisation
            raise FieldWorldError("A10.39", f"an ensemble measures at least 100 sweeps (got {sweeps})")
        self.N = None
        if group.startswith("z") and group[1:].isdigit() and int(group[1:]) >= 2:
            self.N = int(group[1:])
        elif group not in GROUPS:  # A10.44: the groups the code supports
            raise FieldWorldError(
                "A10.44",
                f"the gauge groups are u1, zN (N >= 2), su2 and su3 (got {group!r})",
            )
        found = S.variables(density)
        if not found <= {PLAQUETTE}:  # A10.44: the action is a function of the plaquette's trace alone
            raise FieldWorldError(
                "A10.44",
                f"a gauge action reads NAME.plaquette alone (unexpected {sorted(found - {PLAQUETTE})})",
            )
        self.side, self.dims, self.group, self.name, self.link = side, dims, group, name, link
        self.sites = side ** dims
        self._weighted_expr = S.multiply(S.number(weight), density)
        self.term = _py(self._weighted_expr)
        self._term_fn = self.term[0]
        self._env = {PLAQUETTE: 0.0}
        self.n_sweeps, self.thermalise, self.seed = int(sweeps), int(thermalise), int(seed)
        self.use_c = bool(use_c)
        self.backend = "python"
        self.random = _Random(self.seed)
        if group == "su3":
            unit = SU3_ID
        elif group == "su2":
            unit = (1.0, 0.0, 0.0, 0.0)
        else:
            unit = 0.0
        self.U = [[unit] * self.sites for _ in range(dims)]  # a cold start: every link the identity
        self.planes = [(m, n) for m in range(dims) for n in range(m + 1, dims)]
        self._fwd = [[self.shift(x, mu, 1) for x in range(self.sites)] for mu in range(dims)]
        self._bwd = [[self.shift(x, mu, -1) for x in range(self.sites)] for mu in range(dims)]
        self._staples_table = [
            [tuple(self._build_staples(x, mu)) for x in range(self.sites)]
            for mu in range(dims)
        ]
        self.done = False
        self.bodies, self.components = [], [link]

    # -- the lattice
    def shift(self, x, mu, step=1):
        coords = []
        for _ in range(self.dims):
            coords.append(x % self.side)
            x //= self.side
        coords[mu] = (coords[mu] + step) % self.side
        out = 0
        for c in reversed(coords):
            out = out * self.side + c
        return out

    def _build_staples(self, x, mu):
        out = []
        for nu in range(self.dims):
            if nu == mu:
                continue
            a, b = (mu, nu) if mu < nu else (nu, mu)
            out.append((x, a, b))
            out.append((self._bwd[nu][x], a, b))
        return out

    def trace(self, x, mu, nu):
        """P of the plaquette at x in the plane (mu, nu): Re tr U_p / n."""
        U = self.U
        xm, xn = self._fwd[mu][x], self._fwd[nu][x]
        if self.group == "su2":
            p = _qmul(_qmul(U[mu][x], U[nu][xm]), _qmul(_qinv(U[mu][xn]), _qinv(U[nu][x])))
            return p[0]
        if self.group == "su3":
            t1 = _su3_mul(U[mu][x], U[nu][xm])
            t2 = _su3_mul(U[nu][x], U[mu][xn])
            return math.fsum(a * b for a, b in zip(t1, t2)) / 3.0
        return math.cos(U[mu][x] + U[nu][xm] - U[mu][xn] - U[nu][x])

    def _s(self, p):
        self._env[PLAQUETTE] = p
        return self._term_fn(self._env)

    def _staples(self, x, mu):
        """The plaquettes that hold the link (x, mu): (site, plane) pairs, 2 (d - 1) of them."""
        return self._staples_table[mu][x]

    def _su3_staple_matrices(self, x, mu):
        """Return the 2 (d - 1) SU(3) staple matrices W such that Re tr(U_mu(x) W) / 3 gives each touching plaquette."""
        U = self.U
        fwd = self._fwd
        bwd = self._bwd
        xm = fwd[mu][x]
        staples = []
        for nu in range(self.dims):
            if nu == mu:
                continue
            xn = fwd[nu][x]
            staples.append(_su3_mul(U[nu][xm], _su3_dag(_su3_mul(U[nu][x], U[mu][xn]))))
            xmn = bwd[nu][x]
            xmnm = fwd[mu][xmn]
            staples.append(_su3_mul(_su3_dag(_su3_mul(U[mu][xmn], U[nu][xmnm])), U[nu][xmn]))
        return staples

    def action(self):
        return math.fsum(self._s(self.trace(x, m, n)) for x in range(self.sites) for m, n in self.planes)

    def _propose(self, old, delta):
        r = self.random
        if self.group == "su2":
            return _propose_su2(r, old, delta)
        return old + delta * (2.0 * r.uniform() - 1.0)

    def _heat_bath(self, row, x, held):
        """The link (row, x) of a Z_N field set to 2 pi k / N with probability exp(-S_k) / sum_j exp(-S_j), S_k the
        action of its plaquettes; 1 where the value changed. A Metropolis flip is deterministic for Z_2 and, swept in a
        fixed order, leaves the chain in one class (a 3 x 3 torus at beta 0.5 gave P = 0.528 against the exact 0.4638)."""
        old = row[x]
        local = []
        step = 2.0 * math.pi / self.N
        for k in range(self.N):
            row[x] = step * k
            local.append(math.fsum(self._s(self.trace(*h)) for h in held))
        low = min(local)
        weights = [math.exp(low - a) for a in local]
        u = self.random.uniform() * math.fsum(weights)
        k, total = 0, weights[0]
        while total < u and k < self.N - 1:
            k += 1
            total += weights[k]
        row[x] = step * k
        return int(abs(math.remainder(row[x] - old, 2.0 * math.pi)) > 1e-9)

    def _sweep_su3(self, delta):
        """Cabibbo-Marinari sweep across embedded SU(2) subgroups (0, 1), (0, 2) and (1, 2) with re-unitarization."""
        accepted = 0
        rng = self.random
        for mu in range(self.dims):
            row = self.U[mu]
            for x in range(self.sites):
                staples = self._su3_staple_matrices(x, mu)
                cur = list(row[x])
                before = math.fsum(self._s(_su3_re_trace_mul(cur, w)) for w in staples)
                for a, b in _SU3_SUBGROUPS:
                    ru, rv, rw = rng.uniform(), rng.uniform(), rng.uniform()
                    z = 2.0 * rv - 1.0
                    phi = 2.0 * math.pi * rw
                    q = math.sqrt(max(0.0, 1.0 - z * z))
                    angle = delta * (2.0 * ru - 1.0)
                    c, s = math.cos(angle), math.sin(angle)
                    a0, a1, a2, a3 = c, s * q * math.cos(phi), s * q * math.sin(phi), s * z
                    prop = cur.copy()
                    for j in range(3):
                        ia = 2 * (3 * a + j)
                        ib = 2 * (3 * b + j)
                        uar, uai = cur[ia], cur[ia + 1]
                        ubr, ubi = cur[ib], cur[ib + 1]
                        prop[ia] = (a0 * uar - a3 * uai) + (a2 * ubr - a1 * ubi)
                        prop[ia + 1] = (a0 * uai + a3 * uar) + (a2 * ubi + a1 * ubr)
                        prop[ib] = (-a2 * uar - a1 * uai) + (a0 * ubr + a3 * ubi)
                        prop[ib + 1] = (-a2 * uai + a1 * uar) + (a0 * ubi - a3 * ubr)
                    after = math.fsum(self._s(_su3_re_trace_mul(prop, w)) for w in staples)
                    change = after - before
                    if change <= 0.0 or rng.uniform() < math.exp(-change):
                        cur = prop
                        before = after
                        accepted += 1
                row[x] = _su3_reunitarize(cur)
        return accepted

    def sweep(self, delta, measure=False):
        """One sweep over the links, Metropolis, Cabibbo-Marinari or heat-bath (A10.44); returns accepted updates."""
        if self.group == "su3":
            return self._sweep_su3(delta)
        accepted = 0
        rng = self.random
        staples_table = self._staples_table
        for mu in range(self.dims):
            row = self.U[mu]
            st_mu = staples_table[mu]
            for x in range(self.sites):
                held = st_mu[x]
                if self.N is not None:  # A10.44: Z_N by heat-bath, the new value drawn from all N with weight exp(-S)
                    accepted += self._heat_bath(row, x, held)
                    continue
                before = math.fsum(self._s(self.trace(*h)) for h in held)
                old = row[x]
                row[x] = self._propose(old, delta)
                after = math.fsum(self._s(self.trace(*h)) for h in held)
                change = after - before
                if change <= 0.0 or rng.uniform() < math.exp(-change):
                    accepted += 1
                else:
                    row[x] = old
        return accepted

    def run(self):
        """Thermalise with delta tuned toward an acceptance of one half, then measure each sweep (A10.39, A10.44)."""
        links = self.dims * self.sites
        proposals = 3 * links if self.group == "su3" else links
        delta = 1.0
        done = 0
        while done < self.thermalise:
            n = min(50, self.thermalise - done)
            acc = sum(self.sweep(delta) for _ in range(n))
            if self.N is None:
                delta = min(math.pi, delta * min(2.0, max(0.5, acc / (n * proposals) / 0.5)))
            done += n
        self.delta = delta
        count = self.sites * len(self.planes)
        self.plaquettes, self.actions = [], []
        acc = 0
        for _ in range(self.n_sweeps):
            acc += self.sweep(delta)
            traces = [self.trace(x, m, n) for x in range(self.sites) for m, n in self.planes]
            self.plaquettes.append(math.fsum(traces) / count)
            self.actions.append(math.fsum(self._s(p) for p in traces) / count)
        self.acceptance = acc / (self.n_sweeps * proposals)
        self.backend = "python"
        self.done = True

    def estimate(self, series):
        """The mean with its error sqrt(2 tau_int var / n) (A10.40), refused where Sokal's window does not close within
        half the run."""
        if not self.done:
            self.run()
        found = montecarlo.estimate(series)
        if montecarlo.WINDOW_FACTOR * found.time >= len(series) / 2:  # A10.40: the window closes within half the run
            raise FieldWorldError(
                "A10.40",
                f"the autocorrelation window of {self.name} does not close within half of "
                f"its {len(series)} sweeps (tau_int {found.time:.4g}): run more sweeps",
            )
        return found

    def reading(self, f, member):
        """`plaquette`: the mean of P with its error; `action`: S_E per plaquette with its error (A10.40)."""
        from mathematics.core.quantity import Dimension, Quantity

        if member == "plaquette":
            e = self.estimate(self.plaquettes if self.done else (self.run() or self.plaquettes))
            return Quantity(e.mean, Dimension(), e.error)
        if member == "action":
            e = self.estimate(self.actions if self.done else (self.run() or self.actions))
            return Quantity(e.mean, Dimension(), e.error)
        return None

    # -- an ensemble has no clock: it runs once, at the scene's first step
    def attach(self, step):
        return self

    def advance(self, t):
        if not self.done:
            self.run()


class GaugeHiggsEnsemble:
    """Coupled site Higgs and link gauge fields sampled with the Wilson-Higgs Euclidean action.

    Action: S_E = beta sum_plaquettes (1 - P) - kappa sum_{x,mu} Re tr(phi(x)^dagger U_mu(x) phi(x + mu)) / n.
    Supports `u1` (angles on sites and links) and `su2` (unit quaternions on sites and links) (A10.39, A10.40, A10.44).
    """

    method = "metropolis"

    def __init__(
        self,
        side,
        dims,
        group,
        beta,
        kappa,
        sweeps,
        thermalise,
        seed=1,
        name="the lattice gauge-Higgs field",
        *,
        use_c=False,
    ):
        if dims < 2:  # A10.44: a plaquette needs two axes
            raise FieldWorldError("A10.44", f"a lattice gauge-Higgs field needs two axes or more (got {dims})")
        if sweeps < 100 or thermalise < 0:  # A10.39: a run of measured sweeps after its thermalisation
            raise FieldWorldError("A10.39", f"an ensemble measures at least 100 sweeps (got {sweeps})")
        if group not in HIGGS_GROUPS:  # A10.44: the gauge-Higgs groups supported
            raise FieldWorldError("A10.44", f"the gauge-Higgs groups are u1 and su2 (got {group!r})")
        self.side, self.dims, self.group, self.name = int(side), int(dims), group, name
        self.beta, self.kappa = float(beta), float(kappa)
        self.sites = self.side ** self.dims
        self.n_sweeps, self.thermalise, self.seed = int(sweeps), int(thermalise), int(seed)
        self.use_c = bool(use_c)
        self.backend = "python"
        self.random = _Random(self.seed)
        unit = (1.0, 0.0, 0.0, 0.0) if group == "su2" else 0.0
        self.U = [[unit] * self.sites for _ in range(self.dims)]
        self.phi = [unit] * self.sites
        self.planes = [(m, n) for m in range(self.dims) for n in range(m + 1, self.dims)]
        self._fwd = [[self.shift(x, mu, 1) for x in range(self.sites)] for mu in range(self.dims)]
        self._bwd = [[self.shift(x, mu, -1) for x in range(self.sites)] for mu in range(self.dims)]
        self.done = False
        self.bodies, self.components = [], ["U", "phi"]

    def shift(self, x, mu, step=1):
        coords = []
        for _ in range(self.dims):
            coords.append(x % self.side)
            x //= self.side
        coords[mu] = (coords[mu] + step) % self.side
        out = 0
        for c in reversed(coords):
            out = out * self.side + c
        return out

    def trace(self, x, mu, nu):
        """Normalized plaquette trace Re tr U_p / n at site x in plane (mu, nu)."""
        U = self.U
        xm, xn = self._fwd[mu][x], self._fwd[nu][x]
        if self.group == "su2":
            p = _qmul(_qmul(U[mu][x], U[nu][xm]), _qmul(_qinv(U[mu][xn]), _qinv(U[nu][x])))
            return p[0]
        return math.cos(U[mu][x] + U[nu][xm] - U[mu][xn] - U[nu][x])

    def link_higgs_trace(self, x, mu):
        """Gauge-invariant hopping trace Re tr(phi(x)^dagger U_mu(x) phi(x + mu)) / n on link (x, mu)."""
        xm = self._fwd[mu][x]
        if self.group == "su2":
            prod = _qmul(_qmul(_qinv(self.phi[x]), self.U[mu][x]), self.phi[xm])
            return prod[0]
        return math.cos(self.U[mu][x] + self.phi[xm] - self.phi[x])

    def _local_link_action(self, x, mu):
        total = 0.0
        bwd = self._bwd
        for nu in range(self.dims):
            if nu == mu:
                continue
            a, b = (mu, nu) if mu < nu else (nu, mu)
            total += self.beta * (1.0 - self.trace(x, a, b))
            total += self.beta * (1.0 - self.trace(bwd[nu][x], a, b))
        return total - self.kappa * self.link_higgs_trace(x, mu)

    def _local_site_action(self, x):
        total = 0.0
        bwd = self._bwd
        for mu in range(self.dims):
            total -= self.kappa * self.link_higgs_trace(x, mu)
            total -= self.kappa * self.link_higgs_trace(bwd[mu][x], mu)
        return total

    def _propose(self, old, delta):
        if self.group == "su2":
            return _propose_su2(self.random, old, delta)
        return old + delta * (2.0 * self.random.uniform() - 1.0)

    def sweep(self, delta_u, delta_phi):
        """One joint Metropolis sweep over all links and all site Higgs fields; returns (acc_u, acc_phi)."""
        acc_u = 0
        rng = self.random
        for mu in range(self.dims):
            row = self.U[mu]
            for x in range(self.sites):
                before = self._local_link_action(x, mu)
                old = row[x]
                row[x] = self._propose(old, delta_u)
                after = self._local_link_action(x, mu)
                diff = after - before
                if diff <= 0.0 or rng.uniform() < math.exp(-diff):
                    acc_u += 1
                else:
                    row[x] = old
        acc_phi = 0
        for x in range(self.sites):
            before = self._local_site_action(x)
            old = self.phi[x]
            self.phi[x] = self._propose(old, delta_phi)
            after = self._local_site_action(x)
            diff = after - before
            if diff <= 0.0 or rng.uniform() < math.exp(-diff):
                acc_phi += 1
            else:
                self.phi[x] = old
        return acc_u, acc_phi

    def run(self):
        """Thermalise link and site step sizes toward acceptance 0.5, then measure each sweep (A10.39, A10.44)."""
        links = self.dims * self.sites
        delta_u, delta_phi = 1.0, 1.0
        done = 0
        while done < self.thermalise:
            n = min(50, self.thermalise - done)
            au = ap = 0
            for _ in range(n):
                du, dp = self.sweep(delta_u, delta_phi)
                au += du
                ap += dp
            delta_u = min(math.pi, delta_u * min(2.0, max(0.5, au / (n * links) / 0.5)))
            delta_phi = min(math.pi, delta_phi * min(2.0, max(0.5, ap / (n * self.sites) / 0.5)))
            done += n
        self.delta_u, self.delta_phi = delta_u, delta_phi
        pcount = self.sites * len(self.planes)
        self.plaquettes, self.link_higgs, self.actions = [], [], []
        total_au = total_ap = 0
        for _ in range(self.n_sweeps):
            du, dp = self.sweep(delta_u, delta_phi)
            total_au += du
            total_ap += dp
            psum = math.fsum(self.trace(x, m, n) for x in range(self.sites) for m, n in self.planes)
            lsum = math.fsum(self.link_higgs_trace(x, m) for x in range(self.sites) for m in range(self.dims))
            self.plaquettes.append(psum / pcount)
            self.link_higgs.append(lsum / links)
            self.actions.append((self.beta * (pcount - psum) - self.kappa * lsum) / self.sites)
        self.acceptance = total_au / (self.n_sweeps * links)
        self.higgs_acceptance = total_ap / (self.n_sweeps * self.sites)
        self.backend = "python"
        self.done = True

    def estimate(self, series):
        """Return mean and Sokal uncertainty sqrt(2 tau_int var / n) (A10.40)."""
        if not self.done:
            self.run()
        found = montecarlo.estimate(series)
        if montecarlo.WINDOW_FACTOR * found.time >= len(series) / 2:  # A10.40: the window closes within half the run
            raise FieldWorldError(
                "A10.40",
                f"the autocorrelation window of {self.name} does not close within half of "
                f"its {len(series)} sweeps (tau_int {found.time:.4g}): run more sweeps",
            )
        return found

    def reading(self, f, member):
        """Return Quantity with Sokal uncertainty for `plaquette`, `link_higgs`, or `action` (A10.40)."""
        from mathematics.core.quantity import Dimension, Quantity

        if not self.done:
            self.run()
        table = {"plaquette": self.plaquettes, "link_higgs": self.link_higgs, "action": self.actions}
        series = table.get(member)
        if series is None:
            return None
        e = self.estimate(series)
        return Quantity(e.mean, Dimension(), e.error)

    def attach(self, step):
        return self

    def advance(self, t):
        if not self.done:
            self.run()


def build(text):
    """A GaugeEnsemble from a world of the language's rows: a periodic grid, one `gauge` row and its `euclidean` rows."""
    from simulation.solvers import action_ir

    world = action_ir.decode(text)
    grids = [p for p in world.terms if p.kind == "grid"]
    links = [p for p in world.terms if p.kind == "gauge"]
    rows = [p for p in world.terms if p.kind == "euclidean"]
    others = [p for p in world.terms if p.kind not in ("grid", "gauge", "euclidean")]
    if len(grids) != 1 or len(links) != 1 or others or world.particles:
        raise FieldWorldError(
            "A10.44",
            "a world of a lattice gauge field holds one grid, one `gauge` row and its `euclidean` rows alone",
        )
    g = grids[0].data
    lows = [_f(c) for c in g["low"].components]
    highs = [_f(c) for c in g["high"].components]
    cells = g["cells"].n
    if g["boundary"].text != "periodic":  # A10.44: the plaquettes close around a torus
        raise FieldWorldError("A10.44", "a lattice gauge field lives on a periodic grid")
    widths = [(b - a) / cells for a, b in zip(lows, highs)]
    weight = math.prod(widths) * (_f(g["section"]) if "section" in g else 1.0)
    density = S.add(*[_to_symbolic(p.data["tree"]["tree"], world, world.axes) for p in rows])
    first = rows[0].data
    link = links[0]
    return GaugeEnsemble(
        cells,
        len(lows),
        link.data["group"].text,
        density,
        weight,
        first["sweeps"].n,
        first["thermalise"].n,
        first["seed"].n,
        link=link.label,
    )
