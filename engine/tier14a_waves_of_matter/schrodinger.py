"""Schrodinger's equation by Crank-Nicolson steps, the tridiagonal solve by the Thomas algorithm,
and the evolution that checks the norm after each step.

The equation is i hbar d psi/dt = H psi (A14a.2). Crank-Nicolson, with the step dt:

    (1 + i dt H / 2 hbar) psi^(n+1) = (1 - i dt H / 2 hbar) psi^n.

The left side is tridiagonal. In exact arithmetic the step is unitary, because H is Hermitian,
so the norm is kept. In binary64 the norm drifts by rounding alone, and evolve refuses a step
whose drift exceeds the counted budget (errors.norm_budget).

Derivation: docs/tier_notes/tier14a.md, "Crank-Nicolson, and why it keeps the norm".
"""

from engine.tier14a_waves_of_matter.constants import HBAR
from engine.tier14a_waves_of_matter.errors import norm_budget
from engine.tier14a_waves_of_matter.grid import hamiltonian, hamiltonian_bands
from engine.tier14a_waves_of_matter.observables import norm_squared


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


def evolve(grid, psi, potential, mass, dt, steps):
    """Yield (k, psi_k) for k = 0 .. steps, each step dt after the last (A14a.2).

    A step whose norm drifts by more than norm_budget(n), relatively, raises StepBudgetError,
    so a run that breaks the rounding budget stops at the step that did it.
    """
    norm = norm_squared(grid, psi)
    yield 0, psi
    for k in range(1, steps + 1):
        psi = crank_nicolson_step(grid, psi, potential, mass, dt)
        new_norm = norm_squared(grid, psi)
        if abs(new_norm - norm) > norm_budget(grid.n) * norm:  # A14a.2: the step's drift
            raise StepBudgetError(
                f"step {k} changed the norm from {norm!r} to {new_norm!r}, beyond the "
                f"counted budget (A14a.2)"
            )
        norm = new_norm
        yield k, psi
