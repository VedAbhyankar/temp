"""Readings of the scene's gases: temperature, pressure, the speeds' distribution and the
share of places still proven, each labelled "proven" or "statistical" (A12.28).

They read what the engine's gas holds, its energy, the walls' impulses, the meetings'
virial sum and the snapshots of its velocities, and set each beside its prediction with a
verdict at 3 and 5 standard errors (A12.7). The sandbox and tools/run_preset.py show them.
Derivation: docs/notes/tier_notes/tier12.md, "Temperature is shared energy" and "Pressure is
momentum delivered".
"""

import math

from mathematics.core.quantity import Quantity
from physics.thermodynamics import diagnostics, distributions, fluctuations
from mathematics.spectral import montecarlo
from mathematics.spectral import statistics
from physics.thermodynamics import equations_of_state as states
from physics.electromagnetism.charge.units import SPEED_OF_LIGHT
from physics.thermodynamics.units import BOLTZMANN, KELVIN
from physics.continuum import blast as strong_blast
from simulation.observables import piston_readings


def isolated(gas):
    """Whether the gas exchanges no energy: every wall keeps the speed, every meeting elastic."""
    engine = gas.engine
    return engine.restitution is None and not engine.bodies and all(
        p.kind != "thermal" and not p.holes for p in engine.planes
    )  # A12.94: a moving wall does work on the gas


def temperature(scene, name):
    """The gas's temperature (A12.1, A12.28).

    An isolated gas: T = 2 E / (d N k) from its energy at the start, which every event keeps,
    proven; the computed energy's drift since is given beside it. A gas with thermal walls:
    the mean over its snapshots with a block-averaged standard error, statistical."""
    gas = scene.gas(name)
    engine = gas.engine
    work = math.fsum(w.work() for w in engine.bodies)  # A12.94: a piston's work is no drift
    drift = (engine.energy().value - work) / engine.start_energy.value - 1.0
    if isolated(gas):  # A12.28: the energy is kept, so the temperature is proven
        value = diagnostics.temperature_of_energy(engine.start_energy, gas.count, gas.axes)
        return {"value": value, "error": None, "label": "proven", "drift": drift}
    if len(gas.snapshots) >= 8:  # A12.28: an average over snapshots is a statistic
        found = diagnostics.mean_temperature([v for _, v in gas.snapshots], gas.axes, _masses(gas))
        return {"value": Quantity(found.value, KELVIN), "error": found.error,
                "label": "statistical", "drift": drift}  # fmt: skip
    inside = engine.velocities_inside()
    found = diagnostics.mean_temperature([inside], gas.axes, _masses(gas), blocks=False)
    return {"value": Quantity(found, KELVIN), "error": None, "label": "an instant", "drift": drift}


def pressure(scene, name):
    """The walls' pressure from the settling time to now, Z = P V / (N k T), and both set
    beside the equation of state's Z and the ideal gas's 1 (A12.2, A12.19, A12.33, A12.35).

    The walls hold extra discs against them (A12.35), so N / V on the box the centres reach
    overstates the middle's density. Two comparisons are given. Always: Z on the reach beside
    (1 - s) Z(η (1 - s)), with s the walls' share to first order and s's whole effect on Z
    joined to the standard error as the estimate's own uncertainty. With snapshots: the
    middle's density, block-averaged, and P / (ρ k T) beside the equation of state there."""
    gas = scene.gas(name)
    engine = gas.engine
    start, end = gas.settle, engine.now
    if end <= start or any(p.holes for p in engine.planes):  # A12.34: a leaking gas has no
        return None  # steady count, so no one pressure
    if engine.bodies:  # A12.94: a piston changes the volume; piston_readings reads it
        return None
    walls = {p.name: engine.pressure(p.name, start, end) for p in engine.planes}
    mean = statistics.mean([w.value for w in walls.values()])
    error = math.sqrt(math.fsum(w.error**2 for w in walls.values())) / len(walls)
    kelvin = temperature(scene, name)["value"].value
    volume = engine.volume()
    per = gas.count * BOLTZMANN.value * kelvin / volume  # N k T / V
    sigma = gas.diameter.value
    eta = states.packing_fraction(gas.count, 0.5 * sigma, volume, gas.axes)
    z, z_error = mean / per, error / per
    low, high = engine.reach()
    sides = [hi - lo for lo, hi in zip(low, high)]
    share = states.wall_excess_share(gas.axes, eta, sigma, sides)
    unshifted = states.z_of(gas.axes, eta)
    predicted = states.reach_z(gas.axes, eta, sigma, sides)  # A12.35: the walls' excess
    widened = math.hypot(z_error, unshifted - predicted)  # A12.35: the shift, an estimate
    virial = diagnostics.virial_pressure(gas.count, kelvin, gas.axes, volume, engine.virial, end)
    return {
        "walls": walls, "mean": mean, "error": error, "window": (start, end),
        "packing": eta, "z": z, "z_error": z_error, "z_predicted": predicted,
        "z_unshifted": unshifted, "excess_share": share, "z_range": widened,
        "model": "Henderson" if gas.axes == 2 else "Carnahan and Starling",
        "verdict": _verdict(z, widened, predicted), "ideal_verdict": _verdict(z, z_error, 1.0),
        "middle": _middle(gas, mean, error, kelvin),
        "virial_z": virial / per, "label": "statistical",
    }  # fmt: skip


