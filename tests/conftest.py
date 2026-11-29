"""Each test's outcome, kept on its item as item.rep_setup, rep_call and rep_teardown, so a
fixture can see after its test whether the test failed (tests/test_lessons.py closes and
rebuilds its shared window then)."""

import gc
import os
import sys
import zlib

import pytest

# The tests of these files that are parametrized over every preset (every linked preset's
# preview, every preset's run in the sandbox) are too many to run on each change: of each test
# function named here, the default suite (`tools/test.sh --parallel 8 -m "not slow"`) keeps the tests whose node id's CRC-32
# is a multiple of N, one in N, and the rest are marked slow and run by night
# (`tools/night_suite.py -m slow`). The rule is a function of the node id alone, so the sample
# does not change from run to run or with the order of collection, and a preset added later
# is in the sample or in the night by its own id without moving the others.
NIGHTLY_SAMPLE = {
    "test_language.py": {
        "test_round_trip_reads_what_the_preset_reads": 3,
    },
    "test_lessons.py": {
        "test_every_linked_preset_previews_without_error": 12,
        "test_every_preset_a_lesson_links_to_builds_and_a_click_on_its_link_loads_that_very_scene": 12,
    },
    "test_spinning_views.py": {
        "test_every_tier6_body_in_space_preset_opens_in_the_solid_view": 3,
    },
    "test_tier13b_presets.py": {
        "test_each_preset_runs_to_its_stop_with_every_event_validated": 3,
    },
    "test_tier1_presets.py": {
        "test_every_preset_runs_to_its_stop_and_every_event_is_validated_where_expected": 3,
    },
    "test_tier2_presets.py": {
        "test_every_try_does_what_its_explainer_says": 3,
        "test_every_preset_runs_to_its_stop_and_every_event_is_validated_where_expected": 3,
    },
    "test_tier3_presets.py": {
        "test_every_preset_runs_to_its_stop_and_every_event_is_validated_where_expected": 3,
    },
    "test_tier9_linear.py": {
        "test_the_proven_bound_holds_the_closed_form_for_ten_seconds_under_each_integrator": 3,
    },
    "test_viz_dynamics.py": {
        "*": 3,
    },
    "test_viz_error.py": {
        "*": 3,
    },
    "test_viz_frame_stack.py": {
        "*": 3,
    },
    "test_viz_handling.py": {
        "*": 3,
    },
    "test_viz_plane.py": {
        "*": 4,
    },
    "test_viz_sandbox.py": {
        "test_every_preset_loads_runs_to_its_stop_and_shows_its_events_validated": 20,
    },
    "test_viz_switch.py": {
        "*": 3,
    },
    "test_viz_universe.py": {
        "*": 3,
    },
}

