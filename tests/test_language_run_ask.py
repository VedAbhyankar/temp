"""Sprint B30 of docs/project/plans/language_spec.md (section 12.2): `run` and `ask` (T8), `ask FILE --each` on one run.

BALL_DROP's program runs to its one landing event; its questions answer as B25b's tests get them; an unanswerable
question is E802 at its span and exits 1; an expression is answered on the same run as the others.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

from scene_tools import ask  # noqa: E402
from scene_tools import run as runner  # noqa: E402

BALL_DROP = ROOT / "tests" / "language" / "corpus" / "tier0" / "BALL_DROP.scene"
ASKS = "ask landing = w1.time\nask top = Ball.y max\nask late = Ball.y at 9 s\n"


def _with_asks(tmp_path, extra=ASKS):
    path = tmp_path / "BALL_DROP.scene"
    path.write_text(BALL_DROP.read_text(encoding="utf-8") + extra, encoding="utf-8")
    return path


def test_ball_drop_runs_to_its_landing_event(capsys):
    assert runner.run([str(BALL_DROP)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("BALL_DROP.scene: run to stop when w1.")
    assert "w1 fires at 2.019 s" in out and "proven." in out


def test_the_landing_answer_is_the_preset_window(tmp_path, capsys):
    path = _with_asks(tmp_path)
    assert runner.run([str(path)]) == 1  # the late question is E802
    out = capsys.readouterr().out
    assert "landing = 2.019 s (2.0179999999999994 to 2.0200000000000009), proven." in out
    assert "top = 20.0 m, proven." in out
    assert "E802" in out and "the moment 9 s is past the stop at 2.019 s" in out


def test_ask_answers_one_expression_on_one_run(capsys):
    assert ask.run([str(BALL_DROP), "Ball.y at 1 s"]) == 0
    assert capsys.readouterr().out.startswith("  Ball.y at 1 s = 15.094827978889056 m")


def test_ask_each_answers_all_the_lines_on_one_run(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", __import__("io").StringIO("Ball.v.y at w1\n# a note\n\nBall.y max\n"))
    assert ask.run([str(BALL_DROP), "--each"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("  Ball.v.y at w1 = -19.81712770546006 m/s")
    assert lines[1] == "  Ball.y max = 20.0 m, proven."
    assert len(lines) == 2


def test_an_expression_with_an_undeclared_name_is_an_error(capsys):
    assert ask.run([str(BALL_DROP), "Nobody.y at 1 s"]) == 1
    assert "E305" in capsys.readouterr().out


def test_ask_needs_an_expression_or_each(capsys):
    assert ask.run([str(BALL_DROP)]) == 2


def test_run_prints_a_sweep_as_its_refusal_or_its_first_member_and_exits_cleanly():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "world_next.py"), "run", str(BALL_DROP)],
                            capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0
    assert "fires at 2.019 s" in result.stdout