def _middle(gas, mean, error, kelvin):
    """The middle's packing, and P / (ρ k T) beside the equation of state at it, with the
    walls' and the density's standard errors joined; None with too few snapshots (A12.6,
    A12.35). mean, error: the walls' pressure and its standard error."""
    found = [m for m in gas.middles if m is not None]
    if len(found) < statistics.MIN_BLOCKS:  # A12.6: a block average needs its blocks
        return None
    density, density_error, _ = statistics.block_average(found)
    sigma = gas.diameter.value
    one = math.pi * sigma**2 / 4.0 if gas.axes == 2 else math.pi * sigma**3 / 6.0
    eta = density * one
    k_t = BOLTZMANN.value * kelvin
    model = states.z_of(gas.axes, eta)
    slope = (states.z_of(gas.axes, eta + 1e-6) - states.z_of(gas.axes, eta - 1e-6)) / 2e-6
    # P - ρ k T Z(η) moves with ρ by k T (Z + η Z'): the density's error enters through it
    spread = math.hypot(error, k_t * (model + eta * slope) * density_error)
    z, z_error = mean / (density * k_t), spread / (density * k_t)
    return {"packing": eta, "packing_error": density_error * one, "z": z, "z_error": z_error,
            "z_predicted": model, "verdict": _verdict(z, z_error, model),
            "snapshots": len(found)}  # fmt: skip


def _verdict(found, error, prediction):
    if not error:
        return "undecided"
    return statistics.verdict_of_separation((found - prediction) / error)  # A12.7


def speeds(scene, name, bins=21):
    """The snapshots' speeds against the shell of fixed energy (an isolated gas) and against
    Maxwell and Boltzmann at the gas's temperature, by the chi-squared test (A12.8, A12.9)."""
    gas = scene.gas(name)
    found = [math.sqrt(sum(c * c for c in v)) for _, vs in gas.snapshots for v in vs]
    if len(found) < 5 * bins:  # A12.8: five expected in every bin
        return None
    engine, m = gas.engine, gas.mass.value
    kelvin = temperature(scene, name)["value"].value
    references = {"maxwell-boltzmann": distributions.maxwell_boltzmann(gas.axes, m, kelvin,
                                                                        BOLTZMANN.value)}  # fmt: skip
    if isolated(gas):
        references["shell"] = distributions.shell_marginal(
            gas.axes, gas.count, m, engine.start_energy.value
        )
    rows = {}
    for key, cumulative in references.items():
        counts, expected, chi2, degrees, tail = distributions.speed_test(found, cumulative, bins)
        rows[key] = {"counts": counts, "expected": expected, "chi_squared": chi2,
                     "degrees": degrees, "tail": tail, "verdict": statistics.verdict(tail)}  # fmt: skip
    return {"speeds": len(found), "snapshots": len(gas.snapshots), "tests": rows,
            "label": "statistical"}  # fmt: skip


