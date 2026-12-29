"""The environment: space with its metric, and fields that act on the bodies registered
to them (A5.11, A5.12, A5.13).

A body's acceleration is the sum of the forces of every field that is on and holds it,
over its mass. Each field is written in one of two formulations, the scene's choice:

- "force": the force is given as a law, along the line between the bodies;
- "potential": a potential energy is given, and the force is its negative gradient (A5.4).

A field is read at any place as a test body of one kilogram feels it: the potential phi,
the field g and its curl. Derivation: docs/notes/tier_notes/tier5.md, "The potential, the field
and the force" and "Force or potential: what the choice changes".

The module holds the Field base class and its three fields (UniformField, PlanetField,
Gravitation), then the Environment that sums them over the bodies each one holds.
"""

TIER = (5, "")  # the tier that introduced this module

import math

from mathematics.core import quantity as _quantity
from mathematics.core.quantity import (
    METRE,
    SECOND,
    Dimension,
    IndeterminateError,
    Quantity,
    require,
)
from mathematics.geometry.metric import EUCLIDEAN, Metric
from mathematics.geometry.vector import Vector, Vector2, Vector3
from mathematics.core.enforcement import PRECONDITION, enforce
from mathematics.core.units_dynamics import NEWTON
from physics.energy import energy
from mathematics.analysis import calculus
from physics.gravitation import potential
from physics.gravitation.units import GM, OBLATENESS, PLANETS, G

FORMULATIONS = ("potential", "force")
INVERSE_SQUARE = 2  # our universe's power of distance in gravitation's law (A5.3)
POWERS = (2, 3, 4)  # the powers a universe may bend it to (A5.3)
REACH = Quantity(1.0, METRE)  # where a bent law's pull equals Newton's (A5.3)
PER_SECOND = Dimension(time=-1)
STEADY = Quantity(0.0, PER_SECOND)  # our universe's rate Gdot / G: G does not change (A5.2)
FASTEST = 1.0  # the largest |Gdot / G| a universe may bend it to, per second (A5.2)
MIDPOINT_SHARE = 1e-3  # a step's G at its middle leaves out at most this share of G's range


def checked_rate(rate):
    """The rate Gdot / G, per second: 0 in our universe, else a plain number within
    -1 and 1 per second, G growing as G0 exp(rate t) (A5.2).

    A plain number is exact but for a decimal's rounding, a radius within one unit in the
    last place: taken as its nearest double, the rate shifts exp(rate t) by at most
    2.3e-16 |rate t|, below 1e-14 of G for |rate t| up to 40, where G's own measured range
    is 6.6e-5 of it."""
    require(rate, PER_SECOND, "the rate Gdot / G")
    rounding = 2.3e-16 * max(abs(rate.value), 1e-300)  # one unit in the last place, and a bit
    if rate.radius > rounding or abs(rate.value) > FASTEST:  # A5.2: a plain rate within +-1 /s
        raise ValueError(f"Gdot / G is a plain number within -{FASTEST:g} and {FASTEST:g} per "
                         f"second, not {rate!r}")  # fmt: skip
    return rate


def checked_power(power):
    """The power n of distance in gravitation's law, 2 in our universe, else 3 or 4 (A5.3)."""
    if isinstance(power, bool) or power not in POWERS:  # A5.3
        raise ValueError(f"gravitation's power of distance is one of {POWERS}, not {power!r}")
    return int(power)


