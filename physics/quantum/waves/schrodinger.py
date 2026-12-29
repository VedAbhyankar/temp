"""Schrodinger's equation by Crank-Nicolson steps, the tridiagonal solve by the Thomas algorithm,
and the evolution that checks the norm after each step.

The equation is i hbar d psi/dt = H psi (A14a.2). Crank-Nicolson, with the step dt:

    (1 + i dt H / 2 hbar) psi^(n+1) = (1 - i dt H / 2 hbar) psi^n.

The left side is tridiagonal. In exact arithmetic the step is unitary, because H is Hermitian,
so the norm is kept. In binary64 the norm drifts by rounding alone, and evolve refuses a step
whose drift exceeds the counted budget (errors.norm_budget).

Derivation: docs/notes/tier_notes/tier14a.md, "Crank-Nicolson, and why it keeps the norm".
"""

TIER = (14, "a")  # the tier that introduced this module

from mathematics.core.enforcement import PRECONDITION, enforce
from mathematics.core.quantity import Quantity, sqrt
from mathematics.geometry.complex_disc import (
    ComplexDisc,
    add,
    modulus,
    multiply,
    nonnegative_root,
    subtract,
)
from mathematics.geometry.complex_vector import ComplexVector
from physics.quantum.waves.constants import HBAR
from mathematics.analysis.grid_errors import norm_budget
from physics.quantum.waves.grid import hamiltonian, hamiltonian_bands


class StepBudgetError(ArithmeticError):
    """A step changed the norm by more than the counted rounding budget (A14a.2)."""


def thomas_solve(lower, diag, upper, rhs):
    """The x with A x = rhs, for a tridiagonal A, by the Thomas algorithm (A14a.2).

    lower[i] is A[i][i-1] (lower[0] is not used); diag[i] is A[i][i]; upper[i] is A[i][i+1]
    (upper[n-1] is not used). The forward sweep scales each row by its pivot; the back
    substitution then runs from the last point to the first. Each pivot is nonzero, since the
    leading minors of 1 + i dt H / 2 hbar do not vanish for Hermitian H.
    """
    n = len(diag)
    if not len(lower) == len(upper) == len(rhs) == n or n < 1:
        raise ValueError("a tridiagonal system holds one band and one right side per row")
    scaled_upper = [0j] * n  # c_i: the upper band divided by its pivot
    scaled_rhs = [0j] * n  # d_i: the right side after the forward sweep
    pivot = diag[0]
    scaled_upper[0] = upper[0] / pivot if n > 1 else 0j
    scaled_rhs[0] = rhs[0] / pivot
    for i in range(1, n):  # forward sweep: eliminate the lower band
        pivot = diag[i] - lower[i] * scaled_upper[i - 1]
        scaled_upper[i] = upper[i] / pivot if i < n - 1 else 0j
        scaled_rhs[i] = (rhs[i] - lower[i] * scaled_rhs[i - 1]) / pivot
    x = [0j] * n
    x[n - 1] = scaled_rhs[n - 1]  # back substitution: from the last point to the first
    for i in range(n - 2, -1, -1):
        x[i] = scaled_rhs[i] - scaled_upper[i] * x[i + 1]
    return x


def crank_nicolson_step(grid, psi, potential, mass, dt):
    """The wave function dt later, from (1 + i dt H / 2 hbar) psi' = (1 - i dt H / 2 hbar) psi,
    solved by the Thomas algorithm (A14a.2).

    dt: the step, s; potential: V_j at each point, J; mass: kg.
    """
    diag, off = hamiltonian_bands(grid, potential, mass)
    tau = dt / (2.0 * HBAR.value)  # dt / 2 hbar, dimensionless against H, A14a.2
    h_psi = hamiltonian(grid, psi, potential, mass)
    rhs = [psi[j] - 1j * tau * h_psi[j] for j in range(grid.n)]  # (1 - i tau H) psi
    lower = [1j * tau * off] * grid.n
    upper = [1j * tau * off] * grid.n
    left = [1.0 + 1j * tau * d for d in diag]  # the diagonal of (1 + i tau H)
    return thomas_solve(lower, left, upper, rhs)


