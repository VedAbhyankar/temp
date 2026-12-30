"""`world.py phase`: the directed phase diagram of a program, one (q, p) panel a degree of freedom, with the flow of
the equations, the fixed points and the separatrices; a drive gives the path alone and says why."""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from scene_tools import phase  # noqa: E402

from simulation.epistemic import phase_diagram  # noqa: E402
from simulation.language import pipeline  # noqa: E402
from simulation.language.analysis import run as R  # noqa: E402

BALL_DROP = ROOT / "worlds" / "tier0" / "BALL_DROP.scene"
ROD = ROOT / "worlds" / "general" / "ROD_PENDULUM.scene"
DRIVEN = ROOT / "worlds" / "general" / "DRIVEN_PENDULUM.scene"


def _run(path):
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
    return R.run(checked.form)


def test_the_rod_pendulum_has_its_saddles_its_centre_and_its_separatrix():
    run = _run(ROD)
    (panel,) = phase_diagram.panels(run.scene, run.names)
    assert (panel["q_unit"], panel["p_unit"]) == ("rad", "kg m^2/s")
    kinds = sorted((round(q, 6), kind) for q, _, kind in panel["fixed"])
    assert kinds == [(round(-math.pi, 6), "saddle"), (0.0, "centre"), (round(math.pi, 6), "saddle")]
    assert panel["separatrix"] and len(panel["field"]) > 100 and panel["note"] is None
    assert panel["marks"][0][0] == "turn" and abs(panel["marks"][0][3] - 1.02909) < 1e-4
    # theta_dot = p / (m l^2) on the field: the arrows above p = 0 point to larger theta
    assert all(dq > 0.0 for q, p, dq, dp in panel["field"] if p > 0.5)


def test_a_driven_world_draws_its_path_and_says_why_it_has_no_flow():
    run = _run(DRIVEN)
    found = phase_diagram.panels(run.scene, run.names)
    assert len(found) == 3
    assert all(p["field"] == [] and "H changes with t" in p["note"] for p in found)


def test_the_command_writes_the_ball_drop_and_falls_down_the_p_axis(tmp_path, capsys):
    out = tmp_path / "drop.svg"
    assert phase.run([str(BALL_DROP), "--out", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert text.startswith("<svg") and "Ball y" in text and "p_y (kg m/s)" in text and "w1, t = 2.018 s" in text
    printed = capsys.readouterr().out
    assert "Ball x: no motion in the run, left out" in printed and "Ball y: 165 flow arrows" in printed
    run = _run(BALL_DROP)
    (y,) = phase_diagram.panels(run.scene, run.names, ["Ball y"])
    assert all(dp < 0.0 for _, _, _, dp in y["field"])  # the planet's pull, m g down, everywhere on the grid


def test_an_unknown_pair_is_refused(tmp_path, capsys):
    assert phase.run([str(BALL_DROP), "--pairs", "Ball z", "--out", str(tmp_path / "bad.svg")]) in (1, 2)
    cap = capsys.readouterr()
    assert "no panel 'Ball z'" in (cap.out + cap.err)
