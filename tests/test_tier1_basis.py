"""Tier 1, Pass 1 sprint P8: the basis vectors, so that a downward acceleration is a scalar times ŷ (vector notation;
A1.1, A1.10). The component form and the basis form agree axis by axis.
"""

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND_SQUARED, decimal
from engine.tier1_vectors import curvilinear
from engine.tier1_vectors.vector import (
    X_HAT3,
    X_HAT2,
    Y_HAT3,
    Y_HAT2,
    Z_HAT3,
    Vector2,
    Vector3,
    agrees as vectors_agree,
    basis,
)


def test_a_downward_acceleration_is_a_scalar_times_the_plane_basis_vector_as_its_components_are():
    g = decimal("-9.8", METRE_PER_SECOND_SQUARED)
    by_basis = g * Y_HAT2
    by_components = Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    assert by_basis.axes == 2
    assert vectors_agree(by_basis, by_components)


def test_the_basis_vectors_are_unit_vectors_along_their_axes_in_two_and_three_axes():
    assert vectors_agree(X_HAT2, basis(0, 2)) and vectors_agree(Y_HAT2, basis(1, 2))
    assert vectors_agree(X_HAT3, basis(0, 3)) and vectors_agree(Y_HAT3, basis(1, 3))
    assert vectors_agree(Z_HAT3, basis(2, 3))
    assert X_HAT3.axes == Y_HAT3.axes == Z_HAT3.axes == 3
    assert vectors_agree(Z_HAT3, Vector3(0.0 * curvilinear.ONE, 0.0 * curvilinear.ONE, curvilinear.ONE))


def test_the_plane_up_of_the_curvilinear_paths_is_the_basis_vector():
    # one name per object: the curvilinear paths use the basis vectors themselves
    assert not hasattr(curvilinear, "UP") and not hasattr(curvilinear, "ALONG")
