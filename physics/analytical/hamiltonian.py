"""The Hamiltonian of a Lagrangian system, by the Legendre transform.

With p_i = dL/dq_dot_i, H(q, p, t) = p . q_dot - L. For L = 1/2 q_dot^T M q_dot + b . q_dot
+ L_0 the momenta are p = M q_dot + b, so q_dot = M^-1 (p - b) and
    H = 1/2 (p - b)^T M^-1 (p - b) - L_0.
Where the places do not depend on t, b = 0 and L_0 = -U, and H = T + U, the spec's
form; in turning coordinates H is Jacobi's integral, T_2 - T_0 + U (A10.5). H is kept
along every path where L has no t. Hamilton's equations, q_dot = dH/dp and
p_dot = -dH/dq, are a flow in phase space that keeps area (Liouville).

Derivation: docs/notes/tier_notes/tier10.md, "The Hamiltonian and phase space".
"""

TIER = (10, "")  # the tier that introduced this module

from physics.analytical import integrators
from physics.analytical.coordinates import PhaseState


class HamiltonianSystem:
    """A Lagrangian system seen in Hamilton's form, (q, p) (A10.5)."""

    def __init__(self, lagrangian):
        self.lagrangian = lagrangian
        self.coordinates = lagrangian.coordinates
        self.name = lagrangian.name

    @classmethod
    def from_lagrangian(cls, system):
        return cls(system)

    def hamiltonian(self, phase):
        """H = p . q_dot - L at q_dot = M^-1 (p - b) (A10.5)."""
        return self.lagrangian.hamiltonian(phase.q, phase.p, phase.t)

    def velocities(self, phase):
        """dH/dp = q_dot, the Legendre transform inverted (A10.4)."""
        return self.lagrangian.velocities(phase.q, phase.p, phase.t)

    def forces(self, phase):
        """-dH/dq = p_dot, which is dL/dq at fixed q_dot (A10.5)."""
        return self.lagrangian.phase_velocity(phase.q, phase.p, phase.t)[1]

    def legendre(self, state):
        """A State (q, q_dot, t) as a PhaseState (q, p, t) (A10.5)."""
        return self.lagrangian.to_phase(state)

    def inverse_legendre(self, phase):
        """A PhaseState as a State (A10.4, A10.5)."""
        return self.lagrangian.to_state(phase)

    def is_separable(self, q, t):
        """Whether H = 1/2 p^T M^-1 p + U(q) with M constant, as Stormer-Verlet needs (A10.9)."""
        try:
            integrators.separable_mass(self.lagrangian, q, t)
        except integrators.NotSeparableError:
            return False
        return True

    def flow(self, phase):
        """(dH/dp, -dH/dq) at a phase point, as a PhaseState of rates."""
        q_dot, p_dot = self.lagrangian.phase_velocity(phase.q, phase.p, phase.t)
        return PhaseState(q_dot, p_dot, phase.t)