def _float_norm_squared(grid, psi):
    """sum dx |psi_j|^2 in binary64: the guard of evolve's budget, which no reading uses (A14a.2).

    The readings of observables.py are ranges; the guard compares the drift of each step with the
    counted budget, which is itself an estimate, so it runs on the floats."""
    return sum(abs(p) ** 2 for p in psi) * grid.dx


def evolve(grid, psi, potential, mass, dt, steps):
    """Yield (k, psi_k) for k = 0 .. steps, each step dt after the last (A14a.2).

    A step whose norm drifts by more than norm_budget(n), relatively, raises StepBudgetError,
    so a run that breaks the rounding budget stops at the step that did it.
    """
    norm = _float_norm_squared(grid, psi)
    yield 0, psi
    for k in range(1, steps + 1):
        psi = crank_nicolson_step(grid, psi, potential, mass, dt)
        new_norm = _float_norm_squared(grid, psi)
        if abs(new_norm - norm) > norm_budget(grid.n) * norm:  # A14a.2: the step's drift
            raise StepBudgetError(
                f"step {k} changed the norm from {norm!r} to {new_norm!r}, beyond the "
                f"counted budget (A14a.2)"
            )
        norm = new_norm
        yield k, psi


_ZERO_Q = Quantity(0.0)


def _disc(value):
    """A complex binary64 number as an exact disc."""
    return ComplexDisc(value.real, value.imag)


def _mul_exact_q(a_q, b_q, c_q, e_q):
    """Product of two exact dimensionless discs `(a_q, b_q)` and `(c_q, e_q)` (A0.8).

    Matches `complex_disc.multiply` bit for bit when both radii are zero, because every
    radius product against zero evaluates to exact `Quantity(0.0)`.
    """
    re = a_q * c_q - b_q * e_q
    im = a_q * e_q + b_q * c_q
    reach = Quantity(re.radius) + Quantity(im.radius)
    return ComplexDisc(re.value, im.value, reach.upper)


def _mul_imag_exact_q(b_q, c_q, e_q):
    """Product of a pure imaginary exact disc `(0, b_q)` and an exact disc `(c_q, e_q)` (A0.8)."""
    re = _ZERO_Q - b_q * e_q
    im = _ZERO_Q + b_q * c_q
    reach = Quantity(re.radius) + Quantity(im.radius)
    return ComplexDisc(re.value, im.value, reach.upper)


def _factor_tridiagonal(lower, diag, upper):
    """Precompute Thomas pivots and scaled upper band for a fixed tridiagonal matrix (A14a.2)."""
    n = len(diag)
    pivots = [0j] * n
    scaled_upper = [0j] * n
    pivot = diag[0]
    pivots[0] = pivot
    scaled_upper[0] = upper[0] / pivot if n > 1 else 0j
    for i in range(1, n):
        pivot = diag[i] - lower[i] * scaled_upper[i - 1]
        pivots[i] = pivot
        scaled_upper[i] = upper[i] / pivot if i < n - 1 else 0j
    return pivots, scaled_upper


def _thomas_solve_factored(lower, pivots, scaled_upper, rhs_centres):
    """Solve `A x = rhs_centres` using hoisted Thomas factors in the exact same order as `thomas_solve`."""
    n = len(pivots)
    scaled_rhs = [0j] * n
    scaled_rhs[0] = rhs_centres[0] / pivots[0]
    for i in range(1, n):
        scaled_rhs[i] = (rhs_centres[i] - lower[i] * scaled_rhs[i - 1]) / pivots[i]
    x = [0j] * n
    x[n - 1] = scaled_rhs[n - 1]
    for i in range(n - 2, -1, -1):
        x[i] = scaled_rhs[i] - scaled_upper[i] * x[i + 1]
    return x


