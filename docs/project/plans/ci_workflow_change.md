# The CI workflow change for the fast suite (for the owner)

`.github/workflows/tests.yml` cannot be pushed from the agents' token (it lacks the `workflow` scope), so the change below is
applied by hand. Until it is, CI still passes: the eight shards run `-m "not slow"`, and the three slow jobs run the files they name
with `-m slow`. What CI does not run until the change is made is the tests this branch moved to the nightly set in files the slow
jobs do not name (`tests/conftest.py`, `NIGHTLY_SAMPLE`, and the marks in the Tier 14a and other files). The nightly set runs by night on
the owner's machine as `tools/night_suite.py -m slow` (`tools/README.md`, "The suite by day and by night"), so nothing is lost; the change moves it to CI too.

## What to change

1. Keep the `tests` job (the eight shards of `tools/test_parallel.py --shard I/8 -m "not slow"`). The default suite is
   about a quarter of what it was, so each job takes a few minutes and `timeout-minutes: 60` may fall to 30.
2. Replace the jobs `slow` and `slow-runs` by one scheduled workflow, `.github/workflows/nightly.yml`, so that pushes do not wait on them:

```yaml
# The tests marked slow (the previews of every linked preset, the saved runs, the Tier 14a sweeps,
# the sandbox's longest runs): by night, not on every push. tests/test_suite_shards.py does not read
# this file; tools/night_suite.py -m slow runs the same set on one machine.
name: nightly

on:
  schedule:
    - cron: "0 2 * * *"
  workflow_dispatch:

jobs:
  slow:
    runs-on: ubuntu-24.04
    timeout-minutes: 360
    strategy:
      fail-fast: false
      matrix:
        shard: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
    name: slow shard ${{ matrix.shard }} of 16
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
        run: python tools/test_parallel.py --table tools/night_durations.json --shard ${{ matrix.shard }}/16 -m slow
```

3. `tests/test_suite_shards.py` reads the workflow for its shard count only (`shard: [1, ..., 8]` and `--shard ${{ matrix.shard }}/8` in the `tests` job);
   it no longer reads the slow jobs, so deleting them does not fail it. It reads the nightly set from `tools/night_suite.py`.

Two cautions. The lessons file is one file of hours in the nightly set; `test_lessons.py` is dealt out by `PREVIEW_SHARD=i/n`
(the conftest deals its slow tests by position), so the matrix above leaves it in one shard of the sixteen at about four hours:
add four `PREVIEW_SHARD: "0/4"` ... `"3/4"` jobs of `python -m pytest -p no:cacheprovider -q tests/test_lessons.py -m slow`
(as the present `slow` job does) and give the matrix `--table` shards a file list without `test_lessons.py` if the four hours matter.
GitHub's hosted runners also have a quarter of the owner's cores, so the nightly run there is about five times as long as the local one; the local one is the record.
