"""The Scene's gases: Tier 12's hard discs (spheres in space), each stepped from collision to
collision up to the scene's clock at the end of every step.

A gas is built from its settings and its seed. The seed draws every disc's place, by random
sequential addition, and its velocity (A12.23); a second stream from the same seed supplies
the thermal walls' uniform numbers (A12.18). A reset rebuilds the gas from its settings, so a
run repeats bit for bit. Every snapshot of the speeds the readings use is taken at a fixed
spacing on the gas's clock, set by the scene (A12.8).

The calls a preset and the sandbox make are the Scene's methods in GasesMixin.
Derivation: docs/tier_notes/tier12.md, "A gas stepped from collision to collision".
"""

import math
import random

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity, require
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.closed_form import checked_mass, checked_vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier12_thermodynamics import diagnostics, walls
from engine.tier12_thermodynamics.gas import NO_GAS, Disc, HardDiscGas
from engine.tier12_thermodynamics.moving_wall import MovingWall
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN

STARTS = ("maxwellian", "one speed")
ARITHMETICS = ("ranges", "binary64")
PLACING_TRIES = 2000  # random sequential addition: tries for each disc before refusing
RINGS = 90  # rings about a blast's centre, out to the inscribed circle (A12.105)
MIDDLE_INSET = 4  # diameters from each wall to the box's middle, past the walls' layers (A12.35)
METRE_PER_SECOND = METRE / SECOND


