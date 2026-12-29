"""Systems of equations with no action: an ordinary differential system stepped by the Radau IIA rule, an algebraic
system solved by Newton's method, and a least value found by Newton's method on the gradient.

1. Radau IIA of three stages (Ehle 1969; Hairer and Wanner, Solving ODEs II, section IV.5, table 5.6) is a collocation
   rule of order 5 at the nodes c = (4 - sqrt 6)/10, (4 + sqrt 6)/10, 1. It is L-stable and stiffly accurate: the
   last stage is the step's end, so a component that relaxes in a time far below the step (a short-lived nucleus of a
   decay chain, a fast equilibrium) lands on its equilibrium and does not oscillate. The stages solve
   Z_i = h sum_j a_ij f(t + c_j h, y + Z_j) by the simplified Newton iteration with the Jacobian at the step's start.
2. The step's error is estimated by Richardson's rule: one step of h against two of h/2. For a rule of order p the
   gap between them is (2^p - 1) times the error of the two half steps, to the next order. The step is kept where the
   estimate is below atol + rtol |y| in every component, and the next h is chosen from it.
3. Newton's method for g(z) = 0 halves its step until the norm of g falls (a damped Newton method), so a start far
   from the root, or a step out of the domain of a logarithm, does not diverge.
4. A least value of F: Newton's method on grad F = 0, each step halved until F falls, and at the end the Hessian must
   be positive definite (Cholesky succeeds): a stationary point that is no minimum is refused.

5. A surface the rates cannot cross (a pressure that falls to zero as a power of the distance) ends the run where the
   step falls below the rounding of the independent variable; the zero is extrapolated from the last three values of
   the stopping expression, and the length of that extrapolation is the place's error estimate.

Every number here is a float. The rules give an error estimate without an enclosure; the callers label their
results estimates.
"""

TIER = (10, "")  # the tier that introduced this module: laws with no action, the `equation` row of annex C

import math

SQ6 = math.sqrt(6.0)
NODES = ((4.0 - SQ6) / 10.0, (4.0 + SQ6) / 10.0, 1.0)
RADAU = (((88.0 - 7.0 * SQ6) / 360.0, (296.0 - 169.0 * SQ6) / 1800.0, (-2.0 + 3.0 * SQ6) / 225.0),
         ((296.0 + 169.0 * SQ6) / 1800.0, (88.0 + 7.0 * SQ6) / 360.0, (-2.0 - 3.0 * SQ6) / 225.0),
         ((16.0 - SQ6) / 36.0, (16.0 + SQ6) / 36.0, 1.0 / 9.0))
ORDER = 5


class SolveError(ValueError):
    """A system the rules cannot solve: a singular matrix, a Newton iteration that does not converge, a step that
    falls below the rounding of the independent variable, or a stationary point that is no minimum."""


# ---- dense linear algebra of floats -------------------------------------------------------------------------------


def lu(matrix):
    """The LU factors of a square matrix with partial pivoting: (rows, pivots), or SolveError where it is singular."""
    n = len(matrix)
    a = [list(map(float, row)) for row in matrix]
    piv = list(range(n))
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        if a[p][c] == 0.0 or not math.isfinite(a[p][c]):
            raise SolveError("a singular matrix")
        if p != c:
            a[c], a[p] = a[p], a[c]
            piv[c], piv[p] = piv[p], piv[c]
        inv = 1.0 / a[c][c]
        row_c = a[c]
        for r in range(c + 1, n):
            f = a[r][c] * inv
            if f != 0.0:
                row = a[r]
                row[c] = f
                for k in range(c + 1, n):
                    row[k] -= f * row_c[k]
    return a, piv


def lu_solve(factors, right):
    """x with A x = right, A given by its LU factors."""
    a, piv = factors
    n = len(a)
    y = [float(right[piv[i]]) for i in range(n)]
    for i in range(n):
        row = a[i]
        s = y[i]
        for k in range(i):
            s -= row[k] * y[k]
        y[i] = s
    for i in reversed(range(n)):
        row = a[i]
        s = y[i]
        for k in range(i + 1, n):
            s -= row[k] * y[k]
        y[i] = s / row[i]
    return y


