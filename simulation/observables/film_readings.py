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
import multiprocessing
import os
from concurrent.futures import ProcessPoolExecutor

from mathematics.core import enforcement
from physics.thermodynamics.units import BOLTZMANN
from simulation.observables import system_readings

HISTORY = 600  # records a film draws at most, the last always among them
_WORKERS = None  # the processes that read a light frame's rows, made on first use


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
    from simulation.observables import gas_readings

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


def _light_rows(charges, t, c, k, low, step, columns, rows):
    """The rows `rows` of a light frame's lattice: (bound, light) lists, row by row."""
    from physics.electromagnetism.fields_that_move import retarded

    near_limit = 1e-3 * min(step)
    bound, light = [], []
    for j in rows:
        y = low[1] + (j + 0.5) * step[1]
        guesses = {name: None for name, _, _ in charges}
        for i in range(columns):
            x = (low[0] + (i + 0.5) * step[0], y, 0.0)
            near, far = [0.0, 0.0, 0.0], 0.0
            for name, q, path in charges:
                tr = retarded.retarded_time_estimate(path, x, t, c, guesses[name])
                guesses[name] = tr
                r = path.position(tr)
                if math.dist(x, r) < near_limit:
                    continue  # A11.43: no field at the charge's own place
                velocity_E, acceleration_E, n = retarded.field_terms(
                    q, r, path.velocity(tr), path.acceleration(tr), x, c, k)  # fmt: skip
                near = [a + b for a, b in zip(near, velocity_E)]
                far += n[0] * acceleration_E[1] - n[1] * acceleration_E[0]  # (n x E)_z = c B_z
            bound.append(math.sqrt(math.fsum(a * a for a in near)))
            light.append(far)
    return bound, light


def _workers():
    global _WORKERS
    if _WORKERS is None:
        count = max(1, (os.cpu_count() or 2) - 1)
        _WORKERS = ProcessPoolExecutor(count, mp_context=multiprocessing.get_context("spawn"))
    return _WORKERS


def light_frame(scene, low, size, cells, trail=4e-15, trail_points=48):
    """What a film of driven charges draws at the scene's time (A11.43, A11.53): on a lattice
    of cells[0] by cells[1] points at the cells' centres across the rectangle from `low` (m)
    of `size` (m), in the plane z = 0, Lienard and Wiechert's two terms summed over the
    charges, read apart. "bound_V_m": the size of the velocity terms' sum, the field the
    charges carry with them; "light_cB_V_m": c B along z of the acceleration terms' sum, the
    light, signed. Row by row, the first row at low[1]. The retarded times are float
    estimates (retarded.retarded_time_estimate), so the lattice is a picture's estimate; a
    point within a thousandth of a cell of a charge's retarded place reads its other charges
    only. The rows are read in worker processes for a scene that bends no law outside a
    lifting block, and on this thread otherwise, the same arithmetic either way (A0.49).
    With each charge's place, speed over c and Lorentz factor, and its places over the last
    `trail` seconds at `trail_points` moments, newest first."""
    from physics.electromagnetism.fields_that_move import retarded

    space = scene.moving_fields
    if space.formulation != "retarded":
        raise ValueError(f"a film of light reads the retarded field; this scene's is "
                         f"{space.formulation!r} (A11.49)")  # fmt: skip
    t, c = scene.time.value, space.speed
    k = retarded.K_RANGE[0]
    columns, rows = cells
    step = (size[0] / columns, size[1] / rows)
    charges = [(name, q, path) for name, (q, path) in sorted(space.charges.items())]
    chunks = [range(j, min(j + 4, rows)) for j in range(0, rows, 4)]
    jobs = [(charges, t, c, k, tuple(low), step, columns, chunk) for chunk in chunks]
    if scene.bends() or enforcement.lifted():  # A0.49: a bent world is read on its own thread
        parts = [_light_rows(*job) for job in jobs]
    else:
        parts = _workers().map(_light_rows, *zip(*jobs))
    bound, light = [], []
    for b, l in parts:
        bound.extend(b)
        light.extend(l)
    found = []
    for name, q, path in charges:
        v = path.velocity(t)
        beta = math.sqrt(math.fsum(a * a for a in v)) / c
        found.append({"name": name, "charge_C": q, "place_m": list(path.position(t)[:2]),
                      "speed_over_c": beta, "gamma": 1.0 / math.sqrt(1.0 - beta * beta),
                      "trail_m": [list(path.position(max(0.0, t - trail * m / trail_points))[:2])
                                  for m in range(trail_points + 1)]})  # fmt: skip
    return {"time_s": t, "low": list(low), "size": list(size), "cells": list(cells),
            "bound_V_m": bound, "light_cB_V_m": light, "charges": found}  # fmt: skip


