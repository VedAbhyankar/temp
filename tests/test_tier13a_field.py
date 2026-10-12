"""Tier 13a: the dye grid as a Scene system (simulation/grid_field.py). Its steps agree with the
engine's own functions to 1e-12 of the peak; a current changes its speed from the present
moment; the refusals of A13a.0.3 and A13a.1.1 are raised at the call, with their ids.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, decimal
from engine.tier13a_continuum import advection, diffusion
from engine.tier12_thermodynamics.units import KILOGRAM_PER_CUBIC_METRE
from simulation.scene import Scene

D = 4.25e-10  # m^2/s, fluorescein in water (Culbertson et al. 2002)
DX = 2e-5  # m
N = 201  # places: half-width 2 mm
SIGMA = 3e-4  # m: the drop's spread at the start, fifteen places
U = 1e-3  # m/s, illustrative
DT = 0.01  # s: C = U DT / DX = 0.5, r = D DT / DX^2 = 0.0106


def _profile():
    """A Gaussian of mass one, as plain numbers, in kg/m^3 at each place."""
    x = diffusion.positions(N, DX)
    return [math.exp(-(xi**2) / (2.0 * SIGMA * SIGMA)) / (SIGMA * math.sqrt(2.0 * math.pi)) for xi in x]


def _quantities(values):
    return [Quantity(v, KILOGRAM_PER_CUBIC_METRE) for v in values]


def _scene(dt=DT, speed=None, scheme="crank_nicolson", diffusivity=D, every=None):
    scene = Scene()
    scene.add_field("dye", _quantities(_profile()), decimal(str(DX), METRE),
                    decimal(str(dt), SECOND), _d(diffusivity),
                    speed=None if speed is None else decimal(str(speed), METRE_PER_SECOND),
                    scheme=scheme)
    scene.set_step_size(decimal(str(every or dt), SECOND))
    return scene


def _d(value):
    from simulation.grid_field import SQUARE_METRE_PER_SECOND

    return decimal(str(value), SQUARE_METRE_PER_SECOND)


def _grid(scene):
    return scene.system("dye")


def _peak_error(a, b):
    peak = max(abs(v) for v in b)
    return max(abs(x - y) for x, y in zip(a, b)) / peak


def test_the_grid_at_rest_steps_as_the_engine_diffusion_to_1e12():
    # A13a.0.2 to A13a.0.4: no current, so the step is the engine's Crank-Nicolson step alone.
    scene = _scene(every=20 * DT)
    scene.step()
    expected = diffusion.run(_profile(), D, DX, DT, 20, scheme="crank_nicolson")
    assert _peak_error(_grid(scene).c, expected) <= 1e-12
    assert _grid(scene).ticks == 20


def test_the_grid_with_a_current_steps_as_the_split_step_of_the_engine_to_1e12():
    # A13a.1.1, A13a.1.3: upwind advection then Crank-Nicolson diffusion, each tick, as the engine's split.
    scene = _scene(speed=U, every=200 * DT)
    scene.step()
    expected = _profile()
    for _ in range(200):
        expected = advection.split_step(expected, U, D, DX, DT)
    assert _peak_error(_grid(scene).c, expected) <= 1e-12


def test_the_explicit_scheme_with_a_current_steps_as_the_engine_composition_to_1e12():
    # A13a.0.3: the explicit step at r = 0.0106, below its bound of one half, after the upwind step.
    scene = _scene(speed=U, scheme="explicit", every=100 * DT)
    scene.step()
    expected = _profile()
    r = diffusion.diffusion_number(D, DT, DX)
    for _ in range(100):
        expected = diffusion.explicit_step(advection.upwind_step(expected, U, DX, DT), r)
    assert _peak_error(_grid(scene).c, expected) <= 1e-12


def test_the_dye_keeps_its_mass_through_the_steps():
    scene = _scene(speed=U, every=200 * DT)
    before = diffusion.mass(_profile(), DX)
    scene.step()
    assert scene.field_profile("dye")["mass"].value == pytest.approx(before, rel=1e-12)


def test_a_grid_is_advanced_in_whole_ticks_and_reads_its_own_time():
    scene = _scene(every=2.5 * DT)  # 2.5 ticks a step: two whole ticks are due
    scene.step()
    profile = scene.field_profile("dye")
    assert _grid(scene).ticks == 2
    assert profile["time"].value == pytest.approx(2 * DT, rel=1e-12)


def test_a_speed_set_mid_run_acts_from_the_present_moment():
    # Still water for 1 s (100 ticks), then the current from that moment: the speed in the readings
    # changes there, and the grid's steps are the engine's, at rest and then carried.
    scene = _scene(every=100 * DT)
    scene.step()
    scene.set_field_speed("dye", decimal(str(U), METRE_PER_SECOND))
    scene.set_step_size(decimal(str(100 * DT), SECOND))
    scene.step()
    expected = diffusion.run(_profile(), D, DX, DT, 100, scheme="crank_nicolson")
    for _ in range(100):
        expected = advection.split_step(expected, U, D, DX, DT)
    assert _peak_error(_grid(scene).c, expected) <= 1e-12
    assert scene.field_profile("dye")["speed"].value == pytest.approx(U, rel=1e-12)


def test_the_explicit_scheme_refuses_a_grid_past_its_stability_bound_a13a_0_3():
    # r = D dt / dx^2 = 1.06 at dt = 1 s: above one half, refused at the call.
    with pytest.raises(ValueError, match="A13a.0.3"):
        Scene().add_field("dye", _quantities(_profile()), decimal(str(DX), METRE),
                          decimal("1", SECOND), _d(D), scheme="explicit")


def test_a_grid_is_refused_at_the_call_when_its_courant_number_passes_one_a13a_1_1():
    # C = |u| dt / dx = 50 at dt = 1 s: refused at the call, before the grid is held.
    scene = Scene()
    with pytest.raises(ValueError, match="A13a.1.1"):
        scene.add_field("dye", _quantities(_profile()), decimal(str(DX), METRE),
                        decimal("1", SECOND), _d(D), speed=decimal(str(U), METRE_PER_SECOND))
    assert scene.grid_fields() == []


def test_a_speed_past_the_courant_bound_is_refused_and_the_grid_is_left_as_it_was_a13a_1_1():
    scene = _scene(every=DT)
    scene.step()
    before = list(_grid(scene).c)
    with pytest.raises(ValueError, match="A13a.1.1"):
        scene.set_field_speed("dye", decimal("0.01", METRE_PER_SECOND))  # C = 5
    assert _grid(scene).c == before
    assert _grid(scene).speed == 0.0


def test_an_unknown_scheme_is_refused():
    with pytest.raises(ValueError, match="scheme"):
        Scene().add_field("dye", _quantities(_profile()), decimal(str(DX), METRE),
                          decimal(str(DT), SECOND), _d(D), scheme="leapfrog")


def test_reset_returns_the_grid_to_its_profile_and_speed_as_made():
    scene = _scene(speed=U, every=50 * DT)
    scene.step()
    scene.set_field_speed("dye", decimal("0", METRE_PER_SECOND))
    scene.reset()
    assert _grid(scene).c == pytest.approx(_profile(), rel=1e-15)
    assert _grid(scene).speed == pytest.approx(U, rel=1e-15)
    assert _grid(scene).ticks == 0


def test_the_grid_is_listed_as_a_system_and_the_force_fields_are_not_changed():
    scene = _scene(every=DT)
    assert scene.grid_fields() == ["dye"]
    assert [s.name for s in scene.systems()] == ["dye"]
    assert "dye" not in scene.fields()  # A5.15: the environment's force fields, a different list


def test_the_readings_give_c_of_x_as_quantities_centred_on_zero():
    scene = _scene(every=DT)
    profile = scene.field_profile("dye")
    assert len(profile["x"]) == len(profile["c"]) == N
    assert profile["x"][N // 2].value == pytest.approx(0.0, abs=1e-15)
    assert profile["x"][0].value == pytest.approx(-profile["x"][-1].value, rel=1e-15)
    assert profile["c"][N // 2].dimension == KILOGRAM_PER_CUBIC_METRE
    assert profile["mass"].dimension == KILOGRAM_PER_CUBIC_METRE * METRE
