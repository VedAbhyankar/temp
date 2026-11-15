"""Tier 13a.2's presets: a periodic vortex advected by its own velocity and projected back to a divergence-free
field, and the lid-driven cavity at Re = 100 on a 24 by 24 walled grid.

The vortex's divergence before and after the projection is read from the run; the cavity's centreline minimum at
N = 24 is read from the run beside Ghia, Ghia and Shin's table, and the explainer quotes the three-grid Richardson
limit from the record of tests/test_tier13a_cavity.py. Build calls only the Scene's public methods, the calls the
sandbox's controls make.
"""

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, SECOND, decimal
from simulation.presets.preset import Preset

VORTEX_CELLS = 32  # places per side of the periodic box, h = 2 pi / 32 m
VORTEX_STOP = decimal("2", SECOND)  # about 20 steps of h / 2 at the vortex's peak speed of 1 m/s
CAVITY_CELLS = 24  # places per side; the centreline's u is first order in h, so the minimum is off by about 0.02
CAVITY_RE = 100.0
CAVITY_LID = decimal("1", METRE_PER_SECOND)  # U = 1 m/s on a side L = 1 m: Re = U L / nu, nu = 0.01 m^2/s
CAVITY_STOP = decimal("7.7", SECOND)  # the steady criterion is met at 7.63 s (602 steps of 0.01267 s)


CAVITY_RE_400 = 400.0
CAVITY_RE_1000 = 1000.0
CAVITY_STOP_400 = decimal("20", SECOND)  # the Re = 400 run is read at 20 s, its rate of change printed in the explainer
CAVITY_STOP_1000 = decimal("60", SECOND)  # cavity.MAX_TIME: the Re = 1000 run on 24 places reaches the time limit


def lid_driven_cavity_re_400(scene):
    scene.add_flow("Lid-driven cavity, Re = 400", kind="cavity", n=CAVITY_CELLS, Re=CAVITY_RE_400,
                   lid=CAVITY_LID)  # fmt: skip
    scene.stop_at_time(CAVITY_STOP_400)


def lid_driven_cavity_re_1000(scene):
    scene.add_flow("Lid-driven cavity, Re = 1000", kind="cavity", n=CAVITY_CELLS, Re=CAVITY_RE_1000,
                   lid=CAVITY_LID)  # fmt: skip
    scene.stop_at_time(CAVITY_STOP_1000)


def taylor_green_projected(scene):
    scene.add_flow("Taylor-Green vortex", kind="taylor_green", n=VORTEX_CELLS)
    scene.stop_at_time(VORTEX_STOP)


def lid_driven_cavity(scene):
    scene.add_flow("Lid-driven cavity, Re = 100", kind="cavity", n=CAVITY_CELLS, Re=CAVITY_RE,
                   lid=CAVITY_LID)  # fmt: skip
    scene.stop_at_time(CAVITY_STOP)


LOOSE_TOLERANCE = 1e-4  # 1/s: eight orders above the base case's 1e-12, the sweeps' stopping rule (A13a.2.1)
COURANT_TWO_STEP = decimal("0.4", SECOND)  # u dt / h = 2.04 at the vortex's peak speed of 1 m/s on h = 0.196 m (A13a.1.1)


def taylor_green_loose_projection(scene):
    scene.add_flow("Taylor-Green vortex, loose projection", kind="taylor_green", n=VORTEX_CELLS,
                   tolerance=LOOSE_TOLERANCE)  # fmt: skip
    scene.stop_at_time(VORTEX_STOP)


def taylor_green_courant_two(scene):
    scene.add_flow("Taylor-Green vortex, Courant two", kind="taylor_green", n=VORTEX_CELLS, dt=COURANT_TWO_STEP)
    scene.stop_at_time(VORTEX_STOP)


TIER13A_FLOW_PRESETS = [
    Preset(
        "TAYLOR_GREEN_PROJECTED",
        "The Taylor-Green vortex, projected",
        "The periodic vortex u = sin x cos y, v = -cos x sin y on 32 by 32 places: one step carries it by its "
        "own velocity, which breaks its divergence-free form, and the pressure projection restores it; the "
        "divergence before and after the projection is read from the run.",
        taylor_green_projected,
        focus="Taylor-Green vortex",
        view="systems",
        tier="13a",
    ),
    Preset(
        "LID_DRIVEN_CAVITY",
        "The lid-driven cavity at Re = 100",
        "A square of fluid whose top wall moves at 1 m/s, its other walls at rest, on 24 by 24 places at Re = 100; "
        "run until the steady criterion is met, with its centreline's least u read beside Ghia's table.",
        lid_driven_cavity,
        focus="Lid-driven cavity, Re = 100",
        view="systems",
        tier="13a",
    ),
    Preset(
        "LID_DRIVEN_CAVITY_RE_400",
        "The lid-driven cavity at Re = 400",
        "The same square at Re = 400 on 24 by 24 places: the vortex is larger and its centreline's least u is read at 20 s. "
        "The grid's numerical viscosity is about 0.02, so the run's effective Reynolds number is near 50.",
        lid_driven_cavity_re_400,
        focus="Lid-driven cavity, Re = 400",
        view="systems",
        tier="13a",
    ),
    Preset(
        "LID_DRIVEN_CAVITY_RE_1000",
        "The lid-driven cavity at Re = 1000 (breakdown)",
        "The same square at Re = 1000 on 24 by 24 places, run to the time limit of 60 s: the grid's numerical viscosity is "
        "about twenty times the physical one, so the run is a breakdown of the first-order scheme, shown by its numbers.",
        lid_driven_cavity_re_1000,
        focus="Lid-driven cavity, Re = 1000",
        view="systems",
        tier="13a",
    ),
    Preset(
        "TAYLOR_GREEN_LOOSE_PROJECTION",
        "The vortex projected to a loose residual",
        "The vortex of TAYLOR_GREEN_PROJECTED with the Gauss-Seidel sweeps stopped at a residual of 10⁻⁴ per second in "
        "place of 10⁻¹²: the divergence left after each step is the residual, and the sweeps' count falls with it.",
        taylor_green_loose_projection,
        focus="Taylor-Green vortex, loose projection",
        view="systems",
        tier="13a",
    ),
    Preset(
        "TAYLOR_GREEN_COURANT_TWO",
        "The vortex's self-advection past the Courant bound",
        "The vortex with the step set to 0.4 s, a Courant number of 2.04 at its peak speed: the upwind step of the "
        "self-advection is refused at the call, naming A13a.1.1.",
        taylor_green_courant_two,
        focus="Taylor-Green vortex, Courant two",
        view="systems",
        tier="13a",
    ),
]