def reversed_gas_frame(scene):
    """What a film of the gases turned round draws at the scene's time, for every gas of the
    scene in the order added (A12.3, A12.4, A12.5, A12.27): its name, its turn (the first
    reversal's moment on the scene's clock, None if it has none), its box (low corner and
    size, m), and for each disc still in the box its place's midpoint (m, scene axes) and the
    radius of its place's range in diameters. The range is the Tier 0 ranges the disc carries
    while its place is proven: the ball about the midpoint that holds the box of its
    components' ranges, of radius sqrt(sum of the squared component radii). A disc whose
    proof has ended has no range, and its radius reads inf: the proof is gone. "proven" counts
    the discs whose range is smaller than one diameter (A12.5). Plain floats in SI units.
    Nothing here steps the scene or changes a gas."""
    from simulation.observables import gas_readings

    found = []
    for gas in scene.gases():
        engine = gas.engine
        diameter = gas.diameter.value
        now = engine.now
        places, ranges, starts, misses = [], [], [], []
        for index, disc in enumerate(engine.discs):
            if disc.escaped:
                continue
            if disc.proven:
                place = disc.place_at(now)
                midpoint = [c.value + lo for c, lo in zip(place, gas.low)]
                radius = math.sqrt(math.fsum(c.radius * c.radius for c in place))
            else:
                midpoint = [x + lo for x, lo in zip(disc.nominal_place(now), gas.low)]
                radius = math.inf
            start = gas.start_places[index]  # A12.3: the place at the start, engine axes
            places.append(midpoint)
            ranges.append(radius / diameter)
            starts.append([x + lo for x, lo in zip(start, gas.low)])
            misses.append(math.dist(start, disc.nominal_place(now)) / diameter)
        turns = gas_readings.reversals(scene, gas.name)
        returned = None
        if turns and "return" in turns[0]:  # A12.3: the return, once the clock has passed 2T
            turn, back = turns[0], turns[0]["return"]
            returned = {
                "return_s": gas.origin + turn["returns at"],
                "held": back["held"],
                "proven_share": back["proven"],
                "rms_diameters": back["rms"],
                "largest_diameters": back["largest"],
                "meetings_per_disc_at_turn": turn["collisions"],
            }
        found.append({
            "name": gas.name,
            "count": len(places),
            "turn_s": gas.origin + gas.reversals[0] if gas.reversals else None,
            "return": returned,
            "low": list(gas.low),
            "size": list(gas.size),
            "diameter_m": diameter,
            "time_s": scene.time.value,
            "places_m": places,
            "range_diameters": ranges,
            "start_places_m": starts,
            "miss_diameters": misses,
            "proven": sum(1 for r in ranges if r < 1.0),
            "meetings_per_disc": engine.collisions_per_disc(),
        })  # fmt: skip
    return found


def slinky_frame(scene, most=HISTORY):
    """What a film of a falling slinky draws at the scene's time (A9.13, A9.22): every coil's
    place and speed now, the top's and the bottom's heights (the first and last coil, named
    "Slinky n") and a rigid body's height beside them ("Rigid bottom", where the scene has it)
    at each recorded step, decimated to `most` points with the last kept; the scene's watch on
    the bottom's height: the first moment it is noticed and the window proven to hold it, both
    None where the watch has not fired. Plain floats in SI units. Nothing here steps the scene
    or changes a body."""
    coils = sorted((obj for obj in scene.objects() if obj.name.startswith("Slinky ")),
                   key=lambda obj: int(obj.name.split()[-1]))  # fmt: skip
    if not coils:
        raise ValueError("the scene holds no slinky to film")
    rigid = [obj for obj in scene.objects() if obj.name == "Rigid bottom"]
    top, bottom = coils[0], coils[-1]
    rows = []
    for obj in coils:
        state = scene.reading(obj.id)
        rows.append({
            "name": obj.name,
            "place_m": [c.value for c in state.x],
            "speed_m_s": math.sqrt(math.fsum(c.value * c.value for c in state.v)),
        })  # fmt: skip
    traces = {"top": scene.trace(top.id), "bottom": scene.trace(bottom.id)}
    if rigid:
        traces["rigid"] = scene.trace(rigid[0].id)
    count = min(len(trace.time) for trace in traces.values())
    kept = _kept(count, most)
    history = {"time": [traces["top"].time[i] for i in kept]}
    for key, trace in traces.items():
        history[f"{key}_m"] = [trace.column("x", 1)[i] for i in kept]
    watch_fired = None
    for watch in scene.watches():
        if watch.kind == "position" and watch.object_ids and watch.object_ids[0] == bottom.id:
            found = scene.occurrences(watch)
            if found:
                first = found[0]
                window = first.window  # a Quantity with its range: the moment proven to hold it
                watch_fired = {
                    "target_m": watch.target.value,
                    "noticed_s": float(first.noticed.value),
                    "window_s": None if window is None else [
                        float(window.value - window.radius), float(window.value + window.radius)],
                }  # fmt: skip
            break
    from simulation.observables import readings

    starts = [scene.trace(obj.id).column("x", 1)[0] for obj in coils]  # each coil's start height
    moved = [k for k in range(len(coils)) if abs(rows[k]["place_m"][1] - starts[k]) > 1e-3]
    front = max(moved) if moved else None  # the lowest coil moved more than 1 mm (A9.13)
    spring_rows = readings.springs(scene)
    links = []
    for k in range(len(coils) - 1):  # the spring between coil k and coil k + 1, from the top
        ids = (coils[k].id, coils[k + 1].id)
        row = next((r for r in spring_rows if (r["first"], r["second"]) in (ids, ids[::-1])), None)
        weight = scene.weight(coils[k].id)  # the coil's weight in the pull, its magnitude
        weight_N = None if weight is None else math.sqrt(
            math.fsum(c.value * c.value for c in weight))
        tension = None if row is None else row["tension"]["value"]
        links.append({
            "name": None if row is None else row["name"],
            "tension_N": tension,
            "stretch_m": None if row is None else row["stretch"]["value"],
            "tension_over_coil_weight": (None if tension is None or not weight_N
                                         else tension / weight_N),
        })  # fmt: skip
    return {
        "time_s": scene.time.value,
        "coils": rows,
        "starts_m": starts,
        "start_length_m": starts[0] - starts[-1],
        "front": None if front is None else {
            "index": front, "height_m": rows[front]["place_m"][1]},  # fmt: skip
        "links": links,
        "top_m": rows[0]["place_m"][1],
        "bottom_m": rows[-1]["place_m"][1],
        "rigid_m": scene.reading(rigid[0].id).x[1].value if rigid else None,
        "rigid_place_m": [c.value for c in scene.reading(rigid[0].id).x] if rigid else None,
        "history": history,
        "bottom_watch": watch_fired,
    }  # fmt: skip


