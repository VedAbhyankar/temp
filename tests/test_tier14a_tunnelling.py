"""Tier 14a's tunnelling run: a Gaussian electron packet of mean energy 1 eV meets a rectangular
barrier of height 3 eV and width 0.2 nm. Its transmitted probability, read to the right of the
barrier after the packet has passed, agrees with the packet-averaged closed form within the
declared error (A14a.2, A14a.3).

The plane-wave closed form at the mean energy is not the packet's value: the packet's spread of
energies averages it, and the test uses the average over the packet's momentum distribution.
"""

from simulation.mechanics.wave_runs import tunnelling_barrier


def test_a_packet_tunnels_through_a_barrier_at_the_packet_averaged_transmission():
    result = tunnelling_barrier()
    assert result["agrees"], result
    assert abs(result["transmitted"] - result["closed_averaged"]) <= result["declared_error"]
    assert result["norm_drift"] < 1e-11  # the norm is kept to rounding over 2640 steps
