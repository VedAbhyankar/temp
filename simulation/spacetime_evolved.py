"""The scene's spacetime by the general solver: Einstein's equations evolved from the sources (simulation/numrel).

`set_spacetime("general_relativity")`, the default, routes a scene's sources and free bodies here. The sources are
black holes (punctures: mass, place, spin) that move and merge by the field equations; the geodesic bodies and light
rays are point bodies of negligible mass on the evolving grid, moved by their own action (particles.c). Nothing here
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
"""

import math

from simulation.numrel.spacetime import NumericalRelativityError, Spacetime

C = 299792458.0
G = 6.67430e-11
K_E = 8.9875517923e9   # 1 / (4 pi epsilon_0), N m^2 / C^2 (CODATA 2018)
BUDGET = 3e10   # grid points times steps: about an hour on ten cores at 1.5 us a point a stage
TEST_MASS = 1e-6


class EvolvedError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class Evolved:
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
