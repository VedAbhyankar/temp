"""What the sandbox shows of the Scene's statistical systems, as plain data.

Each reading of a run is a statistic: a mean with its standard error, labelled
"statistical", beside the exact prediction that applies, a proven range labelled "proven",
and A0.40's verdict between them (A12.70). The predictions are cached by their arguments,
since a lattice's exact energy is the same at every frame of a stretch.
"""

import functools
import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.thermodynamics import brownian as walk
from physics.thermodynamics import counting, cycles, einstein, ising_exact, kinetic
from mathematics.spectral import montecarlo, statistics
from physics.thermodynamics import van_der_waals as vdw
from physics.thermodynamics.units import AVOGADRO, BOLTZMANN
from simulation.mixins import bodies_in_space, demon, fluids, induction
from simulation.epistemic import data
from simulation.observables import optics_readings, wave_bench_readings
from simulation.observables.reading_core import figure
from simulation.mixins.spin_beam import spin_beam_of, spin_pairs_of
from simulation.observables.spin_readings import (
    LOCAL_BOUND,
    QUANTUM_BOUND,
    SETTING_LABELS,
    sigma_gaps,
    spin_beam_readings,
    spin_pair_readings,
)

RUN = data.Source("this run", where="the scene's own record")
MINIMUM_SAMPLES = 20  # fewer samples than this give no average


def statistic(label, estimate, where):
    """An estimate of a run as a Measurement, its sigma the standard error, its basis the run,
    labelled statistical (A12.70)."""
    return data.Measurement(
        label,
        Quantity(estimate.mean, DIMENSIONLESS),
        Quantity(estimate.error, DIMENSIONLESS),
        data.Source("this run", where=where),
        basis="statistical, this run",
    )


def verdict_row(theory, prediction, estimate, label, where):
    """A prediction beside a run's estimate: the separation in standard errors and A0.40's
    verdict, as plain data (A12.70)."""
    measurement = statistic(label, estimate, where)
    found = data.compare(theory, prediction, measurement)
    return {
        "theory": theory,
        "label": label,
        "prediction": prediction.value,
        "prediction radius": prediction.radius,
        "measured": estimate.mean,
        "error": estimate.error,
        "separation": found.separation,
        "verdict": found.verdict,
        "kind": "statistical",
    }


def systems(scene):
    """Every system of the scene, as its kind and name."""
    return [{"name": s.name, "kind": s.kind} for s in scene.systems()]


# --- lattices of spins ------------------------------------------------------------------


def spin_lattice(scene, name):
    """A lattice now and its stretch's averages, each with its standard error, and every exact
    prediction that applies with its verdict (A12.70)."""
    system = scene.system(name)
    lattice, settings = system.lattice, system.settings
    t, h = settings["temperature"], settings["field"]
    energies, moments = system.stretch("energy"), system.stretch("magnetization")
    row = {
        "name": name,
        "kind": system.kind,
        "side": system.side,
        "axes": system.axes,
        "spins": lattice.count,
        "temperature": t.value,
        "field": h.value,
        "algorithm": settings["algorithm"],
        "seed": system.seed,
        "sweeps": system.sweeps,
        "stretch from": system.stretch_start,
        "settle": system.settle,
        "energy now": lattice.energy(h.value) / lattice.count,
        "magnetization now": lattice.magnetization / lattice.count,
        "samples": len(energies),
        "averages": {},
        "predictions": [],
    }
    if len(energies) < MINIMUM_SAMPLES:
        return row
    averages = spin_averages(energies, moments, lattice.count, t.value)
    row["averages"] = {key: (e.mean, e.error) for key, e in averages.items()}
    where = (
        f"seed {system.seed}, sweeps {system.stretch_start + system.settle} to {system.sweeps} "
        f"of a {system.side}^{system.axes} lattice"
    )
    for theory, key, prediction in spin_predictions(system):
        row["predictions"].append(verdict_row(theory, prediction, averages[key], key, where))
    return row


