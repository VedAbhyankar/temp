"""Readings of heat carried across a gas: Fourier's law measured between a hot wall and a cold
one, and set beside Chapman and Enskog's conductivity (A12.91, A12.92).

The heat each wall gives is booked hit by hit (gas.wall_heat), and its running totals are
logged at every snapshot. The temperature is read in slabs across the gas from the same
snapshots. Near a wall the gas's temperature jumps (Knudsen's jump, about a free path wide),
so only slabs two free paths or more from either wall enter the gradient.

Since κ = c √T for hard bodies, the flux q = -c √T dT/dx = -c dΘ/dx with Θ = ⅔ T^(3/2): Θ is
linear across the gas whatever the temperature drop, and its slope gives c exactly, with no
linearization. κ is then quoted at a reference temperature, c √T_ref.

They compute no physics of their own beyond these means; the sandbox and tools/run_preset.py
show them.
"""

import math

from engine.tier12_thermodynamics import kinetic, montecarlo, statistics, transport
from engine.tier12_thermodynamics.units import BOLTZMANN
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier0_kinematics_scalar.records import ROOT_THREE
from simulation import system_readings

SLABS = 10  # the gas cut in this many slabs across its length
MARGIN = 2.0  # A12.92: slabs this many free paths from either wall, and farther, are read
UNIT = 1e-11  # W/K: the plane's conductivities in units of 10^-11 W/K


def conduction(scene, name, hot, cold, reference):
    """Fourier's law in the gas `name` between the walls `hot` and `cold` (on the first axis),
    read from its settling time to now: the heat flux, the gradient of Θ in the interior
    slabs, c and κ at `reference` kelvin, beside Chapman and Enskog's (A12.91, A12.92)."""
    gas = scene.gas(name)
    engine = gas.engine
    k = BOLTZMANN.value
    length, width = gas.size[0], math.prod(gas.size[1:])
    mass, sigma = gas.mass.value, gas.diameter.value
    density = gas.count / math.prod(gas.size)
    reach = 0.5 * math.pi * sigma * sigma / 2.0 if gas.axes == 2 else math.pi * sigma**3 / 6.0
    packing = density * reach
    free = kinetic.mean_free_path(gas.axes, density, sigma)
    c_theory = transport.conductivity(gas.axes, mass, 1.0, sigma, k)  # κ = c √T
    radius = transport.model_error(packing)  # A12.91: the first approximation's range
    scene.carry_model_error(  # A0.40: the scene carries it, and run_preset prints it
        f"conduction in {name}, relative to the first approximation's kappa",
        Quantity(radius, DIMENSIONLESS) / ROOT_THREE,  # A0.40: a maximum a has sigma a / sqrt(3)
        "sourced estimate",
        "A12.91: the higher approximations within 3 percent, plus Enskog's dense-gas "
        "correction below 6 phi, a maximum read as rectangular (JCGM 100:2008, 4.3.7)",
    )
    row = {
        "name": name,
        "packing": packing,
        "free path": free,
        "knudsen": free / length,
        "kappa theory": c_theory * math.sqrt(reference) / UNIT,
        "model error": radius,
        "slabs": [],
        "predictions": [],
        "averages": {},
    }
    logged = [(t, h) for t, h in gas.heat_log if t - gas.origin >= gas.settle]
    taken = [(t, v, x) for (t, v), (_, x) in zip(gas.snapshots, gas.columns)
             if t - gas.origin >= gas.settle]  # fmt: skip
    if len(logged) < 8:  # A12.8: too few snapshots to read a statistic
        return row
    # the flux: heat given by the hot wall and taken by the cold, per second per unit of wall
    steps = []
    for (t0, h0), (t1, h1) in zip(logged, logged[1:]):
        steps.append(0.5 * ((h1[hot] - h0[hot]) - (h1[cold] - h0[cold])) / ((t1 - t0) * width))
    flux, flux_error = statistics.mean(steps), statistics.standard_error(steps)
    row["averages"]["flux"] = (flux, flux_error)
    # the temperature, slab by slab, snapshot by snapshot
    edges = [length * j / SLABS for j in range(SLABS + 1)]
    for low, high in zip(edges, edges[1:]):
        values = []
        for _, velocities, places in taken:
            inside = [v for v, x in zip(velocities, places) if low <= x < high]
            if inside:
                energy = math.fsum(sum(c * c for c in v) for v in inside)
                values.append(mass * energy / (gas.axes * len(inside) * k))
        if len(values) < 8:
            continue
        interior = low >= MARGIN * free and high <= length - MARGIN * free  # A12.92
        row["slabs"].append({"centre": 0.5 * (low + high), "temperature": statistics.mean(values),
                             "error": statistics.standard_error(values), "interior": interior})  # fmt: skip
    inner = [s for s in row["slabs"] if s["interior"]]
    if len(inner) < 3:  # A12.92: too short a gas, or too rarefied, to hold an interior
        return row
    xs = [s["centre"] for s in inner]
    thetas = [2.0 / 3.0 * s["temperature"] ** 1.5 for s in inner]
    errors = [math.sqrt(s["temperature"]) * s["error"] for s in inner]
    _, slope, slope_error = transport.line_fit(xs, thetas, errors)
    row["averages"]["theta gradient"] = (slope, slope_error)
    c_found = -flux / slope
    c_error = abs(c_found) * math.hypot(flux_error / flux, slope_error / slope)
    kappa, kappa_error = (
        c_found * math.sqrt(reference) / UNIT,
        c_error * math.sqrt(reference) / UNIT,
    )
    row["averages"]["kappa"] = (kappa, kappa_error)
    estimate = montecarlo.Estimate(kappa, kappa_error, 0.5, len(taken))
    prediction = Quantity(row["kappa theory"], DIMENSIONLESS, radius * row["kappa theory"])
    where = f"seed {gas.seed}, {len(taken)} snapshots, {len(inner)} interior slabs"
    row["predictions"].append(system_readings.verdict_row(
        f"Chapman and Enskog: kappa at {reference:g} K / 1e-11 W/K", prediction, estimate,
        "kappa", where))  # fmt: skip
    return row


def conduction_lines(scene, name, hot, cold, reference):
    """The conduction reading as the lines tools/run_preset.py prints."""
    row = conduction(scene, name, hot, cold, reference)
    lines = [f"  conduction in {name}: packing {row['packing']:.4f}, free path "
             f"{row['free path'] * 1e9:.3g} nm, Knudsen number {row['knudsen']:.3g}"]  # fmt: skip
    for slab in row["slabs"]:
        mark = "interior" if slab["interior"] else "near a wall"
        lines.append(f"    slab at {slab['centre'] * 1e9:.1f} nm: T = {slab['temperature']:.2f} "
                     f"± {slab['error']:.2f} K ({mark})")  # fmt: skip
    for key, (mean, error) in row["averages"].items():
        lines.append(f"    {key}: {mean:.6g} ± {error:.2g}")
    for p in row["predictions"]:
        lines.append(f"    {p['theory']}: {p['prediction']:.5g} ± {p['prediction radius']:.2g} "
                     f"against {p['measured']:.5g} ± {p['error']:.2g}: "
                     f"{p['separation']:.2f} sigma, {p['verdict']}")  # fmt: skip
    return lines
