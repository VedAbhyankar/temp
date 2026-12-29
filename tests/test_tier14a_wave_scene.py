"""Tier 14a's wave function in the Scene (slice 14a.3 of docs/project/plans/archive/phase_a_rest.md).

The trigger, in 14a's vocabulary: 14a's runs are functions, so the sandbox has no wave function to step, draw or
measure, and no world of 14a can be made. Here a Gaussian electron packet is placed on a grid in the Scene, stepped by
Crank-Nicolson on the scene's clock, and read: its norm (A14a.1), its mean place and its mean momentum through the
FFT (M3, A14a.14).
"""

import math

import pytest

from mathematics.core.quantity import METRE, SECOND, decimal
from mathematics.core.units_energy import JOULE
from mathematics.core.units_momentum import NEWTON_SECOND
from physics.quantum.waves.constants import ELECTRON_MASS, HBAR
from simulation.scene import Scene

SPACING = decimal("0.25e-9", METRE)  # dx, m
POINTS = 64  # a power of two, for the momentum view (A14a.12)
ORIGIN = decimal("-7.875e-9", METRE)  # x_0 = -7.875 nm: the box runs from -8 nm to 8 nm, the walls one spacing beyond
WIDTH = decimal("1e-9", METRE)  # sigma_0 = 1 nm
DT = decimal("1e-17", SECOND)  # 10 as: the step, so 20 steps reach 0.2 fs
MOMENTUM = decimal(f"{2.0 * HBAR.value / 1e-9:.6e}", NEWTON_SECOND)  # 2 hbar / sigma_0: the packet's mean momentum


def test_a_packet_in_the_scene_is_stepped_on_the_clock_and_keeps_its_norm():
    scene = Scene()
    scene.add_wave_function("electron", mass=ELECTRON_MASS, origin=ORIGIN, spacing=SPACING, points=POINTS,
                            step=DT)  # A14a.2: Crank-Nicolson steps of 10 as, on the scene's clock
    scene.start_packet("electron", centre=decimal("0", METRE), width=WIDTH, momentum=MOMENTUM)  # A14a.1
    scene.set_step_size(DT)
    for _ in range(20):
        scene.step()
    reading = scene.wave_reading("electron")
    assert reading.steps == 20
    assert math.isclose(reading.time, 20 * DT.value, rel_tol=1e-9)  # the wave runs on the scene's clock
    assert reading.norm_squared.lower - 1e-9 <= 1.0 <= reading.norm_squared.upper + 1e-9  # A14a.1: norm one


def test_the_packet_reads_its_mean_momentum_through_the_fft_and_its_mean_place_at_the_centre():
    scene = Scene()
    scene.add_wave_function("electron", mass=ELECTRON_MASS, origin=ORIGIN, spacing=SPACING, points=POINTS,
                            step=DT)
    scene.start_packet("electron", centre=decimal("0", METRE), width=WIDTH, momentum=MOMENTUM)
    reading = scene.wave_reading("electron")  # the start: no step taken
    assert abs(reading.mean_momentum - MOMENTUM.value) <= 0.02 * MOMENTUM.value  # A14a.14: the FFT's peak
    assert abs(reading.mean_place) <= 1e-3 * 1e-9  # A14a.1: a packet centred at zero
    assert abs(reading.spread_place - WIDTH.value) <= 1e-3 * WIDTH.value  # sigma_x of a Gaussian is sigma_0
    assert len(reading.density) == POINTS and len(reading.phase) == POINTS  # the views a sandbox draws
    assert math.isclose(sum(reading.density) * SPACING.value, 1.0, rel_tol=1e-6)  # the density's sum is the norm


def test_a_scene_takes_only_the_whole_steps_due_on_its_clock():
    scene = Scene()
    scene.add_wave_function("electron", mass=ELECTRON_MASS, origin=ORIGIN, spacing=SPACING, points=POINTS, step=DT)
    scene.start_packet("electron", centre=decimal("0", METRE), width=WIDTH, momentum=MOMENTUM)
    scene.set_step_size(decimal(f"{2.5 * DT.value:.6e}", SECOND))  # the scene's step is 2.5 wave steps
    scene.step()  # 2.5 wave steps due: two whole steps are taken, the half step waits (A14a.13)
    reading = scene.wave_reading("electron")
    assert reading.steps == 2
    assert math.isclose(reading.time, 2 * DT.value, rel_tol=1e-9)


def test_a_named_potential_is_refused_unless_its_parameters_are_its_own_and_in_order():
    scene = Scene()
    with pytest.raises(ValueError):  # A14a.15: a shape that is not one of the five
        scene.add_wave_function("a", mass=ELECTRON_MASS, origin=ORIGIN, spacing=SPACING, points=POINTS, step=DT,
                                shape="cone")
    with pytest.raises(ValueError):  # A14a.15: the barrier takes low, high and height, and no others
        scene.add_wave_function("b", mass=ELECTRON_MASS, origin=ORIGIN, spacing=SPACING, points=POINTS, step=DT,
                                shape="barrier", low=decimal("0", METRE), high=decimal("1e-9", METRE))
    with pytest.raises(ValueError):  # A14a.15: a barrier whose low edge lies above its high edge
        scene.add_wave_function("c", mass=ELECTRON_MASS, origin=ORIGIN, spacing=SPACING, points=POINTS, step=DT,
                                shape="barrier", low=decimal("1e-9", METRE), high=decimal("0", METRE),
                                height=decimal("1e-19", JOULE))
    assert scene.systems() == []  # no refused wave function was held


def test_the_momentum_view_needs_a_grid_whose_points_are_a_power_of_two():
    scene = Scene()
    with pytest.raises(ValueError):  # A14a.12: the radix-2 transform
        scene.add_wave_function("d", mass=ELECTRON_MASS, origin=ORIGIN, spacing=SPACING, points=60, step=DT)
