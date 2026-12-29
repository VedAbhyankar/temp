"""Steps for a system in generalized coordinates: two baselines and two that keep
phase-space area, each with its Jacobian checked.

- forward_euler and rk4 step (q, q_dot) by the accelerations (Tiers 0 to 5's Euler, and
  classical Runge-Kutta of order 4);
- stormer_verlet steps (q, p) where H is separable with a constant mass matrix (A10.9):
  a half kick, a drift, a half kick;
- implicit_midpoint steps (q, p) for any H: z1 = z0 + h X((z0 + z1) / 2), X the phase
  velocity, solved by Newton's method with the duals' Jacobian.

A step's Jacobian, Phi = dz1/dz0, is taken by one dual seed per component of z0; a step is
symplectic when Phi^T Omega Phi = Omega, with Omega = [[0, I], [-I, 0]] (A10.7). Every step
works in either arithmetic: floats for the run, quantities for a check.

Derivation: docs/notes/tier_notes/tier10.md, "Steps that keep phase-space area".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.quantity import Quantity
from mathematics.linalg import linear
from physics.analytical.coordinates import PhaseState, State
from mathematics.core.numbers import is_proven, new_tag, seeded, slope

LAGRANGE = ("forward-euler", "rk4", "rk45")  # steps of (q, q_dot)
HAMILTON = ("stormer-verlet", "yoshida4", "implicit-midpoint")  # steps of (q, p)
ORDERS = {
    "forward-euler": 1,
    "rk4": 4,
    "rk45": 5,
    "stormer-verlet": 2,
    "yoshida4": 4,
    "implicit-midpoint": 2,
}
NEWTON_LIMIT = 40  # iterations before an implicit step is refused (A10.8)

# Fourth-order triple-jump Yoshida symplectic composition weights (Yoshida 1990):
# w1 = 1 / (2 - 2^(1/3)), w0 = 1 - 2 w1 so 2 w1 + w0 = 1 identically.
_YOSHIDA_W1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
_YOSHIDA_W0 = 1.0 - 2.0 * _YOSHIDA_W1

# Dormand-Prince 5(4) Butcher tableau coefficients (Dormand and Prince 1980).
_DP_A21 = 1.0 / 5.0
_DP_A31, _DP_A32 = 3.0 / 40.0, 9.0 / 40.0
_DP_A41, _DP_A42, _DP_A43 = 44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0
_DP_A51, _DP_A52, _DP_A53, _DP_A54 = 19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0
_DP_A61, _DP_A62, _DP_A63, _DP_A64, _DP_A65 = (
    9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0
)
_DP_B1, _DP_B3, _DP_B4, _DP_B5, _DP_B6 = (
    35.0 / 384.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0
)
_DP_E1, _DP_E3, _DP_E4, _DP_E5, _DP_E6, _DP_E7 = (
    71.0 / 57600.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0
)


class NotSeparableError(ValueError):
    """Stormer-Verlet asked of a system whose H is not separable with a constant M (A10.9)."""


class UnsolvedStepError(ValueError):
    """An implicit step whose equation Newton's method did not solve (A10.8)."""


def _add(xs, ys, h):
    return [x + h * y for x, y in zip(xs, ys)]


def forward_euler(system, state, dt):
    """q1 = q + h q_dot, q_dot1 = q_dot + h q_ddot: order 1, the known-bad baseline."""
    q, v, t = state.q, state.q_dot, state.t
    a = system.accelerations(q, v, t)
    return State(_add(q, v, dt), _add(v, a, dt), t + dt)


def rk4(system, state, dt):
    """Classical Runge-Kutta of order 4 on (q, q_dot); not symplectic (A10.7)."""
    q, v, t = state.q, state.q_dot, state.t
    half = 0.5 * dt
    a1 = system.accelerations(q, v, t)
    q2, v2 = _add(q, v, half), _add(v, a1, half)
    a2 = system.accelerations(q2, v2, t + half)
    q3, v3 = _add(q, v2, half), _add(v, a2, half)
    a3 = system.accelerations(q3, v3, t + half)
    q4, v4 = _add(q, v3, dt), _add(v, a3, dt)
    a4 = system.accelerations(q4, v4, t + dt)
    sixth = dt / 6.0
    q1 = [
        x + sixth * (k1 + 2.0 * k2 + 2.0 * k3 + k4) for x, k1, k2, k3, k4 in zip(q, v, v2, v3, v4)
    ]
    v1 = [
        x + sixth * (k1 + 2.0 * k2 + 2.0 * k3 + k4) for x, k1, k2, k3, k4 in zip(v, a1, a2, a3, a4)
    ]
    return State(q1, v1, t + dt)


