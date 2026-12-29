"""Text for the figures the simulation reads out, and tick marks for axes.
Presentation only: nothing here changes a value, it only writes it down.

A figure is a quantity's {"value", "radius", "unit"}; a vector's figure is
{"unit", "axes", "components", "magnitude"}, each component a {"value",
"radius"} in the one unit. Each is written component by component, every
component with its own range; a range that holds zero and is wider than its
midpoint is written as the bound it proves, |x| ≤ r (owner note 42). A force's unit, kg m/s^2, is written N; an
energy's, kg m^2/s^2, J; a power's, kg m^2/s^3, W."""

import math

from simulation.observables.readings import rounded_up

from simulation.observables.readings import AXIS_NAMES


def number(value, digits=6):
    """A value to `digits` significant digits, without a trailing exponent where
    plain notation is short."""
    if value == 0.0:
        return "0"
    text = f"{value:.{digits}g}"
    return text.replace("e+0", "e").replace("e-0", "e-")


def is_vector(figure):
    """Whether a figure is a vector's: components, each with its range."""
    return figure is not None and "components" in figure


def _value_text(part, digits, ranges=True, terse=False):
    if part["radius"] == 0.0 or not ranges:
        return number(part["value"], digits)
    value, radius = part["value"], part["radius"]
    if radius > abs(value):  # the range holds zero and outweighs the midpoint (owner note 42)
        bound = max(abs(value - radius), abs(value + radius))
        return f"|x| ≤ {number(rounded_up(bound), 2)}"
    if terse and not _reaches_last_figure(value, radius, digits):  # owner note 166: a range only where it changes a conclusion
        return number(value, digits)
    shown = number(rounded_up(radius), 2)
    return f"{_to_range(value, float(shown), digits)} ± {shown}"


def _to_range(value, radius, digits):
    """A value written to no more figures than its range supports: capped at the decimal place of the
    range's last written figure and at `digits` figures (for instance '0.55 ± 0.059').
    Writing only; the value itself is unchanged."""
    if radius <= 0.0 or not math.isfinite(radius) or value == 0.0 or not math.isfinite(value):
        return number(value, digits)
    one_figure = radius == float(f"{radius:.1g}")
    place = math.floor(math.log10(radius)) - (0 if one_figure else 1)  # the range's last written figure
    kept = min(digits, math.floor(math.log10(abs(value))) - place + 1)
    return number(value, max(kept, 1))


def _reaches_last_figure(value, radius, digits):
    """Whether a range of `radius` reaches the last of the `digits` significant figures written for `value`
    (half a unit of it or more); a smaller range is noise at that precision. The full range stays in the
    tooltips and the readings."""
    if value == 0.0:
        return True  # the range is the only figure there is
    last = 10.0 ** (math.floor(math.log10(abs(value))) - digits + 1)
    return radius >= 0.5 * last


def value_with_range(part, digits=6, terse=True):
    """One component or scalar part's value with its range, no unit: '20 ± 1e-12'. The
    labels on the view use it, so they write the range only where it reaches the last figure shown
    (terse; `terse=False` writes every range)."""
    return _value_text(part, digits, True, terse)


NAMED_UNITS = {
    "kg m/s^2": "N",  # the newton (Tier 2)
    "kg m^2/s^2": "J",  # the joule, a newton metre (Tier 3)
    "kg m^2/s^3": "W",  # the watt, a joule per second (Tier 3)
    "s A": "C",  # the coulomb, an ampere second (Tier 11a)
    "kg m^2/s^3 A": "V",  # the volt, a joule per coulomb
    "kg m/s^3 A": "V/m",  # the volt per metre, a newton per coulomb: E
    "kg/s^2 A": "T",  # the tesla, a newton per coulomb per metre per second: B
    "kg m/s^2 A": "T m",  # the tesla metre: the vector potential A
    "kg m^2/s^2 A": "Wb",  # the weber, a tesla square metre
    "kg m^2/s^2 A^2": "H",  # the henry, a weber per ampere
    "s^4 A^2/kg m^2": "F",  # the farad, a coulomb per volt
    "kg m^2/s^3 A^2": "Ω",  # the ohm, a volt per ampere
}  # the units the sandbox writes by their names


def unit_symbol(unit):
    """A unit as the sandbox writes it: the simulation's own text, except the
    units the simulation reads out as what they are, kg m/s^2 (A2.2), kg m^2/s^2
    and kg m^2/s^3 (A3.7), which the sandbox writes by their names: N, J and W; and
    Tier 11a's electrical units: C, V, V/m, T, T m, Wb, H, F and Ω."""
    return NAMED_UNITS.get(unit, unit)


def _unit_text(figure):
    return "" if figure["unit"] == "1" else f" {unit_symbol(figure['unit'])}"


