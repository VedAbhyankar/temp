"""Tier 12: transport. The coefficients reduce to Chapman and Cowling's in space and Gass's in
a plane; the free path cancels the density in the viscosity; heat crosses a gas from the hot
wall to the cold; Maxwell's air has one viscosity at every pressure.
"""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.thermodynamics import fluctuations, transport
from physics.thermodynamics.units import BOLTZMANN, KELVIN
from simulation.epistemic import data
from simulation.observables import gas_readings, transport_readings
from simulation.datasets.transport import TRANSPORT, pressure_ratio
from simulation.presets.tier12_transport import _maxwell_evidence
from simulation.scene import Scene

K = BOLTZMANN.value
M, S, T = 6.6335e-26, 0.34e-9, 300.0


def test_the_coefficients_are_chapman_and_cowlings_in_space_and_gasss_in_a_plane():
    root = math.sqrt
    assert transport.viscosity(3, M, T, S, K) == pytest.approx(
        5 / (16 * S**2) * root(M * K * T / math.pi), rel=1e-14)  # fmt: skip
    assert transport.conductivity(3, M, T, S, K) == pytest.approx(
        75 * K / (64 * S**2) * root(K * T / (math.pi * M)), rel=1e-14)  # fmt: skip
    assert transport.self_diffusion(3, 1e25, M, T, S, K) == pytest.approx(
        3 / (8 * 1e25 * S**2) * root(K * T / (math.pi * M)), rel=1e-14)  # fmt: skip
    assert transport.viscosity(2, M, T, S, K) == pytest.approx(
        1 / (2 * S) * root(M * K * T / math.pi), rel=1e-14)  # fmt: skip
    kappa = transport.conductivity(2, M, T, S, K)
    assert kappa == pytest.approx(2 * K / S * root(K * T / (math.pi * M)), rel=1e-14)
    assert kappa == pytest.approx(1.145e-11, rel=1e-3)  # by hand: 8.121e-14 W/K x 141.0
    for axes in (2, 3):  # Prandtl's number c_p eta / (m kappa) = (d - 1)/d
        c_p = (axes + 2) / 2 * K
        prandtl = c_p * transport.viscosity(axes, M, T, S, K) / (M * transport.conductivity(
            axes, M, T, S, K))  # fmt: skip
        assert prandtl == pytest.approx((axes - 1) / axes, rel=1e-14)
    with pytest.raises(ValueError):
        transport.viscosity(4, M, T, S, K)  # A12.91
    with pytest.raises(ValueError):
        transport.model_error(0.05)  # A12.91: too dense for the dilute theory


def test_the_free_path_cancels_the_density_in_the_viscosity():
    for axes in (2, 3):
        thin = transport.elementary_viscosity(axes, 1e16, M, T, S, K)
        thick = transport.elementary_viscosity(axes, 6e17, M, T, S, K)
        assert thick == pytest.approx(thin, rel=1e-14)
    # Maxwell's air: one viscosity from 0.54 to 29.3 inches of mercury
    rows = [data.compare(theory, value, found) for theory, value, found in _maxwell_evidence(None)]
    assert [r.verdict for r in rows] == ["agrees", "disagrees"]
    assert pressure_ratio() == pytest.approx(54.58, rel=1e-3)
    change = TRANSPORT["relative change of air's viscosity from 0.54 to 29.3 inches of mercury"]
    assert change.value.value == pytest.approx(-0.012) and change.sigma.value == pytest.approx(
        0.008
    )


def test_the_count_in_half_a_box_wanders_by_the_compressibility():
    # By hand at eta = 0.25 in a plane: d(eta Z)/d eta = (1 + 3 eta^2/8)/(1 - eta)^2
    # + 2 (eta + eta^3/8)/(1 - eta)^3 = 1.819444 + 1.194444 = 3.013889, S(0) = 0.331797.
    assert fluctuations.structure_factor(2, 0.25) == pytest.approx(0.331797, rel=1e-6)
    assert fluctuations.structure_factor(3, 0.0) == pytest.approx(1.0, rel=1e-9)
    assert fluctuations.part_variance(400, 0.5, 2, 0.0) == pytest.approx(100.0, rel=1e-9)
    with pytest.raises(ValueError):
        fluctuations.structure_factor(2, 0.6)  # A12.93: past freezing
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("20e-12", SECOND))
    side = decimal("42.6e-9", METRE)
    scene.add_gas("g", 400, Vector(side, side), decimal("273.15", KELVIN),
                  decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=4,
                  settle=decimal("0.1e-9", SECOND))  # fmt: skip
    scene.set_gas_snapshots("g", decimal("20e-12", SECOND))
    for _ in range(50):
        scene.step()
    row = gas_readings.half_count(scene, "g")
    assert row["snapshots"] == 44 and 150 < row["mean"] < 250  # every 20 ps after the settling
    # A12.93: the prediction spans the whole box's packing, 0.0200, and the reachable box's,
    # 0.0203: S(0) = 0.9226 and 0.9213, so 100 S(0) lies within 92.13 to 92.26, plus 3 percent
    assert row["predicted"] == pytest.approx(92.195, abs=0.01)
    assert 0.0013 * 100 / 2 + 0.03 * 92.26 == pytest.approx(row["radius"], abs=0.01)


def test_heat_crosses_a_gas_from_the_hot_wall_to_the_cold():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("50e-12", SECOND))
    scene.add_gas("g", 165, Vector(decimal("150e-9", METRE), decimal("20e-9", METRE)),
                  decimal("300", KELVIN), decimal("6.6335e-26", KILOGRAM),
                  decimal("0.34e-9", METRE), seed=2, settle=decimal("0.5e-9", SECOND))  # fmt: skip
    scene.set_gas_wall("g", "left wall", "thermal", decimal("450", KELVIN))
    scene.set_gas_wall("g", "right wall", "thermal", decimal("150", KELVIN))
    scene.set_gas_snapshots("g", decimal("50e-12", SECOND))
    for _ in range(40):
        scene.step()
    heat = scene.gas("g").engine.wall_heat
    assert heat["left wall"] > 0.0 > heat["right wall"]
    assert heat["top wall"] == heat["bottom wall"] == 0.0  # specular walls give no heat
    row = transport_readings.conduction(scene, "g", "left wall", "right wall", 300.0)
    assert row["averages"]["flux"][0] > 0.0
    # item 106: the printed bound is carried as that bound, relative, labelled; no sigma read from it
    (label, carried), = scene.model_errors().items()
    assert carried.size.dimension == DIMENSIONLESS and "relative" in label
    assert carried.size.value == row["model error"] and "no sigma" in carried.source
    slabs = row["slabs"]
    assert slabs[0]["temperature"] > slabs[-1]["temperature"]
    assert not slabs[0]["interior"] and not slabs[-1]["interior"]  # A12.92: Knudsen's jump
    scene.reset()  # the walls set apart survive a reset
    assert scene.gas("g").engine.plane("left wall").temperature == 450.0
