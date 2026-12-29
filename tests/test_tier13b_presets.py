"""Tier 13b's presets: each is built by the Scene's public calls, runs to its stop with every
event validated, and has an explainer with its sections; the numbers the explainers quote."""

import ast
import inspect

import pytest

from mathematics.core.quantity import SECOND, decimal
from physics.gravitation.units import EARTH_GM
from mathematics.geometry.spacetime import C
from simulation import presets
from simulation.observables import readings
from simulation.spacetime import relativity as relativistic
from simulation.datasets.relativity import RELATIVITY
from simulation.presets.tier13b import TIER13B_PRESETS

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### Look",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


def run(key):
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene


@pytest.mark.parametrize("preset", TIER13B_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_is_built_by_public_calls_and_explained_in_its_sections(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            assert not (node.value.id == "scene" and node.attr.startswith("_")), preset.key
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key


@pytest.mark.parametrize("preset", TIER13B_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_runs_to_its_stop_with_every_event_validated(preset):
    scene = run(preset.key)
    assert scene.stopped
    assert all(o.validated for o in scene.occurrences()), preset.key
    readings.evidence(scene, preset)


def test_the_muons_clock_reaches_its_mean_life_at_64_point_44_microseconds():
    scene = run("MUONS_AT_GAMMA_29")
    (watch,) = scene.watches()
    assert abs(scene.calculator_moments(watch)[0][0].value - 64.4374e-6) < 1e-10
    rows = readings.evidence(scene, presets.find_preset("MUONS_AT_GAMMA_29"))
    assert [r["verdict"] for r in rows] == ["agrees", "agrees", "disagrees"]


def test_galileos_ether_is_excluded_by_michelson_and_morley_and_lorentz_allowed():
    preset = presets.find_preset("GALILEOS_UNIVERSE")
    rows = readings.evidence(run("GALILEOS_UNIVERSE"), preset)
    assert abs(rows[0]["prediction"]["value"] - 0.4) < 1e-6
    assert [r["verdict"] for r in rows] == ["excluded", "allowed"]


def test_the_stuck_pair_weighs_two_and_a_half_kilograms_and_keeps_its_energy():
    scene = run("HEAVIER_WHEN_STUCK")
    assert abs(readings.relativity(scene)["system"]["rest_mass"].value - 2.5) < 1e-12
    assert readings.system(scene)["energy_kept"]


def test_a_gps_clock_falls_seven_microseconds_a_day_behind_and_its_height_is_named_as_left_out():
    """A13.29: the scene's clocks run at the rate their speed sets; the height's part, G M
    (1/a1 - 1/a0)/c^2 = 5.28378e-10 for the GPS orbit, is declared beside Ashby's 5.29957e-10."""
    scene = run("GPS_CLOCK")
    lag = readings.relativity(scene)["bodies"][0]["lag"]
    assert lag.lower <= 7.2131e-6 <= lag.upper
    a0 = RELATIVITY["GPS orbit's semi-major axis"].value
    a1 = RELATIVITY["Earth's equatorial radius in WGS-84"].value
    height = relativistic.gravity_left_out(EARTH_GM, a0, a1)
    assert abs(height.value - 5.28378e-10) < 1e-15
    with pytest.raises(ValueError, match="A13.29"):
        relativistic.gravity_left_out(EARTH_GM, 0.0 * a0, a1)
    rows = readings.evidence(scene, presets.find_preset("GPS_CLOCK"))
    assert [r["verdict"] for r in rows] == ["undecided"] * 3
    assert rows[0]["prediction"]["value"] < 0.0 < rows[1]["prediction"]["value"]


def test_a_year_at_one_g_ends_at_point_seven_two_c():
    scene = run("ONE_G_FOR_A_YEAR")
    ship = scene.objects()[0]
    assert abs((ship.particle.v[0] / C).value - 0.718733) < 1e-6


def test_bertozzis_times_and_heat_agree_with_einstein_and_disagree_with_newton():
    rows = readings.evidence(run("ELECTRONS_AT_THE_ULTIMATE_SPEED"),
                             presets.find_preset("ELECTRONS_AT_THE_ULTIMATE_SPEED"))  # fmt: skip
    timed, heat = rows[:10], rows[10:]
    assert [r["verdict"] for r in timed] == ["agrees", "disagrees"] * 5
    assert [r["verdict"] for r in heat] == ["agrees", "disagrees"] * 2
    assert abs(timed[2]["separation"] - 2.5395) < 1e-3  # the 1.0 MeV run, the farthest


def test_bertozzis_calorimeter_reads_one_point_six_and_four_point_eight_mev():
    from simulation.datasets import relativity as r

    charge = float(r.BERTOZZI_COUNTS) * float(r.BERTOZZI_COULOMBS_PER_COUNT)
    joules = float(r.BERTOZZI_JOULES_PER_DIVISION)
    volts = [float(d) * joules / charge for d in r.BERTOZZI_DEFLECTIONS]
    assert [round(v / 1e6, 1) for v in volts] == [1.6, 4.8]  # as printed, p. 555


def test_michelson_and_morleys_rigid_arm_moves_point_four_fringe_and_the_contracted_none():
    scene = run("MICHELSON_AND_MORLEY")
    rows = readings.evidence(scene, presets.find_preset("MICHELSON_AND_MORLEY"))
    assert [r["verdict"] for r in rows] == ["excluded", "allowed"] * 2
    assert abs(rows[0]["prediction"]["value"] - 0.4) < 1e-6
    rigid = scene.light_clock("Arm along, rigid").proper_length
    assert abs(rigid.value - 11.000000055) < 1e-9  # γ × 11 m, longer by 55 nm at rest


def test_the_mount_washington_share_agrees_with_einstein_and_frisch_and_smith_and_not_newton():
    rows = readings.evidence(run("MOUNT_WASHINGTON_MUONS"),
                             presets.find_preset("MOUNT_WASHINGTON_MUONS"))  # fmt: skip
    assert [r["verdict"] for r in rows] == ["agrees", "agrees", "disagrees", "agrees", "disagrees"]
    assert abs(rows[0]["prediction"]["value"] - 0.751954) < 1e-6
    assert abs(rows[2]["prediction"]["value"] - 0.0545121) < 1e-6
    assert rows[0]["measured"]["value"] == 0.722


def test_the_sun_moves_and_the_news_of_the_move_sets_the_earths_sideways_speed_at_1500_seconds():
    """SUNS_MOVE_REACHES_THE_EARTH's explainer: 9.400e-4 m/s sideways; SUNS_MOVE_FELT_AT_ONCE's:
    1.432e-3 m/s; their difference is 499 s of the sideways pull, 4.945e-4 m/s."""
    sideways = {}
    for key in ("SUNS_MOVE_REACHES_THE_EARTH", "SUNS_MOVE_FELT_AT_ONCE"):
        scene = run(key)
        earth = scene.objects()[1]
        sideways[key] = earth.particle.v[1].value
    reaches = sideways["SUNS_MOVE_REACHES_THE_EARTH"]
    felt = sideways["SUNS_MOVE_FELT_AT_ONCE"]
    assert abs(reaches - 9.39962e-4) < 1e-5
    assert abs(felt - 1.432e-3) < 1e-5
    assert abs((felt - reaches) - 499 * 9.910e-7) < 1e-5  # the lean of 1.6711e-4 rad at 5.93e-3


def test_the_steel_rods_far_end_stirs_at_once_and_the_rigid_rod_moves_at_once():
    """PUSHED_STEEL_ROD's explainer: the far end at 9.1e-9 m/s at 0.1 s, 0.466 m/s at 0.2 s, and
    the sandbox's flag, A7.21, failing at every reading (its crossing ratio past 0.001)."""
    scene = presets.load(presets.find_preset("PUSHED_STEEL_ROD"))
    far_end = scene.objects()[19]
    rigid = scene.objects()[20]
    scene.stop_at_time(decimal("0.1", SECOND))
    scene.run()
    assert 5e-9 < far_end.particle.v[0].value < 1.5e-8  # the trace runs ahead of the pulse
    assert rigid.particle.x[0].value > 500.004  # 0.05 m/s from t = 0, at once
    scene.stop_at_time(decimal("0.2", SECOND))
    scene.run()
    assert abs(far_end.particle.v[0].value - 0.466) < 0.01