def _dp5_stage(system, q, v, t, h, a1=None):
    """One Dormand-Prince 5(4) trial step of size `h`: returns (q5, v5, a7, err_q, err_v)."""
    if a1 is None:
        a1 = system.accelerations(q, v, t)
    k1q, k1v = v, a1
    q2 = [x + h * _DP_A21 * d for x, d in zip(q, k1q)]
    v2 = [x + h * _DP_A21 * d for x, d in zip(v, k1v)]
    k2q, k2v = v2, system.accelerations(q2, v2, t + 0.2 * h)
    q3 = [x + h * (_DP_A31 * d1 + _DP_A32 * d2) for x, d1, d2 in zip(q, k1q, k2q)]
    v3 = [x + h * (_DP_A31 * d1 + _DP_A32 * d2) for x, d1, d2 in zip(v, k1v, k2v)]
    k3q, k3v = v3, system.accelerations(q3, v3, t + 0.3 * h)
    q4 = [x + h * (_DP_A41 * d1 + _DP_A42 * d2 + _DP_A43 * d3) for x, d1, d2, d3 in zip(q, k1q, k2q, k3q)]
    v4 = [x + h * (_DP_A41 * d1 + _DP_A42 * d2 + _DP_A43 * d3) for x, d1, d2, d3 in zip(v, k1v, k2v, k3v)]
    k4q, k4v = v4, system.accelerations(q4, v4, t + 0.8 * h)
    q5s = [
        x + h * (_DP_A51 * d1 + _DP_A52 * d2 + _DP_A53 * d3 + _DP_A54 * d4)
        for x, d1, d2, d3, d4 in zip(q, k1q, k2q, k3q, k4q)
    ]
    v5s = [
        x + h * (_DP_A51 * d1 + _DP_A52 * d2 + _DP_A53 * d3 + _DP_A54 * d4)
        for x, d1, d2, d3, d4 in zip(v, k1v, k2v, k3v, k4v)
    ]
    k5q, k5v = v5s, system.accelerations(q5s, v5s, t + (8.0 / 9.0) * h)
    q6 = [
        x + h * (_DP_A61 * d1 + _DP_A62 * d2 + _DP_A63 * d3 + _DP_A64 * d4 + _DP_A65 * d5)
        for x, d1, d2, d3, d4, d5 in zip(q, k1q, k2q, k3q, k4q, k5q)
    ]
    v6 = [
        x + h * (_DP_A61 * d1 + _DP_A62 * d2 + _DP_A63 * d3 + _DP_A64 * d4 + _DP_A65 * d5)
        for x, d1, d2, d3, d4, d5 in zip(v, k1v, k2v, k3v, k4v, k5v)
    ]
    k6q, k6v = v6, system.accelerations(q6, v6, t + h)
    q_end = [
        x + h * (_DP_B1 * d1 + _DP_B3 * d3 + _DP_B4 * d4 + _DP_B5 * d5 + _DP_B6 * d6)
        for x, d1, d3, d4, d5, d6 in zip(q, k1q, k3q, k4q, k5q, k6q)
    ]
    v_end = [
        x + h * (_DP_B1 * d1 + _DP_B3 * d3 + _DP_B4 * d4 + _DP_B5 * d5 + _DP_B6 * d6)
        for x, d1, d3, d4, d5, d6 in zip(v, k1v, k3v, k4v, k5v, k6v)
    ]
    k7q, k7v = v_end, system.accelerations(q_end, v_end, t + h)
    err_q = [
        h * (_DP_E1 * d1 + _DP_E3 * d3 + _DP_E4 * d4 + _DP_E5 * d5 + _DP_E6 * d6 + _DP_E7 * d7)
        for d1, d3, d4, d5, d6, d7 in zip(k1q, k3q, k4q, k5q, k6q, k7q)
    ]
    err_v = [
        h * (_DP_E1 * d1 + _DP_E3 * d3 + _DP_E4 * d4 + _DP_E5 * d5 + _DP_E6 * d6 + _DP_E7 * d7)
        for d1, d3, d4, d5, d6, d7 in zip(k1v, k3v, k4v, k5v, k6v, k7v)
    ]
    return q_end, v_end, k7v, err_q, err_v