def spin_averages(energies, moments, count, temperature):
    """The stretch's averages per spin: energy, <|m|>, <m^2>, the heat capacity and the
    susceptibility by the fluctuation formulas, and Binder's cumulant (A12.62)."""
    sizes = [abs(m) for m in moments]
    squares = [m * m for m in moments]
    fourths = [s * s for s in squares]
    energy_squares = [e * e for e in energies]
    blocks = min(20, len(energies) // 2)

    def heat(e, e2):
        return count * (e2 - e * e) / (temperature * temperature)

    def response(a, m2):
        return count * (m2 - a * a) / temperature

    def binder(m2, m4):
        return 1.0 - m4 / (3.0 * m2 * m2) if m2 > 0.0 else 0.0

    return {
        "energy": montecarlo.estimate(energies),
        "magnetization": montecarlo.estimate(list(moments)),
        "absolute magnetization": montecarlo.estimate(sizes),
        "m2": montecarlo.estimate(squares),
        "heat capacity": montecarlo.jackknife([energies, energy_squares], heat, blocks),
        "susceptibility": montecarlo.jackknife([sizes, squares], response, blocks),
        "binder": montecarlo.jackknife([squares, fourths], binder, blocks),
    }


def spin_predictions(system):
    """(theory, the average it predicts, its proven range) for every exact result that applies
    to this very lattice at its present settings."""
    t = system.settings["temperature"]
    h = system.settings["field"]
    found = []
    if system.lattice.count <= 16:
        exact = _counted(system.side, system.axes, t.value, h.value)
        for key in ("energy", "absolute magnetization", "heat capacity", "susceptibility"):
            found.append((f"every state of the {system.side}^{system.axes} lattice counted", key,
                          exact[key]))  # fmt: skip
    if system.axes == 2 and h.value == 0.0 and system.side >= 3:
        energy, heat = _kaufman(system.side, t.value)
        found.append(("Kaufman's exact torus (1949)", "energy", energy))
        found.append(("Kaufman's exact torus (1949)", "heat capacity", heat))
    if system.axes == 1:
        energy, moment = _ring(system.side, t.value, h.value)
        found.append(("the ring's transfer matrix (Kramers and Wannier)", "energy", energy))
        found.append(("the ring's transfer matrix (Kramers and Wannier)", "magnetization", moment))
    return found


@functools.lru_cache(maxsize=64)
def _counted(side, axes, temperature, field):
    counts = _density(side, axes)
    return ising_exact.exact_averages(counts, side**axes, Quantity(temperature), Quantity(field))


@functools.lru_cache(maxsize=8)
def _density(side, axes):
    return ising_exact.density_of_states(side, axes)


@functools.lru_cache(maxsize=64)
def _kaufman(side, temperature):
    return ising_exact.torus_energy_and_heat_capacity(side, Quantity(temperature))


@functools.lru_cache(maxsize=64)
def _ring(side, temperature, field):
    return ising_exact.ring_averages(side, Quantity(temperature), Quantity(field))


def spin_infinite_lattice(axes, temperature):
    """The infinite lattice's exact values where they are known, as plain data: Onsager's
    critical temperature and energy and Yang's magnetization in two axes, the chain's in one,
    Weiss's mean field in any."""
    t = Quantity(temperature)
    rows = {"mean-field critical temperature": ising_exact.mean_field_temperature(axes).value}
    rows["mean-field magnetization"] = ising_exact.mean_field_magnetization(axes, t).value
    if axes == 2:
        critical = ising_exact.critical_temperature()
        rows["critical temperature"] = critical.value
        rows["spontaneous magnetization"] = ising_exact.spontaneous_magnetization(t).value
        if abs(temperature - critical.value) > 1e-6:
            rows["energy"] = ising_exact.energy_per_spin(t).value
    if axes == 1:
        rows["energy"] = ising_exact.chain_energy_per_spin(t).value
        rows["correlation length"] = ising_exact.chain_correlation_length(t).value
    return rows


def spin_history(scene, name, most=2000):
    """The record of every sweep, thinned to at most `most` points: the sweep, the energy and
    the magnetization per spin, the temperature and the field."""
    system = scene.system(name)
    record = system.record
    step = max(1, len(record["energy"]) // most)
    return {
        "sweep": list(range(1, len(record["energy"]) + 1, step)),
        **{key: values[::step] for key, values in record.items()},
    }


def report_lines(scene):
    """Every system of the scene in words: its settings now, each average with its standard
    error, and each prediction with its verdict; the lines tools/run_preset.py prints."""
    lines = []
    for system in scene.systems():
        reader = REPORTERS.get(system.kind)
        if reader is not None:
            lines.extend(reader(scene, system.name))
    return lines


def _spin_lines(scene, name):
    row = spin_lattice(scene, name)
    lines = [
        f"  {name}: {row['side']}^{row['axes']} spins, t = {row['temperature']:g}, "
        f"h = {row['field']:g}, {row['algorithm']}, seed {row['seed']}, sweep {row['sweeps']}; "
        f"e = {row['energy now']:.6g}, m = {row['magnetization now']:.6g}; "
        f"{row['samples']} samples in the stretch"
    ]
    for key, (mean, error) in row["averages"].items():
        lines.append(f"    {key}: {mean:.6g} ± {error:.2g}")
    for p in row["predictions"]:
        lines.append(
            f"    {p['theory']}: {p['label']} {p['prediction']:.7g} ± {p['prediction radius']:.1g}"
            f" against {p['measured']:.6g} ± {p['error']:.2g}: {p['separation']:.2f} sigma, "
            f"{p['verdict']}"
        )
    return lines


# --- heat engines -----------------------------------------------------------------------


def heat_engine(scene, name, most=2000):
    """An engine now: its settings, each finished turn's books, the mean efficiency with its
    standard error beside the quasi-static cycle's and Carnot's bound, the first law's books,
    and the P-V path of the run beside the calculator's (A12.75, A12.76)."""
    system = scene.system(name)
    gas, ideal, k = system.gas, system.ideal, BOLTZMANN.value
    change, books, bound = gas.books(system.start_energy)
    step = max(1, len(system.record["time"]) // most)
    row = {
        "name": name,
        "kind": system.kind,
        "cycle": system.cycle,
        "molecules": system.count,
        "axes": system.axes,
        "hot": system.hot.value,
        "cold": system.cold.value,
        "piston speed": system.piston_speed.value,
        "thermal speed": math.sqrt(k * system.cold.value / system.mass),
        "seed": system.seed,
        "turn time": system.turn_time,
        "turns": system.turns,
        "leg": ideal.legs[system.leg].kind,
        "length now": gas.length,
        "temperature now": gas.temperature(k),
        "temperature across now": gas.temperature_across(k),
        "first law": {"energy change": change, "heat less work": books, "bound": bound},
        "finished": [dict(turn) for turn in system.finished],
        "quasi-static efficiency": (ideal.efficiency().value, ideal.efficiency().radius),
        "carnot": cycles.carnot_efficiency(system.hot, system.cold).value,
        "ideal path": ideal.path(32),
        "path": list(zip(system.record["length"][::step], system.record["force"][::step])),
        "velocities": velocity_histogram(gas.v, system.mass, gas.temperature(k), k),
        "average": None,
        "predictions": [],
    }
    efficiencies = [t["efficiency"] for t in system.finished if t["efficiency"] is not None]
    if len(efficiencies) < 2 or len(efficiencies) < len(system.finished):
        return row
    mean = montecarlo.mean(efficiencies)
    error = math.sqrt(montecarlo.variance(efficiencies, mean) / len(efficiencies))
    found = montecarlo.Estimate(mean, error, 0.5, len(efficiencies))  # A12.76: turn by turn
    row["average"] = (mean, error)
    where = f"seed {system.seed}, turns 1 to {system.turns}"
    rows = [
        (f"the quasi-static {ideal.name} cycle", ideal.efficiency()),
        ("Carnot's bound, 1 - T_c/T_h", cycles.carnot_efficiency(system.hot, system.cold)),
    ]
    for theory, prediction in rows:
        row["predictions"].append(verdict_row(theory, prediction, found, "efficiency", where))
    return row


def _engine_lines(scene, name):
    row = heat_engine(scene, name)
    law = row["first law"]
    lines = [
        f"  {name}: {row['cycle']}, {row['molecules']} molecules in {row['axes']} axis(es), "
        f"baths {row['hot']:g} K and {row['cold']:g} K, piston {row['piston speed']:g} m/s "
        f"({row['piston speed'] / row['thermal speed']:.3g} of sqrt(kT_c/m)), seed {row['seed']}; "
        f"turn {row['turn time']:.6g} s, {row['turns']} turns; L = {row['length now']:.6g} m, "
        f"T = {row['temperature now']:.6g} K"
        + (f", T across = {row['temperature across now']:.6g} K"
           if row["temperature across now"] is not None else ""),  # fmt: skip
        f"    first law: dU = {law['energy change']:.10g} J, Q - W = {law['heat less work']:.10g} J,"
        f" rounding bound {law['bound']:.2g} J",
    ]
    for i, turn in enumerate(row["finished"], 1):
        eta = "none" if turn["efficiency"] is None else f"{turn['efficiency']:.4f}"
        lines.append(
            f"    turn {i}: W = {turn['work']:.6g} J, Q_hot = {turn['hot']:.6g} J, "
            f"Q_cold = {turn['cold']:.6g} J, efficiency {eta}"
        )
    value, radius = row["quasi-static efficiency"]
    lines.append(
        f"    quasi-static efficiency {value:.6g} ± {radius:.1g}; Carnot {row['carnot']:.6g}"
    )
    if row["finished"]:
        turns = row["finished"]
        power = sum(turn["work"] for turn in turns) / (len(turns) * row["turn time"])
        lines.append(f"    mean power {power:.4g} W over {len(turns)} turns")
    if row["average"] is not None:
        lines.append(f"    mean efficiency {row['average'][0]:.5g} ± {row['average'][1]:.2g}")
    for p in row["predictions"]:
        lines.append(
            f"    {p['theory']}: {p['prediction']:.6g} against {p['measured']:.5g} ± "
            f"{p['error']:.2g}: {p['separation']:.2f} sigma, {p['verdict']}"
        )
    return lines


def velocity_histogram(velocities, mass, temperature, boltzmann, bins=24):
    """The velocities along one axis in `bins` equal bins over four spreads either side,
    beside the count Maxwell and Boltzmann's distribution at `temperature` expects in each:
    N (Phi(b) - Phi(a)), Phi the normal cumulative of spread sqrt(kT/m)."""
    spread = math.sqrt(boltzmann * temperature / mass)
    edges = [spread * (-4.0 + 8.0 * k / bins) for k in range(bins + 1)]
    counts = [0] * bins
    for v in velocities:
        k = math.floor((v - edges[0]) / (edges[1] - edges[0]))
        if 0 <= k < bins:
            counts[k] += 1

    def share(x):
        return 0.5 * (1.0 + math.erf(x / (spread * math.sqrt(2.0))))

    expected = [len(velocities) * (share(b) - share(a)) for a, b in zip(edges, edges[1:])]
    return {"edges": edges, "counts": counts, "expected": expected}


BODY_IN_SPACE = "body in space"  # Tier 6: a body turning in three axes, drawn in the solid view


def spinning(scene, name):
    """A body turning in three axes now (A6.16, A6.21), as plain data: its watch, its time, its
    three principal moments, its three principal axes in the scene's axes (unit vectors), its
    angular momentum L and its angular velocity in the scene's axes (the body's ω turned by its
    orientation, A6.17), its ω along its own axes and its energy. Each is a figure
    (readings.figure)."""
    system = scene.system(name)
    body = system.body
    return {
        "name": name,
        "kind": BODY_IN_SPACE,
        "watch": system.watch,
        "time": figure(body.time),
        "moments": [figure(moment) for moment in body.tensor.moments],
        "axes": [figure(body.axis(k)) for k in range(3)],
        "angular_momentum": figure(body.angular_momentum()),
        "angular_velocity": figure(body.orientation.rotate(body.omega)),
        "omega": figure(body.omega),
        "energy": figure(body.energy()),
    }


def spinning_rows(scene):
    """Every body turning in three axes, as `spinning` reads it (none on a scene without one)."""
    return [spinning(scene, s.name) for s in scene.systems() if s.kind == BODY_IN_SPACE]


def view_rows(scene):
    """Every system's reading for the sandbox's view: a heat engine's, or a lattice's with
    its spins as rows of a plane, or a body turning in three axes (Tier 6)."""
    rows = []
    for system in scene.systems():
        if system.kind == BODY_IN_SPACE:
            rows.append(spinning(scene, system.name))
        elif system.kind == "heat engine":
            rows.append(heat_engine(scene, system.name))
        elif system.kind == "spin lattice":
            rows.append(dict(spin_lattice(scene, system.name), grid=system.grid()))
        elif system.kind == "optical table":
            rows.append(optics_readings.table_row(scene, system.name))
        elif system.kind == "wave bench":
            rows.append(wave_bench_readings.bench_row(scene, system.name))
        elif system.kind in COUNTED:
            rows.append(counted(scene, system.name))
        elif system.kind == "fluid":
            rows.append(fluid(scene, system.name))
        elif system.kind == "szilard engine":
            rows.append(szilard(scene, system.name))
        elif system.kind == "brownian grains":
            rows.append(grains(scene, system.name))
        elif system.kind == "dye grid":
            rows.append(dye_grid(scene, system.name))
        elif system.kind == "flow":
            rows.append(flow(scene, system.name))
        elif system.kind == "spin beam":
            rows.append(spin_beam_row(scene, system.name))
        elif system.kind == "spin pairs":
            rows.append(spin_pair_row(scene, system.name))
    return rows


def dye_grid(scene, name):
    """A dye grid now: its concentration c(x) in kg/m^3 at each place x, its time, its current's
    speed and its total dye, the sum c dx in kg/m^2 (A13a.0.1, A13a.1.1). The view draws these
    numbers; it computes none of them."""
    profile = scene.field_profile(name)
    return {
        "name": name,
        "kind": "dye grid",
        "x": [q.value for q in profile["x"]],
        "c": [q.value for q in profile["c"]],
        "time": profile["time"].value,
        "speed": profile["speed"].value,
        "mass": profile["mass"].value,
    }


def flow(scene, name):
    """A two-dimensional flow now: its places x, y in metres, its velocity u, v in m/s at each place (row by row),
    its own time, the largest divergence after the step and before the projection (the vortex), and the cavity's
    steady flag and rate (A13a.2.1, A13a.2.2), each a labelled estimate. The view draws these numbers; it computes
    none of them."""
    row = scene.flow_readings(name)
    places = row["places"]
    return {
        "name": name,
        "kind": "flow",
        "flow": row["flow"],
        "n": row["n"],
        "nx": row["nx"],
        "re": row["re"],
        "time": row["time"].value,
        "x": [x.value for x, _, _ in places],
        "y": [y.value for _, y, _ in places],
        "u": [velocity[0].value for _, _, velocity in places],
        "v": [velocity[1].value for _, _, velocity in places],
        "max_divergence": row["max_divergence"].value,
        "predicted_divergence": None if row["predicted_divergence"] is None else row["predicted_divergence"].value,
        "steady": row["steady"],
        "rate": None if row["rate"] is None else row["rate"].value,
        "estimate": row["estimate"],
    }


# --- counted systems ---------------------------------------------------------------------

COUNTED = ("einstein solids", "urns", "kac ring")


def counted(scene, name, most=2000):
    """A counted system now: its macrostate and ln of its count of arrangements, the history
    of both beside the exact prediction, and the averages of the run's second half with
    their standard errors beside the exact averages (A12.79)."""
    system = scene.system(name)
    ticks, states = system.record["tick"], system.record["state"]
    step = max(1, len(ticks) // most)
    row = {
        "name": name,
        "kind": system.kind,
        "seed": system.seed,
        "ticks": system.ticks,
        "state now": states[-1],
        "log count now": system.record["log count"][-1],
        "history": {
            "tick": ticks[::step],
            "state": states[::step],
            "log count": system.record["log count"][::step],
            "prediction": [_predicted(system, t) for t in ticks[::step]],
        },
        "exact": {},
        "averages": {},
        "predictions": [],
    }
    row.update(_COUNTED_DETAILS[system.kind](system, row))
    return row


def _predicted(system, tick):
    """The exact mean macrostate a tick after the start, where a formula gives it."""
    if system.kind == "urns":
        moves = tick * system.per_tick
        return counting.urn_relaxation(system.count, system.in_first, moves)
    if system.kind == "kac ring":
        share = sum(system.marked) / system.sites
        return counting.kac_prediction(share, -1.0, abs(tick))
    return None


def _second_half(system, row, key, exact_mean, label):
    states = system.record["state"]
    half = states[len(states) // 2 :]
    if len(half) < MINIMUM_SAMPLES:
        return
    found = montecarlo.estimate(
        half[:: max(1, len(half) // 2000)]
    )  # A12.62: thinned, still correlated
    row["averages"][key] = (found.mean, found.error)
    where = f"seed {system.seed}, ticks {len(states) - len(half)} to {system.ticks}"
    row["predictions"].append(verdict_row(label, exact_mean, found, key, where))


def _pair_details(system, row):
    table = counting.pair_table(system.first, system.second, system.model.quanta)
    total = sum(count for _, count in table)
    weighted = sum(q * count for q, count in table)
    mean = Quantity(weighted / total, DIMENSIONLESS, radius=math.ulp(weighted / total))
    peak = max(table, key=lambda pair: pair[1])
    start = table[system.quanta_first][1]
    exact = {
        "arrangements": total,
        "ln of all arrangements": math.log(total),
        "most probable q_A": peak[0],
        "ln of its arrangements": math.log(peak[1]),
        "share of the start": start / total,
        "mean q_A": mean.value,
        "temperatures now": (
            counting.solid_temperature(system.first, system.model.quanta_first),
            counting.solid_temperature(
                system.second, system.model.quanta - system.model.quanta_first
            ),
        ),
    }
    out = {"exact": exact}
    row.update(out)
    _second_half(system, row, "q_A", mean, "every arrangement equally often")
    return out


def _urn_details(system, row):
    n = system.count
    exact = {
        "mean": n / 2,
        "spread": math.sqrt(n) / 2,
        "mean recurrence of the start": counting.mean_recurrence(n, system.in_first),
        "returns to the start": sum(1 for s in system.record["state"][1:] if s == system.in_first),
    }
    half = system.record["state"][len(system.record["state"]) // 2 :]
    if len(half) >= MINIMUM_SAMPLES:
        exact["spread of the second half"] = math.sqrt(montecarlo.variance(half))
    row["exact"] = exact
    _second_half(system, row, "n", Quantity(n / 2), "Ehrenfest's binomial, N/2")
    return {}


def _ring_details(system, row):
    start = [0] * system.sites
    exact = {
        "marked share": sum(system.marked) / system.sites,
        "marked edges": sum(system.marked),
        "period": system.sites * (1 if sum(system.marked) % 2 == 0 else 2),
        "at its start": system.model.colours == start,
        "direction": system.model.direction,
    }
    row["exact"] = exact
    return {}


_COUNTED_DETAILS = {
    "einstein solids": _pair_details,
    "urns": _urn_details,
    "kac ring": _ring_details,
}


def _counted_lines(scene, name):
    row = counted(scene, name)
    lines = [
        f"  {name}: {row['kind']}, seed {row['seed']}, tick {row['ticks']}; state "
        f"{row['state now']:.6g}, ln count {row['log count now']:.6g}"
    ]
    for key, value in row["exact"].items():
        text = f"{value:.6g}" if isinstance(value, float) else str(value)
        if isinstance(value, tuple):
            text = ", ".join(f"{v:.6g}" for v in value)
        lines.append(f"    {key}: {text}")
    for key, (mean, error) in row["averages"].items():
        lines.append(f"    average {key} over the second half: {mean:.6g} ± {error:.2g}")
    for p in row["predictions"]:
        lines.append(
            f"    {p['theory']}: {p['prediction']:.7g} against {p['measured']:.6g} ± "
            f"{p['error']:.2g}: {p['separation']:.2f} sigma, {p['verdict']}"
        )
    return lines


# --- van der Waals fluids ----------------------------------------------------------------


def dome(points=40):
    """The coexistence curve: (v_l, p) and (v_g, p) for t from 0.5 to just below 1, joined
    at the critical point (1, 1)."""
    temperatures = [0.5 + 0.4999 * (1.0 - (1.0 - k / points) ** 2) for k in range(points)]
    found = [fluids.coexistence(t) for t in temperatures]
    return (
        [(v_l, p) for p, v_l, _ in found]
        + [(1.0, 1.0)]
        + [(v_g, p) for p, _, v_g in reversed(found)]
    )


def fluid(scene, name, most=2000):
    """A fluid now: (t, v, p) and its share of liquid, in kelvin and pascal where its
    substance is given; the path run so far; its isotherm, with Maxwell's line and with the
    loop; the coexistence curve (A12.82)."""
    system = scene.system(name)
    record = system.record
    t, v, p, liquid = (record[key][-1] for key in ("t", "v", "p", "liquid"))
    step = max(1, len(record["v"]) // most)
    volumes = [0.45 + 0.02 * k for k in range(1, 200)]
    row = {
        "name": name,
        "kind": system.kind,
        "t": t,
        "v": v,
        "p": p,
        "liquid share": None if math.isnan(liquid) else liquid,
        "path": list(zip(record["v"][::step], record["p"][::step])),
        "isotherm": vdw.isotherm(t, volumes),
        "loop": vdw.isotherm(t, volumes, maxwell=False),
        "dome": dome(),
        "critical": system.critical,
    }
    if t < 1.0:
        p_level, v_l, v_g = fluids.coexistence(t)
        row["coexistence"] = {"p": p_level, "v_l": v_l, "v_g": v_g}
    if system.critical is not None:
        tc, pc = system.critical
        row["in SI"] = {"T": t * tc, "P": p * pc}
    return row


def _fluid_lines(scene, name):
    row = fluid(scene, name)
    share = (
        "one phase" if row["liquid share"] is None else f"liquid share {row['liquid share']:.6g}"
    )
    lines = [
        f"  {name}: fluid, t = {row['t']:.6g}, v = {row['v']:.6g}, p = {row['p']:.6g}, {share}"
    ]
    if "coexistence" in row:
        c = row["coexistence"]
        lines.append(f"    Maxwell: p = {c['p']:.8g}, v_l = {c['v_l']:.8g}, v_g = {c['v_g']:.8g}")
    if "in SI" in row:
        lines.append(f"    T = {row['in SI']['T']:.6g} K, P = {row['in SI']['P']:.6g} Pa")
    return lines


# --- Szilard's engine -------------------------------------------------------------------


def szilard(scene, name):
    """Szilard's engine now: each turn's work and erasure cost, their running means in units
    of k T ln 2, and the means with their standard errors beside k T ln 2 (A12.84)."""
    system = scene.system(name)
    found = demon.szilard_reading(system)
    unit = found["kT ln 2"]
    work = [t["work"] for t in system.turns]
    erased = [t["erasure"] for t in system.turns if t["erasure"] is not None]
    turns = list(range(1, len(work) + 1))
    row = {
        "name": name,
        "kind": system.kind,
        "erase": system.erase,
        "price": system.price,
        "seed": system.seed,
        "ticks": len(work),
        "state now": found["work"][0] / unit if "work" in found else 0.0,
        "labels": ("mean work / kT ln 2", "mean erasure cost / kT ln 2"),
        "history": {
            "tick": turns or [0],
            "state": _running(work, unit) or [0.0],
            "log count": _running(erased, unit) or [0.0] * max(len(turns), 1),
            "prediction": [1.0] * max(len(turns), 1),
        },
        "found": found,
        "averages": {},
        "predictions": [],
    }
    where = f"seed {system.seed}, turns 1 to {len(work)}"
    expected = {"work": unit, "erasure": unit, "net": 0.0}
    labels = {"work": "Szilard: W = k T ln 2", "erasure": "Landauer: Q = k T ln 2",
              "net": "the second law: W - Q = 0"}  # fmt: skip
    for key in ("work", "erasure", "net"):
        if key in found:
            mean, error = found[key]
            row["averages"][key] = (mean / unit, error / unit)
            if error == 0.0:  # A12.83 bent: every erasure free, a figure exact with no spread
                continue
            estimate = montecarlo.Estimate(mean / unit, error / unit, 0.5, len(work))
            prediction = Quantity(expected[key] / unit, DIMENSIONLESS)
            row["predictions"].append(verdict_row(labels[key], prediction, estimate, key, where))
    return row


def _running(values, unit):
    total, out = 0.0, []
    for k, v in enumerate(values, 1):
        total += v
        out.append(total / (k * unit))
    return out


def _szilard_lines(scene, name):
    row = szilard(scene, name)
    unit = row["found"]["kT ln 2"]
    lines = [
        f"  {name}: Szilard's engine, {row['ticks']} turns, memory "
        f"{('wiped' if row['price'] else 'wiped for nothing') if row['erase'] else 'kept'}, seed {row['seed']}; kT ln 2 = {unit:.6g} J"
    ]
    for key, (mean, error) in row["averages"].items():
        lines.append(f"    mean {key}: {mean:.5g} ± {error:.2g} kT ln 2")
    for p in row["predictions"]:
        lines.append(
            f"    {p['theory']}: {p['prediction']:.6g} against {p['measured']:.5g} ± "
            f"{p['error']:.2g}: {p['separation']:.2f} sigma, {p['verdict']}"
        )
    return lines


# --- Brownian grains ---------------------------------------------------------------------

MICRON_SQUARED = 1e-12


def grains(scene, name):
    """Brownian grains now: the mean square of a displacement's projection on an axis with its
    standard error, beside Einstein's 2 D t; the displacements' lengths counted in rings and
    set beside the Gaussian law by chi-squared; and N_A read back from the run (A12.86,
    A12.87, A12.89)."""
    system = scene.system(name)
    record = system.record
    predicted = walk.mean_square(system.axes, system.diffusion, system.interval.value)
    history = {
        "tick": record["tick"],
        "state": [v / MICRON_SQUARED for v in record["mean square"]],
        "log count": [(v or 0.0) / 1e23 for v in record["avogadro"]],
        "prediction": [predicted * k / MICRON_SQUARED for k in record["tick"]],
    }
    row = {
        "name": name,
        "kind": system.kind,
        "axes": system.axes,
        "count": system.count,
        "kicks": system.kicks,
        "seed": system.seed,
        "ticks": system.ticks,
        "state now": history["state"][-1],
        "labels": ("mean square displacement from the start / um^2", "N_A from the run / 1e23"),
        "history": history,
        "diffusion": system.diffusion,
        "memory": system.memory,
        "departure": system.departure,
        "spread": system.spread,
        "averages": {},
        "predictions": [],
        "rings": None,
    }
    squares = system.axis_squares()
    if len(squares) < MINIMUM_SAMPLES:
        return row
    where = f"seed {system.seed}, {len(squares)} projections over {system.ticks} intervals"
    mean = math.fsum(squares) / len(squares)
    error = statistics.standard_error(squares)
    unit = MICRON_SQUARED
    row["averages"]["axis mean square"] = (mean / unit, error / unit)
    estimate = montecarlo.Estimate(mean / unit, error / unit, 0.5, len(squares))
    einstein = system.spread * system.spread / Quantity(unit, system.spread.dimension**2)
    row["predictions"].append(
        verdict_row("Einstein: <x^2> = 2 D t", einstein, estimate, "axis mean square", where)
    )
    count = AVOGADRO.value * einstein.value * unit / mean  # N_A t (2 D t)/<x^2>, the run's
    spread = count * error / mean
    row["averages"]["avogadro"] = (count / 1e23, spread / 1e23)
    found = montecarlo.Estimate(count / 1e23, spread / 1e23, 0.5, len(squares))
    row["predictions"].append(
        verdict_row("N_A, the SI's exact count", AVOGADRO / 1e23, found, "avogadro", where)
    )
    row["rings"] = ring_test(system.displacements(), system.axes, system.spread.value)
    return row


def ring_test(displacements, axes, spread, rings=9):
    """The displacements' lengths counted in rings a quarter of the root mean square wide,
    the last open, against the Gaussian law of spread `spread` an axis: Pearson's chi-squared,
    nothing fitted (A12.8, A12.87)."""
    width = 0.25 * math.sqrt(axes) * spread
    edges = [k * width for k in range(rings)] + [math.inf]
    lengths = [math.sqrt(math.fsum(c * c for c in d)) for d in displacements]
    observed = statistics.histogram(lengths, edges)
    expected = [len(lengths) * p for p in walk.ring_shares(axes, edges, spread)]
    chi, degrees, tail = walk.shape_test(observed, expected)
    return {"edges": edges, "observed": observed, "expected": expected, "chi squared": chi,
            "degrees": degrees, "tail": tail, "verdict": statistics.verdict(tail)}  # fmt: skip


def _grain_lines(scene, name):
    row = grains(scene, name)
    system = scene.system(name)
    lines = [
        f"  {name}: {row['count']} grains in {row['axes']} axes, interval "
        f"{system.interval.value:g} s, {row['ticks']} intervals, seed {row['seed']}, "
        f"{'kicked' if row['kicks'] else 'no kicks'}; D = {row['diffusion']:.6g} m^2/s, "
        f"memory {row['memory']:.3g} s, the walk's departure {row['departure']:.2g}; "
        f"mean square from the start {row['state now']:.6g} um^2"
    ]
    for key, (mean, error) in row["averages"].items():
        lines.append(f"    {key}: {mean:.6g} ± {error:.2g}")
    for p in row["predictions"]:
        lines.append(
            f"    {p['theory']}: {p['prediction']:.7g} ± {p['prediction radius']:.1g} against "
            f"{p['measured']:.6g} ± {p['error']:.2g}: {p['separation']:.2f} sigma, {p['verdict']}"
        )
    rings = row["rings"]
    if rings:
        lines.append(
            f"    rings: observed {rings['observed']}, expected "
            f"{[round(e, 1) for e in rings['expected']]}; chi-squared {rings['chi squared']:.3f}"
            f" on {rings['degrees']} degrees, tail {rings['tail']:.3g}: {rings['verdict']}"
        )
    return lines


REPORTERS = {
    "szilard engine": _szilard_lines,
    "brownian grains": _grain_lines,
    "fluid": _fluid_lines,
    "spin lattice": _spin_lines,
    "heat engine": _engine_lines,
    **{kind: _counted_lines for kind in COUNTED},
    "optical table": optics_readings.report_lines,
    "wave bench": wave_bench_readings.report_lines,
    "induction": induction.report_lines,
}


# --- Einstein's relation in a gas --------------------------------------------------------


class _Read:
    """A run's estimate as verdict_row reads it: a mean and its standard error."""

    def __init__(self, mean, error):
        self.mean, self.error = mean, error


def einstein_relation(scene, name):
    """Einstein's relation now: D from the free runs, the mobility from the driven, D / (μ k T)
    with its jackknife error beside Einstein's 1 and A0.40's verdict, the measured drag beside
    Epstein's estimate, and the drag's rise at the drift (A12.102 to A12.104). A run whose
    heavy disc met a wall is refused (A12.102)."""
    system = scene.system(name)
    walls = sum(system.hits)
    if walls:  # A12.102: the heavy disc in an open gas
        raise ValueError(f"the heavy disc met a wall {walls} times while sampled (A12.102)")
    estimate = system.kinetic()
    row = {
        "name": name,
        "kind": system.kind,
        "pairs": len(system.free),
        "of pairs": system.pairs,
        "seed": system.seed,
        "window": system.window,
        "kinetic": estimate,
        "k T": BOLTZMANN.value * system.temperature,
        "wall meetings": walls,
        "ratio": None,
        "predictions": [],
    }
    if len(system.free) < einstein.LEAST_PAIRS:  # A12.102: a jackknife needs three pairs
        return row
    found = system.relation()
    d, mu, ratio = found["diffusion"], found["mobility"], found["ratio"]
    drift = mu[0] * system.force
    row.update(
        {
            "diffusion": d,
            "mobility": mu,
            "ratio": ratio,
            "drag": (1.0 / mu[0], mu[1] / mu[0] ** 2),
            "drift": drift,
            "memory": system.heavy[0] * mu[0],
            "drag rise": kinetic.drag_rise(drift, system.light[0], system.temperature,
                                           BOLTZMANN.value),  # fmt: skip  A12.104
            "drag over epstein": (1.0 / mu[0]) / estimate["drag"],
            "diffusion over epstein": d[0] / estimate["diffusion"],
        }
    )
    row["predictions"] = [
        verdict_row("Einstein 1905", Quantity(1.0, DIMENSIONLESS), _Read(*ratio),
                    "D / (mu k T)", "the pairs of runs"),  # fmt: skip
    ]
    return row


def einstein_evidence(row):
    """Einstein's ratio 1 beside the run's D / (μ k T), as the preset's evidence row."""
    return ("Einstein 1905: D = mu k T", Quantity(1.0, DIMENSIONLESS),
            statistic("D / (mu k T) from the pairs of runs", _Read(*row["ratio"]),
                      "the scene's pairs of runs"))  # fmt: skip


def _einstein_lines(scene, name):
    row = einstein_relation(scene, name)
    kin = row["kinetic"]
    lines = [
        f"  {name}: {row['pairs']} of {row['of pairs']} pairs of runs, seed {row['seed']}; "
        f"window {row['window'][0]:.4g} s to {row['window'][1]:.4g} s; the heavy disc's "
        f"wall meetings while sampled: {row['wall meetings']}",
        f"    Epstein's estimate: drag {kin['drag']:.5g} kg/s, D {kin['diffusion']:.5g} m^2/s, "
        f"drift {kin['drift']:.5g} m/s, memory {kin['memory']:.4g} s; n {kin['density']:.5g} "
        f"per m^2",
    ]
    if row["ratio"] is None:
        return lines
    d, mu, ratio = row["diffusion"], row["mobility"], row["ratio"]
    lines += [
        f"    D = {d[0]:.5g} ± {d[1]:.2g} m^2/s, {row['diffusion over epstein']:.4f} of "
        f"Epstein's; mu = {mu[0]:.5g} ± {mu[1]:.2g} s/kg; k T = {row['k T']:.5g} J",
        f"    D / (mu k T) = {ratio[0]:.4f} ± {ratio[1]:.4f}",
        f"    drag 1/mu = {row['drag'][0]:.5g} ± {row['drag'][1]:.2g} kg/s, "
        f"{row['drag over epstein']:.4f} of Epstein's; drift {row['drift']:.4g} m/s, the "
        f"drag's rise there {row['drag rise']:.2g}; memory M mu {row['memory']:.4g} s",
    ]
    for p in row["predictions"]:
        lines.append(
            f"    {p['theory']}: {p['label']} {p['prediction']:.7g} against {p['measured']:.5g}"
            f" ± {p['error']:.2g}: {p['separation']:.2f} sigma, {p['verdict']}"
        )
    return lines


REPORTERS["einstein relation"] = _einstein_lines
REPORTERS["body in space"] = bodies_in_space.report_lines


# --- spin-one-half systems (Tier 14c) ----------------------------------------------------


def _angle(direction):
    """A magnet's axis as its angle in degrees from z, in the x-z plane (A14c.1)."""
    return math.degrees(math.atan2(direction[0].value, direction[2].value))


def _analyser(direction):
    """An analyser's direction as its angle in degrees from x, in the x-y plane (A14c.2)."""
    return math.degrees(math.atan2(direction[1].value, direction[0].value))


def spin_beam_row(scene, name):
    """A beam now: its atoms drawn, the two spots' counts each with its binomial sigma (A14c.3),
    the magnet's axis as an angle from z, and the run's seed."""
    beam = spin_beam_of(scene, name)
    found = spin_beam_readings(scene, name)
    return {
        "name": name,
        "kind": beam.kind,
        "time": scene.time.value,
        "seed": beam.seed,
        "n_atoms": beam.n_atoms,
        "atoms": found["atoms"],
        "axis degrees": _angle(beam.axis),
        "fraction up": found["fraction up"],
        "spots": [
            {"label": "up", "count": found["up"], "sigma": found["sigma up"]},
            {"label": "down", "count": found["down"], "sigma": found["sigma down"]},
        ],
        "estimate": found["estimate"],
    }


def spin_pair_row(scene, name):
    """A pair run now: its pairs drawn, each correlation with its sigma, S with its sigma, the
    four analysers' angles, the model, and the two bounds S is set against (A14c.2)."""
    pairs = spin_pairs_of(scene, name)
    found = spin_pair_readings(scene, name)
    correlations = [
        {"label": label, "E": e, "sigma": sigma, "count": found["counts"][label]}
        for label, (e, sigma) in ((k, found["correlations"][k]) for k in SETTING_LABELS)
    ]
    return {
        "name": name,
        "kind": pairs.kind,
        "time": scene.time.value,
        "seed": pairs.seed,
        "model": pairs.model,
        "n_pairs": pairs.n_pairs,
        "pairs": found["pairs"],
        "angles": dict(zip(("a", "a'", "b", "b'"), (_analyser(v) for v in pairs.settings))),
        "correlations": correlations,
        "S": found["S"],
        "sigma S": found["sigma S"],
        "bounds": {"local": LOCAL_BOUND, "quantum": QUANTUM_BOUND},
        "gaps": sigma_gaps(found["S"], found["sigma S"]),
        "estimate": found["estimate"],
    }


def spin_settings(scene, name):
    """The choices a spin system takes, as the sandbox's fields show them: a beam's axis angle,
    or a pair run's four angles and its model."""
    system = scene.system(name)
    if system.kind == "spin beam":
        return {"name": name, "kind": system.kind, "axis degrees": _angle(system.axis),
                "drawn": system.drawn}  # fmt: skip
    return {"name": name, "kind": system.kind, "model": system.model, "drawn": system.drawn,
            "angles": dict(zip(("a", "a'", "b", "b'"), (_analyser(v) for v in system.settings)))}  # fmt: skip
