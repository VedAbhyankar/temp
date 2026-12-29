"""Tier 14a, the plane grid (A14a.17 to A14a.21): Schrodinger's equation in two axes by the split Crank-Nicolson
step, the world's own hbar, and the hand-over of a packet to Newton below the tree's edge."""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, Quantity, SECOND
from mathematics.core.units_energy import JOULE
from physics.quantum.waves import plane
from simulation.scene import Scene
from simulation.mixins.wave_plane import ACTION

METRE_PAIR = lambda a, b: [Quantity(a, plane_unit()), Quantity(b, plane_unit())]  # noqa: E731


def plane_unit():
    from mathematics.core.quantity import METRE
    return METRE


def momentum_pair(a, b):
    from mathematics.core.units_momentum import NEWTON_SECOND
    return [Quantity(a, NEWTON_SECOND), Quantity(b, NEWTON_SECOND)]


def _scene(hbar, extent=0.06, walls=(), per_wavelength=None, share=None):
    from mathematics.core.quantity import METRE
    from mathematics.core.units_dynamics import KILOGRAM
    scene = Scene()
    scene.set_hbar(Quantity(hbar, ACTION))
    scene.add_wave_plane("Ball", Quantity(0.17, KILOGRAM), METRE_PAIR(0.0, 0.0), METRE_PAIR(0.6, 0.4),
                         Quantity(extent, METRE), Quantity(0.4, SECOND),
                         per_wavelength=per_wavelength,
                         share=None if share is None else Quantity(share, DIMENSIONLESS))
    for low, high, height in walls:
        scene.add_plane_wall("Ball", METRE_PAIR(*low), METRE_PAIR(*high), Quantity(height, JOULE))
    scene.start_plane_packet("Ball", METRE_PAIR(0.2, 0.2), Quantity(0.025, METRE), momentum_pair(0.085, 0.0))
    return scene


def test_a_plane_grid_is_refused_below_six_points_a_wavelength_and_derives_its_spacing():
    with pytest.raises(ValueError, match="A14a.17"):
        _scene(0.0016234, per_wavelength=5)
    wave = _scene(0.0016234).wave_plane("Ball")
    wave.advance_to(Quantity(0.0, SECOND))
    wavelength = 2.0 * math.pi * 0.0016234 / 0.085
    assert wave.grid.h <= min(wavelength / 10.0, 0.025 / 4.0) * 1.01
    with pytest.raises(ValueError, match="A14a.17"):
        plane.PlaneGrid(0.0, 0.0, 0.0, 10, 10)


def test_the_split_step_keeps_the_norm_and_spreads_a_free_packet_as_the_closed_form():
    hbar, m, s0 = 0.0016234, 0.17, 0.03
    grid = plane.PlaneGrid(0.0125, 0.0125, 0.0125, 63, 63)
    psi = plane.packet(grid, (0.4, 0.4), s0, (0.0, 0.0), hbar)
    stepper = plane.Stepper(grid, [0.0] * grid.n, m, hbar, 0.01)
    chi = stepper.advance(stepper.inner(psi), 40)
    out = stepper.outer(chi)
    assert abs(plane.norm(grid, out) - 1.0) < 1e-12
    t = 0.4
    width = math.sqrt(s0 ** 2 + (hbar * t / (2.0 * m * s0)) ** 2)  # the free Gaussian's spread
    assert plane.moments(grid, out, hbar)["sigma_x"] == pytest.approx(width, rel=0.02)


def test_the_run_does_not_depend_on_how_often_it_is_read():
    walls = [((0.35, 0.0), (0.37, 0.15), 0.25), ((0.35, 0.21), (0.37, 0.4), 0.25)]
    often, once = _scene(0.0016234, walls=walls), _scene(0.0016234, walls=walls)
    for k in range(1, 9):
        often.plane_reading("Ball")
        often.wave_plane("Ball").advance_to(Quantity(0.05 * k, SECOND))
    once.wave_plane("Ball").advance_to(Quantity(0.4, SECOND))
    a, b = often.wave_plane("Ball").reading(0.37), once.wave_plane("Ball").reading(0.37)
    assert a.past == pytest.approx(b.past, rel=1e-9)
    assert abs(a.drift) < 0.02 and abs(a.norm - 1.0) < 1e-11


def test_the_barrier_closed_form_is_refused_above_the_barrier_and_falls_with_thickness():
    with pytest.raises(ValueError, match="A14a.19"):
        plane.barrier_transmission(0.05, 0.0425, 0.01, 0.17, 0.0016234)
    thin = plane.barrier_transmission(0.02125, 0.0425, 0.01, 0.17, 0.0016234)
    thick = plane.barrier_transmission(0.02125, 0.0425, 0.02, 0.17, 0.0016234)
    assert 0.0 < thick < thin < 1.0


def test_hbar_is_bent_before_a_run_and_refused_once_a_plane_has_started():
    scene = _scene(0.0016234)
    assert scene.hbar_value == 0.0016234
    with pytest.raises(ValueError, match="A14a.20"):
        scene.set_hbar(Quantity(-1.0, ACTION))
    scene.plane_reading("Ball")
    with pytest.raises(ValueError, match="A14a.20"):
        scene.set_hbar(Quantity(0.001, ACTION))


def test_below_a_named_share_the_packet_is_handed_to_newton_by_its_means_and_bounces():
    with pytest.raises(ArithmeticError, match="A14a.17"):  # no share named: the grid, refused past its size
        _scene(1.0e-7, walls=[((0.3, 0.0), (0.32, 0.4), 1.0)]).plane_reading("Ball")
    scene = _scene(1.0e-7, walls=[((0.3, 0.0), (0.32, 0.4), 1.0)], share=0.01)
    wave = scene.wave_plane("Ball")
    first = wave.reading()
    assert first.theory == "newtonian" and first.handover["parameter"] < 0.01
    assert first.place == [0.2, 0.2] and first.momentum == [0.085, 0.0]
    wave.advance_to(Quantity(0.4, SECOND))
    after = wave.reading()
    assert after.momentum[0] == pytest.approx(-0.085)  # turned back by the wall, taller than E
    assert after.place[0] < 0.3
    with pytest.raises(ValueError, match="A14a.21"):
        wave.add_wall([0.0, 0.0], [0.1, 0.1], 1.0)
