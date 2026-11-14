"""Tier 13a.5's presets: the drag on a solid cylinder in the channel of 13a.3, at the blockage and grid that run in minutes.

Each run is the masked channel of A13a.5.1 on the Scene's clock: the cylinder of diameter D (a fraction of the one-metre
channel's height, so D is the blockage D/H), 16 places across for the base blockage 1/4 and 32 for 1/8, and the
viscosity that gives the Reynolds number Re = U D / nu with U the undisturbed mean speed (A13a.5.2). The drag is read by
the momentum balance on a box around the cylinder (A13a.5.2), and it does not use the surface.

The walls dominate these runs: at blockage 1/4 the drag is about seven times Lamb's unbounded value (A13a.5.3), so these
presets do not test Lamb's formula. They show the walls' effect, and the sweep of Re at one blockage. The case that
tests the formula, a blockage of 1/32 or less on sixteen places per diameter, takes about an hour a run in pure Python
(docs/plans/tier15_onward.md, "Where Phase A ends"); it is not a preset. Build calls only the Scene's public methods.
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from simulation.presets.preset import Preset

STOP = decimal("2.0", SECOND)  # every run reaches its steady state before this time (see the explainers)


def _cylinder(scene, name, n, diameter, Re):
    scene.add_flow(name, kind="cylinder", n=n, Re=Re, diameter=diameter)
    scene.stop_at_time(STOP)


def cylinder_drag(scene):
    _cylinder(scene, "Cylinder, Re 1, blockage 1/4", 16, 0.25, 1.0)


def cylinder_drag_re_half(scene):
    _cylinder(scene, "Cylinder, Re 0.5, blockage 1/4", 16, 0.25, 0.5)


def cylinder_drag_re_two(scene):
    _cylinder(scene, "Cylinder, Re 2, blockage 1/4", 16, 0.25, 2.0)


def cylinder_drag_re_five(scene):
    _cylinder(scene, "Cylinder, Re 5, blockage 1/4", 16, 0.25, 5.0)


def cylinder_drag_re_forty_seven(scene):
    _cylinder(scene, "Cylinder, Re 47, blockage 1/4", 16, 0.25, 47.0)


def cylinder_blockage_eighth(scene):
    _cylinder(scene, "Cylinder, Re 1, blockage 1/8", 32, 0.125, 1.0)


TIER13A_CYLINDER_PRESETS = [
    Preset(
        "CYLINDER_DRAG",
        "A cylinder in the channel at Re 1",
        "A cylinder a quarter of the channel's height across, at Reynolds number 1, in the channel of 13a.3 on 16 places "
        "across: the flow settles, and its drag is read from the box around the cylinder.",
        cylinder_drag,
        focus="Cylinder, Re 1, blockage 1/4",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CYLINDER_DRAG_RE_HALF",
        "The cylinder in the channel at Re 0.5",
        "The same cylinder at Reynolds number one half: the drag coefficient against Re is the sweep's first point.",
        cylinder_drag_re_half,
        focus="Cylinder, Re 0.5, blockage 1/4",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CYLINDER_DRAG_RE_TWO",
        "The cylinder in the channel at Re 2",
        "The same cylinder at Reynolds number 2: the sweep's third point.",
        cylinder_drag_re_two,
        focus="Cylinder, Re 2, blockage 1/4",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CYLINDER_DRAG_RE_FIVE",
        "The cylinder in the channel at Re 5",
        "The same cylinder at Reynolds number 5, the top of the sweep: Lamb's formula is positive only below about 7.4.",
        cylinder_drag_re_five,
        focus="Cylinder, Re 5, blockage 1/4",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CYLINDER_BLOCKAGE_EIGHTH",
        "The cylinder at blockage 1/8",
        "The cylinder at Reynolds number 1 with a diameter an eighth of the channel's height, on 32 places across: the walls' "
        "effect falls with the blockage, and its drag falls to about half the drag at blockage 1/4.",
        cylinder_blockage_eighth,
        focus="Cylinder, Re 1, blockage 1/8",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CYLINDER_DRAG_RE_FORTY_SEVEN",
        "The cylinder in the channel at Re 47 (the street's onset, refused by the grid)",
        "The same cylinder at Reynolds number 47, where an unbounded flow starts to shed its vortex street. On 16 places "
        "across the cylinder is four cells wide, so the grid cannot hold the street: the run is not steady at 2 s and its "
        "largest speed is a jet of 7.04 m/s at the staircase's corner, the model's breakdown.",
        cylinder_drag_re_forty_seven,
        focus="Cylinder, Re 47, blockage 1/4",
        view="systems",
        tier="13a",
    ),
]