# The tests that run by night whole: each took a minute or more in the default suite on 2026-11-29
# (the Tier 14a sweeps and their closed-form comparisons, the book's fresh build, the long
# presets' energy and orbit checks), all of a function's tests when it is parametrized.
NIGHTLY_TESTS = {
    "test_tier9_presets.py": [
        "test_on_the_moon_the_slinkys_bottom_waits_t0_over_root_48_as_on_the_earth",
    ],
    "test_tier4_presets.py": [
        "test_the_earth_recoils_with_the_momentum_the_ball_gains",
        "test_try_in_a_pull_fixed_in_space_the_falling_ball_keeps_no_momentum",
    ],
    "test_tier7_presets.py": [
        "test_try_the_bounce_at_half_the_step_creeps_half_as_far",
        "test_dominoes_on_ice_skate_upright_and_the_last_leaves_at_1_m_per_s",
        "test_try_the_stack_at_half_the_step_sinks_half_as_far_and_refuses_later",
    ],
    "test_simulation_environment.py": [
        "test_in_taxicab_space_each_formulation_keeps_what_it_promises_and_the_laws_say_so",
    ],
    "test_book.py": [
        "test_the_book_on_disk_is_what_a_fresh_build_makes",
    ],
    "test_evidence_data.py": [
        "test_collisions_keep_momentum_within_newtons_bound_and_his_ratios_decide_nothing",
    ],
    "test_four_axes_projection.py": [
        "test_the_sandbox_opens_the_four_axis_preset_as_a_projection",
        "test_the_views_draw_a_projection_with_every_vector_on",
    ],
    "test_simulation_collisions.py": [
        "test_an_isolated_scenes_total_momentum_never_changes",
    ],
    "test_simulation_rotation.py": [
        "test_foucaults_plane_on_a_turntable_turns_at_minus_the_spin_and_its_explainer_builds_the_scene",
        "test_the_turntable_stack_reads_each_place_turned_back_by_the_turntables_angle",
    ],
    "test_simulation_surface.py": [
        "test_each_ball_is_in_one_field_and_newtons_ball_lands_inside_the_uniform_balls_range",
        "test_a_field_from_the_pull_at_the_ground_alone_leaves_newtons_ball_above_its_range",
    ],
    "test_tier11b_magnet_into_a_ring.py": [
        "test_a_magnet_pushed_into_a_copper_ring_drives_a_current",
    ],
    "test_tier11b_presets.py": [
        "test_one_magnet_of_levin_s_measured_393_mt_leaves_the_pipe_at_19_04_s_beside_his_22_9_s_undecided",
    ],
    "test_tier13a_cavity.py": [
        "test_the_cavity_minimum_extrapolated_from_three_grids_agrees_with_ghia",
    ],
    "test_tier13b_presets.py": [
        "test_the_sun_moves_and_the_news_of_the_move_sets_the_earths_sideways_speed_at_1500_seconds",
    ],
    "test_tier14a_family.py": [
        "test_the_packet_run_agrees_with_the_closed_form_within_its_declared_error",
        "test_the_box_levels_scale_as_one_over_the_width_squared",
    ],
    "test_tier14a_presets.py": [
        "test_the_free_packet_spreads_as_sigma_zero_root_one_plus_t_squared_within_the_declared_error",
        "test_the_box_levels_agree_with_n_squared_pi_squared_hbar_squared_over_2_m_L_squared",
        "test_the_grid_error_falls_as_the_square_of_the_spacing",
    ],
    "test_tier14a_solve.py": [
        "test_the_norm_of_a_packet_after_a_thousand_steps_has_a_range_holding_the_exact_norm",
    ],
    "test_tier14a_tunnelling.py": [
        "test_a_packet_tunnels_through_a_barrier_at_the_packet_averaged_transmission",
    ],
    "test_tier14e_solar_presets.py": [
        "test_each_explainer_has_its_sections_in_order_and_its_code_runs",
    ],
    "test_tier15a_gps_orbit.py": [
        "test_the_satellite_stays_on_gps_s_orbit_over_a_day",
    ],
    "test_tier15a_presets.py": [
        "test_each_preset_runs_to_its_stop_with_every_event_validated",
        "test_gps_speed_alone_is_7_21_microseconds_a_day_and_the_net_is_38_54",
    ],
    "test_tier1_families.py": [
        "test_every_key_in_the_families_table_is_a_preset_that_loads_and_runs",
    ],
    "test_tier3_presets.py": [
        "test_try_dropped_from_45m_the_ball_lands_with_883_81J",
        "test_the_dropped_ball_keeps_392_81J_lands_with_it_and_euler_drifts_by_half_m_g2_t_dt",
        "test_try_a_fourth_ball_thrown_straight_up_lands_last_at_28_534m_per_s",
        "test_try_the_low_kick_turned_90_degrees_lands_along_z_at_20m_per_s",
    ],
    "test_tier5_capture.py": [
        "test_a_flyby_keeps_its_energy_and_its_conic_and_leaves",
    ],
    "test_tier5_fields.py": [
        "test_a_taxicab_orbit_keeps_what_its_formulation_promises_and_breaks_the_rest",
    ],
    "test_tier5_gravitation.py": [
        "test_explicit_euler_spirals_out_and_symplectic_euler_and_verlet_do_not",
        "test_explicit_eulers_declared_error_grows_until_it_cannot_say_where_the_body_is",
        "test_three_bodies_on_the_figure_eight_keep_their_momentum_and_energy_within_range",
    ],
    "test_tier5_predictions.py": [
        "test_the_float_run_lies_inside_the_worlds_range_on_the_mercury_window",
    ],
    "test_tier7_stacking.py": [
        "test_three_stacked_boxes_rest_for_a_second_within_a_hundredth_of_a_millimetre",
    ],
    "test_tier8_pulley.py": [
        "test_atwood_with_massive_wheel_falls_at_the_closed_form_and_holds_its_string",
        "test_amontons_threshold_does_not_depend_on_the_contact_area",
    ],
    "test_tier9_linear.py": [
        "test_the_bound_holds_a_damped_and_a_resonantly_driven_swing",
    ],
    "test_universes_batch2.py": [
        "test_a_growing_g_shrinks_an_orbit_as_1_over_g_keeping_angular_momentum_not_energy",
    ],
}


