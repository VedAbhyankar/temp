"""The film reading of a heat engine (simulation/observables/film_readings.py): the molecules' energies sum
to the gas's, the books close within their bound, the history keeps its last record, and the
reading changes nothing in the scene."""

import math

from physics.thermodynamics.units import BOLTZMANN
from simulation.observables import film_readings, gas_readings
from simulation import presets


def _stirling_to(limit):
    scene = presets.load(presets.find_preset("STIRLING_ENGINE"))
    while scene.time.value < limit and not scene.stopped:
        scene.step()
    return scene


def test_the_molecules_energies_sum_to_the_gas_energy():
    scene = _stirling_to(2e-6)
    frame = film_readings.heat_engine_frame(scene, "Stirling engine")
    system = scene.system("Stirling engine")
    kT = BOLTZMANN.value * system.cold.value
    total = math.fsum(e * kT for e in frame["molecules"]["energy_over_kT_cold"])
    assert math.isclose(total, system.gas.energy(), rel_tol=1e-12)
    assert len(frame["molecules"]["places_m"]) == system.count == 1000


def test_the_books_close_within_their_bound_and_the_turns_are_the_records():
    scene = _stirling_to(2e-6)
    frame = film_readings.heat_engine_frame(scene, "Stirling engine")
    law = frame["first_law"]
    assert abs(law["energy change"] - law["heat less work"]) <= law["bound"]
    assert frame["turns"] == len(frame["finished"]) >= 1
    done_hot = math.fsum(t["hot"] for t in frame["finished"]) + frame["turn_now"]["hot"]
    assert math.isclose(frame["heat_hot_J"], done_hot, rel_tol=1e-12, abs_tol=1e-30)


def test_each_leg_names_its_bath_and_the_history_keeps_its_last_record():
    scene = _stirling_to(2e-6)
    frame = film_readings.heat_engine_frame(scene, "Stirling engine", most=50)
    history = frame["history"]
    assert len(history["time"]) <= 51
    assert history["time"][-1] == scene.system("Stirling engine").origin + (
        scene.system("Stirling engine").gas.time)  # the last record is the gas's time now
    assert frame["leg"]["bath"] in {"hot", "cold", None}
    assert set(history["bath_K"]) <= {600.0, 300.0, None}
    assert set(history["bath"]) <= {"hot", "cold", None}
    assert all((b is None) == (n is None) for b, n in zip(history["bath_K"], history["bath"]))
    assert set(history["leg_kind"]) <= {"isothermal", "isochoric"}


def test_the_reading_changes_nothing_in_the_scene():
    scene = _stirling_to(1e-6)
    first = film_readings.heat_engine_frame(scene, "Stirling engine")
    again = film_readings.heat_engine_frame(scene, "Stirling engine")
    assert first["molecules"] == again["molecules"]
    assert first["history"] == again["history"]
    assert first["time_s"] == again["time_s"]


def _reversed_gas_to(limit):
    scene = presets.load(presets.find_preset("REVERSED_GAS"))
    while scene.time.value < limit and not scene.stopped:
        scene.step()
    return scene


def test_six_gases_of_a_hundred_discs_and_at_time_zero_every_range_is_below_a_diameter():
    # A12.3, A12.5: at the start every place is proven, its range far below one diameter
    scene = _reversed_gas_to(0.0)
    frame = film_readings.reversed_gas_frame(scene)
    assert len(frame) == 6
    for gas in frame:
        assert gas["count"] == len(gas["places_m"]) == len(gas["range_diameters"]) == 100
        assert gas["proven"] == 100
        assert all(r < 1.0 for r in gas["range_diameters"])
        assert gas["turn_s"] is not None and gas["low"] and gas["size"]


def test_a_disc_whose_proof_is_gone_reads_inf_and_the_count_is_the_discs_under_a_diameter():
    # A12.5: a lost place has no range; the count is the discs whose range is under a diameter
    scene = _reversed_gas_to(1.2e-10)
    frame = film_readings.reversed_gas_frame(scene)
    for gas in frame:
        under = sum(1 for r in gas["range_diameters"] if r < 1.0)
        assert gas["proven"] == under
        assert all(r >= 0.0 for r in gas["range_diameters"])
    assert any(math.isinf(r) for gas in frame for r in gas["range_diameters"])


