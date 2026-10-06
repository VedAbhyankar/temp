"""The environment: space with its metric, and fields that act on the bodies
registered to them (A5.11, A5.12, A5.13).

A field is a property of the environment, and the bodies it acts on are a set
registered to it. A body's acceleration is the sum, over every field that is on
and has the body among its members, of the force that field gives it, over its
mass. Turning a field off, or taking a body out of its set, takes its share
away; nothing else changes.

Each field is written in one of two formulations, the scene's choice:

- "force": the force is the cause, given as a law (Tier 2's view). Gravitation
  pulls each pair along the line between them, G m1 m2 / r^2 times the unit
  direction, r and the unit measured by the scene's metric.
- "potential": a potential energy is the fundamental thing, and the force is
  its negative gradient, F = -grad U, derived exactly by dual numbers (A5.4).
  Gravitation's potential is -G m1 m2 / r for each pair, r by the metric.

A field is read at any place as a test body of one kilogram would feel it: its
potential phi, in J/kg, a scalar field; its field g, in m/s^2 (N/kg), a vector
field, g = -grad phi in the potential formulation; and its curl, the curl of g.
A body of mass m there has the potential energy U = m phi and the force
F = m g = -grad U.

In Euclidean space the two formulations give the same forces. In another
metric they part: the potential formulation's force is still the negative
gradient of an energy, so energy is kept, but it no longer points along the
line between the bodies, so angular momentum is not; the force formulation
still points along that line, so angular momentum is kept, but it has a curl,
so it is the negative gradient of no energy, and energy is not kept. Which
laws a field keeps follows from its formulation and the metric, the curl
computed where the bodies are (A5.13, A5.19), and the simulation checks the
laws against the run.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    SECOND,
    IndeterminateError,
    Quantity,
)
from engine.tier1_vectors.metric import EUCLIDEAN, Metric
from engine.tier1_vectors.vector import Vector, Vector2, Vector3
from engine.tier2_dynamics.units import NEWTON
from engine.tier3_energy import energy
from engine.tier5_gravitation import calculus, potential
from engine.tier5_gravitation.units import G, PLANETS

FORMULATIONS = ("potential", "force")
INVERSE_SQUARE = 2  # our universe's power of distance in gravitation's law (A5.3)
POWERS = (2, 3, 4)  # the powers a universe may bend it to (A5.3)
REACH = Quantity(1.0, METRE)  # where a bent law's pull equals Newton's (A5.3)


def checked_power(power):
    """The power n of distance in gravitation's law, 2 in our universe, else 3 or 4 (A5.3)."""
    if isinstance(power, bool) or power not in POWERS:  # A5.3
        raise ValueError(f"gravitation's power of distance is one of {POWERS}, not {power!r}")
    return int(power)


