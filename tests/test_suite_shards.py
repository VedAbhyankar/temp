"""The suite's shards: every test file runs in exactly one job of CI, and in one process of
`tools/test.sh --parallel`.

CI runs `tools/test_parallel.py --shard I/K` for I = 1..K; the shards are the files of
`tests/` dealt out by the measured seconds in `tools/test_durations.json`. A new file needs
no listing: an unmeasured one is dealt out at a default cost. These tests keep that true:
the shards cover every file once, the workflow runs every shard of the count it names, and
the table names no file that is gone.
"""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"


def sharding():
    """tools/test_parallel.py, loaded by its path: tools/ is not a package."""
    spec = importlib.util.spec_from_file_location(
        "test_parallel", ROOT / "tools" / "test_parallel.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def workflow_shards():
    """(the shard numbers the matrix lists, the shard count the command names)."""
    text = WORKFLOW.read_text(encoding="utf-8")
    listed = re.search(r"^\s*shard:\s*\[([^\]]*)\]", text, re.MULTILINE)
    count = re.search(r"test_parallel\.py\s+--shard\s+\$\{\{\s*matrix\.shard\s*\}\}/(\d+)", text)
    assert listed and count, "the workflow runs no shards of tools/test_parallel.py"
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


def test_every_file_with_slow_tests_is_run_by_the_workflows_slow_job():
    # the shards run -m "not slow"; a file with a slow mark needs a job that runs -m slow on it
    text = WORKFLOW.read_text(encoding="utf-8")
    slow_runs = re.findall(r"pytest[^\n]*?((?:tests/\S+\s+)+)-m slow", text)
    covered = {name for run in slow_runs for name in re.findall(r"tests/(\S+)", run)}
    marked = {
        path.name
        for path in (ROOT / "tests").glob("test_*.py")
        if "pytest.mark.slow" in path.read_text(encoding="utf-8")
        and path.name != "test_suite_shards.py"
    }
    assert marked <= covered, f"no job runs the slow tests of {sorted(marked - covered)}"
    assert '-m "not slow"' in text
