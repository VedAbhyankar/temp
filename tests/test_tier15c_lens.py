"""The trigger to leave Tier 15c, in Tier 15c's vocabulary (slice 10, Tier 15c.2): Tier 15c bends one ray by one mass.

A light ray grazing the Sun is bent by 4GM/(c² b) (deflection.py). The same bending, applied to a source directly behind
the mass, has no answer in 15c: the deflection says how far one ray turns; it gives neither where the source's light
arrives on the sky nor how many paths reach the observer. The thin lens of Tier 15c.2 answers both: the lens equation
beta = theta - theta_E²/theta, with theta_E² = (D_ls/D_s) delta(D_l), has two solutions for every source position.

The example is the Sun as a lens at D_l = 1 kpc, a source at D_s = 2 kpc, with D_ls = D_s - D_l (A15c.6). Its Einstein
radius is about 2 milliarcseconds; the images at u = beta/theta_E = 0.5 lie at 1.281 and -0.781 theta_E, with
signed magnifications 1.591 and -0.591.
"""

import pytest

from physics.relativity.general import deflection, lens

ARCSECONDS_PER_RADIAN = deflection.ARCSECONDS_PER_RADIAN
MILLI = 1000.0


def test_a_source_behind_one_mass_is_seen_as_two_images_at_the_lens_equations_angles():
    """Trigger: the deflection of 15c alone gives no image position. The lens gives two, from the quadratic
    theta^2 - beta theta - theta_E^2 = 0, whose discriminant beta^2 + 4 theta_E^2 is positive for every beta."""
    assert lens.image_count(0.5) == 2
    assert lens.image_count(0.0) == 2  # on the axis the two images form the Einstein ring
    theta_e = lens.einstein_radius_range_example()
    images = lens.image_angles(0.5, theta_e)
    assert images["plus"].value == pytest.approx(1.2807764064 * theta_e.value, rel=1e-9)
    assert images["minus"].value == pytest.approx(-0.7807764064 * theta_e.value, rel=1e-9)
    for key in ("plus", "minus"):  # each image satisfies the lens equation beta = theta - theta_E^2/theta
        theta = images[key]
        beta = theta - theta_e * theta_e / theta
        assert beta.value == pytest.approx(0.5 * theta_e.value, rel=1e-9)


def test_the_einstein_radius_of_the_sun_at_one_kiloparsec_halfway_to_a_source_is_about_two_milliarcseconds():
    """theta_E = sqrt(4GM D_ls/(c² D_l D_s)) with GM of the Sun, D_l = 1 kpc, D_s = 2 kpc, D_ls = 1 kpc."""
    theta_e = lens.einstein_radius_range_example()
    assert 2.00 < theta_e.value * ARCSECONDS_PER_RADIAN * MILLI < 2.03
    assert theta_e.radius / theta_e.value < 1e-8  # the solar GM's range, carried as a proven range


def test_the_magnifications_of_the_images_at_u_one_half_and_their_total():
    """mu_plus = (u²+2)/(2u sqrt(u²+4)) + 1/2 = 1.591; the far image has magnitude 0.591 and negative parity,
    so its signed magnification is -0.591; the total |mu| is (u²+2)/(u sqrt(u²+4)) = 2.183."""
    mags = lens.magnifications(0.5)
    assert mags["plus"].value == pytest.approx(1.5914, abs=1e-4)
    assert mags["minus"].value == pytest.approx(-0.5914, abs=1e-4)
    assert mags["total"].value == pytest.approx(2.1828, abs=1e-4)
    assert mags["total"].value == pytest.approx(mags["plus"].value - mags["minus"].value, rel=1e-12)


def test_the_near_image_tends_to_one_and_the_far_one_fades_as_the_source_leaves_the_axis():
    """Far from the axis (u large) the near image tends to 1 and the far one to 0; on the axis the total
    magnification grows as 1/u (each image as 1/(2u))."""
    far = lens.magnifications(50.0)
    assert far["plus"].value == pytest.approx(1.0, abs=1e-3)
    assert abs(far["minus"].value) < 1e-3
    near = lens.magnifications(0.01)
    assert near["total"].value == pytest.approx(1.0 / 0.01, rel=1e-3)


def test_the_closed_form_einstein_radius_satisfies_the_lens_condition_with_tier_15c_deflection():
    """The lens condition theta_E = (D_ls/D_s) delta(D_l theta_E), with delta the first-order deflection of
    deflection.py, and theta_E² = (D_ls/D_s) delta(D_l) (the closed form the lens module computes)."""
    gm, c = lens.GM_SUN_FLOAT, lens.C
    d_l, d_s = lens.KPC_M, 2.0 * lens.KPC_M
    d_ls = d_s - d_l
    theta_e = lens.einstein_radius(gm, d_l, d_s, d_ls, c)
    assert theta_e == pytest.approx((d_ls / d_s) * deflection.first_order_deflection(gm, d_l * theta_e, c), rel=1e-12)
    assert theta_e * theta_e == pytest.approx((d_ls / d_s) * deflection.first_order_deflection(gm, d_l, c), rel=1e-12)


def test_a_lens_between_the_observer_and_the_source_is_required():
    with pytest.raises(ValueError):
        lens.einstein_radius(lens.GM_SUN_FLOAT, 2.0 * lens.KPC_M, lens.KPC_M, -lens.KPC_M, lens.C)
    with pytest.raises(ValueError):
        lens.einstein_radius(lens.GM_SUN_FLOAT, 2.0 * lens.KPC_M, lens.KPC_M, lens.KPC_M, lens.C)  # D_l must be below D_s


def test_the_first_omitted_term_of_the_bending_at_the_ring_is_below_two_e_minus_eight():
    """A15c.5's model error: the second-order bending (15π/4)(GM/(c² b))² over the first-order 4GM/(c² b), at the
    ring's impact parameter b = D_l theta_E, is (15π/16) GM/(c² b), about 1.4e-8 for the Sun at 1 kpc."""
    theta_e = lens.einstein_radius_range_example().value
    b = lens.KPC_M * theta_e
    relative = deflection.second_order_term(lens.GM_SUN_FLOAT, b, lens.C) / deflection.first_order_deflection(
        lens.GM_SUN_FLOAT, b, lens.C)
    assert 1.0e-8 < relative < 2.0e-8


def test_the_ranges_of_the_einstein_radius_and_the_images_bracket_their_nominal_values():
    """Every number is a Quantity with its range (A15c.5, A15c.7): the range contains the nominal value, and the solar GM's
    three-sigma range is carried through to the images."""
    theta_e = lens.einstein_radius_range_example()
    assert theta_e.lower < theta_e.value < theta_e.upper
    images = lens.image_angles(0.5, theta_e)
    for key in ("plus", "minus"):
        assert images[key].lower < images[key].value < images[key].upper
    mags = lens.magnifications(0.5)
    assert mags["total"].lower <= mags["total"].value <= mags["total"].upper
