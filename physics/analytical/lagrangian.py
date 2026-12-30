"""A system in generalized coordinates, and its equations of motion from one function,
L = T - U.

A system is given by its coordinates, its parameters, its potential energy U(q, t) and
either the places of its masses as functions of the coordinates, x_k(q, t), or its
kinetic energy T(q, q_dot, t) written by hand. From places the engine writes T itself:
one dual seed along (q_dot, 1) gives every velocity, x_dot = (dx/dq) q_dot + dx/dt, and
T = sum 1/2 m x_dot . x_dot. The Euler-Lagrange equations,
    d/dt (dL/dq_dot_i) = dL/dq_i,
expand to M q_ddot = dL/dq - C q_dot - d2L/dq_dot dt, each derivative one evaluation of
L at a state seeded by nested dual numbers, exact within its range (A10.2). For a system
given by places, Lagrange's two identities reduce them to
    sum_k m_k (dx_k/dq_i) . x_ddot_k = -dU/dq_i,
which needs fewer evaluations and gives the same q_ddot (both are tested).

Derivation: docs/notes/tier_notes/tier10.md, "The Euler-Lagrange equations by dual numbers".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity
from mathematics.linalg import linear
from physics.analytical.coordinates import PhaseState, State
from mathematics.core.numbers import Parameters, is_proven, new_tag, seeded, slope

_ONE = Quantity(1.0, DIMENSIONLESS)


class LagrangianSystem:
    """A system in generalized coordinates with L = T - U (A10.1).

    places(q, t, p): the place of each mass, a vector each; masses: their parameters' names.
    turns(q, t, p): the angle of each rigid body that turns; inertias: their names.
    kinetic(q, q_dot, t, p): T written by hand, in place of places (the general route).
    potential(q, t, p): U, of the coordinates and the time alone (A10.15).
    sign: 1 for L = T - U; -1 for the "what if" L = T + U, flagged (A10.1)."""

    def __init__(self, coordinates, parameters, potential, places=None, masses=(),
                 turns=None, inertias=(), kinetic=None, sign=1, name="a system"):  # fmt: skip
        if places is None and kinetic is None:  # A10.1: T comes from places or by hand
            raise ValueError(
                "a system needs the places of its masses or its kinetic energy (A10.1)"
            )
        if sign not in (1, -1):  # A10.1: L = T - U, or the "what if" L = T + U
            raise ValueError(f"L is T - U (sign 1) or the what-if T + U (sign -1), not {sign!r}")
        if getattr(potential, "__code__", None) and potential.__code__.co_argcount != 3:
            raise TypeError(  # A10.15: U of the places at one moment and of t alone
                "a potential is U(q, t, p): the coordinates at one moment and the time (A10.15)"
            )
        if places is not None and len(masses) == 0 and turns is None:
            raise ValueError("places need a mass each, named among the parameters")
        self.coordinates, self.name = coordinates, name
        self.places_of, self.masses, self.turns_of, self.inertias = places, masses, turns, inertias
        self.potential, self.kinetic, self.sign = potential, kinetic, sign
        self.parameters = dict(parameters)
        self._params = {True: Parameters(self.parameters, True),
                        False: Parameters(self.parameters, False)}  # fmt: skip
        self._param_masses = {
            proven: tuple(getattr(self._params[proven], n) for n in self.masses)
            for proven in (True, False)
        }
        self._param_inertias = {
            proven: tuple(getattr(self._params[proven], n) for n in self.inertias)
            for proven in (True, False)
        }
        self._linear_cache = None  # None = unchecked, False = nonlinear/time-dep, dict = verified constant M & J

    @property
    def what_if(self):
        """Whether L is the "what if" T + U: a system that falls up (A10.1)."""
        return self.sign == -1

    @property
    def from_places(self):
        """Whether T comes from the places of the masses (Lagrange's identities apply)."""
        return self.kinetic is None

    def p(self, proven):
        """The parameters in one arithmetic: quantities, or their middles as floats (A10.10)."""
        return self._params[proven]

    # --- energies -------------------------------------------------------------------

    def places(self, q, t):
        """The place of each mass now, for drawing and for T."""
        proven = is_proven(q)
        return self.places_of(q, t, self.p(proven)) if self.places_of else []

    def potential_energy(self, q, t):
        """U(q, t) (A10.15)."""
        return self.potential(q, t, self.p(is_proven(q)))

    def kinetic_energy(self, q, q_dot, t):
        """T: by hand, or sum 1/2 m x_dot . x_dot + 1/2 I alpha_dot^2 from the places."""
        proven = is_proven(q)
        p = self.p(proven)
        if self.kinetic is not None:
            return self.kinetic(q, q_dot, t, p)
        velocities, rates = self._motion(q, q_dot, t, proven)
        total = None
        for name, v in zip(self.masses, velocities):
            term = 0.5 * getattr(p, name) * v.dot(v)
            total = term if total is None else total + term
        for name, w in zip(self.inertias, rates):
            term = 0.5 * getattr(p, name) * w * w
            total = term if total is None else total + term
        return total

    def lagrangian(self, q, q_dot, t):
        """L = T - U, or T + U for the "what if" (A10.1)."""
        u = self.potential_energy(q, t)
        return self.kinetic_energy(q, q_dot, t) - self.sign * u

    def energy_function(self, q, q_dot, t):
        """h = sum q_dot_i dL/dq_dot_i - L: T + U where the places do not depend on t (A10.5)."""
        momenta = self.momenta(q, q_dot, t)
        total = -self.lagrangian(q, q_dot, t)
        for v, m in zip(q_dot, momenta):
            total = total + v * m
        return total

    def _motion(self, q, q_dot, t, proven):
        """Each mass's velocity and each body's turning rate, by one seed along (q_dot, 1):
        x(q + s q_dot, t + s), whose slope in s is x_dot."""
        tag = new_tag(proven)
        qs = [seeded(x, v, tag) for x, v in zip(q, q_dot)]
        ts = seeded(t, _ONE if proven else 1.0, tag)
        p = self.p(proven)
        per = SECOND if proven else None
        velocities = [slope(x, tag, per) for x in self.places_of(qs, ts, p)]
        turns = self.turns_of(qs, ts, p) if self.turns_of else []
        return velocities, [slope(a, tag, per) for a in turns]

    # --- the Euler-Lagrange equations ---------------------------------------------------

    def accelerations(self, q, q_dot, t, route=None):
        """q_ddot from the Euler-Lagrange equations, each derivative by nested duals (A10.2).

        route: "places" (Lagrange's identities) or "lagrangian" (M, C and dL/dq of L);
        by default the first where T comes from places."""
        route = route or ("places" if self.from_places else "lagrangian")
        if route == "places":
            mass, right = self._places_equations(q, q_dot, t)
        else:
            mass, right = self._lagrangian_equations(q, q_dot, t)
        return linear.solve(mass, right)  # A10.3: refused where a pivot may be zero

    def _lagrangian_equations(self, q, q_dot, t):
        """(M, f): M_ij = d2L/dq_dot_i dq_dot_j and f_i = dL/dq_i - d/ds (dL/dq_dot_i) along
        (q_dot, 0, 1), the C q_dot and d2L/dq_dot dt terms in one directional seed (A10.2)."""
        proven = is_proven(q)
        n, dims = len(q), self._dims(q, q_dot, proven)
        mass = [[None] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                inner, outer = new_tag(proven), new_tag(proven)
                v = list(q_dot)
                v[i] = seeded(v[i], self._unit(proven), inner)
                v[j] = seeded(v[j], self._unit(proven), outer)
                value = self.lagrangian(q, v, t)
                mass[i][j] = mass[j][i] = slope(slope(value, outer, dims["v"][j]), inner,
                                                dims["v"][i])  # fmt: skip
        right = []
        for i in range(n):
            across = new_tag(proven)
            qs = list(q)
            qs[i] = seeded(qs[i], self._unit(proven), across)
            by_q = slope(self.lagrangian(qs, q_dot, t), across, dims["q"][i])
            inner, along = new_tag(proven), new_tag(proven)
            qs = [seeded(x, v, along) for x, v in zip(q, q_dot)]
            ts = seeded(t, self._unit(proven), along)
            v = list(q_dot)
            v[i] = seeded(v[i], self._unit(proven), inner)
            value = self.lagrangian(qs, v, ts)
            in_time = slope(slope(value, along, dims["t"]), inner, dims["v"][i])
            right.append(by_q - in_time)
        return mass, right

    def _places_equations(self, q, q_dot, t):
        """(M, f) by Lagrange's identities: M_ij = sum m J_ik . J_jk (+ I for turns) and
        f_i = -sign dU/dq_i - sum m J_ik . a0_k, a0 the acceleration at q_ddot = 0 (A10.2).

        For the float run (`not proven`), systems whose `places_of` are verified strictly linear
        and time-independent (constant J, zero a0, no rotational terms) reuse the verified
        constant mass matrix M and compute only dU/dq_i per step via exact Jet seeds."""
        proven = is_proven(q)
        if not proven and self.turns_of is None:
            cache = self._linear_cache
            if cache is None:
                cache = self._linear_cache = self._check_linear_places(q, t)
            if cache is not False:
                p = self._params[False]
                n = len(q)
                sign = self.sign
                potential = self.potential
                right = []
                for i in range(n):
                    tag = new_tag(False)
                    qs = list(q)
                    qs[i] = seeded(qs[i], 1.0, tag)
                    right.append(-sign * slope(potential(qs, t, p), tag, None))
                return cache, right
        p = self.p(proven)
        jacobian, turn_jacobian, by_u = self._jacobians(q, t, proven, potential=True)
        inner, outer = new_tag(proven), new_tag(proven)
        qs = [seeded(seeded(x, v, inner), v, outer) for x, v in zip(q, q_dot)]
        one = self._unit(proven)
        ts = seeded(seeded(t, one, inner), one, outer)
        per = SECOND if proven else None
        a0 = [slope(slope(x, outer, per), inner, per) for x in self.places_of(qs, ts, p)]
        turns = self.turns_of(qs, ts, p) if self.turns_of else []
        alpha0 = [slope(slope(a, outer, per), inner, per) for a in turns]
        mass = self._mass_from(jacobian, turn_jacobian, p, proven)
        right = [
            -(self.sign * by_u[i])
            - self._projected(jacobian[i], turn_jacobian[i], a0, alpha0, proven)
            for i in range(len(q))
        ]
        return mass, right

    def _check_linear_places(self, q, t):
        """Verify once on two distinct (q, t) probes whether places_of is strictly linear in q
        with zero time-dependence (constant Jacobian J and a0 == 0 identically). Returns the
        cached float mass matrix M, or False when nonlinear or time-dependent."""
        if not q or self.turns_of is not None:
            return False
        p = self._params[False]
        try:
            # 1. Check t-dependence at q and shifted q
            tag_t = new_tag(False)
            ts = seeded(t, 1.0, tag_t)
            for x in self.places_of(list(q), ts, p):
                sl = slope(x, tag_t, None)
                if hasattr(sl, "components"):
                    if any(c != 0.0 for c in sl.components):
                        return False
                elif sl != 0.0:
                    return False

            # 2. Compute J at (q, t) and at perturbed (q + delta, t + 1.37)
            j1, _, _ = self._jacobians(q, t, False, potential=False)
            q2 = [x + 0.317 * (k + 1.0) for k, x in enumerate(q)]
            j2, _, _ = self._jacobians(q2, t + 1.37, False, potential=False)
            for row1, row2 in zip(j1, j2):
                for a, b in zip(row1, row2):
                    if hasattr(a, "components"):
                        if any(abs(x - y) > 1e-12 for x, y in zip(a.components, b.components)):
                            return False
                    elif abs(a - b) > 1e-12:
                        return False

            # 3. Verify a0 == 0 for an arbitrary nonzero velocity
            v_test = [0.73 * (k + 1.0) for k in range(len(q))]
            inner, outer = new_tag(False), new_tag(False)
            qs = [seeded(seeded(x, v, inner), v, outer) for x, v in zip(q2, v_test)]
            ts2 = seeded(seeded(t + 1.37, 1.0, inner), 1.0, outer)
            for x in self.places_of(qs, ts2, p):
                a0_val = slope(slope(x, outer, None), inner, None)
                if hasattr(a0_val, "components"):
                    if any(abs(c) > 1e-12 for c in a0_val.components):
                        return False
                elif abs(a0_val) > 1e-12:
                    return False

            return self._mass_from(j1, [[] for _ in j1], p, False)
        except Exception:  # noqa: BLE001
            return False

    def _jacobians(self, q, t, proven, potential=False):
        """dx_k/dq_i for each mass and d alpha_k/dq_i for each turning body, by one seed per
        coordinate; with `potential`, dU/dq_i from the same seeds (A10.2)."""
        p = self.p(proven)
        jacobian, turn_jacobian, by_u = [], [], []
        for i in range(len(q)):
            tag = new_tag(proven)
            qs = list(q)
            qs[i] = seeded(qs[i], self._unit(proven), tag)
            per = q[i].dimension if proven else None
            jacobian.append([slope(x, tag, per) for x in self.places_of(qs, t, p)])
            turns = self.turns_of(qs, t, p) if self.turns_of else []
            turn_jacobian.append([slope(a, tag, per) for a in turns])
            if potential:
                by_u.append(slope(self.potential(qs, t, p), tag, per))
        return jacobian, turn_jacobian, by_u

    def _mass_from(self, jacobian, turn_jacobian, p, proven=None):
        """M_ij = sum_k m_k J_ik . J_jk + sum_k I_k J_alpha_ik J_alpha_jk."""
        if proven is None:
            proven = getattr(p, "proven", False)
        n = len(jacobian)
        mass = [[None] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                mass[i][j] = mass[j][i] = self._projected(
                    jacobian[i], turn_jacobian[i], jacobian[j], turn_jacobian[j], proven
                )
        return mass

    def _projected(self, rows, turn_rows, vectors, rates, proven):
        """sum_k m_k row_k . vector_k + sum_k I_k turn_row_k rate_k."""
        total = None
        for m, a, b in zip(self._param_masses[proven], rows, vectors):
            total = _plus(total, m * a.dot(b))
        for inertia, a, b in zip(self._param_inertias[proven], turn_rows, rates):
            total = _plus(total, inertia * a * b)
        return total

    # --- momenta and the Legendre transform -------------------------------------------

    def momenta(self, q, q_dot, t):
        """p_i = dL/dq_dot_i, each by one seed (A10.2, A10.5)."""
        proven = is_proven(q)
        dims = self._dims(q, q_dot, proven)
        found = []
        for i in range(len(q)):
            tag = new_tag(proven)
            v = list(q_dot)
            v[i] = seeded(v[i], self._unit(proven), tag)
            found.append(slope(self.lagrangian(q, v, t), tag, dims["v"][i]))
        return found

    def mass_and_offset(self, q, t):
        """(M, b): L's part in the velocities is 1/2 q_dot^T M q_dot + b . q_dot (A10.4), M
        by nested seeds and b = dL/dq_dot at q_dot = 0 (A10.5). From places, M = sum m J^T J
        and b = sum m J^T dx/dt, by the same identities."""
        proven = is_proven(q)
        rest = self._zero_velocities(q, proven)
        if not self.from_places:
            mass, _ = self._lagrangian_equations(q, rest, t)
            return mass, self.momenta(q, rest, t)
        p = self.p(proven)
        jacobian, turn_jacobian, _ = self._jacobians(q, t, proven)
        drift, spin = self._motion(q, rest, t, proven)
        mass = self._mass_from(jacobian, turn_jacobian, p, proven)
        offset = [self._projected(jacobian[i], turn_jacobian[i], drift, spin, proven)
                  for i in range(len(q))]  # fmt: skip
        return mass, offset

    def velocities(self, q, p, t):
        """q_dot from the momenta, the Legendre transform inverted: q_dot = M^-1 (p - b)
        (A10.4, A10.5)."""
        mass, offset = self.mass_and_offset(q, t)
        return linear.solve(mass, [pi - bi for pi, bi in zip(p, offset)])

    def hamiltonian(self, q, p, t):
        """H(q, p, t) = p . q_dot - L, the Legendre transform of L (A10.5)."""
        q_dot = self.velocities(q, p, t)
        total = -self.lagrangian(q, q_dot, t)
        for v, m in zip(q_dot, p):
            total = total + v * m
        return total

    def phase_velocity(self, q, p, t):
        """(q_dot, p_dot) = (dH/dp, -dH/dq): q_dot from the momenta, and p_dot = dL/dq at
        that q_dot, since dH/dq at fixed p is -dL/dq at fixed q_dot (A10.5)."""
        proven = is_proven(q)
        q_dot = self.velocities(q, p, t)
        dims = self._dims(q, q_dot, proven)
        forces = []
        for i in range(len(q)):
            tag = new_tag(proven)
            qs = list(q)
            qs[i] = seeded(qs[i], self._unit(proven), tag)
            forces.append(slope(self.lagrangian(qs, q_dot, t), tag, dims["q"][i]))
        return q_dot, forces

    def to_phase(self, state):
        """A State in Hamilton's form: p = dL/dq_dot (A10.5)."""
        return PhaseState(state.q, self.momenta(state.q, state.q_dot, state.t), state.t)

    def to_state(self, phase):
        """A PhaseState in Lagrange's form: q_dot = M^-1 (p - b) (A10.5)."""
        return State(phase.q, self.velocities(phase.q, phase.p, phase.t), phase.t)

    # --- helpers --------------------------------------------------------------------------

    def _dims(self, q, q_dot, proven):
        """Each coordinate's, each velocity's and the time's dimension, for zero slopes."""
        if not proven:
            n = len(q)
            return {"q": [None] * n, "v": [None] * n, "t": None}
        return {"q": [x.dimension for x in q], "v": [v.dimension for v in q_dot], "t": SECOND}

    @staticmethod
    def _unit(proven):
        return _ONE if proven else 1.0

    def _zero_velocities(self, q, proven):
        if not proven:
            return [0.0] * len(q)
        return [0.0 * d for d in self.coordinates.velocity_dimensions()]

    def __repr__(self):
        return f"LagrangianSystem({self.name!r}, {self.coordinates})"


def _sum(terms):
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total


def _plus(a, b):
    if a is None:
        return b
    return a if b is None else a + b