def rk45(system, state, dt, rtol=1e-9, atol=1e-12, max_substeps=2000):
    """Adaptive embedded Dormand-Prince 5(4) step on (q, q_dot) across `dt` with FSAL reuse.

    In float arithmetic, adapts internal substep size h to keep the local 5th-minus-4th error
    within `atol + rtol * max(|y0|, |y1|)`; in proven or dual arithmetic, evaluates a single
    fifth-order Dormand-Prince step across `dt` so dual derivatives stay branch-free (A10.7)."""
    q, v, t = list(state.q), list(state.q_dot), state.t
    if is_proven(q) or any(hasattr(x, "tag") for x in q):
        q1, v1, _, _, _ = _dp5_stage(system, q, v, t, dt)
        return State(q1, v1, t + dt)
    t_end = t + dt
    if dt == 0.0:
        return State(q, v, t)
    direction = 1.0 if dt > 0.0 else -1.0
    h = dt
    a_cached = None
    substeps = 0
    while direction * (t_end - t) > 1e-15 * max(1.0, abs(t_end)):
        if substeps >= max_substeps:
            raise UnsolvedStepError(
                f"adaptive rk45 step of {system.name} exceeded {max_substeps} substeps (A10.8)"
            )
        if direction * (t + h - t_end) > 0.0:
            h = t_end - t
        q1, v1, a_next, err_q, err_v = _dp5_stage(system, q, v, t, h, a_cached)
        err = 0.0
        for y0, y1, e in zip(q + v, q1 + v1, err_q + err_v):
            scale = atol + rtol * max(abs(y0), abs(y1))
            ratio = abs(e) / scale
            if ratio > err:
                err = ratio
        if err <= 1.0 or abs(h) <= 1e-14 * max(1.0, abs(dt)):
            t = t + h
            q, v, a_cached = q1, v1, a_next
            substeps += 1
            factor = 5.0 if err == 0.0 else min(5.0, max(0.2, 0.9 * (err ** -0.2)))
            h = h * factor
        else:
            factor = max(0.1, min(0.5, 0.9 * (err ** -0.25)))
            h = h * factor
    return State(q, v, t_end)


def yoshida4(system, phase, dt, mass=None):
    """Fourth-order symplectic triple-jump Yoshida composition of Stormer-Verlet (Yoshida 1990).

    Strictly symplectic and time-reversible for any step size h on separable Hamiltonians with
    constant mass matrix M (A10.7, A10.9)."""
    if mass is None:
        mass = separable_mass(system, phase.q, phase.t)  # A10.9
    step1 = stormer_verlet(system, phase, _YOSHIDA_W1 * dt, mass)
    step2 = stormer_verlet(system, step1, _YOSHIDA_W0 * dt, mass)
    step3 = stormer_verlet(system, step2, _YOSHIDA_W1 * dt, mass)
    return PhaseState(step3.q, step3.p, phase.t + dt)


def separable_mass(system, q, t):
    """M, checked constant with no term linear in the velocities, for Stormer-Verlet (A10.9):
    each dM/dq_k and each b_i must agree with zero at q, and T at rest with zero (a hoop
    turned by a motor has T0 = 1/2 m Omega^2 R^2 sin^2 theta, a force U leaves out);
    NotSeparableError otherwise."""
    mass, offset = system.mass_and_offset(q, t)
    for b in offset:
        if _surely_nonzero(b):  # A10.9: a term linear in q_dot makes H unseparable
            raise NotSeparableError(
                f"{system.name}'s L has a term linear in the velocities: H is not separable, "
                "and Stormer-Verlet does not apply (A10.9)"
            )
    proven = is_proven(q)
    rest = system._zero_velocities(q, proven)
    for k in range(len(q)):  # A10.9: forces would miss dT0/dq; a T0 of t alone (a body on a path) moves nothing
        tag = new_tag(proven)
        qs = list(q)
        qs[k] = seeded(qs[k], Quantity(1.0) if proven else 1.0, tag)
        if _surely_nonzero(slope(system.kinetic_energy(qs, rest, t), tag, q[k].dimension if proven else None)):
            raise NotSeparableError(
                f"{system.name} has kinetic energy at rest that moves with "
                f"{system.coordinates.names[k]}, its places moving with t: the step's forces, -dU/dq, "
                "would miss dT0/dq, and Stormer-Verlet does not apply (A10.9)"
            )
    for k in range(len(q)):
        tag = new_tag(proven)
        qs = list(q)
        qs[k] = seeded(qs[k], Quantity(1.0) if proven else 1.0, tag)
        moved, _ = system.mass_and_offset(qs, t)
        for row in moved:
            for entry in row:
                if _surely_nonzero(slope(entry, tag, q[k].dimension if proven else None)):
                    raise NotSeparableError(  # A10.9: M depends on the coordinates
                        f"{system.name}'s mass matrix depends on {system.coordinates.names[k]}: "
                        "H is not separable, and Stormer-Verlet does not apply (A10.9)"
                    )
    return mass


