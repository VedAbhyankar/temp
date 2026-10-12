"""Tier 9: a chain of masses, its normal modes, its long-wave limit, and a slinky.

The modes are closed forms in Tier 1's sines (A9.16), so a chain stepped in a scene must
keep to their sum within its ranges; a wave's group speed falls short of the continuum's by
at most (q a)^2 / 8; and a slinky let go at its top keeps its bottom still while the news
of the release travels down it (A9.13).
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, agrees
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation import chain, closed_form
from engine.tier9_oscillation.units import STIFFNESS
from simulation.scene import Scene

from range_checks import assert_zero_within

MASS, STIFF = decimal("1", KILOGRAM), decimal("100", STIFFNESS)


def test_a_fixed_chains_lowest_mode_is_twice_root_k_over_m_times_sin_pi_over_2_n_plus_2():
    modes = chain.normal_modes(3, MASS, STIFF, "fixed")
    exact = 20.0 * math.sin(math.pi / 8.0)
    assert abs(modes[0][0].value - exact) <= modes[0][0].radius + 1e-15
    first, second = modes[0][1], modes[1][1]
    across = sum(a.value * b.value for a, b in zip(first, second))
    assert abs(across) < 1e-14  # A9.16: the shapes are orthogonal


def test_the_modes_sum_gives_back_the_state_they_were_projected_from():
    displaced = [Quantity(0.0, METRE), decimal("0.05", METRE), Quantity(0.0, METRE)]
    still = [Quantity(0.0, METRE_PER_SECOND)] * 3
    for ends in chain.ENDS:
        modes = chain.normal_modes(3, MASS, STIFF, ends)
        u, _ = chain.chain_state(modes, displaced, still, Quantity(0.0, SECOND))
        for found, given in zip(u, displaced):
            assert abs(found.value - given.value) <= found.radius + 1e-15


def test_a_chain_in_a_scene_keeps_to_the_sum_of_its_modes_at_every_end():
    for ends in chain.ENDS:
        scene = Scene()
        scene.set_axes(2)
        scene.set_step_size(decimal("0.001", SECOND))
        scene.set_integrator("velocity verlet")
        start, end = Vector2(0.0 * METRE, 0.0 * METRE), Vector2(decimal("3", METRE), 0.0 * METRE)
        ids = scene.add_chain("Chain", 4, start, end, MASS, STIFF, ends=ends)
        scene.set_position(ids[1], Vector2(decimal("1.05", METRE), 0.0 * METRE))
        scene.stop_at_time(decimal("0.2", SECOND))
        scene.run()
        modes = chain.normal_modes(4, MASS, STIFF, ends)
        zero = Quantity(0.0, METRE)
        u, _ = chain.chain_state(
            modes,
            [zero, decimal("0.05", METRE), zero, zero],
            [Quantity(0.0, METRE_PER_SECOND)] * 4,
            decimal("0.2", SECOND),
        )
        for j, object_id in enumerate(ids):
            moved = scene.get_object(object_id).particle.x[0] - decimal(str(j), METRE)
            assert agrees(Vector2(moved, zero), Vector2(u[j], zero)), (ends, j)


def test_a_waves_group_speed_falls_short_of_the_continuums_by_at_most_qa_squared_over_8():
    spacing, m, k = decimal("0.1", METRE), decimal("0.1", KILOGRAM), decimal("250", STIFFNESS)
    continuum = chain.long_wave_speed(spacing, m, k)
    assert abs(continuum.value - 5.0) <= continuum.radius + 1e-15
    for q in (1.0, 5.0, 15.0):
        wavenumber = Quantity(q, METRE**-1)
        speed = chain.group_speed(wavenumber, spacing, m, k)
        shortfall = (continuum - speed) / continuum
        assert 0.0 <= shortfall.value <= chain.long_wave_error(wavenumber, spacing).value


def test_a_slinky_let_go_keeps_its_bottom_still_until_the_news_arrives():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.002", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    mass, stiffness = decimal("0.25", KILOGRAM), decimal("1", STIFFNESS)
    ids = scene.add_slinky("Slinky", mass, stiffness, 5, Vector2(0.0 * METRE, decimal("2", METRE)))
    bottom = scene.get_object(ids[-1])
    hung = bottom.particle.x
    scene.remove_spring("Slinky top")
    collapse = closed_form.slinky_collapse_time(mass, stiffness)  # 0.2887 s
    scene.stop_at_time(collapse * 0.5)
    scene.run()
    # still while the top falls: the bottom's bound is set against the 5 cm the top must fall (below)
    assert_zero_within((bottom.particle.x - hung)[1].value, 1e-4, 0.05, 0.01)
    top = scene.get_object(ids[0]).particle.x - scene.get_object(ids[0]).start[0]
    assert top[1].value < -0.05
    scene.stop_at_time(collapse * 1.5)
    scene.run()
    assert (bottom.particle.x - hung)[1].value < -0.01  # the front has come, and it falls
    assert scene.spring_meetings()
