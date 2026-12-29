"""The scene's spacetime by the general solver: Einstein's equations evolved from the sources (simulation/numrel).

`set_spacetime("general_relativity")`, the default, routes a scene's sources and free bodies here. The sources are
black holes (punctures: mass, place, spin) that move and merge by the field equations; the geodesic bodies and light
rays are point bodies of negligible mass on the evolving grid, moved by their own action (particles.py). Nothing here
picks a known metric: the tree of solutions (Kerr-Newman, the weak field) is `theory tree`, chosen by the program.

Units: the run's length unit is L = G M / c^2 with M the sources' total mass, its time unit L / c. A source of radius
R > 0 that is not inside its own horizon radius (R > 2 G m / c^2) has matter the program has not described (a star's
fluid) and is refused (E809), as is a world
the grid cannot resolve within the run's budget (the sources' smallest horizon against the largest distance and the
time asked for). The error names `theory tree` as the program's own choice of a limit; the solver never takes it.

A charged source is a charged puncture: Maxwell's field evolves with the geometry from the closed-form slice of
`numrel.spacetime.charged_slice` (holes at rest, |Q| sqrt(G k) / c^2 < G m / c^2).

The test bodies' mass is 1e-6 of the total (A15b.6 as a labelled limit: their field is that fraction of the
sources'); a ray is a body of zero mass and momentum 1e-9. Their proper time is integrated from d tau / dt = alpha m / E
at each step. The grid: finest spacing m_min / 6 (NR2) out to the sources' reach, stretched to spacing 1 beyond, outer
face at four times the largest distance plus the light travel of the run (or 60, whichever is larger); axisymmetric
when every source and body lies on the z axis and moves along it.

This module also exposes `EvolvedAMR` (moving-mesh Berger-Oliger refinement via `simulation.numrel.boxes.Forest` in
SI units) and `EvolvedMatter` (symbolic matter actions and GRHD perfect fluids via `simulation.numrel.spacetime.Spacetime`).
"""

import math

from simulation.numrel import hydro
from simulation.numrel.boxes import Forest
from simulation.numrel.spacetime import NG, NumericalRelativityError, Spacetime

C = 299792458.0
G = 6.67430e-11
K_E = 8.9875517923e9   # 1 / (4 pi epsilon_0), N m^2 / C^2 (CODATA 2018)
BUDGET = 3e10   # grid points times steps: about an hour on ten cores at 1.5 us a point a stage
TEST_MASS = 1e-6
_FLUID_PRIMS = ("rho", "vx", "vy", "vz", "p", "eps")


