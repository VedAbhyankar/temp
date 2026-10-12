"""Tier 18a's expanding universe: the scale factor a(t), the Hubble law for every galaxy at every step, the turnover
to acceleration at the redshift q = 0 predicts, the light's travel time, and the preset's run from z = 3 to today."""

import pytest

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity
from engine.tier18a_cosmology import expansion as e
from engine.tier18a_cosmology.friedmann import age, deceleration_parameter
from engine.tier18a_cosmology.units import JULIAN_YEAR_S, MEGAPARSEC_M
from simulation.presets import find_preset
from simulation.presets import tier18a_expansion as x
from simulation.scene import Scene

ARGS = (x.H0, x.OMEGA_M, x.OMEGA_L, x.OMEGA_R)
KM_S_PER_MPC_PER_GYR = MEGAPARSEC_M / 1000.0 / (JULIAN_YEAR_S * 1.0e9)  # 1 Mpc/Gyr in km/s, about 977.8
SECONDS_PER_GYR = JULIAN_YEAR_S * 1.0e9


def test_the_scale_factor_is_one_at_the_engines_age_to_1e9():
    assert abs(e.cosmic_time(1.0, *ARGS) - age(*ARGS)) < 1e-9
    assert abs(e.scale_factor(age(*ARGS), *ARGS) - 1.0) < 1e-9


def test_the_scale_factor_inverts_the_cosmic_time():
    for a in (0.1, 0.25, 0.5, 0.9):
        assert abs(e.scale_factor(e.cosmic_time(a, *ARGS), *ARGS) / a - 1.0) < 1e-12


def test_the_onset_of_acceleration_for_planck_is_z_0_63_and_matches_the_closed_form():
    z = e.acceleration_onset_redshift(x.OMEGA_M, 1.0 - x.OMEGA_M)  # matter and Lambda only, flat
    assert 0.630 < z < 0.632
    assert abs(z - ((2 * (1.0 - x.OMEGA_M) / x.OMEGA_M) ** (1.0 / 3.0) - 1.0)) < 1e-12


def test_einstein_de_sitter_never_accelerates_so_there_is_no_onset():
    with pytest.raises(ValueError):
        e.acceleration_onset_redshift(1.0, 0.0)


def test_the_deceleration_is_the_engines_q_today_and_changes_sign_at_the_onset():
    assert abs(e.deceleration(1.0, *ARGS) - deceleration_parameter(x.OMEGA_M, x.OMEGA_L, x.OMEGA_R)) < 1e-12
    z = e.acceleration_onset_redshift(x.OMEGA_M, x.OMEGA_L, x.OMEGA_R)
    assert abs(e.deceleration(1.0 / (1.0 + z), *ARGS)) < 1e-12


def test_light_from_one_mpc_takes_chi_over_c_to_leading_order():
    light, _ = e.light_travel_time(1.0, 0.0, *ARGS)
    assert abs(light / (MEGAPARSEC_M / 299792458.0 / SECONDS_PER_GYR) - 1.0) < 1e-3


def test_a_universe_that_is_not_flat_is_refused_at_the_scene():
    scene = Scene()
    with pytest.raises(ValueError, match="A18.1"):
        scene.add_universe("Open", 67.0, 0.3, 0.5)


def _run_to(scene, fraction):
    scene.run(limit=Quantity(fraction * x.duration_gyr() * SECONDS_PER_GYR, SECOND))


def test_the_run_goes_from_z_3_to_today_with_the_scale_factor_at_one():
    scene = Scene()
    find_preset("EXPANDING_UNIVERSE").build(scene)
    assert abs(scene.universe_reading()["z"] - 3.0) < 1e-9
    assert scene.run()
    end = scene.universe_reading()
    assert abs(end["a"] - 1.0) < 1e-9 and abs(end["z"]) < 1e-9
    assert abs(end["time"] - age(*ARGS)) < 1e-9


def test_the_hubble_law_holds_for_every_galaxy_at_every_step():
    scene = Scene()
    find_preset("EXPANDING_UNIVERSE").build(scene)
    for k in range(1, 41):
        _run_to(scene, k / 40.0)
        reading = scene.universe_reading()
        for name, g in scene.galaxy_readings().items():
            assert abs(g["speed"] - reading["H"] * g["proper"]) <= 1e-12 * abs(g["speed"]), name
            if g["proper"] > 0.0:  # the derivative of the proper distance, by a central difference in cosmic time
                h = 1e-6  # Gyr
                t = reading["time"]
                galaxy = scene._expanding["galaxies"][name]
                d_plus = e.scale_factor(t + h, *ARGS) * galaxy["chi"]
                d_minus = e.scale_factor(t - h, *ARGS) * galaxy["chi"]
                v_fd = (d_plus - d_minus) / (2.0 * h) * KM_S_PER_MPC_PER_GYR
                assert abs(v_fd / g["speed"] - 1.0) < 1e-7, name


def test_the_proper_distances_grow_at_every_step_and_the_turnover_is_an_event():
    scene = Scene()
    find_preset("EXPANDING_UNIVERSE").build(scene)
    last = {}
    for k in range(1, 41):
        _run_to(scene, k / 40.0)
        for name, g in scene.galaxy_readings().items():
            if name in last:
                assert g["proper"] >= last[name]
            last[name] = g["proper"]
    when, _ = scene.events()["Deceleration turns to acceleration"]
    assert abs(when.value / SECONDS_PER_GYR - x.turnover_time_gyr()) < 1e-9


def test_each_galaxy_body_sits_at_a_of_t_times_its_comoving_position_and_moves_at_a_dot_x_c():
    scene = Scene()
    find_preset("EXPANDING_UNIVERSE").build(scene)
    name = "Galaxy 3,2"
    assert name in scene.prescribed_paths()  # the galaxy is a body on its path
    comoving = scene._expanding["galaxies"][name]["comoving"]
    h = 1e-6  # Gyr, for the central difference of the position
    for k in (1, 7, 20, 40):
        _run_to(scene, k / 40.0)
        t = scene._cosmic_time(scene._expanding)
        a = e.scale_factor(t, *ARGS)
        state = scene.path_state(name)
        for component, c in zip(state.r.components, comoving):
            assert abs(component.value / (a * c * MEGAPARSEC_M) - 1.0) < 1e-12
        # the path's velocity against a central difference of its position over h
        def x_at(dt):
            moment = Quantity((t + dt - scene._expanding["t_start"]) * SECONDS_PER_GYR, SECOND)
            return scene.path_state(name, t=moment).r.components[0].value

        v_fd = (x_at(h) - x_at(-h)) / (2.0 * h * SECONDS_PER_GYR)
        assert abs(v_fd / state.v.components[0].value - 1.0) < 1e-6


@pytest.mark.parametrize("key", ["EXPANDING_EINSTEIN_DE_SITTER", "EXPANDING_LAMBDA_HALF", "EXPANDING_LAMBDA_NINETY"])
def test_each_variation_runs_from_z_3_to_today(key):
    scene = Scene()
    find_preset(key).build(scene)
    assert scene.run()
    end = scene.universe_reading()
    assert abs(end["a"] - 1.0) < 1e-9 and abs(end["z"]) < 1e-9


def test_einstein_de_sitter_has_no_turn_is_always_decelerating_and_is_younger():
    scene = Scene()
    find_preset("EXPANDING_EINSTEIN_DE_SITTER").build(scene)
    assert "Deceleration turns to acceleration" not in scene.events()
    assert scene.universe_reading()["q"] > 0.0
    assert scene.run()
    end = scene.universe_reading()
    assert abs(end["q"] - 0.5) < 1e-9 and end["age"] < 10.0
