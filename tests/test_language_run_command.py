"""`world.py run`: a program run to its stop, its watches and answers printed as tables, E802 for a question the run
cannot answer."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from scene_tools import run as runner  # noqa: E402

BALL_DROP = ROOT / "tests" / "language" / "corpus" / "tier0" / "BALL_DROP.scene"
ASKS = "ask landing = w1.time\nask top = Ball.y max\nask late = Ball.y at 9 s\n"


def test_ball_drop_runs_to_its_landing_event(capsys):
    assert runner.run([str(BALL_DROP)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].split() == ["program", "BALL_DROP.scene"]
    assert lines[1].split()[:2] == ["stop", "stop"]
    w1 = next(line.split() for line in lines if line.startswith("w1 "))
    assert w1[1:3] == ["2.0185", "s"] and w1[-1] == "proven"


def test_the_answers_are_rows_and_a_late_question_is_E802(tmp_path, capsys):
    path = tmp_path / "BALL_DROP.scene"
    path.write_text(BALL_DROP.read_text(encoding="utf-8") + ASKS, encoding="utf-8")
    assert runner.run([str(path)]) == 1  # the late question is E802
    out = capsys.readouterr().out
    rows = {line.split()[0]: line.split() for line in out.splitlines() if line.split()}
    assert rows["landing"][-1] == "proven" and rows["top"][1:3] == ["20.0", "m"]
    assert "E802" in out


def test_run_from_the_command_line_exits_cleanly():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "world.py"), "run", str(BALL_DROP)],
                            capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0
    assert "w1" in result.stdout