def solve(matrix, right):
    """Solution vector x of the dense linear system A x = right via partial-pivoting LU factorization."""
    return lu_solve(lu(matrix), right)


def cholesky_ok(matrix):
    """Whether a symmetric matrix is positive definite: its Cholesky factor exists with positive pivots."""
    n = len(matrix)
    low = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = matrix[i][j] - sum(low[i][k] * low[j][k] for k in range(j))
            if i == j:
                if not s > 0.0:
                    return False
                low[i][i] = math.sqrt(s)
            else:
                low[i][j] = s / low[j][j]
    return True


def _norm(v):
    return math.sqrt(sum(x * x for x in v))


# ---- Newton's method and the least value -------------------------------------------------------------------------


def newton(g, jac, z0, tol=1e-13, iterations=100):
    """z with g(z) = 0 (rule 3): damped Newton from z0, to a step below tol (|z| + |z0|) in every component (tol where
    z0 is 0). The scale is each unknown's own, so an unknown of 1e-21 (a wavenumber in 1/m) converges as one of 1 does."""
    z = list(map(float, z0))
    if not z:
        return z
    typical = [abs(v) or 1.0 for v in z]
    try:
        r = g(z)
    except (ValueError, ZeroDivisionError, OverflowError) as error:
        raise SolveError(f"the start {z} lies outside the equations' domain ({error})")
    for _ in range(iterations):
        step = solve(jac(z), [-x for x in r])
        size = _norm(r)
        scale = 1.0
        for _half in range(60):
            trial = [a + scale * b for a, b in zip(z, step)]
            try:
                rt = g(trial)
                if all(math.isfinite(x) for x in rt) and _norm(rt) <= size * (1.0 - 1e-4 * scale) or size == 0.0:
                    break
            except (ValueError, ZeroDivisionError, OverflowError):
                pass
            scale *= 0.5
        else:
            raise SolveError(f"Newton's method finds no smaller residual from {z}")
        z, r = trial, rt
        if all(abs(scale * b) <= tol * (abs(a) + u) for a, b, u in zip(z, step, typical)):
            return z
    raise SolveError(f"Newton's method does not converge in {iterations} steps; last residual {_norm(r):.3g}")


def least(f, grad, hess, z0, tol=1e-13, iterations=200):
    """z where f is least (rule 4): Newton on grad f = 0, each step halved until f falls; the Hessian at the end must be
    positive definite."""
    z = list(map(float, z0))
    typical = [abs(v) or 1.0 for v in z]
    try:
        fz = f(z)
    except (ValueError, ZeroDivisionError, OverflowError) as error:
        raise SolveError(f"the start {z} lies outside the domain of the function to make least ({error})")
    for _ in range(iterations):
        gz, hz = grad(z), hess(z)
        try:
            step = solve(hz, [-x for x in gz])
        except SolveError:
            step = [-x for x in gz]
        if sum(a * b for a, b in zip(step, gz)) >= 0.0:  # not a descent direction: the gradient's
            step = [-x for x in gz]
        scale = 1.0
        for _half in range(80):
            trial = [a + scale * b for a, b in zip(z, step)]
            try:
                ft = f(trial)
                if math.isfinite(ft) and ft <= fz:
                    break
            except (ValueError, ZeroDivisionError, OverflowError):
                pass
            scale *= 0.5
        else:
            break
        moved = all(abs(scale * b) <= tol * (abs(a) + u) for a, b, u in zip(z, step, typical))
        z, fz = trial, ft
        if moved:
            break
    if not cholesky_ok(hess(z)):
        raise SolveError(f"the stationary point {z} is no minimum: its Hessian is not positive definite")
    return z


# ---- the Radau IIA rule --------------------------------------------------------------------------------------------


