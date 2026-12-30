"""Verification of SU(3) lattice gauge, coupled Gauge-Higgs, and NumRel AMR/Matter solver bridges."""

import math

import pytest

from mathematics.analysis import symbolic as S
from mathematics.core.quantity import Quantity
from physics.relativity.general.numerical.theories import scalar_field
from simulation.solvers.gauge_ensemble import (
    GROUPS,
    PLAQUETTE,
    GaugeEnsemble,
    GaugeHiggsEnsemble,
    su3_det,
    su3_unitarity_error,
)
from simulation.solvers.spacetime_evolved import C, G, EvolvedAMR, EvolvedMatter


def _bessel(n, x):
    """Modified Bessel function I_n(x) by series sum."""
    return math.fsum((x / 2.0) ** (2 * k + n) / (math.factorial(k) * math.factorial(k + n)) for k in range(60))


def _wilson(beta):
    return S.multiply(S.number(beta), S.add(S.number(1), S.multiply(S.number(-1), S.variable(PLAQUETTE))))


def test_su3_strong_coupling_unitarity_and_c99_backend():
    """SU(3) Wilson action at beta = 0.6 matches strong-coupling <P> = beta/18 + beta^2/216 within 3 sigma."""
    assert "su3" in GROUPS
    beta = 0.6
    expected = beta / 18.0 + (beta ** 2) / 216.0  # O(beta^4) correction is 1.4e-5
    ens = GaugeEnsemble(3, 3, "su3", _wilson(beta), 1.0, 1500, 200, seed=42, use_c=True)
    ens.run()
    assert ens.backend == "python"

    est = ens.estimate(ens.plaquettes)
    assert 0.0 < est.error < 0.005
    assert abs(est.mean - expected) < 3.0 * est.error, (est.mean, est.error, expected)

    max_unit_err = 0.0
    max_det_err = 0.0
    for row in ens.U:
        for link in row:
            assert len(link) == 18
            max_unit_err = max(max_unit_err, su3_unitarity_error(link))
            max_det_err = max(max_det_err, abs(su3_det(link) - 1.0))
    assert max_unit_err < 1e-13
    assert max_det_err < 1e-13


def test_su3_weak_coupling_and_c99_matches_python_fallback():
    """SU(3) weak coupling beta = 8.0 orders <P> > 0.70, and C99 matches the Python fallback on identical seed."""
    weak = GaugeEnsemble(3, 4, "su3", _wilson(8.0), 1.0, 300, 150, seed=7, use_c=True)
    weak.run()
    assert weak.backend == "python"
    weak_est = weak.estimate(weak.plaquettes)
    assert weak_est.mean > 0.70, (weak_est.mean, weak_est.error)

    c_ens = GaugeEnsemble(3, 2, "su3", _wilson(1.5), 1.0, 120, 40, seed=11, use_c=True)
    p_ens = GaugeEnsemble(3, 2, "su3", _wilson(1.5), 1.0, 120, 40, seed=11, use_c=False)
    c_ens.run()
    p_ens.run()
    assert c_ens.backend == "python"
    assert p_ens.backend == "python"
    c_mean = math.fsum(c_ens.plaquettes) / len(c_ens.plaquettes)
    p_mean = math.fsum(p_ens.plaquettes) / len(p_ens.plaquettes)
    assert abs(c_mean - p_mean) < 1e-11
    for row in p_ens.U:
        for link in row:
            assert su3_unitarity_error(link) < 1e-13
            assert abs(su3_det(link) - 1.0) < 1e-13


