"""The colour a spectrum makes (simulation/epistemic/colour.py): the CIE 1931 table, a black body's chromaticity, and the
Doppler shift's D^3 and lambda / D."""

from simulation.epistemic import colour


def test_the_table_is_the_cie_table_from_360_to_830_nm():
    rows = colour.colour_matching()
    assert len(rows) == 471 and abs(rows[0][0] - 360e-9) < 1e-15 and abs(rows[-1][0] - 830e-9) < 1e-15
    assert rows[170][1:] == (0.1655, 0.862, 0.04216)  # 530 nm, as the CIE prints it


def test_a_2700_k_black_body_has_its_known_chromaticity():
    x, y, z = colour.seen_xyz(colour.black_body(2700.0))
    s = x + y + z
    assert abs(x / s - 0.4599) < 5e-4 and abs(y / s - 0.4106) < 5e-4  # the Planckian locus at 2700 K


def test_the_doppler_shift_scales_the_integral_by_d_to_the_fourth_for_a_flat_spectrum_in_nu():
    # L_nu = constant: L'_nu' = D^3 L_nu, so each of X, Y, Z grows by D^3 exactly
    flat = lambda nu: 1e-12  # noqa: E731
    a, b = colour.seen_xyz(flat), colour.seen_xyz(flat, 2.0)
    assert all(abs(q / p - 8.0) < 1e-12 for p, q in zip(a, b))


def test_the_table_reads_within_its_stated_share():
    body = colour.black_body(5000.0)
    table = colour.Table(body)
    for d in (0.3, 1.0, 1.7, 4.2):
        exact, read = colour.seen_xyz(body, d), table(d)
        assert all(abs(r / e - 1.0) < 3e-3 for e, r in zip(exact, read) if e > 1e-30)
