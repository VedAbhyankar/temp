# tests

The checks of the project, one module per tier and scenario, named for its tier and the scenario it checks, such as `test_tier9_double_pendulum.py`. Each tier begins with a failing test of its trigger scenario, written in that tier's vocabulary.

Shared code: `conftest.py`, `range_checks.py`, `rigor_helpers.py`, `registry_checks.py`, `explainer_format.py`, and `fixtures/`.

Checks of the project as a whole:

- `test_architecture.py`: the order of the imports between the packages.
- `test_style.py`: the word style, with `tools/style.py scan`.
- `test_book.py` and `test_guide.py`: the book and the guide pages on disk are what their builders make.
- `book_port_harness.js` and `guide_port_harness.js`: the differential harnesses of the ports.

Reading order: `test_architecture.py`, `test_style.py`, then the tier modules in tier order.

Ideas the tests rest on:

- A test encodes a scenario from the specification. The number of tests is no measure of progress.
- A long suite runs detached, with its log written to a file.
- A test of an assumption cites the assumption's id.
