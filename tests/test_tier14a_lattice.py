"""Tier 14a's grid as the physics it actually solves (A14a.16): the lattice dispersion E(k) = (hbar^2 / m h^2)(1 - cos kh),
its gap to the continuum, the barrier's transmission for the discrete equation by the exact recursion, and the packet's
width from E(k).

The trigger, in 14a's vocabulary: the Scene's tunnelling run (0.195837) sits 0.0137 above the packet-averaged closed form
of the continuum (0.182170), and the packet's spread (0.002145) does not cover it. The grid's own equation has its own
closed form, which the run should match to its time step.
"""

import math

import pytest

from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS, HBAR
from engine.tier14a_waves_of_matter.lattice import (
    continuum_energy,
    dispersion_gap,
    lattice_energy,
    lattice_packet_transmission,
    lattice_packet_width,
    lattice_transmission,
)

MASS = ELECTRON_MASS.value
ELECTRON_VOLT = 1.602176634e-19
H = 0.1e-9  # the grid's spacing, m
SIGMA0 = 1e-9  # the packet's width, m
TS = 2.0 * MASS * SIGMA0 * SIGMA0 / HBAR.value  # the spreading time, s


def _continuum_transmission(energy, height, width):
    kappa = math.sqrt(2.0 * MASS * (height - energy)) / HBAR.value
    return 1.0 / (1.0 + height * height * math.sinh(kappa * width) ** 2 / (4.0 * energy * (height - energy)))


def test_the_lattice_energy_departs_from_the_continuum_by_kh_squared_over_twelve():
    k = 0.1 / H  # kh = 0.1
    gap = dispersion_gap(k, H)
    assert gap == pytest.approx((0.1) ** 2 / 12.0, rel=1e-2)  # A14a.16: the passage's first term
    assert lattice_energy(k, H, MASS) < continuum_energy(k, MASS)  # the lattice holds less energy at a wave number


def test_an_empty_lattice_transmits_every_wave_and_the_recursion_is_exact_there():
    for kh in (0.05, 0.5, 1.2):
        assert lattice_transmission(kh / H, 0.0, 2, H, MASS) == pytest.approx(1.0, abs=1e-12)


def test_a_thin_lattice_barrier_tends_to_the_continuum_barrier():
    energy = 1.0 * ELECTRON_VOLT
    height = 3.0 * ELECTRON_VOLT
    width = 0.2e-9
    h = 1e-3 * 1e-9  # a thousandth of a nanometre: 200 sites across the barrier
    k = math.sqrt(2.0 * MASS * energy) / HBAR.value
    lattice = lattice_transmission(k, height, round(width / h), h, MASS)
    assert lattice == pytest.approx(_continuum_transmission(energy, height, width), rel=1e-3)  # A14a.16


def test_the_packet_width_from_the_lattice_dispersion_reduces_to_the_closed_form_as_the_spacing_goes_to_zero():
    t = 2.0 * TS
    closed = SIGMA0 * math.sqrt(1.0 + (HBAR.value * t / (2.0 * MASS * SIGMA0 * SIGMA0)) ** 2)
    width, error = lattice_packet_width(SIGMA0, t, 1e-3 * 1e-9, MASS, 400)
    assert width == pytest.approx(closed, rel=1e-6)
    assert error < 1e-9 * closed


def test_at_the_grid_spacing_the_lattice_width_departs_from_the_closed_form_by_a_small_measured_amount():
    t = 2.0 * TS
    closed = SIGMA0 * math.sqrt(1.0 + (HBAR.value * t / (2.0 * MASS * SIGMA0 * SIGMA0)) ** 2)
    width, _ = lattice_packet_width(SIGMA0, t, H, MASS, 400)
    assert width != pytest.approx(closed, rel=1e-9)  # the lattice is not the continuum at h = 0.1 nm
    assert abs(width - closed) / closed < 2e-3  # its gap is of order (kh)^2 with kh about h / 2 sigma_0


def test_the_packet_average_over_the_lattice_is_a_transmission_between_zero_and_one():
    average, error = lattice_packet_transmission(
        math.sqrt(2.0 * MASS * ELECTRON_VOLT) / HBAR.value, SIGMA0, 3.0 * ELECTRON_VOLT, 2, H, MASS, 300
    )
    assert 0.0 < average < 1.0
    assert error < 1e-6
