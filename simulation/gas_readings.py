"""Readings of the scene's gases: temperature, pressure, the speeds' distribution and the
share of places still proven, each labelled "proven" or "statistical" (A12.28).

They read what the engine's gas holds, its energy, the walls' impulses, the meetings'
virial sum and the snapshots of its velocities, and set each beside its prediction with a
verdict at 3 and 5 standard errors (A12.7). The sandbox and tools/run_preset.py show them.
Derivation: docs/tier_notes/tier12.md, "Temperature is shared energy" and "Pressure is
momentum delivered".
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier12_thermodynamics import diagnostics, distributions, statistics
from engine.tier12_thermodynamics import equations_of_state as states
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN


def isolated(gas):
    """Whether the gas exchanges no energy: every wall keeps the speed, every meeting elastic."""
    engine = gas.engine
    return engine.restitution is None and all(p.kind != "thermal" for p in engine.planes)


def temperature(scene, name):
    """The gas's temperature (A12.1, A12.28).

    An isolated gas: T = 2 E / (d N k) from its energy at the start, which every event keeps,
    proven; the computed energy's drift since is given beside it. A gas with thermal walls:
    the mean over its snapshots with a block-averaged standard error, statistical."""
    gas = scene.gas(name)
    engine = gas.engine
    drift = engine.energy().value / engine.start_energy.value - 1.0
    if isolated(gas):  # A12.28: the energy is kept, so the temperature is proven
        value = diagnostics.temperature_of_energy(engine.start_energy, gas.count, gas.axes)
        return {"value": value, "error": None, "label": "proven", "drift": drift}
    if len(gas.snapshots) >= 8:  # A12.28: an average over snapshots is a statistic
        masses = [d.m for d in engine.discs]
        found = diagnostics.mean_temperature([v for _, v in gas.snapshots], gas.axes, masses)
        return {"value": Quantity(found.value, KELVIN), "error": found.error,
                "label": "statistical", "drift": drift}  # fmt: skip
    value = diagnostics.temperature_of_energy(engine.energy(), gas.count, gas.axes)
    return {"value": value, "error": None, "label": "an instant", "drift": drift}


def pressure(scene, name):
    """The walls' pressure from the settling time to now, Z = P V / (N k T), and both set
    beside the equation of state's Z and the ideal gas's 1 (A12.2, A12.19, A12.33)."""
    gas = scene.gas(name)
    engine = gas.engine
    start, end = gas.settle, engine.now
    if end <= start:
        return None
    walls = {p.name: engine.pressure(p.name, start, end) for p in engine.planes}
    mean = statistics.mean([w.value for w in walls.values()])
    error = math.sqrt(math.fsum(w.error**2 for w in walls.values())) / len(walls)
    kelvin = temperature(scene, name)["value"].value
    volume = engine.volume()
    per = gas.count * BOLTZMANN.value * kelvin / volume  # N k T / V
    eta = states.packing_fraction(gas.count, 0.5 * gas.diameter.value, volume, gas.axes)
    z, z_error = mean / per, error / per
    predicted = states.z_of(gas.axes, eta)
    virial = diagnostics.virial_pressure(gas.count, kelvin, gas.axes, volume, engine.virial, end)
    return {
        "walls": walls, "mean": mean, "error": error, "window": (start, end),
        "packing": eta, "z": z, "z_error": z_error, "z_predicted": predicted,
        "model": "Henderson" if gas.axes == 2 else "Carnahan and Starling",
        "verdict": _verdict(z, z_error, predicted), "ideal_verdict": _verdict(z, z_error, 1.0),
        "virial_z": virial / per, "label": "statistical",
    }  # fmt: skip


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


def predictability(scene, name):
    """The share of discs whose place is proven, the meetings per disc, and why the others
    were lost (A12.5)."""
    engine = scene.gas(name).engine
    return {"proven": engine.proven_fraction(), "collisions_per_disc": engine.collisions_per_disc(),
            "lost": dict(engine.lost), "events": engine.events}  # fmt: skip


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
        found.append({"name": gas.name, "low": list(gas.low), "size": list(gas.size),
                      "discs": discs, "top_speed": max((d[3] for d in discs), default=0.0)})  # fmt: skip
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
        found = pressure(scene, gas.name)
        if found:
            lines.append(
                f"    pressure {found['mean']:.5g} ± {found['error']:.2g}; Z = {found['z']:.4f} ± "
                f"{found['z_error']:.4f} at packing {found['packing']:.4f}; {found['model']} "
                f"{found['z_predicted']:.4f}: {found['verdict']}; ideal 1: {found['ideal_verdict']}; "
                f"virial Z {found['virial_z']:.4f}"
            )
        histogram = speeds(scene, gas.name)
        for key, row in (histogram or {"tests": {}})["tests"].items():
            lines.append(f"    speeds against {key}: chi-squared {row['chi_squared']:.2f} at "
                         f"{row['degrees']} degrees, tail {row['tail']:.3g}: {row['verdict']}")  # fmt: skip
    return lines
