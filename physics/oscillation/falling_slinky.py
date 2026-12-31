"""The falling slinky with a weight at its end, in closed form (A9.29 to A9.31).

A uniform spring of mass m, total stiffness k and zero natural length hangs from a ceiling,
stretched in balance under its own weight and the weight M of a block at its end. Its top is
let go at t = 0. Below the collapse front nothing has moved: each turn still hangs in balance.

Derivation. Let xi in [0, 1] be the share of the spring's mass above a point, counted from the
top, so the mass below the point is m (1 - xi) + M and the tension there is

    T(xi) = g (m (1 - xi) + M),

the weight it carries. A turn of mass fraction d xi at tension T is stretched by dx = T d xi / k,
and zero natural length makes that its whole length. The total external force on the system is
its weight, so the system's momentum is (m + M) g t: the impulse the weight has given it, with
nothing below the front yet moving. Its time integral is the total mass times the centre of
mass's fall. When the front reaches M, every turn has fallen from its place to M's, the length
below it; summing those falls over the turns, each weighted by its mass m d xi, and swapping the
order of the two integrals, equates the centre of mass's fall with the impulse's integral:

    (m g / k) int_0^1 xi (m (1 - xi) + M) d xi = (m + M) g int_0^{t_c} t dt,

the left side is (m g / k) (m / 6 + M / 2) = (m g / k) (m + 3 M) / 6, since
int_0^1 xi (1 - xi) d xi = 1/6 and int_0^1 xi d xi = 1/2, and the right side is (m + M) g t_c^2 / 2.
Solving,

    t_c^2 = m (m + 3 M) / (3 k (m + M)),    t_c = sqrt(m (m + 3 M) / (3 k (m + M))).

For M = 0 this is sqrt(m / (3 k)), the ideal slinky's collapse time (FALLING_SLINKY). After the
collapse the lump is one body of mass m + M moving at g t (its momentum over its mass), so
from t_c the weight has velocity g t_c and falls with the acceleration g: its displacement from
its start is (1/2) g (t^2 - t_c^2), and it reaches a floor h below at

    T = sqrt(t_c^2 + 2 h / g),

against sqrt(2 h / g) for a rigid body of the same total mass released at once (the news of the
release arriving at once, A5 relaxed). The planet's pull g is the planet's record's G M / R^2
(A5.3); no literal stands in for it.

The M = 0 limit is the ideal slinky of the existing FALLING_SLINKY explainer (Calkin's model,
cited there; the sources were not re-read for this tier).
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, SECOND, Quantity, require, sqrt
from mathematics.core.units_dynamics import KILOGRAM
from physics.gravitation.tides import surface_pull
from physics.gravitation.units import PLANETS
from mathematics.core.units_oscillation import STIFFNESS

# The model slinky of the preset HANGING_SLINKY_WITH_WEIGHT: labelled a model, and not a measured
# slinky. Its spring mass m, its end mass M and its stiffness k in SI units; its floor h below.
MODEL_MASS = 0.215  # kg, the spring's mass m (a model; Cross and Wheatland's slinky is 48.7 g)
MODEL_WEIGHT = 0.1  # kg, the end mass M (the block at the bottom)
MODEL_STIFFNESS = 1.0  # N/m, the spring's total stiffness k
MODEL_DROP = 1.0  # m, the floor's distance below the weight at the start
MODEL_CEILING = 3.5  # m, the height of the ceiling the top spring is fixed to


def pull(planet="earth"):
    """The planet's pull at its surface, G M / R^2, from the planet record (A5.3, A9.31 uses it)."""
    if planet not in PLANETS:
        raise ValueError(f"no planet {planet!r} in the record; one of {sorted(PLANETS)}")
    gm, radius = PLANETS[planet]
    return surface_pull(gm, radius)


def collapse_time(m, M, k):
    """t_c = sqrt(m (m + 3 M) / (3 k (m + M))): when the collapse front reaches the end mass M
    of a uniform spring of mass m and total stiffness k, zero natural length (A9.29). For M = 0,
    sqrt(m / (3 k)). Quantities with ranges; the ranges carry through the root."""
    require(m, KILOGRAM, "the spring's mass")
    require(M, KILOGRAM, "the end mass")
    require(k, STIFFNESS, "the spring's stiffness")
    if m.lower <= 0.0:  # A9.29: the spring has mass, so the front has something to collapse
        raise ValueError(f"the spring's mass {m} is not surely positive (A9.29)")
    if M.lower < 0.0:  # A9.30: an end mass is never negative, so every turn is under tension
        raise ValueError(f"the end mass {M} is below zero: a turn would be slack (A9.30)")
    if k.lower <= 0.0:  # A9.1: the stiffness is surely positive, as a spring's is
        raise ValueError(f"the stiffness {k} is not surely positive (A9.1, A9.29)")
    return sqrt(m * (m + M * 3.0) / (k * (m + M) * 3.0))


