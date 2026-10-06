"""What the sandbox shows of the Scene's statistical systems, as plain data.

Each reading of a run is a statistic: a mean with its standard error, labelled
"statistical", beside the exact prediction that applies, a proven range labelled "proven",
and A0.40's verdict between them (A12.70). The predictions are cached by their arguments,
since a lattice's exact energy is the same at every frame of a stretch.
"""

import functools

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier12_thermodynamics import ising_exact, montecarlo
from simulation import data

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


REPORTERS = {"spin lattice": _spin_lines}