def speed_histogram(scene, name, bins=20, points=80):
    """The speeds of the gas's discs now, in `bins` equal bins, beside Maxwell and Boltzmann's
    curve at the gas's temperature, as plain numbers for the sandbox to draw (A12.8, A12.9).

    In a plane the curve is Rayleigh's f(v) = (m v / k T) exp(-m v² / 2 k T), in space Maxwell's
    4π (m / 2π k T)^(3/2) v² exp(-m v² / 2 k T); here it is the derivative of the engine's
    cumulative share, so it is the same law the chi-squared test uses. Each bin's counting
    error is √n on its count; the curve's band is the √ of its expected count in a bin (A12.8:
    counts in a bin are Poisson). The top of the axis is 3.5 root-mean-square speeds, or the
    fastest disc if faster."""
    gas = scene.gas(name)
    found = [math.sqrt(sum(c * c for c in v)) for v in gas.engine.velocities_inside()]
    m, k = gas.mass.value, BOLTZMANN.value
    reading = temperature(scene, name)
    kelvin = reading["value"].value
    cumulative = distributions.maxwell_boltzmann(gas.axes, m, kelvin, k)
    top = 3.5 * math.sqrt(gas.axes * k * kelvin / m)  # 3.5 root-mean-square speeds
    top = max(top, max(found, default=0.0) * 1.0000001)
    width = top / bins
    counts = [0] * bins
    for speed in found:
        counts[min(int(speed / width), bins - 1)] += 1
    edges = [width * i for i in range(bins + 1)]
    expected = [len(found) * share for share in distributions.bin_probabilities(cumulative, edges)]
    half = 0.5 * width / 50.0  # a short step for the derivative of the cumulative share

    def density(v):  # per unit speed, from the cumulative share's central difference
        low = max(0.0, v - half)
        return (cumulative(v + half) - cumulative(low)) / (v + half - low)

    curve = []
    for i in range(points + 1):
        v = top * i / points
        n = len(found) * width * density(v)  # the expected count in a bin of width `width`
        curve.append({"speed": v, "count": n, "low": max(0.0, n - math.sqrt(n)),
                      "high": n + math.sqrt(n)})  # fmt: skip
    return {
        "axes": gas.axes, "form": "Rayleigh" if gas.axes == 2 else "Maxwell",
        "count": len(found), "temperature": kelvin, "temperature_label": reading["label"],
        "edges": edges, "counts": counts, "errors": [math.sqrt(n) for n in counts],
        "expected": expected, "curve": curve, "top": top, "label": "an instant",
        "peak": distributions.most_probable_speed(gas.axes, m, kelvin, k),
    }  # fmt: skip


def gauges(scene, name):
    """The gas's gauges as plain numbers with their labels: the pressure on each wall with its
    block-average standard error, the temperature (and the one the kinetic energy gives now),
    and the compressibility factor Z = P V / (N k T) beside the equation of state's, read at
    the middle's density where the snapshots give it (A12.2, A12.35). The pressures are None
    until the settling time has passed, and while the walls leak (A12.34)."""
    gas = scene.gas(name)
    unit = "N/m" if gas.axes == 2 else "Pa"
    t = temperature(scene, name)
    inside = gas.engine.velocities_inside()  # A12.34: the discs that passed out hold no share
    now = diagnostics.mean_temperature([inside], gas.axes, [gas.mass.value] * len(inside),
                                       blocks=False)  # T = m Σ v² / (d N k), over the discs inside
    found = {"axes": gas.axes, "unit": unit, "temperature": t["value"].value,
             "temperature_error": t["error"], "temperature_label": t["label"],
             "temperature_now": now, "walls": [], "mean": None, "z": None,
             "leaks": any(p.holes for p in gas.engine.planes)}  # fmt: skip
    p = pressure(scene, name)
    if p is None:
        return found
    found["walls"] = [{"name": key, "value": w.value, "error": w.error}
                      for key, w in p["walls"].items()]  # fmt: skip
    found.update(mean=p["mean"], mean_error=p["error"], window=p["window"])
    middle = p["middle"]
    if middle:  # A12.35: the middle's density is the one the gas's pressure answers to
        z = {"where": "the middle", "packing": middle["packing"], "value": middle["z"],
             "error": middle["z_error"], "model_value": middle["z_predicted"],
             "verdict": middle["verdict"]}  # fmt: skip
    else:  # A12.35: with no middle, the reach's Z against the walls' excess allowed
        z = {"where": "the whole box", "packing": p["packing"], "value": p["z"],
             "error": p["z_range"], "model_value": p["z_predicted"], "verdict": p["verdict"]}  # fmt: skip
    z.update(model=p["model"], ideal_verdict=p["ideal_verdict"])
    found["z"] = z
    return found


