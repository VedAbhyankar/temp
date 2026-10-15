"""Tier 1, Pass 1 sprint P4: folio 116v's five balls, sliding off the table at v = √(2 g h), each land
where the sliding law says and not where Galileo's distances are: the coupled effect shown failing
(DATA.md; simulation/datasets/galileo.py; the rolling ball's repair is Tier 8's preset).
"""

from simulation import presets, readings


def _preset():
    return next(p for p in presets.ALL if p.key == "GALILEOS_FOLIO_116V_FLIGHTS")


def test_each_sliding_flight_disagrees_with_galileos_landing():
    preset = _preset()
    scene = presets.load(preset)
    rows = readings.evidence(scene, preset)
    assert len(rows) == 5
    for row in rows:
        assert row["verdict"] == "disagrees", row["theory"]
