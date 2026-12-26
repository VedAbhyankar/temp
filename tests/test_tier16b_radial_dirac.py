"""Tier 16b, the radial Dirac equation solved numerically (physics/quantum/fine_structure/radial_dirac.py): the levels
of a point charge agree with Dirac's closed form, the solver refuses a potential with no regular solution at the origin
(A16b.5), and the same code takes another potential."""

import math

import pytest

from physics.quantum.fine_structure import atom, radial_dirac


@pytest.mark.parametrize("za", [0.0073, 0.6, 0.999])
def test_the_solved_coulomb_levels_agree_with_diracs_closed_form(za):
    for n, l, j in ((1, 0, 0.5), (2, 0, 0.5), (2, 1, 0.5), (2, 1, 1.5), (3, 2, 2.5)):
        kappa = radial_dirac.kappa_of(l, j)
        index = n - abs(kappa) - (1 if kappa > 0 else 0)
        solved = radial_dirac.level(radial_dirac.coulomb(za), kappa, index)
        assert solved == pytest.approx(atom.dirac_level(n, j, 1, za), rel=1e-8)


def test_a_point_charge_past_z_alpha_one_has_no_regular_solution_for_kappa_minus_one():
    with pytest.raises(ArithmeticError, match="A16b.5"):
        radial_dirac.level(radial_dirac.coulomb(1.05), -1, 0)
    assert radial_dirac.level(radial_dirac.coulomb(1.05), -2, 0) < 0.0  # j = 3/2 holds until Z alpha = 2


def test_a_nucleus_of_finite_size_keeps_the_ground_level_past_one_until_it_dives():
    radius = math.sqrt(5.0 / 3.0) * 0.8414 / 386.15926796  # the proton's rms radius, in Compton wavelengths
    shallow = radial_dirac.level(radial_dirac.uniform_sphere(0.5, radius), -1, 0, r_start=radius * 1e-3)
    assert shallow > atom.dirac_level(1, 0.5, 1, 0.5)  # the field inside the nucleus is weaker than a point's
    assert radial_dirac.level(radial_dirac.uniform_sphere(1.05, radius), -1, 0, r_start=radius * 1e-3) > -2.0
    with pytest.raises(ArithmeticError, match="supercritical"):
        radial_dirac.level(radial_dirac.uniform_sphere(1.2, radius), -1, 0, r_start=radius * 1e-3)
