"""Tier 5, re-opening 15 - a pull given by its G M (A5.43).

The Sun's, the Earth's and the Moon's G M are measured to parts in 10^10, 10^9 and 10^8; G to
parts in 10^5. A body given by its G M pulls with G M itself, and G's range stays out of its
pull; given as a mass G M / G, G's range entered twice."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    DimensionError,
    agrees,
    decimal,
)
from engine.tier1_vectors.metric import EUCLIDEAN
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import fields
from engine.tier5_gravitation.units import EARTH_GM, G, MOON_GM, SUN_GM
from simulation.presets import find_preset, load

ZERO = 0.0 * METRE
STILL = 0.0 * METRE_PER_SECOND
AU = decimal("149597870700", METRE)
ONE_KG = decimal("1", KILOGRAM)


def test_a_pull_given_by_g_m_carries_g_ms_range_alone():
    by_gm = fields.Gravitation("force").by_gm([None, SUN_GM])
    at, sun = Vector2(AU, ZERO), Vector2(ZERO, ZERO)
    pull = by_gm.pair_force(ONE_KG, at, None, sun, EUCLIDEAN, SUN_GM)[0]
    by_g = fields.Gravitation("force").pair_force(ONE_KG, at, SUN_GM / G, sun, EUCLIDEAN)[0]
    assert agrees(pull, by_g)
    # The Sun's G M at three standard uncertainties, 2.3e-10 of it; G's twice over, 1.3e-4.
    assert pull.radius / abs(pull.value) < 1e-9
    assert by_g.radius / abs(by_g.value) > 1e-4
    # The forces of the field's members, the same pull.
    forces = by_gm.forces([ONE_KG, SUN_GM / G], [at, sun], EUCLIDEAN)
    assert forces[0][0].radius / abs(forces[0][0].value) < 1e-9
    # The pair's energy by the end given by its G M, whichever comes first: -m G M / r.
    for order in ([SUN_GM, None], [None, SUN_GM]):
        masses = [SUN_GM / G, ONE_KG] if order[0] is not None else [ONE_KG, SUN_GM / G]
        places = [sun, at] if order[0] is not None else [at, sun]
        u = fields.Gravitation("force").by_gm(order).potential_energy(masses, places, EUCLIDEAN)
        assert u.radius / abs(u.value) < 1e-9


def test_a_field_of_bodies_given_by_g_m_has_no_g_to_seed():
    field = fields.Gravitation("force")
    assert field.parameters() == [field.G]
    every = field.by_gm([SUN_GM, EARTH_GM])
    assert [id(p) for p in every.parameters()] == [id(SUN_GM), id(EARTH_GM)]
    mixed = field.by_gm([SUN_GM, None])
    assert [id(p) for p in mixed.parameters()] == [id(field.G), id(SUN_GM)]
    stand_in = decimal("1.32712440041e20", SUN_GM.dimension)
    assert every.given({id(SUN_GM): stand_in}).gms[0] is stand_in


def test_a_g_m_of_another_dimension_is_refused():
    with pytest.raises(DimensionError):
        fields.Gravitation("force").by_gm([ONE_KG])  # A5.43: a mass is no G M


def test_a_body_is_given_by_a_mass_or_a_g_m_not_both():
    scene = load(find_preset("SPRING_AND_NEAP_TIDES"))
    earth = next(o for o in scene.objects() if o.name == "Earth")
    reading = scene.reading(earth.id)
    assert reading.gm is EARTH_GM and agrees(reading.mass, EARTH_GM / G)
    with pytest.raises(ValueError, match="A5.43"):
        scene.add_body("Both", x=Vector2(AU, AU), v=Vector2(STILL, STILL), mass=ONE_KG,
                       gm=MOON_GM)  # fmt: skip
    with pytest.raises(ValueError, match="A5.43"):
        scene.add_body("Neither", x=Vector2(AU, AU), v=Vector2(STILL, STILL))
    with pytest.raises(DimensionError):
        scene.add_body("A mass for a G M", x=Vector2(AU, AU), v=Vector2(STILL, STILL), gm=ONE_KG)


def _moon_distance(scene):
    found = {o.name: scene.reading(o.id) for o in scene.objects()}
    return (found["Moon"].x - found["Earth"].x).magnitude()


def test_a_month_of_the_sun_earth_and_moon_by_g_m_keeps_the_moons_distance_to_tens_of_metres():
    """Six hours of the month run: the Moon's distance from the Earth to 14 m by G M, most of
    it the step's estimated truncation; to 760 m with the bodies given as masses G M / G
    (A5.43)."""
    by_gm = load(find_preset("SPRING_AND_NEAP_TIDES"))
    by_g = load(find_preset("SPRING_AND_NEAP_TIDES"))
    for obj in list(by_g.objects()):
        by_g.set_mass(obj.id, obj.gm / G)  # the same bodies, each given as a mass
    assert all(o.gm is None for o in by_g.objects())
    for scene in (by_gm, by_g):
        for _ in range(12):
            scene.step()
    assert by_gm.time.value == pytest.approx(21600.0)
    near, wide = _moon_distance(by_gm), _moon_distance(by_g)
    assert agrees(near, wide)
    assert near.radius < 20.0
    assert wide.radius > 30.0 * near.radius