def _surely_nonzero(value):
    if isinstance(value, Quantity):
        return value.lower > 0.0 or value.upper < 0.0
    return value != 0.0


def forces(system, q, t):
    """dL/dq at any velocity, for a separable system: -sign dU/dq (A10.9)."""
    proven = is_proven(q)
    found = []
    for i in range(len(q)):
        tag = new_tag(proven)
        qs = list(q)
        qs[i] = seeded(qs[i], Quantity(1.0) if proven else 1.0, tag)
        u = system.potential_energy(qs, t)
        found.append(-(system.sign * slope(u, tag, q[i].dimension if proven else None)))
    return found


def stormer_verlet(system, phase, dt, mass=None):
    """A half kick, a drift, a half kick: p_half = p + h/2 F(q), q1 = q + h M^-1 p_half,
    p1 = p_half + h/2 F(q1). Symplectic for any h (A10.7); only for a separable H with a
    constant M (A10.9). mass: M, checked by separable_mass, if known."""
    q, p, t = phase.q, phase.p, phase.t
    if mass is None:
        mass = separable_mass(system, q, t)  # A10.9
    half = 0.5 * dt
    p_half = _add(p, forces(system, q, t), half)
    q1 = _add(q, linear.solve(mass, p_half), dt)
    p1 = _add(p_half, forces(system, q1, t + dt), half)
    return PhaseState(q1, p1, t + dt)


def phase_field(system, z, t):
    """X(z) = (dH/dp, -dH/dq) at the phase point z = (q, p), as one list."""
    n = len(z) // 2
    q_dot, p_dot = system.phase_velocity(list(z[:n]), list(z[n:]), t)
    return list(q_dot) + list(p_dot)


def field_jacobian(system, z, t):
    """dX/dz at z: one seed per component of z, each a column (A10.2)."""
    proven = is_proven(z)
    columns = []
    for j in range(len(z)):
        tag = new_tag(proven)
        zs = list(z)
        zs[j] = seeded(zs[j], Quantity(1.0) if proven else 1.0, tag)
        per = z[j].dimension if proven else None
        columns.append([slope(x, tag, per) for x in phase_field(system, zs, t)])
    return [[columns[j][i] for j in range(len(z))] for i in range(len(z))]


def implicit_midpoint(system, phase, dt):
    """z1 = z0 + h X((z0 + z1) / 2, t + h / 2), solved by Newton's method with the duals'
    Jacobian I - (h/2) dX/dz, taken at z0 and kept (A10.8). Symplectic for any H (A10.7)."""
    z0, t = list(phase.flat()), phase.t
    n2 = len(z0)
    middle_time = t + 0.5 * dt
    nominal = [_bottom(x) for x in z0]
    slopes = field_jacobian(system, nominal, _bottom(t))
    newton = [[(1.0 if i == j else 0.0) - 0.5 * _bottom(dt) * slopes[i][j] for j in range(n2)]
              for i in range(n2)]  # fmt: skip
    z1 = _add(z0, phase_field(system, z0, t), dt)
    n = n2 // 2
    previous = None
    for _ in range(NEWTON_LIMIT):
        middle = [0.5 * (a + b) for a, b in zip(z0, z1)]
        residual = [
            b - a - dt * x for a, b, x in zip(z0, z1, phase_field(system, middle, middle_time))
        ]
        correction = linear.general_solve(newton, residual)
        z1 = [x - c for x, c in zip(z1, correction)]
        # the test is relative within each block, q and p, which carry different units (a momentum of 1e6 kg m/s
        # beside a place of 1 m would otherwise be held to the place's rounding)
        size = max(_block(correction, z0, z1, 0, n), _block(correction, z0, z1, n, n2))
        if size <= 4e-16 or (previous is not None and size >= previous and size < 1e-12):
            break
        previous = size
    else:  # A10.8: an implicit step Newton's method did not solve is refused
        raise UnsolvedStepError(
            f"the implicit midpoint step of {system.name} at t = {t} did not converge in "
            f"{NEWTON_LIMIT} iterations (A10.8)"
        )
    return PhaseState(z1[:n], z1[n:], t + dt)


