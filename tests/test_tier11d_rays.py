"""Tier 11d: rays traced through surfaces, in a plane and in space, against Snell, Fermat and
the paraxial lens; the limit of the paraxial lens shown by its spherical aberration."""

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    IndeterminateError,
    Quantity,
    agrees,
    decimal,
)
from mathematics.geometry.vector import Vector2, Vector3
from physics.electromagnetism.optics import fresnel, paraxial, rays
from mathematics.special import trigonometric as functions

DEG = functions.PI / 180.0
N_BK7 = decimal("1.51680", DIMENSIONLESS)


def m(x):
    return Quantity(x, METRE)


def at(*xs):
    return (Vector2 if len(xs) == 2 else Vector3)(*(m(x) for x in xs))


def heading(*xs):
    return (Vector2 if len(xs) == 2 else Vector3)(*(Quantity(x) for x in xs))


def glass_below():
    """Air above y = 0, N-BK7 below, the normal up."""
    return [
        rays.Surface(rays.Flat(at(0.0, 0.0), heading(0.0, 1.0), m(10.0)), 1.0, N_BK7, name="glass")
    ]


def test_a_ray_at_30_degrees_into_n_bk7_turns_to_19_247_degrees():
    sine, cosine = functions.sin(DEG * 30.0), functions.cos(DEG * 30.0)
    path = rays.trace(
        at(-1.0, 1.0 * cosine.value / sine.value), Vector2(sine, -cosine), glass_below()
    )[0]
    d = path.direction
    found = functions.degrees(functions.atan2(d[0], -d[1]))
    assert agrees(found, functions.degrees(fresnel.snell(1.0, N_BK7, DEG * 30.0)))
    assert round(found.value, 3) == 19.247
    assert path.events == ["refracted at glass", "escaped"]
    share = fresnel.transmittance(1.0, N_BK7, DEG * 30.0)
    assert abs(path.power.value - share.value) < 1e-12


def test_split_rays_carry_fresnels_shares_and_add_to_the_whole():
    paths = rays.trace(at(0.0, 1.0), heading(0.0, -1.0), glass_below(), split=True, least=1e-6)
    assert len(paths) == 2
    total = paths[0].power + paths[1].power
    assert agrees(total, Quantity(1.0))
    reflected = min(paths, key=lambda p: p.power.value)
    assert round(reflected.power.value * 100.0, 4) == 4.2165


def test_inside_glass_past_the_critical_angle_every_ray_reflects():
    sine, cosine = functions.sin(DEG * 45.0), functions.cos(DEG * 45.0)
    surface = [
        rays.Surface(rays.Flat(at(0.0, 0.0), heading(0.0, -1.0), m(10.0)), N_BK7, 1.0, name="top")
    ]
    path = rays.trace(at(0.0, -1.0), Vector2(sine, cosine), surface, index=N_BK7)[0]
    assert path.events[0] == "total reflection at top"
    assert path.direction[1].upper < 0.0 and agrees(path.power, Quantity(1.0))


def test_a_flat_mirror_reflects_at_the_angle_it_was_met():
    mirror = [
        rays.Surface(rays.Flat(at(0.0, 0.0), heading(0.0, 1.0), m(1.0)), kind="mirror", name="m")
    ]
    path = rays.trace(at(-1.0, 1.0), heading(1.0, -1.0), mirror)[0]
    assert agrees(path.direction[0], path.direction[1]) and path.direction[1].lower > 0.0


def test_a_concave_mirror_brings_rays_near_the_axis_to_its_focus_at_half_its_radius():
    bowl = rays.Round(at(0.0, 0.0), m(1.0), axis=heading(1.0, 0.0), aperture=m(0.5))
    mirror = [rays.Surface(bowl, kind="mirror", name="mirror")]
    path = rays.trace(at(0.0, 0.001), heading(1.0, 0.0), mirror)[0]
    focus = rays.axis_crossing(path, at(0.0, 0.0), heading(1.0, 0.0))
    assert abs(focus.value - paraxial.mirror_focal_length(m(1.0)).value) < 1e-6


