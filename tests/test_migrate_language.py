"""One test per rule of the migration (language_spec.md section 11, M3), each on one line, and the two named
programs of row B8: LONG_SHOT gives let g0 and TWO_NORMS_AT_ONCE gives body "A"."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import migrate_language as m  # noqa: E402

CORPUS = ROOT / "tests" / "language" / "corpus"


def rewrite(rule, text):
    return m.RULES[rule](text)[0]


def test_m3_1_inserts_the_version_line_first():
    assert rewrite("M3.1", "scene \"x\"\n") == "language 1\nscene \"x\"\n"
