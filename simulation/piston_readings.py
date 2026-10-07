"""Readings of a gas with a piston: the first law on the piston, the adiabat and the entropy a
compression produces, and the speed of a push carried through the gas to a far wall.

Each reads what the engine holds, the piston's books of work and the far wall's impulses, and
sets it beside its prediction (A12.94 to A12.96). The sandbox and tools/run_preset.py show
them. Derivation: docs/tier_notes/tier12.md, "A piston in the gas of discs" and "Sound".
"""

import math

from engine.tier12_thermodynamics import equations_of_state as states
from engine.tier12_thermodynamics import statistics
from engine.tier12_thermodynamics.moving_wall import EPSILON
from engine.tier12_thermodynamics.units import BOLTZMANN

EARLY, LATE = 0.25, 0.8  # the shares of a sound run before which and after which it averages


def _reach_along(gas, wall, moment):
    """The length the centres reach along the piston's axis at `moment` (A12.33, A12.94)."""
    r = 0.5 * gas.diameter.value
    far = gas.size[wall.axis] - r if wall.facing > 0 else r
    return abs(far - (wall.place(moment) + wall.facing * r))


def piston(scene, name):
    """The piston's books and the gas's state against the adiabat (A12.94, A12.95), or None for
    a gas without one.

    work: the work the piston has done, dU: the gas's change of energy, bound: the books'
    rounding bound; t0, t: the temperatures from the energy before and now, 2E / (d N k);
    adiabat: the adiabat's temperature at the volume now, the walls' excess allowed
    (A12.35), plain: without it, ideal: for points, T V^(2/d) constant; entropy: ΔS / k =
    (d/2) N ln(T / T_ad), and its range from the walls' estimate, read only once the piston
    rests and only for a gas that takes no heat (A12.97); heat: what thermal walls gave, J,
    booked beside the work, dU = W + Q."""
    gas = scene.gas(name)
    engine = gas.engine
    if not engine.bodies:
        return None
    wall = engine.bodies[0]
    start = engine.start_energy.value
    change, work, bound = wall.books(engine, start)
    heat = math.fsum(engine.wall_heat.values())  # A12.92: the heat the thermal walls gave
    adiabatic = all(p.kind != "thermal" for p in engine.planes) and not any(
        p.holes for p in engine.planes)  # fmt: skip
    if not adiabatic:  # A12.97: the books take the heat in; its rounding, 4 units a joule
        bound += 4.0 * EPSILON * (math.fsum(abs(q) for q in engine.wall_heat.values()) + start)
    resting = wall.times[-1] <= engine.now  # A12.97: the adiabat reads a gas at rest
    d, n, k = gas.axes, gas.count, BOLTZMANN.value
    t0 = 2.0 * start / (d * n * k)  # A12.1: all the energy is kinetic
    t = 2.0 * (start + change) / (d * n * k)
    sigma = gas.diameter.value
    sides = [s - sigma for s in gas.size]
    sides[wall.axis] = _reach_along(gas, wall, 0.0)  # the reach when the piston was set
    length = _reach_along(gas, wall, engine.now)
    adiabat, plain = states.adiabat_in_box(d, t0, n, sigma, sides, wall.axis, length)
    ideal = t0 * (sides[wall.axis] / length) ** (2.0 / d)
    before = math.prod(sides)
    now = before * length / sides[wall.axis]
    entropy = states.hard_body_entropy_change(d, n, t, adiabat)
    spread = abs(states.hard_body_entropy_change(d, n, t, plain) - entropy)
    return {
        "work": work, "heat": heat, "dU": change, "bound": bound,
        "books": abs(change - work - heat) <= bound, "adiabatic": adiabatic, "resting": resting,
        "t0": t0, "t": t, "adiabat": adiabat, "plain": plain, "ideal": ideal,
        "packing0": states.packing_fraction(n, 0.5 * sigma, before, d),
        "packing": states.packing_fraction(n, 0.5 * sigma, now, d),
        "entropy": entropy, "entropy_range": spread, "place": wall.place(engine.now),
        "speed": wall.speed(engine.now), "label": "proven books; the adiabat an estimate",
    }  # fmt: skip


def _wall_trace(gas, wall_name, end, bins):
    """The far wall's pressure in `bins` equal windows from 0 to `end`: its impulses over each
    window and over the measure its centres reach (A12.2, A12.33)."""
    engine = gas.engine
    times, impulses, _ = engine.hits[engine.plane(wall_name).name]
    size = engine.wall_size(wall_name)
    width = end / bins
    trace = [0.0] * bins
    for t, j in zip(times, impulses):
        if 0.0 <= t < end:
            trace[min(int(t / width), bins - 1)] += j
    return [x / (width * size) for x in trace]