class Field:
    """A property of the environment acting on the bodies registered to it, in
    the force formulation or the potential formulation (A5.12)."""

    kind = "field"
    uniform = False  # whether the force on a body is the same wherever it is
    external = False  # whether it acts from outside the bodies, so that momentum is not kept

    def __init__(self, formulation="potential"):
        if formulation not in FORMULATIONS:
            raise ValueError(f"a field is formulated as one of {FORMULATIONS}, not {formulation!r}")
        self.formulation = formulation

    def potential_energy(self, masses, positions, metric):
        """The members' potential energy in this field, or None if it has none."""
        raise NotImplementedError

    def forces(self, masses, positions, metric):
        """The force this field gives each member, in their order."""
        raise NotImplementedError

    def potential_at(self, at, masses, positions, metric):
        """The potential at the place `at`, phi, in J/kg: the potential energy per
        kilogram of a test body there, a body registered to nothing, from the
        members at `positions` (A5.12). A scalar field: one number at each place."""
        raise NotImplementedError

    def field_at(self, at, masses, positions, metric):
        """The field at the place `at`, g, in m/s^2 (N/kg): the force per kilogram on
        a test body there, in this field's formulation: -grad phi in the potential
        formulation, the law itself in the force formulation (A5.12). A vector field:
        a vector at each place."""
        raise NotImplementedError

    def curl_at(self, at, masses, positions, metric):
        """The curl of the field at the place `at`, in 1/s^2 (A5.19): calculus.curl of
        field_at, by dual numbers, nested where the field is itself a gradient. A
        field that is -grad phi has none where phi is twice continuously
        differentiable; a force law whose curl is not zero somewhere is the
        negative gradient of no energy, since its work round a small loop there,
        the curl times the loop's area, is not zero."""
        return calculus.curl(lambda place: self.field_at(place, masses, positions, metric), at)

    def conservative(self, metric):
        """Whether its forces are the negative gradient of an energy, so that energy
        is kept (A5.13)."""
        raise NotImplementedError

    def central(self, metric):
        """Whether it pushes each pair along the line between them and nothing from
        outside, so that angular momentum is kept (A5.13)."""
        raise NotImplementedError

    def parameters(self):
        """The measured numbers this field's forces are made of, each one a World may
        seed to carry the motion's slope along it (A5.23); a field made of none has
        none."""
        return []

    def given(self, values):
        """This field with each of its parameters that `values`, {id(number): stand-in},
        names replaced by its stand-in, a dual number a World seeds (A5.23): a copy,
        or the field itself where none is named."""
        return self

    def _with(self, name, value):
        """A copy of this field whose attribute `name` is `value`."""
        twin = object.__new__(type(self))
        twin.__dict__.update(self.__dict__)
        setattr(twin, name, value)
        return twin


class UniformField(Field):
    """A uniform acceleration field g, the same vector at every place (A5.11): each
    member weighs m g wherever it is. Its potential is phi = -g . x, zero at the
    origin, and a member's potential energy U = -m g . x. With g = (0, -g) pointing
    down, U = +m g y: the height y = h above the origin, m g h, positive above it.
    The minus sign belongs to the vector form, where g points down and the dot
    product with an upward displacement is negative. Near a planet's surface it
    stands in for Newton's pull, g = G M / R^2, to first order in h / R
    (gravity.surface_field, A5.21)."""

    kind = "uniform field"
    uniform = True
    external = True

    def __init__(self, g, formulation="potential"):
        super().__init__(formulation)
        self.g = g

    def parameters(self):
        """g's components (A5.23)."""
        return list(self.g.components)

    def given(self, values):
        if not any(id(c) in values for c in self.g.components):
            return self
        return self._with("g", Vector(*(values.get(id(c), c) for c in self.g.components)))

    def potential_energy(self, masses, positions, metric):
        origin = Vector.zero(positions[0].axes, METRE)
        total = None
        for m, x in zip(masses, positions):
            u = energy.potential(m, self.g, x, origin)
            total = u if total is None else total + u
        return total

    def forces(self, masses, positions, metric):
        if self.formulation == "force":
            return [self.g * m for m in masses]
        origin = Vector.zero(positions[0].axes, METRE)
        return [
            potential.force_from(lambda at, m=m: energy.potential(m, self.g, at, origin), x)
            for m, x in zip(masses, positions)
        ]

    def potential_at(self, at, masses, positions, metric):
        return -self.g.dot(at)  # phi = -g . x, zero at the origin

    def field_at(self, at, masses, positions, metric):
        if self.formulation == "force":
            return self.g
        return potential.force_from(lambda place: -self.g.dot(place), at)

    def conservative(self, metric):
        return True  # g = -grad(-g . x) in either formulation, in any metric: no curl

    def central(self, metric):
        return False  # it pushes every member the same way, from outside