class EvolvedError(ValueError):
    """Refusal raised when an evolved-spacetime world cannot be constructed or budgeted, carrying an error code."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _interp_rows(rows, tau):
    lo, hi = 0, len(rows) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if rows[mid][0] <= tau:
            lo = mid
        else:
            hi = mid
    if hi == lo:
        return 0, 0.0
    return lo, (tau - rows[lo][0]) / (rows[hi][0] - rows[lo][0])


def _triple(value, default=(0.0, 0.0, 0.0)):
    if value is None:
        return tuple(default)
    if isinstance(value, (int, float)):
        v = float(value)
        return (v, v, v)
    return tuple(float(c) for c in value)


class Evolved:
    """Full 3+1 BSSN evolved-spacetime backend coupling puncture black holes and test bodies in geometric units."""

    def __init__(self, sources, bodies, t_end=None):
        """sources: dicts with mass (kg), place (m), spin_vector (kg m^2/s, 3), charge (C), radius (m); bodies:
        dicts with name, place (m), velocity (m/s, timelike) or direction (null), null (bool); t_end: s."""
        self.M = sum(s["mass"] for s in sources)
        self.L = G * self.M / C ** 2
        L = self.L
        for s in sources:
            r_s = 2 * G * s["mass"] / C ** 2
            if s["radius"] > r_s:
                raise EvolvedError("E809", f"the source {s['name']!r} has a surface at {s['radius']:.4g} m, outside its "
                                           f"horizon radius {r_s:.4g} m: its matter (a star's fluid) is not described "
                                           f"in the program; give it as a black hole (radius 0) or choose `theory tree`")
            q = abs(s.get("charge", 0.0)) * math.sqrt(G * K_E) / C ** 2   # the charge as a length (G = c = 1)
            if q and q >= G * s["mass"] / C ** 2:
                raise EvolvedError("E809", f"the source {s['name']!r} has charge {s['charge']:.4g} C, at or past its "
                                           f"mass in geometric units (|Q| sqrt(G k) / c^2 = {q:.4g} m against "
                                           f"G m / c^2 = {G * s['mass'] / C ** 2:.4g} m): no horizon")
            if q and (any(s["spin_vector"]) or len(bodies)):
                raise EvolvedError("E809", f"the source {s['name']!r} is charged: charged holes start at rest without "
                                           f"spin and without test bodies here (the closed-form charged slice)")
        cm = [sum(s["mass"] * s["place"][a] for s in sources) / self.M for a in range(3)]
        self.cm = cm
        pts = [[(s["place"][a] - cm[a]) / L for a in range(3)] for s in sources] + \
              [[(b["place"][a] - cm[a]) / L for a in range(3)] for b in bodies]
        reach = max([math.sqrt(sum(c * c for c in p)) for p in pts] + [1.0])
        m_min = min(s["mass"] for s in sources) / self.M
        h_in = m_min / 6.01
        r_fine = max(2.0, max(math.sqrt(sum(c * c for c in p)) for p in pts[:len(sources)]) + 2.0)
        extent = max(60.0, 4 * reach)
        axisym = all(abs(p[0]) < 1e-12 and abs(p[1]) < 1e-12 for p in pts) and \
            all(abs(s["spin_vector"][0]) + abs(s["spin_vector"][1]) == 0.0 for s in sources) and \
            all(abs(v[0]) + abs(v[1]) == 0.0 for v in [b.get("velocity") or b.get("direction") for b in bodies])
        n_axis = 2 * (r_fine / h_in + max(0.0, extent - r_fine) / 1.0)
        self.points = (n_axis / 2) * n_axis * 9 if axisym else n_axis ** 3
        self.scale = (m_min * L, reach * L)
        if t_end is not None:
            self._budget(t_end)
        self.st = Spacetime(h_in=h_in, r_fine=r_fine, h_out=1.0, extent=extent, axisymmetric=axisym,
                            planes="", allow_unsolved_momentum=False)
        for s in sources:
            p = [(s["place"][a] - cm[a]) / L for a in range(3)]
            spin = [G * s["spin_vector"][a] / C ** 3 / L ** 2 for a in range(3)]
            q = s.get("charge", 0.0) * math.sqrt(G * K_E) / C ** 2 / L
            m = s["mass"] / self.M
            # a charged puncture's bare mass is sqrt(m^2 - Q^2) for the hole's own mass m (its ADM mass alone);
            # between several holes the Coulomb and gravitational binding shift the total by order m Q / d
            self.st.add_black_hole(math.sqrt(m * m - q * q), p, spin=spin, charge=q)
        self.bodies = []
        for b in bodies:
            p = [(b["place"][a] - cm[a]) / L for a in range(3)]
            mass = 0.0 if b["null"] else TEST_MASS
            self.st.add_body(mass, p, (0.0, 0.0, 0.0), radius=self._kernel_radius(p, h_in, r_fine, axisym))
            self.bodies.append(b)
        try:
            self.st.build()
        except NumericalRelativityError as err:
            raise EvolvedError("E809", str(err)) from None
        for k, b in enumerate(bodies):
            self._set_momentum(k, b)
        self.track = [(0.0, [self.st.body_state(k)[0] for k in range(len(bodies))],
                       [self._coordinate_velocity(k) for k in range(len(bodies))])]
        self.proper = [[0.0] for _ in bodies]
        self.holes = [[(0.0, tuple(h.track[-1][1]))] for h in self.st.holes]

    @staticmethod
    def _kernel_radius(p, h_in, r_fine, axisym):
        r = math.sqrt(sum(c * c for c in p))
        return max(3.0 * h_in, 3.0 * (h_in if r < r_fine else 1.0))

    def _set_momentum(self, k, b):
        """pi_i = m W gamma_ij V^j with the Eulerian velocity V = v / alpha on the first slice (beta = 0 there); a ray
        along its direction with |pi| = 1e-9 (its energy is then E = |pi|)."""
        st = self.st
        x = st.body_state(k)[0]
        chi, alpha = st.value("chi", *x), st.value("alpha", *x)
        g = 1.0 / chi   # the first slice is conformally flat: gamma_ij = delta_ij / chi
        if b["null"]:
            d = b["direction"]
            n = math.sqrt(g * sum(c * c for c in d))
            pi = [1e-9 * g * c / n for c in d]
        else:
            V = [b["velocity"][a] / C / alpha for a in range(3)]
            v2 = g * sum(c * c for c in V)
            if v2 >= 1.0:
                raise EvolvedError("E808", f"the body {b['name']!r} starts at or above the local speed of light")
            W = 1.0 / math.sqrt(1.0 - v2)
            pi = [TEST_MASS * W * g * c for c in V]
        for a in range(3):
            st.PS[6 * k + 3 + a] = pi[a]

    def _coordinate_velocity(self, k):
        """dx^i/dt = alpha gamma^ij pi_j / E - beta^i at the body (units of c)."""
        st = self.st
        x, pi = st.body_state(k)
        chi, alpha = st.value("chi", *x), st.value("alpha", *x)
        beta = [st.value(n, *x) for n in ("bx", "by", "bz")]
        gt = [st.value(n, *x) for n in ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")]
        m = [[gt[0], gt[1], gt[2]], [gt[1], gt[3], gt[4]], [gt[2], gt[4], gt[5]]]
        det = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] ** 2) - m[0][1] * (m[0][1] * m[2][2] - m[1][2] * m[0][2])
               + m[0][2] * (m[0][1] * m[1][2] - m[1][1] * m[0][2]))
        inv = [[(m[(i + 1) % 3][(j + 1) % 3] * m[(i + 2) % 3][(j + 2) % 3]
                 - m[(i + 1) % 3][(j + 2) % 3] * m[(i + 2) % 3][(j + 1) % 3]) / det for i in range(3)] for j in range(3)]
        gu = [[chi * inv[i][j] for j in range(3)] for i in range(3)]
        mass = 0.0 if self.bodies[k]["null"] else TEST_MASS
        E = math.sqrt(mass ** 2 + sum(gu[i][j] * pi[i] * pi[j] for i in range(3) for j in range(3)))
        v = [alpha * sum(gu[i][j] * pi[j] for j in range(3)) / E - beta[i] for i in range(3)]
        return v, alpha * mass / E

    def _budget(self, t):
        steps = C * t / self.L / (0.25 * self.scale[0] / self.L / 6.01)
        if self.points * steps > BUDGET:
            raise EvolvedError("E809", f"the field equations on a grid fine enough for the smallest horizon "
                                       f"({self.scale[0]:.4g} m across {self.scale[1]:.4g} m) over {t:.4g} s need "
                                       f"about {self.points:.2g} points times {steps:.2g} steps, past the run's budget "
                                       f"of {BUDGET:.0e}: choose `theory tree` (the known solutions and the weak field, "
                                       f"a limit with its model error) or a shorter run")

    def advance(self, t):
        """Step the field equations to the scene's time t (s), recording the bodies and the holes at each step."""
        self._budget(t)
        tau = C * t / self.L
        st = self.st
        while st.t < tau - 1e-12:
            st.step(1)
            places = [st.body_state(k)[0] for k in range(len(self.bodies))]
            vels = []
            for k in range(len(self.bodies)):
                v, rate = self._coordinate_velocity(k)
                vels.append(v)
                self.proper[k].append(self.proper[k][-1] + st.dt * rate)
            if any(c != c for p in places for c in p):
                raise EvolvedError("E809", f"the evolution went unstable at t = {st.t * self.L / C:.4g} s")
            self.track.append((st.t, places, vels))
            for h, rec in zip(st.holes, self.holes):
                rec.append((st.t, tuple(h.track[-1][1])))

    def _at(self, rows, tau):
        return _interp_rows(rows, tau)

    def body(self, k, t):
        """(place m, velocity m/s, acceleration m/s^2, proper time s) of body k at the scene's time t."""
        self.advance(t)
        tau = C * t / self.L
        i, f = self._at(self.track, tau)
        j = min(i + 1, len(self.track) - 1)
        x = [(1 - f) * self.track[i][1][k][a] + f * self.track[j][1][k][a] for a in range(3)]
        v = [(1 - f) * self.track[i][2][k][a] + f * self.track[j][2][k][a] for a in range(3)]
        dtau = self.track[j][0] - self.track[i][0] or 1.0
        acc = [(self.track[j][2][k][a] - self.track[i][2][k][a]) / dtau for a in range(3)]
        tp = (1 - f) * self.proper[k][i] + f * self.proper[k][j]
        return ([x[a] * self.L + self.cm[a] for a in range(3)], [c * C for c in v],
                [c * C * C / self.L for c in acc], tp * self.L / C)

    def hole(self, k, t):
        self.advance(t)
        rows = self.holes[k]
        i, f = self._at(rows, C * t / self.L)
        j = min(i + 1, len(rows) - 1)
        x = [(1 - f) * rows[i][1][a] + f * rows[j][1][a] for a in range(3)]
        dtau = rows[j][0] - rows[i][0] or 1.0
        v = [(rows[j][1][a] - rows[i][1][a]) / dtau for a in range(3)]
        return [x[a] * self.L + self.cm[a] for a in range(3)], [c * C for c in v]


