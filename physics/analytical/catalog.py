"""Named systems: each a function of its parameters that returns a LagrangianSystem.

Every entry is written once, with the places of its masses and its potential, and runs
in either arithmetic. Near the ground every pull is the planet's real one (A5.27): a
sphere of G M and radius R whose centre lies R below the origin. Each entry's defaults
are the ones its preset uses; any parameter may be given in their place.

  pendulum          a bob on a rod: theta
  double_pendulum   two bobs on two rods: theta_1, theta_2
  triple_pendulum   three bobs on three rods: theta_1, theta_2, theta_3
  spring_pendulum   a bob on a spring: r, theta
  bead_on_hoop      a bead on a hoop turned about its upright diameter at a set rate: theta
  bead_on_cycloid   a bead on an upturned cycloid of rolling radius R: its parameter theta
  bead_on_line      a bead on a straight wire from a top point to a bottom one: s
  central_power     a body about a fixed centre pulling F0 (a / r)^n: r, phi
  thrown_ball       a ball straight up and down: y
  foucault_pendulum a bob on a long rod over a turning planet's ground: x east, z north
  eastward_fall     a body free over a turning planet's ground: x east, y up, z north
  sun_and_jupiter   a small body in the plane of the Sun and Jupiter, in axes turning with
                    them, the barycentre at the origin and Jupiter on the first axis: x, y

Derivation: docs/notes/tier_notes/tier10.md, "The catalogue".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS, SIDEREAL_RATES
from physics.analytical.central import CentralPower, orbit
from physics.analytical.coordinates import Coordinates
from physics.analytical.frames import on_turning_planet, turning
from physics.analytical.lagrangian import LagrangianSystem
from mathematics.core.numbers import cos, sin, sqrt, vector
from physics.analytical.potentials import planet_pull

PER_SECOND = DIMENSIONLESS / SECOND
EARTH = {"gm": EARTH_GM, "radius": EARTH_RADIUS}
TURNING_EARTH = {**EARTH, "spin": SIDEREAL_RATES["earth"]}  # A5.30: the Earth turns
GM = METRE * METRE * METRE / (SECOND * SECOND)
# JPL's DE440 (R. S. Park, W. M. Folkner, J. G. Williams and D. H. Boggs, Astron. J. 161, 105
# (2021), Table 8): GM of the Sun 132 712 440 041.279 km^3/s^2, of Jupiter's system
# 126 712 764.1 km^3/s^2; Jupiter's mean distance 5.20288700 au (E. M. Standish, "Keplerian
# elements for approximate positions of the major planets", JPL (2006), Table 1), the au
# 149 597 870 700 m exactly (IAU 2012 B2).
SUN_GM = decimal("1.32712440041279e20", GM)
JUPITER_GM = decimal("1.267127641e17", GM)
JUPITER_DISTANCE = decimal("7.7834082e11", METRE)  # 5.20288700 au, to 8 digits


def _merged(defaults, given):
    unknown = set(given) - set(defaults)
    if unknown:
        raise ValueError(
            f"unknown parameters {sorted(unknown)}; this system takes {sorted(defaults)}"
        )
    return {**defaults, **given}


def _pulled(places, masses):
    """U = the planet's pull on each mass at its place (A5.27)."""

    def potential(q, t, p):
        total = None
        for name, x in zip(masses, places(q, t, p)):
            u = planet_pull(getattr(p, name), x, p.gm, p.radius)
            total = u if total is None else total + u
        return total

    return potential


def _links(q, p):
    """The bobs of a chain of equal rods hung from the origin, each at angle q_k."""
    found, last = [], None
    for angle in q:
        step = p.length * vector(sin(angle), -cos(angle))
        last = step if last is None else last + step
        found.append(last)
    return found


def _chain(count, given, name):
    p = _merged({"length": decimal("1", METRE), "mass": decimal("1", KILOGRAM), **EARTH}, given)
    names = ("theta",) if count == 1 else tuple(f"theta_{k}" for k in range(1, count + 1))
    masses = ("mass",) * count

    def places(q, t, params):
        return _links(q, params)

    return LagrangianSystem(
        Coordinates(*((n, DIMENSIONLESS) for n in names)),
        p,
        _pulled(places, masses),
        places=places,
        masses=masses,
        name=name,
    )


def pendulum(**given):
    """A bob of `mass` on a massless rod of `length` from a fixed pivot, in the planet's pull."""
    return _chain(1, given, "a pendulum")


def double_pendulum(**given):
    """Two equal bobs on two equal rods: Tier 9's trigger and the spec's chaos."""
    return _chain(2, given, "a double pendulum")


