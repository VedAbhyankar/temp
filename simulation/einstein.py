"""Einstein's relation in the Scene: a heavy disc among light ones, followed in pairs of runs.

Each pair is two runs of a hard-disc gas, each from its own seeded start: in the first the
heavy disc wanders free, and its displacement is sampled every step; in the second a steady
force F along the first axis drives it, given as an impulse F Δ at the middle of each step Δ
(A12.101), and it drifts. The mean squared displacement gives D, the mean drift gives the
mobility μ, and Einstein's relation says D = μ k T (A12.102, A12.103).

Each run starts from a gas drawn at T (canonical: every velocity a Gaussian draw, no rescaling)
and settles before its clock of displacements starts. The runs are laid end to end on the
scene's clock, one pair each `settle + duration`.

Derivation: docs/tier_notes/tier12.md, "Einstein's relation in the gas".
"""

import json
import math
import random
from pathlib import Path

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity, require
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier12_thermodynamics import einstein, kinetic
from engine.tier12_thermodynamics.gas import NO_GAS, Disc, HardDiscGas
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN

METRE_PER_SECOND = METRE / SECOND
PLACING_TRIES = 2000  # random sequential addition: tries for each disc before refusing
MOST_RUNS = 400  # A12.103: pairs of runs a system holds
MOST_LIGHT = 4000  # A12.103: light discs in each run