class EvolvedAMR:
    """Moving-mesh numerical relativity solver wrapping `simulation.numrel.boxes.Forest` in SI units.

    Converts puncture masses (kg), places (m), momenta (kg m/s), spins (kg m^2/s) and charges (C) into geometric units
    G = c = 1 with length scale L = G M / c^2, builds a nested hierarchy of Berger-Oliger moving boxes, and exposes
    SI-unit stepping and diagnostics.
    """

    def __init__(
        self,
        sources,
        *,
        h0=1.0,
        levels=2,
        outer_extent=None,
        finest_half=None,
        planes=None,
        courant=0.25,
        eta=1.0,
        ko=0.3,
        shift=0.25,
        gap=0.5,
        after_merger=None,
        auto_build=False,
    ):
        if not sources:
            raise EvolvedError("E809", "an AMR spacetime needs at least one black-hole source")
        if levels < 1:
            raise EvolvedError("E809", f"levels must be at least 1 (got {levels})")
        if h0 <= 0.0:
            raise EvolvedError("E809", f"coarse spacing h0 must be positive (got {h0})")

        self.sources = list(sources)
        self.M = sum(float(s["mass"]) for s in self.sources)
        if self.M <= 0.0:
            raise EvolvedError("E809", "total source mass must be positive")
        self.L = G * self.M / C ** 2
        self.T = self.L / C
        L = self.L

        places = [_triple(s.get("place") if "place" in s else s.get("position")) for s in self.sources]
        self.cm = [
            sum(float(s["mass"]) * places[k][a] for k, s in enumerate(self.sources)) / self.M
            for a in range(3)
        ]

        parsed = []
        for k, s in enumerate(self.sources):
            name = s.get("name", f"hole_{k}")
            m_kg = float(s["mass"])
            if m_kg <= 0.0:
                raise EvolvedError("E809", f"the source {name!r} has non-positive mass {m_kg:.4g} kg")
            radius = float(s.get("radius", 0.0))
            r_s = 2.0 * G * m_kg / C ** 2
            if radius > r_s:
                raise EvolvedError(
                    "E809",
                    f"the source {name!r} has surface radius {radius:.4g} m outside its horizon {r_s:.4g} m",
                )
            p_geom = tuple((places[k][a] - self.cm[a]) / L for a in range(3))
            mom_si = _triple(s.get("momentum"))
            mom_geom = tuple(mom_si[a] / (self.M * C) for a in range(3))
            spin_si = _triple(s.get("spin_vector") if "spin_vector" in s else s.get("spin"))
            spin_geom = tuple(G * spin_si[a] / (C ** 3 * L ** 2) for a in range(3))
            q_si = float(s.get("charge", 0.0))
            q_geom = q_si * math.sqrt(G * K_E) / (C ** 2 * L)
            m_geom = m_kg / self.M
            if abs(q_geom) >= m_geom:
                raise EvolvedError(
                    "E809",
                    f"the source {name!r} has charge {q_si:.4g} C at or past its mass in geometric units",
                )
            bare_mass = math.sqrt(m_geom * m_geom - q_geom * q_geom)
            parsed.append(
                {
                    "name": name,
                    "mass": bare_mass,
                    "position": p_geom,
                    "momentum": mom_geom,
                    "spin": spin_geom,
                    "charge": q_geom,
                }
            )

        if planes is None:
            z_sym = all(
                abs(h["position"][2]) < 1e-12
                and abs(h["momentum"][2]) < 1e-12
                and abs(h["spin"][0]) < 1e-12
                and abs(h["spin"][1]) < 1e-12
                for h in parsed
            )
            planes = "z" if z_sym else ""

        self.levels = int(levels)
        self.h0 = float(h0)
        self.planes = planes
        self.gap = float(gap)
        self.forest = Forest(
            self.h0,
            planes=planes,
            courant=courant,
            eta=eta,
            ko=ko,
            shift=shift,
            gap=self.gap,
            after_merger=after_merger,
        )
        for h in parsed:
            self.forest.add_black_hole(h["mass"], h["position"], h["momentum"], h["spin"], h["charge"])
        self._parsed = parsed
        self._configure_boxes(outer_extent=outer_extent, finest_half=finest_half)
        self.built = False
        self.holes = [[(0.0, h["position"])] for h in parsed]
        if auto_build:
            self.build()

    def _configure_boxes(self, *, outer_extent=None, finest_half=None):
        """Construct a valid nested hierarchy of boxes from level 0 down to `levels - 1`."""
        L_max = self.levels - 1
        h_finest = self.h0 / (2 ** L_max)
        m_min = min(h["mass"] for h in self._parsed)
        if finest_half is None:
            base_half = max(6.0 * h_finest, 2.0 * m_min)
            h_fine_vec = (base_half, base_half, base_half)
        else:
            h_fine_vec = _triple(finest_half)

        free = [a for a in range(3) if "xyz"[a] not in self.planes]
        positions = [h["position"] for h in self._parsed]
        max_pos = [max(abs(p[a]) for p in positions) for a in range(3)]

        # Plan boxes bottom-up (finest level to root) so every parent satisfies Forest._inside(child, parent).
        planned = {}
        child_specs = []
        for lev in range(L_max, 0, -1):
            h_l = self.h0 / (2 ** lev)
            if lev == L_max:
                half_l = [math.ceil(h_fine_vec[a] / h_l) * h_l for a in range(3)]
            else:
                h_child = self.h0 / (2 ** (lev + 1))
                reach_c = (NG + 1) * h_child
                half_l = [
                    math.ceil(
                        max(
                            2.0 * child_specs[0][1][a],
                            max(spec[1][a] for spec in child_specs) + reach_c + 2.0 * h_l,
                        )
                        / h_l
                    )
                    * h_l
                    for a in range(3)
                ]

            if len(positions) == 1:
                c0 = tuple(round(positions[0][a] / h_l) * h_l if a in free else 0.0 for a in range(3))
                specs = [(c0, tuple(half_l), 0)]
            else:
                sep_ok = True
                for i in range(len(positions)):
                    for j in range(i + 1, len(positions)):
                        near_all = all(
                            abs(positions[i][a] - positions[j][a]) <= 2.0 * half_l[a] + self.gap + 2.0 * h_l
                            for a in free
                        )
                        if near_all:
                            sep_ok = False
                            break
                    if not sep_ok:
                        break
                if sep_ok:
                    specs = []
                    for k, p in enumerate(positions):
                        ck = tuple(round(p[a] / h_l) * h_l if a in free else 0.0 for a in range(3))
                        specs.append((ck, tuple(half_l), k))
                else:
                    h_child = self.h0 / (2 ** (lev + 1)) if lev < L_max else 0.0
                    reach_c = (NG + 1) * h_child
                    merged_half = []
                    for a in range(3):
                        if a in free:
                            need = max_pos[a] + half_l[a]
                            for c_c, h_c, _ in child_specs:
                                need = max(need, abs(c_c[a]) + h_c[a] + reach_c + 2.0 * h_l)
                        else:
                            need = half_l[a]
                            for _, h_c, _ in child_specs:
                                need = max(need, h_c[a] + reach_c + 2.0 * h_l)
                        merged_half.append(math.ceil(need / h_l) * h_l)
                    specs = [((0.0, 0.0, 0.0), tuple(merged_half), None)]

            planned[lev] = specs
            child_specs = specs

        # Root box at level 0 centered at the origin.
        root_need = [max(max_pos[a] + 4.0 * self.h0, 6.0 * self.h0) for a in range(3)]
        if 1 in planned:
            h1 = self.h0 / 2.0
            reach1 = (NG + 1) * h1
            for c1, half1, _ in planned[1]:
                for a in range(3):
                    span = (abs(c1[a]) if a in free else 0.0) + half1[a] + reach1 + 2.0 * self.h0
                    root_need[a] = max(root_need[a], span)
        if outer_extent is not None:
            ext = _triple(outer_extent)
            root_need = [max(root_need[a], ext[a]) for a in range(3)]
        root_half = tuple(math.ceil(root_need[a] / self.h0) * self.h0 for a in range(3))

        self.forest.add_box(0, (0.0, 0.0, 0.0), root_half, hole=None)
        for lev in range(1, self.levels):
            for center, half, hole in planned[lev]:
                self.forest.add_box(lev, center, half, hole=hole)

    def build(self):
        """Solve initial data (if moving/spinning/charged) and build every box in the Forest."""
        if self.built:
            return self
        try:
            has_dynamic_id = any(
                any(h["momentum"]) or any(h["spin"]) or h["charge"] for h in self._parsed
            )
            if has_dynamic_id:
                h_finest = self.h0 / (2 ** (self.levels - 1))
                reach = max((math.sqrt(sum(c * c for c in h["position"])) for h in self._parsed), default=0.0)
                root_ext = max(self.forest.boxes[0].half)
                self.forest.initial_grid(h_finest, max(2.0, reach + 2.0), self.h0, root_ext)
            self.forest.build()
        except (NumericalRelativityError, ValueError) as err:
            raise EvolvedError("E809", str(err)) from None
        self.holes = [[(self.forest.t, tuple(pos))] for pos in self.forest.positions]
        self.built = True
        return self

    @property
    def t_geom(self):
        return self.forest.t

    @property
    def t_s(self):
        return self.forest.t * self.T

    def step(self, n=1):
        """Advance the coarsest level by `n` Berger-Oliger moving-mesh steps."""
        if not self.built:
            self.build()
        for _ in range(int(n)):
            self.forest.step()
            for k, pos in enumerate(self.forest.positions):
                if any(c != c for c in pos):
                    raise EvolvedError("E809", f"the AMR evolution went unstable at t = {self.t_s:.4g} s")
                self.holes[k].append((self.forest.t, tuple(pos)))
        return self

    def advance(self, t_s):
        """Step the Berger-Oliger hierarchy to physical time `t_s` (s)."""
        if not self.built:
            self.build()
        tau = C * float(t_s) / self.L
        while self.forest.t < tau - 1e-12:
            self.step(1)
        return self

    def hole(self, k, t_s=None):
        """Return `(position_m, velocity_m_s)` of puncture `k` at physical time `t_s` (or current time)."""
        if t_s is not None:
            self.advance(t_s)
            tau = C * float(t_s) / self.L
        else:
            if not self.built:
                self.build()
            tau = self.forest.t
        rows = self.holes[k]
        i, f = _interp_rows(rows, tau)
        j = min(i + 1, len(rows) - 1)
        x = [(1.0 - f) * rows[i][1][a] + f * rows[j][1][a] for a in range(3)]
        dtau = rows[j][0] - rows[i][0] or 1.0
        v = [(rows[j][1][a] - rows[i][1][a]) / dtau for a in range(3)]
        return [x[a] * self.L + self.cm[a] for a in range(3)], [c * C for c in v]

    def positions_si(self):
        """Current puncture positions in SI metres."""
        if not self.built:
            self.build()
        return [[pos[a] * self.L + self.cm[a] for a in range(3)] for pos in self.forest.positions]

    def box_summary(self):
        """Summary of the AMR box hierarchy: counts, grid dimensions, spacings, and tracked holes."""
        if not self.built:
            self.build()
        boxes = []
        total_points = 0
        for b in self.forest.boxes:
            h_geom = self.forest.h0 / (2 ** b.level)
            npt = b.st.npt if b.st is not None else 0
            total_points += npt
            boxes.append(
                {
                    "level": b.level,
                    "spacing_geom": h_geom,
                    "spacing_m": h_geom * self.L,
                    "center_geom": b.center,
                    "half_geom": b.half,
                    "hole": b.hole,
                    "nx": tuple(b.st.nx) if b.st is not None else None,
                    "points": npt,
                }
            )
        return {
            "t_geom": self.forest.t,
            "t_s": self.t_s,
            "levels": len({b.level for b in self.forest.boxes}),
            "box_count": len(self.forest.boxes),
            "total_points": total_points,
            "boxes": boxes,
        }


