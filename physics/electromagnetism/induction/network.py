"""Coupled circuits as lumped elements: loops with self and mutual inductances, resistances,
capacitors and sources, stepped by Kirchhoff's voltage law round each loop.

Round loop i, the EMFs add to zero:

    sum_j L_ij dI_j/dt + R_i I_i + q_i / C_i = EMF_i(t),   dq_i/dt = I_i

L is symmetric and positive definite, since (1/2) I^T L I is the field's energy; a Cholesky
factorization carried out with ranges checks it (A11.23). The step is the implicit midpoint
rule, second order and stable for every h, which keeps (1/2) I^T L I + (1/2) q^T C^-1 q exactly
when nothing resists or drives. A run is carried at the nominal values of its elements and
its state: ranges carried through a linear solve each step grow by the wrapping effect, past
any use within a few hundred steps. Its error is estimated from a run at half the step (A5.6).

Derivation: docs/notes/tier_notes/tier11b.md, "Two rings and a symmetric number" and "The circuit
is Tier 9's oscillator".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import SECOND, Quantity, require, sqrt
from mathematics.core.units_energy import JOULE
from physics.electromagnetism.charge.units import AMPERE, COULOMB, FARAD, HENRY, OHM, VOLT
from physics.electromagnetism.induction.flux import mutual_inductance_of_rings

ELASTANCE = VOLT / COULOMB  # 1/C, the inverse of a farad


def check_positive_definite(matrix):
    """Refuse an inductance matrix whose positive definiteness its ranges leave open, by a
    Cholesky factorization carried out with ranges: every pivot surely above zero (A11.23)."""
    size = len(matrix)
    for i in range(size):
        for j in range(size):
            if (matrix[i][j] - matrix[j][i]).radius < abs((matrix[i][j] - matrix[j][i]).value):
                raise ValueError("an inductance matrix is symmetric: M_ij = M_ji (A11.23)")
    unit = Quantity(1.0, matrix[0][0].dimension)  # the factorization is done in henries
    factor = [[None] * size for _ in range(size)]
    for i in range(size):
        for j in range(i + 1):
            total = matrix[i][j] / unit
            for k in range(j):
                total = total - factor[i][k] * factor[j][k]
            if i == j:
                if total.lower <= 0.0:  # A11.23: the field's energy must be above zero
                    raise ValueError("the inductance matrix may not be positive definite")
                factor[i][i] = sqrt(total)
            else:
                factor[i][j] = total / factor[j][j]
    return factor


def solve(matrix, vector):
    """x with matrix x = vector, by Gaussian elimination in the engine's ranges (no pivoting:
    the matrices here are symmetric positive definite)."""
    size = len(vector)
    rows = [list(row) + [value] for row, value in zip(matrix, vector)]
    for col in range(size):
        pivot = rows[col][col]
        for r in range(col + 1, size):
            ratio = rows[r][col] / pivot
            rows[r] = [a - ratio * b for a, b in zip(rows[r], rows[col])]
    answer = [None] * size
    for r in reversed(range(size)):
        total = rows[r][size]
        for c in range(r + 1, size):
            total = total - rows[r][c] * answer[c]
        answer[r] = total / rows[r][r]
    return answer


def nominal(quantity):
    """The quantity at its nominal value, its range dropped: the run's arithmetic (A5.6)."""
    return Quantity(quantity.value, quantity.dimension)


def _no_source(time):
    return Quantity(0.0, VOLT)


class CoupledCircuits:
    """Loops coupled through an inductance matrix, each with a resistance, a capacitor or
    none, and a source EMF_i(t) (Kirchhoff's voltage law round each loop).

    inductance: the symmetric matrix L_ij, in henries
    elastances: 1/C_i for each loop, zero where a loop has no capacitor
    sources: functions of the time, EMF_i(t) in volts, or None"""

    def __init__(self, inductance, resistances, elastances=None, sources=None, charges=None,
                 currents=None):  # fmt: skip
        size = len(resistances)
        for row in inductance:
            for entry in row:
                require(entry, HENRY, "an inductance")
        for value in resistances:
            require(value, OHM, "a resistance")
        check_positive_definite(inductance)  # A11.23
        self.inductance, self.resistances = inductance, list(resistances)
        zero = Quantity(0.0, ELASTANCE)
        self.elastances = list(elastances) if elastances else [zero] * size
        self.sources = [s or _no_source for s in sources] if sources else [_no_source] * size
        self.charges = list(charges) if charges else [Quantity(0.0, COULOMB)] * size
        self.currents = list(currents) if currents else [Quantity(0.0, AMPERE)] * size
        self.time = Quantity(0.0, SECOND)
        self.heat = Quantity(0.0, JOULE)
        self.supplied = Quantity(0.0, JOULE)
        self.charge_passed = [Quantity(0.0, COULOMB)] * size

    @classmethod
    def of_coaxial_rings(cls, rings, places, **options):
        """Rings on one axis at the given places along it, coupled by Maxwell's mutual
        inductance (A11.23); each ring's own resistance and self-inductance."""
        size = len(rings)
        matrix = [[None] * size for _ in range(size)]
        for i in range(size):
            matrix[i][i] = rings[i].inductance
            for j in range(i):
                gap = abs(places[i] - places[j])
                coupling = mutual_inductance_of_rings(rings[i].radius, rings[j].radius, gap)
                matrix[i][j] = matrix[j][i] = coupling
        return cls(matrix, [ring.resistance for ring in rings], **options)

    def energy(self):
        """(1/2) I^T L I + (1/2) sum q_i^2 / C_i: the magnetic and the electric energy."""
        size = len(self.currents)
        total = Quantity(0.0, JOULE)
        for i in range(size):
            for j in range(size):
                total = total + 0.5 * self.inductance[i][j] * self.currents[i] * self.currents[j]
            total = total + 0.5 * self.elastances[i] * self.charges[i] * self.charges[i]
        return total

    def step(self, h):
        """One step of the implicit midpoint rule (A5.6, A11.23, A11.28):

        (L/h + R/2 + S h/4) I1 = EMF(t + h/2) + (L/h - R/2 - S h/4) I0 - S q0,
        q1 = q0 + h (I0 + I1)/2"""
        size = len(self.currents)
        middle = self.time + 0.5 * h
        I0, q0 = [nominal(c) for c in self.currents], [nominal(c) for c in self.charges]
        L = [[nominal(e) for e in row] for row in self.inductance]
        R, S = [nominal(e) for e in self.resistances], [nominal(e) for e in self.elastances]
        left, right = [], []
        for i in range(size):
            row = [L[i][j] / h for j in range(size)]
            damping = 0.5 * R[i] + 0.25 * S[i] * h
            row[i] = row[i] + damping
            left.append(row)
            known = nominal(self.sources[i](middle)) - S[i] * q0[i]
            for j in range(size):
                known = known + L[i][j] / h * I0[j]
            right.append(known - damping * I0[i])
        new = [nominal(c) for c in solve(left, right)]
        for i in range(size):
            mean = 0.5 * (I0[i] + new[i])
            self.charges[i] = nominal(q0[i] + h * mean)
            self.charge_passed[i] = self.charge_passed[i] + h * mean
            self.heat = self.heat + h * R[i] * mean * mean
            self.supplied = self.supplied + h * self.sources[i](middle) * mean
        self.currents = new
        self.time = self.time + h
