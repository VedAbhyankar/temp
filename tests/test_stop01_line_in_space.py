"""Stop 1: a line's bodies are the same motion along x of a plane or of space (A1.14, A0.47 re-opened).

Every Tier 0 preset on a line, carried to two and to three axes and back, gives the readings of
the line along x to the last bit, ranges included; a part off x refuses the way back.
"""

import pytest

from simulation import presets
from mathematics.core.quantity import METRE, METRE_PER_SECOND
from mathematics.geometry.vector import Vector2

LINE_KEYS = ("CHASE", "SPEED_PROPORTIONAL_TO_DISTANCE", "ROCKET", "ACHILLES_AND_THE_TORTOISE")


def _run(key, path):
    scene = presets.load({p.key: p for p in presets.ALL}[key])
    for axes in path:
        scene.set_axes(axes)
    scene.run()
    return scene


@pytest.mark.parametrize("key", LINE_KEYS)
@pytest.mark.parametrize("path", [(2,), (3,), (3, 2, 1)])
def test_a_line_preset_carried_into_a_plane_or_space_reads_the_same_along_x(key, path):
    line = _run(key, ())
    carried = _run(key, path)
    assert carried.time.value == line.time.value
    for oid in line._objects:
        for role in ("x", "v"):
            assert list(carried._traces[oid].column(role, 0)) == list(line._traces[oid].column(role, 0))
            assert list(carried._traces[oid].radii(role, 0)) == list(line._traces[oid].radii(role, 0))


def test_a_plane_body_off_the_x_axis_cannot_become_a_line():
    scene = presets.load({p.key: p for p in presets.ALL}["CHASE"])
    scene.set_axes(2)
    body = next(iter(scene._objects.values()))
    scene.set_position(body.id, Vector2(0.0 * METRE, 1.0 * METRE))
    scene.reset()
    with pytest.raises(ValueError, match="off the x axis"):
        scene.set_axes(1)
