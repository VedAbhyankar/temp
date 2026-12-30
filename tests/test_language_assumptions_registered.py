"""Every assumption id the scene language's tables cite is a registered assumption (CLAUDE.md: every assumption is
documented, enforced on the line of its check, and tested)."""

import re
import tomllib
from pathlib import Path

from simulation.epistemic.registry import registries

TABLES = Path(__file__).resolve().parent.parent / "simulation" / "language" / "tables"
ID = re.compile(r"\bA\d+[a-z]?\.\d+(?:\.\d+)?\b")


def _cited():
    """Each cited id with the table files that cite it, in the rows and in the comments of the tables."""
    cited = {}
    for path in sorted(TABLES.glob("constructs/*.toml")) + [TABLES / "functions.toml", TABLES / "readings.toml"]:
        tomllib.loads(path.read_text())  # the table parses
        found = set(ID.findall(path.read_text()))  # in the rows and in their comments
        for each in found:
            cited.setdefault(each, set()).add(path.name)
    return cited


def test_every_assumption_id_a_table_cites_is_registered():
    registered = {a.id for registry in registries() for a in registry.assumptions}
    missing = {each: sorted(files) for each, files in _cited().items() if each not in registered}
    assert not missing, f"cited by the language tables but registered nowhere: {missing}"