class EvolvedMatter:
    """First-principles bridge to `simulation.numrel.spacetime.Spacetime` for matter fields and GRHD fluids.

    Supports arbitrary symbolic matter actions (`add_field`), ideal-gas relativistic hydrodynamics (`add_fluid`),
    and optional black holes or point bodies in geometric units (G = c = 1).
    """

    def __init__(
        self,
        *,
        h_in=0.25,
        r_fine=4.0,
        h_out=1.0,
        extent=12.0,
        planes="",
        eta=1.0,
        ko=0.3,
        courant=0.25,
        axisymmetric=False,
        width=None,
        allow_unsolved_momentum=False,
        gravity=True,
        center=(0.0, 0.0, 0.0),
        excise=None,
        private_library=True,
    ):
        self.st = Spacetime(
            h_in=h_in,
            r_fine=r_fine,
            h_out=h_out,
            extent=extent,
            planes=planes,
            eta=eta,
            ko=ko,
            courant=courant,
            axisymmetric=axisymmetric,
            width=width,
            allow_unsolved_momentum=allow_unsolved_momentum,
            gravity=gravity,
            center=center,
            private_library=private_library,
            excise=excise,
        )

    def _require_unbuilt(self, action):
        if self.st.built:
            raise EvolvedError("E809", f"cannot {action} after build() has initialized the spacetime")

    def _require_built(self):
        if not self.st.built:
            self.build()

    def add_field(self, theory, initial):
        """Register a symbolic matter field (`FieldTheory`) and its starting data callable map."""
        self._require_unbuilt("add a field")
        self.st.add_field(theory, initial)
        return self

    def add_fluid(self, initial, gamma=2.0, rho_atm=1e-10, k_atm=100.0, metric=None):
        """Register a GRHD perfect fluid with equation of state p = (gamma - 1) rho eps."""
        self._require_unbuilt("add a fluid")
        self.st.add_fluid(initial, gamma=gamma, rho_atm=rho_atm, k_atm=k_atm, metric=metric)
        return self

    def add_black_hole(self, mass, position, momentum=(0.0, 0.0, 0.0), spin=(0.0, 0.0, 0.0), charge=0.0):
        """Register a black hole puncture in geometric units."""
        self._require_unbuilt("add a black hole")
        return self.st.add_black_hole(mass, position, momentum=momentum, spin=spin, charge=charge)

    def add_body(self, mass, position, momentum=(0.0, 0.0, 0.0), charge=0.0, radius=0.5):
        """Register a point body coupled to the metric and electromagnetic field."""
        self._require_unbuilt("add a body")
        return self.st.add_body(mass, position, momentum=momentum, charge=charge, radius=radius)

    def build(self):
        """Allocate grids, enforce resolution checks, and initialize fields, fluid, and metric."""
        if self.st.built:
            return self
        s = self.st.spec
        for h in self.st.holes:
            r = math.sqrt(sum(c * c for c in h.position))
            if r > s["r_fine"] or h.mass / 2.0 / s["h_in"] < 3.0:
                raise EvolvedError(
                    "E809",
                    f"NR2: the hole at {h.position} of mass {h.mass} needs r_fine >= {r:.4g} and m/2 >= 3 h_in",
                )
        try:
            self.st.build()
        except NumericalRelativityError as err:
            raise EvolvedError("E809", str(err)) from None
        return self

    @property
    def t(self):
        return self.st.t

    @property
    def dt(self):
        self._require_built()
        return self.st.dt

    @property
    def built(self):
        return self.st.built

    @property
    def names(self):
        self._require_built()
        return list(self.st.names)

    def step(self, n=1):
        """Advance the coupled spacetime and matter evolution by `n` RK4 steps."""
        self._require_built()
        for _ in range(int(n)):
            self.st.step(1)
            mid = self.st.npt // 2
            alpha_mid = self.st.U[17 * self.st.npt + mid]
            if alpha_mid != alpha_mid:
                raise EvolvedError("E809", f"the matter evolution went unstable at t = {self.st.t:.4g}")
            if self.st.fluid is not None:
                d_off = self.st.var("D") * self.st.npt
                d_mid = self.st.U[d_off + mid]
                if d_mid != d_mid:
                    raise EvolvedError("E809", f"the GRHD fluid went unstable at t = {self.st.t:.4g}")
        return self

    def advance(self, t_geom):
        """Step the evolution forward until geometric time `t_geom`."""
        self._require_built()
        target = float(t_geom)
        while self.st.t < target - 1e-12:
            self.step(1)
        return self

    def constraint_norm(self, exclude=None):
        """Return `(rms, max)` of the Hamiltonian constraint outside radius `exclude` of punctures."""
        self._require_built()
        return self.st.constraint_norm(exclude=exclude)

    def field_value(self, name, x=0.0, y=0.0, z=0.0):
        """Evaluate any evolved metric, matter field, or conserved fluid variable at `(x, y, z)`."""
        self._require_built()
        return self.st.value(name, float(x), float(y), float(z))

    def _interp_grid(self, arr, x, y, z, parity=(1, 1, 1)):
        """Tricubic Lagrange interpolation on a scalar or vector-component grid array `arr`."""
        st = self.st
        pos, sign = [float(x), float(y), float(z)], 1.0
        for a in range(3):
            if getattr(st.axes[a], "half", False) and not (st.axisymmetric and a == 1) and pos[a] < 0.0:
                pos[a] = -pos[a]
                sign *= parity[a]
        fr = [st.axes[a].index_of(pos[a]) for a in range(3)]
        base = [int(math.floor(f)) - 1 for f in fr]
        w = []
        for a in range(3):
            base[a] = min(max(base[a], 0), st.nx[a] - 4)
            t = fr[a] - base[a]
            w.append([math.prod((t - m) / (l - m) for m in range(4) if m != l) for l in range(4)])
        s = 0.0
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    s += w[0][a] * w[1][b] * w[2][c] * arr[st.index(base[0] + a, base[1] + b, base[2] + c)]
        return sign * s

    def fluid_primitives(self):
        """Recover all six primitive arrays `(rho, vx, vy, vz, p, eps)` from the pure-Python hydro kernel."""
        self._require_built()
        if self.st.fluid is None:
            raise EvolvedError("E809", "no fluid is registered on this EvolvedMatter instance")
        out = hydro.fluid_prims(self.st.core, self.st.U)
        npt = self.st.npt
        return {name: out[idx * npt : (idx + 1) * npt] for idx, name in enumerate(_FLUID_PRIMS)}

    def fluid_primitive(self, name, x=0.0, y=0.0, z=0.0):
        """Evaluate one fluid primitive (`rho`, `vx`, `vy`, `vz`, `p`, `eps`) at `(x, y, z)`."""
        if name not in _FLUID_PRIMS:
            raise EvolvedError("E809", f"unknown fluid primitive {name!r}; expected one of {_FLUID_PRIMS}")
        prims = self.fluid_primitives()
        parity = (-1 if name == "vx" else 1, -1 if name == "vy" else 1, -1 if name == "vz" else 1)
        return self._interp_grid(prims[name], x, y, z, parity=parity)

    def fluid_central_density(self):
        """Primitive rest-mass density rho at the grid center."""
        cx, cy, cz = self.st.center
        return self.fluid_primitive("rho", cx, cy, cz)

    def fluid_rest_mass(self):
        """Discrete finite-volume integral of conserved rest-mass density sqrt(gamma) D over the evolved interior."""
        self._require_built()
        if self.st.fluid is None:
            raise EvolvedError("E809", "no fluid is registered on this EvolvedMatter instance")
        st = self.st
        d_off = st.var("D") * st.npt
        j1x, j1y, j1z = st.axes[0].j1, st.axes[1].j1, st.axes[2].j1
        total = 0.0
        for k in range(NG, st.nx[2] - NG):
            dz = 1.0 / j1z[k]
            for j in range(NG, st.nx[1] - NG):
                dy = 1.0 / j1y[j]
                for i in range(NG, st.nx[0] - NG):
                    dx = 1.0 / j1x[i]
                    total += st.U[d_off + st.index(i, j, k)] * dx * dy * dz
        sym_factor = 1
        for a in range(3):
            if getattr(st.axes[a], "half", False) and not (st.axisymmetric and a == 1):
                sym_factor *= 2
        return total * sym_factor