def _masses(gas):
    """Each disc's mass, as many as the gas has discs; a snapshot of fewer zips with its own."""
    return [gas.mass.value] * gas.count


def effusion(scene, name, bins=11):
    """The speeds of the discs that passed out through holes in the walls after the settling
    time, against the flux through a hole, ∝ v^d e^(-m v²/2kT), and against Maxwell and
    Boltzmann's density inside, by the chi-squared test (A12.8, A12.34)."""
    gas = scene.gas(name)
    found = [p[3] for plane in gas.engine.planes for p in plane.passes if p[0] >= gas.settle]
    if len(found) < 5 * bins:  # A12.8: five expected in every bin
        return None
    kelvin = gas.wall_temperature or temperature(scene, name)["value"].value
    m, k = gas.mass.value, BOLTZMANN.value
    references = {
        "flux through a hole": distributions.effusion(gas.axes, m, kelvin, k),
        "maxwell-boltzmann inside": distributions.maxwell_boltzmann(gas.axes, m, kelvin, k),
    }
    rows = {}
    for key, cumulative in references.items():
        counts, expected, chi2, degrees, tail = distributions.speed_test(found, cumulative, bins)
        rows[key] = {"counts": counts, "expected": expected, "chi_squared": chi2,
                     "degrees": degrees, "tail": tail, "verdict": statistics.verdict(tail)}  # fmt: skip
    peak = distributions.most_probable_speed(gas.axes, m, kelvin, k, extra=1)
    return {"passed": len(found), "tests": rows, "peak": peak, "label": "statistical"}


def predictability(scene, name):
    """The share of discs whose place is proven, the meetings per disc, and why the others
    were lost (A12.5)."""
    engine = scene.gas(name).engine
    lost = dict(engine.lost)
    return {"proven": engine.proven_fraction(), "collisions_per_disc": engine.collisions_per_disc(),
            "lost": lost, "lost_count": sum(lost.values()), "events": engine.events}  # fmt: skip


def reversals(scene, name):
    """Each reversal of the gas: the moment, meetings per disc and share proven at the turn,
    and at its return the miss from the start in diameters, the discs proven back, and the
    meetings after which each lost disc's proof ended (A12.3, A12.5)."""
    return [dict(turn) for turn in scene.gas(name).turns]


def drawing(scene):
    """What the sandbox draws of each gas: its box and every disc's nominal place, radius and
    speed, plain numbers on the scene's axes. A gas in space is drawn on the plane of x and y
    (A12.30)."""
    found = []
    for gas in scene.gases():
        engine = gas.engine
        discs = []
        for index, velocity in enumerate(engine.velocities()):
            place = gas.place(index)
            speed = math.sqrt(sum(c * c for c in velocity))
            discs.append((place[0], place[1], engine.discs[index].r, speed))
        pistons = [(w.axis, gas.low[w.axis] + w.place(engine.now)) for w in engine.bodies]
        found.append({"name": gas.name, "low": list(gas.low), "size": list(gas.size),
                      "discs": discs, "top_speed": max((d[3] for d in discs), default=0.0),
                      "pistons": pistons})  # fmt: skip
    return found


