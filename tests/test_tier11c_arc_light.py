"""A charge driven round an arc, Lienard and Wiechert's two terms read apart, and the film
reading of a pair's field (tools/film_scripts/pair_light.py; A11.43, A11.53)."""

import math

from mathematics.core.quantity import SECOND, Quantity
from physics.electromagnetism.charge.units import ELEMENTARY_CHARGE
from physics.electromagnetism.fields_that_move import retarded
from physics.electromagnetism.fields_that_move.retarded import LIGHT, Arc
from simulation.observables import film_readings
from simulation.scene import Scene

ARC = Arc((0.0, 0.0, 0.0), 1.7e-6, math.pi, math.pi, 0.85 * LIGHT, 2e-15, sense=-1, t0=1e-15)


def test_an_arc_starts_and_ends_at_rest_and_its_rates_are_its_derivatives():
    assert ARC.velocity(0.0) == (0.0, 0.0, 0.0) and ARC.velocity(ARC.t1 + 1e-15) == (0.0, 0.0, 0.0)
    assert math.dist(ARC.position(ARC.t1 + 1e-15), (1.7e-6, 0.0, 0.0)) < 1e-18
    h = 1e-21
    for t in (1.5e-15, 2.999e-15, 3.001e-15, 1e-14, ARC.t1 - 1e-15):
        for f, df in ((ARC.position, ARC.velocity), (ARC.velocity, ARC.acceleration)):
            slope = [(a - b) / (2 * h) for a, b in zip(f(t + h), f(t - h))]
            size = math.hypot(*df(t))
            assert math.dist(slope, df(t)) <= 1e-5 * size


def test_the_two_terms_sum_to_the_proven_field_and_the_estimate_lies_in_the_proven_time():
    q, x, t = 1.602e-19, (2e-6, 1e-6, 0.0), 1.2e-14
    proven = retarded.retarded_time(ARC, x, t)
    estimate = retarded.retarded_time_estimate(ARC, x, t)
    assert abs(estimate - proven.value) <= proven.radius
    E, _ = retarded.lienard_wiechert(q, ARC, x, t)
    near, far, _ = retarded.field_terms(q, ARC.position(estimate), ARC.velocity(estimate),
                                        ARC.acceleration(estimate), x, LIGHT, retarded.K_RANGE[0])  # fmt: skip
    for e, a, b in zip(E, near, far):
        assert abs((a + b) - e.value) <= e.radius + 1e-12 * abs(e.value)


def _pair():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(Quantity(1e-17, SECOND))
    scene.set_field_formulation("retarded")
    for name, charge, sense in (("positive", ELEMENTARY_CHARGE, -1), ("negative", -1 * ELEMENTARY_CHARGE, 1)):
        scene.add_driven_charge(name, charge, Arc((0.0, 0.0, 0.0), 1.7e-6, math.pi, math.pi,
                                                  0.85 * LIGHT, 2e-15, sense=sense, t0=1e-15))  # fmt: skip
    return scene


def test_a_pair_at_one_place_has_no_field_and_after_the_start_its_light_runs_at_c():
    scene = _pair()
    frame = film_readings.light_frame(scene, (-4.8e-6, -2.7e-6), (9.6e-6, 5.4e-6), (24, 14))
    assert max(frame["bound_V_m"]) == 0.0 and max(map(abs, frame["light_cB_V_m"])) == 0.0
    while scene.time.value < 1e-14:
        scene.step()
    frame = film_readings.light_frame(scene, (-4.8e-6, -2.7e-6), (9.6e-6, 5.4e-6), (48, 27))
    reach = LIGHT * (scene.time.value - 1e-15)  # the news of the start has gone no further
    columns, rows = frame["cells"]
    for j in range(rows):
        for i in range(columns):
            x = (-4.8e-6 + (i + 0.5) * 2e-7, -2.7e-6 + (j + 0.5) * 2e-7)
            if math.dist(x, (-1.7e-6, 0.0)) > reach * (1.0 + 1e-9):
                assert frame["bound_V_m"][j * columns + i] == 0.0
                assert frame["light_cB_V_m"][j * columns + i] == 0.0
