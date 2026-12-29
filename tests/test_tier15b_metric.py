"""Tier 15b re-opened: the metric as a type, geodesics of any metric, the tree from sources to geometry, the rows.

Each test reads a figure computed from a metric alone and sets it against a known number with its range.
"""

import math
import os
import subprocess
import sys

import pytest

from mathematics.core.interval import Interval, expression_range
from mathematics.analysis import symbolic as S
from physics.relativity.general import circular, collapse, solutions, weak_field
from simulation.spacetime import geodesics as G
from simulation.spacetime import gr_checks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_schwarzschild_curvature_is_vacuum_with_kretschmann_48_m2_over_r6():
    c = solutions.schwarzschild(1.0).curvature_at([0.0, 5.0, 1.0, 0.3])
    assert c["kretschmann"].contains(48 / 5 ** 6)
    assert c["scalar"].contains(0.0)
    assert all(c["ricci"][i][j].contains(0.0) for i in range(4) for j in range(4))


def test_de_sitter_ricci_scalar_is_four_lambda():
    c = solutions.de_sitter(10.0).curvature_at([0.0, 3.0, 1.0, 0.3])
    assert c["scalar"].contains(12 / 100)


def test_reissner_nordstrom_ricci_is_the_field_stress_and_traceless():
    c = solutions.reissner_nordstrom(1.0, 0.5).curvature_at([0.0, 5.0, 1.0, 0.3])
    assert c["scalar"].contains(0.0)
    assert c["ricci"][0][0].contains(0.25 / 625 * (1 - 0.4 + 0.01))


def test_kerr_schild_inverse_and_vacuum():
    g = solutions.kerr_schild(1.0, 0.94)
    assert g.check_inverse([0.0, 3.0, 2.0, 1.5]) < 1e-12
    ric = g.curvature_at([0.0, 3.0, 2.0, 1.5])["ricci"]
    assert max(max(abs(ric[i][j].lo), abs(ric[i][j].hi)) for i in range(4) for j in range(4)) < 1e-10


def test_isco_and_photon_sphere_enclose_6m_and_3m():
    s = solutions.schwarzschild(1.0)
    assert circular.isco(s, 4.0, 9.0).contains(6.0)
    assert circular.photon_orbit(s, 2.5, 4.0).contains(3.0)
    k = solutions.kerr(1.0, 0.9)
    found = circular.photon_orbit(k, 1.5, 3.0)
    assert abs(found.mid - 2 * (1 + math.cos(2 / 3 * math.acos(-0.9)))) < 1e-10


def test_mercury_from_the_geodesic_is_42_98_per_century():
    adv, err, inputs = gr_checks.mercury()
    assert abs(adv - 42.9799) < 3e-3  # Park et al. 2017; the run's own period and the J2000 elements differ by 6e-4
    assert abs(err) < 1e-4


def test_light_at_the_solar_limb_bends_1_7512_and_1_7504_for_the_older_radius():
    d, derr, d_allen, closed = gr_checks.deflection()
    assert abs(d - closed) < 1e-6
    assert abs(d_allen - 1.7505) < 2e-4


def test_cassini_round_trip_agrees_with_tier15c_quadrature():
    geo, quad, first = gr_checks.shapiro()
    assert abs(geo - quad) < 3e-4  # microseconds: Tier 15c's declared 3e-10 s
    assert 250 < geo < 260


def test_gravity_probe_b_from_the_weak_field():
    f, ferr, g, gerr = gr_checks.gravity_probe_b(samples=180)
    assert abs(f - 39.2) < 0.5  # Everitt et al. 2011's prediction; J2 and the orbit's details are the rest
    assert abs(f - 37.2) < 3 * 7.2
    assert abs(g - 6606.1) < 5.0


def test_two_balls_weak_field_is_the_sum_of_point_potentials():
    M, R, half = 1.989e30, 1.2e9, 5e9
    b1, b2 = weak_field.ball((-1.6e9, 0, 0), R, M), weak_field.ball((1.6e9, 0, 0), R, 0.5 * M)
    u, h, _, _ = weak_field.poisson_grid(lambda x, y, z: b1(x, y, z) + b2(x, y, z), half, 21)
    n = 21
    coords = [-half + h * i for i in range(n)]
    i, j, l = n - 4, n // 2, n // 2  # a point on the +x side, 1.7e9 m beyond the smaller ball
    p = (coords[i], coords[j], coords[l])
    gm = weak_field.G_NEWTON / weak_field.C_LIGHT ** 2
    m1 = sum(b1(coords[a], coords[b], coords[c]) for a in range(n) for b in range(n) for c in range(n)) * h ** 3
    m2 = sum(b2(coords[a], coords[b], coords[c]) for a in range(n) for b in range(n) for c in range(n)) * h ** 3
    ref = -gm * (m1 / math.dist(p, (-1.6e9, 0, 0)) + m2 / math.dist(p, (1.6e9, 0, 0)))
    assert abs(u[(i * n + j) * n + l] - ref) / abs(ref) < 0.06


def test_the_tree_picks_the_exact_weak_and_refused_branches():
    sun = {"m": 1476.6, "place": (0, 0, 0), "radius": 6.957e8}
    assert weak_field.infer([sun])[0] == "exact"
    two = [sun, {"m": 738.0, "place": (6e9, 0, 0), "radius": 5e8}]
    assert weak_field.infer(two)[0] == "weak"
    holes = [{"m": 1.0, "place": (0, 0, 0), "radius": 3.0}, {"m": 1.0, "place": (10, 0, 0), "radius": 3.0}]
    with pytest.raises(ValueError):
        weak_field.infer(holes)
    assert weak_field.infer([sun], collapsing=True)[0] == "numerical"


def test_a_spin_above_the_mass_has_no_horizon_and_is_refused():
    with pytest.raises(solutions.SourceError):
        solutions.horizon(1.0, 1.1)


def test_oppenheimer_snyder_surface_traps_at_the_cycloid_time():
    out = collapse.collapse(collapse.shells_uniform(10.0, 1.0, 10), steps=2000)
    assert abs(out["trapped"][-1] - collapse.cycloid_trapping(10.0, 1.0)) < 1e-5


def _run(program):
    made = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "world.py"), "run", program],
                          capture_output=True, text=True, cwd=ROOT, env={**os.environ, "PYTHONPATH": ROOT})
    return made.stdout + made.stderr


def test_the_program_gives_the_mass_and_the_compiler_runs_mercury_and_the_ray():
    out = _run(os.path.join(ROOT, "tests", "language", "corpus", "tier15b", "MERCURY_FROM_THE_MASS.scene"))
    rows = [line for line in out.splitlines() if line.startswith("#")]
    assert len(rows) == 3
    x = float(rows[0].split()[1])
    assert abs(x - 4.60012e10) < 1e6  # back at perihelion after one period, 7.6e6 s
    vy = float(rows[2].split(",")[1].split()[0])
    assert abs(-vy / 299792458.0 * gr_checks.ARCSEC - 1.751) < 0.01  # the ray's turn so far, in arcseconds


def test_a_probe_stops_at_a_source_surface():
    out = _run(os.path.join(ROOT, "tests", "language", "corpus", "tier15b", "TWO_STARS_WEAK_FIELD.scene"))
    assert "estimated" in out
