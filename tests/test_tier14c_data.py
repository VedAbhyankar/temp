"""Tier 14c: the measured CHSH figure, set beside the quantum and the local predictions.

The figure is the record in simulation/datasets/bell_tests.py, with its source: Hensen, Bernien
et al., Nature 526, 682 (2015), S = 2.42 +- 0.20 from 245 trials. The tests read the record and
hold no literal figure of the experiment.

Aspect, Grangier and Roger, Phys. Rev. Lett. 49, 91 (1982) is not in the record: its APS page is
refused from this sandbox (HTTP 403) and no figure was read from it.
"""

import math

from simulation.datasets import find

CHSH_QUANTUM = 2.0 * math.sqrt(2.0)  # Tsirelson's bound, the singlet's value at the standard angles
CHSH_LOCAL_BOUND = 2.0  # the bound every local hidden-variable model keeps to


def _chsh():
    return find("BELL_TESTS")["CHSH S, electron spins 1.3 km apart (Hensen et al., 2015)"]


def test_the_record_holds_the_figure_as_printed_with_its_uncertainty():
    measurement = _chsh()
    assert math.isclose(measurement.value.value, 2.42)
    assert math.isclose(measurement.sigma.value, 0.20)


def test_the_hensen_figure_agrees_with_the_quantum_value_within_three_sigma():
    measurement = _chsh()
    separation = (CHSH_QUANTUM - measurement.value.value) / measurement.sigma.value
    assert abs(separation) < 3.0


def test_the_hensen_figure_lies_above_the_local_bound_at_about_two_sigma():
    measurement = _chsh()
    separation = (measurement.value.value - CHSH_LOCAL_BOUND) / measurement.sigma.value
    assert 2.0 < separation < 3.0  # above the bound at 2.1 sigma; the paper's own p = 0.039 is its test
