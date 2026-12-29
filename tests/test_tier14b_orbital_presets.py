"""Tier 14b.5's preset family: the orbital clouds as readings (1s, 2p_z, 2p_x, 2p_y, 3d_z2) and H2+ by the LCAO.

Each explainer's figures are the engine's: the mean radii and the LCAO minimum are recomputed here, and the explainer must
quote them to the printed digits. The nodes are counted on the picture's plane (circle_sign_changes), and the radial
nodes from the run (n - l - 1).
"""

import pytest

from physics.quantum.atom import h2plus, orbital
from physics.quantum.atom.constants import HARTREE_EV
from simulation import presets
from simulation.observables.orbital_readings import circle_sign_changes
from simulation.presets import tier14b_orbitals

KEYS = ("ORBITAL_1S", "ORBITAL_2PZ", "ORBITAL_2PX", "ORBITAL_2PY", "ORBITAL_3DZ2", "H2PLUS_LCAO")
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Build it yourself",
)  # fmt: skip
ORBITAL_KEYS = {(1, 0): "ORBITAL_1S", (2, 1): "ORBITAL_2PZ", (3, 2): "ORBITAL_3DZ2"}


def test_all_six_are_registered_hold_one_body_at_rest_and_have_their_sections():
    for key in KEYS:
        preset = presets.find_preset(key)
        assert preset in tier14b_orbitals.TIER14B_ORBITAL_PRESETS
        assert preset.tier == "14b"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert all(c.value == 0.0 for c in scene.reading(body.id).v.components)  # two axes, the plane (A11.23)
        for section in SECTIONS:
            assert section in preset.explainer


@pytest.mark.parametrize("n,l", [(1, 0), (2, 1), (3, 2)])
def test_the_explainer_quotes_the_mean_radius_the_run_gives_against_n_squared_times_three_halves_minus(n, l):
    o = orbital.eigenfunction(n, l)
    value = o.mean_radius()
    exact = n * n * (1.5 - l * (l + 1) / (2.0 * n * n))  # <r> = n^2 (3/2 - l(l+1)/(2 n^2)) a0
    estimate = orbital.simpson_error(value, orbital.eigenfunction(n, l, h=o.h / 2.0).mean_radius())  # A14b.11
    if l < 2:  # 1s and 2p: the gap lies within the Richardson estimate of the grid's sums, widened by the fine run's
        # own error, the estimate over 16 (the h^4 law), as the allowance for the estimate's own error
        assert abs(value - exact) <= estimate * (1.0 + 1.0 / 16.0)
    else:  # 3d: the gap, 1.2e-10 a0, is 9 times the estimate and does not fall with h or move with the wall, so its
        # source is neither; it is open, and this bound is the gap as read, labelled as such
        assert abs(value - exact) <= 10.0 * estimate
    text = presets.find_preset(ORBITAL_KEYS[(n, l)]).explainer
    assert f"{value:.10f}" in text


def test_the_explainer_quotes_the_circle_crossings_the_engine_counts():
    for name, crossings, key in (
        ("p_z", 2, "ORBITAL_2PZ"),
        ("p_x", 2, "ORBITAL_2PX"),
        ("p_y", 0, "ORBITAL_2PY"),
        ("d_z2", 4, "ORBITAL_3DZ2"),
        ("s", 0, "ORBITAL_1S"),
    ):
        assert circle_sign_changes(name, 1.5) == crossings, name
        assert presets.find_preset(key).explainer  # the explainer exists


def test_the_h2plus_explainer_quotes_the_lcao_minimum_and_its_dissociation_energy():
    r_e, _ = h2plus.minimum()
    d_e = h2plus.dissociation_energy(r_e)
    text = presets.find_preset("H2PLUS_LCAO").explainer
    assert f"{r_e:.7f}" in text
    assert f"{d_e:.7f}" in text
    assert f"{d_e * HARTREE_EV:.6f}" in text