class PlanetField(Field):
    """A planet's pull, the planet itself the scene's background (A5.27): a sphere
    of geocentric constant G M and radius R, fixed, its centre straight below the
    origin at depth R, so that the origin is on its surface and y is the height
    above the ground beneath it. Its potential is Newton's, zero at that ground:
    phi(x) = G M / R - G M / r = G M (r - R) / (r R), r the distance from the centre
    by the scene's metric, G M written once so that its range carries G M's share
    of the rise alone (A5.21). Its field g = -grad phi points to the centre and
    falls as 1 / r^2: G M / R^2 at the ground, 9.82022 m/s^2 for the Earth. A body's
    potential energy is m phi and the force on it m g. No pull in nature is uniform;
    a uniform field is this one's stand-in near the ground (A5.21), and a closed form
    with the field at one place stands in for it over a stretch, its error bounded
    by how far the field varies over the places the body visits (A5.28)."""

    kind = "planet's pull"
    uniform = False
    external = True
    approximable = True  # a closed form follows it, its error bounded by variation (A5.28)

    def __init__(self, planet, axes, formulation="potential"):
        super().__init__(formulation)
        if planet not in PLANETS:
            raise ValueError(f"a planet is one of {sorted(PLANETS)}, not {planet!r}")
        if axes not in (2, 3):
            raise ValueError("a planet's pull needs a scene of two or three axes")
        self.planet = planet
        self.gm, self.radius = PLANETS[planet]
        depth = (
            Vector2(0.0 * METRE, self.radius)
            if axes == 2
            else Vector3(0.0 * METRE, self.radius, 0.0 * METRE)
        )
        self.centre = -depth  # straight below the origin, y down (A1.10)

    def parameters(self):
        """G M, measured; the radius is the model's, exact by choice (A5.23, A5.27)."""
        return [self.gm]

    def given(self, values):
        return self._with("gm", values[id(self.gm)]) if id(self.gm) in values else self

    def potential_at(self, at, masses=(), positions=(), metric=EUCLIDEAN):
        """phi = G M (r - R) / (r R), zero at the ground below the origin (A5.27)."""
        r = metric.distance(at, self.centre, potential.sqrt)
        return self.gm * (r - self.radius) / (r * self.radius)

    def field_at(self, at, masses=(), positions=(), metric=EUCLIDEAN):
        """g = -grad phi, or the law G M / r^2 toward the centre (A5.27)."""
        if self.formulation == "potential":
            return potential.force_from(lambda place: self.potential_at(place, metric=metric), at)
        d = self.centre - at
        r = metric.length(d, potential.sqrt)
        return metric.direction(d, potential.sqrt) * (self.gm / (r * r))

    def forces(self, masses, positions, metric):
        return [self.field_at(x, metric=metric) * m for m, x in zip(masses, positions)]

    def potential_energy(self, masses, positions, metric):
        total = None
        for m, x in zip(masses, positions):
            u = self.potential_at(x, metric=metric) * m
            total = u if total is None else total + u
        return total

    def variation(self, region, at, metric=EUCLIDEAN):
        """A5.28: how far the field anywhere in `region` can differ from its value
        at `at`, axis by axis: a vector of nonnegative bounds in m/s^2. `region` is a
        place whose ranges span the places to cover; the field worked out on it in
        the engine's arithmetic holds the field at every one of them (A0.8), so its
        difference from the field at `at`, at its largest size on each axis, bounds
        the variation."""
        spread = self._enclosed(region, metric) - self._enclosed(at, metric)
        return spread.axis_sizes()

    def _enclosed(self, at, metric):
        """The field at `at` worked by the law, G M / r^2 toward the centre, where the
        law and -grad phi are one field (Euclidean space, or the force formulation):
        on a place whose ranges span a region it encloses the field over the region
        far more tightly than dual numbers do. Otherwise, field_at."""
        if metric.name != "euclidean" and self.formulation == "potential":
            return self.field_at(at, metric=metric)
        d = self.centre - at
        r = metric.length(d)
        return metric.direction(d) * (self.gm / (r * r))

    def conservative(self, metric):
        """-grad phi in the potential formulation; the force law in Euclidean space
        alone (A5.13)."""
        return self.formulation == "potential" or metric.name == "euclidean"

    def central(self, metric):
        return False  # it pulls toward the planet's centre, from outside the bodies