def triple_pendulum(**given):
    """Three equal bobs on three equal rods: three lines of places."""
    return _chain(3, given, "a triple pendulum")


def spring_pendulum(**given):
    """A bob on a spring of `natural` length and `stiffness`, free to stretch and swing: r
    from the pivot and theta from straight down. The defaults hang it 1 m long at rest."""
    p = _merged(
        {"natural": decimal("0.75", METRE), "stiffness": decimal("39.2809", NEWTON / METRE),
         "mass": decimal("1", KILOGRAM), **EARTH},  # fmt: skip
        given,
    )

    def places(q, t, params):
        return [q[0] * vector(sin(q[1]), -cos(q[1]))]

    pull = _pulled(places, ("mass",))

    def potential(q, t, params):
        stretch = q[0] - params.natural
        return 0.5 * params.stiffness * stretch * stretch + pull(q, t, params)

    return LagrangianSystem(
        Coordinates(("r", METRE), ("theta", DIMENSIONLESS)),
        p,
        potential,
        places=places,
        masses=("mass",),
        name="a spring pendulum",
    )


def bead_on_hoop(**given):
    """A bead on a hoop of radius `hoop` turned at `spin` about its upright diameter: theta
    from the bottom. The hoop's turning is a given function of time (A10.4)."""
    p = _merged(
        {"hoop": decimal("0.5", METRE), "mass": decimal("0.1", KILOGRAM),
         "spin": decimal("6", PER_SECOND), **EARTH},  # fmt: skip
        given,
    )

    def places(q, t, params):
        turn = params.spin * t
        r = params.hoop * sin(q[0])
        return [vector(r * cos(turn), -(params.hoop * cos(q[0])), r * sin(turn))]

    def potential(q, t, params):
        height = params.hoop * vector(sin(q[0]), -cos(q[0]))  # the turn leaves its height
        return planet_pull(params.mass, height, params.gm, params.radius)

    return LagrangianSystem(
        Coordinates(("theta", DIMENSIONLESS)),
        p,
        potential,
        places=places,
        masses=("mass",),
        name="a bead on a turning hoop",
    )


def bead_on_cycloid(**given):
    """A bead on the cycloid x = R (theta + sin theta), y = R (1 - cos theta), its bottom at
    theta = 0 and its cusps at -+ pi, 2R above. In theta the mass matrix 2 m R^2 (1 +
    cos theta) is zero at a cusp, where the state is refused (A10.3): a release starts
    just inside it."""
    p = _merged({"rolling": decimal("0.5", METRE), "mass": decimal("1", KILOGRAM), **EARTH}, given)

    def places(q, t, params):
        r = params.rolling
        return [vector(r * (q[0] + sin(q[0])), r * (1.0 - cos(q[0])))]

    return LagrangianSystem(
        Coordinates(("theta", DIMENSIONLESS)),
        p,
        _pulled(places, ("mass",)),
        places=places,
        masses=("mass",),
        name="a bead on a cycloid",
    )


def bead_on_line(**given):
    """A bead on a straight wire from (0, `drop`) to (`run`, 0): s along the wire from
    the top."""
    p = _merged(
        {"drop": decimal("1", METRE), "run": decimal("1.5707963267948966", METRE),
         "mass": decimal("1", KILOGRAM), **EARTH},  # fmt: skip
        given,
    )

    def places(q, t, params):
        length = sqrt(params.run * params.run + params.drop * params.drop)
        share = q[0] / length
        return [vector(share * params.run, params.drop - share * params.drop)]

    return LagrangianSystem(
        Coordinates(("s", METRE)),
        p,
        _pulled(places, ("mass",)),
        places=places,
        masses=("mass",),
        name="a bead on a straight wire",
    )


def central_power(**given):
    """A body of `mass` about a fixed centre pulling `pull` at `scale`, as r^-`exponent`:
    n other than 2 is a "what if" (A10.16); `metric` the universe's (A1.3)."""
    p = _merged(
        {"pull": decimal("1", NEWTON), "scale": decimal("1", METRE),
         "mass": decimal("1", KILOGRAM), "exponent": 2.0, "metric": "euclidean"},  # fmt: skip
        given,
    )
    force = CentralPower(p["pull"], p["scale"], p["exponent"])
    return orbit(force, p["mass"], name="a body about a centre", metric=p["metric"])


def thrown_ball(**given):
    """A ball of `mass` at height y above the ground, in the planet's pull (A5.27): y."""
    p = _merged({"mass": decimal("1", KILOGRAM), **EARTH}, given)

    def places(q, t, params):
        return [vector(0.0 * q[0], q[0])]

    return LagrangianSystem(
        Coordinates(("y", METRE)),
        p,
        _pulled(places, ("mass",)),
        places=places,
        masses=("mass",),
        name="a ball thrown up",
    )


