"""Tier 18a's expanding-universe preset: a grid of comoving galaxies in Planck's flat universe, run from z = 3 to today.

The observer is the galaxy at the grid's corner. Each galaxy's proper position is a(t) times its comoving position, so
the grid grows, and the readings give each galaxy's proper distance, its recession speed and the light it emits.
The scene's clock starts at z = 3 (cosmic time t(z = 3)) and stops at today's age. The deceleration turns to
acceleration at the redshift where q = 0, which the run marks as an event. Engine: engine/tier18a_cosmology/expansion.py.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity
from engine.tier18a_cosmology.expansion import acceleration_onset_redshift, cosmic_time
from engine.tier18a_cosmology.friedmann import age
from engine.tier18a_cosmology.units import JULIAN_YEAR_S, MEGAPARSEC_M
from engine.tier1_vectors.vector import Vector2
from simulation.presets.preset import Preset

H0 = 67.36  # km/s/Mpc, Planck 2018 (Aghanim et al. 2020, Table 2)
OMEGA_M = 0.3153
OMEGA_R = 9.1e-5  # photons and three massless neutrinos (docs/tier_notes/tier18a.md)
OMEGA_L = 1.0 - OMEGA_M - OMEGA_R  # flat: the four densities sum to one (A18.1)
START_Z = 3.0
SPACING = 250.0  # Mpc, the comoving spacing of the grid
GRID = 4  # galaxies per side
STEPS = 400  # the run is cut into 400 steps (the readings are exact at every step)
ARGS = (H0, OMEGA_M, OMEGA_L, OMEGA_R)
SECONDS_PER_GYR_VALUE = 1.0e9 * JULIAN_YEAR_S  # the scene's clock is in seconds; the readings are in Gyr


def start_time_gyr():
    """Cosmic time at z = 3: the scene's clock reads zero here."""
    return cosmic_time(1.0 / (1.0 + START_Z), *ARGS)


def duration_gyr():
    """From z = 3 to today: the age less the start time."""
    return age(*ARGS) - start_time_gyr()


def turnover_time_gyr():
    """Scene time at which q = 0: the cosmic time at the redshift of the onset, less the start."""
    z = acceleration_onset_redshift(OMEGA_M, OMEGA_L, OMEGA_R)
    return cosmic_time(1.0 / (1.0 + z), *ARGS) - start_time_gyr()


def _at(x_mpc, y_mpc):
    return Vector2(Quantity(x_mpc * MEGAPARSEC_M, METRE), Quantity(y_mpc * MEGAPARSEC_M, METRE))


def expanding_universe(scene):
    """The grid of comoving galaxies, the universe, the turnover event, and the run from z = 3 to today."""
    scene.set_axes(2)
    scene.add_universe("Planck", H0, OMEGA_M, OMEGA_L, OMEGA_R, start_redshift=START_Z)
    for i in range(GRID):
        for j in range(GRID):
            scene.add_comoving_galaxy(f"Galaxy {i},{j}", _at(i * SPACING, j * SPACING))
    scene.add_event(
        "Deceleration turns to acceleration",
        Quantity(turnover_time_gyr() * SECONDS_PER_GYR_VALUE, SECOND),
        _at(0.0, 0.0),
    )
    scene.set_step_size(Quantity(duration_gyr() * SECONDS_PER_GYR_VALUE / STEPS, SECOND))
    scene.stop_at_time(Quantity(duration_gyr() * SECONDS_PER_GYR_VALUE, SECOND))


TIER18A_EXPANSION_PRESETS = [
    Preset(
        "EXPANDING_UNIVERSE",
        "The expanding universe: a grid of comoving galaxies from z = 3 to today, and the turn to acceleration",
        "Planck's flat universe, a 4 by 4 grid of galaxies 250 Mpc apart in comoving units, seen from the corner; "
        "run from z = 3 to today, with the deceleration's turn to acceleration marked.",
        expanding_universe,
        focus=None,
        view="plane",
        tier="18a",
    )
]
