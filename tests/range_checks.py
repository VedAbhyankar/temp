"""Shared checks for quantities that a test says are zero (owner note 42).

A value a test calls zero is asserted with the bound it proves, and that bound is checked
against the scale of the problem, so a loose range cannot pass as a zero."""


def assert_zero_within(value, bound, scale, fraction):
    """|value| is at most `bound`, and `bound` is at most `fraction` times `scale`.

    `scale` is the problem's own size in the value's unit (a field's strength, a speed the
    problem sets), so that the bound is small against what the test is about."""
    assert abs(value) <= bound, f"|{value!r}| is not within its bound {bound!r}"
    assert bound <= fraction * scale, (
        f"the bound {bound!r} is more than {fraction!r} of the scale {scale!r}"
    )