class Field:
    """A property of the environment acting on the bodies registered to it (A5.12).

    formulation: "force" or "potential".

    A subclass fills in the methods below. Each takes the masses and positions of the bodies
    registered to the field, and the space's metric, so that a distance is the metric's.
    """

    kind = "field"
    reads = "gravitational"  # what a test body reads of it: its per-kilogram or per-coulomb kin
    uniform = False  # whether the force on a body is the same wherever it is
    external = False  # whether it acts from outside the bodies, so that momentum is not kept

    def __init__(self, formulation="potential"):
        """A field written as a law ("force") or as an energy ("potential")."""
        if formulation not in FORMULATIONS:
            raise ValueError(f"a field is formulated as one of {FORMULATIONS}, not {formulation!r}")
        self.formulation = formulation

    def potential_energy(self, masses, positions, metric):
        """The members' potential energy in this field, or None if it has none."""
        raise NotImplementedError

    def forces(self, masses, positions, metric):
        """The force this field gives each member, in their order."""
        raise NotImplementedError

    def accelerations(self, masses, positions, metric):
        """The acceleration this field gives each member: its force over the mass."""
        return [f * (1.0 / m) for f, m in zip(self.forces(masses, positions, metric), masses)]

    def potential_at(self, at, masses, positions, metric):
        """The potential phi at the place `at`, in J/kg: a test body's energy per kg (A5.12)."""
        raise NotImplementedError

    def field_at(self, at, masses, positions, metric):
        """The field g at the place `at`, in m/s^2: the force per kilogram on a test body (A5.12).

        -grad phi in the potential formulation, the law itself in the force formulation.
        """
        raise NotImplementedError

    def curl_at(self, at, masses, positions, metric):
        """The curl of the field at the place `at`, in 1/s^2, by dual numbers (A5.19).

        A curl other than zero anywhere means the force is the gradient of no energy.
        """
        return calculus.curl(lambda place: self.field_at(place, masses, positions, metric), at)

    def conservative(self, metric):
        """Whether its forces are the negative gradient of an energy, so energy is kept (A5.13)."""
        raise NotImplementedError

    def central(self, metric):
        """Whether it pushes each pair along their line and nothing from outside (A5.13).

        Such a field keeps angular momentum.
        """
        raise NotImplementedError

    def parameters(self):
        """The measured numbers its forces are made of, each a World may seed (A5.23)."""
        return []

    def given(self, values):
        """This field with the parameters `values` names replaced, a copy where any is (A5.23).

        values: {id(number): stand-in}, such as a dual a World seeds.
        """
        return self

    def _with(self, name, value):
        """A copy of this field whose attribute `name` is `value`."""
        twin = object.__new__(type(self))
        twin.__dict__.update(self.__dict__)
        setattr(twin, name, value)
        return twin


class UniformField(Field):
    """A uniform acceleration field g, the same vector at every place (A5.11, A5.21).

        phi = -g . x,   U = -m g . x,   zero at the origin

    Near a planet's surface it stands in for Newton's pull (gravity.surface_field).
    """

    kind = "uniform field"
    uniform = True
    external = True

    def __init__(self, g, formulation="potential"):
        """g: the acceleration vector, in m/s^2."""
        super().__init__(formulation)
        self.g = g

    def parameters(self):
        """g's components (A5.23)."""
        return list(self.g.components)

    def given(self, values):
        """This field with a stand-in for any of g's components `values` names (A5.23)."""
        if not any(id(c) in values for c in self.g.components):
            return self
        return self._with("g", self.g.map(lambda c: values.get(id(c), c)))

    def potential_energy(self, masses, positions, metric):
        """The sum of -m g . x over the members, in J."""
        origin = Vector.zero(positions[0].axes, METRE)
        total = None
        for m, x in zip(masses, positions):
            u = energy.potential(m, self.g, x, origin)
            total = u if total is None else total + u
        return total

    def forces(self, masses, positions, metric):
        """m g on each member: the law itself, or -grad U with U = -m g . x, the same (A5.4)."""
        if self.formulation == "force":
            return [self.g * m for m in masses]
        origin = Vector.zero(positions[0].axes, METRE)
        return [
            potential.force_from(lambda at, m=m: energy.potential(m, self.g, at, origin), x)
            for m, x in zip(masses, positions)
        ]

    def accelerations(self, masses, positions, metric):
        """g for every member: the mass that feels the field resists it (A2.7), so m is not read."""
        return [self.g for _ in masses]  # A2.7: m g / m = g, no ranged m divided by itself

    def potential_at(self, at, masses, positions, metric):
        """phi = -g . x, in J/kg."""
        return -self.g.dot(at)  # phi = -g . x, zero at the origin

    def field_at(self, at, masses, positions, metric):
        """g, the same at every place: given, or -grad phi."""
        if self.formulation == "force":
            return self.g
        return potential.force_from(lambda place: -self.g.dot(place), at)

    def conservative(self, metric):
        """Always true: the curl of a constant field is zero."""
        return True  # g = -grad(-g . x) in either formulation, in any metric: no curl

    def central(self, metric):
        """Always false."""
        return False  # it pushes every member the same way, from outside


