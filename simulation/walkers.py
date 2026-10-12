"""Walkers on a deck, as phase oscillators (Tier 9's stretch Q10; A9.29): a Scene system.

A deck is a held body (`add_body`, `add_spring`, `add_dashpot`). `add_walkers` puts N walkers on it: each has a
phase theta_i and a stepping frequency omega_i from a seeded Lorentzian. The deck's lateral force is the sum
F cos(theta_i), a drive of the deck's Oscillation (A9.4). Each step, before the deck moves, the deck's acceleration
y'' is read; the walkers' phases then advance by theta' = omega - beta y'' cos(theta) (engine/tier9_oscillation/
walkers.py, eq. 3), with the acceleration held through the step.

The reduction leaves out the walker's body and its foot's placement: a walker is a phase that pushes the deck, with
no mass and no place on the deck, and its force is F cos(theta) at the deck's place. It also leaves out the second
harmonic of the deck's motion (the 2 Omega term of Abdulrehem and Ott's saturation), the walkers' own variation of
gait from step to step, and the finite-N fluctuations that a Lorentzian sample of N walkers carries.

Departures recorded here: the phases and the order parameter are binary64 floats, and they are Quantities nowhere. The phase advance
is the midpoint rule with the acceleration of the step's start (second order in the step, error about (omega dt)^2),
and the walkers' force reads the phases of the step's start, so a Verlet step's second evaluation lags by one step.
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import NEWTON
from engine.tier9_oscillation import walkers as model
from simulation import oscillation


class WalkerForce:
    """The walkers' summed lateral force on their deck, a drive of the deck's Oscillation (A9.4)."""

    phase_walkers = True  # read by the closed forms, which decline a deck pushed this way (A9.29)

    def __init__(self, walker_set):
        self.walker_set = walker_set

    def at(self, time):
        return Vector2(Quantity(self.walker_set.force_value(), NEWTON), Quantity(0.0, NEWTON))  # along the deck's lateral axis


class WalkerSet:
    """N walkers: phases, stepping frequencies, the peak force and the phase coupling of each (A9.29)."""

    def __init__(self, name, deck_id, omegas, thetas, force, coupling):
        self.name, self.deck_id = name, deck_id
        self.omegas, self.thetas = omegas, thetas
        self.omega_bar = sum(omegas) / len(omegas)
        self.force, self.coupling = force, coupling
        self.pending = None  # the deck's acceleration at the step's start

    def force_value(self):
        return sum(self.force * math.cos(t) for t in self.thetas)

    def before(self, deck_acceleration):
        """A9.29: the phase reduction holds while beta |y''| stays below omega_bar, else the run is refused."""
        ratio = model.reduction_ratio(self.coupling, deck_acceleration, self.omega_bar)
        if ratio >= 1.0:  # A9.29: beta |y''| / omega_bar < 1, the reduction's small parameter
            raise oscillation.OscillationError(
                f"walkers {self.name}: beta |y''| / omega_bar = {ratio:.3f} is not below one, so the "
                "phase reduction does not hold (A9.29)"
            )
        self.pending = deck_acceleration

    def after(self, dt):
        """Advance every phase by the step, with the acceleration held at its value at the step's start."""
        a = self.pending
        if a is None:
            return
        self.thetas = [
            t + dt * model.phase_rate(w, self.coupling, a, t + 0.5 * dt * model.phase_rate(w, self.coupling, a, t))
            for t, w in zip(self.thetas, self.omegas)
        ]
        self.pending = None


class WalkersMixin:
    """The Scene's walkers as phase oscillators on decks (A9.29)."""

    def add_walkers(self, name, deck_id, count, centre, half_width, force, coupling, seed=1):
        """N walkers on the deck `deck_id`: stepping frequencies from a Lorentzian of `centre` (rad/s) and
        `half_width` (rad/s), each pushing with peak `force` (N) and phase coupling `coupling` (s/m). The
        frequencies and the starting phases are drawn from `seed`; the phases start uniform on the circle."""
        if name in self._walker_sets:
            raise ValueError(f"walkers {name} are already on the scene")
        if not self._oscillation.holds(deck_id):
            raise ValueError("walkers push a deck that a spring holds (A9.29)")
        omegas = model.lorentzian_frequencies(count, centre.value, half_width.value, seed)
        thetas = model.uniform_phases(count, seed + 1)
        walker_set = WalkerSet(name, deck_id, omegas, thetas, force.value, coupling.value)
        self._walker_sets[name] = walker_set
        self._oscillation.set_drive(deck_id, f"walkers {name}", WalkerForce(walker_set))
        self._oscillation.changed()
        return walker_set

    def walker_count(self, name):
        return len(self._walker_sets[name].thetas)

    def walker_phases(self, name):
        return list(self._walker_sets[name].thetas)

    def walker_order(self, name):
        """The order parameter r = |mean e^(i theta)|: about 1/sqrt(N) for phases spread at random."""
        return model.order_parameter(self._walker_sets[name].thetas)

    def walker_force(self, name):
        """The walkers' summed lateral force on the deck now, in newtons."""
        return Quantity(self._walker_sets[name].force_value(), NEWTON)

    def _walkers_before(self):
        for walker_set in self._walker_sets.values():
            deck = self.get_object(walker_set.deck_id)
            walker_set.before(self._oscillation.acceleration(self, deck)[0].value)  # A9.29: the lateral axis

    def _walkers_after(self):
        dt = self._step_size.value
        for walker_set in self._walker_sets.values():
            walker_set.after(dt)
