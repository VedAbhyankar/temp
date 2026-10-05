"""Text for the figures the simulation reads out, and tick marks for axes.
Presentation only: nothing here changes a value, it only writes it down."""

import math


def number(value, digits=6):
    """A value to `digits` significant digits, without a trailing exponent where
    plain notation is short."""
    if value == 0.0:
        return "0"
    text = f"{value:.{digits}g}"
    return text.replace("e+0", "e").replace("e-0", "e-")


def figure_text(figure, digits=6):
    """'2.021 ± 0.001 s': a figure's value, its error range, its unit."""
    if figure is None:
        return "-"
    unit = "" if figure["unit"] == "1" else f" {figure['unit']}"
    if figure["radius"] == 0.0:
        return f"{number(figure['value'], digits)}{unit}"
    return f"{number(figure['value'], digits)} ± {number(figure['radius'], 2)}{unit}"


def range_text(figure, digits=6):
    """'2.020 to 2.022 s': the range a figure stands for."""
    if figure is None:
        return "-"
    low, high = figure["value"] - figure["radius"], figure["value"] + figure["radius"]
    return f"{number(low, digits)} to {number(high, digits)} {figure['unit']}"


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
