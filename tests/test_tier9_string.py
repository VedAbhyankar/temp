"""Tier 9's string, a field with a state of its own.

At the Courant number r = 1 the leapfrog step is d'Alembert's solution on the nodes: a pluck
let go at rest is, n steps later, the mean of its images n nodes either side. A pluck on the
grid of 2^-40 m makes no rounding, so over 10^5 steps every node agrees with d'Alembert's
solution exactly, at fixed, free and periodic ends, and the rounding radius stays zero. At
r = 0.9 the products round, and the radius grows from what each step's rounding was. A
Courant number above 1 is refused, and so are ends that do not exist. Plucked at a fifth,
the 5th, 10th and 15th harmonics are silent.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation.string import String

# The string's step measures its own rounding with math.fma, which Python 3.13 added; an earlier
# interpreter (PyPy 3.11 among them) has none, and these tests cannot run there.
needs_fma = pytest.mark.skipif(
    not hasattr(math, "fma"), reason="math.fma needs Python 3.13 (the string's rounding account)"
)

LENGTH, SPEED = decimal("1", METRE), decimal("1", METRE_PER_SECOND)


def plucked(ends, cells=20, courant=1.0):
    string = String(cells, LENGTH, SPEED, ends, courant)
    string.pluck(decimal("0.3", METRE), decimal("0.15", METRE), decimal("0.01", METRE))
    return string


@needs_fma
@pytest.mark.parametrize(
    "ends", [("fixed", "fixed"), ("free", "free"), ("fixed", "free"), ("periodic", "periodic")]
)
def test_at_r_1_the_string_is_dalemberts_solution_on_the_nodes_exactly(ends):
    string = plucked(ends)
    for _ in range(2000):
        string.step()
        assert string.u == string.calculator()
    assert string.radius == 0.0


@needs_fma
def test_over_a_hundred_thousand_steps_the_rounding_radius_stays_zero():
    string = plucked(("fixed", "fixed"), cells=10)
    for _ in range(100000):
        string.step()
    assert string.u == string.calculator() and string.radius == 0.0
    assert string.steps == 100000


@needs_fma
def test_below_r_1_the_radius_grows_from_each_steps_rounding_and_the_energy_is_kept():
    string = plucked(("fixed", "fixed"), courant=0.9)
    string.step()
    density = decimal("0.005", KILOGRAM / METRE)
    first = string.energy(density)
    for _ in range(500):
        string.step()
    assert 0.0 < string.radius < 1e-9 and string.calculator() is None
    assert abs(string.energy(density) - first) < 1e-12 * first


def test_a_courant_number_above_1_or_an_end_that_does_not_exist_is_refused():
    with pytest.raises(ValueError, match="A9.9"):
        String(20, LENGTH, SPEED, courant=1.01)
    with pytest.raises(ValueError, match="A9.10"):
        String(20, LENGTH, SPEED, ("fixed", "sticky"))
    with pytest.raises(ValueError, match="A9.10"):
        String(20, LENGTH, SPEED, ("periodic", "fixed"))


def test_plucked_at_a_fifth_the_5th_10th_and_15th_harmonics_are_silent():
    string = String(65, decimal("0.65", METRE), decimal("143", METRE_PER_SECOND))
    string.pluck(decimal("0.13", METRE), decimal("0.13", METRE), decimal("0.003", METRE))
    modes = string.modes(15)
    assert abs(modes[0] - 0.68257e-3) < 1e-8
    for n in (5, 10, 15):
        assert abs(modes[n - 1]) < 1e-15
    assert string.small_slopes() and abs(string.largest_slope() - 0.0230769) < 1e-6
    assert string.dt.dimension == SECOND
