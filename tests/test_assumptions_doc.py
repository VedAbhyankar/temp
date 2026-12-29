"""docs/notes/assumptions/tier<N>.md, and the index in docs/notes/ASSUMPTIONS.md, list every assumption the registries hold, as
tools/assumptions_table.py writes them (one file per tier, item 111)."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "assumptions_table.py"


def test_every_assumption_table_is_current_with_the_registries():
    result = subprocess.run([sys.executable, str(TOOL), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_every_registered_assumption_has_a_row_in_its_tier_file():
    from simulation.observables.readings import assumptions_held

    rows = set()
    for path in sorted((ROOT / "docs" / "notes" / "assumptions").glob("tier*.md")):
        rows |= {line for line in path.read_text(encoding="utf-8").split("\n") if line.startswith("| A")}
    for entry in assumptions_held():
        assert any(row.startswith(f"| {entry['id']} |") for row in rows), entry["id"]


def test_no_two_assumptions_share_an_id():
    # Two assumptions once shared A0.41 (the ampere and a scene's universe); the later,
    # the universe, became A0.43. An id names one assumption across every registry.
    from collections import Counter

    from simulation.observables.readings import assumptions_held

    counts = Counter(entry["id"] for entry in assumptions_held())
    assert [aid for aid, n in counts.items() if n > 1] == []
