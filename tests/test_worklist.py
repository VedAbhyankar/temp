"""tools/bench/worklist.py prints every section of a stop's worklist for a tier."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SECTIONS = (
    "### 1. Bare math calls",
    "### 2. Docstrings past six lines",
    "### 3. Presets",
    "### 4. Lesson passages with no figure",
    "### 5. Rigour backlog items naming the tier",
    "### 6. Failing tests known",
    "### 7. Scene language coverage",
)


def test_worklist_for_tier_0_prints_every_section():
    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
    run = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "worklist.py"), "0"],
        capture_output=True,
        text=True,
        env=env,
        cwd=ROOT,
        timeout=300,
    )
    assert run.returncode == 0, run.stderr
    assert "## Tier 0, scalar kinematics" in run.stdout
    for section in SECTIONS:
        assert section in run.stdout, section
