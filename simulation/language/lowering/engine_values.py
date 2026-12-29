"""Engine values that a slot takes and no single I4 value gives: a word pair (K13's string ends, `ends fixed and fixed`)
and a plain number (K13's courant, A9.9; a dimensionless quantity the engine takes as a float).

A value of this kind is made by a builder of the form (K3's F.Build): the run calls the builder with the form's
arguments, and the Scene takes what it returns. The builder is named by its dotted path in the form.
"""

import math

from mathematics.core.quantity import Quantity


def word_pair(first, second):
    """The pair of a string's two ends, as the Scene takes it (A9.10): fixed, free or periodic at each end."""
    return (first, second)


def plain(number):
    """A dimensionless quantity as the float the Scene takes. The Scene's float holds no range, so a number stated
    with an uncertainty is refused (A0.9); a decimal the program writes (0.9) is taken at its binary64 value, its range
    being the rounding of the decimal, at most two units in the last place across (the integrator's ruling of
    2026-12-02: the range of a literal is no uncertainty of the program)."""
    if number.upper - number.lower > 2.0 * math.ulp(number.value):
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


def quantity_list(**parts):
    """A list of quantities of one unit as the tuple the Scene takes (the wavelengths of a ray, the frequencies of
    plates, the gaps of a gap; decision A11.1): `v0`, `v1`, ... in the order the program writes them."""
    return tuple(parts[f"v{k}"] for k in range(len(parts)))


def vector_of(**parts):
    """A vector of as many components as the program writes (decision A11.12): a hole's corner on a wall, one
    coordinate for each of the wall's other axes."""
    from mathematics.geometry.vector import Vector

    return Vector(*quantity_list(**parts))


def counts(**parts):
    """A tuple of whole numbers, as the Scene takes a grid's cells, one count for each axis (decision A11.6)."""
    return grid_cells(*(int(parts[f"v{k}"]) for k in range(len(parts))))


def _rows(parts):
    """The tuples a list builder's arguments hold: `t{row}_{member}` in the order of the program's tuples."""
    rows: dict = {}
    for key, value in parts.items():
        row, _, member = key[1:].partition("_")
        rows.setdefault(int(row), {})[int(member)] = value
    return [tuple(rows[r][m] for m in sorted(rows[r])) for r in sorted(rows)]


def tuple_list(**parts):
    """A list of tuples of quantities, as the Scene takes them (the piston's stretches, (duration, speed) each, K23)."""
    return _rows(parts)


def float_list(**parts):
    """A list of tuples of plain numbers, each in SI base units, as the Scene takes them (a van der Waals fluid's legs,
    (duration in s, temperature, volume), K23); each member as `plain` takes it."""
    return [tuple(plain(member) for member in row) for row in _rows(parts)]


def member(chain, number):
    """The id of the mass of a chain at its place in the chain, counted from 1 at the chain's start (decision A11.15):
    the body a strike gives its velocity."""
    if isinstance(number, bool) or not isinstance(number, int) or not 1 <= number <= len(chain):
        raise ValueError(f"a chain of {len(chain)} masses has no mass number {number!r}")
    return chain[number - 1]


def point_release(cells, cell, diffusivity, released, centre=None):
    """The start of a dye grid (decision A11.19): 1 kg/m^2 let go at the origin `released` seconds before the start and
    spread with `diffusivity`, the closed form c = exp(-x^2 / (4 D t)) / sqrt(4 pi D t) of 13a.0 at each place of the
    window. The window has `cells` places spaced `cell`, centred on `centre` (zero unless given), as add_field takes
    them (A13a.0.2). The concentrations are in kg/m^3."""
    from physics.continuum import diffusion
    from physics.thermodynamics.units import KILOGRAM_PER_CUBIC_METRE

    shift = 0.0 if centre is None else centre.value
    return [Quantity(diffusion.gaussian(shift + x, diffusivity.value, released.value), KILOGRAM_PER_CUBIC_METRE)
            for x in diffusion.positions(cells, cell.value)]


