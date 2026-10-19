"""The falling slinky with a weight at its end, in closed form (A9.28 to A9.30).

A uniform spring of mass m, total stiffness k and zero natural length hangs from a ceiling,
stretched in balance under its own weight and the weight M of a block at its end. Its top is
let go at t = 0. Below the collapse front nothing has moved: each turn still hangs in balance.

Derivation. Let xi in [0, 1] be the share of the spring's mass above a point, counted from the
top, so the mass below the point is m (1 - xi) + M and the tension there is

    T(xi) = g (m (1 - xi) + M),

the weight it carries. A turn of mass fraction d xi at tension T is stretched by dx = T d xi / k,
and zero natural length makes that its whole length. The total external force on the system is
its weight, so the system's momentum is (m + M) g t: the impulse the weight has given it, with
nothing below the front yet moving. The coordinator's balance equates the stretch the front has
collapsed, weighted by each turn's share, with that impulse:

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

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity, require, sqrt
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.tides import surface_pull
from engine.tier5_gravitation.units import PLANETS
from engine.tier9_oscillation.units import STIFFNESS

# The model slinky of the preset HANGING_SLINKY_WITH_WEIGHT: labelled a model, and not a measured
# slinky. Its spring mass m, its end mass M and its stiffness k in SI units; its floor h below.
MODEL_MASS = 0.215  # kg, the spring's mass m (a model; Cross and Wheatland's slinky is 48.7 g)
MODEL_WEIGHT = 0.1  # kg, the end mass M (the block at the bottom)
MODEL_STIFFNESS = 1.0  # N/m, the spring's total stiffness k
MODEL_DROP = 1.0  # m, the floor's distance below the weight at the start
MODEL_CEILING = 3.5  # m, the height of the ceiling the top spring is fixed to


def pull(planet="earth"):
    """The planet's pull at its surface, G M / R^2, from the planet record (A5.3, A9.30 uses it)."""
    if planet not in PLANETS:
        raise ValueError(f"no planet {planet!r} in the record; one of {sorted(PLANETS)}")
    gm, radius = PLANETS[planet]
    return surface_pull(gm, radius)


def collapse_time(m, M, k):
    """t_c = sqrt(m (m + 3 M) / (3 k (m + M))): when the collapse front reaches the end mass M
    of a uniform spring of mass m and total stiffness k, zero natural length (A9.28). For M = 0,
    sqrt(m / (3 k)). Quantities with ranges; the ranges carry through the root."""
    require(m, KILOGRAM, "the spring's mass")
    require(M, KILOGRAM, "the end mass")
    require(k, STIFFNESS, "the spring's stiffness")
    if m.lower <= 0.0:  # A9.28: the spring has mass, so the front has something to collapse
        raise ValueError(f"the spring's mass {m} is not surely positive (A9.28)")
    if M.lower < 0.0:  # A9.29: an end mass is never negative, so every turn is under tension
        raise ValueError(f"the end mass {M} is below zero: a turn would be slack (A9.29)")
    if k.lower <= 0.0:  # A9.1: the stiffness is surely positive, as a spring's is
        raise ValueError(f"the stiffness {k} is not surely positive (A9.1, A9.28)")
    return sqrt(m * (m + M * 3.0) / (k * (m + M) * 3.0))


def instant_landing_time(h, g=None):
    """sqrt(2 h / g): the time a rigid body released at once takes to fall h, the twin of A9.30
    (A5 relaxed: the news at once). g defaults to the Earth's pull from the planet record."""
    require(h, METRE, "a fall")
    if h.lower < 0.0:
        raise ValueError(f"a fall is not negative: {h}")
    g = pull("earth") if g is None else g
    return sqrt(h * 2.0 / g)


def landing_time(t_c, h, g=None):
    """sqrt(t_c^2 + 2 h / g): when the weight, which starts to fall at t_c with the lump's speed
    g t_c, reaches a floor h below its start (A9.30). g defaults to the Earth's pull."""
    require(t_c, SECOND, "the collapse time")
    require(h, METRE, "a fall")
    if h.lower < 0.0:
        raise ValueError(f"a fall is not negative: {h}")
    g = pull("earth") if g is None else g
    return sqrt(t_c * t_c + h * 2.0 / g)


# The chain's run times, read from the scene's own watches on 2026-10-19 (films/slinky_weight.py,
# preset HANGING_SLINKY_WITH_WEIGHT). Each is the centre of the window the scene proves for the
# watch, its radius half the window's width. Its runs: the weight's first 1 mm, the weight's
# landing on the floor 1 m below. Coils: the number of masses the slinky is built from.
CHAIN_RUNS = {
    20: {"collapse": Quantity(0.33725, SECOND, radius=0.00025),
         "landing": Quantity(0.56325, SECOND, radius=0.00025)},
    40: {"collapse": Quantity(0.34025, SECOND, radius=0.00025),
         "landing": Quantity(0.56475, SECOND, radius=0.00025)},
}


def chain_model_error(t_n, t_2n):
    """The discrete chain's model error at n masses, t_n - T, estimated from its times at n and
    2n masses on the law t(N) = T + C / N (A9.28): C = 2 n (t_n - t_2n), so the error at n is
    2 (t_n - t_2n), and the continuum's limit T = 2 t_2n - t_n. Returns (error, limit). This is
    an estimate: the O(1/N) form is assumed, and two runs cannot test it (A9.28)."""
    return (t_n - t_2n) * 2.0, t_2n * 2.0 - t_n


