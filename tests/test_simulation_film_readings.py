"""The film reading of a heat engine (simulation/film_readings.py): the molecules' energies sum
to the gas's, the books close within their bound, the history keeps its last record, and the
reading changes nothing in the scene."""

import math

from engine.tier12_thermodynamics.units import BOLTZMANN
from simulation import film_readings, presets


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