def report_lines(scene):
    """Each gas's readings as lines of text, for tools/run_preset.py."""
    lines = []
    for gas in scene.gases():
        t = temperature(scene, gas.name)
        error = f" ± {t['error']:.3g}" if t["error"] else ""
        lines.append(f"  gas {gas.name}: {gas.count} discs, T = {t['value'].value:.6g}{error} K "
                     f"({t['label']}; energy drift {t['drift']:.2e})")  # fmt: skip
        p = predictability(scene, gas.name)
        lines.append(f"    {p['events']} events, {p['collisions_per_disc']:.2f} meetings per disc, "
                     f"{100 * p['proven']:.1f}% of places proven")  # fmt: skip
        if p["lost_count"]:
            why = ", ".join(f"{n} by {reason}" for reason, n in p["lost"].items() if n)
            lines.append(f"    {p['lost_count']} places lost (A12.5): {why}")
        for turn in reversals(scene, gas.name):
            lines.append(f"    reversed at {turn['at'] * 1e12:.6g} ps after "
                         f"{turn['collisions']:.2f} meetings per disc, "
                         f"{100 * turn['proven']:.0f}% proven")  # fmt: skip
            back = turn.get("return")
            if back is None:
                continue
            lost = back["lost after"]
            after = (f"; proofs lost after {lost[len(lost) // 2]} meetings (median), "
                     f"{lost[0]} to {lost[-1]}") if lost else ""  # fmt: skip
            lines.append(f"    back at {turn['returns at'] * 1e12:.6g} ps: miss {back['rms']:.3g} "
                         f"diameters rms, {back['largest']:.3g} largest; {back['held']} disc{'' if back['held'] == 1 else 's'} "
                         f"proven back at their start, {100 * back['proven']:.0f}% proven"
                         f"{after}")  # fmt: skip
        found = pressure(scene, gas.name)
        if found:
            lines.append(
                f"    pressure {found['mean']:.5g} ± {found['error']:.2g}; Z = {found['z']:.4f} ± "
                f"{found['z_error']:.4f} at packing {found['packing']:.4f}; {found['model']} "
                f"{found['z_unshifted']:.4f}, with the walls' excess {found['z_predicted']:.4f} "
                f"(range ± {found['z_range']:.4f}): {found['verdict']}; ideal 1: "
                f"{found['ideal_verdict']}; virial Z {found['virial_z']:.4f}"
            )
            middle = found["middle"]
            if middle:
                lines.append(
                    f"    the middle: packing {middle['packing']:.4f} ± "
                    f"{middle['packing_error']:.4f}, P/(ρkT) = {middle['z']:.4f} ± "
                    f"{middle['z_error']:.4f}; {found['model']} {middle['z_predicted']:.4f}: "
                    f"{middle['verdict']}"
                )
        beam = effusion(scene, gas.name)
        if beam:
            lines.append(f"    {beam['passed']} discs out through holes; the flux's peak "
                         f"{beam['peak']:.1f} m/s")  # fmt: skip
            for key, row in beam["tests"].items():
                lines.append(f"    speeds out against the {key}: chi-squared "
                             f"{row['chi_squared']:.2f} at {row['degrees']} degrees, tail "
                             f"{row['tail']:.3g}: {row['verdict']}")  # fmt: skip
        histogram = speeds(scene, gas.name)
        for key, row in (histogram or {"tests": {}})["tests"].items():
            lines.append(f"    speeds against {key}: chi-squared {row['chi_squared']:.2f} at "
                         f"{row['degrees']} degrees, tail {row['tail']:.3g}: {row['verdict']}")  # fmt: skip
        light = faster_than_light(scene, gas.name)
        if light:
            lines.append(
                f"    faster than light: {light['faster']} of {light['count']} discs, beside "
                f"Maxwell and Boltzmann's {light['expected']:.1f} ± {light['spread']:.1f}; the "
                f"fastest at {light['fastest']:.3f} c"
            )
        half = half_count(scene, gas.name)
        if half:
            lines.append(
                f"    discs in the left half: mean {half['mean']:.2f}, variance "
                f"{half['variance']:.3f} ± {half['error']:.2g} over {half['snapshots']} snapshots; "
                f"N p (1 - p) S(0) = {half['predicted']:.3f} ± {half['radius']:.2g} (S(0) = "
                f"{half['structure factor']:.4f}): {half['verdict']}; independent points "
                f"{half['binomial']:.1f}: {half['binomial verdict']}"
            )
        walls = heat_walls(gas)
        if walls:
            from simulation.observables import transport_readings  # it reads system_readings, which reads us

            hot, cold, reference = walls
            lines.extend(transport_readings.conduction_lines(scene, gas.name, hot, cold, reference))
    return lines + piston_readings.report_lines(scene)