def test_at_time_zero_every_disc_is_at_its_start_and_no_copy_has_returned():
    # A12.3: the start is the place the disc is at now; no return before 2T
    frame = film_readings.reversed_gas_frame(_reversed_gas_to(0.0))
    for gas in frame:
        assert len(gas["start_places_m"]) == len(gas["miss_diameters"]) == 100
        assert all(math.isclose(m, 0.0, abs_tol=1e-9) for m in gas["miss_diameters"])
        assert gas["return"] is None


def test_the_return_is_none_before_2T_and_is_the_reversals_figures_after_it():
    # A12.3, A12.5: once the clock has passed 2T, the return reads the gas's own reversals
    scene = _reversed_gas_to(1.5e-11)  # the copy turned at 10 ps is due back at 20 ps
    assert film_readings.reversed_gas_frame(scene)[0]["return"] is None
    scene = _reversed_gas_to(2.1e-11)
    gas = film_readings.reversed_gas_frame(scene)[0]
    turn = gas_readings.reversals(scene, gas["name"])[0]
    back = turn["return"]
    assert gas["return"] is not None
    assert gas["return"]["held"] == back["held"]
    assert math.isclose(gas["return"]["rms_diameters"], back["rms"], rel_tol=0, abs_tol=0)
    assert math.isclose(gas["return"]["largest_diameters"], back["largest"], rel_tol=0, abs_tol=0)
    assert gas["return"]["meetings_per_disc_at_turn"] == turn["collisions"]
    assert math.isclose(gas["return"]["return_s"], 2.0e-11, rel_tol=1e-9)


def _slinky_to(limit):
    scene = presets.load(presets.find_preset("FALLING_SLINKY"))
    while scene.time.value < limit and not scene.stopped:
        scene.step()
    return scene


def test_at_the_release_the_bottom_is_still_and_the_rigid_body_is_at_its_height():
    # A9.13: the bottom hangs in balance until the news of the release reaches it
    frame = film_readings.slinky_frame(_slinky_to(0.0))
    assert frame["bottom_watch"] is None
    assert frame["top_m"] > frame["bottom_m"]
    assert frame["rigid_m"] == frame["bottom_m"]  # the rigid body starts at the bottom's height
    assert len(frame["coils"]) == 20


def test_the_bottom_moves_when_the_news_arrives_and_the_watch_reads_it():
    # A9.13, A9.22: the bottom is still until the watch's window; the window holds the
    # continuum's collapse time 0.2887 s (sqrt(M / 3k)), the explainer's value
    scene = _slinky_to(0.35)
    frame = film_readings.slinky_frame(scene)
    lo, hi = frame["bottom_watch"]["window_s"]
    assert lo < 0.2887 < hi
    assert lo <= frame["bottom_watch"]["noticed_s"] <= hi
    start = frame["history"]["bottom_m"][0]
    still = [y for t, y in zip(frame["history"]["time"], frame["history"]["bottom_m"]) if t < lo]
    # before the window the bottom has moved less than the watch's own 1 mm (the front's first
    # trace is a fraction of a micrometre, 1.5e-7 m at 0.287 s)
    assert still and all(abs(y - start) < 1e-3 for y in still)
    assert frame["history"]["top_m"][-1] < frame["history"]["top_m"][0]  # the top has raced down


def test_the_rigid_body_falls_freely_from_the_start():
    # A3.2: a body in the pull falls ½ g t²; here g is 9.8 m/s² and the tolerance 1% of the fall
    frame = film_readings.slinky_frame(_slinky_to(0.35))
    fall = frame["history"]["bottom_m"][0] - frame["rigid_m"]
    assert math.isclose(fall, 0.5 * 9.8 * 0.35 ** 2, rel_tol=0.01)


def test_the_front_and_the_springs_tensions_follow_the_collapse():
    # A9.13: at the release the bottom spring carries one coil's weight and the top the
    # weight of the other nineteen; by 150 ms the springs above the front are slack
    start = film_readings.slinky_frame(_slinky_to(0.0))
    assert start["front"] is None
    assert math.isclose(start["start_length_m"], start["starts_m"][0] - start["starts_m"][-1])
    assert math.isclose(start["links"][0]["tension_over_coil_weight"], 19.0, rel_tol=1e-6)
    assert math.isclose(start["links"][-1]["tension_over_coil_weight"], 1.0, rel_tol=1e-6)
    later = film_readings.slinky_frame(_slinky_to(0.15))
    assert later["front"] is not None and 0 <= later["front"]["index"] < 19
    assert later["links"][0]["tension_over_coil_weight"] == 0.0  # slack above the front
