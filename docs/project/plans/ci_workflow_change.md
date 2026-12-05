# The CI workflow change for the fast suite (for the owner)

`.github/workflows/tests.yml` cannot be pushed from the agents' token (it lacks the `workflow` scope), so the change
below is applied by hand. Until it is, CI still passes: the eight shards run `-m "not slow"`, and the three slow jobs
run the files they name with `-m slow`. What CI does not run until the change is made is the tests this branch moved to
the nightly set in files the slow jobs do not name (`tests/conftest.py`, the tables `NIGHTLY_SAMPLE` and
`NIGHTLY_TESTS`). The nightly set runs on the owner's machine as `tools/night_suite.py -m slow` (`tools/README.md`, "The
suite by day and by night"), so every test still runs. The change below puts it in CI as well.

## What changes

1. The `tests` job (eight shards of `tools/test_parallel.py --shard I/8 -m "not slow"`) stays as it is. The default suite is
   about 100 CPU minutes against 13 CPU hours, so each shard takes a few minutes and `timeout-minutes: 60` may fall to 30. The shards are
   dealt by `tools/test_durations.json`, which this branch replaced with the default suite's measured seconds.
2. The jobs `slow` and `slow-runs` leave the push workflow and go to a new scheduled workflow, `.github/workflows/nightly.yml`, so that a push
   waits for neither. The slow set is about 12 CPU hours, and a hosted runner takes six hours at most, so it runs in shards of the
   files of tests/ that hold slow tests, with the lessons file dealt out by position (`PREVIEW_SHARD`, which `tests/conftest.py` applies to every slow test of the run):

```yaml
# The tests marked slow (the previews of every linked preset, the saved runs, the Tier 14a sweeps,
# the sandbox's longest runs), by night. tools/night_suite.py -m slow runs the same set on one machine.
name: nightly

on:
  schedule:
    - cron: "0 2 * * *"
  workflow_dispatch:

jobs:
  slow-lessons:
    runs-on: ubuntu-24.04
    timeout-minutes: 360
    strategy:
      fail-fast: false
      matrix:
        shard: ["0/8", "1/8", "2/8", "3/8", "4/8", "5/8", "6/8", "7/8"]
    name: slow lessons ${{ matrix.shard }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - name: Qt's system libraries
        run: sudo apt-get update -q && sudo apt-get install -y -q libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
      - name: Packages
        run: python -m pip install -q "pyside6==6.11.2" "pytest==9.1.1" black deno
      - name: Tests
        env:
          QT_QPA_PLATFORM: offscreen
          PYTHONDONTWRITEBYTECODE: "1"
          PREVIEW_SHARD: ${{ matrix.shard }}
        run: python -m pytest -p no:cacheprovider -q tests/test_lessons.py -m slow

  slow-other:
    runs-on: ubuntu-24.04
    timeout-minutes: 360
    name: slow, every other file
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - name: Qt's system libraries
        run: sudo apt-get update -q && sudo apt-get install -y -q libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
      - name: Packages
        run: python -m pip install -q "pyside6==6.11.2" "pytest==9.1.1" black deno
      - name: Tests
        env:
          QT_QPA_PLATFORM: offscreen
          PYTHONDONTWRITEBYTECODE: "1"
        run: python tools/night_suite.py -m slow --workers 4 --exclude test_lessons.py
```

3. `tests/test_suite_shards.py` reads the workflow for the shard count of the `tests` job and for `-m "not slow"`. It no
   longer reads the slow jobs, so deleting them does not fail it. It reads the nightly set from `tools/night_suite.py`
   and the two tables in `tests/conftest.py`.

A hosted runner has a quarter of the owner's cores, so the nightly run there takes a few times as long as the local one.
The local run is the record, and `slow-other` may be split by file (`--only`, `--exclude`) if it passes six hours.
