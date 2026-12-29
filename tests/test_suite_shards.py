"""The suite's shards: every test file runs in exactly one job of CI, and in one process of
`tools/test.sh --parallel`.

CI runs `tools/bench/test_parallel.py --shard I/K` for I = 1..K; the shards are the files of
`tests/` dealt out by the measured seconds in `tools/test_durations.json`. A new file needs
no listing: an unmeasured one is dealt out at a default cost. These tests keep that true:
the shards cover every file once, the workflow runs every shard of the count it names, and
the table names no file that is gone. A test marked slow (by its decorator, or outside the sample
tests/conftest.py keeps of a function parametrized over every preset) is left out of the default
suite, `tools/test.sh --parallel 8 -m "not slow"`, and run by night, `tools/bench/night_suite.py -m slow`.
"""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"


def sharding():
    """tools/bench/test_parallel.py, loaded by its path: tools/ is not a package."""
    spec = importlib.util.spec_from_file_location(
        "test_parallel", ROOT / "tools" / "bench" / "test_parallel.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def workflow_shards():
    """(the shard numbers the matrix lists, the shard count the command names)."""
    text = WORKFLOW.read_text(encoding="utf-8")
    listed = re.search(r"^\s*shard:\s*\[([^\]]*)\]", text, re.MULTILINE)
    count = re.search(r"test_parallel\.py\s+--shard\s+\$\{\{\s*matrix\.shard\s*\}\}/(\d+)", text)
    assert listed and count, "the workflow runs no shards of tools/bench/test_parallel.py"
    return [int(n) for n in listed.group(1).split(",")], int(count.group(1))


def test_every_test_file_is_in_exactly_one_shard_for_any_count():
    tool = sharding()
    files = tool.test_files()
    assert files
    for count in (1, 2, 3, 4, 7, 8, 12):
        dealt = [name for _, names in tool.shards(count) for name in names]
        assert sorted(dealt) == files, f"{count} shards drop or repeat a test file"


def test_a_test_file_the_table_has_not_measured_is_still_run():
    tool = sharding()
    files = tool.test_files() + ["test_not_yet_measured.py"]
    dealt = [name for _, names in tool.shards(8, files, tool.load_durations()) for name in names]
    assert sorted(dealt) == sorted(files)


def test_the_workflow_runs_every_shard_of_the_count_its_command_names():
    listed, count = workflow_shards()
    assert listed == list(range(1, count + 1)), "a shard of the count is in no job"


def test_the_table_of_durations_names_only_files_that_exist():
    tool = sharding()
    assert set(tool.load_durations()) <= set(tool.test_files())


def test_the_shards_come_out_close_in_their_seconds():
    tool = sharding()
    durations = tool.load_durations()
    biggest = max(durations.values())
    seconds = [total for total, _ in tool.shards(8)]
    # longest first, to the shard with least, cannot leave a gap wider than the longest file
    assert max(seconds) - min(seconds) <= biggest


def conftest_tables():
    """tests/conftest.py, loaded by its path: its two tables of what goes to the night."""
    spec = importlib.util.spec_from_file_location("conftest_of_the_suite", ROOT / "tests" / "conftest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.NIGHTLY_SAMPLE, module.NIGHTLY_TESTS


def slow_files():
    """The test files that hold slow tests: a `pytest.mark.slow` in the file, a function the
    conftest samples (NIGHTLY_SAMPLE) or sends whole to the night (NIGHTLY_TESTS)."""
    sample, whole = conftest_tables()
    marked = {
        path.name
        for path in (ROOT / "tests").glob("test_*.py")
        if "pytest.mark.slow" in path.read_text(encoding="utf-8")
        and path.name != "test_suite_shards.py"
    }
    return marked | set(sample) | set(whole)


def test_the_nightly_run_takes_every_file_with_slow_tests_under_the_marker_slow():
    # the default suite is `-m "not slow"`; the night runs `tools/bench/night_suite.py -m slow`, which
    # takes every file of tests/ (its default glob) and passes the marker to pytest
    text = (ROOT / "tools" / "bench" / "night_suite.py").read_text(encoding="utf-8")
    assert '"test_*.py"' in text and 'dest="marker"' in text and '"-m", args.marker' in text
    readme = (ROOT / "tools" / "README.md").read_text(encoding="utf-8")
    assert "night_suite.py -m slow" in readme
    assert slow_files(), "no test is marked slow, and the night has nothing to run"
    assert {path.name for path in (ROOT / "tests").glob("test_*.py")} >= slow_files()


def test_every_test_the_conftest_sends_to_the_night_is_in_a_file_that_has_it():
    sample, whole = conftest_tables()
    for table in (sample, whole):
        for name, functions in table.items():
            text = (ROOT / "tests" / name).read_text(encoding="utf-8")
            missing = [fn for fn in functions if fn != "*" and f"def {fn}(" not in text]
            assert not missing, f"{name} has no {missing}"
    assert '-m "not slow"' in WORKFLOW.read_text(encoding="utf-8")