def figure_text(figure, digits=6, unit=None, ranges=True, terse=False):
    """'2.021 ± 0.001 s': a figure's value, its error range, its unit. A
    vector's: '(40.8 ± 1e-12, 0 ± 3e-13) m', each component with its range.
    `unit` names the unit where its dimension alone would name it wrongly: a
    torque is kg m^2/s^2 as a joule is, and is written "N m"; an angular
    velocity, "rad/s". With `ranges` False, the values alone: '(40.8, 0) m'. With `terse` True (the
    labels drawn in the views), a range is written only where it reaches the last figure shown (owner
    note 166); the panel tables keep every range."""
    if figure is None:
        return "-"
    named = _unit_text(figure) if unit is None else f" {unit}"
    if is_vector(figure):
        parts = ", ".join(_value_text(part, digits, ranges, terse) for part in figure["components"])
        return f"({parts}){named}"
    return f"{_value_text(figure, digits, ranges, terse)}{named}"


def _range_of(part, digits):
    low, high = part["value"] - part["radius"], part["value"] + part["radius"]
    return f"{number(low, digits)} to {number(high, digits)}"


def range_text(figure, digits=6):
    """'2.020 to 2.022 s': the range a figure stands for. A vector's box:
    '(40.81 to 40.82, -0.001 to 0.002) m', axis by axis."""
    if figure is None:
        return "-"
    if is_vector(figure):
        parts = ", ".join(_range_of(part, digits) for part in figure["components"])
        return f"({parts}) {unit_symbol(figure['unit'])}"
    return f"{_range_of(figure, digits)} {unit_symbol(figure['unit'])}"


def component_names(stem, axes):
    """The names of a quantity's components: on a line the stem itself, x, v
    or a; in two or three axes x, y, z for a position, v_x, v_y, v_z for a
    velocity, a_x, a_y, a_z for an acceleration, F_x, F_y, F_z for a force."""
    if axes == 1:
        return [stem]
    if stem == "x":
        return list(AXIS_NAMES[:axes])
    return [f"{stem}_{name}" for name in AXIS_NAMES[:axes]]


def values_of(figure):
    """A vector figure's component values, as a tuple of numbers."""
    return tuple(part["value"] for part in figure["components"])


def component_figure(figure, axis):
    """One component of a vector's figure as a figure of its own."""
    part = figure["components"][axis]
    return {"value": part["value"], "radius": part["radius"], "unit": figure["unit"]}


def components_text(figure, names, digits=6):
    """'x = 40.8 ± 1e-12 m, y = 0 m': each component named, with its range."""
    if figure is None:
        return "-"
    return ", ".join(
        f"{name} = {figure_text(component_figure(figure, axis), digits)}"
        for axis, name in enumerate(names)
    )


def components_range_text(figure, names, digits=6):
    """'x 40.81 to 40.82 m, y -0.001 to 0.002 m': each component's range, named."""
    if figure is None:
        return "-"
    return ", ".join(
        f"{name} {range_text(component_figure(figure, axis), digits)}"
        for axis, name in enumerate(names)
    )


def body_label(body):
    """A body's name as the sandbox shows it: with its mass, for a body that
    has one (Tier 2), "Cart · 20 kg"."""
    if "mass" not in body:
        return body["name"]
    return f"{body['name']} · {number(body['mass']['value'], 6)} kg"


def verdict_text(validated):
    return {True: "validated", False: "refuted", None: "undetermined"}[validated]


def nice_step(span, target=6):
    """A step of 1, 2 or 5 times a power of ten giving about `target` ticks."""
    if span <= 0.0 or not math.isfinite(span):
        return 1.0
    raw = span / target
    power = 10.0 ** math.floor(math.log10(raw))
    for multiple in (1.0, 2.0, 5.0, 10.0):
        if raw <= multiple * power:
            return multiple * power
    return 10.0 * power


def ticks(low, high, target=6):
    """Tick values between low and high, on a 1-2-5 step."""
    step = nice_step(high - low, target)
    first = math.ceil(low / step) * step
    found = []
    value = first
    while value <= high + step * 1e-9 and len(found) < 200:
        found.append(0.0 if abs(value) < step * 1e-9 else value)
        value += step
    return found


def nice_ceiling(value):
    """The smallest of 1, 2, 5 times a power of ten at or above value."""
    if value <= 0.0:
        return 1.0
    power = 10.0 ** math.floor(math.log10(value))
    for multiple in (1.0, 2.0, 5.0, 10.0):
        if value <= multiple * power * (1 + 1e-12):
            return multiple * power
    return 10.0 * power


def typed(value, resolution):
    """`value` written as a person would type it with a pointer whose smallest
    step is `resolution`: to the decimal place of that step, so a body dragged
    across a view 100 pixels to the metre lands at 2.35 m, and 2.3517621 m is
    never sent. Plain decimals, a negative zero written as zero."""
    if not (math.isfinite(value) and math.isfinite(resolution)) or resolution <= 0.0:
        raise ValueError(f"no typed value for {value!r} at a resolution of {resolution!r}")
    places = max(0, -math.floor(math.log10(resolution)))
    text = f"{round(value, places):.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if float(text) == 0.0 else text
