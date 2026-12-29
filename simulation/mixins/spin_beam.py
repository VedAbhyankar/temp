"""Spin-one-half atoms in the Scene: a beam measured along a magnet's axis, and pairs measured in
a Bell test, drawn on the scene's clock.

The engine draws nothing (physics/quantum/spin imports no random module). Here each system holds
random.Random(seed), the seed recorded in the run, and every step draws a batch of atoms or
pairs from it, in a fixed order:

- beam, unpolarised: for each atom of the batch, two draws u, v give its state (from_uniform),
  then, for each atom of the batch, one draw gives its outcome. A fixed state takes one draw per
  atom, in the same batch order, with no state draws.
- pairs, singlet: for each pair of the batch, one draw chooses the setting (a or a', b or b' at
  the two sides, quarter each), then one draw gives the outcome pair (measure_pair).
- pairs, local model: for each pair, one draw chooses the setting, then two draws give the hidden
  unit vector (on_sphere), and the outcomes are alice's and bob's of physics/quantum/spin/local.

A step is the scene's step size; the system stands at the last whole step at or before the
scene's time (A12.66), as the dye grid does (simulation/grid_field.py). reset returns the
generator to its seed, so a run is reproduced from its seed alone.

The readings are simulation/observables/spin_readings.py's; their sigmas are binomial: a count of N
outcomes with probability p has sigma sqrt(N p (1 - p)), and a correlation E over N_k pairs has
sigma sqrt((1 - E^2) / N_k), the four sigmas adding in quadrature for S.
"""

import math
import random

from mathematics.core.quantity import Quantity
from mathematics.geometry.vector import Vector3
from physics.quantum.spin import local
from physics.quantum.spin.beam import measure_beam
from physics.quantum.spin.pauli import UNIT_TOLERANCE, on_sphere
from physics.quantum.spin.spinor import Spinor, from_uniform
from physics.quantum.spin.two_spin import in_plane, measure_pair, singlet

UNPOLARISED = "unpolarised"
MODELS = ("singlet", "local")  # A14c.2: the quantum singlet, or a local hidden-variable model


def _unit(direction, role):
    """A direction as a Vector3 of dimensionless components, checked to be a unit vector (A14c.1)."""
    if not hasattr(direction, "magnitude") or len(direction) != 3:  # A14c.1: three axes
        raise TypeError(f"{role} is a vector of three components, not {direction!r}")
    if abs(direction.magnitude().value - 1.0) > UNIT_TOLERANCE:  # A14c.1
        raise ValueError(f"{role} is a unit vector, not {direction!r} (A14c.1)")
    return direction


def _finite_degrees(degrees):
    numeric = isinstance(degrees, (int, float)) and not isinstance(degrees, bool)
    if not numeric or not math.isfinite(degrees):
        raise ValueError(f"an angle is a finite number of degrees, not {degrees!r}")  # A14c.1
    return math.radians(degrees)


def in_plane_direction(degrees):
    """A magnet's axis `degrees` from z in the x-z plane (A14c.1): (sin t, 0, cos t).

    A magnet turned by t about the y axis: 0 degrees is z, 90 is x.
    """
    t = _finite_degrees(degrees)
    return Vector3(Quantity(math.sin(t)), Quantity(0.0), Quantity(math.cos(t)))


def analyser_direction(degrees):
    """An analyser's direction `degrees` from x in the x-y plane, as the engine's standard CHSH
    angles are set (two_spin.standard_directions): a at 0, a' at -90, b at 135, b' at 45."""
    return in_plane(_finite_degrees(degrees))


def _untouched(system, role, assumption):
    """A setting is chosen before a run: refused once the system has drawn an atom or a pair."""
    if system.drawn:
        raise ValueError(
            f"{role} is chosen before a run: {system.name!r} has drawn {system.drawn} ({assumption})"
        )  # fmt: skip


def _batch(value, role):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:  # A12.66: a batch
        raise ValueError(f"{role} is a whole number of at least 1, not {value!r}")
    return value


def _count(value, role):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{role} is a whole number of at least 1, not {value!r}")
    return value


class SpinBeam:
    """A beam of n atoms measured along one axis, drawn `batch` atoms per step (A14c.1)."""

    kind = "spin beam"

    def __init__(self, name, n_atoms, seed, state, magnet_axis, batch, step):
        self.name, self.n_atoms, self.seed = name, n_atoms, seed
        self.state, self.axis = state, magnet_axis
        self.batch, self.tick = batch, step
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """The generator back at its seed; no atom drawn yet (A12.67)."""
        self.random = random.Random(self.seed)
        self.drawn = 0
        self.ticks = 0
        self.up = 0
        self.down = 0
        self.origin = getattr(self, "origin", 0.0)

    def advance_to(self, time):
        """Every whole step due by `time`, one batch per step (A12.66)."""
        due = math.floor((time.value - self.origin) / self.tick.value + 1e-9)
        while self.ticks < due and self.drawn < self.n_atoms:
            self._draw_batch(min(self.batch, self.n_atoms - self.drawn))
            self.ticks += 1

    def _draw_batch(self, size):
        if self.state == UNPOLARISED:
            states = []
            for _ in range(size):
                u, v = self.random.random(), self.random.random()
                states.append(from_uniform(u, v))
        else:
            states = [self.state] * size
        draws = [self.random.random() for _ in range(size)]
        for outcome in measure_beam(self.seed, states, self.axis, draws).outcomes:
            if outcome > 0:
                self.up += 1
            else:
                self.down += 1
        self.drawn += size