def _rise(trace, end, p0, p2, arrival):
    """The front's rise at the far wall, read on either side of its arrival so that the
    noise before and after does not count: from the window after the last one below a tenth
    of the step (p0 to p2) before the arrival, to the first window at nine tenths after it,
    each read to a window's width; their difference, the rise's time (A12.97). None where
    the trace never passes them."""
    width = end / len(trace)
    tenth, nine = p0 + 0.1 * (p2 - p0), p0 + 0.9 * (p2 - p0)
    centres = [(i + 0.5) * width for i in range(len(trace))]
    below = [i for i, p in enumerate(trace) if p < tenth and centres[i] < arrival]
    above = [i for i, p in enumerate(trace) if p >= nine and centres[i] > arrival]
    if not below or not above:
        return None
    marks = [centres[below[-1] + 1] if below[-1] + 1 < len(trace) else None, centres[above[0]]]
    if None in marks:
        return None
    return {"tenth": marks[0], "nine tenths": marks[1], "rise": marks[1] - marks[0],
            "window": width}  # fmt: skip


def _arrival(trace, end):
    """The moment a step in the trace arrives, by the impulse balance: with p₀ the mean before
    EARLY of the run and p₂ the mean after LATE, a step from p₀ to p₂ at t* inside the window
    between gives ∫ (p - p₀) dt over the window = (p₂ - p₀)(t_LATE - t*), so
    t* = t_LATE - ∫ (p - p₀) dt / (p₂ - p₀). For a front whose profile is symmetric about its
    middle, t* is the middle's arrival (A12.96)."""
    bins = len(trace)
    width = end / bins
    centres = [(i + 0.5) * width for i in range(bins)]
    first = [p for t, p in zip(centres, trace) if t < EARLY * end]
    last = [p for t, p in zip(centres, trace) if t > LATE * end]
    window = [p for t, p in zip(centres, trace) if EARLY * end <= t <= LATE * end]
    p0, p2 = statistics.mean(first), statistics.mean(last)
    if p2 <= p0:
        return None, p0, p2
    start = (len(first)) * width
    excess = math.fsum((p - p0) * width for p in window)
    return start + len(window) * width - excess / (p2 - p0), p0, p2


def sound(scene, names, wall="right wall", bins=48):
    """A push's speed through the gases `names`, alike but for their seeds: each with a piston
    at the far side from `wall`, moved in at a steady speed from the start. The far wall's
    pressure, averaged over the gases, steps up when the front arrives; its moment by the
    impulse balance, its standard error by leaving out each gas in turn (the jackknife), and
    the speed L / t* set beside the front's speed from the Rankine and Hugoniot conditions,
    adiabatic (Laplace) and isothermal (Newton), each with the walls' thinning of the middle
    as its range (A12.35, A12.96); the small-push limits c and c_T beside. None while the run
    holds no step."""
    gases = [scene.gas(n) for n in names]
    first = gases[0]
    piston_wall = first.engine.bodies[0]
    end = first.engine.now
    if end <= 0.0:
        return None
    traces = [_wall_trace(g, wall, end, bins) for g in gases]
    mean = [statistics.mean(column) for column in zip(*traces)]
    arrival, p0, p2 = _arrival(mean, end)
    if arrival is None:
        return None
    length = _reach_along(first, piston_wall, 0.0)
    error = None
    if len(gases) >= 3:  # the jackknife over the seeds
        leave = []
        for i in range(len(gases)):
            rest = [statistics.mean(c) for c in zip(*(t for j, t in enumerate(traces) if j != i))]
            leave.append(_arrival(rest, end)[0])
        if all(x is not None for x in leave):
            centre = statistics.mean(leave)
            g = len(gases)
            error = math.sqrt((g - 1) / g * math.fsum((x - centre) ** 2 for x in leave))
    speed = length / arrival
    speed_error = None if error is None else speed * error / arrival
    k, m = BOLTZMANN.value, first.mass.value
    kelvin = first.temperature.value
    sigma = first.diameter.value
    sides = [s - sigma for s in first.size]
    eta = states.packing_fraction(first.count, 0.5 * sigma, math.prod(sides), first.axes)
    u = abs(piston_wall.stretches[0][1])
    share = states.wall_excess_share(first.axes, eta, sigma, sides)  # A12.35: the middle
    rows = {}
    fronts = (("Laplace: the adiabatic front", False), ("Newton: the isothermal front", True))
    if not first.meet:  # A12.97: with no meetings, no local equilibrium, so no front to predict
        fronts = ()
    for theory, isothermal in fronts:
        front = states.piston_front(first.axes, eta, kelvin, m, k, u, isothermal)[0]
        thinner = states.piston_front(first.axes, eta * (1.0 - share), kelvin, m, k, u,
                                      isothermal)[0]  # fmt: skip
        radius = abs(front - thinner)  # A12.35: the model's range, a bound
        gap = max(abs(speed - front) - radius, 0.0)  # the least separation the range allows
        verdict = "undecided" if not speed_error else statistics.verdict_of_separation(
            gap / speed_error)  # fmt: skip
        rows[theory] = {"prediction": front, "range": radius, "verdict": verdict,
                        "sigmas": None if not speed_error else gap / speed_error}  # fmt: skip
    step = 1e-6
    slope = ((eta + step) * states.z_of(first.axes, eta + step)
             - (eta - step) * states.z_of(first.axes, eta - step)) / (2.0 * step)  # fmt: skip
    limits = {"adiabatic c": states.sound_speed(first.axes, eta, kelvin, m, k),
              "isothermal c": math.sqrt(k * kelvin / m * slope)}  # fmt: skip
    return {
        "arrival": arrival, "arrival_error": error, "speed": speed, "speed_error": speed_error,
        "length": length, "p0": p0, "p2": p2, "trace": mean, "end": end, "packing": eta,
        "piston_speed": u, "limits": limits, "predictions": rows, "seeds": len(gases),
        "rise": _rise(mean, end, p0, p2, arrival), "meet": first.meet,
        "label": "statistical",
    }  # fmt: skip


