"""A lattice of Ising spins in the Scene, sampled on the scene's clock.

The engine's lattice (engine/tier12_thermodynamics/ising.py) is swept by Metropolis's single
flips or Wolff's clusters. Here it is given a seed, a sweep time, settings that may change
or ramp during a run, and a record of each sweep's energy and magnetization from which the
readings take averages with their standard errors (A12.66 to A12.69).

Read as Glauber's kinetic Ising model (R. J. Glauber, J. Math. Phys. 4, 294 (1963)), each
spin is offered a flip once per sweep time on average, so a sweep stands for that time on
the scene's clock. Wolff's clusters have no such reading: a sweep of clusters is a unit of
work, given the same time (A12.69).
"""

import math
import random

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, require
from engine.tier12_thermodynamics import ising

STARTS = ("random", "up", "down", "stripes")  # random: infinite temperature; up, down: zero


class SpinSystem:
    """A lattice of spins with its settings, its seed and its record (A12.67 to A12.69)."""

    kind = "spin lattice"

    def __init__(self, name, side, axes, temperature, field, algorithm, seed, start, sweep_time,
                 settle):  # fmt: skip
        if start not in STARTS:  # A12.67
            raise ValueError(f"a lattice starts {', '.join(STARTS)}, not {start!r}")
        if algorithm not in ising.ALGORITHMS:  # A12.64
            raise ValueError(f"an algorithm is one of {ising.ALGORITHMS}, not {algorithm!r}")
        self.name, self.side, self.axes = name, side, axes
        self.seed, self.start, self.sweep_time, self.settle = seed, start, sweep_time, settle
        self.first = {"temperature": temperature, "field": field, "algorithm": algorithm}
        self.scheduled = []  # (sweep, setting, value): changes made on the clock (A12.68)
        self.ramps = []  # (first sweep, last sweep, setting, from, to)
        self.reset()

    # --- the clock -----------------------------------------------------------------------

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        """Back to the start: the seed's generator, the start's spins, the first settings
        (A12.67)."""
        self.random = random.Random(self.seed)
        self.lattice = ising.SpinLattice(self.side, self.axes, self._start_spins())
        self.settings = dict(self.first)
        self.pending = sorted(getattr(self, "scheduled", []), key=lambda change: change[0])
        self.sweeps = 0
        self.stretch_start = 0  # A12.68: the sweep the present stretch began at
        self.record = {"energy": [], "magnetization": [], "temperature": [], "field": []}
        self._table, self._clusters = None, None
        self.origin = getattr(self, "origin", 0.0)

    def _start_spins(self):
        count = self.side**self.axes
        if self.start == "random":  # A12.67: each spin up or down at even odds, from the seed
            return [1 if self.random.random() < 0.5 else -1 for _ in range(count)]
        if self.start == "stripes":
            return [
                1 if (i // self.side) % self.side < self.side // 2 else -1 for i in range(count)
            ]
        return [1 if self.start == "up" else -1] * count

    def advance_to(self, time):
        """Every sweep due by `time`, one per sweep time from the system's origin (A12.66);
        each sweep stands for one sweep time of the clock (A12.69)."""
        due = math.floor((time.value - self.origin) / self.sweep_time.value + 1e-9)
        while self.sweeps < due:
            self._sweep()

    def _sweep(self):
        self._apply_changes()
        temperature = self.settings["temperature"].value
        field = self.settings["field"].value
        algorithm = self.settings["algorithm"]
        if self._table is None and algorithm == "metropolis":
            self._table = ising.acceptance(self.axes, temperature, field)
        if self._clusters is None and algorithm == "wolff":  # A12.64: fixed for the stretch
            self._clusters = ising.clusters_per_sweep(self.lattice, temperature, self.random.random)
        ising.sweep(self.lattice, algorithm, temperature, field, self.random.random, self._table,
                    self._clusters)  # fmt: skip
        self.sweeps += 1
        count = self.lattice.count
        self.record["energy"].append(self.lattice.energy(field) / count)
        self.record["magnetization"].append(self.lattice.magnetization / count)
        self.record["temperature"].append(temperature)
        self.record["field"].append(field)

    # --- settings ------------------------------------------------------------------------

    def change(self, setting, value, at_sweep=None):
        """Set a setting now, or at a later sweep; each change starts a new stretch (A12.68).

        A change before the first sweep sets the start; a later one made now lasts until a
        reset, and a scheduled one is made again after each reset (A0.25)."""
        if at_sweep is None or at_sweep <= self.sweeps:
            if self.sweeps == 0:
                self.first[setting] = value
            self._set(setting, value)
            return
        self.scheduled.append((at_sweep, setting, value))
        self.pending.append((at_sweep, setting, value))
        self.pending.sort(key=lambda change: change[0])

    def ramp(self, setting, first, last, start, end):
        """Change a setting by equal steps from `start` at sweep `first` to `end` at `last`."""
        self.ramps.append((first, last, setting, start, end))

    def _apply_changes(self):
        while self.pending and self.pending[0][0] <= self.sweeps:
            _, setting, value = self.pending.pop(0)
            self._set(setting, value)
        for first, last, setting, start, end in self.ramps:
            if first <= self.sweeps <= last:
                share = (self.sweeps - first) / max(last - first, 1)
                value = start.value + share * (end.value - start.value)
                self._set(setting, Quantity(value, DIMENSIONLESS))

    def _set(self, setting, value):
        self.settings[setting] = value
        self.stretch_start = self.sweeps  # A12.68: a new stretch from here
        self._table, self._clusters = None, None

    def flip(self, site):
        """Turn one spin over by hand; a new stretch starts (A12.68)."""
        self.lattice.flip(site)
        self.stretch_start = self.sweeps

    # --- what a reading takes ------------------------------------------------------------

    def stretch(self, name):
        """The present stretch's record of `name`, its settling sweeps left out (A12.68)."""
        first = self.stretch_start + self.settle
        return self.record[name][first:]

    def grid(self):
        """The spins as rows of a plane: the lattice itself in two axes, the slice through
        the middle of the others in three or more, a single row in one."""
        side, spins = self.side, self.lattice.spins
        if self.axes == 1:
            return [list(spins)]
        offset = sum((side // 2) * side**k for k in range(2, self.axes))
        return [spins[offset + r * side : offset + (r + 1) * side] for r in range(side)]


class SpinsMixin:
    """The Scene's calls for lattices of spins."""

    def add_spin_lattice(self, name, side, temperature, axes=2, field=None, algorithm="metropolis",
                         seed=1, start="random", sweep_time=None, settle=200):  # fmt: skip
        """A lattice of side**axes Ising spins, closed on itself, at the reduced temperature
        kT/J and field mu B/J; swept once per sweep time (one step of the scene unless given),
        its first `settle` sweeps after each change left out of the averages (A12.66 to
        A12.69)."""
        temperature = _reduced(temperature, "a temperature kT/J")
        field = (
            Quantity(0.0) if field is None else _reduced(field, "a field mu B/J", positive=False)
        )
        tick = self._checked_tick(
            self.step_size if sweep_time is None else sweep_time, "a sweep time"
        )
        if isinstance(side, bool) or not isinstance(side, int) or not 2 <= side <= 256:  # A12.63
            raise ValueError(f"a lattice has 2 to 256 sites a side, not {side!r}")
        if isinstance(axes, bool) or not isinstance(axes, int) or not 1 <= axes <= 4:  # A12.63
            raise ValueError(f"a lattice has 1 to 4 axes, not {axes!r}")
        if side**axes > 70_000:  # A12.66: a sweep must fit a step of the sandbox
            raise ValueError(f"{side**axes} spins are more than a sweep can take in a step")
        system = SpinSystem(name, side, axes, temperature, field, algorithm, seed, start, tick,
                            settle)  # fmt: skip
        return self.add_system(system)

    def _spins(self, name):
        system = self.system(name)
        if system.kind != "spin lattice":
            raise ValueError(f"{name!r} is a {system.kind}; these calls take a lattice of spins")
        return system

    def set_spin_temperature(self, name, temperature, at=None):
        """The lattice's temperature kT/J, now or at a time; a new stretch begins (A12.68)."""
        self._spin_change(name, "temperature", _reduced(temperature, "a temperature kT/J"), at)

    def set_spin_field(self, name, field, at=None):
        """The lattice's field mu B/J, now or at a time; a new stretch begins (A12.68)."""
        self._spin_change(name, "field", _reduced(field, "a field mu B/J", positive=False), at)

    def set_spin_algorithm(self, name, algorithm, at=None):
        """Metropolis's flips or Wolff's clusters, now or at a time (A12.64)."""
        if algorithm not in ising.ALGORITHMS:  # A12.64
            raise ValueError(f"an algorithm is one of {ising.ALGORITHMS}, not {algorithm!r}")
        self._spin_change(name, "algorithm", algorithm, at)

    def ramp_spin_field(self, name, start, end, field_from, field_to):
        """The field changed in equal steps, sweep by sweep, from `field_from` at time `start`
        to `field_to` at time `end`: a hysteresis loop's half (A12.68)."""
        system = self._spins(name)
        first, last = _sweep_at(system, start), _sweep_at(system, end)
        low = _reduced(field_from, "a field mu B/J", positive=False)
        high = _reduced(field_to, "a field mu B/J", positive=False)
        system.ramp("field", first, last, low, high)

    def ramp_spin_temperature(self, name, start, end, temperature_from, temperature_to):
        """The temperature changed in equal steps from one value at `start` to another at `end`:
        a slow cooling or heating (A12.68)."""
        system = self._spins(name)
        low = _reduced(temperature_from, "a temperature kT/J")
        high = _reduced(temperature_to, "a temperature kT/J")
        system.ramp("temperature", _sweep_at(system, start), _sweep_at(system, end), low, high)

    def flip_spin(self, name, site):
        """Turn one spin over by hand, as a click in the sandbox does (A12.68)."""
        system = self._spins(name)
        if not 0 <= site < system.lattice.count:
            raise ValueError(f"the lattice has sites 0 to {system.lattice.count - 1}, not {site}")
        system.flip(site)

    def _spin_change(self, name, setting, value, at):
        system = self._spins(name)
        system.change(setting, value, None if at is None else _sweep_at(system, at))


def _sweep_at(system, time):
    require(time, SECOND, "a time")
    return math.floor((time.value - system.origin) / system.sweep_time.value + 1e-9)


def _reduced(value, role, positive=True):
    require(value, DIMENSIONLESS, role)
    if positive and value.lower <= 0.0:  # A12.63
        raise ValueError(f"{role} is above zero, not {value!r}")
    return value