class EinsteinSystem:
    """Pairs of runs of a heavy disc among light ones: free, and driven by a steady force."""

    kind = "einstein relation"

    def __init__(self, name, light, heavy, size, temperature, force, step, settle, duration,
                 start, pairs, seed, stored=None):  # fmt: skip
        self.name, self.light, self.heavy, self.size = name, light, heavy, size
        self.temperature, self.force, self.step = temperature, force, step
        self.settle, self.duration, self.start = settle, duration, start
        self.pairs, self.seed, self.stored = pairs, seed, stored
        self.origin = 0.0
        self.reset()

    @property
    def axes(self):
        return len(self.size)

    @property
    def samples(self):
        """The moments of the displacements, from the end of the settling: 0, Δ, 2Δ, ..."""
        count = int(round(self.duration / self.step))
        return [k * self.step for k in range(count + 1)]

    def begin(self, time):
        self.origin = time.value

    def reset(self):
        self.free, self.driven = [], []  # per run, the heavy disc's displacement per sample
        self.hits = []  # per run, the heavy disc's meetings with a wall while sampled

    def advance_to(self, time):
        """Every pair of runs due by `time`: one pair each settle + duration of the clock."""
        period = self.settle + self.duration
        due = min(self.pairs, math.floor((time.value - self.origin) / period + 1e-9))
        while len(self.free) < due:
            k = len(self.free)
            if self.stored is not None and k < len(self.stored["free"]):  # decision 6
                free, driven = self.stored["free"][k], self.stored["driven"][k]
                hits = self.stored["hits"][k]
            else:
                free, free_hits = self.run(k, driven=False)
                driven, driven_hits = self.run(k, driven=True)
                hits = free_hits + driven_hits
            self.free.append(free)
            self.driven.append(driven)
            self.hits.append(hits)

    def build(self, label):
        """The gas of one run from its seed: the heavy disc at `start`, the light discs by
        random sequential addition around it, every velocity a Gaussian draw at T (A12.103)."""
        draws = random.Random(f"{self.seed} {label}")
        light_mass, light_radius, count = self.light
        heavy_mass, heavy_radius = self.heavy
        places = _placed(count, self.size, light_radius, self.start, heavy_radius, draws)
        k_t = BOLTZMANN.value * self.temperature
        heavy = _disc(heavy_mass, heavy_radius, self.start,
                      [draws.gauss(0.0, math.sqrt(k_t / heavy_mass)) for _ in self.size])
        discs = [heavy] + [
            _disc(light_mass, light_radius, place,
                  [draws.gauss(0.0, math.sqrt(k_t / light_mass)) for _ in self.size])
            for place in places
        ]  # fmt: skip
        corner = Vector(*([Quantity(0.0, METRE)] * self.axes))
        far = Vector(*(Quantity(s, METRE) for s in self.size))
        return HardDiscGas(discs, corner, far, arithmetic="binary64",
                           cell_width=2.0 * heavy_radius)  # fmt: skip

    def run(self, index, driven):
        """One run: settle, then the heavy disc's displacement at every sample, and its
        meetings with a wall while sampled. Driven: an impulse F Δ at the middle of each step
        along the first axis (A12.101)."""
        gas = self.build(f"run {index} {'driven' if driven else 'free'}")
        heavy = gas.discs[0]
        hits = []
        gas.advance_to(self.settle)
        gas.recorder = lambda kind, record: (
            hits.append(record[2]) if kind == "wall" and record[0] == 0 else None
        )  # A12.102: the heavy disc's meetings with the walls, counted
        origin = list(heavy.nominal_place(gas.now))
        impulse = Vector(*(Quantity(self.force * self.step if k == 0 else 0.0, NEWTON_SECOND)
                           for k in range(self.axes)))  # fmt: skip
        displacements = [[0.0] * self.axes]
        for moment in self.samples[1:]:
            if driven:  # A12.101: F Δ at the step's middle
                gas.advance_to(self.settle + moment - 0.5 * self.step)
                gas.push(heavy, impulse)
            gas.advance_to(self.settle + moment)
            place = heavy.nominal_place(gas.now)
            displacements.append([p - o for p, o in zip(place, origin)])
        return displacements, len(hits)

    def relation(self):
        """D, μ and D / μ against k T from the pairs so far, each with its jackknife error
        over the pairs (A12.102, A12.103)."""
        return einstein.relation(self.samples, self.free, self.driven, self.force,
                                 self.window, self.temperature, BOLTZMANN.value)  # fmt: skip

    @property
    def window(self):
        """The fit's window: from a third of the duration to its end (A12.102)."""
        return (self.duration / 3.0, self.duration)

    def kinetic(self):
        """Epstein's drag for the heavy disc in the dilute light gas, its D = k T / ζ and its
        drift F / ζ, estimates (A12.104)."""
        light_mass, light_radius, count = self.light
        heavy_mass, heavy_radius = self.heavy
        area = math.prod(self.size)
        density = kinetic.number_density(count, area)
        drag = kinetic.epstein_drag(self.axes, density, heavy_radius + light_radius,
                                    light_mass, self.temperature, BOLTZMANN.value)  # fmt: skip
        return {
            "density": density,
            "drag": drag,
            "diffusion": BOLTZMANN.value * self.temperature / drag,
            "drift": self.force / drag,
            "memory": heavy_mass / drag,
        }


def _disc(mass, radius, place, velocity):
    return Disc(Quantity(mass, KILOGRAM), Quantity(radius, METRE),
                Vector(*(Quantity(c, METRE) for c in place)),
                Vector(*(Quantity(c, METRE_PER_SECOND) for c in velocity)))  # fmt: skip


