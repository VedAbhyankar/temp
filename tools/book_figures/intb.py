"""Interlude B's figures, "Stepping a law": the step sweeps of the general solver and the two errors of a difference
quotient, drawn in intb_steps.py from the runs reduced by part2_motion_runs.py.

Each function returns one SVG element as text, for {{svg:intb.NAME}}.
"""

from book_figures.intb_steps import (  # noqa: F401
    convergence,
    energy_long,
    kepler_paths,
    quotient_errors,
    stability,
)