def _block(correction, z0, z1, lo, hi):
    """The largest correction of components lo..hi over that block's own scale (1 where the block is all zero)."""
    scale = max(max(abs(_bottom(x)) for x in z0[lo:hi]), max(abs(_bottom(x)) for x in z1[lo:hi])) or 1.0
    return max(abs(_bottom(c)) for c in correction[lo:hi]) / scale


def _bottom(x):
    """A number's float at the bottom of its jets, or a quantity's middle."""
    value = getattr(x, "value", x)
    return value


STEPS = {
    "forward-euler": forward_euler,
    "rk4": rk4,
    "rk45": rk45,
    "stormer-verlet": stormer_verlet,
    "yoshida4": yoshida4,
    "implicit-midpoint": implicit_midpoint,
}


def phase_step(system, method, dt, mass=None):
    """The step as a map of phase points (q, p) -> (q, p), whatever form it steps in."""
    if method == "stormer-verlet":
        return lambda phase: stormer_verlet(system, phase, dt, mass)
    if method == "yoshida4":
        return lambda phase: yoshida4(system, phase, dt, mass)
    if method == "implicit-midpoint":
        return lambda phase: implicit_midpoint(system, phase, dt)
    step = STEPS[method]
    return lambda phase: system.to_phase(step(system, system.to_state(phase), dt))


def step_jacobian(step, phase):
    """Phi = dz1/dz0 of one step at `phase`, one dual seed per component of z0 (A10.7)."""
    z0 = list(phase.flat())
    proven = is_proven(z0)
    n = len(z0) // 2
    columns = []
    for j in range(len(z0)):
        tag = new_tag(proven)
        zs = list(z0)
        zs[j] = seeded(zs[j], Quantity(1.0) if proven else 1.0, tag)
        moved = step(PhaseState(zs[:n], zs[n:], phase.t))
        per = z0[j].dimension if proven else None
        columns.append([slope(x, tag, per) for x in moved.flat()])
    return [[columns[j][i] for j in range(len(z0))] for i in range(len(z0))]


def symplectic_defect(jacobian):
    """Phi^T Omega Phi - Omega, entry (i, j) = sum_k (dq_k/dz_i dp_k/dz_j - dp_k/dz_i
    dq_k/dz_j) - Omega_ij: zero for a symplectic step (A10.7)."""
    n2 = len(jacobian)
    n = n2 // 2
    defect = [[None] * n2 for _ in range(n2)]
    for i in range(n2):
        for j in range(n2):
            total = None
            for k in range(n):
                term = jacobian[k][i] * jacobian[n + k][j] - jacobian[n + k][i] * jacobian[k][j]
                total = term if total is None else total + term
            omega = 1.0 if j == i + n else (-1.0 if i == j + n else 0.0)
            if isinstance(total, Quantity):
                omega = Quantity(omega, total.dimension) if omega else 0.0 * total.dimension
            defect[i][j] = total - omega
    return defect


def is_symplectic(defect):
    """Whether every entry of a defect agrees with zero within its range (A10.7)."""
    for row in defect:
        for entry in row:
            if isinstance(entry, Quantity):
                if entry.lower > 0.0 or entry.upper < 0.0:  # A10.7: surely nonzero
                    return False
            elif entry != 0.0:
                return False
    return True


def area_ratio(jacobian):
    """det Phi: how a step scales phase-space volume, 1 for a symplectic step (A10.7). By
    elimination with the largest middle in each column as the pivot, each swap a sign."""
    a = [list(row) for row in jacobian]
    n, sign, det = len(a), 1.0, None
    for j in range(n):
        best = max(range(j, n), key=lambda i: abs(_bottom(a[i][j])))
        if best != j:
            a[j], a[best], sign = a[best], a[j], -sign
        pivot = a[j][j]
        det = pivot if det is None else det * pivot
        for i in range(j + 1, n):
            factor = a[i][j] / pivot
            a[i] = [a[i][k] - factor * a[j][k] for k in range(n)]
    return det * sign
