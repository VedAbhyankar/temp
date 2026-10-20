"""Tier 14a's wave-function presets in the Scene: a free electron packet spreading, and a packet tunnelling through a barrier.

Both are worlds of the wave function (simulation/wave_function.py): a grid of 512 points, an electron's mass, and a
Gaussian packet, stepped by Crank-Nicolson on the scene's clock (A14a.2, A14a.13). Each explainer's numbers are read
from its run by the scene's readings, against the closed forms of engine/tier14a_waves_of_matter and simulation/wave_runs.
The packet's probability at the walls is far below the counted budget, which the Scene checks at the call (A14a.3).
"""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier3_energy.units import JOULE
from engine.tier4_momentum.units import NEWTON_SECOND
from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS, HBAR
from simulation.presets.preset import Preset
from simulation.presets.saved_runs import SavedRun

MASS = ELECTRON_MASS.value  # kg, CODATA 2022 (Tier 11a's record)
HBAR_VALUE = HBAR.value  # J s, exact (A14a.4)
ELECTRON_VOLT_VALUE = 1.602176634e-19  # J, exact by the SI of 2019 (diffraction.ELECTRON_VOLT)
POINTS = 512  # a power of two, for the momentum view (A14a.12)
SPACING = decimal("0.1e-9", METRE)  # dx = 0.1 nm
SPREAD_ORIGIN = decimal("-25.55e-9", METRE)  # x_0: the box runs from -25.6 nm to 25.5 nm, its walls one spacing beyond
SPREAD_WIDTH = decimal("1e-9", METRE)  # sigma_0 = 1 nm
SPREADING_TIME = 2.0 * MASS * (1e-9) ** 2 / HBAR_VALUE  # t_s = 2 m sigma_0^2 / hbar, s (about 17.3 fs)
SPREAD_STEPS = 100  # the step is t_s / 100: E dt / hbar about 0.02 for the packet's kinetic scale (hbar^2 / m sigma_0^2)
SPREAD_HORIZON = 2.0  # the run ends at 2 t_s
TUNNEL_STEPS = 500  # the step is t_s / 500, the step of wave_runs' tunnelling run: the barrier's V dt / hbar is 0.16
TUNNEL_ORIGIN = decimal("-25.65e-9", METRE)  # x_0: nodes at -0.15, -0.05, 0.05, 0.15 nm, so the barrier's edges fall midway
TUNNEL_ENERGY = 1.0 * ELECTRON_VOLT_VALUE  # J, the packet's mean energy (1 eV)
TUNNEL_HEIGHT = 3.0 * ELECTRON_VOLT_VALUE  # J, the barrier's height (3 eV)
TUNNEL_WIDTH = 0.2e-9  # a, m
TUNNEL_START = decimal("-12e-9", METRE)  # the packet's centre at t = 0, m
TUNNEL_PACKET = decimal("1e-9", METRE)  # sigma_0 = 1 nm
TUNNEL_MOMENTUM = math.sqrt(2.0 * MASS * TUNNEL_ENERGY)  # p = hbar k_0 = sqrt(2 m E), kg m/s
TUNNEL_HORIZON = 2.64  # the run ends at 2.64 t_s, after the packet has passed the barrier


def _spreading_time():
    return decimal(f"{SPREADING_TIME:.6e}", SECOND)


def free_packet_spreads(scene):
    """A free electron packet of width 1 nm, at rest at the origin, stepped by t_s / 500 up to 2 t_s."""
    step = decimal(f"{SPREADING_TIME / SPREAD_STEPS:.6e}", SECOND)
    scene.add_wave_function("electron", mass=ELECTRON_MASS, origin=SPREAD_ORIGIN, spacing=SPACING, points=POINTS,
                            step=step)  # A14a.2, A14a.13: the steps of the scene's clock
    scene.start_packet("electron", centre=decimal("0", METRE), width=SPREAD_WIDTH,
                       momentum=decimal("0", NEWTON_SECOND))  # A14a.1: the packet at rest
    scene.set_step_size(step)
    scene.stop_at_time(decimal(f"{SPREAD_HORIZON * SPREADING_TIME:.6e}", SECOND))


def tunnelling_through_a_barrier(scene):
    """A 1 eV electron packet of width 1 nm, moving right from 12 nm left of a 3 eV barrier of 0.2 nm, stepped by t_s / 500."""
    step = decimal(f"{SPREADING_TIME / TUNNEL_STEPS:.6e}", SECOND)
    barrier = decimal("0.1e-9", METRE)  # the barrier's edges are at +- 0.1 nm
    scene.add_wave_function("electron", mass=ELECTRON_MASS, origin=TUNNEL_ORIGIN, spacing=SPACING, points=POINTS,
                            step=step, shape="barrier", low=decimal("-0.1e-9", METRE), high=barrier,
                            height=decimal(f"{TUNNEL_HEIGHT:.10e}", JOULE))  # A14a.15: the barrier, sampled at nodes
    scene.start_packet("electron", centre=TUNNEL_START, width=TUNNEL_PACKET,
                       momentum=decimal(f"{TUNNEL_MOMENTUM:.10e}", NEWTON_SECOND))  # A14a.1
    scene.set_step_size(step)
    scene.stop_at_time(decimal(f"{TUNNEL_HORIZON * SPREADING_TIME:.6e}", SECOND))


def _preset(key, name, description, build, saved=None):
    return Preset(key, name, description, build, focus=None, view="systems", tier="14a", saved=saved)


# The tunnelling run is saved (decision 6): about six minutes, over the two-minute limit. Stop at 2.64 t_s, readings
# kept at t_s and 2 t_s; the seed is set before the build (the run draws no random number).
TUNNEL_STOP = f"{TUNNEL_HORIZON * SPREADING_TIME:.6e}"
TUNNEL_RUN = SavedRun(TUNNEL_STOP, moments=(f"{SPREADING_TIME:.6e}", f"{2.0 * SPREADING_TIME:.6e}"))


TIER14A_SCENE_PRESETS = [
    _preset("WAVE_PACKET_SPREADS", "A wave packet in the scene spreads as the square root of 1 + (t/t_s)^2",
            "A free electron packet of 1 nm at rest, in the scene's own wave function: its width at each time against "
            "sigma_0 sqrt(1 + (t/t_s)^2), each reading with the norm's range.",
            free_packet_spreads),
    _preset("TUNNELLING_THROUGH_A_BARRIER", "A wave packet tunnels through a 3 eV barrier: the transmitted share",
            "A 1 eV electron packet meets a 3 eV barrier of 0.2 nm in the scene: the share that passes, against the "
            "plane wave's closed form, with the packet's spread of energies carried as the model error.",
            tunnelling_through_a_barrier, saved=TUNNEL_RUN),
]
