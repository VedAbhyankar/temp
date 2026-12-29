"""The equation row over variables (simulation/equation_world.py, mathematics/analysis/odes.py): rate equations, equations of
equilibrium, algebraic equations and least values, each checked against a closed form of the law it states."""

import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "worlds" / "equations"


def _answers(source, file="variables.scene"):
    from simulation.language.analysis import answers
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
    checked = pipeline.check(source, file=file, folder=WORLDS)
    assert not checked.errors, checked.errors
    result = language_run.run(checked.form)
    if not result.ok:
        return result.errors
    found = answers.answer_questions(result, checked.form)
    return {question.label: answer for question, answer in zip(checked.form.questions, found)}


def _world(name):
    return _answers((WORLDS / name).read_text(), name)


def _inside(answer, exact):
    q = answer.value
    return float(q.lower) <= exact <= float(q.upper)


def test_a_decay_chain_of_nubase_half_lives_is_batemans_closed_form():
    """Bateman (1910): N_k(t) = N_1(0) prod_{j<k} lambda_j sum_i exp(-lambda_i t) / prod_{j != i} (lambda_j -
    lambda_i), for distinct constants. The run's Radau steps meet it within their own error estimate."""
    lives = [5.04922e10, 330177.6, 185.82, 1623.6]
    lam = [math.log(2) / x for x in lives]
    t = 10 * lives[1]

    def bateman(k):
        total = sum(math.exp(-lam[i] * t) / math.prod(lam[j] - lam[i] for j in range(k + 1) if j != i)
                    for i in range(k + 1))
        return total * math.prod(lam[:k])

    found = _world("RADON_INGROWTH.scene")
    ratio = bateman(1) * lives[0] / lives[1]
    assert abs(found["activity_ratio"].value.value / ratio - 1) < 1e-9
    assert _inside(found["activity_ratio"], ratio)
    assert abs(found["lead_atoms"].value.value / bateman(3) - 1) < 1e-8
    assert found["activity_ratio"].label == "estimated"


def test_lane_emden_and_a_star_in_si_units_end_at_the_same_surface():
    """Emden's xi_1 = 6.89684862 for n = 3 (Horedt, Polytropes, 2004, table 2.5.1); the same star in SI units, its
    equation of state an algebraic equation, ends at alpha xi_1 within its error estimate (the surface extrapolated)."""
    emden = _world("LANE_EMDEN_N3.scene")
    assert abs(emden["surface"].value.value - 6.89684862) < 2e-8
    assert abs(emden["concentration"].value.value - 54.1825) < 1e-3
    star = _world("STAR_IN_BALANCE.scene")
    alpha_xi = star["emden_radius"].value.value
    assert _inside(star["radius"], alpha_xi)
    assert abs(star["radius"].value.value / alpha_xi - 1) < 1e-6


def test_the_least_free_energy_gives_sahas_balance_and_a_most_is_refused():
    """The ionised fraction that makes the free energy least is Saha's: half ionised at the redshift of
    physics/cosmology/recombination.py's closed form x^2 / (1 - x) = n_Q e^(-chi / k T) / n. A stationary point that
    is a most is refused (A10.43)."""
    from physics.cosmology.recombination import recombination
    found = _world("SAHA_HALF_IONISED.scene")
    exact = recombination.redshift_half_ionised()[0]
    assert abs(found["half_ionised"].value.value - exact) < 1e-7
    most = ('scene "a most"\n\ntier 10\n\nvariable sweep\n  start 0\n  end 1\nvariable x\n  start 0.2\n\n'
            'equation bad least 0 - (x - sweep)^2\n\nstop at 1 s\n\nask x.value\n')
    errors = _answers(most)
    assert any("A10.43" in str(e) for e in errors), errors


