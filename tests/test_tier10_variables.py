"""The equation row over variables (simulation/equation_world.py, mathematics/odes.py): rate equations, equations of
equilibrium, algebraic equations and least values, each checked against a closed form of the law it states."""

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ROOT / "worlds" / "equations"


def _answers(source, file="variables.scene"):
    from simulation.language import answers, pipeline
    from simulation.language import run as language_run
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
