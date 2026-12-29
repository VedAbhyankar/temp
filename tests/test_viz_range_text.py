"""The sandbox's text for a range that holds zero: a range wider than its midpoint is written as
the bound it proves, |x| ≤ r (owner note 42), in the figures the readouts and panels write."""

from viz.chrome.formatting import figure_text


def figure(value, radius, unit="m"):
    return {"value": value, "radius": radius, "unit": unit}


def test_the_owner_example_is_written_as_its_bound_with_its_unit():
    assert figure_text(figure(1.38778e-17, 1.2e-5)) == "|x| ≤ 1.3e-5 m"


def test_a_range_without_zero_is_written_as_before():
    assert figure_text(figure(2.0, 0.5, unit="1")) == "2 ± 0.5"
    assert figure_text(figure(2.0, 0.5)) == "2 ± 0.5 m"


def test_a_range_touching_zero_keeps_its_midpoint():
    assert figure_text(figure(1.0, 1.0)) == "1 ± 1 m"


def test_an_exact_zero_is_written_as_zero():
    assert figure_text(figure(0.0, 0.0)) == "0 m"


def test_values_alone_are_written_without_the_range():
    assert figure_text(figure(1.38778e-17, 1.2e-5), ranges=False) == "1.38778e-17 m"


def test_a_vector_writes_each_component_with_its_own_range():
    vector = {
        "unit": "m",
        "axes": 2,
        "components": [{"value": 40.8, "radius": 0.0}, {"value": 1.38778e-17, "radius": 1.2e-5}],
        "magnitude": None,
    }
    assert figure_text(vector) == "(40.8, |x| ≤ 1.3e-5) m"



def test_a_written_bound_is_rounded_up_never_down():
    # 1.2345e-05 to two digits is 1.3e-05: the written bound holds the true one.
    from mathematics.core.quantity import rounded_up, written_range

    assert rounded_up(1.2345e-05) >= 1.2345e-05
    assert written_range(1e-17, 1.2345e-05) == "|x| ≤ 1.3e-05"
    assert written_range(5.0, 0.0123).endswith("± 0.013")


def test_tables_keep_every_range_and_view_labels_are_terse():
    from viz.chrome.formatting import figure_text, value_with_range

    noisy = {"value": 20.0, "radius": 1e-12, "unit": "m"}
    assert figure_text(noisy) == "20 ± 1e-12 m"
    assert figure_text(noisy, terse=True) == "20 m"
    assert value_with_range(noisy) == "20"
    assert value_with_range(noisy, terse=False) == "20 ± 1e-12"