def _arrival(scene, body_id, index):
    """The first moment the scene's position watch number `index` on the body is noticed, with
    the window proven to hold it: None where it has not fired (the watches in scene order)."""
    watches = [w for w in scene.watches()
               if w.kind == "position" and w.object_ids and w.object_ids[0] == body_id]
    if len(watches) <= index:
        return None
    found = scene.occurrences(watches[index])
    if not found:
        return None
    window = found[0].window
    return {"noticed_s": float(found[0].noticed.value),
            "window_s": None if window is None else [float(window.value - window.radius),
                                                     float(window.value + window.radius)]}


def hanging_weight_frame(scene):
    """What the film of the slinky with a weight at its end reads: the formulas of
    physics/oscillation/falling_slinky.py with the model slinky's record (A9.29 to A9.31),
    beside the scene's own watches: the weight's first 1 mm (its start to fall), the weight's
    landing on the floor 1 m below, the rigid twin's landing, and the ceiling's and floor's
    heights. Plain floats in SI units; nothing here steps the scene."""
    from mathematics.core.quantity import METRE, decimal
    from mathematics.core.units_dynamics import KILOGRAM
    from physics.oscillation import falling_slinky as law
    from mathematics.core.units_oscillation import STIFFNESS

    frame = slinky_frame(scene)
    coils = sorted((obj for obj in scene.objects() if obj.name.startswith("Slinky ")),
                   key=lambda obj: int(obj.name.split()[-1]))  # fmt: skip
    weight_id = coils[-1].id
    twin = [obj for obj in scene.objects() if obj.name == "Rigid bottom"]
    mass = decimal(repr(law.MODEL_MASS), KILOGRAM)
    weight = decimal(repr(law.MODEL_WEIGHT), KILOGRAM)
    stiffness = decimal(repr(law.MODEL_STIFFNESS), STIFFNESS)
    drop = decimal(repr(law.MODEL_DROP), METRE)
    t_c = law.collapse_time(mass, weight, stiffness)
    landing = law.landing_time(t_c, drop)
    instant = law.instant_landing_time(drop)
    start = frame["starts_m"][-1]
    n = len(coils)
    collapse, landed = law.chain_model_error(mass, weight, stiffness, n, drop)  # derived (A9.29)
    lag = law.watch_lag(mass, weight, stiffness)
    model_error = {
        "collapse_error_s": [collapse.value, collapse.radius],
        "landing_error_s": [landed.value, landed.radius],
        "watch_lag_s": lag.value,
    }
    return {
        "coils": len(coils),
        "model_error": model_error,
        "formula": {"t_c_s": t_c.value, "t_c_radius_s": t_c.radius,
                    "landing_s": landing.value, "twin_landing_s": instant.value},
        "run": {"weight_moves": _arrival(scene, weight_id, 0),
                "weight_lands": _arrival(scene, weight_id, 1),
                "twin_lands": None if not twin else _arrival(scene, twin[0].id, 0)},
        "ceiling_m": law.MODEL_CEILING,
        "start_m": start,
        "floor_m": start - law.MODEL_DROP,
        "mass_kg": law.MODEL_MASS,
        "weight_kg": law.MODEL_WEIGHT,
    }


def atom_ladders(z, alphas, n_max=3, workers=None):
    """simulation/atom_world.py's ladder_at at each alpha, solved in worker processes before a levels film's first frame
    (offline: no Scene runs in a worker, and alpha enters ladder_at as an argument, A0.49)."""
    from simulation.mixins import atom_world

    alphas = list(alphas)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(atom_world.ladder_at, [z] * len(alphas), alphas, [n_max] * len(alphas), chunksize=4))