def half_count(scene, name):
    """The count of discs whose centres lie in the left half of the box, snapshot by snapshot
    after the settling time: its mean and variance, the variance's standard error by the
    jackknife over 20 blocks (A12.62), beside N p (1 - p) S(0) with its model range, and the
    binomial N/4 of independent points (A12.93). None for a gas leaking or read too seldom."""
    gas = scene.gas(name)
    if any(p.holes for p in gas.engine.planes) or gas.wall_settings:  # A12.93: equilibrium only
        return None
    middle = 0.5 * gas.size[0]
    counts = [sum(1 for x in xs if x < middle) for t, xs in gas.columns
              if t - gas.origin >= gas.settle]  # fmt: skip
    if len(counts) < 40:  # A12.93: 20 blocks of two snapshots at least
        return None
    squares = [c * c for c in counts]
    found = montecarlo.jackknife([counts, squares], lambda m1, m2: m2 - m1 * m1)
    # A12.93: the bulk's packing lies between the whole box's and the box the centres reach
    radius_of_one = 0.5 * gas.diameter.value
    whole = states.packing_fraction(gas.count, radius_of_one, math.prod(gas.size), gas.axes)
    reach = states.packing_fraction(gas.count, radius_of_one, gas.engine.volume(), gas.axes)
    ends = [fluctuations.part_variance(gas.count, 0.5, gas.axes, e) for e in (whole, reach)]
    predicted = 0.5 * (ends[0] + ends[1])
    radius = 0.5 * abs(ends[0] - ends[1]) + fluctuations.MODEL_ERROR * max(ends)  # A12.93
    eta = 0.5 * (whole + reach)
    gap = max(abs(found.mean - predicted) - radius, 0.0)
    return {
        "mean": statistics.mean(counts), "variance": found.mean, "error": found.error,
        "predicted": predicted, "radius": radius, "binomial": 0.25 * gas.count,
        "structure factor": fluctuations.structure_factor(gas.axes, eta), "packing": eta,
        "snapshots": len(counts),
        "verdict": statistics.verdict_of_separation(gap / found.error),
        "binomial verdict": _verdict(found.mean, found.error, 0.25 * gas.count),
    }  # fmt: skip


def faster_than_light(scene, name):
    """The discs that move faster than light, c = 299 792 458 m/s, beside the share Maxwell and
    Boltzmann give them, e^(-m c^2 / 2kT) in a plane, with its binomial spread. Tier 12's
    molecules obey Newton's mechanics, in which no speed is a limit: this reading is Tier
    13b's trigger. None while the fastest disc is below a tenth of c."""
    gas = scene.gas(name)
    c = SPEED_OF_LIGHT.value
    speeds = [math.sqrt(sum(x * x for x in v)) for v in gas.engine.velocities_inside()]
    if not speeds or max(speeds) < 0.1 * c:
        return None
    rest = gas.mass.value * c * c / (BOLTZMANN.value * gas.temperature.value)
    if gas.axes == 2:
        share = math.exp(-0.5 * rest)
    else:  # in space: erfc(sqrt(x)) + 2 sqrt(x / pi) e^(-x), x = m c^2 / 2kT
        x = 0.5 * rest
        share = math.erfc(math.sqrt(x)) + 2.0 * math.sqrt(x / math.pi) * math.exp(-x)
    count = len(speeds)
    found = sum(1 for v in speeds if v > c)
    spread = math.sqrt(count * share * (1.0 - share))
    return {"faster": found, "count": count, "expected": count * share, "spread": spread,
            "fastest": max(speeds) / c}  # fmt: skip