class PlanetField(Field):
    """A planet's pull, the planet the scene's background: a fixed sphere of G M and radius R,
    its centre a depth R below the origin (A5.21, A5.27), or at the origin (A5.27, centred).

        phi = G M (r - R) / (r R),   zero at the ground below the origin

    Centred, the scene's origin is the planet's centre and phi is zero far away; with its
    oblateness to degree 2 (A5.46), the pole along the scene's last axis,

        phi = -(G M / r) [1 - J2 (a_E / r)^2 P2(sin lat)],   P2(s) = (3 s^2 - 1) / 2,
        sin lat = (x . k) / r

    and the pull is -grad phi, the named gradient of the calculus (A5.18).

    Derivation: docs/notes/tier_notes/tier5.md, "The planet's pull" and "The oblate Earth: J2".
    """

    kind = "planet's pull"
    uniform = False
    external = True
    approximable = True  # a closed form follows it, its error bounded by variation (A5.28)

    def __init__(self, planet, axes, formulation="potential", centred=False, degree=0):
        """planet: a name in units.PLANETS; axes: 2 or 3, the scene's.

        centred: the planet's centre at the origin, for a scene of orbits (A5.27, centred).
        degree: 0 for a sphere, 2 for the planet's J2 (A5.46), on a centred planet only.
        """
        super().__init__(formulation)
        if planet not in PLANETS:
            raise ValueError(f"a planet is one of {sorted(PLANETS)}, not {planet!r}")
        if axes not in (2, 3):
            raise ValueError("a planet's pull needs a scene of two or three axes")
        if degree not in (0, 2):  # A5.46: a sphere, or degree 2
            raise ValueError(f"a planet's field is of degree 0 or 2, not {degree!r} (A5.46)")
        if degree == 2 and not centred:  # A5.46: J2 is read from the planet's centre
            raise ValueError("an oblate planet's field needs the planet centred (A5.46)")
        if degree == 2 and planet not in OBLATENESS:  # A5.46: only the Earth's J2 is read
            raise ValueError(f"no J2 is held for {planet!r}; known: {sorted(OBLATENESS)} (A5.46)")
        self.planet, self.centred, self.degree = planet, bool(centred), degree
        self.gm, self.radius = PLANETS[planet]
        self.j2, self.reference = OBLATENESS[planet] if degree == 2 else (None, None)
        depth = (
            Vector2(0.0 * METRE, self.radius)
            if axes == 2
            else Vector3(0.0 * METRE, self.radius, 0.0 * METRE)
        )
        self.centre = Vector.zero(axes, METRE) if centred else -depth  # A5.27: or below
        # A5.28: a closed form of constant pull follows a body near the ground; an orbit
        # about a centred planet turns its pull through a whole turn, so none follows it
        self.approximable = not self.centred

    def parameters(self):
        """G M, measured, and J2 when it acts; the radius is the model's (A5.23, A5.27)."""
        return [self.gm] if self.j2 is None else [self.gm, self.j2]

    def given(self, values):
        """This field with a stand-in for G M or J2, if `values` names them (A5.23)."""
        field = self._with("gm", values[id(self.gm)]) if id(self.gm) in values else self
        if self.j2 is not None and id(self.j2) in values:
            field = field._with("j2", values[id(self.j2)])
        return field

    def potential_at(self, at, masses=(), positions=(), metric=EUCLIDEAN):
        """phi at `at`: zero at the ground below the origin (A5.27), or far away, centred.

        Centred, of degree 2: -(G M / r) [1 - J2 (a_E / r)^2 P2(sin lat)] (A5.46).
        """
        r = metric.distance(at, self.centre, potential.sqrt)
        if not self.centred:
            return self.gm * (r - self.radius) / (r * self.radius)
        if self.j2 is None:
            return -(self.gm / r)
        if metric.name != "euclidean":  # A5.46: latitude is Euclid's angle from the equator
            raise ValueError("an oblate planet's latitude is read in Euclidean space (A5.46)")
        s = _polar_part(at) / r  # sin lat; zero in a plane of two axes, the equator's
        p2 = 1.5 * s * s - 0.5  # P2(s) = (3 s^2 - 1) / 2
        ratio = self.reference / r
        return -(self.gm / r) * (1.0 - self.j2 * ratio * ratio * p2)  # A5.46: degree 2

    def field_at(self, at, masses=(), positions=(), metric=EUCLIDEAN):
        """g = -grad phi, by the calculus's gradient, or the law the scene's formulation names
        (A5.12, A5.27): G M / r^2 toward the centre, or, of degree 2, -grad phi worked by hand
        (A5.46):

            g = -(G M / r^3) [1 + (3/2) J2 (a_E/r)^2 (1 - 5 s^2)] x - 3 G M J2 a_E^2 (x . k) k / r^5

        s = (x . k) / r; the centre at the origin. The two agree within their ranges (test).
        """
        if self.formulation == "potential":
            return potential.force_from(lambda place: self.potential_at(place, metric=metric), at)
        d = self.centre - at
        r = metric.length(d, potential.sqrt)
        central = d * (1.0 / r) * (self.gm / (r * r))  # metric.direction(d), r measured once
        if self.j2 is None:
            return central
        if metric.name != "euclidean":  # A5.46: latitude is Euclid's angle from the equator
            raise ValueError("an oblate planet's latitude is read in Euclidean space (A5.46)")
        z = _polar_part(at)
        s = z / r
        ratio = self.reference / r
        share = (1.5 * self.j2) * ratio * ratio  # (3/2) J2 (a_E / r)^2
        bulge = central * (share * (1.0 - 5.0 * s * s))  # A5.46: the gradient's radial part
        pole = _pole(at.axes) * ((2.0 * share) * self.gm * z / (r * r * r))  # and its polar part
        return central + bulge - pole

    def accelerations(self, masses, positions, metric):
        """g at each member's place: gravitational and inertial mass are one (A2.7), so m cancels."""
        return [self.field_at(x, metric=metric) for x in positions]  # A2.7: m g / m = g

    def forces(self, masses, positions, metric):
        """m g at each member's place."""
        return [self.field_at(x, metric=metric) * m for m, x in zip(masses, positions)]

    def potential_energy(self, masses, positions, metric):
        """The sum of m phi over the members, in J."""
        total = None
        for m, x in zip(masses, positions):
            u = self.potential_at(x, metric=metric) * m
            total = u if total is None else total + u
        return total

    def variation(self, region, at, metric=EUCLIDEAN):
        """How far the field anywhere in `region` can differ from its value at `at` (A5.28).

        A vector of nonnegative bounds in m/s^2, axis by axis.
        region: a place whose ranges span the places to cover (A0.8).
        """
        spread = self._enclosed(region, metric) - self._enclosed(at, metric)
        return spread.axis_sizes()

    def _enclosed(self, at, metric):
        """The field at `at`, by the law G M / r^2 where the law and -grad phi agree.

        Over a wide place the law encloses the field more tightly than dual numbers do.
        Elsewhere, field_at.
        """
        mode = _quantity._OUTWARD[0]
        kept = self.__dict__.setdefault("_enclosed_kept", {})  # id of a place -> its entry, oldest first
        entry = kept.pop(id(at), None)
        if (entry is not None and entry[0] is at and entry[1] is metric
                and entry[2] == self.formulation and entry[3] == mode):  # fmt: skip
            kept[id(at)] = entry  # the same place object, worked once (a pure function of it; performance only)
            return entry[4]
        if metric.name != "euclidean" and self.formulation == "potential":
            value = self.field_at(at, metric=metric)
        else:
            d = self.centre - at
            r = metric.length(d)
            value = d * (1.0 / r) * (self.gm / (r * r))  # metric.direction(d), r measured once
        kept[id(at)] = (at, metric, self.formulation, mode, value)
        if len(kept) > 64:
            del kept[next(iter(kept))]
        return value

    def conservative(self, metric):
        """True in the potential formulation, and for the force law in Euclidean space (A5.13)."""
        return self.formulation == "potential" or metric.name == "euclidean"

    def central(self, metric):
        """Always false: the pull comes from the planet, which is no member, so from outside."""
        return False  # it pulls toward the planet's centre, from outside the bodies


