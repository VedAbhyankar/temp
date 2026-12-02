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


def grid_cells(count, *more):
    """A field grid's cell counts, one for each axis, as the Scene's add_field_grid takes them (tuple(cells)): `cells 64`
    gives (64,), and a grid of two or three axes gives its counts in order, (64, 32) or (64, 32, 16). Each is a whole
    number of at least one cell."""
    counts = (count, *more)
    for n in counts:
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError(f"a grid's cell count is a whole number of at least 1, and the program gives {n!r}")
    return counts


def place_tuple(place):
    """A place as the tuple of its coordinates, as a Scene call takes it (`at` of a field source or a probe, the ends of
    a hole): a vector gives its components, and a quantity, which on a line is the place along its one axis (S18), gives
    the one coordinate. The unit of each coordinate is the slot's, checked where the program is (E4xx)."""
    if hasattr(place, "components"):
        return tuple(place.components)
    return (place,)


def pair(first, second):
    """Two quantities as the (low, high) tuple a Scene call takes (a copper tube's `extent`, K17): the pair `a and b`
    of a slot of type `pair UNIT`, each end a quantity of the slot's unit."""
    return (first, second)


def one_list(value):
    """A value as the tuple of one the Scene takes where it takes a list (the wavelengths, frequencies or gaps of an
    optical element, K19 to K22): a row states one value, and the tuple holds it."""
    return (value,)
