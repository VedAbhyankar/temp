"""Sprint B28 of docs/project/plans/language_spec.md (section 12.2): `bends` and `pin` (T6, T7).

A7.6's page is read from the registry as T6 gives it; the lock is written by pin, and pin --check exits 1 on a changed
part, an entry with no part, or a part with no entry.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

from scene_tools import bends  # noqa: E402
from scene_tools import pin  # noqa: E402
from simulation.language import expand  # noqa: E402

FIXTURE = ROOT / "tests" / "language" / "fixtures" / "parts"


def test_A7_6_page_is_as_t6_gives_it():
    page = bends.page(bends.registry()["A7.6"])
    assert page[0] == "A7.6, Tier 7: Restitution's range."
    assert page[1] == "  ours: e lies within 0, the points staying together, and 1, elastic."
    assert page[2] == "  a bend may take: a lowest within -1 and 0 and a highest within 1 and 10."
    assert page[3] == "  written: bend A7.6 L to U (E504)."
    assert page[5].startswith("  bent by: ") and "tests/language/corpus/tier7/" in page[5]


def test_the_listing_holds_every_registered_bend():
    registry = bends.registry()
    assert len(bends.listing(registry)) == len(registry) >= 29


def test_bends_refuses_an_unknown_id_with_the_list_named():
    assert bends.run(["A9.9"]) == 2


def test_a_part_is_pinned_and_a_changed_part_fails_the_check(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURE, root)
    lines = []
    assert pin.pin(root, out=lines.append) == 0
    assert (root / "worlds" / "scene.lock").read_text(encoding="utf-8").count("sha256:") == 1
    assert pin.pin(root, check=True, out=lines.append) == 0
    part = root / "worlds" / "parts" / "earth.scene"
    part.write_text(part.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    report = []
    assert pin.pin(root, check=True, out=report.append) == 1
    assert "the hash differs" in report[0]
    changed = []
    assert pin.pin(root, names=["earth"], out=changed.append) == 0
    assert changed[0].startswith("worlds/parts/earth.scene: ")
    assert pin.pin(root, check=True, out=lines.append) == 0


def test_an_entry_with_no_part_and_a_part_with_no_entry_fail_the_check(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURE, root)
    (root / "worlds" / "scene.lock").write_text(
        "# lock\nworlds/parts/gone.scene sha256:" + "0" * 64 + "\n", encoding="utf-8")
    report = []
    assert pin.pin(root, check=True, out=report.append) == 1
    assert any("no part is there" in line for line in report)
    assert any("a part with no entry" in line for line in report)


def test_the_lock_reads_back_with_the_compiler_reader(tmp_path):
    root = tmp_path / "root"
    shutil.copytree(FIXTURE, root)
    pin.pin(root, out=lambda line: None)
    entries = expand.read_lock((root / "worlds" / "scene.lock").read_text(encoding="utf-8"))
    assert entries == pin.parts(root)
