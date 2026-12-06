"""The catalogue's systems written with the action's rows (decision A8.7): parity with the catalogue's run, and a
coordinate of any unit with its rate in that unit per second (E449)."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import catalog_parity  # noqa: E402
from simulation.language import pipeline  # noqa: E402


@pytest.mark.parametrize("key", ["THROWN_BALL", "SPRING_PENDULUM"])
def test_a_catalogue_program_runs_as_the_catalogue_s_system(key):
    row = catalog_parity.compare(key)
    assert row[5] in ("equal", "agree"), row


def test_every_program_of_the_folder_names_a_catalogue_kind():
    keys = {path.stem for path in catalog_parity.FOLDER.glob("*.scene")}
    assert keys == set(catalog_parity.KINDS)


def test_a_coordinate_whose_rate_is_not_in_its_unit_per_second_is_e449():
    text = ("scene \"r\"\ntier 10\naxes 2\nstep 0.001 s\ntheory newtonian\n"
            "coordinate r\n  start 1 m\n  rate 0 rad/s\n"
            "particle Bob\n  mass 1 kg\n  place_by (r, 0 m)\nstop at 0.01 s\n")
    checked = pipeline.check(text, file="r.scene")
    assert "E449" in {error.code for error in checked.errors}
