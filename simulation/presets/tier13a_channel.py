"""Tier 13a.3's presets: Poiseuille flow in a channel with an inflow and an outflow, driven by a body force of 1 m/s^2
on a channel 1 m high, at three grids (the sweep of the spacing h).

Each run starts from rest, and the inflow is the one-dimensional scheme's steady profile (A13a.3.3). The explainer
quotes the steady centreline speed, the flux in and out, and the second-order difference from the continuum parabola,
all read from the runs (`tools/run_preset.py`). The historical apparatus (Hagen 1839, Poiseuille 1846) is not a preset:
its tables are not read (simulation/datasets/poiseuille.py). The breakdown is refused by the Scene: a step
above h^2 / (4 nu) is refused (A13a.3.4). Build calls only the Scene's public methods.
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from simulation.presets.preset import Preset

CHANNEL_VISCOSITY = (
    0.5  # m^2/s: the centre speed G H^2 / (8 nu) = 0.25 m/s, the viscous time H^2 / nu = 2 s
)
CHANNEL_STOP = decimal(
    "1.5", SECOND
)  # the steady criterion is met before 1 s on every grid (A13a.3.1)


def channel_base(scene):
    scene.add_flow("Channel, 8 places across", kind="channel", n=8, nu=CHANNEL_VISCOSITY)
    scene.stop_at_time(CHANNEL_STOP)


def channel_coarse(scene):
    scene.add_flow("Channel, 4 places across", kind="channel", n=4, nu=CHANNEL_VISCOSITY)
    scene.stop_at_time(CHANNEL_STOP)


def channel_step_past_bound(scene):
    scene.add_flow("Channel, 8 places across, step past the bound", kind="channel", n=8, nu=CHANNEL_VISCOSITY,
                   dt=decimal("0.01", SECOND))  # h^2 / (4 nu) = 0.0078125 s on 8 places: the step is refused (A13a.3.4)
    scene.stop_at_time(CHANNEL_STOP)


def channel_fine(scene):
    scene.add_flow("Channel, 16 places across", kind="channel", n=16, nu=CHANNEL_VISCOSITY)
    scene.stop_at_time(CHANNEL_STOP)


TIER13A_CHANNEL_PRESETS = [
    Preset(
        "CHANNEL_POISEUILLE",
        "Poiseuille flow in a channel with an inflow and an outflow",
        "A channel one metre high and two metres long, driven by a body force of 1 m/s^2 with viscosity 0.5 m^2/s, "
        "on 8 places across: the flow starts from rest and settles to the parabola, its centre at 0.25 m/s; the "
        "inflow and outflow fluxes agree at the steady state.",
        channel_base,
        focus="Channel, 8 places across",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CHANNEL_POISEUILLE_COARSE",
        "The channel on 4 places across",
        "The same channel on a coarser grid, 4 places across: the discrete parabola lies 1/16 of the centre speed "
        "from the continuum one at every row, the second-order difference (h/H)^2.",
        channel_coarse,
        focus="Channel, 4 places across",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CHANNEL_POISEUILLE_FINE",
        "The channel on 16 places across",
        "The same channel on a finer grid, 16 places across: the second-order difference falls to 1/256 of the centre "
        "speed, and halving h cuts it by four.",
        channel_fine,
        focus="Channel, 16 places across",
        view="systems",
        tier="13a",
    ),
    Preset(
        "CHANNEL_POISEUILLE_STEP_PAST_BOUND",
        "The channel with a step past the diffusion bound",
        "The channel on 8 places across with a step of 0.01 s, above the explicit bound h^2 / (4 nu) = 0.0078 s: the Scene "
        "refuses the step, and the refusal is the run's breakdown.",
        channel_step_past_bound,
        focus="Channel, 8 places across, step past the bound",
        view="systems",
        tier="13a",
    ),
]
