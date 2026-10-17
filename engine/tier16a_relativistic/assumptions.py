"""Tier 16a's engine assumptions, the ones the Klein-Gordon grid brings, in Tier 0's form.

A16a.1 is the leapfrog's stability bound, enforced on the line of its check. A16a.2 is the form
of the field: a complex solution of the free equation, a packet of positive frequency.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier16a_relativistic"
_TESTS = "tests/test_tier16a_klein_gordon.py::"

ASSUMPTIONS = (
    Assumption(
        "A16a.1",
        "The leapfrog step is stable: (c dt/dx)^2 + (omega_C dt/2)^2 <= 1",
        "The time step of the Klein-Gordon leapfrog is refused past the stability bound "
        "(c dt/dx)^2 + (m c^2 dt / 2 hbar)^2 <= 1, which implies c dt <= dx. The first term is the "
        "Courant bound of the massless scheme; the second is the mass term's share.",
        [f"{_PKG}.klein_gordon.check_stability"],
        [
            f"{_TESTS}test_a_step_past_the_stability_bound_is_refused",
            f"{_TESTS}test_a_leapfrog_step_at_half_the_courant_bound_is_accepted",
        ],
    ),
    Assumption(
        "A16a.2",
        "The field is a complex solution of the free Klein-Gordon equation, a packet of positive frequency",
        "The field is complex; the equation is linear with real coefficients, so a complex solution "
        "is a pair of real solutions. The packet's initial rate moves its envelope at the group "
        "velocity c^2 k / omega, correct to first order in the envelope's width; the second-order "
        "error is given as an estimate, and no bound is claimed for it.",
        [f"{_PKG}.klein_gordon.gaussian_packet"],
        [f"{_TESTS}test_the_packet_group_velocity_measured_from_the_run_matches_the_lattice_within_the_estimate"],
    ),
    Assumption(
        "A16a.3",
        "The Dirac packet is resolved by the periodic grid's Nyquist wavenumber",
        "The Dirac equation is solved exactly in each Fourier mode, so the only grid error is "
        "spatial. A Gaussian of width sigma has spectrum exp(-(sigma k)^2); a packet whose spectrum "
        "at the Nyquist wavenumber pi/dx exceeds 1e-8 of its peak is refused.",
        [f"{_PKG}.dirac.check_resolution"],
        [f"tests/test_tier16a_dirac.py::test_a_packet_too_narrow_for_the_grid_is_refused"],
    ),
    Assumption(
        "A16a.4",
        "The step is sharp in one space dimension, and the incident wave has positive energy above the Klein threshold",
        "The potential is a step of height V0 at a grid point. The spinor is continuous across the step, "
        "since the equation is first order. The reflection R = ((1 - kappa)/(1 + kappa))^2 is claimed for "
        "an incident wave of energy E > mc^2 on a step with V0 > E + mc^2. Outside that regime it is refused.",
        [f"{_PKG}.klein.check_klein_regime"],
        ["tests/test_tier16a_klein.py::test_a_step_below_the_klein_threshold_is_refused"],
    ),
)

TIER = "16a"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