def in_the_sample(nodeid, one_in):
    """Whether this test is one of the one in `one_in` the default suite keeps."""
    return zlib.crc32(nodeid.encode("utf-8")) % one_in == 0


def pytest_collection_modifyitems(config, items):
    """Mark the tests outside the sample of each function named above slow; then, when PREVIEW_SHARD is
    "i/n", keep of the slow tests only every n-th from the i-th (in collection order), so that n
    processes run a file's slow tests once between them (tools/night_suite.py, lessons_shards.sh)."""
    for item in items:
        name = getattr(item, "originalname", None)
        sampled = NIGHTLY_SAMPLE.get(item.path.name, {})
        one_in = sampled.get(name) or sampled.get("*")
        if one_in and not in_the_sample(item.nodeid, one_in):
            item.add_marker(pytest.mark.slow)
        if name in NIGHTLY_TESTS.get(item.path.name, ()):
            item.add_marker(pytest.mark.slow)
    shard = os.environ.get("PREVIEW_SHARD")
    if shard:
        i, n = map(int, shard.split("/"))
        slow = [item for item in items if item.get_closest_marker("slow")]
        dropped = {id(item) for index, item in enumerate(slow) if index % n != i}
        config.hook.pytest_deselected(items=[item for item in items if id(item) in dropped])
        items[:] = [item for item in items if id(item) not in dropped]


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    setattr(item, "rep_" + report.when, report)
    return report


@pytest.fixture(autouse=True)
def _sandbox_windows_made_by_a_test_are_released_after_it():
    """The memory of the sandbox windows a test made is given back when the test ends.

    A `SandboxWindow` closed and dropped was not freed: its panels and signal connections form
    reference cycles, and Qt keeps the widget tree until the event loop deletes it, so each
    window of tests/test_viz_sandbox.py (567 of them) added 30 to 70 MB and the file grew to
    8.3 GB over 120 tests. Closing, `deleteLater`, the deferred-delete event and one
    `gc.collect()` leave the process flat: the resident memory after each of the first 40 tests of
    the file stayed between 223 and 290 MB, where without them it rose from 210 MB to 744 MB over
    19 tests. Only closing and collecting together free it: `deleteLater` alone left 2,600 Python
    objects a window, and `gc.collect()` alone left 6,500 (a loop of 14 windows: 57,431 objects at
    the end of every pass with both, 64,000 rising by 6,500 a window with neither).
    A window that existed before the test (a module's shared one) is left alone.
    """
    qt = sys.modules.get("PySide6.QtWidgets")
    before = set()
    if qt is not None and qt.QApplication.instance() is not None:
        before = {id(w) for w in qt.QApplication.topLevelWidgets()}
    yield
    qt = sys.modules.get("PySide6.QtWidgets")
    app = qt.QApplication.instance() if qt is not None else None
    app_module = sys.modules.get("viz.app")
    if app is None or app_module is None:
        return
    made = [
        w
        for w in qt.QApplication.topLevelWidgets()
        if isinstance(w, app_module.SandboxWindow) and id(w) not in before
    ]
    if not made:
        return
    from PySide6 import QtCore

    for window in made:
        window.pause()
        window.close()
        window.deleteLater()
    made.clear()
    app.sendPostedEvents(None, QtCore.QEvent.Type.DeferredDelete)
    app.processEvents()
    gc.collect()
