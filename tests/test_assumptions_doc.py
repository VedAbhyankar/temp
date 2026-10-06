"""docs/ASSUMPTIONS.md lists every assumption the registries hold, as
tools/assumptions_table.py writes it."""

import importlib.util
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "assumptions_table.py"


def test_the_assumptions_doc_lists_every_registered_assumption():
    spec = importlib.util.spec_from_file_location("assumptions_table", TOOL)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    text = tool.DOC.read_text(encoding="utf-8")
    assert tool.rewritten(text) == text, "run tools/assumptions_table.py"


def test_no_two_assumptions_share_an_id():
    # Two assumptions once shared A0.41 (the ampere and a scene's universe); the later,
    # the universe, became A0.43. An id names one assumption across every registry.
    from collections import Counter

    from simulation.readings import assumptions_held

    counts = Counter(entry["id"] for entry in assumptions_held())
    assert [aid for aid, n in counts.items() if n > 1] == []
