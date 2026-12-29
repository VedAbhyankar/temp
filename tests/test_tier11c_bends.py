"""Tier 11c's alternate universes: Maxwell's equations bent through scene.bend (A11.33, A0.43)."""

import pytest

from simulation.observables import readings
from simulation.presets import find_preset
from simulation.scene import Scene


def _scene():
    scene = Scene()
    find_preset("WITHOUT_DISPLACEMENT_CURRENT").build(scene)
    return scene


def test_without_the_displacement_current_the_watcher_feels_the_start_at_once():
    scene = _scene()
    assert scene.rule("A11.33") == "no displacement current"
    force = scene.moving_fields.forces(1e-9)["watcher"]
    assert round(force[1].value * 1e12, 3) == -134.675  # pN, 1 ns after the start
    with pytest.raises(ValueError, match="A11.33 bent"):
        scene.set_field_formulation("retarded")
    assert "A11.33" in scene.law_bends()["energy"]


def test_in_our_universe_the_watcher_waits_for_light():
    scene = _scene()
    scene.unbend("A11.33")
    scene.set_field_formulation("retarded")
    fields = scene.moving_fields
    for t in (1e-9, 3.3e-9):
        assert fields.forces(t)["watcher"][1].value == 0.0
    assert fields.forces(3.4e-9)["watcher"][1].upper < 0.0  # the news has arrived
    assert readings.moving_fields(scene)["what_ifs"] == []


def test_the_old_calls_bend_the_same_assumption():
    scene = Scene()
    scene.set_faraday(False)
    assert scene.rule("A11.33") == "no faraday"
    scene.set_displacement_current(False)
    assert scene.rule("A11.33") == "neither"
    scene.set_faraday(True)
    scene.set_displacement_current(True)
    assert scene.bends() == {}