class Gravitation(Field):
    """Every pair of members pulls each other, r and the direction by the metric (A5.3, A5.12).

    force formulation:      F = G m1 m2 / r^2 along the unit direction
    potential formulation:  F = -grad (-G m1 m2 / r)
    """

    kind = "gravitation"

    def __init__(self, formulation="potential", power=INVERSE_SQUARE, rate=STEADY,
                 inside_allowed=False):  # fmt: skip
        """power: n in a pull G m1 m2 / r^n, 2 in our universe; 3 or 4 in a bent one (A5.3).
        rate: Gdot / G, zero in our universe; else G is G0 exp(rate t) at time t (A5.2).
        inside_allowed: True where a scene bends A5.47 and lets a body lie inside a radius."""
        super().__init__(formulation)
        self.G = G  # CODATA's, with its range (A5.2); a World may seed it (A5.23)
        self.power = checked_power(power)  # A5.3: 2, or the power a universe bends it to
        self.rate = checked_rate(rate)  # A5.2: zero, or the rate a universe bends it to
        self.scale = 1.0  # G(t) / G0, exp(rate t): 1 in our universe at every moment
        self.gms = None  # each member's G M where its pull is given by it, else None (A5.43)
        self.bodies = None  # (name, radius or None) for each member, by_radius (A5.47)
        self.held = frozenset()  # pairs of members joined by a contact, by_stuck_pairs (A4.9)
        self.reach = REACH  # where a bent power's pull equals Newton's (A5.3); a scene may set another
        self.inside_allowed = bool(inside_allowed)  # A5.47: ours refuses; a bend allows

    def at(self, time, dt=None):
        """Set G to its value at `time`: G0 exp(rate t), G0 itself while the rate is ours.

        A step takes G at its middle, t + dt / 2, constant through the step: the midpoint
        rule, whose share left out of the step's impulse is (rate dt)^2 / 24 (the integral of
        exp(rate s) over the step against exp at its middle times dt, to the first term). The
        step is refused where that share passes MIDPOINT_SHARE of G's own relative range."""
        if self.rate.value == 0.0:  # A5.2: ours, G constant
            self.scale = 1.0
            return
        if dt is not None:
            left_out = (abs(self.rate.value) * dt.value) ** 2 / 24.0
            if left_out > MIDPOINT_SHARE * self.G.radius / self.G.value:  # A5.2: G's middle
                raise ValueError(
                    f"a step of {dt.value:g} s with Gdot / G = {self.rate.value:g} per second "
                    f"leaves out {left_out:.2g} of G's change, more than {MIDPOINT_SHARE:g} of "
                    "G's measured range: take a smaller step (A5.2)"
                )
        if abs(self.rate.value * time.value) > 40.0:  # A5.2: the rate's rounding, as checked
            raise ValueError(f"G has changed by exp({self.rate.value * time.value:.3g}); a run "
                             "keeps |rate t| within 40, where the rate's rounding stays below "
                             "1e-14 of G (A5.2)")  # fmt: skip
        self.scale = math.exp(self.rate.value * time.value)  # A5.2: G0 exp(rate t)

    def _g(self):
        """G now: G0 times exp(rate t), G0 itself in our universe (A5.2)."""
        return self.G if self.scale == 1.0 else self.G * self.scale

    def _gm(self, gm):
        """A member's G M now: as measured, times exp(rate t) where G changes, M fixed (A5.2)."""
        return gm if self.scale == 1.0 else gm * self.scale

    def by_gm(self, gms):
        """This field with each member's pull given by its G M, None for a member's G m (A5.43).

        gms: one entry for each member, in the order of the masses its methods are given.
        A pull given by G M carries G M's range alone: the Sun's is known to 2 parts in 10^10,
        G to 2.2 parts in 10^5.
        """
        gms = tuple(gms)
        for gm in gms:
            if gm is not None:
                require(gm, GM, "a pull's G M")  # A5.43: a G M, m^3/s^2
        if all(gm is None for gm in gms):
            return self
        return self._with("gms", gms)

    def by_radius(self, bodies):
        """This field with each member's name and radius, None for a point (A5.47).

        bodies: one (name, radius or None) for each member, in the order of the masses its
        methods are given. A member with no radius is a point, and is not checked.
        """
        bodies = tuple(bodies)
        if all(radius is None for _, radius in bodies):
            return self
        for _, radius in bodies:
            if radius is not None:
                require(radius, METRE, "a body's radius")  # A5.47: a length
        return self._with("bodies", bodies)

    def by_stuck_pairs(self, pairs):
        """This field with each pair of members (i, j) joined by a contact (A4.9, Tier 4).

        A stuck pair moves as one body: on each member the pair's mutual pull and the surface's
        push cancel, so the pull between them is not read, nor its A5.47 check.
        """
        held = frozenset(frozenset(pair) for pair in pairs)
        return self if not held else self._with("held", held)

    def _outside(self, i, j, at_i, at_j, metric):
        """A5.47: member i's place may not lie inside member j's radius, the point-mass pull
        G M / r^2 being the sphere's only outside it (Principia I, Props. 70-73).

        The separation's range must lie at or beyond the radius's upper end, else refused
        naming both bodies. A bent scene (inside_allowed) takes the pull everywhere.
        """
        if self.bodies is None or self.inside_allowed or self.bodies[j][1] is None:
            return  # A5.47: no radius, or the scene says otherwise
        radius = self.bodies[j][1]
        r = metric.distance(at_i, at_j, potential.sqrt)
        enforce(
            "A5.47",
            r.lower >= radius.upper,  # A5.47: r >= R on every part of r's range
            f"the separation of {self.bodies[i][0]} from {self.bodies[j][0]} has the range "
            f"{r}, which may fall below {self.bodies[j][0]}'s radius {radius}: inside a sphere "
            "the pull is not G M / r^2 (Principia I, Props. 70-73)",
            lift=PRECONDITION,
        )

    def _strength(self, j, m):
        """k_j, member j's pull at 1 m: its G M where given, else G m (A5.43)."""
        if self.gms is not None and self.gms[j] is not None:
            return self._gm(self.gms[j])  # A5.43: G M as measured, without G's range
        return self._g() * m

    def _beyond(self, value, r):
        """`value` times (R / r)^(n - 2), R the field's reach (1 m unless the scene sets it): itself for the
        inverse square (A5.3).

        F = G m1 m2 / r^2 (REACH / r)^(n - 2),  U = -G m1 m2 / r (REACH / r)^(n - 2) / (n - 1)
        """
        for _ in range(self.power - INVERSE_SQUARE):
            value = value * self.reach / r
        return value

    def _per_power(self, energy, r):
        """A pair's or a place's energy for the law's power: -k / r for n = 2 (A5.3)."""
        if self.power == INVERSE_SQUARE:
            return energy
        return self._beyond(energy, r) * (1.0 / (self.power - 1))

    def parameters(self):
        """G where a member's pull is G m, and each G M a member's pull is given by (A5.23).

        A field whose every member is given by its G M has no G among its parameters (A5.43).
        """
        gms = self.gms or ()
        found = [gm for gm in gms if gm is not None]
        return found if gms and len(found) == len(gms) else [self.G, *found]

    def given(self, values):
        """This field with a stand-in for G and for each G M that `values` names (A5.23)."""
        twin = self._with("G", values[id(self.G)]) if id(self.G) in values else self
        if self.gms is not None and any(id(gm) in values for gm in self.gms if gm is not None):
            swapped = tuple(values.get(id(gm), gm) if gm is not None else None for gm in self.gms)
            twin = twin._with("gms", swapped)
        return twin

    def pair_energy(self, m1, x1, m2, x2, metric, gm2=None):
        """One pair's potential energy, -G m1 m2 / r for n = 2, in J (A5.4).

        gm2: body 2's G M where its pull is given by it: -m1 G M2 / r (A5.43).
        """
        r = metric.distance(x1, x2, potential.sqrt)
        if gm2 is None:
            return self._per_power(-(self._g() * m1 * m2) / r, r)
        return self._per_power(-(m1 * self._gm(gm2)) / r, r)  # A5.43: G M as measured, without G

    def potential_energy(self, masses, positions, metric):
        """The sum of the pair energies over every pair once."""
        total = None
        for i in range(len(positions)):
            for j in range(i + 1, len(positions)):
                # A5.43: the pair's energy by whichever end is given by its G M
                one, two = (i, j) if self._given_gm(i) is None else (j, i)
                u = self.pair_energy(masses[one], positions[one], masses[two], positions[two],
                                     metric, self._given_gm(two))  # fmt: skip
                total = u if total is None else total + u
        return total

    def _given_gm(self, j):
        """Member j's G M where its pull is given by it, else None (A5.43)."""
        return None if self.gms is None else self.gms[j]

    def pair_force(self, m1, x1, m2, x2, metric, gm2=None):
        """The force on body 1 from body 2, in this field's formulation (A5.12, A2.18).

        F = m1 k2 / r^2 along the line,   k2 = G m2, or body 2's G M where given (A5.43)
        """
        if self.formulation == "force":
            d = x2 - x1
            r = metric.length(d, potential.sqrt)
            if gm2 is None:
                pull = self._beyond(self._g() * m1 * m2 / (r * r), r)  # A5.3, the field's power
            else:  # A5.43: G M as measured, without G's range
                pull = self._beyond(m1 * self._gm(gm2) / (r * r), r)
            return d * (1.0 / r) * pull  # metric.direction(d), its length r measured once
        return _gradient_force(lambda at: self.pair_energy(m1, at, m2, x2, metric, gm2), x1)

    def forces(self, masses, positions, metric):
        """The sum of the pair forces on each member from every other (A2.18)."""
        found = []
        for i, (m, x) in enumerate(zip(masses, positions)):
            total = None
            for j, (other, at) in enumerate(zip(masses, positions)):
                if j != i and frozenset((i, j)) not in self.held:  # A4.9: a joined pair's pull
                    # and the surface's push cancel on each member, so neither is read
                    self._outside(i, j, x, at, metric)  # A5.47: i's place outside j's radius
                    pull = self.pair_force(m, x, other, at, metric, self._given_gm(j))  # A2.18
                    total = pull if total is None else total + pull
            found.append(total if total is not None else _no_force(x))
        return found

    def potential_at(self, at, masses, positions, metric):
        """phi = -G M / r summed over the members, in J/kg (n = 2)."""
        total = None
        for j, (m, x) in enumerate(zip(masses, positions)):
            r = metric.distance(at, x, potential.sqrt)
            phi = self._per_power(-self._strength(j, m) / r, r)  # A5.43: G M or G m
            total = phi if total is None else total + phi
        return total

    def field_at(self, at, masses, positions, metric):
        """The sum of G M / r^2 toward each member, in two axes as in three (A5.20)."""
        if self.formulation == "potential":
            return potential.force_from(
                lambda place: self.potential_at(place, masses, positions, metric), at
            )
        total = None
        for j, (m, x) in enumerate(zip(masses, positions)):
            d = x - at
            r = metric.length(d, potential.sqrt)
            k = self._strength(j, m)  # A5.43: G M where given, else G m
            pull = d * (1.0 / r) * self._beyond(k / (r * r), r)  # metric.direction(d)
            total = pull if total is None else total + pull
        return total if total is not None else _still(at)

    def conservative(self, metric):
        """True in the potential formulation, and for the force law in Euclidean space.

        In another metric the force law has a curl (A5.13, A5.19).
        """
        return self.formulation == "potential" or metric.name == "euclidean"

    def central(self, metric):
        """True for the force law, and for -grad U in Euclidean space (A5.13)."""
        return self.formulation == "force" or metric.name == "euclidean"


