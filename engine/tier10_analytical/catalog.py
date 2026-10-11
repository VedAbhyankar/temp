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

Derivation: docs/tier_notes/tier10.md, "The catalogue".
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier10_analytical.central import CentralPower, orbit
from engine.tier10_analytical.coordinates import Coordinates
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import cos, sin, sqrt, vector
from engine.tier10_analytical.potentials import planet_pull

PER_SECOND = DIMENSIONLESS / SECOND
EARTH = {"gm": EARTH_GM, "radius": EARTH_RADIUS}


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
    n other than 2 is a "what if" (A10.16)."""
    p = _merged(
        {"pull": decimal("1", NEWTON), "scale": decimal("1", METRE),
         "mass": decimal("1", KILOGRAM), "exponent": 2.0},  # fmt: skip
        given,
    )
    force = CentralPower(p["pull"], p["scale"], p["exponent"])
    return orbit(force, p["mass"], name="a body about a centre")


KINDS = {
    "pendulum": pendulum,
    "double pendulum": double_pendulum,
    "triple pendulum": triple_pendulum,
    "spring pendulum": spring_pendulum,
    "bead on a hoop": bead_on_hoop,
    "bead on a cycloid": bead_on_cycloid,
    "bead on a line": bead_on_line,
    "central power": central_power,
}


def build(kind, **given):
    """The catalogue's system of this kind, with `given` parameters in place of defaults."""
    if kind not in KINDS:
        raise KeyError(f"no system {kind!r} in the catalogue; it holds {', '.join(KINDS)}")
    return KINDS[kind](**given)
