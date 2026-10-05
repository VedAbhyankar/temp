"""What a scene reads as: plain records for a person, a file, or the sandbox.

Nothing here computes physics: each value is the scene's, or the engine's
calculator evaluated along the scene's own phases. Every value travels as a
figure, {"value", "radius", "unit"}: its nominal value in SI units, its error
range and its unit, so nothing that leaves the simulation loses either.

snapshot() is the scene at one moment, the spec's SimulationState: plain data,
writable as JSON. history_csv() is a whole run, a row per body per step.
event_rows() are the events with their windows and verdicts.
compare_step_sizes() runs copies of a scene at other step sizes.
"""

import csv
import io

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as ENGINE_ASSUMPTIONS
from engine.tier0_kinematics_scalar.quantity import SECOND, require
from simulation.assumptions import ASSUMPTIONS as SIMULATION_ASSUMPTIONS
from simulation.scene import Watch

COMPARISON_LIMIT = 1000.0 * SECOND  # a compared run that never reaches its stop ends here


def figure(quantity):
    """A quantity as plain data: {"value", "radius", "unit"}."""
    return {"value": quantity.value, "radius": quantity.radius, "unit": str(quantity.dimension)}


def watch_label(scene, watch):
    """What a watch asks, in words: "Ball reaches x = 0 m"."""
    first = scene.get_object(watch.object_ids[0]).name
    if watch.kind == "meeting":
        return f"{first} meets {scene.get_object(watch.object_ids[1]).name}"
    symbol = "x" if watch.kind == "position" else "v"
    return f"{first} reaches {symbol} = {watch.target.value:g} {watch.target.dimension}"


def stop_label(scene):
    """What the scene stops at, in words."""
    stop = scene.stop
    if stop is None:
        return "none"
    if isinstance(stop, Watch):
        return f"when {watch_label(scene, stop)}"
    return f"at t = {stop.value:g} {stop.dimension}"


def snapshot(scene):
    """The scene now, the spec's SimulationState, as plain data."""
    objects = []
    for obj in scene.objects():
        reading = scene.reading(obj.id)
        objects.append(
            {
                "id": obj.id,
                "name": obj.name,
                "color": obj.color,
                "x": figure(reading.x),
                "v": figure(reading.v),
                "a": figure(reading.a),
                "calculator_x": figure(reading.calculator_x),
                "calculator_v": figure(reading.calculator_v),
                "agrees": scene.agrees_with_calculator(obj.id),
            }
        )
    return {
        "time": figure(scene.time),
        "step_size": figure(scene.step_size),
        "stop": stop_label(scene),
        "stopped": scene.stopped,
        "objects": objects,
        "events": event_rows(scene),
    }


def event_rows(scene):
    """Every event the scene has noticed, as plain data, in watch order."""
    rows = []
    for occurrence in scene.occurrences():
        bodies = []
        for object_id in occurrence.watch.object_ids:
            x_now, v_now = occurrence.states[object_id]
            body = {
                "id": object_id,
                "name": scene.get_object(object_id).name,
                "x_noticed": figure(x_now),
                "v_noticed": figure(v_now),
            }
            if object_id in occurrence.state_windows:
                x_window, v_window = occurrence.state_windows[object_id]
                body["x_window"], body["v_window"] = figure(x_window), figure(v_window)
            if object_id in occurrence.calculator_states:
                x_calc, v_calc = occurrence.calculator_states[object_id]
                body["calculator_x"], body["calculator_v"] = figure(x_calc), figure(v_calc)
            bodies.append(body)
        rows.append(
            {
                "watch": watch_label(scene, occurrence.watch),
                "number": occurrence.number,
                "noticed": figure(occurrence.noticed),
                "window": None if occurrence.window is None else figure(occurrence.window),
                "calculator": (
                    None if occurrence.calculator is None else figure(occurrence.calculator)
                ),
                "validated": occurrence.validated,
                "reason": occurrence.reason,
                "bodies": bodies,
            }
        )
    return rows


def calculator_curve(scene, object_id, times):
    """The calculator's (t, x, v) for a body at each time given, along the
    same history the body followed: each time read on the phase in force then."""
    return [(figure(t), *(figure(q) for q in scene.calculator_state(object_id, t))) for t in times]


def compare_step_sizes(scene, step_sizes, limit=COMPARISON_LIMIT):
    """The scene from its start, run at each step size to its stop (or to
    `limit`): one record per step size, each holding the copy that ran. The
    scene itself does not move."""
    if scene.stop is None:
        raise ValueError("comparing step sizes needs a stop: a moment, or a watch to wait for")
    runs = []
    for step_size in step_sizes:
        copy = scene.copy()
        copy.reset()
        copy.set_step_size(require(step_size, SECOND, "a step size"))
        stopped = copy.run(limit=limit)
        runs.append(
            {
                "step_size": figure(copy.step_size),
                "stopped": stopped,
                "time": figure(copy.time),
                "events": event_rows(copy),
                "scene": copy,
            }
        )
    return runs


HISTORY_COLUMNS = (
    "object",
    "name",
    "time_s",
    "time_radius_s",
    "x_m",
    "x_radius_m",
    "v_m_per_s",
    "v_radius_m_per_s",
    "a_m_per_s2",
    "a_radius_m_per_s2",
    "calculator_x_m",
    "calculator_x_radius_m",
    "calculator_v_m_per_s",
    "calculator_v_radius_m_per_s",
)


def history_csv(scene):
    """The whole run as CSV text: a row per body per recorded step, the unit
    in every column heading, each value beside its error range, and the
    calculator's position and velocity at the same moment."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HISTORY_COLUMNS)
    for obj in scene.objects():
        trace = scene.trace(obj.id)
        for i in range(len(trace.time)):
            moment, phase = scene.recorded(obj.id, i)
            x_calc, v_calc = scene.calculator_state(obj.id, moment, phase)
            writer.writerow(
                [
                    obj.id, obj.name, repr(trace.time[i]), repr(trace.time_radius[i]),
                    repr(trace.x[i]), repr(trace.x_radius[i]), repr(trace.v[i]),
                    repr(trace.v_radius[i]), repr(trace.a[i]), repr(trace.a_radius[i]),
                    repr(x_calc.value), repr(x_calc.radius),
                    repr(v_calc.value), repr(v_calc.radius),
                ]
            )  # fmt: skip
    return out.getvalue()


def assumptions_held():
    """Every assumption the engine and the simulation make, as plain data."""
    return [
        {
            "id": assumption.id,
            "title": assumption.title,
            "statement": assumption.statement,
            "enforced_by": list(assumption.enforced_by),
            "checked_by": list(assumption.checked_by),
            "layer": layer,
        }
        for layer, registry in (
            ("engine", ENGINE_ASSUMPTIONS),
            ("simulation", SIMULATION_ASSUMPTIONS),
        )
        for assumption in registry
    ]
