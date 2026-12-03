"""Tier 5's capture presets: whether a body arriving from far away can be captured into orbit.

- FLYBY_CANNOT_CAPTURE: a visitor arrives at the Earth on a hyperbola, the two bodies alone.
  Its energy and angular momentum, read from the run, are those of its start, and they fix the
  conic (eccentricity 1.171); it swings 117 degrees round the Earth and leaves.
- THREE_BODY_CAPTURE: a visitor of 10^20 kg meets the Earth and the Moon, the encounter
  planned by running a chosen meeting backward in time. Passing 4000 km from the Moon's
  centre, it gives the Moon energy and is left bound to the Earth.
- CAPTURE_BY_DRAG: the flyby's visitor in a thin medium filling the space round the Earth,
  dragged back by -b v (Tier 9's linear drag, A9.3): it loses energy all along its path and
  is left bound after its pass, then sinks on.

Each build function calls the Scene's public methods and nothing else, written out in full
so its explainer can show the very same code. Derivations: docs/notes/tier_notes/tier5.md,
"Capture into orbit". The readings (energy, angular momentum, eccentricity vector) are
simulation.orbit_readings.kepler_state's (A5.51).
"""

from simulation.presets.programs import from_programs
from simulation.presets.saved_runs import SAVED_RUNS, SavedRun

# 6480 steps of three bodies with the World's estimate: longer than a preset may take, so the
# run is saved and played from its file (decision 6 of docs/project/plans/decisions.md).
CAPTURE_RUN = SavedRun("3888000", moments=("1728000", "1900800", "2592000"))
SAVED_RUNS["capture"] = CAPTURE_RUN  # the program's `saved "capture"`


TIER5_CAPTURE_PRESETS = from_programs(
    5,
    (
        "FLYBY_CANNOT_CAPTURE",
        "THREE_BODY_CAPTURE",
        "CAPTURE_BY_DRAG",
    ),
)