def foucault_pendulum(**given):
    """Foucault's pendulum as it hung in the Pantheon in 1851: a `mass` bob on a rod of
    `length` from a pivot `length` above the ground at `latitude`, the plumb line's (the
    Pantheon's geodetic 48.8462 degrees north, in radians), on the Earth turning at `spin`
    (A5.30); the sphere's origin stands at the geocentric latitude whose plumb line points
    there (A10.12). Its coordinates are the bob's place east and north of the point below the
    pivot, smooth through the bottom; its height follows from the rod (A10.4)."""
    p = _merged(
        {"length": decimal("67", METRE), "mass": decimal("28", KILOGRAM),
         "latitude": decimal("0.8525270170876542", DIMENSIONLESS), **TURNING_EARTH},  # fmt: skip
        given,
    )

    def ground(q, t, params):
        across = q[0] * q[0] + q[1] * q[1]
        rise = across / (params.length + sqrt(params.length * params.length - across))
        return [vector(q[0], rise, q[1])]  # L - sqrt(L^2 - s^2), with no cancellation

    pull = _pulled(ground, ("mass",))
    return LagrangianSystem(
        Coordinates(("x", METRE), ("z", METRE)),
        p,
        pull,
        places=on_turning_planet(ground),
        masses=("mass",),
        name="Foucault's pendulum on the turning Earth",
    )


def eastward_fall(**given):
    """A body of `mass` free over the ground at `latitude`, the plumb line's, of the Earth
    turning at `spin`: its place east, up and north (A5.30, A10.12). The default latitude is
    the Pantheon's geodetic 48.8462 degrees north, in radians."""
    p = _merged(
        {"mass": decimal("1", KILOGRAM), "latitude": decimal("0.8525270170876542", DIMENSIONLESS),
         **TURNING_EARTH},  # fmt: skip
        given,
    )

    def ground(q, t, params):
        return [vector(q[0], q[1], q[2])]

    return LagrangianSystem(
        Coordinates(("x", METRE), ("y", METRE), ("z", METRE)),
        p,
        _pulled(ground, ("mass",)),
        places=on_turning_planet(ground),
        masses=("mass",),
        name="a body falling on the turning Earth",
    )


def sun_and_jupiter(**given):
    """A small body of `mass` in the plane of the Sun and Jupiter, both on circles about
    their barycentre at the origin, in axes turning with them at Omega = sqrt(G (M + m_J) /
    a^3), Jupiter at ((1 - mu) a, 0) and the Sun at (-mu a, 0), mu = m_J / (M + m_J): the
    restricted problem of three bodies (A10.12). U has no t in these axes, so Jacobi's
    integral is kept (A10.5)."""
    p = _merged(
        {"sun_gm": SUN_GM, "jupiter_gm": JUPITER_GM, "distance": JUPITER_DISTANCE,
         "mass": decimal("1", KILOGRAM)},  # fmt: skip
        given,
    )
    total = p["sun_gm"] + p["jupiter_gm"]
    p["spin"] = sqrt(total / (p["distance"] * p["distance"] * p["distance"]))
    p["share"] = p["jupiter_gm"] / total

    def here(q, t, params):
        return [vector(q[0], q[1])]

    def potential(q, t, params):
        a, mu = params.distance, params.share
        sun = vector(q[0] + mu * a, q[1])
        jupiter = vector(q[0] - (1.0 - mu) * a, q[1])
        pulls = params.sun_gm / sqrt(sun.dot(sun)) + params.jupiter_gm / sqrt(jupiter.dot(jupiter))
        return -(params.mass * pulls)

    return LagrangianSystem(
        Coordinates(("x", METRE), ("y", METRE)),
        p,
        potential,
        places=turning(here, "spin"),
        masses=("mass",),
        name="a small body with the Sun and Jupiter",
    )


KINDS = {
    "pendulum": pendulum,
    "double pendulum": double_pendulum,
    "triple pendulum": triple_pendulum,
    "spring pendulum": spring_pendulum,
    "bead on a hoop": bead_on_hoop,
    "bead on a cycloid": bead_on_cycloid,
    "bead on a line": bead_on_line,
    "central power": central_power,
    "thrown ball": thrown_ball,
    "foucault pendulum": foucault_pendulum,
    "eastward fall": eastward_fall,
    "sun and jupiter": sun_and_jupiter,
}


def build(kind, **given):
    """The catalogue's system of this kind, with `given` parameters in place of defaults."""
    if kind not in KINDS:
        raise KeyError(f"no system {kind!r} in the catalogue; it holds {', '.join(KINDS)}")
    return KINDS[kind](**given)