def heat_walls(gas):
    """(hot wall, cold wall, their mean kelvin) when the gas's left and right walls are thermal
    at two temperatures, heat crossing it along the first axis (A12.92); None otherwise."""
    left, right = (gas.wall_settings.get(w) for w in ("left wall", "right wall"))
    if not (left and right and left[0] == right[0] == "thermal" and left[1] != right[1]):
        return None
    (hot, t_hot), (cold, t_cold) = sorted(
        (("left wall", left[1]), ("right wall", right[1])), key=lambda w: -w[1]
    )
    return hot, cold, 0.5 * (t_hot + t_cold)


SHOCK_CONTRAST = 1.2  # a shock is a ring of discs at least this many times the mean density
SHOCK_REACH = 0.9  # past this share of the rings' reach the shock has met the walls


def shock_radius(rings):
    """The shock's radius in one reading of the rings: the middle of the densest ring, its
    density smoothed over three rings, or None where no ring stands SHOCK_CONTRAST above the
    mean (A12.105). The rings' width is the radius's least count."""
    density, width = rings["density"], rings["ring width"]
    best, at = 0.0, None
    for k in range(1, len(density) - 1):
        smooth = (density[k - 1] + density[k] + density[k + 1]) / 3.0
        if smooth > best:
            best, at = smooth, k
    if at is None or best < SHOCK_CONTRAST:
        return None
    return (at + 0.5) * width


def blast(scene, name, fit_from=None, fit_to=None):
    """A point blast's readings (A12.105): the shock's radius at each reading of the rings,
    up to its meeting with the walls; the strong blast's exponent 2 / (d + 2) beside the
    exponent fitted to the radii between fit_from and fit_to (metres; by default from eight
    ring widths to half the rings' reach), with the fit's standard error, a statistical
    estimate whose readings are correlated, so it understates the spread; and the median of
    R / (E t^2 / rho)^(1/(d+2)), xi read from the run, an estimate."""
    gas = scene.gas(name)
    if not gas.blasts:
        raise ValueError(f"the gas {name!r} holds no blast (A12.105)")
    start = min(at for at, _, _ in gas.blasts) + gas.origin
    track, walls_at = [], None
    for time, rings in gas.blast_log:
        reach = rings["ring width"] * len(rings["density"])
        radius = shock_radius(rings)
        if walls_at is None and radius is not None and radius > SHOCK_REACH * reach:
            walls_at = time
        track.append((time - start, None if walls_at is not None else radius))
    found = {"track": track, "walls at": walls_at, "start": start,
             "law exponent": strong_blast.exponent(gas.axes), "energy": gas.blast_energy}
    if not gas.blast_log:
        return found
    width = gas.blast_log[0][1]["ring width"]
    reach = width * len(gas.blast_log[0][1]["density"])
    low = 8 * width if fit_from is None else fit_from
    high = 0.5 * reach if fit_to is None else fit_to
    points = [(t, r) for t, r in track if r is not None and t > 0.0 and low <= r <= high]
    found["fit range"] = (low, high)
    if len(points) >= 5 and gas.blast_energy:
        xs = [math.log(t) for t, _ in points]
        ys = [math.log(r) for _, r in points]
        n = len(points)
        mx, my = math.fsum(xs) / n, math.fsum(ys) / n
        sxx = math.fsum((x - mx) ** 2 for x in xs)
        slope = math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
        residuals = [y - my - slope * (x - mx) for x, y in zip(xs, ys)]
        error = math.sqrt(math.fsum(e * e for e in residuals) / (n - 2) / sxx)
        density = gas.count * gas.mass.value / math.prod(gas.size)
        xis = sorted(r / strong_blast.scale(gas.blast_energy, density, t, gas.axes)
                     for t, r in points)  # fmt: skip
        xi = xis[n // 2]
        times = [t for t, _ in track if t > 0.0]
        first, last = times[0], times[-1]
        law = []
        for k in range(41):  # the law through the run's xi, for a film's or a graph's line
            t = first * (last / first) ** (k / 40.0)
            law.append((t, xi * strong_blast.scale(gas.blast_energy, density, t, gas.axes)))
        found.update({"fitted exponent": slope, "fit error": error, "fit points": n,
                      "xi": xi, "density": density, "law": law})  # fmt: skip
    return found