@pytest.mark.parametrize(
    "group, exact_pure, kappa_hi",
    [
        ("u1", _bessel(1, 1.5) / _bessel(0, 1.5), 2.0),
        ("su2", _bessel(2, 1.5) / _bessel(1, 1.5), 4.0),
    ],
)
def test_gauge_higgs_pure_limit_and_ordering_crossover(group, exact_pure, kappa_hi):
    """GaugeHiggsEnsemble recovers pure gauge at kappa = 0 and orders links and plaquettes at strong kappa."""
    beta = 1.5
    pure = GaugeHiggsEnsemble(6, 2, group, beta=beta, kappa=0.0, sweeps=800, thermalise=150, seed=19, use_c=True)
    pure.run()
    assert pure.backend == "python"
    p0 = pure.estimate(pure.plaquettes)
    l0 = pure.estimate(pure.link_higgs)
    assert abs(p0.mean - exact_pure) < 3.0 * p0.error, (p0.mean, p0.error, exact_pure)
    assert abs(l0.mean) < max(0.05, 4.0 * l0.error)

    ordered = GaugeHiggsEnsemble(6, 2, group, beta=beta, kappa=kappa_hi, sweeps=800, thermalise=150, seed=19, use_c=True)
    ordered.run()
    assert ordered.backend == "python"
    p_hi = ordered.estimate(ordered.plaquettes)
    l_hi = ordered.estimate(ordered.link_higgs)
    assert l_hi.mean > 0.6, (l_hi.mean, l_hi.error)
    assert p_hi.mean > p0.mean + 3.0 * math.hypot(p_hi.error, p0.error)

    for name in ("plaquette", "link_higgs", "action"):
        q = ordered.reading(None, name)
        assert isinstance(q, Quantity)
        assert math.isfinite(q.value) and q.radius > 0.0


@pytest.mark.parametrize("group", ["u1", "su2"])
def test_gauge_higgs_c99_matches_python_fallback(group):
    """GaugeHiggsEnsemble C99 kernel matches the Python fallback on identical seed and lattice."""
    c_ens = GaugeHiggsEnsemble(3, 2, group, beta=1.2, kappa=1.0, sweeps=120, thermalise=40, seed=5, use_c=True)
    p_ens = GaugeHiggsEnsemble(3, 2, group, beta=1.2, kappa=1.0, sweeps=120, thermalise=40, seed=5, use_c=False)
    c_ens.run()
    p_ens.run()
    assert c_ens.backend == "python"
    assert p_ens.backend == "python"
    assert abs(c_ens.plaquettes[-1] - p_ens.plaquettes[-1]) < 1e-11
    assert abs(c_ens.link_higgs[-1] - p_ens.link_higgs[-1]) < 1e-11
    assert abs(c_ens.actions[-1] - p_ens.actions[-1]) < 1e-11


def test_evolved_amr_two_level_moving_mesh_in_si_units():
    """EvolvedAMR constructs a 2-level Forest around black hole punctures and advances cleanly in SI units."""
    m_sun = 1.98847e30
    L = G * m_sun / (C ** 2)
    T = L / C

    amr = EvolvedAMR(
        [{"name": "bh0", "mass": m_sun, "place": (0.0, 0.0, 0.0)}],
        h0=1.0,
        levels=2,
        outer_extent=8.0,
        finest_half=3.0,
    )
    amr.build()
    summary = amr.box_summary()
    assert summary["levels"] == 2
    assert summary["box_count"] == 2
    assert summary["total_points"] > 0
    spacings = [b["spacing_geom"] for b in summary["boxes"]]
    assert spacings == [1.0, 0.5]
    assert math.isclose(summary["boxes"][0]["spacing_m"], L, rel_tol=1e-12)

    target_s = 0.5 * T
    amr.advance(target_s)
    assert amr.t_s >= target_s - 1e-12
    pos_list = amr.positions_si()
    assert len(pos_list) == 1
    assert math.dist(pos_list[0], (0.0, 0.0, 0.0)) < 1e-2 * L
    pos_h, vel_h = amr.hole(0, target_s)
    assert all(math.isfinite(c) for c in pos_h + vel_h)

    # Equal-mass binary hierarchy with initial momenta
    m_each = 0.5 * m_sun
    d_m = 2.0 * L
    p_si = 0.05 * m_sun * C
    binary = EvolvedAMR(
        [
            {"name": "bh_a", "mass": m_each, "place": (d_m, 0.0, 0.0), "momentum": (0.0, p_si, 0.0)},
            {"name": "bh_b", "mass": m_each, "place": (-d_m, 0.0, 0.0), "momentum": (0.0, -p_si, 0.0)},
        ],
        h0=1.0,
        levels=2,
        outer_extent=9.0,
        finest_half=2.5,
    )
    binary.build()
    binary.step(1)
    b_pos = binary.positions_si()
    assert len(b_pos) == 2
    assert all(math.isfinite(c) for p in b_pos for c in p)
    assert binary.box_summary()["levels"] == 2


