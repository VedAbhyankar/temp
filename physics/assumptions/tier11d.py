"""Every assumption Tier 11d's engine adds, stated, with where it is enforced and checked, in
Tier 0's form. A11.54 to A11.56 and A11.63, the grid's materials and its readings, wait for
Tier 11c's grid; A11.64 to A11.66 are the simulation's."""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.electromagnetism.optics"
_BOUNDARY = "tests/test_tier11d_light_at_a_boundary.py::"
_WAVES = "tests/test_tier11d_waves_that_add.py::"
_RAYS = "tests/test_tier11d_rays.py::"
_BENT = "tests/test_tier11d_bent_and_spread.py::"
_GUIDED = "tests/test_tier11d_polarized_and_guided.py::"


def _a(number, title, statement, enforced, checked):
    return Assumption(
        f"A11.{number}", title, statement, [name if name.startswith("mathematics.") else f"{_PKG}.{name}" for name in enforced], checked
    )


ASSUMPTIONS = (
    _a(57, "Light at a flat boundary is a closed form",
       "Snell's law, Fresnel's coefficients for s- and p-light, the critical and Brewster angles, "
       "the evanescent depth and the frustrated transmission across a gap are closed forms in "
       "complex arithmetic, each range proven. Past the critical angle no wave crosses and |r| = 1.",
       ["fresnel.snell", "fresnel.critical_angle", "fresnel.transmittance",
        "fresnel.evanescent_depth"],
       [f"{_BOUNDARY}test_brewster_and_the_critical_angle_of_n_bk7",
        f"{_BOUNDARY}test_past_the_critical_angle_every_bit_reflects_and_none_crosses",
        f"{_BOUNDARY}test_light_tunnels_across_a_gap_by_two_roads_that_agree"]),
    _a(58, "Complex numbers carry a range on each part",
       "A complex number is two quantities of one dimension, each with its own range; a square "
       "root whose range reaches across the negative real axis is undecided and refused.",
       ["mathematics.geometry.complex_numbers.Complex", "mathematics.geometry.complex_numbers.sqrt"],
       [f"{_BOUNDARY}test_e_to_the_i_pi_agrees_with_minus_one",
        f"{_BOUNDARY}test_the_square_root_of_minus_one_is_i_and_its_wave_dies_away"]),
    _a(59, "Rays run straight, refract by Snell's law and split by Fresnel's weights",
       "In a uniform medium a ray is straight; at a surface it refracts by Snell's law, reflects "
       "wholly past the critical angle, and splits its power by Fresnel's unpolarized weights. A "
       "hit within the ranges of an edge, a graze or the critical angle is refused, and the media "
       "on either side of a surface must match the ray's own.",
       ["rays.trace", "rays._step", "rays._nearest", "rays.Flat.hits", "rays.Round.hits"],
       [f"{_RAYS}test_a_ray_at_30_degrees_into_n_bk7_turns_to_19_247_degrees",
        f"{_RAYS}test_split_rays_carry_fresnels_shares_and_add_to_the_whole",
        f"{_RAYS}test_the_scenes_media_must_match_where_a_ray_meets_a_surface"]),
    _a(60, "The ray model holds where the Fresnel number is large",
       "Rays are the wave's limit for apertures many wavelengths across, a^2/(lambda L) >> 1; each "
       "ray's lateral range carries the blur lambda L / a, an estimate from the first dark fringe.",
       ["rays.blur", "diffraction.fresnel_number"],
       [f"{_WAVES}test_a_round_lens_resolves_one_point_twenty_two_wavelengths_over_its_diameter"]),
    _a(61, "Rays in graded air follow the ray equation",
       "Where n varies, d/ds (n dr/ds) = grad n: in strata with n^2 linear in height the ray is a "
       "parabola, traced exactly and ended at the ground; elsewhere Stormer-Verlet steps it.",
       ["graded.trace_strata", "graded._holding", "graded._roots"],
       [f"{_BENT}test_over_a_hot_road_a_grazing_ray_turns_back_and_the_sky_is_seen_on_the_road",
        f"{_BENT}test_a_ray_where_n_squared_rises_linearly_is_a_parabola_and_verlet_follows_it_exactly"]),
    _a(62, "An index follows its material's dispersion formula within its fitted range",
       "A material's index at a wavelength comes from its dataset's formula (Sellmeier's, or "
       "Cauchy's as a labelled fit) and is refused outside the wavelengths the formula was fitted to.",
       ["indices.Dispersion.__call__", "rays.index_at"],
       [f"{_BENT}test_sellmeiers_formula_gives_n_bk7s_catalogue_indices_and_abbe_number"]),
    _a(67, "Inverse functions are enclosed through the forward ones",
       "exp, asin, acos, atan, atan2 and Bessel's J0 and J1 carry proven ranges: an inverse is "
       "bracketed by two angles whose proven sines lie either side of the value.",
       ["mathematics.special.trigonometric.exp", "mathematics.special.trigonometric.asin", "mathematics.special.trigonometric.atan2", "mathematics.special.trigonometric.bessel_zero"],
       [f"{_BOUNDARY}test_the_inverse_sines_hold_the_angle_they_came_from",
        f"{_BOUNDARY}test_exp_holds_the_float_exponential_and_refuses_a_number_too_large"]),
    _a(68, "A stack of layers is exact for one plane wave",
       "Each layer's characteristic matrix carries a plane wave of one wavelength across it "
       "exactly; a layer's thickness is zero or more.",
       ["layers.Layer", "layers.stack"],
       [f"{_BOUNDARY}test_a_quarter_wave_coating_of_the_ideal_index_cancels_the_reflection",
        f"{_BOUNDARY}test_airys_sum_and_the_layer_matrix_give_one_film_the_same_reflection"]),
    _a(69, "Light that interferes is coherent and monochromatic",
       "The parts of one beam keep a fixed phase to one another, and the field at a point is the "
       "sum of their phasors; the intensity is the sum's squared size.",
       ["interference.field_at", "interference.ether_fringe_shift", "interference.cherenkov_angle"],
       [f"{_WAVES}test_the_phasor_sum_of_two_point_sources_agrees_with_the_closed_form_far_away",
        f"{_WAVES}test_the_ether_wind_predicts_four_tenths_of_a_fringe_for_michelson_and_morley"]),
    _a(70, "Diffraction is computed by the scalar theory",
       "Light is one scalar wave, its polarization set aside; the integral over an aperture is "
       "summed by Gauss-Legendre panels with its error estimated by refinement, and Fresnel's "
       "approximation carries its bounded gap to the Rayleigh-Sommerfeld integral.",
       ["diffraction.line_aperture", "diffraction.round_obstacle", "diffraction.fresnel_integrals"],
       [f"{_WAVES}test_poissons_spot_is_as_bright_as_the_open_wave_on_the_axis",
        f"{_WAVES}test_the_slits_integral_agrees_with_fresnels_integrals"]),
    _a(71, "Matter's index is positive; a negative index is a what-if",
       "Every natural medium has n > 0. A negative index, epsilon and mu both negative (Veselago, "
       "1968), is allowed only at a surface that bends this assumption; its Fresnel weights are "
       "those of |n|.",
       ["rays.checked_index", "rays.reflected_share"],
       [f"{_GUIDED}test_matter_refuses_a_negative_index_unless_the_what_if_allows_it",
        f"{_GUIDED}test_a_slab_of_index_minus_one_images_a_point_perfectly_with_no_reflection"]),
    _a(72, "Lenses and mirrors in the paraxial limit",
       "Near the axis sin(theta) = theta, and a system acts on a ray's height and slope by a 2 x 2 "
       "matrix; an object at the focal point, or an afocal system's focal length, is refused.",
       ["paraxial.thin_lens_image", "paraxial._reciprocal", "paraxial.System.focal_length"],
       [f"{_RAYS}test_a_telescope_is_afocal_and_magnifies_angles_by_minus_fo_over_fe",
        f"{_RAYS}test_a_thin_lens_images_an_object_at_twice_its_focal_length_at_twice_its_focal_length"]),
    _a(73, "A drop and a prism turn rays by Snell's law at each face",
       "A sphere turns a ray with k inner reflections by 2(i - r) + k(pi - 2r), least at a closed "
       "form checked by bisection; a prism by its two faces, refused where the second reflects wholly.",
       ["deviation.least_incidence", "deviation.prism_deviation",
        "deviation.least_incidence_by_bisection"],
       [f"{_BENT}test_the_least_deviation_by_bisection_holds_the_closed_forms_incidence",
        f"{_BENT}test_a_prisms_least_deviation_gives_back_its_index_as_fraunhofer_measured_it"]),
    _a(74, "Air scatters as independent dipoles far smaller than the wavelength",
       "Each molecule scatters as Rayleigh's dipole, its cross-section from the gas's index; "
       "molecules scatter independently, and the atmosphere is a uniform shell for the air mass.",
       ["scattering.cross_section", "scattering.air_mass", "scattering.scattered_pattern"],
       [f"{_BENT}test_blue_scatters_four_and_a_third_times_as_strongly_as_red",
        f"{_BENT}test_the_air_mass_is_one_overhead_and_near_forty_at_the_horizon"]),
    _a(75, "Polarization is Jones's vector",
       "A steady beam's polarization is two phasors across it; polarizers and wave plates are "
       "ideal 2 x 2 matrices, and unpolarized light is an incoherent even mix of two crossed states.",
       ["polarization.Jones", "polarization.polarizer", "polarization.through"],
       [f"{_GUIDED}test_malus_law_is_the_polarizers_matrix_on_a_polarized_beam",
        f"{_GUIDED}test_a_third_polarizer_between_two_crossed_ones_lets_an_eighth_through"]),
    _a(76, "Guides keep light by total reflection or by conducting walls",
       "A fibre's core is denser than its cladding; a round step-index core holds one mode below "
       "J0's first zero; plates are perfect conductors, and a wave below its cutoff dies along them.",
       ["guides.numerical_aperture", "guides.single_mode", "guides.guided_speed"],
       [f"{_GUIDED}test_a_fibres_acceptance_and_its_single_mode_below_v_2_405",
        f"{_GUIDED}test_plates_ten_centimetres_apart_cut_off_below_1_49896_gigahertz"]),
)  # fmt: skip

TIER = 11  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
