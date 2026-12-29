"""Tier 18a's expanding-universe presets: a grid of comoving galaxies from z = 3 to today, in four flat universes.

The observer is the galaxy at the grid's corner. Each galaxy is a body on a prescribed path whose position is a(t)
times its comoving position, so the grid grows and the sandbox draws it. The scene's clock starts at z = 3 (cosmic
time t(z = 3)) and stops at today's age. Where q = 0 is reached, the run marks the deceleration's turn to
acceleration as an event; a universe that never accelerates has no such event. Engine: physics/cosmology/expansion/expansion.py.
"""

from mathematics.core.quantity import METRE, SECOND, Quantity
from physics.cosmology.expansion.expansion import acceleration_onset_redshift, cosmic_time
from physics.cosmology.expansion.friedmann import age
from physics.cosmology.expansion.units import JULIAN_YEAR_S, MEGAPARSEC_M
from mathematics.geometry.vector import Vector2
from simulation.presets.preset import Preset

H0 = 67.36  # km/s/Mpc, Planck 2018 (Aghanim et al. 2020, Table 2); the same H0 in every universe here
OMEGA_R = 9.1e-5  # photons and three massless neutrinos (docs/notes/tier_notes/tier18a.md)
PLANCK = (0.3153, 1.0 - 0.3153 - OMEGA_R, OMEGA_R)  # (Omega_m, Omega_Lambda, Omega_r): flat (A18.1)
EINSTEIN_DE_SITTER = (1.0, 0.0, 0.0)  # matter only: decelerating for ever
LAMBDA_HALF = (0.5, 0.5, 0.0)  # Omega_Lambda = 0.5, flat
LAMBDA_NINETY = (0.1, 0.9, 0.0)  # Omega_Lambda = 0.9, flat
OMEGA_M, OMEGA_L = PLANCK[0], PLANCK[1]
START_Z = 3.0
SPACING = 250.0  # Mpc, the comoving spacing of the grid
GRID = 4  # galaxies per side
STEPS = 400  # the run is cut into 400 steps (the readings are exact at every step)
ARGS = (H0,) + PLANCK
SECONDS_PER_GYR_VALUE = 1.0e9 * JULIAN_YEAR_S  # the scene's clock is in seconds; the readings are in Gyr


def _args(model):
    return (H0,) + model


def _start_gyr(args):
    """Cosmic time at z = 3: the scene's clock reads zero here."""
    return cosmic_time(1.0 / (1.0 + START_Z), *args)


def _duration_gyr(args):
    """From z = 3 to today: the age less the start time."""
    return age(*args) - _start_gyr(args)


def _turnover_gyr(args):
    """Scene time at which q = 0, or None where the universe never accelerates."""
    try:
        z = acceleration_onset_redshift(args[1], args[2], args[3])
    except ValueError:
        return None
    return cosmic_time(1.0 / (1.0 + z), *args) - _start_gyr(args)


def start_time_gyr():
    return _start_gyr(ARGS)


def duration_gyr():
    return _duration_gyr(ARGS)


def turnover_time_gyr():
    return _turnover_gyr(ARGS)


def _at(x_mpc, y_mpc):
    return Vector2(Quantity(x_mpc * MEGAPARSEC_M, METRE), Quantity(y_mpc * MEGAPARSEC_M, METRE))


def _builder(model, name):
    """The build function of one universe: its galaxies, its turnover event if it has one, and the run."""
    args = _args(model)

    def build(scene):
        scene.set_axes(2)
        scene.add_universe(name, H0, model[0], model[1], model[2], start_redshift=START_Z)
        for i in range(GRID):
            for j in range(GRID):
                scene.add_comoving_galaxy(f"Galaxy {i},{j}", _at(i * SPACING, j * SPACING))
        turn = _turnover_gyr(args)
        if turn is not None:
            scene.add_event(
                "Deceleration turns to acceleration", Quantity(turn * SECONDS_PER_GYR_VALUE, SECOND), _at(0.0, 0.0)
            )
        scene.set_step_size(Quantity(_duration_gyr(args) * SECONDS_PER_GYR_VALUE / STEPS, SECOND))
        scene.stop_at_time(Quantity(_duration_gyr(args) * SECONDS_PER_GYR_VALUE, SECOND))

    return build


expanding_universe = _builder(PLANCK, "Planck")


def _preset(key, name, description, model, label):
    return Preset(
        key,
        name,
        description,
        _builder(model, label),
        focus=None,
        view="plane",
        tier="18a",
    )


TIER18A_EXPANSION_PRESETS = [
    _preset(
        "EXPANDING_UNIVERSE",
        "The expanding universe: a grid of comoving galaxies from z = 3 to today, and the turn to acceleration",
        "Planck's flat universe, a 4 by 4 grid of galaxies 250 Mpc apart in comoving units, seen from the corner; "
        "run from z = 3 to today, with the deceleration's turn to acceleration marked.",
        PLANCK,
        "Planck",
    ),
    _preset(
        "EXPANDING_EINSTEIN_DE_SITTER",
        "The expanding universe without Lambda: Einstein–de Sitter decelerates for ever",
        "The same grid in a matter-only flat universe (Omega_m = 1) from z = 3 to today: no turn to acceleration, "
        "and a younger universe.",
        EINSTEIN_DE_SITTER,
        "Einstein–de Sitter",
    ),
    _preset(
        "EXPANDING_LAMBDA_HALF",
        "The expanding universe with Omega_Lambda = 0.5: the turn comes at z = 0.26",
        "The same grid in a flat universe with Omega_m = Omega_Lambda = 0.5, from z = 3 to today.",
        LAMBDA_HALF,
        "Lambda 0.5",
    ),
    _preset(
        "EXPANDING_LAMBDA_NINETY",
        "The expanding universe with Omega_Lambda = 0.9: the turn comes at z = 1.62",
        "The same grid in a flat universe with Omega_m = 0.1 and Omega_Lambda = 0.9, from z = 3 to today.",
        LAMBDA_NINETY,
        "Lambda 0.9",
    ),
]
