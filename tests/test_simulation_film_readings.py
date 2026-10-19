"""The film reading of a heat engine (simulation/film_readings.py): the molecules' energies sum
to the gas's, the books close within their bound, the history keeps its last record, and the
reading changes nothing in the scene."""

import math

from engine.tier12_thermodynamics.units import BOLTZMANN
from simulation import film_readings, gas_readings, presets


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


def _ice_to(limit):
    scene = presets.load(presets.find_preset("ICE_SPHERES_AND_SATURNS_RINGS"))
    while scene.time.value < limit and not scene.stopped:
        scene.step()
    return scene


def test_at_the_start_the_sphere_is_at_rest_with_no_thickness_and_no_impact():
    # A7.23: one sphere on the floor before its first fall; the cloud's thickness is zero
    frame = film_readings.rings_frame(_ice_to(0.0))
    assert frame["count"] == 1
    body = frame["bodies"][0]
    assert body["speed_m_s"] == 0.0 and body["radius_m"] == 0.0275
    assert frame["thickness_m"] == 0.0 and frame["impacts"] == [] and frame["lost_J"] == 0.0


def test_the_energy_lost_is_the_contacts_own_books_and_the_first_impact_takes_some():
    # A7.18: a contact with e < 1 loses kinetic energy, booked in the contact record
    scene = _ice_to(0.00124)
    frame = film_readings.rings_frame(scene)
    records = scene.contacts()
    assert len(frame["impacts"]) == len(records) >= 1
    for impact, record in zip(frame["impacts"], records):
        assert impact["lost_J"] == record.before["energy"].value - record.after["energy"].value
        assert impact["lost_J"] >= -1e-18
    assert math.isclose(frame["lost_J"], math.fsum(i["lost_J"] for i in frame["impacts"]),
                        rel_tol=1e-12, abs_tol=1e-30)
    first = frame["impacts"][0]
    assert 0.0005 < first["time_s"] < 0.00052 and first["lost_J"] > 0.0  # the first fall, 0.51 ms
    assert all(t == 0.0 for t in frame["history"]["thickness_m"])  # one sphere: no mid-plane spread