def _polar_part(x):
    """x . k, the place's part along the pole, k the scene's last axis in three axes; zero in
    a plane of two axes, which is the equator's (A5.46)."""
    if x.axes == 2:
        return 0.0 * x[0]
    return x[2]


def _pole(axes):
    """k, the unit vector along the pole, the scene's last axis; in a plane of two axes, where
    the plane is the equator, the zero vector (A5.46)."""
    one, zero = Quantity(1.0, Dimension()), Quantity(0.0, Dimension())
    return Vector(zero, zero, one) if axes == 3 else Vector(zero, zero)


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
    """Space with its metric, and the fields acting in it, each with its bodies (A5.11).

    A body is named by its index in the lists of masses and positions.
    """

    def __init__(self, metric=EUCLIDEAN):
        """metric: how space measures a distance and a direction (A5.11)."""
        if not isinstance(metric, Metric):
            raise TypeError(f"an environment's space has a Metric, not {metric!r}")
        self.metric = metric
        self.fields = {}  # name -> field
        self.members = {}  # name -> set of body indices
        self.active = {}  # name -> whether the field is on

    def add(self, name, field, members=(), on=True):
        """Register `field` under `name`, holding the bodies of index `members`."""
        self.fields[name], self.members[name], self.active[name] = field, set(members), on

    def remove(self, name):
        """Drop the field `name`, if it is registered."""
        for registry in (self.fields, self.members, self.active):
            registry.pop(name, None)

    def acting(self):
        """The fields that are on, with their members: (name, field, members)."""
        return [(n, f, self.members[n]) for n, f in self.fields.items() if self.active[n]]

    def forces(self, masses, positions, given=None):
        """Each body's net force from every field that is on and holds it (A5.11).

        given: {id(number): stand-in}, replacing the fields' parameters it names (A5.23).
        """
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

    def accelerations(self, masses, positions, given=None):
        """Each body's acceleration from the fields that are on, None where none holds it.

        A gravitational field gives every body its g (A2.7), so m is not divided out of m g
        and a ranged mass does not widen the fall.
        """
        totals = [None] * len(positions)
        for _, field, members in self.acting():
            chosen = sorted(i for i in members if i < len(positions))
            if not chosen:
                continue
            field = field.given(given) if given else field
            pulls = field.accelerations([masses[i] for i in chosen],
                                        [positions[i] for i in chosen], self.metric)  # fmt: skip
            for i, a in zip(chosen, pulls):
                totals[i] = a if totals[i] is None else totals[i] + a
        return totals

    def law(self):
        """The environment as a Law: each acceleration the net force over the mass (A5.11)."""
        from physics.gravitation.laws import Law

        def accelerations(masses, positions, given=None):
            found = []
            totals = self.accelerations(masses, positions, given)
            for x, a in zip(positions, totals):
                found.append(_still(x) if a is None else a)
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

    def potential_at(self, at, masses, positions, reads="gravitational"):
        """The potential at the place `at` of every acting field of the kind `reads` (A5.12).

        In J/kg for "gravitational", in volts for "electric". None where no such field acts.
        Fields of different kinds are summed apart, each in its own unit.
        """
        total = None
        for _, field, members in self._reading(reads):
            chosen = sorted(i for i in members if i < len(positions))
            phi = field.potential_at(at, [masses[i] for i in chosen],
                                     [positions[i] for i in chosen], self.metric)  # fmt: skip
            if phi is not None:
                total = phi if total is None else total + phi
        return total

    def field_at(self, at, masses, positions, reads="gravitational"):
        """The field of the kind `reads` at the place `at` (A5.12).

        "gravitational": in m/s^2, a test body's acceleration, zero where no field acts.
        "electric": in V/m, the force per coulomb on a test charge; None where none acts.
        """
        total = _still(at) if reads == "gravitational" else None
        for _, field, members in self._reading(reads):
            chosen = sorted(i for i in members if i < len(positions))
            found = field.field_at(at, [masses[i] for i in chosen],
                                   [positions[i] for i in chosen], self.metric)  # fmt: skip
            total = found if total is None else total + found
        return total

    def _reading(self, reads):
        """The acting fields of one kind: a sum never mixes a J/kg with a volt (A5.12)."""
        return [(n, f, m) for n, f, m in self.acting() if f.reads == reads]

    def uniform(self):
        """Whether every acting field is uniform, so that a closed form follows its members."""
        return all(field.uniform for _, field, _ in self.acting())

    def laws(self, outside_forces=False, masses=None, positions=None):
        """{law: (expected, reason)}: the conservation laws the symmetries promise (A5.13).

        The laws are "energy", "momentum" and "angular momentum".
        outside_forces: named forces or torques act besides the fields.
        masses, positions: given, each force law's curl is computed where its members are
        (A5.19), and a curl clear of zero is quoted.
        """
        if outside_forces:
            reason = "named forces act besides the fields"
            return {law: (False, reason) for law in ("energy", "momentum", "angular momentum")}
        acting = [field for _, field, members in self.acting() if members]
        curled = None if positions is None else self.curl_found(masses, positions)
        outside = [f.kind for f in acting if f.external]
        return {
            "energy": self._energy_promise(acting, curled),
            "momentum": _momentum_promise(outside),
            "angular momentum": self._turning_promise(acting, outside),
        }

    def _energy_promise(self, acting, curled):
        """(expected, reason) for energy: kept unless a force law has a curl (A5.13, A5.19)."""
        metric = self.metric
        broken = [f.kind for f in acting if not f.conservative(metric)]
        if curled is not None:
            kind, _, curl = curled
            return (
                False,
                f"{kind} in the force formulation in {metric.name} space has a curl where a "
                f"member is, {curl:.6g}, its range clear of zero, so it is the negative gradient "
                "of no energy",
            )
        if broken:
            return (
                False,
                f"{broken[0]} in the force formulation in {metric.name} space is the negative "
                "gradient of no energy",
            )
        return (True, "every acting field's force is the negative gradient of its energy")

    def _turning_promise(self, acting, outside):
        """(expected, reason) for angular momentum: kept when every pull is central (A5.13)."""
        sideways = [f for f in acting if not f.central(self.metric)]
        if outside:
            return (False, f"the {outside[0]} turns the bodies about the origin")
        if sideways:
            return (
                False,
                f"{sideways[0].kind}'s force, -grad U, in {self.metric.name} space does not point "
                "along the line between the bodies",
            )
        return (True, "every pull is along the line between two bodies")

    def curl_found(self, masses, positions):
        """(kind, member index, curl): the largest curl clear of zero of an acting force law,
        each taken where a member is, from the others (A5.19).

        None where every curl agrees with zero. A place with no slope is passed over (A5.17).
        """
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


def _momentum_promise(outside):
    """(expected, reason) for momentum: kept unless a field pulls from outside (A5.13)."""
    # A2.18: a field's pulls between its members are pairs, adding nothing to the total
    if outside:
        return (False, f"the {outside[0]} pulls from outside the bodies")
    return (True, "every acting field pulls in equal and opposite pairs")


def _clear_of_zero(value):
    """Whether a quantity's range, or some component's of a vector, excludes zero."""
    parts = value.components if isinstance(value, Vector) else (value,)
    return any(part.lower > 0.0 or part.upper < 0.0 for part in parts)


def _size(value):
    """The largest nominal size of a quantity, or of a vector's components."""
    parts = value.components if isinstance(value, Vector) else (value,)
    return max(abs(part.value) for part in parts)
