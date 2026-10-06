"""The catalogue of measured datasets, each a module of its own with its full source.

How to add one, and the rules every figure follows: docs/DATA.md.
"""

from simulation.datasets.chaos import CHAOS
from simulation.datasets.constants import GRAVITATION
from simulation.datasets.descents import DESCENTS
from simulation.datasets.pendulums import PENDULUMS

DATASETS = (GRAVITATION, PENDULUMS, CHAOS, DESCENTS)


def find(key):
    """The dataset with this key; KeyError if there is none."""
    for dataset in DATASETS:
        if dataset.key == key:
            return dataset
    raise KeyError(f"no dataset {key!r}")