def radau_step(f, jac, t, y, h, tol=1e-12):
    """One step of Radau IIA (rule 1) from (t, y) by h: the end y, or SolveError where Newton does not converge. The
    simplified Newton iteration (the Jacobian at the step's start) is tried first; where it does not contract (a rate
    far from linear over the step, such as Peebles's near full ionisation), the Jacobian is taken anew at the stages'
    last estimate in each sweep."""
    if len(y) == 0:  # a sweep of the independent variable alone: no stage to solve
        return []
    try:
        return _radau_newton(f, jac, t, y, h, tol, fresh=False)
    except SolveError:
        return _radau_newton(f, jac, t, y, h, tol, fresh=True)


def _stage_matrix(J, h, n, w):
    """The LU factors of the stages' Newton matrix I - h A (x) J in the variables' own scales: the unknown dz_r / w_r,
    the equation r divided by w_r. Unscaled, a rate of 1e21 beside a variable of order 1 (a star's luminosity beside
    theta) puts rows of 1e16 against rows of 1, and partial pivoting then sets the small variable's correction from
    the large rows: the iteration diverged."""
    m = 3 * n
    big = [[0.0] * m for _ in range(m)]
    for i in range(3):
        for j in range(3):
            hij = h * RADAU[i][j]
            for r in range(n):
                row = big[i * n + r]
                Jr = J[r]
                for c in range(n):
                    row[j * n + c] = -hij * Jr[c] * w[c] / w[r]
                if i == j:
                    row[j * n + r] += 1.0
    return lu(big)


def _scaled_solve(factors, residual, w, n):
    out = lu_solve(factors, [residual[k] / w[k % n] for k in range(len(residual))])
    return [out[k] * w[k % n] for k in range(len(out))]


def _radau_newton(f, jac, t, y, h, tol, fresh):
    n = len(y)
    m = 3 * n
    rate = f(t, y)
    w = [1e-300 + abs(v) + abs(h * r) for v, r in zip(y, rate)]  # each variable's scale over the step
    factors = _stage_matrix(jac(t, y), h, n, w)
    z = [0.0] * m
    scale = [1e-300 + abs(v) for v in y]
    last = None
    for sweep in range(30 if fresh else 12):
        if fresh and sweep > 0:
            factors = _stage_matrix(jac(t + h, [y[r] + z[2 * n + r] for r in range(n)]), h, n, w)
        fs = []
        for j in range(3):
            fs.append(f(t + NODES[j] * h, [y[r] + z[j * n + r] for r in range(n)]))
        residual = []
        for i in range(3):
            for r in range(n):
                residual.append(-(z[i * n + r] - h * sum(RADAU[i][j] * fs[j][r] for j in range(3))))
        dz = _scaled_solve(factors, residual, w, n)
        z = [a + b for a, b in zip(z, dz)]
        size = max(abs(dz[i * n + r]) / (scale[r] + abs(z[i * n + r]) + 1e-300) for i in range(3) for r in range(n))
        if not math.isfinite(size):
            raise SolveError("the stages diverge")
        if size <= tol:
            return [y[r] + z[2 * n + r] for r in range(n)]
        if last is not None and size > 0.9 * last and size > 1e3 * tol and not (fresh and sweep < 8):
            raise SolveError("the stages' Newton iteration does not contract")
        last = size
    raise SolveError("the stages' Newton iteration does not converge")