def sound_groups(scene):
    """The gases alike but for their seeds whose piston still moves at the run's end, three
    or more to a group, each a list of names: the ensembles a sound reading averages, with
    the jackknife's standard error."""
    groups = {}
    for gas in scene.gases():
        bodies = gas.engine.bodies
        if not bodies or bodies[0].times[-1] < gas.engine.now:
            continue
        key = (gas.count, tuple(gas.size), gas.diameter.value, gas.temperature.value,
               repr(gas.pistons), repr(sorted(gas.wall_settings.items())), gas.walls_kind,
               gas.meet)  # fmt: skip
        groups.setdefault(key, []).append(gas.name)
    return [names for names in groups.values() if len(names) >= 3]


def report_lines(scene):
    """Each piston's readings as lines of text, for tools/run_preset.py."""
    lines = []
    for names in sound_groups(scene):
        found = sound(scene, names)
        if found is None:
            continue
        error = f" ± {found['speed_error']:.1f}" if found["speed_error"] else ""
        lines.append(
            f"  sound in {', '.join(names)}: the front at the far wall at "
            f"{found['arrival']:.4g} s over {found['length']:.4g} m: {found['speed']:.1f}"
            f"{error} m/s; pressure {found['p0']:.4g} -> {found['p2']:.4g}"
        )
        rise = found["rise"]
        if rise:
            lines.append(
                f"    the step rises from a tenth at {rise['tenth']:.4g} s to nine tenths at "
                f"{rise['nine tenths']:.4g} s, in {rise['rise']:.3g} s (windows of "
                f"{rise['window']:.2g} s); c and c_T, the small push's limits: "
                f"{found['limits']['adiabatic c']:.2f} and {found['limits']['isothermal c']:.2f} m/s"
            )
        if not found["meet"]:  # A12.97: Rankine and Hugoniot need meetings
            lines.append("    no front predicted: the molecules never meet, so the gas holds "
                         "no local equilibrium for Rankine and Hugoniot (A12.3 bent)")  # fmt: skip
        for theory, row in found["predictions"].items():
            far = "" if row["sigmas"] is None else f", {row['sigmas']:.1f} σ beyond the range"
            lines.append(f"    {theory}: {row['prediction']:.2f} ± {row['range']:.2f} m/s"
                         f"{far}: {row['verdict']}")  # fmt: skip
    for gas in scene.gases():
        found = piston(scene, gas.name)
        if found is None:
            continue
        heat = "" if found["adiabatic"] else f", Q = {found['heat']:.10g} J"
        lines.append(
            f"  piston of {gas.name}: W = {found['work']:.10g} J{heat}, dU = {found['dU']:.10g} J"
            f" (bound {found['bound']:.2g} J: {'kept' if found['books'] else 'broken'}); packing "
            f"{found['packing0']:.4f} -> {found['packing']:.4f}; T {found['t0']:.2f} -> "
            f"{found['t']:.2f} K"
        )
        if found["adiabatic"] and found["resting"]:  # A12.97: the adiabat reads a gas at rest
            lines.append(
                f"    adiabat {found['adiabat']:.2f} K (without the walls' excess "
                f"{found['plain']:.2f}, points {found['ideal']:.2f}); dS/k = "
                f"{found['entropy']:.3f} ± {found['entropy_range']:.3f}"
            )
    return lines