def _placed(count, size, radius, heavy_place, heavy_radius, draws):
    """`count` light centres in the box, a radius clear of the walls, a diameter clear of one
    another and R + r clear of the heavy disc: random sequential addition (A12.103)."""
    cell = 2.0 * radius
    grid, places = {}, []
    reach = (heavy_radius + radius) ** 2
    offsets = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    for _ in range(count):
        for _ in range(PLACING_TRIES):
            x = [radius + draws.random() * (s - 2.0 * radius) for s in size]
            if compensated_sum((a - b) ** 2 for a, b in zip(x, heavy_place)) < reach:
                continue
            key = tuple(int(c // cell) for c in x)
            near = (grid.get((key[0] + i, key[1] + j), ()) for i, j in offsets)
            if all(compensated_sum((a - b) ** 2 for a, b in zip(x, p)) >= cell * cell for g in near for p in g):
                grid.setdefault(key, []).append(x)
                places.append(x)
                break
        else:  # A12.103: a gas too dense for random sequential addition is refused
            raise ValueError(f"no room for light disc {len(places) + 1} of {count} (A12.103)")
    return places


STORED = Path(__file__).resolve().parent / "datasets" / "files"


class EinsteinMixin:
    """The Scene's call for Einstein's relation in a gas."""

    def add_einstein_pairs(self, name, light_count, size, temperature, light_mass, light_diameter,
                           heavy_mass, heavy_diameter, force, step, settle, duration, start,
                           pairs, seed=1, stored=None):  # fmt: skip
        """`pairs` pairs of runs of one heavy disc among `light_count` light ones in a box of
        `size` (a plane's Vector of lengths) at `temperature`: in each pair one run free and
        one driven by `force` along the first axis, an impulse at the middle of each `step`;
        each run settles for `settle`, then the heavy disc's displacement, from `start`, is
        sampled every step for `duration` (A12.101 to A12.103). stored: the name of a run
        saved with its seed in simulation/datasets/files, replayed where its settings agree
        (decision 6)."""
        if self.axes != 2:  # A12.103: the heavy disc in a plane
            raise ValueError("Einstein's pairs run in a plane: set the scene's axes to 2")
        checked_vector(size, METRE, "a box")
        checked_vector(start, METRE, "a heavy disc's start")
        lengths, place = [c.value for c in size], [c.value for c in start]
        kelvin = require(temperature, KELVIN, "a gas's temperature").value
        signs = self.rule("A2.2")  # A2.2, as the universe has it
        light_m = checked_mass(light_mass, signs, NO_GAS).value  # A2.2: a gas
        heavy_m = checked_mass(heavy_mass, signs, NO_GAS).value  # A2.2: in that gas
        r = 0.5 * require(light_diameter, METRE, "a disc's diameter").value
        big = 0.5 * require(heavy_diameter, METRE, "a disc's diameter").value
        newtons = require(force, NEWTON, "a force").value
        tick = self._checked_tick(step, "a step").value
        times = [require(t, SECOND, role).value for t, role in
                 ((settle, "a settling time"), (duration, "a duration"))]  # fmt: skip
        if not (isinstance(light_count, int) and 1 <= light_count <= MOST_LIGHT):  # A12.103
            raise ValueError(f"1 to {MOST_LIGHT} light discs, not {light_count!r} (A12.103)")
        if not (isinstance(pairs, int) and 3 <= pairs <= MOST_RUNS):  # A12.102, A12.103
            raise ValueError(f"3 to {MOST_RUNS} pairs of runs, not {pairs!r} (A12.103)")
        if min(kelvin, r, newtons, times[1]) <= 0.0 or times[0] < 0.0:  # A12.103
            raise ValueError("a temperature, a radius, a force and a duration above zero")
        if heavy_m <= light_m or big <= r:  # A12.103: the heavy disc heavier and wider
            raise ValueError("the heavy disc is heavier and wider than the light (A12.103)")
        if abs(times[1] / tick - round(times[1] / tick)) > 1e-9:  # A12.101: whole steps
            raise ValueError("the duration is a whole number of steps (A12.101)")
        if any(not big < c < s - big for c, s in zip(place, lengths)):  # A12.103
            raise ValueError("the heavy disc starts wholly inside the box (A12.103)")
        record = None
        if stored is not None:  # decision 6: a heavier run replayed from its seed
            record = json.loads((STORED / f"{stored}.json").read_text(encoding="utf-8"))
            mine = [light_m, r, light_count, heavy_m, big, lengths, kelvin, newtons, tick,
                    times[0], times[1], place, seed]  # fmt: skip
            if record["settings"] != mine:  # decision 6: a stored run replays its own settings
                raise ValueError(f"the stored run {stored!r} was made with other settings")
        system = EinsteinSystem(name, (light_m, r, light_count), (heavy_m, big), lengths, kelvin,
                                newtons, tick, times[0], times[1], place, pairs, seed,
                                record)  # fmt: skip
        return self.add_system(system)
