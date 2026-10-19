"""The readings a film of a heat engine draws at the scene's time, read from the engine's own
system (HeatEngineSystem, simulation/engines.py) and from the scene's readings.

Each molecule's place along the axis, its velocity along it and its kinetic energy in units
of k T_c (A12.74); the leg now and its bath (A12.75); the piston's force and the gas's
temperature; the records from the start, decimated to a fixed number of points with the last
kept; the books of work and heat, cumulated over the turns and the part turn now (A12.73); and
the quasi-static cycle and Carnot's bound beside each turn's efficiency (A12.75, A12.76). Plain
floats in SI units. Nothing here steps the scene or changes the system.
"""

import math

from engine.tier12_thermodynamics.units import BOLTZMANN
from simulation import system_readings

HISTORY = 600  # records a film draws at most, the last always among them


def _kept(count, most):
    """Indices of the records a film draws: every stride-th, the first and the last."""
    if count == 0:
        return []
    stride = max(1, -(-count // most))  # ceiling division
    kept = list(range(0, count, stride))
    if kept[-1] != count - 1:
        kept.append(count - 1)
    return kept


def _bath_name(bath, system):
    """"hot" or "cold" for the bath a leg is in contact with, None for an insulating wall."""
    if bath is None:
        return None
    hot, cold = system.hot.value, system.cold.value
    return "hot" if abs(bath - hot) <= abs(bath - cold) else "cold"


def heat_engine_frame(scene, name, most=HISTORY):
    """The heat engine `name` at the scene's time, as plain data for a film (A12.66, A12.75)."""
    system = scene.system(name)
    if system.kind != "heat engine":
        raise ValueError(f"{name!r} is not a heat engine, but a {system.kind}")
    gas, k = system.gas, BOLTZMANN.value
    legs = system.legs
    duration, _, bath, kind = legs[system.leg]
    progress = system.leg_time / duration if duration > 0.0 else None
    row = system_readings.heat_engine(scene, name)
    cold_kT = k * system.cold.value
    energies = [0.5 * system.mass * (v * v + a) for v, a in zip(gas.v, gas.across)]
    record = system.record
    kept = _kept(len(record["time"]), most)
    history = {key: [record[key][i] for i in kept] for key in ("time", "length", "force",
               "temperature", "leg")}  # fmt: skip
    history["time"] = [system.origin + t for t in history["time"]]
    history["leg_kind"] = [legs[i][3] for i in history["leg"]]
    history["bath_K"] = [legs[i][2] for i in history["leg"]]
    history["bath"] = [_bath_name(legs[i][2], system) for i in history["leg"]]
    finished = [dict(turn) for turn in system.finished]
    return {
        "name": name,
        "cycle": system.cycle,
        "ideal_name": system.ideal.name,
        "time_s": scene.time.value,
        "turns": len(finished),
        "turn_time_s": system.turn_time,
        "count": system.count,
        "axes": system.axes,
        "mass_kg": system.mass,
        "seed": system.seed,
        "hot_K": system.hot.value,
        "cold_K": system.cold.value,
        "piston_speed_m_s": system.piston_speed.value,
        "size_from_m": system.size_from.value,
        "size_to_m": system.size_to.value,
        "length_m": gas.length,
        "temperature_K": gas.temperature(k),
        "force_N": record["force"][-1] if record["force"] else None,
        "leg": {"index": system.leg, "kind": kind, "bath_K": bath,
                "bath": _bath_name(bath, system), "progress": progress},  # fmt: skip
        "molecules": {
            "places_m": list(gas.x),
            "speeds_m_s": list(gas.v),
            "energy_over_kT_cold": [e / cold_kT for e in energies],
        },
        "history": history,
        "work_J": gas.work,
        "heat_J": gas.heat,
        "heat_hot_J": math.fsum([t["hot"] for t in finished] + [system.turn["hot"]]),
        "heat_cold_J": math.fsum([t["cold"] for t in finished] + [system.turn["cold"]]),
        "turn_now": dict(system.turn),
        "finished": finished,
        "first_law": row["first law"],
        "quasi_static_efficiency": row["quasi-static efficiency"],
        "ideal_path": [list(point) for point in row["ideal path"]],
        "carnot": row["carnot"],
        "average_efficiency": row["average"],
        "predictions": row["predictions"],
    }


def gas_frame(scene, name):
    """What a film of a gas in a plane draws at the scene's time (A12.105): the box, every
    disc's place on the scene's axes with its kinetic energy over k times the gas's starting
    temperature, the latest reading of the rings about the centre, and the blast's readings
    (gas_readings.blast) where the gas holds one. Plain floats in SI units."""
    from simulation import gas_readings

    gas = scene.gas(name)
    engine = gas.engine
    kT = BOLTZMANN.value * gas.temperature.value
    places, ratios = [], []
    for index, disc in enumerate(engine.discs):
        if disc.escaped:
            continue
        places.append(gas.place(index)[:2])
        ratios.append(0.5 * disc.m * math.fsum(c * c for c in disc.v) / kT)
    found = {"name": gas.name, "count": gas.count, "low": list(gas.low), "size": list(gas.size),
             "radius_m": 0.5 * gas.diameter.value, "places_m": places, "energy_over_kT": ratios,
             "temperature_K": gas.temperature.value, "time_s": scene.time.value,
             "rings": gas.blast_log[-1][1] if gas.blast_log else None, "blast": None}  # fmt: skip
    if gas.blasts:
        found["blast"] = gas_readings.blast(scene, name)
    return found