def integrate(f, jac, t0, y0, t1, rtol=1e-10, atol=None, h=None, until=None, record=None):
    """(t, y, error, t_error) at t1, or at the first zero of until(t, y) before t1, by Radau IIA with Richardson's
    control (rules 1 and 2). `error` is the sum of the steps' error estimates, component by component. `record(t, y)`
    sees each kept step.

    A zero that until crosses is found by bisection, and t_error is the rounding of t. A zero that the rates cannot
    cross (a surface where the state leaves the rates' domain, such as a pressure that reaches zero as a power of the
    distance) ends the run where the step falls below the rounding of t; t is then extrapolated to the zero from the
    last three kept values of until, g ~ (t_zero - t)^p, and t_error is the length of that extrapolation (rule 5)."""
    y = list(map(float, y0))
    n = len(y)
    atol = [1e-300] * n if atol is None else list(atol)
    span = t1 - t0
    if span == 0.0:
        return t0, y, [0.0] * n, 0.0
    direction = 1.0 if span > 0 else -1.0
    h = abs(span) / 100.0 if h is None else abs(h)
    t, err = t0, [0.0] * n
    g0 = None if until is None else until(t, y)
    kept = [] if until is None else [(t, g0)]
    tiny = 64.0 * 2.0 ** -52
    while (t1 - t) * direction > 0.0:
        h = min(h, abs(t1 - t))
        if h <= tiny * abs(t) or h < 1e-300:
            if until is not None:  # A10.42: the domain ends at the zero the step cannot cross (a surface, rule 5)
                gap = _extrapolated_gap(kept)
                return t + direction * gap, y, err, gap
            raise SolveError(f"the step fell below the rounding of the independent variable at {t:.6g}")
        try:
            full = radau_step(f, jac, t, y, direction * h)
            half = radau_step(f, jac, t, y, direction * h / 2.0)
            two = radau_step(f, jac, t + direction * h / 2.0, half, direction * h / 2.0)
        except (SolveError, ValueError, ZeroDivisionError, OverflowError):
            h *= 0.25
            continue
        est = [abs(a - b) / (2 ** ORDER - 1) for a, b in zip(two, full)]
        ratio = max(e / (atol[r] + rtol * max(abs(two[r]), abs(y[r]))) for r, e in enumerate(est)) if n else 0.0
        if not math.isfinite(ratio):
            h *= 0.25
            continue
        if ratio <= 1.0:
            t_new = t + direction * h
            if until is not None:
                g1 = until(t_new, two)
                if g0 == 0.0 or (g0 > 0.0) != (g1 > 0.0):
                    return _root(f, jac, until, t, y, direction * h, g0, err, est)
                g0 = g1
                kept = (kept + [(t_new, g1)])[-3:]
            t, y = t_new, two
            err = [a + b for a, b in zip(err, est)]
            if record is not None:
                record(t, y)
        h *= min(4.0, max(0.2, 0.9 * (max(ratio, 1e-12)) ** (-1.0 / (ORDER + 1))))
    return t, y, err, 0.0


def _extrapolated_gap(kept):
    """The distance from the last kept t to the zero of g, from its last three values, g ~ A (t_zero - t)^p: q = g / g'
    is then (t - t_zero) / p, linear in t, so t_zero - t = -q / (dq/dt) at the last point (rule 5)."""
    if len(kept) < 3:
        return 0.0
    (t0, g0), (t1, g1), (t2, g2) = kept
    try:
        d1, d2 = (g1 - g0) / (t1 - t0), (g2 - g1) / (t2 - t1)
        q1, q2 = 0.5 * (g0 + g1) / d1, 0.5 * (g1 + g2) / d2
        slope = (q2 - q1) / (0.5 * (t2 - t0))
        q_last = g2 / d2
        gap = -q_last / slope
    except ZeroDivisionError:
        return 0.0
    return abs(gap) if math.isfinite(gap) else 0.0


def _root(f, jac, until, t, y, h, g0, err, est):
    """The zero of until in a kept step from (t, y) by h, by bisection on the step's length."""
    low, high = 0.0, h
    y_at = y
    for _ in range(200):
        mid = 0.5 * (low + high)
        if mid == low or mid == high:
            break
        try:
            ym = radau_step(f, jac, t, y, mid)
            gm = until(t + mid, ym)
        except (SolveError, ValueError, ZeroDivisionError, OverflowError):
            high = mid
            continue
        if (gm > 0.0) == (g0 > 0.0) and gm != 0.0:
            low, y_at = mid, ym
        else:
            high = mid
        if abs(high - low) <= 4.0 * 2.0 ** -52 * max(abs(t), abs(h)):
            break
    if low > 0.0 and y_at is y:
        y_at = radau_step(f, jac, t, y, low)
    return t + low, y_at, [a + b for a, b in zip(err, est)], abs(high - low)
