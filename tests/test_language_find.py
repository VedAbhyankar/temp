"""Sprint B37 of docs/project/plans/language_spec.md (section 12.2): `find P where E = T within TOL` (W10, S27).

A launch at an elevation P (param, 10 deg to 80 deg) on the Earth's pull, with its range read by an ask. The search
(simulation/language_next/search.py) bisects P's range on cells whose runs give the range over each cell.

The check here: a range of 45 m, above the flight's 40.7 m at 45 deg, excludes zero over the whole of P's range, so the
search runs one program and its one cell is excluded with its f in the record.

Not in the suite (too slow, about 10 minutes at the step of 0.0001 s the 1 cm goal needs): the search for 35 m within
1 cm. It found the 60.38 deg angle with a cell that meets the goal and lost the 29.62 deg angle: the cell
[27.5 deg, 29.6875 deg] reported the range as [32.31, 34.98] m, while the run at 29.6875 deg lands at 35.05 m. The
reading at the landing was clipped to the nominal run's stop at 1.950 s, and the cell's flights land as late as 2.018 s.
The reading now takes the Scene's state window over the part of the window past the stop (answers.py, B25b); the cell
reads [32.31, 36.20] m and holds both runs, the check below at the step of 0.001 s.
"""

from simulation.language_next import answers, pipeline, search
from simulation.language_next import run as runner

PROGRAM = """language 1
scene "Ball launched at an elevation, the range searched"
axes 2
tier 1
step 0.001 s
model error "the uniform field over the flight" 3.141357329577795e-05 m/s^2 +- 1.8914326349725105e-13 m/s^2 by "first omitted term" from "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)"
param elevation = 45 deg in [10 deg, 80 deg]

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, elevation)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m
ask range = Ball.x at landing
find elevation where range = {target} within {tolerance}
stop when landing
"""


def _program(target: str, tolerance: str) -> str:
    return PROGRAM.format(target=target, tolerance=tolerance)


def test_a_range_above_the_flight_gives_the_cells_that_exclude_zero_and_no_cell_that_meets():
    result = search.find(_program("45 m", "0.1 m"), file="launch_45m.scene")
    assert not result.bounded
    assert result.meets == ()  # the flight's range is at most 40.8 m, so no angle gives 45 m
    root = result.cells[0]
    assert (root.low, root.high) == (10, 80) and root.status == search.HALVED  # the whole range's enclosure holds 45 m
    excluded = [cell for cell in result.cells if cell.status == search.EXCLUDED]
    assert excluded  # the cells that exclude zero are the record
    for cell in excluded:
        assert cell.f_high < 0.0 or cell.f_low > 0.0  # f = E - 45 m does not hold zero over the cell
    assert result.programs == len(result.cells)  # one program per cell visited


def _range_over(elevation: str):
    """The range a run of PROGRAM gives with the param replaced by `let elevation = ...` (no find line)."""
    lines = [line for line in PROGRAM.splitlines() if not line.startswith("find ")]
    text = "\n".join(f"let elevation = {elevation}" if line.startswith("param ") else line for line in lines)
    checked = pipeline.check(text, file="cell.scene")
    assert not checked.errors, checked.errors
    (got,) = [a for a in answers.answer_questions(runner.run(checked.form), checked.form) if a.name == "range"]
    return got.value


def test_a_cell_range_holds_the_runs_at_its_ends():
    """The cell 28.59375 +- 1.09375 deg lands between 1.88 s and 2.02 s; its nominal run stops at 1.95 s. Its proven
    range holds the run at each end, the one at 29.6875 deg above the nominal run's x at the stop (B25b)."""
    cell = _range_over("28.59375 deg +- 1.09375 deg")
    for end in ("27.5 deg", "29.6875 deg"):
        point = _range_over(end)
        assert cell.lower <= point.lower and point.upper <= cell.upper, (end, point, cell)