def test_evolved_matter_scalar_wave_evolution_and_constraint_norm():
    """EvolvedMatter evolves a symbolic scalar field wave pulse and reports finite constraint norms."""
    sigma2 = 1.5 ** 2
    pulse = lambda x, y, z: 0.1 * math.exp(-(x * x + y * y + z * z) / sigma2)

    em = EvolvedMatter(h_in=0.5, r_fine=3.0, h_out=0.5, extent=5.0, planes="xyz", gravity=False)
    em.add_field(scalar_field(), {"phi": pulse})
    em.build()

    phi0 = em.field_value("phi", 0.0, 0.0, 0.0)
    assert abs(phi0 - 0.1) < 2e-3
    em.advance(1.0)
    phi1 = em.field_value("phi", 0.0, 0.0, 0.0)
    pi1 = em.field_value("Pi_phi", 0.0, 0.0, 0.0)
    assert math.isfinite(phi1) and math.isfinite(pi1)
    assert phi1 < phi0 - 0.01  # spherical pulse spreads outward from the origin

    rms, mx = em.constraint_norm()
    assert math.isfinite(rms) and math.isfinite(mx)

    # Weak self-gravitating scalar pulse with gravity enabled
    em_gr = EvolvedMatter(h_in=0.5, r_fine=3.0, h_out=0.5, extent=5.0, planes="xyz", gravity=True)
    em_gr.add_field(scalar_field(), {"phi": lambda x, y, z: 0.02 * math.exp(-(x * x + y * y + z * z) / sigma2)})
    em_gr.build()
    em_gr.step(4)
    gr_rms, gr_mx = em_gr.constraint_norm(exclude=0.0)
    assert math.isfinite(gr_rms) and gr_rms < 1e-2
    assert math.isfinite(gr_mx)


def test_evolved_matter_grhd_fluid_rest_mass_conservation_and_wave():
    """EvolvedMatter steps an ideal-gas GRHD fluid through hydro.c, conserving rest mass D during wave expansion."""
    gamma = 2.0
    k_eos = 100.0
    rho0 = 1.0e-3
    rho_atm = 1.0e-10
    sigma2 = 1.2 ** 2

    def fluid_pulse(x, y, z):
        r2 = x * x + y * y + z * z
        if r2 > 3.2 ** 2:
            return rho_atm, 0.0, 0.0, 0.0, k_eos * (rho_atm ** gamma)
        rho = rho0 * math.exp(-r2 / sigma2) + rho_atm
        return rho, 0.0, 0.0, 0.0, k_eos * (rho ** gamma)

    em = EvolvedMatter(h_in=0.5, r_fine=4.0, h_out=0.5, extent=6.0, planes="xyz", gravity=False)
    em.add_fluid(fluid_pulse, gamma=gamma, rho_atm=rho_atm, k_atm=k_eos)
    em.build()

    rho_c0 = em.fluid_central_density()
    mass0 = em.fluid_rest_mass()
    assert abs(rho_c0 - rho0) / rho0 < 0.03
    assert mass0 > 0.0

    em.advance(1.0)
    rho_c1 = em.fluid_central_density()
    mass1 = em.fluid_rest_mass()
    vx_out = em.fluid_primitive("vx", 1.2, 0.25, 0.25)

    assert math.isfinite(rho_c1) and math.isfinite(mass1)
    assert abs(mass1 - mass0) / mass0 < 1e-4, (mass0, mass1)
    assert rho_c1 < rho_c0  # central pressure gradient expands the core
    assert vx_out > 0.0  # outward radial sound wave velocity