class SpinPairs:
    """n pairs in the Bell test's four settings, drawn `batch` pairs per step (A14c.2)."""

    kind = "spin pairs"

    def __init__(self, name, n_pairs, seed, model, settings, batch, step):
        self.name, self.n_pairs, self.seed, self.model = name, n_pairs, seed, model
        self.settings = settings  # (a, a', b, b')
        self.batch, self.tick = batch, step
        self.reset()

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        self.random = random.Random(self.seed)
        self.drawn = 0
        self.ticks = 0
        self.counts = [0, 0, 0, 0]  # per setting (a,b), (a,b'), (a',b), (a',b')
        self.sums = [0, 0, 0, 0]  # the sum of the outcome products per setting
        self.origin = getattr(self, "origin", 0.0)

    def advance_to(self, time):
        due = math.floor((time.value - self.origin) / self.tick.value + 1e-9)
        while self.ticks < due and self.drawn < self.n_pairs:
            self._draw_batch(min(self.batch, self.n_pairs - self.drawn))
            self.ticks += 1

    def _draw_batch(self, size):
        a, a_prime, b, b_prime = self.settings
        pairs_of = ((a, b), (a, b_prime), (a_prime, b), (a_prime, b_prime))
        singlet_state = singlet() if self.model == "singlet" else None
        for _ in range(size):
            k = min(int(self.random.random() * 4), 3)  # A14c.2: a setting, a quarter each
            first, second = pairs_of[k]
            if self.model == "singlet":
                s, t = measure_pair(singlet_state, first, second, self.random.random())
            else:
                hidden = on_sphere(self.random.random(), self.random.random())
                s, t = local.alice(first, hidden), local.bob(second, hidden)
            self.counts[k] += 1
            self.sums[k] += s * t
        self.drawn += size


def _settings(a, a_prime, b, b_prime):
    return tuple(_unit(v, role) for v, role in (
        (a, "the first side's direction a"),
        (a_prime, "the first side's direction a'"),
        (b, "the second side's direction b"),
        (b_prime, "the second side's direction b'"),
    ))  # fmt: skip


class SpinBeamMixin:
    """The Scene's calls for spin-one-half atoms and pairs."""

    def add_spin_beam(self, name, n_atoms, seed, state=UNPOLARISED, magnet_axis=None, batch=100):
        """A beam of `n_atoms` atoms `name`, in `state` ("unpolarised", or a Spinor each), measured
        along `magnet_axis` (a unit Vector3; the z axis if None), `batch` atoms per step (A14c.1)."""
        n_atoms = _count(n_atoms, "a beam's atoms")
        batch = _batch(batch, "a beam's batch")
        if state != UNPOLARISED and not isinstance(state, Spinor):
            raise ValueError(f"a beam's state is {UNPOLARISED!r} or a Spinor, not {state!r}")
        if magnet_axis is None:
            magnet_axis = Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0))
        magnet_axis = _unit(magnet_axis, "the magnet's axis")
        beam = SpinBeam(name, n_atoms, seed, state, magnet_axis, batch, self.step_size)
        return self.add_system(beam)

    def add_spin_pairs(self, name, n_pairs, seed, a, a_prime, b, b_prime, model="singlet",
                       batch=100):
        """`n_pairs` pairs `name` from a singlet ("singlet") or a local hidden-variable model
        ("local"), each pair measured at one of the settings a and a' (first side) and b and b'
        (second side), `batch` pairs per step (A14c.2)."""
        n_pairs = _count(n_pairs, "a run's pairs")
        batch = _batch(batch, "a run's batch")
        if model not in MODELS:
            raise ValueError(f"a model of {MODELS}, not {model!r} (A14c.2)")
        pairs = SpinPairs(name, n_pairs, seed, model, _settings(a, a_prime, b, b_prime), batch,
                          self.step_size)  # fmt: skip
        return self.add_system(pairs)


    def set_beam_axis(self, name, axis):
        """The magnet's axis of beam `name`, a unit Vector3, chosen before the beam draws an atom
        (A14c.1); a reset returns the beam to its seed, where the axis may be chosen again."""
        beam = spin_beam_of(self, name)
        axis = _unit(axis, "the magnet's axis")
        _untouched(beam, "the magnet's axis", "A14c.1")  # A14c.1
        beam.axis = axis
        return axis

    def set_pair_angles(self, name, a, a_prime, b, b_prime):
        """The four analyser directions of pair run `name` (unit Vector3s), chosen before the run
        draws a pair (A14c.2)."""
        pairs = spin_pairs_of(self, name)
        settings = _settings(a, a_prime, b, b_prime)
        _untouched(pairs, "the analysers' directions", "A14c.2")  # A14c.2
        pairs.settings = settings
        return settings

    def set_pair_model(self, name, model):
        """The model of pair run `name`, "singlet" or "local" (A14c.2), chosen before the run
        draws a pair."""
        pairs = spin_pairs_of(self, name)
        if model not in MODELS:
            raise ValueError(f"a model of {MODELS}, not {model!r} (A14c.2)")
        _untouched(pairs, "the model", "A14c.2")  # A14c.2
        pairs.model = model
        return model


def spin_beam_of(scene, name):
    """The beam `name` of the scene; ValueError if the system is not a beam."""
    system = scene.system(name)
    if not isinstance(system, SpinBeam):
        raise ValueError(f"the system {name!r} is not a spin beam")
    return system


def spin_pairs_of(scene, name):
    """The pairs `name` of the scene; ValueError if the system is not a pair run."""
    system = scene.system(name)
    if not isinstance(system, SpinPairs):
        raise ValueError(f"the system {name!r} is not a pair run")
    return system


__all__ = [
    "MODELS",
    "analyser_direction",
    "in_plane_direction",
    "SpinBeam",
    "SpinBeamMixin",
    "SpinPairs",
    "UNPOLARISED",
    "spin_beam_of",
    "spin_pairs_of",
]