class Gravitation(Field):
    """Every pair of members pulls each other (A5.3, A5.12): by the force law,
    G m1 m2 / r^2 along the unit direction between them, or as the negative
    gradient of the pair's potential energy -G m1 m2 / r; r and the direction by
    the metric."""

    kind = "gravitation"

    def __init__(self, formulation="potential", power=INVERSE_SQUARE):
        super().__init__(formulation)
        self.G = G  # CODATA's, with its range (A5.2); a World may seed it (A5.23)
        self.power = checked_power(power)  # A5.3: 2, or the power a universe bends it to

    def _beyond(self, value, r):
        """`value` times (REACH / r)^(n - 2): itself for the inverse square (A5.3).

        F = G m1 m2 / r^2 (REACH / r)^(n - 2),  U = -G m1 m2 / r (REACH / r)^(n - 2) / (n - 1)
        """
        for _ in range(self.power - INVERSE_SQUARE):
            value = value * REACH / r
        return value

    def _per_power(self, energy, r):
        """A pair's or a place's energy for the law's power: -k / r for n = 2 (A5.3)."""
        if self.power == INVERSE_SQUARE:
            return energy
        return self._beyond(energy, r) * (1.0 / (self.power - 1))

    def parameters(self):
        """G (A5.23)."""
        return [self.G]

    def given(self, values):
        return self._with("G", values[id(self.G)]) if id(self.G) in values else self

    def pair_energy(self, m1, x1, m2, x2, metric):
        r = metric.distance(x1, x2, potential.sqrt)
        return self._per_power(-(self.G * m1 * m2) / r, r)

    def potential_energy(self, masses, positions, metric):
        total = None
        for i in range(len(positions)):
            for j in range(i + 1, len(positions)):
                u = self.pair_energy(masses[i], positions[i], masses[j], positions[j], metric)
                total = u if total is None else total + u
        return total

    def pair_force(self, m1, x1, m2, x2, metric):
        """The force on body 1 from body 2, in this field's formulation (A5.12). Body 2
        feels its reaction, the same law with the bodies exchanged (A2.18)."""
        if self.formulation == "force":
            d = x2 - x1
            r = metric.length(d, potential.sqrt)
            pull = self._beyond(self.G * m1 * m2 / (r * r), r)  # A5.3, as the field's power
            return metric.direction(d, potential.sqrt) * pull
        return _gradient_force(lambda at: self.pair_energy(m1, at, m2, x2, metric), x1)

    def forces(self, masses, positions, metric):
        found = []
        for i, (m, x) in enumerate(zip(masses, positions)):
            total = None
            for j, (other, at) in enumerate(zip(masses, positions)):
                if j != i:
                    pull = self.pair_force(m, x, other, at, metric)  # A2.18: one end each
                    total = pull if total is None else total + pull
            found.append(total if total is not None else _no_force(x))
        return found

    def potential_at(self, at, masses, positions, metric):
        total = None
        for m, x in zip(masses, positions):
            r = metric.distance(at, x, potential.sqrt)
            phi = self._per_power(-(self.G * m) / r, r)
            total = phi if total is None else total + phi
        return total

    def field_at(self, at, masses, positions, metric):
        """G M / r^2 toward each member, summed; the same inverse square in two axes as
        in three, a flat scene being a plane through space (A5.20)."""
        if self.formulation == "potential":
            return potential.force_from(
                lambda place: self.potential_at(place, masses, positions, metric), at
            )
        total = None
        for m, x in zip(masses, positions):
            d = x - at
            r = metric.length(d, potential.sqrt)
            pull = metric.direction(d, potential.sqrt) * self._beyond(self.G * m / (r * r), r)
            total = pull if total is None else total + pull
        return total if total is not None else _still(at)

    def conservative(self, metric):
        """The negative gradient of an energy (A5.13): in the potential formulation
        by construction; in the force formulation in Euclidean space alone, where
        the law is -grad of -G m1 m2 / r. In another metric the law's curl is not
        zero (curl_at computes it at any place: 0.0104 1/s^2 at (6, 8) m from 1e12 kg
        in taxicab space), so it is the negative gradient of no energy (A5.19)."""
        return self.formulation == "potential" or metric.name == "euclidean"

    def central(self, metric):
        """Along the line between the bodies: the force law by construction, and
        -grad of -G m1 m2 / r in Euclidean space alone (A5.13)."""
        return self.formulation == "force" or metric.name == "euclidean"


