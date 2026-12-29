"""The header's `scale y K`: a plane view that draws y K times taller than x.

GALILEOS_CANNON_ON_THE_TOWER drops 50 m beside ranges of 5.7 km, and one scale on both axes draws the four paths along
the ground. The annotation is a picture's only: the numbers stay in metres and the scene is not touched.
"""

import pytest

from simulation import presets
from viz.overlays.projection import PlaneProjection, fitted_plane


def test_a_stretched_projection_draws_y_taller_and_reads_it_back():
    plain = PlaneProjection(0.0, 0.0, 2.0, 400, 300)
    taller = PlaneProjection(0.0, 0.0, 2.0, 400, 300, 50.0)
    assert plain.to_screen(10.0, 3.0)[0] == taller.to_screen(10.0, 3.0)[0]  # x is drawn as it was
    assert plain.to_screen(0.0, 3.0)[1] == 150.0 - 6.0 and taller.to_screen(0.0, 3.0)[1] == 150.0 - 300.0
    for point in ((12.5, -0.4), (-3.0, 0.7)):  # the screen's point reads back as the same place
        assert taller.to_world(*taller.to_screen(*point)) == pytest.approx(point)
    assert taller.offset(1.0, 1.0) == (1.0, -50.0) and taller.unturned(1.0, -50.0) == (1.0, 1.0)
    assert taller.zoomed(2.0, 100, 100).stretch == taller.panned(5, 5).stretch == 50.0


def test_a_fit_holds_both_axes_with_y_drawn_taller():
    bounds = [(0.0, 6000.0), (0.0, 50.0)]
    plain = fitted_plane(bounds, 800, 600, 40)
    taller = fitted_plane(bounds, 800, 600, 40, 50.0)
    (x_low, x_high), (y_low, y_high) = taller.visible()
    assert x_low <= 0.0 and x_high >= 6000.0 and y_low <= 0.0 and y_high >= 50.0
    assert taller.to_screen(0.0, 50.0)[1] < plain.to_screen(0.0, 50.0)[1] - 100.0  # the fall is read at last


def test_the_tower_program_says_scale_y_50_and_its_preset_carries_it():
    assert presets.find_preset("GALILEOS_CANNON_ON_THE_TOWER").y_scale == 50.0
    assert presets.find_preset("COMPLEMENTARY_ANGLES").y_scale == 1.0