def test_fermat_finds_the_lifeguards_path_and_it_obeys_snells_law():
    sand, water = Quantity(1.0 / 7.0), Quantity(1.0 / 2.0)  # seconds per metre
    start, swimmer = at(0.0, 20.0), at(30.0, -10.0)
    x, _ = rays.fermat_crossing(start, swimmer, at(0.0, 0.0), heading(1.0, 0.0), sand, water)
    sin1 = (x[0] - start[0]) / (x - start).magnitude()
    sin2 = (swimmer[0] - x[0]) / (swimmer - x).magnitude()
    assert agrees(sin1 / sin2, Quantity(3.5))


def test_a_lens_traced_surface_by_surface_focuses_near_axis_rays_at_the_lensmakers_focus():
    # plano-convex N-BK7, curved face R = 0.05 m toward the light, flat back 5 mm behind its vertex
    radius, thickness = m(0.05), m(0.005)
    front = rays.Round(at(0.05, 0.0), radius, axis=heading(-1.0, 0.0), aperture=m(0.02))
    back = rays.Flat(at(0.005, 0.0), heading(1.0, 0.0), m(0.02))
    lens = [
        rays.Surface(front, 1.0, N_BK7, name="front"),
        rays.Surface(back, 1.0, N_BK7, name="back"),
    ]
    f = paraxial.lensmaker(N_BK7, radius, None, thickness)
    # the rear principal plane lies d/n before the flat back: the focus at d + f - d/n from x = 0
    back_focus = thickness + f - thickness / N_BK7
    crossings = []
    for h in (0.0005, 0.002, 0.008, 0.015):
        path = rays.trace(at(-0.1, h), heading(1.0, 0.0), lens)[0]
        crossings.append(rays.axis_crossing(path, at(0.0, 0.0), heading(1.0, 0.0)))
    assert abs(crossings[0].value - back_focus.value) < 2e-5
    gaps = [crossings[0].value - c.value for c in crossings]
    assert gaps == sorted(gaps) and gaps[-1] > 1e-3  # marginal rays focus short: aberration


def test_rays_trace_in_space_through_a_sphere_as_in_the_plane():
    ball = [rays.Surface(rays.Round(at(0.0, 0.0, 0.0), m(1.0)), 1.0, Quantity(1.5), name="ball")]
    flat = rays.trace(at(-2.0, 0.3), heading(1.0, 0.0), [
        rays.Surface(rays.Round(at(0.0, 0.0), m(1.0)), 1.0, Quantity(1.5), name="ball")])[0]  # fmt: skip
    space = rays.trace(at(-2.0, 0.0, 0.3), heading(1.0, 0.0, 0.0), ball)[0]
    assert agrees(flat.direction[1], space.direction[2]) and agrees(
        space.direction[1], Quantity(0.0)
    )
    assert agrees(flat.optical_length, space.optical_length)


def test_a_telescope_is_afocal_and_magnifies_angles_by_minus_fo_over_fe():
    system = paraxial.telescope(m(1.0), m(0.025))
    assert agrees(system.c, Quantity(0.0, system.c.dimension))
    assert agrees(system.d, Quantity(-40.0))
    with pytest.raises(IndeterminateError):
        system.focal_length()
    assert round(paraxial.microscope_magnification(m(0.004), m(0.025), m(0.16)).value) == -400


def test_a_thin_lens_images_an_object_at_twice_its_focal_length_at_twice_its_focal_length():
    image = paraxial.thin_lens_image(m(0.1), m(0.2))
    assert agrees(image, m(0.2)) and agrees(paraxial.magnification(m(0.2), image), Quantity(-1.0))
    with pytest.raises(IndeterminateError):
        paraxial.thin_lens_image(m(0.1), m(0.0))


def test_the_scenes_media_must_match_where_a_ray_meets_a_surface():
    with pytest.raises(ValueError):
        rays.trace(at(0.0, 1.0), heading(0.0, -1.0), glass_below(), index=1.33)