def _prepare_bounded_step(grid, potential, mass, dt):
    """Hoist Crank-Nicolson bands, discs, Thomas factors, and the A14a.2 symmetry check once."""
    diag, off = hamiltonian_bands(grid, potential, mass)
    tau = dt / (2.0 * HBAR.value)
    n = grid.n
    lower = [1j * tau * off] * n
    upper = [1j * tau * off] * n
    left = [1.0 + 1j * tau * d for d in diag]
    right_diag = [1.0 - 1j * tau * d for d in diag]
    right_off = -1j * tau * off
    symmetric = (
        all(d.real == 1.0 for d in left)
        and all(z.real == 0.0 for z in lower[1:])
        and all(z.real == 0.0 for z in upper[:-1])
        and all(lower[i].imag == upper[i - 1].imag for i in range(1, n))
    )
    enforce(
        "A14a.2",
        symmetric,
        "the matrix is I + i H with H real and symmetric",
        ValueError,
        lift=PRECONDITION,
    )
    left_d = [_disc(z) for z in left]
    lower_d = _disc(lower[0])
    upper_d = _disc(upper[0])
    right_diag_d = [_disc(z) for z in right_diag]
    right_off_d = _disc(right_off)
    left_q = [(Quantity(z.re), Quantity(z.im)) for z in left_d]
    right_diag_q = [(Quantity(z.re), Quantity(z.im)) for z in right_diag_d]
    lower_im_q = Quantity(lower_d.im)
    upper_im_q = Quantity(upper_d.im)
    right_off_im_q = Quantity(right_off_d.im)
    pivots, scaled_upper = _factor_tridiagonal(lower, left, upper)
    return (
        n,
        lower,
        pivots,
        scaled_upper,
        left_q,
        lower_im_q,
        upper_im_q,
        right_diag_q,
        right_off_im_q,
    )


def _step_with_bound_precomputed(precomputed, psi, psi_q=None):
    """One Crank-Nicolson step with its proven l2 residual bound using hoisted operators (A14a.2)."""
    (
        n,
        lower,
        pivots,
        scaled_upper,
        left_q,
        lower_im_q,
        upper_im_q,
        right_diag_q,
        right_off_im_q,
    ) = precomputed
    if psi_q is None:
        psi_q = [(Quantity(z.real), Quantity(z.imag)) for z in psi]
    rhs = [None] * n
    rhs_centres = [0j] * n
    for j in range(n):
        c_q, e_q = psi_q[j]
        a_q, b_q = right_diag_q[j]
        total = _mul_exact_q(a_q, b_q, c_q, e_q)
        if j > 0:
            pc, pe = psi_q[j - 1]
            total = add(total, _mul_imag_exact_q(right_off_im_q, pc, pe))
        if j < n - 1:
            nc, ne = psi_q[j + 1]
            total = add(total, _mul_imag_exact_q(right_off_im_q, nc, ne))
        rhs[j] = total
        rhs_centres[j] = complex(total.re, total.im)
    x = _thomas_solve_factored(lower, pivots, scaled_upper, rhs_centres)
    x_q = [(Quantity(z.real), Quantity(z.imag)) for z in x]
    squares = None
    for i in range(n):
        c_q, e_q = x_q[i]
        a_q, b_q = left_q[i]
        total = _mul_exact_q(a_q, b_q, c_q, e_q)
        if i > 0:
            pc, pe = x_q[i - 1]
            total = add(total, _mul_imag_exact_q(lower_im_q, pc, pe))
        if i < n - 1:
            nc, ne = x_q[i + 1]
            total = add(total, _mul_imag_exact_q(upper_im_q, nc, ne))
        residual = subtract(rhs[i], total)
        m = modulus(residual)
        square = m * m
        squares = square if squares is None else squares + square
    return x, nonnegative_root(squares).upper, x_q


