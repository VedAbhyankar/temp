"""Engine values that a slot takes and no single I4 value gives: a word pair (K13's string ends, `ends fixed and fixed`)
and a plain number (K13's courant, A9.9; a dimensionless quantity the engine takes as a float).

A value of this kind is made by a builder of the form (K3's F.Build): the run calls the builder with the form's
arguments, and the Scene takes what it returns. The builder is named by its dotted path in the form.
"""


def word_pair(first, second):
    """The pair of a string's two ends, as the Scene takes it (A9.10): fixed, free or periodic at each end."""
    return (first, second)


def plain(number):
    """A dimensionless quantity as the float the Scene takes. Its range must be a point: a number the program states
    with an uncertainty is refused, since the engine's float holds no range (A0.9)."""
    if not (number.lower == number.value == number.upper):
        raise ValueError(f"a plain number takes no range, and the program gives {number.lower} to {number.upper}")
    return number.value