def test_an_integral_inside_a_law_nested_or_alone_and_one_with_no_bound_name_is_refused():
    """A10.45: integral(F, x, A, B) by adaptive Gauss-Kronrod. The 15-point rule is exact to degree 22; a rate holding
    the integral of x r over x from 0 to r and a nested integral, the integral over x of the integral of w from 0 to x,
    integrates to 2^4 / 8 + 2 / 6 = 7 / 3; Bose's count of a box, zeta(3/2) Gamma(3/2), fixes T_c by Newton's method
    through an algebraic equation that holds the integral. An integral whose second argument is no new name is E441."""
    from mathematics.analysis import kronrod
    for degree in (13, 22):
        value, _, _ = kronrod.panel(lambda x: (x + 1) ** degree, -1.0, 1.0)
        assert abs(value / (2 ** (degree + 1) / (degree + 1)) - 1) < 1e-14
    rate = ('scene "integrals"\n\ntier 10\n\nvariable r\n  start 0\n  end 2\nvariable total\n  start 0\n'
            'equation area total.r = integral(x * r, x, 0, r) + integral(integral(w, w, 0, x), x, 0, 1)\n\n'
            'stop at 1 s\n\nask total_area = total.value\n')
    found = _answers(rate)
    assert _inside(found["total_area"], 7 / 3) and abs(found["total_area"].value.value - 7 / 3) < 1e-12
    bose = (ROOT / "tests" / "language" / "tutorial" / "10_bose_box.scene").read_text()
    found = _answers(bose, "10_bose_box.scene")
    zeta = 2.6123753486854883  # zeta(3/2), DLMF 25.6
    hbar, kb, mass = 1.054571817e-34, 1.380649e-23, 86.909180527 * 1.66053906660e-27
    exact = 2 * math.pi * hbar ** 2 / (mass * kb) * (1e20 / zeta) ** (2 / 3)
    assert abs(found["critical_temperature"].value.value / exact - 1) < 1e-10
    from simulation.language import pipeline
    bad = pipeline.check(rate.replace("integral(x * r, x, 0, r)", "integral(x * r, 2, 0, r)"), file="bad.scene")
    assert any(e.code == "E441" for e in bad.errors), bad.errors


def test_a_sum_over_a_discrete_index_finite_or_to_convergence_and_a_slow_one_is_refused():
    """A10.46: sum(F, n, A, B) and sum(F, n, A). The sum of n^2 from 1 to 10 is 385; the geometric series of x^n from 0
    is 1 / (1 - x), so sum = 4 gives x = 3/4 by Newton's method through the derivative term by term. The trap of 1e5
    atoms: the exact count over its levels gives a T_c 1.5 per cent below the continuum's, within the first omitted
    term's own error. A limit that is no whole number is E454, and a harmonic series is refused."""
    from mathematics.analysis import series
    program = ('scene "sums"\n\ntier 10\n\nvariable x\n  start 0.5\nvariable top\n  start 100\n'
               'equation geometric sum(exp(n * log(x)), n, 0) = 4\nequation finite top = sum(k^2, k, 1, 10)\n\n'
               'stop at 1 s\n\nask ratio = x.value\nask squares = top.value\n')
    found = _answers(program)
    assert abs(found["ratio"].value.value - 0.75) < 1e-12 and abs(found["squares"].value.value - 385) < 1e-9
    trap = (ROOT / "tests" / "language" / "corpus" / "tier14d" / "BOSE_TRAP_FINITE_SIZE.scene").read_text()
    found = _answers(trap, "trap.scene")
    hbar, kb, omega = 1.054571817e-34, 1.380649e-23, 2 * math.pi * 100
    temperature = found["exact_critical_temperature"].value.value
    step = hbar * omega / (kb * temperature)
    count = math.fsum((n + 1) * (n + 2) / 2 / math.expm1(n * step) for n in range(1, 4000))
    assert abs(count / 1e5 - 1) < 1e-10
    assert abs(found["exact_shift"].value.value - found["finite_size_shift"].value.value) < 0.002
    from simulation.language import pipeline
    bad = pipeline.check(program.replace("k, 1, 10", "k, 1.5, 10"), file="bad.scene")
    assert any(e.code == "E454" for e in bad.errors), bad.errors
    with pytest.raises(series.SeriesError):
        series.total(lambda n: 1 / n, 1, rtol=1e-8)