def solve_shifted(lower, diag, upper, rhs):
    """The x of (I + i H) x = b, with H real and symmetric, by the Thomas algorithm in binary64,
    and the bound on its error from the residual b - A x computed in discs (A14a.2).

    lower, diag, upper: the bands of A = I + i H (lower[i] = A[i][i-1], upper[i] = A[i][i+1]),
    checked to have this form; rhs: a ComplexVector of discs enclosing b.

    Returns (x, bound): x the floats, and bound the upper end of the l2 norm of the residual's
    discs, sqrt(sum_i |r_i|^2) with |r_i| the modulus range of the residual's disc (modulus).

    Proof. Let A be the matrix taken with the stored band numbers as exact, and let b lie in the
    discs of rhs. Then x - x̂ = A^(-1) (b - A x̂). For H real and symmetric and y in C^n,
    Re <y, A y> = |y|^2, since <y, H y> is real; so |A y| |y| >= |y|^2 and ||A^(-1)||_2 <= 1.
    Hence ||x - x̂||_2 <= ||b - A x̂||_2, and the residual's discs enclose b - A x̂ for every b in
    rhs, so their l2 upper end bounds the error for every exact b in the discs. The residual is
    computed with multiply and subtract, so each disc encloses its exact entry (complex_disc).
    The Thomas sweep's own rounding is not in the bound: it is part of x̂ and the residual sees it.

    The precondition is that A = I + i H: a real unit diagonal, lower and upper bands that are
    imaginary and equal across each pair (A14a.2). A refused matrix would lift the bound's proof.
    """
    n = len(diag)
    symmetric = (
        all(d.real == 1.0 for d in diag)
        and all(z.real == 0.0 for z in lower[1:])
        and all(z.real == 0.0 for z in upper[:-1])
        and all(lower[i].imag == upper[i - 1].imag for i in range(1, n))
    )
    enforce(
        "A14a.2",
        symmetric,
        "the matrix is I + i H with H real and symmetric",
        ValueError,
        lift=PRECONDITION,
    )
    x = thomas_solve(lower, diag, upper, [z.centre for z in rhs])
    xd = [_disc(z) for z in x]
    squares = None
    for i in range(n):
        total = multiply(_disc(diag[i]), xd[i])
        if i > 0:
            total = add(total, multiply(_disc(lower[i]), xd[i - 1]))
        if i < n - 1:
            total = add(total, multiply(_disc(upper[i]), xd[i + 1]))
        residual = subtract(rhs[i], total)
        m = modulus(residual)
        square = m * m
        squares = square if squares is None else squares + square
    return x, nonnegative_root(squares).upper


def crank_nicolson_step_with_bound(grid, psi, potential, mass, dt):
    """The wave function dt later, as floats, with the bound on its error against the exact
    discrete step of the stored bands H~ (A14a.2; the rounding of the bands from the true H is the labelled
    estimate of docs/notes/tier_notes/tier14a.md): the right side (1 - i tau H~) psi is formed in discs, and the solve of
    solve_shifted gives the bound.

    Returns (psi', bound): the floats and the l2 bound on the step's error, for one step.
    The error of k steps is bounded by the sum of the k bounds, since the exact step is
    unitary: each step adds its own bound to the error of the state it starts from.
    """
    diag, off = hamiltonian_bands(grid, potential, mass)
    tau = dt / (2.0 * HBAR.value)
    n = grid.n
    lower = [1j * tau * off] * n
    upper = [1j * tau * off] * n
    left = [1.0 + 1j * tau * d for d in diag]
    right_diag = [1.0 - 1j * tau * d for d in diag]
    right_off = -1j * tau * off
    rhs = []
    for j in range(n):
        total = multiply(_disc(right_diag[j]), _disc(psi[j]))
        if j > 0:
            total = add(total, multiply(_disc(right_off), _disc(psi[j - 1])))
        if j < n - 1:
            total = add(total, multiply(_disc(right_off), _disc(psi[j + 1])))
        rhs.append(total)
    return solve_shifted(lower, left, upper, ComplexVector(rhs))


def evolve_bounded(grid, psi, potential, mass, dt, steps):
    """Yield (k, psi_k, radius_k) for k = 0 .. steps, with the l2 radius that bounds each state's
    distance from the exact discrete evolution (A14a.2).

    radius_0 = 0; radius_{k+1} = radius_k + bound_k, where bound_k is the step's bound of
    crank_nicolson_step_with_bound. The induction: e_{k+1} = A^(-1) B e_k + A^(-1) rho_k with
    ||A^(-1) B||_2 = 1 (the Cayley factor is unitary for the real symmetric stored H~), and ||A^(-1) rho_k||_2
    <= bound_k. The sum is rounded up by Quantity (A0.8).
    """
    radius = 0.0
    yield 0, psi, radius
    if steps <= 0:
        return
    precomputed = _prepare_bounded_step(grid, potential, mass, dt)
    psi_q = None
    for k in range(1, steps + 1):
        psi, bound, psi_q = _step_with_bound_precomputed(precomputed, psi, psi_q)
        radius = (Quantity(radius) + Quantity(bound)).upper
        yield k, psi, radius