def _still(x):
    """No acceleration, of the place's number of axes."""
    return Vector.zero(x.axes, METRE / (SECOND * SECOND))


def _no_force(x):
    """No force, in newtons, of the place's number of axes."""
    return Vector.zero(x.axes, NEWTON)


def _gradient_force(energy_at, position):
    """-grad U at `position`, by dual numbers (A5.4): potential.force_from."""
    return potential.force_from(energy_at, position)


class Environment:
    """Space with its metric, and the fields acting in it, each with the set of
    bodies registered to it (A5.11). Bodies are given by their place in the lists
    of masses and positions the environment is handed."""

    def __init__(self, metric=EUCLIDEAN):
        if not isinstance(metric, Metric):
            raise TypeError(f"an environment's space has a Metric, not {metric!r}")
        self.metric = metric
        self.fields = {}  # name -> field
        self.members = {}  # name -> set of body indices
        self.active = {}  # name -> whether the field is on

    def add(self, name, field, members=(), on=True):
        self.fields[name], self.members[name], self.active[name] = field, set(members), on

    def remove(self, name):
        for registry in (self.fields, self.members, self.active):
            registry.pop(name, None)

    def acting(self):
        """The fields that are on, with their members: (name, field, members)."""
        return [(n, f, self.members[n]) for n, f in self.fields.items() if self.active[n]]

    def forces(self, masses, positions, given=None):
        """Each body's net force from every field that is on and holds it (A5.11):
        the sum, over the fields, of each field's force on its members. `given`,
        {id(number): stand-in}, replaces the fields' parameters it names (A5.23)."""
        totals = [None] * len(positions)
        for _, field, members in self.acting():
            chosen = sorted(i for i in members if i < len(positions))
            if not chosen:
                continue
            field = field.given(given) if given else field
            pushes = field.forces([masses[i] for i in chosen], [positions[i] for i in chosen],
                                  self.metric)  # fmt: skip
            for i, force in zip(chosen, pushes):
                totals[i] = force if totals[i] is None else totals[i] + force
        return totals

    def potential_energy(self, masses, positions):
        """The sum of the acting fields' potential energies of their members."""
        total = None
        for _, field, members in self.acting():
            chosen = sorted(i for i in members if i < len(positions))
            if not chosen:
                continue
            u = field.potential_energy([masses[i] for i in chosen],
                                       [positions[i] for i in chosen], self.metric)  # fmt: skip
            if u is not None:
                total = u if total is None else total + u
        return total

    def law(self):
        """The environment as a law of motion for a World (A5.11): each body's
        acceleration its net force from the acting fields over its mass, a body no
        acting field holds unaccelerated; the potential energy of the acting
        fields; uniform when every acting field is."""
        from engine.tier5_gravitation.integrators import Law

        def accelerations(masses, positions, given=None):
            found = []
            for m, x, force in zip(masses, positions, self.forces(masses, positions, given)):
                found.append(_still(x) if force is None else force * (1.0 / m))
            return found

        def potential_energy(masses, positions):
            u = self.potential_energy(masses, positions)
            return (
                u
                if u is not None
                else (masses[0] * 0.0) * Quantity(1.0, METRE * METRE / (SECOND * SECOND))
            )

        return Law(accelerations, potential_energy, uniform=self.uniform(),
                   parameters=self.parameters)  # fmt: skip

    def parameters(self):
        """The parameters of every acting field that holds a body, each once (A5.23)."""
        found = {}
        for _, field, members in self.acting():
            if members:
                for number in field.parameters():
                    found.setdefault(id(number), number)
        return list(found.values())

    def potential_at(self, at, masses, positions):
        """The potential at the place `at`, J/kg, of every acting field from its members,
        a test body there registered to none (A5.12); None where no field acts."""
        total = None
        for _, field, members in self.acting():
            chosen = sorted(i for i in members if i < len(positions))
            phi = field.potential_at(at, [masses[i] for i in chosen],
                                     [positions[i] for i in chosen], self.metric)  # fmt: skip
            if phi is not None:
                total = phi if total is None else total + phi
        return total

    def field_at(self, at, masses, positions):
        """The field at the place `at`, m/s^2, of every acting field from its members:
        the acceleration a test body there would have (A5.12)."""
        total = _still(at)
        for _, field, members in self.acting():
            chosen = sorted(i for i in members if i < len(positions))
            total = total + field.field_at(at, [masses[i] for i in chosen],
                                           [positions[i] for i in chosen], self.metric)  # fmt: skip
        return total

    def uniform(self):
        """Whether every acting field is uniform, so that a closed form follows its members."""
        return all(field.uniform for _, field, _ in self.acting())

    def laws(self, outside_forces=False, masses=None, positions=None):
        """Which conservation laws the environment's symmetries promise (A5.13):
        {law: (expected, reason)} for "energy", "momentum" and "angular momentum".
        `outside_forces`: named forces or torques act besides the fields. Given the
        bodies' masses and places, each force law's curl is computed where each of
        its members is, from the others (A5.19): a curl whose range excludes zero
        proves the law the negative gradient of no energy, and the reason quotes it."""
        acting = [field for _, field, members in self.acting() if members]
        metric = self.metric
        found = {}
        if outside_forces:
            reason = "named forces act besides the fields"
            return {law: (False, reason) for law in ("energy", "momentum", "angular momentum")}
        curled = None if positions is None else self.curl_found(masses, positions)
        broken = [f.kind for f in acting if not f.conservative(metric)]
        if curled is not None:
            kind, _, curl = curled
            found["energy"] = (
                False,
                f"{kind} in the force formulation in {metric.name} space has a curl where a "
                f"member is, {curl:.6g}, its range clear of zero, so it is the negative gradient "
                "of no energy",
            )
        elif broken:
            found["energy"] = (
                False,
                f"{broken[0]} in the force formulation in {metric.name} space is the negative "
                "gradient of no energy",
            )
        else:
            found["energy"] = (
                True,
                "every acting field's force is the negative gradient of its energy",
            )
        outside = [f.kind for f in acting if f.external]
        # A2.18: a field's pulls between its members are pairs, adding nothing to the total
        found["momentum"] = (
            (False, f"the {outside[0]} pulls from outside the bodies")
            if outside else (True, "every acting field pulls in equal and opposite pairs")
        )  # fmt: skip
        sideways = [f for f in acting if not f.central(metric)]
        if outside:
            found["angular momentum"] = (
                False,
                f"the {outside[0]} turns the bodies about the origin",
            )
        elif sideways:
            found["angular momentum"] = (
                False,
                f"{sideways[0].kind}'s force, -grad U, in {metric.name} space does not point "
                "along the line between the bodies",
            )
        else:
            found["angular momentum"] = (True, "every pull is along the line between two bodies")
        return found

    def curl_found(self, masses, positions):
        """The largest curl of an acting force law whose range excludes zero, each
        computed where one of the law's members is, from the other members (A5.19):
        (kind, the member's place in the lists, the curl); None where every curl
        computed agrees with zero. A place where the law has no slope, as the
        taxicab distance has none where a component of the separation is zero
        (A5.17), is passed over."""
        found = None
        for _, field, members in self.acting():
            if field.formulation != "force" or field.uniform:
                continue
            chosen = sorted(i for i in members if i < len(positions))
            for i in chosen:
                others = [j for j in chosen if j != i]
                if not others:
                    continue
                try:
                    curl = field.curl_at(positions[i], [masses[j] for j in others],
                                         [positions[j] for j in others], self.metric)  # fmt: skip
                except (IndeterminateError, ZeroDivisionError):
                    continue
                if _clear_of_zero(curl) and (found is None or _size(curl) > _size(found[2])):
                    found = (field.kind, i, curl)
        return found


def _clear_of_zero(value):
    """Whether a quantity's range, or some component's of a vector, excludes zero."""
    parts = value.components if isinstance(value, Vector) else (value,)
    return any(part.lower > 0.0 or part.upper < 0.0 for part in parts)


def _size(value):
    """The largest nominal size of a quantity, or of a vector's components."""
    parts = value.components if isinstance(value, Vector) else (value,)
    return max(abs(part.value) for part in parts)
