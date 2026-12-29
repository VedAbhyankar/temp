"""Tier 6, re-opening 7: a rod of N equal lumps, its moment of inertia against mL^2/12.

The lumps sit at the midpoints of N equal cells of the rod, so the sum of m_i x_i^2 is
(mL^2/12)(1 - 1/N^2) exactly, and the gap to the continuum's mL^2/12 is mL^2/(12 N^2) (A6.22).
"""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, agrees, decimal
from mathematics.core.units_dynamics import KILOGRAM
from physics.rotation import shapes
from physics.rotation.body import RigidBody
from mathematics.core.units_rotation import KILOGRAM_METRE_SQUARED
from mathematics.geometry.vector import Vector2

LENGTH = decimal("1", METRE)
MASS = decimal("1", KILOGRAM)
COUNTS = (2, 4, 8, 16, 32, 64)


@pytest.mark.parametrize("count", COUNTS)
def test_a_rod_of_n_lumps_has_the_continuum_moment_less_m_l_squared_over_12_n_squared(count):
    rod = shapes.LumpedRod(LENGTH, count)
    continuum = MASS * LENGTH * LENGTH * (1.0 / 12.0)  # m L^2 / 12, the thin rod (Tier 6)
    gap = MASS * LENGTH * LENGTH * (1.0 / (12.0 * count * count))  # m L^2 / (12 N^2), A6.22
    inertia = rod.inertia(MASS)
    # the run's float sums agree with the closed form to a few parts in 1e12 (binary64 rounding)
    assert inertia.value == pytest.approx((continuum - gap).value, rel=1e-12)
    assert (continuum - inertia).value == pytest.approx(gap.value, rel=1e-9)
    assert rod.model_error(MASS).value == pytest.approx(gap.value, rel=1e-12)  # A6.22


def test_the_lumps_sit_at_the_midpoints_of_equal_cells_with_equal_masses():
    rod = shapes.LumpedRod(LENGTH, 4)
    lumps = rod.lumps(MASS)
    assert len(lumps) == 4
    for mass, place in lumps:
        assert agrees(mass, decimal("0.25", KILOGRAM))
        assert place.axes == 2
    xs = [place[0].value for _, place in lumps]
    assert xs == pytest.approx([-0.375, -0.125, 0.125, 0.375], abs=1e-12)


def test_one_lump_has_no_moment_about_its_centre_and_a_count_below_one_is_refused():
    assert agrees(shapes.LumpedRod(LENGTH, 1).inertia(MASS), decimal("0", KILOGRAM_METRE_SQUARED))
    for bad in (0, -3, 2.5, True):
        with pytest.raises(ValueError):
            shapes.LumpedRod(LENGTH, bad)


def test_a_body_of_lumps_turns_as_a_rigid_body_with_the_lumped_moment():
    rod = shapes.LumpedRod(LENGTH, 8)
    at_rest = Vector2(0.0 * METRE, 0.0 * METRE)
    still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    body = RigidBody(at_rest, still, MASS, rod)
    assert agrees(body.inertia, rod.inertia(MASS))
    assert shapes.LumpedRod in shapes.SHAPES


def test_the_rod_from_lumps_preset_reads_each_gap_as_m_l_squared_over_12_n_squared():
    from simulation import presets
    from simulation.observables import readings

    scene = presets.load(presets.find_preset("ROD_FROM_LUMPS"))
    scene.run()
    rods = [obj for obj in scene.objects() if obj.name.startswith("Rod of")]
    assert len(rods) == 6
    for obj in rods:
        count = int(obj.name.split()[2])
        turning = readings.turning(scene, obj.id)
        continuum = 1.0 / 12.0  # m L^2 / 12 with m = L = 1
        gap = continuum - turning["inertia"]["value"]
        assert gap == pytest.approx(1.0 / (12.0 * count * count), rel=1e-9), obj.name
        assert turning["omega"]["value"] == pytest.approx(0.5 / (continuum - gap) * 1.0, rel=1e-12)