class SceneGas:
    """A gas in the scene: its settings, its seed, the engine's gas built from them, and the
    snapshots of its velocities taken so far."""

    def __init__(self, name, count, low, size, temperature, mass, diameter, seed, start,
                 arithmetic, walls_kind, wall_temperature, settle, origin):  # fmt: skip
        self.name, self.count, self.low, self.size = name, count, low, size
        self.temperature, self.mass, self.diameter = temperature, mass, diameter
        self.seed, self.start, self.arithmetic = seed, start, arithmetic
        self.walls_kind, self.wall_temperature = walls_kind, wall_temperature
        self.settle, self.origin = settle, origin
        self.meet = True  # A12.3: the discs meet, unless the universe bends it
        self.snapshot_spacing = None  # seconds between snapshots of the speeds, or None
        self.holes = []  # (wall name, low, high): openings in the box's walls (A12.34)
        self.pistons = []  # (wall name, [(duration s, inward speed m/s)]): moving walls (A12.94)
        self.snapshots = []  # (time on the scene's clock, velocities as lists of numbers)
        self.columns = []  # (time, each inside disc's place on the first axis), a snapshot's
        self.heat_log = []  # (time, {wall: heat it has given so far, J}), with each snapshot
        self.wall_settings = {}  # wall name -> (kind, kelvin): a wall set apart from the rest
        self.middles = []  # the centres per unit area in the box's middle, at each snapshot
        self.reversals = []  # moments on the gas's clock (s) at which every velocity is reversed
        self.blasts = []  # (moment on the gas's clock, count, share of the gas's energy) (A12.105)
        self.blast_spacing = None  # seconds between readings of a blast's rings, or None
        self.blast_log = []  # (time on the scene's clock, {"rings", "ring width", ...}) (A12.105)
        self.turns = []  # one record per reversal taken: the gas at the turn and at its return
        self.start_places = []  # every disc's place at the start, as lists of metres
        self.engine = None
        self.build()

    @property
    def axes(self):
        return len(self.size)

    def build(self):
        """The engine's gas from the settings and the seed, at the start of its clock (A12.23)."""
        places = _placed(self.count, self.size, 0.5 * self.diameter.value, self.seed)
        draws = random.Random(f"{self.seed} velocities")  # A12.23: a stream apart from the places'
        velocities = [_velocity(self, draws) for _ in places]
        if self.start == "maxwellian":  # A12.23: the drawn spread scaled to the temperature asked
            total = math.fsum(sum(c * c for c in v) for v in velocities) * self.mass.value
            wanted = self.axes * self.count * BOLTZMANN.value * self.temperature.value
            scale = math.sqrt(wanted / total)
            velocities = [[scale * c for c in v] for v in velocities]
        mass, radius = self.mass, Quantity(0.5 * self.diameter.value, METRE)
        discs = [
            Disc(mass, radius, _vector(place, METRE), _vector(v, METRE_PER_SECOND))
            for place, v in zip(places, velocities)
        ]
        corner = [Quantity(0.0, METRE)] * self.axes
        far = [Quantity(s, METRE) for s in self.size]
        planes = walls.box(corner, far)
        for plane in planes:
            plane.kind = self.walls_kind
            plane.temperature = self.wall_temperature
            plane.holes = [(low, high) for name, low, high in self.holes if name == plane.name]
            if plane.name in self.wall_settings:  # A12.92: one wall set apart, say hot or cold
                plane.kind, plane.temperature = self.wall_settings[plane.name]
        stream = random.Random(f"{self.seed} walls").random  # A12.18: the walls' own numbers
        self.engine = HardDiscGas(
            discs, Vector(*corner), Vector(*far), arithmetic=self.arithmetic, planes=planes,
            uniform=stream, meet=self.meet,
        )  # fmt: skip
        for wall, stretches in self.pistons:  # A12.94: a box wall made a piston
            self.engine.add_moving_wall(piston_of(self.engine, wall, stretches))
        self.snapshots, self.columns, self.heat_log, self.middles = [], [], [], []
        self.turns, self.start_places = [], self.engine.places(0.0)
        self.blast_log, self.blasts_done, self.blast_energy = [], set(), None

    def _snapshot(self, moment):
        """The velocities, the places along the first axis, each wall's heat and the middle's
        density, now."""
        engine = self.engine
        self.snapshots.append((moment, engine.velocities_inside()))
        self.columns.append((moment, [d.nominal_place(engine.now)[0] for d in engine.inside()]))
        self.heat_log.append((moment, dict(engine.wall_heat)))
        self.middles.append(self.middle_density())

    def advance_to(self, time):
        """Every event up to the scene's `time` (seconds), every snapshot due by then, and
        every reversal and return due by then, each taken at its own moment."""
        end = time - self.origin
        marks = [(at, "turn") for at in self.reversals if self.engine.now < at <= end]
        marks += [(at, "blast") for at, _, _ in self.blasts
                  if at not in self.blasts_done and self.engine.now <= at <= end]  # fmt: skip
        if self.blast_spacing is not None and self.blasts:
            first = min(at for at, _, _ in self.blasts)
            done = self.blast_log[-1][0] - self.origin if self.blast_log else first
            beat = done + self.blast_spacing if self.blast_log else first
            while beat <= end:
                if beat >= self.engine.now:
                    marks.append((beat, "rings"))
                beat += self.blast_spacing
        marks += [(t["returns at"], "return") for t in self.turns
                  if "return" not in t and t["returns at"] <= end]  # fmt: skip
        for moment, kind in sorted(marks):
            self._advance(moment)
            if kind == "turn":
                self._turn()
            elif kind == "blast":
                self._blast(moment)
            elif kind == "rings":
                self.blast_log.append((moment + self.origin, self.rings()))
            else:
                self._returned(moment)
        self._advance(end)

    def _blast(self, moment):
        """A12.105: the `count` discs nearest the box's centre are given, between them, `share`
        times the gas's kinetic energy now, each the same energy, its direction kept. Each is
        pushed by the impulse m (v' - v), so the work is booked with the pushes' (A12.101)."""
        engine = self.engine
        for at, count, share in self.blasts:
            if at != moment or at in self.blasts_done:
                continue
            centre = [0.5 * s for s in self.size]
            inside = engine.inside()
            nearest = sorted(
                inside, key=lambda d: math.dist(list(d.nominal_place(engine.now)), centre)
            )[:count]
            energy = math.fsum(0.5 * d.m * sum(c * c for c in d.v) for d in inside)
            each = share * energy / len(nearest)
            for disc in nearest:
                v = [float(c) for c in disc.v]
                size = math.sqrt(math.fsum(c * c for c in v)) or 1.0
                speed = math.sqrt(2.0 * each / disc.m)
                impulse = [disc.m * (speed * c / size - c) for c in v]
                engine.push(disc, Vector(*(Quantity(c, NEWTON_SECOND) for c in impulse)))
            self.blasts_done.add(at)
            self.blast_energy = share * energy

    def rings(self, count=RINGS):
        """The gas in rings about the box's centre now: each ring's discs per unit area over
        the box's mean, and its temperature, the discs' mean kinetic energy over k times the
        axes over two (A12.105). Rings reach to the inscribed circle's radius."""
        engine = self.engine
        centre = [0.5 * s for s in self.size]
        reach = 0.5 * min(self.size)
        width = reach / count
        counts, energies = [0] * count, [0.0] * count
        for disc in engine.inside():
            k = int(math.dist(list(disc.nominal_place(engine.now)), centre) / width)
            if k < count:
                counts[k] += 1
                energies[k] += 0.5 * disc.m * sum(c * c for c in disc.v)
        mean = len(engine.inside()) / math.prod(self.size)
        density, temperature = [], []
        for k in range(count):
            area = math.pi * ((k + 1) ** 2 - k**2) * width * width
            density.append(counts[k] / area / mean)
            temperature.append(
                energies[k] / counts[k] / (0.5 * self.axes * BOLTZMANN.value) if counts[k] else None
            )
        return {"ring width": width, "density": density, "temperature": temperature}

    def _turn(self):
        """Every velocity reversed now (A12.3): the gas at the turn recorded, its return due
        as long after the turn as the turn came after the start."""
        engine = self.engine
        self.turns.append({"at": engine.now, "returns at": 2.0 * engine.now,
                           "collisions": engine.collisions_per_disc(),
                           "proven": engine.proven_fraction()})  # fmt: skip
        engine.reverse()

    def _returned(self, moment):
        """The gas when a reversal should have brought it back to its start: each disc's
        distance from its start in diameters, and how many discs are proven back."""
        engine = self.engine
        turn = next(t for t in self.turns if t["returns at"] == moment and "return" not in t)
        diameter = self.diameter.value
        gaps = [math.dist(a, b) / diameter for a, b in zip(self.start_places, engine.places())]
        held = 0
        for disc, start in zip(engine.discs, self.start_places):
            if disc.proven:  # A12.5: a proven range that holds the start proves the return
                place = disc.place_at(engine.now)
                held += all(abs(q.value - x) <= q.radius for q, x in zip(place, start))
        turn["return"] = {
            "rms": math.sqrt(math.fsum(g * g for g in gaps) / len(gaps)),
            "largest": max(gaps), "proven": engine.proven_fraction(), "held": held,
            "lost after": sorted(d.lost_after for d in engine.discs if not d.proven),
            "collisions": engine.collisions_per_disc(),
        }  # fmt: skip

    def _advance(self, end):
        """Every event up to `end` on the gas's clock, with the snapshots due by then."""
        if self.snapshot_spacing is None:
            self.engine.advance_to(end)
            return
        last = self.snapshots[-1][0] - self.origin if self.snapshots else self.settle
        while last + self.snapshot_spacing <= end:
            last += self.snapshot_spacing
            self.engine.advance_to(last)
            self._snapshot(last + self.origin)
        self.engine.advance_to(end)

    def middle_density(self):
        """The centres per unit area (volume) in the box less MIDDLE_INSET diameters on every
        side, now, or None where the box holds no such middle (A12.35)."""
        inset = MIDDLE_INSET * self.diameter.value
        if any(s <= 2.0 * inset for s in self.size):  # A12.35: a middle past the walls' layers
            return None
        inside = [list(d.nominal_place(self.engine.now)) for d in self.engine.inside()]
        return diagnostics.middle_density(inside, [0.0] * self.axes, self.size, inset)

    def place(self, index):
        """Disc `index`'s nominal place on the scene's axes: the gas's low corner added."""
        return [
            lo + x
            for lo, x in zip(self.low, self.engine.discs[index].nominal_place(self.engine.now))
        ]


