"""The measured data behind Tiers 2 to 7's presets: each figure as its source prints it.

Each test reads a figure back from its dataset and checks it against the source's own words,
quoted in the Source's `where`, so a figure that drifts from its source fails here; and checks
that a preset sets each theory's prediction beside it with the verdict the lesson reports.
"""

import math

from simulation import presets, readings
from simulation.datasets import find


def _rows(key, run=False):
    preset = presets.find_preset(key)
    scene = presets.load(preset)
    if run:
        scene.run()
    return [(row["theory"], row["label"], row["verdict"]) for row in readings.evidence(scene, preset)]


def test_every_new_figure_names_its_source_and_where_in_it_the_figure_stands():
    for key in ("FALLING", "COLLISIONS"):
        for measurement in find(key).measurements.values():
            source = measurement.source
            assert source.citation and source.where and source.url, measurement.label


def test_newtons_pendulums_and_microscope_as_printed():
    falling = find("FALLING")
    newton = falling["Newton's pendulums, eta"]
    assert newton.value.value == 0.001 and "thousandth part of the whole" in newton.source.where
    eta = falling["MICROSCOPE, eta(Ti, Pt)"]
    assert "[-1.5 +- 2.3 (stat) +- 1.5 (syst)] x 10^-15" in eta.source.where
    assert eta.value.value == -1.5e-15
    assert abs(eta.sigma.value - math.hypot(2.3e-15, 1.5e-15)) < 1e-30
    platinum, titanium = falling["MICROSCOPE's platinum mass"], falling["MICROSCOPE's titanium mass"]
    assert "0.401706 kg" in platinum.source.where and platinum.value.value == 0.401706
    assert "0.300939 kg" in titanium.source.where and titanium.value.value == 0.300939


def test_newtons_scholium_as_printed():
    collisions = find("COLLISIONS")
    limit = collisions["Newton's pendulums, the changes of motion unequal by"]
    assert "8, 12, or 16 feet" in limit.source.where and "an error of 3 inches" in limit.source.where
    assert limit.value.value == 3 / 96
    assert "about 5 to 9" in limit.source.where and "about 15 to 16" in limit.source.where
    assert abs(collisions["Wool, restitution"].value.value - 5 / 9) < 1e-15
    assert collisions["Glass, restitution"].value.value == 0.9375
    assert collisions["Wool, restitution"].sigma is None


def test_aristotle_disagrees_with_microscope_and_newtons_pendulums_cannot_tell_them_apart():
    rows = _rows("MASSES_FALL_TOGETHER")
    verdicts = {(theory.split(",")[0], label.split(",")[0]): v for theory, label, v in rows}
    assert verdicts[("Newton", "MICROSCOPE")] == "agrees"
    assert verdicts[("Aristotle", "MICROSCOPE")] == "disagrees"
    assert {v for (t, m), v in verdicts.items() if m == "Newton's pendulums"} == {"allowed"}


def test_pushes_without_the_third_law_are_excluded_by_newtons_pendulums_run_or_not():
    for run in (False, True):
        assert _rows("SKATERS_PUSH_APART", run)[0][2] == "allowed"
        assert _rows("SKATERS_WITHOUT_THE_THIRD_LAW", run)[0][2] == "excluded"
        assert _rows("PAIR_PUSHES_ITSELF", run)[0][2] == "excluded"