def si_pair(first, second):
    """Two quantities as the pair of their SI numbers, as the Scene takes a fluid's critical point (T_c in K, P_c in Pa;
    decision A11.14). The Scene's floats hold no range, so each is taken as `plain` takes a number."""
    return (plain(first), plain(second))


def components(vector):
    """A vector as the tuple of its components, as a Scene call takes a list of quantities (body_in_space's three
    principal moments): the unit of each is the slot's, checked where the program is (E4xx)."""
    return tuple(vector.components)


def ellipsoid(semi_axes):
    """The uniform ellipsoid of a vector of three semi-axes (body_in_space's `shape`, A6.16)."""
    from physics.rotation.space import Ellipsoid

    return Ellipsoid(*semi_axes.components)


_UNIT_AXES = {"x": 0, "y": 1, "z": 2}


def quaternion_about(axis, angle):
    """The unit quaternion that turns by `angle` about one of the scene's axes, `x`, `y` or `z` (A6.17): the orientation
    body_in_space starts from."""
    from mathematics.core.quantity import Quantity
    from mathematics.geometry.vector import Vector3
    from physics.rotation.space import Quaternion

    one, zero = Quantity(1.0), Quantity(0.0)
    place = _UNIT_AXES[axis.split("_")[0]]
    return Quaternion.about(Vector3(*(one if k == place else zero for k in range(3))), angle)


def orbiters(**given):
    """The orbiters of a body in space, each a point mass on a circle about its centre (A6.21): `first_*` and
    `second_*` hold the name, GM, radius and rate of each stated, in that order."""
    from simulation.mixins.bodies_in_space import Orbiter

    made = []
    for prefix in ("first", "second"):
        if f"{prefix}_name" in given:
            made.append(Orbiter(given[f"{prefix}_name"], given[f"{prefix}_gm"], given[f"{prefix}_radius"],
                                given[f"{prefix}_rate"]))
    return made


def _coordinates(value) -> list:
    """One coordinate or a list of them, as the Scene takes a system's coordinates: a list of quantities."""
    if isinstance(value, Quantity):
        return [value]
    return list(value)


def start_state(q, rate) -> tuple:
    """The start of a system in generalized coordinates (A10.17): (q, q_dot), each a list with one quantity per
    coordinate. `q` and `rate` are the program's `start` and `start_rate` lists (Tier 10, sprint K13)."""
    return _coordinates(q), _coordinates(rate)


def _si(q):
    """A quantity as its binary64 value in SI units, as the retarded paths take it (A11.43): a range wider than the
    rounding of a decimal is refused, as `plain` refuses it."""
    if q.upper - q.lower > 2.0 * math.ulp(q.value) + 1e-300:
        raise ValueError(f"a charge's path takes no range, and the program gives {q.lower} to {q.upper}")
    return q.value


def _si_tuple(v):
    return tuple(_si(c) for c in getattr(v, "components", (v,)))


def charge_path(motion, place, velocity=None, amplitude=None, angular_frequency=None, phase=None, duration=None,
                since=None):
    """The given path of a driven charge (A11.43, A11.53; decision A11.4): at rest, uniform, oscillating, starting
    (rest, then a steady push to `velocity` over `duration`) or stopping (the mirror). The retarded paths take plain
    floats in SI units and three components; a vector of two takes 0 for z."""
    from physics.electromagnetism.fields_that_move import retarded

    at = _si_tuple(place)
    if motion == "rest":
        return retarded.Rest(at)
    if motion == "uniform":
        return retarded.Uniform(at, _si_tuple(velocity), 0.0 if since is None else _si(since))
    if motion == "oscillating":
        return retarded.Oscillating(at, _si_tuple(amplitude), _si(angular_frequency),
                                    0.0 if phase is None else float(getattr(phase, "value", phase)))
    if motion == "starting":
        return retarded.Starting(at, _si_tuple(velocity), _si(duration))
    if motion == "stopping":
        return retarded.Stopping(at, _si_tuple(velocity), _si(duration))
    raise ValueError(f"a driven charge's motion is rest, uniform, oscillating, starting or stopping, not {motion!r}")