def piston_of(engine, wall, stretches):
    """The moving wall that replaces the box wall `wall`: its face starts where the wall stands
    and moves inward at each stretch's speed (outward if negative); the box wall is lifted
    behind it, since the face stays inside the box (A12.94)."""
    plane = engine.plane(wall)
    low = engine.planes.index(plane) % 2 == 0  # walls.box names each axis's low wall first
    facing = 1 if low else -1
    plane.lifted, plane.lifted_at = True, engine.now
    path = [(duration, facing * speed) for duration, speed in stretches]
    return MovingWall(plane.name, plane.axis, plane.at, path, facing)


def _vector(numbers, dimension):
    return Vector(*(Quantity(n, dimension) for n in numbers))


def _placed(count, size, radius, seed):
    """`count` centres in the box, each a radius clear of the walls and a diameter clear of
    every other: random sequential addition from the seed (A12.23)."""
    draws = random.Random(seed)
    cell = 2.0 * radius
    grid = {}
    places = []
    for _ in range(count):
        for _ in range(PLACING_TRIES):
            x = [radius + draws.random() * (s - 2.0 * radius) for s in size]
            key = tuple(int(c // cell) for c in x)
            near = (
                grid.get(tuple(k + d for k, d in zip(key, offset)), ())
                for offset in _offsets(len(size))
            )
            if all(sum((a - b) ** 2 for a, b in zip(x, p)) >= cell * cell for g in near for p in g):
                grid.setdefault(key, []).append(x)
                places.append(x)
                break
        else:  # A12.23: a gas too dense for random sequential addition is refused
            raise ValueError(
                f"after {PLACING_TRIES} tries the box holds no room for disc {len(places) + 1} "
                f"of {count}: random sequential addition fails near this density (A12.23)"
            )
    return places


def _offsets(axes):
    if axes == 1:
        return [(d,) for d in (-1, 0, 1)]
    return [(d,) + rest for d in (-1, 0, 1) for rest in _offsets(axes - 1)]


def _velocity(gas, draws):
    """A disc's starting velocity from the seed (A12.23).

    maxwellian: each part from a Gaussian of spread √(k T / m), the whole gas then scaled so
    that Σ m v² = d N k T exactly (SceneGas.build); one speed: the speed
    √(d k T / m), at which ½ m v² = (d/2) k T, in a direction uniform over the circle or
    sphere."""
    k_t = BOLTZMANN.value * gas.temperature.value
    m = gas.mass.value
    parts = [draws.gauss(0.0, 1.0) for _ in range(gas.axes)]
    if gas.start == "maxwellian":
        return [math.sqrt(k_t / m) * p for p in parts]
    speed = math.sqrt(gas.axes * k_t / m)
    length = math.sqrt(sum(p * p for p in parts))
    return [speed * p / length for p in parts]


class GasesMixin:
    """The Scene's calls for its gases."""

    def _gas_table(self):
        if not hasattr(self, "_gases_held"):
            self._gases_held = {}
        return self._gases_held

    def gases(self):
        """Every gas of the scene, in the order added."""
        return list(self._gas_table().values())

    def gas(self, name):
        """The gas of this name; KeyError if there is none."""
        try:
            return self._gas_table()[name]
        except KeyError:
            raise KeyError(f"the scene holds no gas named {name!r}") from None

    def add_gas(self, name, count, size, temperature, mass, diameter, seed, low=None,
                start="maxwellian", arithmetic="binary64", walls_kind="specular",
                wall_temperature=None, settle=None):  # fmt: skip
        """A gas of `count` discs (spheres in space) in a box of sides `size` (a Vector of
        lengths, the scene's axes) from corner `low`, drawn from `seed` at `temperature`
        (A12.23). walls_kind: "specular", "thermal" (at `wall_temperature`) or
        "speed-keeping"; settle: the time after which readings average (A12.6)."""
        if name in self._gas_table():  # A12.23: a name names one gas
            raise ValueError(f"the scene already holds a gas named {name!r}")
        if self.axes not in (2, 3):  # A12.30: a gas fills a plane or space
            raise ValueError("a gas needs a plane or space: set the scene's axes to 2 or 3")
        if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 20_000:
            raise ValueError(f"a gas holds 1 to 20000 discs, not {count!r} (A12.23)")
        if start not in STARTS:  # A12.23
            raise ValueError(f"a gas starts {' or '.join(STARTS)}, not {start!r} (A12.23)")
        if arithmetic not in ARITHMETICS:  # A12.27
            raise ValueError(f"a gas runs in {' or '.join(ARITHMETICS)}, not {arithmetic!r}")
        checked_vector(size, METRE, "a gas's box")
        if size.axes != self.axes:
            raise ValueError(f"a box of {size.axes} axes in a scene of {self.axes}")
        lengths = [c.value for c in size]
        corner = (
            [0.0] * self.axes
            if low is None
            else [c.value for c in checked_vector(low, METRE, "a corner")]
        )
        require(temperature, KELVIN, "a gas's temperature")
        if temperature.lower <= 0.0:  # A12.1: a temperature is surely above zero kelvin
            raise ValueError(f"a gas's temperature is surely above zero, not {temperature!r}")
        checked_mass(mass, self.rule("A2.2"), NO_GAS)  # A2.2, as the universe has it
        require(diameter, METRE, "a disc's diameter")
        if diameter.lower <= 0.0:  # A12.3: a hard disc takes room
            raise ValueError(f"a disc's diameter is surely above zero, not {diameter!r}")
        wall_kelvin = None
        if wall_temperature is not None:
            wall_kelvin = require(wall_temperature, KELVIN, "a wall's temperature").value
        walls.Plane("probe", 0, 0.0, kind=walls_kind, temperature=wall_kelvin)  # A12.17: checked
        settle_s = 0.0 if settle is None else require(settle, SECOND, "a settling time").value
        gas = SceneGas(name, count, corner, lengths, temperature, mass, diameter, seed, start,
                       arithmetic, walls_kind, wall_kelvin, settle_s, self.time.value)  # fmt: skip
        gas.meet = self.rule("A12.3")  # A12.3: the discs meet, as the universe has it
        gas.build()
        self._gas_table()[name] = gas
        return gas

    def set_gas_snapshots(self, name, spacing):
        """Take a snapshot of the gas's speeds every `spacing` from its settling time on
        (A12.8): spaced past the collision time, the snapshots count as independent."""
        require(spacing, SECOND, "a spacing of snapshots")
        if spacing.lower <= 0.0:  # A12.8
            raise ValueError(f"snapshots are spaced by a surely positive time, not {spacing!r}")
        self.gas(name).snapshot_spacing = spacing.value

    def set_gas_hole(self, name, wall, low, high):
        """Open a hole in one of the gas's box walls, from `low` to `high` (Vectors of the
        other axes' lengths, from the gas's corner): a disc whose centre reaches the wall
        there passes out of the gas, counted with its speed (A12.34). Made before a run."""
        gas = self.gas(name)
        plane = gas.engine.plane(wall)
        lows = [c.value for c in checked_vector(low, METRE, "a hole's corner")]
        highs = [c.value for c in checked_vector(high, METRE, "a hole's corner")]
        if len(lows) != gas.axes - 1 or any(lo >= hi for lo, hi in zip(lows, highs)):
            raise ValueError("a hole spans the wall's other axes, each from low to high (A12.34)")
        gas.holes.append((plane.name, lows, highs))
        plane.holes.append((lows, highs))

    def set_gas_piston(self, name, wall, stretches):
        """Make the box wall `wall` of the gas a piston: from the start its face moves inward
        through `stretches`, [(duration, speed)] as quantities, a negative speed outward, and
        rests after the last (A12.94). It does work on the gas, booked hit by hit. Made before
        a run; the gas runs in binary64 (A12.27)."""
        gas = self.gas(name)
        path = []
        for duration, speed in stretches:
            seconds = require(duration, SECOND, "a stretch's duration").value
            path.append((seconds, require(speed, METRE_PER_SECOND, "a piston's speed").value))
        if gas.arithmetic != "binary64":  # A12.94: a moving wall's times are binary64's
            raise ValueError("a piston moves a gas run in binary64 (A12.27, A12.94)")
        gas.engine.plane(wall)  # KeyError for a wall the box does not have
        gas.pistons.append((wall, path))
        gas.build()

    def set_gas_arithmetic(self, name, arithmetic):
        """Run the gas on in binary64 from now, or rebuild it in ranges at a reset (A12.27)."""
        gas = self.gas(name)
        if arithmetic not in ARITHMETICS:  # A12.27
            raise ValueError(f"a gas runs in {' or '.join(ARITHMETICS)}, not {arithmetic!r}")
        gas.arithmetic = arithmetic
        if arithmetic == "binary64":
            gas.engine.set_arithmetic("binary64")

    def set_gas_walls(self, name, kind, temperature=None):
        """Every wall of the gas made `kind`, a thermal wall at `temperature`, from now on."""
        gas = self.gas(name)
        kelvin = (
            None
            if temperature is None
            else require(temperature, KELVIN, "a wall's temperature").value
        )
        probe = walls.Plane("probe", 0, 0.0, kind=kind, temperature=kelvin)  # A12.17: checked
        gas.walls_kind, gas.wall_temperature = probe.kind, kelvin
        for plane in gas.engine.planes:
            plane.kind, plane.temperature = probe.kind, kelvin

    def set_gas_wall(self, name, wall, kind, temperature=None):
        """One wall of the gas made `kind`, a thermal wall at `temperature`, the others kept:
        a hot wall and a cold one carry heat across the gas (A12.92). Kept through a reset."""
        gas = self.gas(name)
        plane = gas.engine.plane(wall)
        kelvin = (
            None
            if temperature is None
            else require(temperature, KELVIN, "a wall's temperature").value
        )
        probe = walls.Plane("probe", 0, 0.0, kind=kind, temperature=kelvin)  # A12.17: checked
        gas.wall_settings[plane.name] = (probe.kind, kelvin)
        plane.kind, plane.temperature = probe.kind, kelvin

    def reverse_gas(self, name, at=None):
        """Reverse every velocity of the gas, now or at the scene's time `at`, and read it again
        when it should be back at its start: as long after the turn as the turn came after
        the start (A12.3: each straight flight and each elastic meeting is its own reverse).
        The engine's ranges show which discs are proven back (A12.5). Kept through a reset."""
        gas = self.gas(name)
        moment = self.time.value if at is None else require(at, SECOND, "a moment").value
        if moment < self.time.value:  # A0.1: one clock; a turn is taken now or later
            raise ValueError(f"a gas is reversed now or later; {at!r} is past (A0.1)")
        gas.reversals.append(moment - gas.origin)
        gas.reversals.sort()
        if at is None:
            gas.advance_to(moment)
            gas._turn()

    def set_gas_blast(self, name, at, count, share, spacing):
        """At the scene's time `at`, give the `count` discs nearest the box's centre, between
        them, `share` times the gas's kinetic energy then, each the same energy along its own
        direction: a point blast (A12.105). Every `spacing` from then on the gas is read in
        rings about the centre (gases.SceneGas.rings). Made before a run; kept through a
        reset. The gas runs in binary64 (A12.27)."""
        gas = self.gas(name)
        moment = require(at, SECOND, "a blast's moment").value
        spacing_s = require(spacing, SECOND, "a spacing of readings").value
        if gas.axes != 2:  # A12.105: rings are drawn in a plane
            raise ValueError("a blast is read in rings: a gas in a plane (A12.105)")
        if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= gas.count:
            raise ValueError(f"a blast gives its energy to 1 to {gas.count} discs, not {count!r}")
        if not (share > 0.0 and spacing_s > 0.0 and moment >= gas.origin):  # A12.105
            raise ValueError("a blast's share and spacing are positive, its moment not past")
        gas.blasts.append((moment - gas.origin, count, float(share)))
        gas.blast_spacing = spacing_s

    def remove_gas(self, name):
        del self._gas_table()[self.gas(name).name]

    def _advance_gases(self):
        """A12.26: each gas taken to the scene's new time, every event up to it."""
        for gas in self._gas_table().values():
            gas.advance_to(self.time.value)

    def _reset_gases(self):
        """A12.23: each gas rebuilt from its settings and its seed."""
        for gas in self._gas_table().values():
            gas.build()
