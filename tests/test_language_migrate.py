"""The migration tool tools/migrate.py (language_spec.md M2 to M5, sprint B38).

The tool turns each recorded call of a preset into its construct by the construct table (the rows of
simulation/language/tables/constructs/), prints the program with the new printer, and writes a `# not yet:` line for
each call no row makes. The checks:

- the inverse map reads the table's templates: an accelerate call with an end is the template of its `until`, one
  without it the template of the first form; a call with no row is `# not yet`, and the program counts as waiting;
- the name rule (S2, M3.6): the body `A` is quoted (the ampere's symbol), `Ball` is bare;
- the radius of `V +- H` is the fewest places whose decimal reads to the half-width (B40a's RANGE_IN_MOTION);
- a migrated Tier 0 is written and checked: `--check` on the fresh output passes, and its programs print canonically;
- the construct lines of Tier 0 equal the corpus's (B40a), bar the causes the Scene does not record (surface_pull).

The corpus itself is not written here: the migration writes into a folder of the test's own.
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import migrate  # noqa: E402

from simulation.scene import Scene  # noqa: E402

CORPUS0 = ROOT / "tests" / "language" / "corpus" / "tier0"
CAUSES = ("surface_pull",)  # the values the Scene holds with no record of their cause (M13: written at the cutover)
SKIP = ("watch ", "stop ", "bend ", "model error", "# not yet", "#", "language", "scene", "tier", "evidence ", "ask ",
        "compare ")  # the evidence and the questions are written at the cutover (M11), from no call


def _constructs(text):
    """The construct lines of a program: its statements' lines, without the header, the statements the table does not
    hold yet (watch, stop, bend, model error), the comments and the blank lines; sorted, as the order is the printer's."""
    kept = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith(SKIP):
            kept.append(stripped)
    return sorted(kept)


@pytest.fixture(scope="module")
def tier0_fresh(tmp_path_factory):
    """The migration of Tier 0 into a folder of its own, made once for the module."""
    folder = tmp_path_factory.mktemp("tier0")
    assert migrate.main(["--tier", "0", "--out", str(folder)]) == 0
    return folder


def test_check_passes_on_a_fresh_tier0_migration(tier0_fresh):
    assert migrate.main(["--tier", "0", "--out", str(tier0_fresh), "--check"]) == 0


def test_check_fails_on_a_changed_program(tier0_fresh, tmp_path):
    folder = tmp_path / "changed"
    migrate.main(["--tier", "0", "--out", str(folder), "--keys", "CRUISING"])
    target = folder / "CRUISING.scene"
    target.write_text(target.read_text().replace("5.0 m/s", "6.0 m/s"), encoding="utf-8")
    assert migrate.main(["--tier", "0", "--out", str(folder), "--keys", "CRUISING", "--check"]) == 1


def _calls(text, name):
    """A program's Scene calls with their values, bit for bit, as a multiset: what the run is made of. A cause the
    corpus states (`-surface_pull(earth)`, `hull(...)`) and the number the migration writes for it make one value."""
    from collections import Counter

    from simulation.language import pipeline

    form = pipeline.check(text, file=name).form
    assert form is not None, name
    return Counter(repr((call.method, tuple(sorted((key, arg.value) for key, arg in call.args.items()))))
                   for call in form.calls)


def test_tier0_migrated_programs_make_the_corpus_calls_bit_for_bit(tier0_fresh):
    differences = []
    for path in sorted(tier0_fresh.glob("*.scene")):
        ours = _calls(path.read_text(encoding="utf-8"), path.name)
        corpus = _calls((CORPUS0 / path.name).read_text(encoding="utf-8"), path.name)
        if ours != corpus:
            differences.append(path.stem)
    assert differences == []


def test_each_migrated_program_is_canonical(tier0_fresh):
    for path in sorted(tier0_fresh.glob("*.scene")):
        text = path.read_text(encoding="utf-8")
        canonical, codes = migrate._canonical(text, str(path))
        assert codes == [] and canonical == text, path.name


def test_a_reading_writes_no_line_and_a_call_with_no_row_is_missing():
    scene = Scene()
    recorder = migrate._Changes(scene)
    recorder.clock_register()  # a getter: the build reads the clock and changes nothing
    assert recorder.calls == []
    assert migrate._match("watch_position", {"object_id": "obj1", "x": None, "axis": None}) is None


def test_the_accelerate_row_takes_its_end_by_the_second_template():
    placeholder = object()
    without_end = migrate._match("schedule_acceleration", {"object_id": "obj1", "time": placeholder,
                                                           "a": placeholder, "until": None})
    with_end = migrate._match("schedule_acceleration", {"object_id": "obj1", "time": placeholder,
                                                        "a": placeholder, "until": placeholder})
    assert without_end is not None and with_end is not None
    assert "end" not in without_end[2]
    assert with_end[2]["end"] is placeholder


def test_a_symmetric_range_across_zero_is_written_with_plus_minus():
    time = Scene().step_size.dimension
    half = SimpleNamespace(value=0.0, lower=-0.010000000000000002, upper=0.010000000000000002, dimension=time,
                           angle=0)
    assert migrate._quantity(half) == "0.0 s +- 0.01 s"


def test_the_radius_is_the_fewest_places_that_read_to_the_half_width():
    assert migrate._radius(0.010000000000000002) == "0.01"
    assert migrate._radius(0.5) == "0.5"


def test_names_are_quoted_where_a_word_of_version_1_holds_them():
    assert migrate._name("Ball") == "Ball"
    assert migrate._name("A") == '"A"'
    assert migrate._name("Ship A, 60 m/s east") == '"Ship A, 60 m/s east"'


def test_an_asymmetric_range_across_zero_is_by_hand():
    time = Scene().step_size.dimension
    lopsided = SimpleNamespace(value=0.0, lower=-1e-14, upper=1e-13, dimension=time, angle=0)
    with pytest.raises(migrate.Unwritten):
        migrate._quantity(lopsided)