def instant_landing_time(h, g=None):
    """sqrt(2 h / g): the time a rigid body released at once takes to fall h, the twin of A9.31
    (A5 relaxed: the news at once). g defaults to the Earth's pull from the planet record."""
    require(h, METRE, "a fall")
    if h.lower < 0.0:
        raise ValueError(f"A9.31: a fall is not negative: {h}")  # A9.31: the weight falls a distance at least zero
    g = pull("earth") if g is None else g
    return sqrt(h * 2.0 / g)


def landing_time(t_c, h, g=None):
    """sqrt(t_c^2 + 2 h / g): when the weight, which starts to fall at t_c with the lump's speed
    g t_c, reaches a floor h below its start (A9.31). g defaults to the Earth's pull."""
    require(t_c, SECOND, "the collapse time")
    require(h, METRE, "a fall")
    if h.lower < 0.0:
        raise ValueError(f"A9.31: a fall is not negative: {h}")  # A9.31: the weight falls a distance at least zero
    g = pull("earth") if g is None else g
    return sqrt(t_c * t_c + h * 2.0 / g)


# The chain's run times, read from the scene's own watches on 2026-10-19 (tools/film_scripts/slinky_weight.py,
# preset HANGING_SLINKY_WITH_WEIGHT). Each is the centre of the window the scene proves for the
# watch, its radius half the window's width. Its runs: the weight's first 1 mm, the weight's
# landing on the floor 1 m below. Coils: the number of masses the slinky is built from.
CHAIN_RUNS = {
    20: {"collapse": Quantity(0.33725, SECOND, radius=0.00025),
         "landing": Quantity(0.56325, SECOND, radius=0.00025)},
    40: {"collapse": Quantity(0.34025, SECOND, radius=0.00025),
         "landing": Quantity(0.56475, SECOND, radius=0.00025)},
}
WATCH_DROP = Quantity(0.001, METRE)  # the collapse watch fires when the weight has fallen 1 mm


def chain_collapse_time(m, M, k, n):
    """The discrete chain's collapse time (A9.29): the same centre-of-mass argument for the chain
    the scene builds, n bodies of m/n each at the lower ends of n segments of stiffness n k, the
    last body carrying M as well, hung in balance.

    Segment j (j = 2 .. n, counted from the top) carries the weight below it, g (m (n - j + 1)/n +
    M), and its length is that over n k. The bodies' distances to the last body, weighted by m/n
    and summed, give with p = j - 1 the sums sum p (n - p) = n (n^2 - 1)/6 and sum p = n (n - 1)/2:

        (m g / k) [ (m/6)(1 - 1/n^2) + (M/2)(1 - 1/n) ] = (m + M) g t_n^2 / 2,

        t_n^2 = t_c^2 - (m / (k (m + M))) (M / n + m / (3 n^2)).

    So the chain's error t_n - t_c is -(m M)/(2 k (m + M) t_c) / n at leading order when M > 0,
    and of order 1/n^2 when M = 0: the end mass sits at the last body, the turns' mass half a
    segment lower than the continuum's. The check refuses an n so small that the correction
    reaches t_c^2 (A9.29)."""
    t_c = collapse_time(m, M, k)
    if not (isinstance(n, int) and n >= 1):  # A9.29: a chain has a whole number of bodies, at least one
        raise ValueError(f"A9.29: a chain of {n} bodies")
    correction = m / (k * (m + M)) * (M * (1.0 / n) + m * (1.0 / (3.0 * n * n)))
    if not (t_c * t_c - correction).lower > 0.0:  # A9.29: the chain's correction stays below t_c^2
        raise ValueError(f"A9.29: at {n} bodies the chain's correction {correction} reaches t_c^2")
    return sqrt(t_c * t_c - correction)


def chain_model_error(m, M, k, n, h, g=None):
    """The discrete chain's model error at n bodies, derived (chain_collapse_time): (the collapse
    time's, the landing time's), each the chain's less the continuum's (A9.29, A9.31)."""
    t_c = collapse_time(m, M, k)
    t_n = chain_collapse_time(m, M, k, n)
    return t_n - t_c, landing_time(t_n, h, g) - landing_time(t_c, h, g)


def watch_lag(m, M, k, g=None):
    """The collapse watch's lag, a labelled estimate: the 1 mm it waits for over the lump's speed
    g t_c (A9.31); the chain's weight starts smoothly, so the lag is an order of size and no bound."""
    g = pull("earth") if g is None else g
    return WATCH_DROP / (g * collapse_time(m, M, k))
