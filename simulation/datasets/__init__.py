"""The catalogue of measured datasets, each a module of its own with its full source.

How to add one, and the rules every figure follows: docs/DATA.md.
"""

from simulation.datasets.ball_limits import BALL_LIMITS
from simulation.datasets.bounces import BOUNCES
from simulation.datasets.alternate_laws import ALTERNATE_LAWS
from simulation.datasets.antimatter import ANTIMATTER
from simulation.datasets.brownian import BROWNIAN
from simulation.datasets.carbon_dioxide import CARBON_DIOXIDE
from simulation.datasets.casimir import CASIMIR
from simulation.datasets.cavendish import CAVENDISH
from simulation.datasets.cavity_ghia import GHIA_1982
from simulation.datasets.firas import FIRAS
from simulation.datasets.sirius_b import SIRIUS_B
from simulation.datasets.chaos import CHAOS
from simulation.datasets.collisions import COLLISIONS
from simulation.datasets.constants import GRAVITATION
from simulation.datasets.density import DENSITY
from simulation.datasets.descents import DESCENTS
from simulation.datasets.charges_history import COULOMB_BALANCE, GEIGER_MARSDEN, MILLIKAN_DROP
from simulation.datasets.electron import ELECTRON
from simulation.datasets.electron_waves import DAVISSON_GERMER_1927, TONOMURA_1989
from simulation.datasets.hydrogen_lines import BALMER_AIR, HYDROGEN_LEVELS
from simulation.datasets.electron_anomaly import ELECTRON_ANOMALY
from simulation.datasets.electrostatics import INVERSE_SQUARE
from simulation.datasets.friction import FRICTION
from simulation.datasets.coulomb_repose import COULOMB_REPOSE
from simulation.datasets.galileo import GALILEO
from simulation.datasets.goddard import GODDARD_1926
from simulation.datasets.joule import JOULE
from simulation.datasets.patriot import PATRIOT
from simulation.datasets.mars_climate_orbiter import MARS_CLIMATE_ORBITER
from simulation.datasets.gravity_speed import GRAVITY_SPEED
from simulation.datasets.engines import ENGINES
from simulation.datasets.falling import FALLING
from simulation.datasets.foucault_1851 import FOUCAULT_1851
from simulation.datasets.induction import INDUCTION
from simulation.datasets.ising import ISING
from simulation.datasets.bell_tests import BELL_TESTS
from simulation.datasets.light_speed import LIGHT_SPEED, LIGHT_SPEED_APPARATUS
from simulation.datasets.miller_kusch import MILLER_KUSCH
from simulation.datasets.neptune import NEPTUNE
from simulation.datasets.optics import OPTICS
from simulation.datasets.moon_gravity import LUNAR_GRAVITY
from simulation.datasets.moon_test import NEWTON_MOON, PROP_IV
from simulation.datasets.schiehallion import SCHIEHALLION
from simulation.datasets.oscillators import OSCILLATORS
from simulation.datasets.particles import PARTICLES
from simulation.datasets.planets import ORBITS
from simulation.datasets.pendulums import PENDULUMS
from simulation.datasets.predictions import MERCURY, PREDICTIONS
from simulation.datasets.gravity_clocks import GRAVITY_CLOCKS
from simulation.datasets.relativity import RELATIVITY
from simulation.datasets.roemer import ROEMER
from simulation.datasets.tycho import TYCHO_MARS
from simulation.datasets.moons import GALILEAN_MOONS
from simulation.datasets.galileo_moons import GALILEOS_MOONS
from simulation.datasets.earth_shape import EARTH_SHAPE
from simulation.datasets.seconds_pendulum import KATER
from simulation.datasets.third_law import THIRD_LAW
from simulation.datasets.thermal import THERMAL
from simulation.datasets.tides import TIDES
from simulation.datasets.gw150914 import GW150914
from simulation.datasets.hulse_taylor import HULSE_TAYLOR
from simulation.datasets.trojans import TROJANS
from simulation.datasets.transport import TRANSPORT
from simulation.datasets.sound import ARGON_SOUND, SOUND
from simulation.datasets.st_pauls import ST_PAULS
from simulation.datasets.sound_history import SOUND_HISTORY
from simulation.datasets.rotation_in_space import ROTATION_IN_SPACE
from simulation.datasets.ice_restitution import ICE_RESTITUTION
from simulation.datasets.nuclei import NUCLEI
from simulation.datasets.alpha_decay import ALPHA_DECAY
from simulation.datasets.mercury_perihelion import MERCURY_PERIHELION
from simulation.datasets.light_deflection import SUN_BENDS_LIGHT_DATA
from simulation.datasets.shapiro_delay import SHAPIRO_DELAY_DATA

DATASETS = (
    GRAVITATION,
    FALLING,
    COLLISIONS,
    GALILEO,
    JOULE,
    PATRIOT,
    MARS_CLIMATE_ORBITER,
    GODDARD_1926,
    ORBITS,
    DENSITY,
    KATER,
    LUNAR_GRAVITY,
    NEWTON_MOON,
    PROP_IV,
    SCHIEHALLION,
    BOUNCES,
    BALL_LIMITS,
    PENDULUMS,
    FOUCAULT_1851,
    THIRD_LAW,
    ROEMER,
    TYCHO_MARS,
    GALILEAN_MOONS,
    GALILEOS_MOONS,
    EARTH_SHAPE,
    ROTATION_IN_SPACE,
    ICE_RESTITUTION,
    NUCLEI,
    ALPHA_DECAY,
    MERCURY_PERIHELION,
    SUN_BENDS_LIGHT_DATA,
    SHAPIRO_DELAY_DATA,
    CHAOS,
    DESCENTS,
    PARTICLES,
    RELATIVITY,
    GRAVITY_CLOCKS,
    SOUND,
    ARGON_SOUND,
    SOUND_HISTORY,
    OSCILLATORS,
    INVERSE_SQUARE,
    ELECTRON,
    BALMER_AIR,
    HYDROGEN_LEVELS,
    ELECTRON_ANOMALY,
    GEIGER_MARSDEN,
    COULOMB_BALANCE,
    MILLIKAN_DROP,
    ST_PAULS,
    INDUCTION,
    LIGHT_SPEED,
    LIGHT_SPEED_APPARATUS,
    GRAVITY_SPEED,
    OPTICS,
    FRICTION,
    COULOMB_REPOSE,
    THERMAL,
    MILLER_KUSCH,
    ISING,
    BELL_TESTS,
    ENGINES,
    CARBON_DIOXIDE,
    ANTIMATTER,
    ALTERNATE_LAWS,
    TROJANS,
    BROWNIAN,
    TRANSPORT,
    PREDICTIONS,
    CAVENDISH,
    FIRAS,
    SIRIUS_B,
    MERCURY,
    NEPTUNE,
    TIDES,
    GHIA_1982,
    DAVISSON_GERMER_1927,
    TONOMURA_1989,
    HULSE_TAYLOR,
    GW150914,
    CASIMIR,
)


def find(key):
    """The dataset with this key; KeyError if there is none."""
    for dataset in DATASETS:
        if dataset.key == key:
            return dataset
    raise KeyError(f"no dataset {key!r}")
