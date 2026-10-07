"""The catalogue of measured datasets, each a module of its own with its full source.

How to add one, and the rules every figure follows: docs/DATA.md.
"""

from simulation.datasets.brownian import BROWNIAN
from simulation.datasets.carbon_dioxide import CARBON_DIOXIDE
from simulation.datasets.chaos import CHAOS
from simulation.datasets.collisions import COLLISIONS
from simulation.datasets.constants import GRAVITATION
from simulation.datasets.descents import DESCENTS
from simulation.datasets.electron import ELECTRON
from simulation.datasets.electrostatics import INVERSE_SQUARE
from simulation.datasets.friction import FRICTION
from simulation.datasets.galileo import GALILEO
from simulation.datasets.gravity_speed import GRAVITY_SPEED
from simulation.datasets.engines import ENGINES
from simulation.datasets.falling import FALLING
from simulation.datasets.foucault_1851 import FOUCAULT_1851
from simulation.datasets.induction import INDUCTION
from simulation.datasets.ising import ISING
from simulation.datasets.light_speed import LIGHT_SPEED, LIGHT_SPEED_APPARATUS
from simulation.datasets.optics import OPTICS
from simulation.datasets.oscillators import OSCILLATORS
from simulation.datasets.particles import PARTICLES
from simulation.datasets.pendulums import PENDULUMS
from simulation.datasets.planets import THIRD_LAW
from simulation.datasets.relativity import RELATIVITY
from simulation.datasets.roemer import ROEMER
from simulation.datasets.tycho import TYCHO_MARS
from simulation.datasets.moons import GALILEAN_MOONS
from simulation.datasets.earth_shape import EARTH_SHAPE
from simulation.datasets.thermal import THERMAL
from simulation.datasets.trojans import TROJANS
from simulation.datasets.transport import TRANSPORT
from simulation.datasets.sound import SOUND

DATASETS = (
    GRAVITATION,
    FALLING,
    COLLISIONS,
    GALILEO,
    PENDULUMS,
    FOUCAULT_1851,
    THIRD_LAW,
    ROEMER,
    TYCHO_MARS,
    GALILEAN_MOONS,
    EARTH_SHAPE,
    CHAOS,
    DESCENTS,
    PARTICLES,
    RELATIVITY,
    SOUND,
    OSCILLATORS,
    INVERSE_SQUARE,
    ELECTRON,
    INDUCTION,
    LIGHT_SPEED,
    LIGHT_SPEED_APPARATUS,
    GRAVITY_SPEED,
    OPTICS,
    FRICTION,
    THERMAL,
    ISING,
    ENGINES,
    CARBON_DIOXIDE,
    TROJANS,
    BROWNIAN,
    TRANSPORT,
)


def find(key):
    """The dataset with this key; KeyError if there is none."""
    for dataset in DATASETS:
        if dataset.key == key:
            return dataset
    raise KeyError(f"no dataset {key!r}")
