"""What a scene reads as: plain records for a person, a file, or the sandbox.

Nothing here computes physics: each value is the scene's, or the engine's
calculator evaluated along the scene's own phases. Every value travels as a
figure, {"value", "radius", "unit"}: its nominal value in SI units, its error
range and its unit, so nothing that leaves the simulation loses either. A
vector travels as {"unit", "axes", "components", "magnitude"}: each component a
{"value", "radius"} in the one unit, and its length a figure.

snapshot() is the scene at one moment, the spec's SimulationState: plain data,
writable as JSON. history_csv() is a whole run, a row per body per step.
event_rows() are the events with their windows and verdicts.
compare_step_sizes() runs copies of a scene at other step sizes. relative()
is one body's motion seen from another.
"""

import csv
import math
import io
import linecache
from bisect import bisect_left
import re

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    IndeterminateError,
    Quantity,
    require,
)
from mathematics.core.quantity import agrees as quantities_agree
from mathematics.core.quantity import rounded_up  # noqa: F401  (the sandbox writes ranges rounded up)
from physics.kinematics import vector_closed_form as vector_calculator
from physics.relativity.special import lorentz
from physics.kinematics.telemetry import TELEMETRY
from mathematics.geometry.vector import Vector
from mathematics.geometry.vector import agrees as vectors_agree
from physics.dynamics import closed_form as dynamics
from physics.energy import energy as energies
from physics.momentum import momentum as momenta
from physics.gravitation import gravity as gravitation
from physics.rotation.shapes import Ball, Box, Disc, Dumbbell, LumpedRod, Ring
from physics.collision.restitution import SpeedLaw
from simulation.mechanics import oscillator
from simulation.observables import handedness as frame_sense
from simulation.mixins import phase_patch as patches
from simulation.mixins import prescribed
from simulation.observables.charge_readings import (
    charge_rows,
    cyclotron,
    equipotentials,
    field_layers,
    field_line,
)
from simulation.mechanics.charge_drawing import drawing as charge_drawing  # noqa: F401  what the views draw
from simulation.epistemic import data
from simulation.observables import gas_readings
from simulation.epistemic import registry as registries
from simulation.state_cache import state_cached, state_value
from simulation.mechanics import frames as chosen_frames
from simulation.mechanics import propagation as propagation_rows
from simulation.mechanics import rigidity as limits
from simulation.epistemic import universe as universes
from simulation.spacetime import relativity as relativistic
from simulation.observables.reading_core import _readings_now, figure, reading_of  # noqa: F401
from simulation.scene_types import ScheduledForce, Watch

COMPARISON_LIMIT = 1000.0 * SECOND  # a compared run that never reaches its stop ends here
AXIS_NAMES = ("x", "y", "z", "w")  # along, up, across (A1.10), and the fourth of four (A1.14)
RESTARTS = ("v", "collision", "contact")  # A4.11, A7.15: velocities set in an instant



# _readings_now and reading_of are imported and re-exported from simulation.reading_core.


def forces_of(scene, object_id):
    """The body's named forces now (Scene.forces), taken once for each state of the scene; the
    dict is shared, a caller does not change it."""
    return state_value(scene, ("forces", object_id), lambda: scene.forces(object_id))


def pulls_of(scene, object_id):
    """The others' pulls on the body now (Scene.pulls), taken once for each state."""
    return state_value(scene, ("pulls", object_id), lambda: scene.pulls(object_id))


def net_force_of(scene, object_id):
    """The net force on the body now (Scene.net_force), taken once for each state."""
    return state_value(scene, ("net_force", object_id), lambda: scene.net_force(object_id))


def agrees_of(scene, object_id):
    """Scene.agrees_with_calculator, from the state's one reading of the body."""
    def read():
        reading = reading_of(scene, object_id)
        if reading.calculator_x is None:
            return None
        return vectors_agree(reading.x, reading.calculator_x) and vectors_agree(
            reading.v, reading.calculator_v
        )

    return state_value(scene, ("agrees", object_id), read)


def _bent_ends(scene, x):
    """A line's place as its two ends where A0.8 is bent, the ends left where the arithmetic puts them: a
    midpoint and radius rebuilt from them round the ends again, and the miss of the truth is below an ulp."""
    if scene.axes != 1 or scene.rule("A0.8") is not False or isinstance(x, Vector):
        return {}
    return {"x_ends": (x.lower, x.upper)}


# figure is imported and re-exported from simulation.reading_core.


def _values(value):
    """A value as plain numbers: a float, or a list of one per axis."""
    return [c.value for c in value] if isinstance(value, Vector) else value.value


def _object_label(scene, object_id):
    """Display name for a body id, or a general-solver adapter name when present."""
    try:
        return scene.get_object(object_id).name
    except KeyError:
        adapters = getattr(scene, "_general_solvers", {}) or {}
        if object_id in adapters:
            return getattr(adapters[object_id], "name", str(object_id))
        return str(object_id)


def watch_label(scene, watch):
    """What a watch asks, in words: "Ball reaches x = 0 m"; in two or three
    axes, naming the axis: "Ball reaches y = 0 m", "Dart reaches v_z = 0 m/s",
    "Dart meets Monkey along x"."""
    if hasattr(watch, "part"):  # an action world's watch: a particle or a coordinate, its target a float in SI
        return _action_watch_label(watch)
    first = _object_label(scene, watch.object_ids[0])
    axis = None if watch.axis is None else AXIS_NAMES[watch.axis]
    if watch.kind == "meeting":
        along = "" if axis is None else f" along {axis}"
        return f"{first} meets {_object_label(scene, watch.object_ids[1])}{along}"
    if watch.kind == "proper time":  # A13.20: the body's own clock
        return f"{first}'s clock reads {watch.target.value:g} {watch.target.dimension}"
    if watch.kind.endswith(("maximum", "minimum")):  # B6: an extremum has no target
        return f"{first}'s {watch.kind}" + ("" if axis is None else f" along {axis}")
    if watch.kind == "position":
        symbol = axis or "x"
    else:
        symbol = "v" if axis is None else f"v_{axis}"
    return f"{first} reaches {symbol} = {watch.target.value:g} {watch.target.dimension}"


def _action_watch_label(watch):
    """An action watch in words: "Bob reaches v_x = 0 m/s", "Bob reaches theta = 0.5"."""
    part = watch.part
    if part.coordinate is not None:  # a coordinate is of dimension 1; its rate is per second
        symbol = part.name if watch.kind == "position" else f"rate of {part.name}"
        unit = "" if watch.kind == "position" else " 1/s"
        return f"{part.name} reaches {symbol} = {watch.target:g}{unit}"
    axis = None if watch.axis is None else AXIS_NAMES[watch.axis]
    if watch.kind == "position":
        symbol, unit = axis or "x", "m"
    else:
        symbol, unit = ("v" if axis is None else f"v_{axis}"), "m/s"
    return f"{part.name} reaches {symbol} = {watch.target:g} {unit}"


def stop_moment(scene):
    """The moment in seconds the scene is set to stop at, for a time axis that spans the run;
    None when it stops at a watch or has no stop."""
    stop = scene.stop
    if stop is None or isinstance(stop, Watch) or hasattr(stop, "part"):  # a watch, or an action world's
        return None
    return stop.value


def stop_label(scene):
    """What the scene stops at, in words."""
    stop = scene.stop
    if stop is None:
        return "none"
    if isinstance(stop, Watch):
        return f"when {watch_label(scene, stop)}"
    if hasattr(stop, "part"):  # a watch on an action world's part (simulation/mechanics/action_watches.py)
        return f"when {stop.part.name}'s {stop.kind} reaches {stop.target:g}"
    return f"at t = {stop.value:.8g} {stop.dimension}"  # eight figures, as the clock: no 2.36059e+06 s


@state_cached
def frame(scene):
    """The frame the scene is read in, as plain data; None for the scene's own (A2.20).

    Its rider's name, whether its forces are counted, and per body with a mass the
    place, velocity and acceleration read there, the real net force, each of the
    frame's forces by name, the forces counted, what they leave unexplained, and
    whether the first two laws hold there: the unexplained acceleration holds zero.
    """
    chosen = scene.frame
    if chosen is None:
        return None
    rows = [
        {
            "id": row["id"],
            "name": row["name"],
            "holds": row["holds"],
            "fictitious": {name: figure(f) for name, f in row["fictitious"].items()},
            **{key: figure(row[key]) for key in ("x", "v", "a", "force", "counted")},
            "unexplained": figure(row["unexplained"]),
        }
        for row in scene.frame_view()
    ]
    return {
        "rider": scene.get_object(chosen["rider"]).name,
        "turning": bool(chosen.get("turning")),
        "counted": scene.fictitious_forces,
        "bodies": rows,
    }


def drawn_in_frame(scene, snapshot):
    """The snapshot as a view draws it from the chosen frame; the snapshot itself while
    the scene is read in its own (A2.20, A6.13).

    Every body's x, v and a are read there (simulation.frames.drawn), a rigid or static
    body's angle too; a body with a mass has its forces, pulls and weight read along the
    frame's axes, the frame's own forces by name ("frame_forces", none unless counted),
    and as its net force the forces the frame counts, so that m a' = F holds on the
    drawing exactly when the Frame tab says the laws hold. The calculator's place is the
    scene's, so none is drawn here. "drawn_in" names the frame, for the view's title, and the id
    of its rider ("origin"), which stands at x' = 0 and keeps v' = 0 whatever is dragged.
    """
    if scene.frame is None:
        return snapshot
    seen, chosen = chosen_frames.drawn(scene), snapshot["frame"]
    rows = {row["id"]: row for row in chosen["bodies"]}  # frame(): one row per body with a mass
    along = lambda vector: figure(chosen_frames.along(scene, vector))  # noqa: E731
    objects = []
    for body in snapshot["objects"]:
        found = seen[body["id"]]
        body = dict(body, calculator_x=None, **{k: figure(found[k]) for k in ("x", "v", "a")})
        if "mass" in body:
            row, weight = rows[body["id"]], scene.weight(body["id"])
            body["forces"] = {n: along(f) for n, f in scene.forces(body["id"]).items()}
            body["pulls"] = {
                scene.get_object(other).name: along(pull)
                for other, pull in scene.pulls(body["id"]).items()
            }
            body["weight"] = None if weight is None else along(weight)
            body["frame_forces"] = dict(row["fictitious"]) if chosen["counted"] else {}
            body["net_force"] = row["counted"]  # A2.20: what the frame counts
        if "turning" in body:
            body["turning"] = dict(body["turning"], orientation=figure(found["angle"]))
        if "static" in body:
            body["static"] = dict(body["static"], orientation=figure(found["angle"]))
        objects.append(body)
    drawn_in = {key: chosen[key] for key in ("rider", "turning", "counted")}
    drawn_in["origin"] = scene.frame["rider"]  # the id of the body at the frame's origin
    return dict(snapshot, objects=objects, drawn_in=drawn_in)


PLANE_AXES = ("x", "y")  # the plane a space of four axes is drawn on: its first two (A1.14)
LEFT_OUT_AXES = ("z", "w")  # the two axes a projection leaves out, read as numbers


def _shadow(vector):
    """A vector's shadow on the plane of the first two axes, as a figure: its x and y, and
    its length in that plane, the magnitude of the two components (A1.18)."""
    return figure(Vector(vector[0], vector[1]))


def projection(scene, snapshot):
    """The snapshot of a space of four axes as the plane view draws it, projected onto the plane
    of its first two axes (A1.14). Each body's place, velocity and acceleration, its forces, pulls,
    weight and net force are their shadows on that plane, and "projection" names the plane and,
    for each body, its z and w (place and velocity) that the drawing leaves out, as numbers. A
    projection is not the scene: a body whose orbit lies in the z-w plane is drawn at the origin.
    The snapshot itself for a scene of any other number of axes."""
    if snapshot["axes"] != 4:
        return snapshot
    objects, left_out = [], {}
    for body in snapshot["objects"]:
        reading = reading_of(scene, body["id"])
        found = dict(body, x=_shadow(reading.x), v=_shadow(reading.v), a=_shadow(reading.a))
        if reading.calculator_x is not None:
            found["calculator_x"] = _shadow(reading.calculator_x)
        if reading.calculator_v is not None:
            found["calculator_v"] = _shadow(reading.calculator_v)
        if "mass" in body:
            found["forces"] = {name: _shadow(f) for name, f in scene.forces(body["id"]).items()}
            found["pulls"] = {
                scene.get_object(other).name: _shadow(pull)
                for other, pull in scene.pulls(body["id"]).items()
            }
            weight = scene.weight(body["id"])
            found["weight"] = None if weight is None else _shadow(weight)
            found["net_force"] = _shadow(scene.net_force(body["id"]))
        left_out[body["id"]] = {
            "x": [figure(reading.x[axis]) for axis in (2, 3)],
            "v": [figure(reading.v[axis]) for axis in (2, 3)],
        }
        objects.append(found)
    named = {"plane": list(PLANE_AXES), "left_out": list(LEFT_OUT_AXES), "bodies": left_out}
    return dict(snapshot, objects=objects, projection=named)


def frame_path(scene, object_id, indices):
    """A body's recorded places at the samples `indices`, read from the chosen frame as it
    stood at each (simulation.frames.path), as (x, y[, z]) for drawing."""
    return [
        tuple(c["value"] for c in figure(place)["components"])
        for place in chosen_frames.path(scene, object_id, indices)
    ]


def sample_times(scene, object_id, indices):
    """The moments, in s, of a body's recorded samples at `indices`: the third axis of a view
    that stacks the plane through time."""
    trace = scene.trace(object_id)
    return [trace.time[i] for i in indices]


def frame_axes(scene, indices, from_frame):
    """The axes of the frame a drawing is not made from, at the chosen frame's rider's samples
    `indices` (simulation.frames.stack_axes), as plain numbers: [(t, (x, y[, z]), angle)],
    the origin in m and the angle in rad of the other frame's x axis from the drawing's."""
    return [
        (t, tuple(c["value"] for c in figure(origin)["components"]),
         0.0 if angle is None else angle.value)
        for t, origin, angle in chosen_frames.stack_axes(scene, indices, from_frame)
    ]  # fmt: skip


def snapshot(scene, kept=None):
    """The scene now (_snapshot). With `kept`, an earlier snapshot of the same scene, the readings
    the system's totals, the environment, the laws, their warnings, the world's estimate and the bent
    assumptions (which recompute every pair force and the energy of every disc) are the kept snapshot's own, and the snapshot
    says when they were read: "slow_read_at", the figure of the time of the kept snapshot, which the
    sandbox plays in (viz.refresh). Without `kept`, every reading is of this state, taken once for
    each state."""
    if kept is None:
        return _whole_snapshot(scene)
    return _snapshot(scene, kept)


@state_cached
def _whole_snapshot(scene):
    return _snapshot(scene, None)


def _snapshot(scene, kept):
    """The scene now, the spec's SimulationState, as plain data. Each body
    carries its telemetry, every quantity the implemented tiers compute about
    it (A1.12): none for a body on a line, which Tier 0 moves. A body with a
    mass also carries its mass, its named forces, its weight in the scene's
    field, the net force on it now, its energy and its momentum, m v, and its
    radius if it has one; the scene carries its field, how its bodies collide,
    the integrator its bodies with a mass are stepped by, whether they pull one
    another, and the whole system's momentum and energy (system())."""
    objects, norm = [], scene.norm  # A1.26: every vector's length by the universe's norm
    for obj in scene.objects():
        reading = reading_of(scene, obj.id)
        telemetry = TELEMETRY.read(obj.particle)
        if scene.universe.is_bent("A1.26") and isinstance(obj.particle.v, Vector):
            # A1.26 bent: the speed and ½ m |v|² by the universe's norm; the engine's are Euclid's
            telemetry["speed"] = norm.length(obj.particle.v)
            if "kinetic energy" in telemetry:
                telemetry["kinetic energy"] = energies.kinetic(
                    obj.mass, obj.particle.v, scene.rule("A2.2"), norm
                )
        body = {}
        if obj.mass is not None:
            weight = scene.weight(obj.id)
            body = {
                "mass": figure(obj.mass),
                "forces": {**{name: figure(f, norm) for name, f in forces_of(scene, obj.id).items()},
                           **_air_drag_arrow(scene, obj, norm)},  # fmt: skip
                "weight": None if weight is None else figure(weight, norm),
                "net_force": figure(net_force_of(scene, obj.id), norm),
                "pulls": {
                    scene.get_object(other).name: figure(pull, norm)
                    for other, pull in pulls_of(scene, obj.id).items()
                },
                "undefined_pulls": {
                    scene.get_object(other).name: reason
                    for other, reason in scene.undefined_pulls(obj.id).items()
                },
                "energy": energy(scene, obj.id),
                "pulled": scene.pulled(obj.id),  # a charge's or a pull's: energy is the system's
                "momentum": figure(
                    momenta.of(obj.mass, reading.v, scene.rule("A2.2")), norm
                ),  # A2.2; A1.26: its length by the universe's norm
                "turning_left_out": _figure_or_none(scene.turning_left_out(obj.id)),  # A5.27
            }
            if scene.planet_spin is not None and scene.axes == 3:  # A5.45: the Earth's view
                body["planet_fixed"] = {
                    key: figure(value, norm)
                    for key, value in scene.planet_fixed(obj.id).items()
                }  # x', v', centrifugal and Coriolis, beside the inertial x and v
            if obj.radius is not None:
                body["radius"] = figure(obj.radius)
            if obj.shape is not None:
                body["turning"] = turning(scene, obj.id)
            if obj.shape is not None or obj.static:  # Tier 7: its latest contacts
                body["contacts"] = contact_rows(scene, object_id=obj.id, last=3)
        if obj.static:
            body["static"] = static_record(obj)
        objects.append(
            body
            | {
                "id": obj.id,
                "name": obj.name,
                "color": obj.color,
                "x": figure(reading.x, norm),
                "v": figure(reading.v, norm),
                "a": figure(reading.a, norm),
                "calculator_x": _figure_or_none(reading.calculator_x, norm),
                "calculator_v": _figure_or_none(reading.calculator_v, norm),
                "agrees": agrees_of(scene, obj.id),
                "telemetry": {name: figure(value, norm) for name, value in telemetry.items()},
            }
            | _bent_ends(scene, reading.x)
        )
    return {
        "axes": scene.axes,
        "gravity": None if scene.gravity is None else figure(scene.gravity, norm),
        "planet": scene.planet,
        "collision_kind": scene.collision_kind,
        "gases": gas_readings.drawing(scene),  # Tier 12: each gas's box and discs, to draw
        "charged": bool(scene.charges() or scene.sources()),  # Tier 11a: offers the Charges page
        "collisions": collision_rows(scene),
        "restitution": restitution_figure(scene.restitution),
        "pair_restitutions": pair_restitution_rows(scene),
        "contacts_now": contact_rows(scene, at=scene.time),
        "constraints": constraints(scene),  # Tier 8: each joint now
        "friction": friction(scene) if scene.solver == "tier 8" else {"points": [], "pairs": []},
        "contact_count": len(scene.contacts()),
        "total_momentum": _figure_or_none(scene.total_momentum(), norm),
        "integrator": scene.integrator,
        "gravitation": scene.gravitation,
        "system": system(scene) if kept is None else kept["system"],
        "environment": environment(scene) if kept is None else kept["environment"],
        "laws": laws(scene) if kept is None else kept["laws"],
        "law_checks": scene.law_checks(),
        "third_law": scene.third_law,  # A2.19
        "frame": frame(scene),  # A2.20
        "fictitious_forces": scene.fictitious_forces,  # A2.20
        "law_warnings": law_warnings(scene) if kept is None else kept["law_warnings"],
        "world_estimate": world_estimate(scene) if kept is None else kept["world_estimate"],  # A5.6
        "universe": kept["universe"] if kept is not None
        else {row["id"]: row["value"] for row in universe(scene) if row["bent"]},
        "time": figure(scene.time),
        "step_size": figure(scene.step_size),
        "stop": stop_label(scene),
        "stopped": scene.stopped,
        "objects": objects,
        "paths": prescribed.rows(scene, figure),  # A1.25: each prescribed path, split
        "handedness": frame_sense.snapshot(scene, figure),  # A1.27: the axes and cross products
        "events": event_rows(scene),
        "general_solvers": general_solver_views(scene),
    } | ({} if kept is None else {"slow_read_at": kept.get("slow_read_at", kept["time"])})


def general_solver_views(scene):
    """Plain-data visual summaries of general-solver adapters attached to `scene`."""
    adapters = getattr(scene, "_general_solvers", None) or {}
    rows = []
    for name, adapter in adapters.items():
        kind = str(getattr(adapter, "kind", type(adapter).__name__))
        row = {"name": str(getattr(adapter, "name", name)), "kind": kind}
        nx = getattr(adapter, "nx", None)
        ny = getattr(adapter, "ny", None)
        length = getattr(adapter, "length", None)
        if isinstance(nx, int) and nx > 0:
            row["nx"] = nx
        if isinstance(ny, int) and ny > 0:
            row["ny"] = ny
        if isinstance(length, (int, float)):
            row["length"] = float(length)
        frames = getattr(adapter, "field_frames", None)
        if frames:
            t_val, raw = frames[-1]
            vals = [float(v) for v in raw]
            finite = [v for v in vals if v == v and abs(v) < 1e300]
            if finite:
                row["frame_time"] = float(t_val)
                row["vmin"] = min(finite)
                row["vmax"] = max(finite)
                if len(vals) <= 4096:
                    row["field"] = vals
                else:
                    stride = max(1, len(vals) // 2048)
                    row["field"] = vals[::stride]
        for attr in ("x", "y", "obstacle_x", "obstacle_y", "obstacle_size", "target", "source"):
            val = getattr(adapter, attr, None)
            if val is not None:
                row[attr] = float(val) if isinstance(val, (int, float)) else str(val)
        metrics = {}
        for metric_name in (
            "energy",
            "peak_pressure",
            "rms_pressure",
            "divergence",
            "max_nu_t",
            "wall_shear",
            "contact_count",
            "bvh_triangles",
            "total_impulse",
            "peak_tet_deflection",
            "max_von_mises",
            "cell_count",
        ):
            try:
                val = adapter.reading(metric_name) if hasattr(adapter, "reading") else None
            except Exception:
                val = None
            if val is None:
                continue
            if hasattr(val, "value"):
                metrics[metric_name] = float(val.value)
            elif isinstance(val, (int, float)):
                metrics[metric_name] = float(val)
        if metrics:
            row["metrics"] = metrics
        rows.append(row)
    return rows


def charge_page(scene):
    """The Charges page's reading (A11.6, A11.14, A11.18): each charged body's charge, its
    electric and magnetic forces, the magnetic part's power (it agrees with zero) and its speed
    over c, as figures; the sources of E and B by name and kind; and every law bent."""
    rows = []
    for row in charge_rows(scene):
        rows.append({
            "id": row["id"],
            "name": row["name"],
            "charge": figure(row["charge"]),
            "electric force": figure(row["electric force"]),
            "magnetic force": figure(row["magnetic force"]),
            "magnetic power": figure(row["magnetic power"]),
            "power agrees with zero": row["power agrees with zero"],
            "beta": figure(row["beta"]),
            "flag": row["flag"],
        })  # fmt: skip
    sources = [
        {"name": name, "family": family, "kind": type(source).__name__}
        for name, (family, source) in scene.sources().items()
    ]
    return {"charges": rows, "sources": sources, "what ifs": scene.what_ifs()}


@state_cached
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


SNAPSHOT_CHUNK = 64  # steps between two snapshot moments, before thinning


class RunCancelled(Exception):
    """A compared run given up between two stretches: the window that asked for it shows another scene now."""


def compare_step_sizes(scene, step_sizes, limit=COMPARISON_LIMIT, snapshots=0, cancelled=None):
    """The scene from its start, run at each step size to its stop (a stop at a time however late; a watch to
    `limit` at most): one record per step size, each holding the copy that ran. The scene itself does not move.

    snapshots: if above zero, each record also holds "snapshots", [(n, copy), ...]: full copies of the run
    after n steps, at most `snapshots` of them, n rising (every other one is dropped, and the spacing
    doubled, when they would pass that number, so the memory stays bounded). A window restores one to
    reach a moment of the run without stepping from the start. The run goes in stretches then, and
    `cancelled`, a function of no argument, is asked after each: True raises RunCancelled."""
    if scene.stop is None:
        raise ValueError("comparing step sizes needs a stop: a moment, or a watch to wait for")
    stop = scene.stop
    if isinstance(stop, Quantity) and stop.dimension == SECOND and stop.value > limit.value:
        limit = stop  # a stop at a time is reached, however late: the limit ends a wait for a watch that never comes
    runs = []
    for step_size in step_sizes:
        copy = scene.copy()
        copy.reset()
        copy.set_step_size(require(step_size, SECOND, "a step size"))
        kept = []
        if snapshots > 0:
            stopped = _run_with_snapshots(copy, limit, snapshots, kept, cancelled)
        else:
            stopped = copy.run(limit=limit)
        runs.append(
            {
                "step_size": figure(copy.step_size),
                "stopped": stopped,
                "time": figure(copy.time),
                "events": event_rows(copy),
                "scene": copy,
                **({"snapshots": kept} if snapshots > 0 else {}),
            }
        )
    return runs


def _run_with_snapshots(copy, limit, most, kept, cancelled=None):
    """copy.run(limit), in stretches of equal numbers of steps (the steps are the run's own: a run in stretches
    is the run), with a copy of the scene kept after each stretch, thinned to at most `most` (see compare_step_sizes).
    A scene with no body of its own (an action system's, a gas's) runs in the same stretches and keeps no copy: a
    copy is counted by the steps of a body's trace."""
    if copy.step_size.value <= 0.0:  # a run backward is not played from a recording (viz.recorded_play)
        return copy.run(limit=limit)
    every = SNAPSHOT_CHUNK
    first = copy.objects()[0].id if copy.objects() else None
    while True:
        before = len(copy.trace(first).time) if first is not None else copy.time.value
        stretch = copy.time + every * copy.step_size
        stopped = copy.run(limit=stretch if stretch.value < limit.value else limit)
        if copy.stopped or copy.time.value >= limit.value:
            return stopped
        now = len(copy.trace(first).time) if first is not None else copy.time.value
        if now == before:  # no step was taken: the run cannot go on in stretches
            return copy.run(limit=limit)
        if cancelled is not None and cancelled():
            raise RunCancelled(f"the run was given up at {copy.time}")
        if first is None:
            continue
        kept.append((now, copy.copy()))
        if len(kept) > most:
            del kept[1::2]
            every *= 2


MOST_PATH_SAMPLES = 240 # the most moments of a run whose prescribed paths are read, for recorded play


def prescribed_samples(scene, most=MOST_PATH_SAMPLES):
    """What a run's prescribed paths and handedness read at the moments of its recorded samples, for a window that
    plays the run back (viz.recorded_play): {"times": [s, ...], "paths": [rows, ...], "handedness": [reading, ...]}.

    The moments are every k-th sample of the first body's trace, k the least stride that leaves at most `most`
    (k = 1 when the run is short). Each entry is the scene's own reading at that moment: `paths` the rows
    prescribed.rows gives at it (without the trace, which one horizon shares), and `handedness` what
    handedness.snapshot reads there, the bodies' r × v taken from their recorded places and velocities. None
    where the scene has no prescribed path or no body to sample."""
    bodies = scene.objects()
    if not scene.prescribed_paths() or not bodies:
        return None
    trace = scene.trace(bodies[0].id)
    count = len(trace.time)
    stride = max(1, -(-count // most))
    found = {"times": [], "paths": [], "handedness": []}
    for i in range(0, count, stride):
        # the scene's own clock at sample i is n steps from its start, 0 s + n step (Scene._step_once); the
        # sample's recorded value and radius rebuild a range holding it, used where the clock differs (a step
        # size changed on the way)
        moment = 0.0 * SECOND + i * scene.step_size
        if moment.value != trace.time[i] or moment.radius != trace.time_radius[i]:
            moment = Quantity(trace.time[i], SECOND, trace.time_radius[i])
        states = {
            body.id: (
                _recorded(scene.trace(body.id), "x", METRE, i),
                _recorded(scene.trace(body.id), "v", METRE_PER_SECOND, i),
            )
            for body in bodies
        }
        found["times"].append(trace.time[i])
        found["paths"].append(prescribed.rows(scene, figure, moment, with_trace=False))
        found["handedness"].append(frame_sense.snapshot(scene, figure, moment, states))
    return found


def _symbols(axes):
    """Each recorded quantity's column stem and unit, axis by axis: on a line
    x, v and a; in two or three axes x, y, z, v_x, v_y, ..., a_z."""
    names = ("x",) if axes == 1 else AXIS_NAMES[:axes]
    position = [(name, "m") for name in names]
    if axes == 1:
        return position, [("v", "m_per_s")], [("a", "m_per_s2")]
    velocity = [(f"v_{name}", "m_per_s") for name in names]
    return position, velocity, [(f"a_{name}", "m_per_s2") for name in names]


def history_columns(axes=1):
    """The CSV's column headings for a scene of `axes` axes: each value's, then
    its radius's, the unit in every heading."""
    position, velocity, acceleration = _symbols(axes)
    columns = ["object", "name", "time_s", "time_radius_s"]
    for stem, unit in position + velocity + acceleration:
        columns += [f"{stem}_{unit}", f"{stem}_radius_{unit}"]
    for stem, unit in position + velocity:
        columns += [f"calculator_{stem}_{unit}", f"calculator_{stem}_radius_{unit}"]
    return tuple(columns)


HISTORY_COLUMNS = history_columns(1)


def history_csv(scene):
    """The whole run as CSV text: a row per body per recorded step, the unit
    in every column heading, each value beside its error range, axis by axis
    (A1.18), and the calculator's position and velocity at the same moment.

    The calculator's cells are blank where a body has no closed form at that moment (A5.9,
    A9.25); the heading row is always the first line, so any CSV reader reads the file."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(history_columns(scene.axes))
    axes = range(scene.axes)
    for obj in scene.objects():
        trace = scene.trace(obj.id)
        for i in range(len(trace.time)):
            moment, phase = scene.recorded(obj.id, i)
            row = [obj.id, obj.name, repr(trace.time[i]), repr(trace.time_radius[i])]
            for role in ("x", "v", "a"):
                for axis in axes:
                    row += [repr(trace.column(role, axis)[i]), repr(trace.radii(role, axis)[i])]
            state = _calculator_or_none(scene, obj.id, moment, phase)  # A5.9, A9.25
            if state is None:
                row += [""] * (4 * scene.axes)
            else:
                for value in state:
                    for component in value if isinstance(value, Vector) else (value,):
                        row += [repr(component.value), repr(component.radius)]
            writer.writerow(row)
    # A prescribed path (A1.25) is a row per trace sample too, named by its path: its place, velocity and
    # acceleration from its own state at the moments the trace takes (prescribed.TRACE_SAMPLES from 0 to the
    # horizon); it has no calculator of its own, so its calculator cells are blank.
    horizon = scene.path_horizon()
    for name in scene.prescribed_paths():
        for k in range(prescribed.TRACE_SAMPLES + 1):
            moment = Quantity(horizon * k / prescribed.TRACE_SAMPLES, SECOND)
            state = scene.path_state(name, moment)
            row = [name, name, repr(moment.value), repr(moment.radius)]
            for vector in (state.r, state.v, state.a):
                for component in vector:
                    row += [repr(component.value), repr(component.radius)]
            row += [""] * (4 * scene.axes)
            writer.writerow(row)
    return out.getvalue()


def displacement(scene, object_id, since=0.0, shadow=False):
    """A body's displacement since a chosen start, for the vector views: the change of its
    place from the sample at `since` seconds (the first sample at or after it) to now,
    Δr = r - r_start, by the engine's vector subtraction (A1.1), so its ranges add. It needs
    no origin: it is the same from any. {"since": the moment of the start sample, "start":
    the place then, "vector": Δr}, each a figure. None on a line, where Tier 0 has no vector.
    shadow: the start and Δr as their shadows on the plane of the first two axes, for a space of
    four axes drawn by its projection (projection)."""
    trace = scene.trace(object_id)
    if trace.axes == 1 or not trace.time:
        return None
    first = bisect_left(trace.time, since - 1e-12)
    i = min(first, len(trace.time) - 1)
    start = _recorded(trace, "x", METRE, i)
    show = _shadow if shadow else figure  # a projection draws the shadow of each (four axes)
    return {
        "since": figure(Quantity(trace.time[i], SECOND, trace.time_radius[i])),
        "start": show(start),
        "vector": show(reading_of(scene, object_id).x - start),
    }


def between(scene, shadow=False):
    """The vector between the first two bodies A and B, for the vector views: the gap B - A and
    the relative velocity of B seen from A, both as `relative` reads them (the engine's subtraction,
    or Lorentz's composition where A1.13 is bent), so their ranges are the engine's and their
    lengths the scene's norm's (A1.26). {"from": A's id, "to": B's id, "names": (A, B),
    "start": A's place, "gap": B - A, "velocity": B seen from A, "plain": v_B - v_A where the
    law bends it, else None}, each a figure. None on a line or with fewer than two bodies.
    shadow: the shadows on the plane of the first two axes (a space of four axes)."""
    bodies = [o for o in scene.objects() if not o.static]
    if scene.axes == 1 or len(bodies) < 2:
        return None
    first, second = bodies[0], bodies[1]
    seen = relative(scene, second.id, first.id)
    here, there = reading_of(scene, first.id), reading_of(scene, second.id)
    bent = scene.rule("A1.13").value != 0.0
    if shadow:
        gap, velocity, plain = _shadow(there.x - here.x), _shadow(there.v - here.v), None
    else:
        gap, velocity = seen["position"], seen["velocity"]
        plain = figure(there.v - here.v, scene.norm) if bent else None
    return {
        "from": first.id, "to": second.id, "names": (first.name, second.name),
        "start": _shadow(here.x) if shadow else figure(here.x, scene.norm),
        "gap": gap, "velocity": velocity, "plain": plain,
    }  # fmt: skip


def orbit(scene, object_id):
    """A body's orbit about its primary, for the vector views (A5.51): the primary is the body
    of the greatest G M besides it, read as the two bodies alone. {"primary": its id,
    "centre": the primary's place, "e_vector": the eccentricity vector e, "drawn": e p, a
    length along e from the primary (p = h.h / mu, the conic's semi-latus rectum, so the arrow
    lies on the conic's axis toward the near point, p / (1 + e) from the primary), "e": |e|, "h": h along z
    (a plane) or h (space), "energy": eps, "verdict": "bound", "unbound" or "undecided"},
    each a figure; None for a body with no mass, the primary itself, or a scene without
    gravitation between bodies."""
    from physics.gravitation.units import G
    from simulation.observables.orbit_readings import kepler_state  # A5.51

    if not scene.gravitation or scene.axes == 1 or scene.axes > 3:  # A1.27: no cross in four axes
        return None
    pulling = [o for o in scene.objects() if o.mass is not None]
    body = scene.get_object(object_id)
    if body not in pulling or len(pulling) < 2:
        return None
    strength = {o.id: o.gm if o.gm is not None else G * o.mass for o in pulling}  # A5.43
    primary = max((o for o in pulling if o.id != object_id), key=lambda o: strength[o.id].value)
    if strength[primary.id].value < strength[object_id].value:
        return None
    state = kepler_state(scene, primary.id, object_id)
    p = state["h"].dot(state["h"]) * (1.0 / state["mu"])
    h = state["h"] if scene.axes == 3 else state["h"][2]
    return {
        "primary": primary.id,
        "centre": figure(reading_of(scene, primary.id).x),
        "e_vector": figure(state["e_vector"]),
        "drawn": figure(state["e_vector"] * p),
        "e": figure(state["e"]),
        "h": figure(h),
        "energy": figure(state["energy"]),
        "verdict": state["verdict"],
    }


def track(scene, object_id, most=1500):
    """A body's recorded track as plain data, for the graphs beside the path: {"id",
    "name", "color", "axes", "time": [s], "places": [[m per sample] per axis], "radii":
    [[m per sample] per axis]}, every sample or, past `most` of them, an even selection that
    keeps the first and the last. The same samples the path is drawn from (A1.18)."""
    obj, trace = scene.get_object(object_id), scene.trace(object_id)
    count = len(trace.time)
    stride = max(1, -(-count // most))
    kept = list(range(0, count, stride))
    if count and kept[-1] != count - 1:
        kept.append(count - 1)
    return {
        "id": obj.id,
        "name": obj.name,
        "color": obj.color,
        "axes": trace.axes,
        "time": [trace.time[i] for i in kept],
        "places": [[trace.column("x", axis)[i] for i in kept] for axis in range(trace.axes)],
        "radii": [[trace.radii("x", axis)[i] for i in kept] for axis in range(trace.axes)],
    }


def relative(scene, of, seen_from):
    """The motion of body `of` seen from body `seen_from`, now: the engine's
    Galilean subtraction of their velocities and positions (A1.13), read out, and
    not worked out here (A1.19), with the speed and the distance between them, each
    with its range. Relative motion is Tier 1's: a line scene, Tier 0's, has
    none."""
    if scene.axes == 1:
        raise ValueError("relative motion is Tier 1's: it needs a scene of two or three axes")
    first, second = reading_of(scene, of), reading_of(scene, seen_from)
    limit = scene.rule("A1.13")  # A1.13: ours is Galileo's subtraction; a bent limit composes by Lorentz
    if limit.value == 0.0:
        velocity = vector_calculator.relative_velocity(first.v, second.v)
    else:
        velocity = lorentz.relative_velocity(first.v, second.v, limit)  # A13.4 refuses a speed at or above it
    position = vector_calculator.relative_position(first.x, second.x)
    return {
        "of": of,
        "seen_from": seen_from,
        "velocity": figure(velocity, scene.norm),
        "speed": figure(scene.norm.length(velocity)),  # A1.26: by the universe's norm
        "position": figure(position, scene.norm),
        "distance": figure(scene.metric.length(position)),  # A1.3: a distance is the metric's
    }


def assumptions_held():
    """Every assumption the engine and the simulation make, as plain data, each with its layer and the tier that first
    makes it. Found by package (simulation/epistemic/registry.py, owner item 111): a new tier adds its own registry, nothing here."""
    return [
        {
            "id": assumption.id,
            "title": assumption.title,
            "statement": assumption.statement,
            "enforced_by": list(assumption.enforced_by),
            "checked_by": list(assumption.checked_by),
            "layer": registry.layer,
            "tier": registry.tier,
        }
        for registry in registries.registries()
        for assumption in registry.assumptions
    ]


_ENFORCERS = None  # dotted name of each enforcer -> the ids of the assumptions it enforces


def _enforcers():
    global _ENFORCERS
    if _ENFORCERS is None:
        _ENFORCERS = {}
        for entry in assumptions_held():
            for name in entry["enforced_by"]:
                _ENFORCERS.setdefault(name, []).append(entry["id"])
    return _ENFORCERS


def assumptions_behind(failure):
    """A0.39: the assumptions a refusal or a failed check enforces. The code that
    raises it cites them: the ids on the line nearest above the raise, within the
    function that raised it, kept to those the registry names that function as
    enforcing where it names any. A failure raised where nothing is cited is read
    through the failures that caused it, and then through its whole traceback,
    the innermost registered enforcer first. [] when no enforcer is found.

    A failure raised by enforce carries its ids as `assumption_ids` (A0.49), read before any
    line scan: the raise sits inside enforce, whose own line cites none."""
    enforcers, seen, chain = _enforcers(), set(), []
    while failure is not None and id(failure) not in seen:
        seen.add(id(failure))
        chain.append(failure)
        failure = failure.__cause__ or failure.__context__
    for each in chain:  # the failure itself first, then each cause
        carried = getattr(each, "assumption_ids", None)
        if carried:
            return list(carried)
    for each in chain:  # the raise site of the failure, then of each cause
        found = _cited_at_raise(each, enforcers)
        if found:
            return found
    for each in chain:  # the innermost registered enforcer the failure passed through
        frames = []
        tb = each.__traceback__
        while tb is not None:
            frames.append(tb.tb_frame)
            tb = tb.tb_next
        for frame in reversed(frames):
            found = enforcers.get(_dotted(frame), [])
            if found:
                return list(found)
    return []


def _dotted(frame):
    return f"{frame.f_globals.get('__name__', '')}.{frame.f_code.co_qualname}"


def _cited_at_raise(failure, enforcers):
    """The ids cited nearest above the line that raised `failure`, in its function."""
    tb = failure.__traceback__
    if tb is None:
        return []
    while tb.tb_next is not None:
        tb = tb.tb_next
    code, known = tb.tb_frame.f_code, {i for ids in enforcers.values() for i in ids}
    own = enforcers.get(_dotted(tb.tb_frame), [])
    for number in range(tb.tb_lineno, code.co_firstlineno - 1, -1):
        cited = [
            i for i in _CITED.findall(linecache.getline(code.co_filename, number)) if i in known
        ]
        if cited:
            mine = [i for i in cited if i in own]
            return list(dict.fromkeys(mine or cited))
    return []


_CITED = re.compile(r"\bA\d+\.\d+\b")


@state_cached
def watch_rows(scene):
    """The scene's watches as plain rows: what each asks, and whether the
    scene stops at it. "watch" is the handle to give back to the scene."""
    return [
        {
            "label": watch_label(scene, w),
            "kind": w.kind,
            "object_ids": list(w.object_ids),
            "axis": w.axis,
            "target": None if w.target is None else figure(w.target),
            "watch": w,
            "is_stop": scene.stop is w,
        }
        for w in scene.watches()
    ]


def schedule_rows(scene, object_id=None):
    """The scheduled changes (all, or one body's), earliest first: of a given
    acceleration ("kind" "acceleration"), or of a named force ("kind" "force",
    "name", and "force" None where it ends). "change" is the handle to give
    back to the scene."""
    rows = []
    for change in scene.scheduled_changes(object_id):
        row = {
            "object": scene.get_object(change.object_id).name,
            "object_id": change.object_id,
            "time": figure(change.time),
            "change": change,
        }
        if isinstance(change, ScheduledForce):
            force = None if change.force is None else figure(change.force)
            row |= {"kind": "force", "name": change.name, "force": force}
        else:
            row |= {
                "kind": "acceleration",
                "acceleration": figure(change.acceleration),
                "until": None if change.until is None else figure(change.until),
                "total": figure(scene.acceleration_from_change(change)),  # A0.26: the sum
            }
        rows.append(row)
    return rows


def _calculator_or_none(scene, object_id, moment, phase=None):
    """The calculator's (x, v) at `moment`, or None for a body pulled by gravitation (A5.9) and
    where no stretch of a body held by the oscillator covers it (A9.25)."""
    try:
        return scene.calculator_state(object_id, moment, phase)
    except ValueError:
        return None


def _has_closed_form(scene, object_id):
    """Whether the body has a closed form now or had one over a stretch of the run: a body held
    by the oscillator keeps each stretch that ended, though its form may end (A9.25)."""
    if reading_of(scene, object_id).calculator_x is not None:
        return True
    return bool(scene._oscillation.past.get(object_id))  # A9.25: a stretch that ended


def closed_form_gap(scene, object_id):
    """Why the body has no closed form now: None while it has one, else (kind, detail, ended):

    - "gravitation": a force that depends on where the bodies are (A5.9);
    - "charge": stepped by Boris (A11.12);
    - "never": a held body that cannot have a form; detail is (assumption id, cause), from
      oscillator.why_no_form (A2.2, A9.1, A9.12, A9.24, A9.25);
    - "ended": a held body whose form cannot continue; detail is the same pair, `ended` the
      time the last stretch ended in seconds;
    - "anchor": a held body that reached a spring's anchor, where the line's law turns (A9.25);
    - "between": a held body that can have a form, whose next stretch begins at the next step
      (a force changed, a meeting, a hand edit; A9.25); `ended` is the last stretch's end, if any;
    - "unstepped": a held body that can have a form, before its first step (A9.25).
    `ended` is None where no stretch ended."""
    if reading_of(scene, object_id).calculator_x is not None:
        return None
    component = scene._oscillation
    if not component.holds(object_id):
        if scene._charges.holds(object_id):  # A11.12
            return "charge", None, None
        return "gravitation", None, None  # A5.9
    stretches = component.past.get(object_id)
    ended = stretches[-1][1].value if stretches else None
    cause = oscillator.why_no_form(scene, component, scene._objects[object_id])
    if cause is not None:
        return ("ended" if stretches else "never"), cause, ended
    if component.calculators:  # others have a form; this body's was ended by an anchor
        return "anchor", None, ended
    if component.reached is None and not stretches:
        return "unstepped", None, None
    return "between", None, ended


def calculator_samples(scene, object_id, count=200):
    """The calculator's (t, x, v) for a body at `count` evenly spaced moments
    from its first recorded moment to now, as plain numbers for a graph: each
    on the phase in force then. In two or three axes x and v are lists, one
    number per axis. None for a body with no closed form (A5.9)."""
    if not _has_closed_form(scene, object_id):
        return []
    first, _ = scene.recorded(object_id, 0)
    span = scene.time - first
    samples = []
    for k in range(count):
        moment = first + span * (k / (count - 1)) if count > 1 else first
        state = _calculator_or_none(scene, object_id, moment)
        if state is not None:  # a moment no stretch of a held body's closed form covers is left out
            samples.append((moment.value, _values(state[0]), _values(state[1])))
    return samples


CURVE_POINTS_PER_CALL = 6  # the most new moments a repeated call of calculator_curve_grid computes


def calculator_curve_grid(scene, object_id, count, cache):
    """The calculator's (t, x, v) for a body on a fixed grid of moments, for drawing only: no
    reading or figure is taken from these curves (performance.md, hot spot 4). The nth moment is
    the first recorded moment plus n spacings, the spacing the scene's step doubled as often as
    `count` moments need to cover the run so far. `cache` is a dict the caller keeps for the scene
    until the scene changes: it holds each moment's sample, which a past moment never changes, so
    a frame computes only the moments that are new. [] for a body with no closed form (A5.9).

    Where the grid doubles its spacing, the moments of the old grid at even n are moments of the new
    one at n / 2: the spacing is the step times a power of two, so its multiples are the same floats
    and the same ranges, bit for bit, so each is reused directly from the old grid.
    A repeated call that finds the scene's time moved on (a run playing) computes at most
    CURVE_POINTS_PER_CALL new moments, the newest first, so that the curve reaches the present at
    once and its gaps fill in over the next frames; the first call on an empty cache, and a call
    with the time where the last call left it, computes them all."""
    if not _has_closed_form(scene, object_id):
        return []
    first, _ = scene.recorded(object_id, 0)
    step = figure(scene.step_size)["value"]
    covered = scene.time.value - first.value
    level = 0
    if covered > 0 and count > 1:
        level = max(0, math.ceil(math.log2(covered / ((count - 1) * step))))
    repeated = bool(cache.get("points")) and covered > cache.get("covered", covered)  # a run moving on
    cache["covered"] = covered
    if cache.get("start") != (first.value, step):  # another run or another step: no moment is kept
        cache.clear()
        repeated = False
        cache["covered"] = covered
    cache["start"] = (first.value, step)
    if cache.get("level") != level:
        kept = cache.get("points", {}) if cache.get("level") == level - 1 else {}
        cache["level"], cache["points"] = level, {n // 2: kept[n] for n in kept if n % 2 == 0}
    points = cache["points"]
    spacing = scene.step_size * float(2**level)
    missing = [n for n in range(int(covered / (step * 2**level)), -1, -1) if n not in points]
    if repeated:
        missing = missing[:CURVE_POINTS_PER_CALL]
    for n in missing:
        moment = first + spacing * float(n)
        if moment.value > scene.time.value:  # rounding at the run's end: retried next frame
            continue
        state = _calculator_or_none(scene, object_id, moment)
        points[n] = None if state is None else (moment.value, _values(state[0]), _values(state[1]))
    return [points[n] for n in sorted(points) if points[n] is not None]


def error_history(scene, object_id):
    """How far the simulation is from the calculator at every recorded step,
    axis by axis: {"time", "x_error", "v_error"}, each error a list of figures
    (one per axis), the simulated value less the calculator's on the phase in
    force then. Its value is the error forward Euler has made so far; its
    radius, the range the step declared for it, plus the calculator's rounding.
    Read after the steps and nothing uses it: the error is shown and the position keeps its value (A0.29).
    """
    trace = scene.trace(object_id)
    rows = []
    if not _has_closed_form(scene, object_id):  # A5.9, A9.25
        raise ValueError("this body has no closed form to compare with (A5.9, A9.25)")
    for i, time in enumerate(trace.time):
        moment, phase = scene.recorded(object_id, i)
        state = _calculator_or_none(scene, object_id, moment, phase)
        if state is None:  # no stretch of a held body's closed form covers this moment
            continue
        x_calc, v_calc = state
        errors = {}
        for role, dimension, calculated in (
            ("x", METRE, x_calc),
            ("v", METRE_PER_SECOND, v_calc),
        ):
            error = _recorded(trace, role, dimension, i) - calculated
            parts = error.components if isinstance(error, Vector) else (error,)
            errors[f"{role}_error"] = [figure(part) for part in parts]
        rows.append({"time": time} | errors)
    return rows


# --- energy and work (Tier 3) ---------------------------------------------------------


def _air_drag_arrow(scene, obj, norm):
    """{"Air drag": figure} for a body under quadratic drag, -kappa |v| v now (A9.27); {}."""
    if obj.id not in scene.air_drags() or obj.shape is not None:
        return {}
    return {"Air drag": figure(scene.air_drag_reading(obj.id)["force"], norm)}


def air_drag_rows(scene):
    """A row for each body under quadratic drag: its name, C_d, the air's density, kappa,
    the Reynolds number now, whether it lies in the regime, the terminal speed in the pull
    acting now, and the spans flagged outside the regime (A9.27, A9.28)."""
    rows, flags = [], scene.air_drag_flags()
    for object_id, drag in scene.air_drags().items():
        read = scene.air_drag_reading(object_id)
        rows.append({
            "name": scene.get_object(object_id).name,
            "drag_coefficient": figure(drag.drag_coefficient),
            "density": figure(drag.density),
            "kappa": figure(read["kappa"]),
            "reynolds": read["reynolds"].value,
            "inside": read["inside"],
            "terminal_speed": None if read["terminal speed"] is None
            else figure(read["terminal speed"]),
            "flagged": [(span["start"].value, span["end"].value, span["reason"])
                        for span in flags.get(object_id, [])],
        })  # fmt: skip
    return rows


def energy(scene, object_id):
    """A body's energies now, worked out from its state after the step, and
    nothing in the scene uses it (A3.9): {"kinetic", "potential", "mechanical"} as
    figures, potential None where the scene has no field; None for a body
    without a mass. Potential energy is zero at the scene's origin (A3.8)."""
    obj = scene.get_object(object_id)
    if obj.mass is None:
        return None
    reading = reading_of(scene, object_id)
    kinetic = energies.kinetic(obj.mass, reading.v, scene.rule("A2.2"), scene.norm)  # A2.2, A1.26
    potential = scene.field_potential(object_id, reading.x)  # A3.8, A5.27
    mechanical = kinetic if potential is None else kinetic + potential
    if scene.pulled(object_id):  # A5.10: the pairs' energy is the system's, read by system()
        potential, mechanical = None, None
    return {
        "kinetic": figure(kinetic),
        "potential": None if potential is None else figure(potential),
        "mechanical": None if mechanical is None else figure(mechanical),
    }


def _recorded(trace, role, dimension, i):
    """The i-th recorded x, v or a, each axis with its recorded range, read back
    from the columns the trace keeps per axis (A1.18): one quantity on a line,
    else a vector."""
    parts = [
        Quantity(trace.column(role, axis)[i], dimension, trace.radii(role, axis)[i])
        for axis in range(trace.axes)
    ]
    return parts[0] if trace.axes == 1 else Vector(*parts)


def power(scene, object_id):
    """The rate each force on a body does work now, F . v, by the engine's
    Tier 3 function, read after a step, and nothing uses it (A3.9): {name: figure} for each named
    force, with "weight" in a field and "net" for their sum; None for a body
    without a mass."""
    obj = scene.get_object(object_id)
    if obj.mass is None:
        return None
    v = reading_of(scene, object_id).v
    rates = {
        name: figure(energies.power(force, v)) for name, force in forces_of(scene, object_id).items()
    }
    weight = scene.weight(object_id)
    if weight is not None:
        rates["weight"] = figure(energies.power(weight, v))
    rates["net"] = figure(energies.power(net_force_of(scene, object_id), v))
    return rates


def energy_history(scene, object_id):
    """A body's energies at every recorded step, for a graph (A3.9): one row per
    sample, {"time", "kinetic", "potential", "mechanical"}, read from the
    scene's own record after the run."""
    obj = scene.get_object(object_id)
    if obj.mass is None:
        raise ValueError(f"{obj.name} has no mass, and so no energy")
    if scene.pulled(object_id):
        raise ValueError("under gravitation energy belongs to the system: read system_history")
    trace, rows = scene.trace(object_id), []
    for i, time in enumerate(trace.time):
        x = _recorded(trace, "x", METRE, i)
        v = _recorded(trace, "v", METRE_PER_SECOND, i)
        kinetic = energies.kinetic(obj.mass, v, scene.rule("A2.2"), scene.norm)  # A2.2, A1.26
        potential = scene.field_potential(object_id, x)  # A3.8, A5.27
        mechanical = kinetic if potential is None else kinetic + potential
        rows.append(
            {
                "time": time,
                "kinetic": figure(kinetic),
                "potential": None if potential is None else figure(potential),
                "mechanical": figure(mechanical),
            }
        )
    return rows


def work_done(scene, object_id):
    """The work each force has done on a body, and its kinetic energy's change,
    since the start or since its velocity was last set by hand (A3.11): the
    work-energy theorem, checked. Each named force and the weight do F . d over
    every stretch in which they are constant, d the body's simulated
    displacement over the steps that stretch drove; a jump by hand, at one
    moment, is no displacement (A3.10)."""
    obj = scene.get_object(object_id)
    if obj.mass is None:
        raise ValueError(f"{obj.name} has no mass: no force does work on it")
    if scene.pulled(object_id):
        raise ValueError("gravitation's work is not counted stretch by stretch: read system_energy")
    signs = scene.rule("A2.2")  # A2.2, as the universe has it
    trace, phases = scene.trace(object_id), obj.phases
    first = max(
        (k for k, phase in enumerate(phases) if phase.cause in RESTARTS), default=0
    )  # A4.11: a collision's velocity, like one set by hand, starts the account over
    samples = [i for i, k in enumerate(trace.phase) if k >= first]
    by_force, by_weight = {}, None
    start = samples[0]
    while start <= samples[-1]:
        k, end = trace.phase[start], start
        while end + 1 <= samples[-1] and trace.phase[end + 1] == k:
            end += 1
        # the stretch drove the steps from its first sample to the next stretch's
        # first, unless that one is a jump by hand at the same moment
        stop = end + 1 if end + 1 <= samples[-1] and trace.time[end + 1] > trace.time[end] else end
        displacement = _recorded(trace, "x", METRE, stop) - _recorded(trace, "x", METRE, start)
        phase = phases[k]
        for name, force in phase.forces.items():
            done = energies.work(force, displacement)
            by_force[name] = done if name not in by_force else by_force[name] + done
        if phase.planet is not None:  # A5.27: a planet's pull does m (phi(start) - phi(end))
            first, last = (_recorded(trace, "x", METRE, i) for i in (start, stop))
            metric = scene.metric
            done = (phase.planet.potential_at(first, metric=metric)
                    - phase.planet.potential_at(last, metric=metric)) * obj.mass  # fmt: skip
            pulled = dynamics.weight(
                obj.mass, phase.planet.field_at(phase.pulled_at, metric=metric), signs
            )  # A2.2, as the universe has it
            rest = phase.weight - pulled  # a uniform field beside it, constant over the stretch
            done = done + energies.work(rest, displacement)
            by_weight = done if by_weight is None else by_weight + done
        elif phase.weight is not None:
            done = energies.work(phase.weight, displacement)
            by_weight = done if by_weight is None else by_weight + done
        start = end + 1
    norm = scene.norm  # A1.26: K by the universe's norm, so a bent norm parts K from the work
    first, last = (_recorded(trace, "v", METRE_PER_SECOND, i) for i in (samples[0], samples[-1]))
    before, after = (energies.kinetic(obj.mass, w, signs, norm) for w in (first, last))
    change = after - before
    total = None
    for done in list(by_force.values()) + ([] if by_weight is None else [by_weight]):
        total = done if total is None else total + done
    if total is None:
        total = 0.0 * change.dimension
    return {
        "since": figure(Quantity(trace.time[samples[0]], SECOND, trace.time_radius[samples[0]])),
        "by_force": {name: figure(done) for name, done in by_force.items()},
        "by_weight": None if by_weight is None else figure(by_weight),
        "total": figure(total),
        "kinetic_change": figure(change),
        "agrees": quantities_agree(total, change),
    }


# --- momentum and collisions (Tier 4) ---------------------------------------------------


def _figure_or_none(value, norm=None):
    return None if value is None else figure(value, norm)  # A1.26: the length by `norm`


def collision_rows(scene):
    """Every collision so far, as plain data (A4.10): when, which bodies, how,
    their velocities, total momentum and total kinetic energy before and after,
    and whether momentum, and kinetic energy, were kept."""
    rows = []
    for found in scene.collisions():
        rows.append(
            {
                "time": figure(found.time),
                "ids": list(found.object_ids),
                "bodies": [scene.get_object(i).name for i in found.object_ids],
                "kind": found.kind,
                "velocities_before": [figure(v) for v in found.velocities_before],
                "velocities_after": [figure(v) for v in found.velocities_after],
                "momentum_before": figure(found.momentum_before),
                "momentum_after": figure(found.momentum_after),
                "kinetic_before": figure(found.kinetic_before),
                "kinetic_after": figure(found.kinetic_after),
                "momentum_kept": found.momentum_kept,
                "energy_kept": found.energy_kept,
            }
        )
    return rows


# --- the system's energy (Tier 5) -----------------------------------------------------


def system_energy(scene, nominal=False):
    """The mechanical energy of every body with a mass together: their kinetic
    energy, their potential energy in the scene's field (zero at the origin),
    and, under gravitation, every pair's -G m1 m2 / r (A5.10). Read after a step; nothing uses it.
    With nominal=True, of the nominal values alone: the energy of the run the
    integrator makes, which shows its drift even where the ranges have grown
    too wide to decide the energy."""
    bodies = [o for o in scene.objects() if o.mass is not None]
    if not bodies:
        return None
    world = scene.world()
    energy_now = world.nominal_mechanical_energy() if nominal else world.mechanical_energy()
    return figure(energy_now)


def _system_energies(scene, masses, positions, velocities, at=None):
    """Kinetic, potential (None where no field acts) and mechanical energy of the
    bodies with a mass together: their kinetic energy and the potential energy of
    every acting field of the environment, each counting its members, by the
    scene's metric (A5.10, A5.15); `at`, the moment whose laws apply (A5.2), now if None."""
    kinetic = None
    for mass, v in zip(masses, velocities):
        k = energies.kinetic(mass, v, scene.rule("A2.2"), scene.norm)  # A2.2, A1.26, as bent
        kinetic = k if kinetic is None else kinetic + k
    if not (scene.acting_fields() or scene.springs() or scene.contact_springs() or scene.charges()):
        return kinetic, None, kinetic  # A9.18, A11.3: springs and charges hold energy too
    potential = scene.potential_energy(masses, positions, at)
    return kinetic, potential, kinetic + potential


def _relativistic_system(scene):
    """readings.system for a relativistic scene: the 4-momentum's parts, now and at the start."""
    now, start = scene._system_totals(), relativistic.start_totals(scene)
    if not now:
        return None
    breaks = scene.law_breaks()
    kinetic = None
    for row in relativistic.body_rows(scene):
        if row.get("kinetic_energy") is not None:
            k = row["kinetic_energy"]
            kinetic = k if kinetic is None else kinetic + k
    found = {
        "since": figure(0.0 * SECOND),
        "since_reason": None,
        "bodies": len([o for o in scene.objects() if o.mass is not None]),
        "momentum": figure(now["momentum"]),
        "momentum_start": figure(start["momentum"]),
        "momentum_kept": vectors_agree(now["momentum"], start["momentum"])
        and "momentum" not in breaks,
        "kinetic": None if kinetic is None else figure(kinetic),
        "potential": None,
        "mechanical": figure(now["energy"]),
        "mechanical_start": figure(start["energy"]),
        "mechanical_nominal": figure(Quantity(now["energy"].value, now["energy"].dimension)),
        "mechanical_nominal_start": figure(
            Quantity(start["energy"].value, start["energy"].dimension)
        ),
        "energy_kept": quantities_agree(now["energy"], start["energy"]) and "energy" not in breaks,
        "breaks": {law: figure(moment) for law, moment in breaks.items()},
    }
    if "angular momentum" in now:
        found["angular_momentum"] = figure(now["angular momentum"])
    return found


@state_cached
def system(scene):
    """The bodies with a mass as one system now, beside the system at the start of
    the present stretch (A5.10, A5.16): its first record, or the moment the
    environment last changed or a body was set by hand, "since" (a figure) and
    "since_reason" (None from the start). {"bodies", "momentum", "momentum_start", "momentum_kept",
    "kinetic", "potential", "mechanical", "mechanical_start", "energy_kept",
    "mechanical_nominal", "mechanical_nominal_start"}, each a figure (potential
    None where nothing gives any). "mechanical" is None where the ranges are too
    wide to decide it (explicit Euler's estimate grown past the bodies'
    distance), and "energy_kept" then None; "mechanical_nominal" is always there:
    the energy of the run the integrator makes, which shows its drift. A "kept"
    is whether the quantity now agrees with its start within their ranges; a
    force, a field or an edit by hand changes either legitimately. None for a
    scene with no body with a mass. Read, and used by nothing.
    In a relativistic scene "mechanical" is the total energy Σ γ m c^2, light's and rest
    energy included, and "kinetic" Σ (γ - 1) m c^2 (A13.9)."""
    if scene.relativistic:
        return _relativistic_system(scene)
    bodies = [o for o in scene.objects() if o.mass is not None]
    if not bodies:
        return None
    masses = [o.mass for o in bodies]
    traces = [scene.trace(o.id) for o in bodies]
    now_x = [reading_of(scene, o.id).x for o in bodies]
    now_v = [reading_of(scene, o.id).v for o in bodies]
    start_x = [_recorded(t, "x", METRE, 0) for t in traces]
    start_v = [_recorded(t, "v", METRE_PER_SECOND, 0) for t in traces]
    start_omega = {o.id: o.start_spin[1] for o in bodies if o.start_spin}
    since = scene.laws_since()
    if since is not None:  # A5.16: from the moment the present stretch began
        start_x = [since["x"].get(o.id, x) for o, x in zip(bodies, start_x)]
        start_v = [since["v"].get(o.id, v) for o, v in zip(bodies, start_v)]
        start_omega |= since["omega"]
    momentum_now = scene.total_momentum()
    start_masses = [scene.start_mass(o.id) for o in bodies]  # A4.15: a rocket's, full
    momentum_start = momenta.total_momentum(
        list(zip(start_masses, start_v)), scene.rule("A2.2")
    )  # A2.2, as the universe has it
    found = {
        "since": figure(since["time"] if since else 0.0 * SECOND),
        "since_reason": since["reason"] if since else None,
        "bodies": len(bodies),
        "momentum": figure(momentum_now),
        "momentum_start": figure(momentum_start),
        "momentum_kept": vectors_agree(momentum_now, momentum_start),
    }
    if scene.axes == 2:  # A5.13: the system's angular momentum about the origin, in a plane
        spin_now = _angular_momentum(scene, bodies, now_x, now_v, lambda o: o.particle.omega)
        spin_start = _angular_momentum(
            scene, bodies, start_x, start_v, lambda o: start_omega.get(o.id)
        )
        found["angular_momentum"] = figure(spin_now)
        found["angular_momentum_start"] = figure(spin_start)
        found["angular_momentum_kept"] = quantities_agree(spin_now, spin_start)
    decided = {}
    spinning = {"": None, "_start": None}  # A6.12: a rigid body's 1/2 I omega^2 is kinetic too
    for obj in bodies:
        if obj.shape is not None:
            inertia = obj.particle.inertia
            for when, omega in (("", obj.particle.omega), ("_start", start_omega[obj.id])):
                k = inertia * omega * omega * 0.5
                spinning[when] = k if spinning[when] is None else spinning[when] + k
    began = since["time"] if since else 0.0 * SECOND  # A5.2: the start's G, where it changes
    for when, xs, vs in (("", now_x, now_v), ("_start", start_x, start_v)):
        at = began if when else None
        try:
            kinetic, potential, mechanical = _system_energies(scene, masses, xs, vs, at)
            if spinning[when] is not None:
                kinetic, mechanical = kinetic + spinning[when], mechanical + spinning[when]
            decided[when] = mechanical
            if not when:
                found["kinetic"], found["mechanical"] = figure(kinetic), figure(mechanical)
                found["potential"] = None if potential is None else figure(potential)
            else:
                found["mechanical_start"] = figure(mechanical)
        except IndeterminateError:  # A0.11: a distance that may be zero within its range
            if not when:
                found |= {"kinetic": None, "potential": None, "mechanical": None}
            else:
                found["mechanical_start"] = None
        _, _, nominal = _system_energies(
            scene, masses, [x.nominal() for x in xs], [v.nominal() for v in vs], at
        )
        if spinning[when] is not None:
            nominal = nominal + Quantity(spinning[when].value, spinning[when].dimension)
        found[f"mechanical_nominal{when}"] = figure(nominal)
    both = "" in decided and "_start" in decided
    found["energy_kept"] = quantities_agree(decided[""], decided["_start"]) if both else None
    breaks = scene.law_breaks()  # A5.16: a law not kept at some step of the stretch is not kept
    for key, law in (
        ("momentum", "momentum"),
        ("energy", "energy"),
        ("angular_momentum", "angular momentum"),
    ):
        if law in breaks and found.get(f"{key}_kept") is not None:
            found[f"{key}_kept"] = False
    found["breaks"] = {law: figure(moment) for law, moment in breaks.items()}
    if scene.springs() or scene.dashpots() or scene.drags() or scene.drives():
        found |= _ledger(scene, since, decided)
    return found


def _ledger(scene, since, decided):
    """A9.18: the energy account of springs, dashpots, drag and drives. The heat the dashpots,
    drag and meetings have made and the work the drives have done, since the run began; and,
    while the present stretch is the run's whole length, whether the mechanical energy now,
    with that heat added and that work taken away, agrees with the energy at the start."""
    heat, work = scene.spring_heat(), scene.drive_work()
    found = {"heat": figure(heat), "drive_work": figure(work), "ledger_kept": None}
    pushed = any(scene.forces(o.id) for o in scene.objects() if scene.held(o.id))
    if pushed:  # A9.18: a named force's work stands outside the springs' account
        return found
    if since is None and "" in decided and "_start" in decided:  # A9.18: one stretch, one sum
        found["ledger_kept"] = quantities_agree(decided[""] + heat - work, decided["_start"])
    return found


def springs(scene):
    """A9.21: each spring now, by name: its ends, stiffness, rest length, length, stretch,
    tension and stored energy (A9.1, A9.2), each a figure, and where its parameters come
    from, "chosen" or the dataset row."""
    rows = []
    for name, record in scene.springs().items():
        here = scene.get_object(record.first).particle.x
        there = record.anchor
        if record.second is not None:
            there = scene.get_object(record.second).particle.x
        spring, length = record.element, (there - here).magnitude()
        rows.append(
            {
                "name": name,
                "first": record.first,
                "second": record.second,
                "stiffness": figure(spring.stiffness),
                "rest_length": figure(spring.rest_length),
                "length": figure(length),
                "stretch": figure(length - spring.rest_length),
                "tension": figure(spring.tension(length)),
                "energy": figure(spring.energy(length)),
                "provenance": record.provenance,
            }
        )
    return rows


def spring_drawing(scene):
    """A9.17, A9.8: what the views draw of the springs and strings, as plain numbers: each
    spring and contact spring from end to end, [x, y, z] with z 0 in a plane, and its
    tension's sign ("pulls", "pushes" or "slack"); each string's nodes in the scene's plane,
    the displacement u drawn across the string's line, its x and y turned a right angle."""
    drawn = {"springs": [], "strings": []}
    for kind, table in (("spring", scene.springs()), ("contact", scene.contact_springs())):
        for name, record in table.items():
            here = scene.get_object(record.first).particle.x
            there = record.anchor
            if record.second is not None:
                there = scene.get_object(record.second).particle.x
            ends = [[c.value for c in v] + [0.0] * (3 - len(v)) for v in (here, there)]
            length = (there - here).magnitude()
            if kind == "contact":
                sign = "pushes" if record.element.push(length).value > 0.0 else "slack"
            else:
                tension = record.element.tension(length).value
                sign = "pulls" if tension > 0.0 else "pushes" if tension < 0.0 else "slack"
            drawn["springs"].append({"name": name, "kind": kind, "ends": ends, "sign": sign})
    for name, held in scene._oscillation.strings.items():
        string, origin, along = held["string"], held["origin"], held["along"]
        o = [c.value for c in origin] + [0.0] * (3 - len(origin))
        a = [c.value for c in along] + [0.0] * (3 - len(along))
        across = [-a[1], a[0], 0.0]
        step = string.spacing.value
        points = [
            [o[k] + a[k] * step * j + across[k] * u for k in range(3)]
            for j, u in enumerate(string.u)
        ]
        drawn["strings"].append({"name": name, "points": points})
    return drawn


def strings(scene):
    """A9.8, A9.11: each string now, by name: its steps, Courant number, rounding radius,
    energy (A9.19), largest slope and whether it lies in the linear domain, the gap from
    d'Alembert's solution where the step is exact, and its first fifteen sine modes."""
    rows = []
    for name, held in scene._oscillation.strings.items():
        string = held["string"]
        exact = string.calculator()
        gap = None if exact is None else max(abs(a - b) for a, b in zip(string.u, exact))
        rows.append(
            {
                "name": name,
                "steps": string.steps,
                "courant": string.courant,
                "radius": string.radius,
                "energy": string.energy(held["density"]),
                "largest_slope": string.largest_slope(),
                "small_slopes": string.small_slopes(),  # A9.11
                "gap_from_dalembert": gap,
                "modes": string.modes(15),
            }
        )
    return rows


def system_history(scene, nominal=True, most=2000):
    """The system's energies at its recorded steps, for a graph (A5.10): rows of
    {"time", "kinetic", "potential", "mechanical"}, at most `most` of them,
    evenly spread with the first and last kept. With nominal=True, of the
    recorded nominal values: the run the integrator makes, its drift plain;
    with nominal=False, with their ranges, a row None where they cannot decide
    the energy. Read from the scene's own record after the steps."""
    bodies = [o for o in scene.objects() if o.mass is not None]
    if not bodies:
        raise ValueError("a system's energy needs a body with a mass")
    traces = [scene.trace(o.id) for o in bodies]
    count = min(len(t.time) for t in traces)
    if count == 0:
        return []
    if count <= most:
        picked = range(count)
    else:  # evenly spread, the first and the last kept
        picked = sorted({round(k * (count - 1) / (most - 1)) for k in range(most)})
    masses = [o.mass for o in bodies]
    rows = []
    for i in picked:
        xs = [_recorded(t, "x", METRE, i) for t in traces]
        vs = [_recorded(t, "v", METRE_PER_SECOND, i) for t in traces]
        if nominal:
            xs, vs = [x.nominal() for x in xs], [v.nominal() for v in vs]
        try:
            kinetic, potential, mechanical = _system_energies(scene, masses, xs, vs)
        except IndeterminateError:
            continue
        rows.append(
            {
                "time": traces[0].time[i],
                "kinetic": figure(kinetic),
                "potential": None if potential is None else figure(potential),
                "mechanical": figure(mechanical),
            }
        )
    return rows


# --- rigid bodies (Tier 6) ----------------------------------------------------------------


def shape_text(shape):
    """A shape in words: "a disc of radius 0.5 m", "a box 3 m by 4 m", "a dumbbell 100 m long"."""
    if isinstance(shape, Ball):
        return f"a ball of radius {shape.radius.value:g} m"
    if isinstance(shape, Ring):
        return f"a ring of radius {shape.radius.value:g} m"
    if isinstance(shape, Disc):
        return f"a disc of radius {shape.radius.value:g} m"
    if isinstance(shape, Box):
        if shape.height.value == 0.0:
            return f"a rod {shape.width.value:g} m long"
        return f"a box {shape.width.value:g} m by {shape.height.value:g} m"
    if isinstance(shape, Dumbbell):
        return f"a dumbbell {shape.length.value:g} m long"
    if isinstance(shape, LumpedRod):
        return f"a rod of {shape.count} lumps, {shape.length.value:g} m long"
    return repr(shape)


def turning(scene, object_id):
    """A rigid body's turning now as plain data (A6.12): its shape, and as figures
    its orientation, angular velocity and acceleration, moment of inertia, named
    torques, angular momentum and rotational energy, beside the calculator's
    orientation and angular velocity, and whether the two agree; its shape's
    measures for drawing it."""
    found = scene.turning_of(object_id)
    shape = found["shape"]
    agree = quantities_agree(found["orientation"], found["calculator_orientation"]) and (
        quantities_agree(found["omega"], found["calculator_omega"])
    )
    measures = {"kind": type(shape).__name__.lower()}
    for name in ("radius", "width", "height", "length"):
        if hasattr(shape, name):
            measures[name] = getattr(shape, name).value
    return {
        "shape": shape_text(shape),
        "measures": measures,
        "orientation": figure(found["orientation"]),
        "omega": figure(found["omega"]),
        "alpha": figure(found["alpha"]),
        "inertia": figure(found["inertia"]),
        "torques": {name: figure(tau) for name, tau in found["torques"].items()},
        "angular_momentum": figure(found["angular_momentum"]),
        "rotational_energy": figure(found["rotational_energy"]),
        "calculator_orientation": figure(found["calculator_orientation"]),
        "calculator_omega": figure(found["calculator_omega"]),
        "agrees": agree,
    }


def _angular_momentum(scene, bodies, positions, velocities, spin_of):
    """The bodies' angular momentum about the origin in a plane: each one's
    orbit, x cross m v by the scene's cross product (A1.27), and a rigid body's spin,
    I omega, besides (A6.7)."""
    total = None
    for obj, x, v in zip(bodies, positions, velocities):
        part = scene.cross(x, v * obj.mass)  # A1.27: L flips in a left-handed world
        if obj.shape is not None:
            omega = spin_of(obj)
            if omega is not None:
                part = part + obj.particle.inertia * omega
        total = part if total is None else total + part
    return total


LAW_NAMES = ("energy", "momentum", "angular momentum")


@state_cached
def laws(scene):
    """The conservation laws, promised and observed (A5.13, A5.16): for energy,
    momentum and angular momentum, whether the scene's environment promises it
    and why, whether the run has kept it (the system's value at every step of
    the present stretch agreeing with its value when the stretch began, within
    their ranges; None where it cannot be decided or read), the first moment it
    was not ("broken_at", a figure, or None), and the verdict: "kept",
    "changes, as the environment allows", or, where a
    promised law is broken, "BROKEN": a flag that the simulation and the
    environment disagree, the integrator's error or a mistake. "bent": the ids of
    the assumptions the scene's universe bends that withdraw the law (A0.43).
    "untrusted": None, or from when the ranges the verdict is read from rest on an
    estimate whose check rose, and which (A5.6, A5.32)."""
    systems = scene.lagrangian_component().law_rows()  # A10.18: the systems' own laws
    system_now = system(scene)
    if system_now is None:
        return systems
    promised, bent = scene.laws(), scene.law_bends()
    untrusted = _untrusted_ranges(scene)
    observed = {
        "energy": system_now["energy_kept"],
        "momentum": system_now["momentum_kept"],
        "angular momentum": system_now.get("angular_momentum_kept"),
    }
    rows = []
    for law in LAW_NAMES:
        expected, reason = promised[law]
        kept = observed[law]
        if kept is None:
            verdict = "undecided"
        elif kept:
            verdict = "kept"
        elif expected:
            verdict = "BROKEN"
        else:
            verdict = "changes, as the environment allows"
        broken_at = system_now["breaks"].get(law)
        rows.append(
            {
                "law": law,
                "expected": expected,
                "reason": reason,
                "kept": kept,
                "broken_at": broken_at,
                "verdict": verdict,
                "bent": bent.get(law, []),
                "untrusted": untrusted,
            }
        )
    return rows + systems


def _untrusted_ranges(scene):
    """A5.6, A5.32: None while the World's ranges, which every law's verdict is read from,
    rest on a trusted estimate (or a proven one); else {"at": the moment its check rose, a
    figure or None, "ids": the assumptions whose check rose, "step": the World's step}."""
    found = world_estimate(scene)
    if found is None or found["trusted"]:
        return None
    ids = ["A5.6", "A5.32"] if found["left_by"] == "turn" else ["A5.6"]  # A5.32: the turn rose
    return {"at": found["left_at"], "ids": ids, "step": found["left_step"]}


@state_cached
def universe(scene):
    """A0.43: every assumption a scene may bend, as plain rows: "id", "title", "tier", our
    rule ("ours"), the "parameter" that bends it with its "kind", "choices" and "allowed"
    range, what a bend means ("meaning"), "when" it is chosen, its "value" here and ours
    ("ours_value") in words, whether it is "bent", and this universe's "rule"."""
    return universes.rows(scene.universe)


@state_cached
def law_warnings(scene):
    """A5.22: for each conservation law the scene watches, what goes against it:
    a setting under which the environment does not promise it ("kind" "setting",
    with the environment's reason), and the first step of the present stretch at
    which the run did not keep it ("kind" "run", with "moment", a figure, and
    whether the environment promised it). Each row: {"law", "kind", "reason",
    "moment", "promised"}; [] when nothing goes against a watched law."""
    checks = scene.law_checks()
    if not checks or not scene.objects():
        return []
    promised, breaks, rows = scene.laws(), scene.law_breaks(), []
    for law in checks:
        expected, reason = promised[law]
        if not expected:
            rows.append(
                {"law": law, "kind": "setting", "reason": reason, "moment": None,
                 "promised": False}
            )  # fmt: skip
        if law in breaks:
            if expected:
                why = "the environment promises it, so the run and the environment disagree"
            else:
                why = f"as the environment allows: {reason}"
            rows.append(
                {"law": law, "kind": "run", "reason": why, "moment": figure(breaks[law]),
                 "promised": expected}
            )  # fmt: skip
    return rows


@state_cached
def world_estimate(scene):
    """A5.6, A5.32: whether the World's estimated truncation still holds its premise, or None
    where the World estimates none. {"share", "worst", "limit", "turn", "worst_turn",
    "turn_limit", "turn_passed", "steps_past_turn", "unproven", "left_by", "steps_since", "left_step",
    "left_at" (a figure or None), "trusted", "text"}: the third column's remainder over the
    margin meant to cover it, and the step's turn, now and at their largest, against their
    limits, with the latest step's own flag and the count of steps past the turn's limit;
    from the step either
    first passed its limit the ranges are no longer trustworthy, and stay so until the
    estimate starts again. The remainder's reading is itself an estimate."""
    found = scene.estimate_trust()
    if found is None:
        return None
    left = found["left_at"]
    trusted = found["left_step"] is None
    if trusted:
        text = (
            f"the estimate holds its premise: the remainder is {found['share']:.3g} of the "
            f"margin (largest {found['worst']:.3g}, limit {found['limit']:g}), the step's turn "
            f"{found['turn']:.3g} (largest {found['worst_turn']:.3g}, limit "
            f"{found['turn_limit']:g})"
        )
    elif found["left_by"] == "turn":  # A5.32: the step reached past the expansion's radius
        when = f"t = {left.value:.6g} s, " if left is not None else ""
        text = (
            f"the ranges are no longer trustworthy from {when}step {found['left_step']} of the "
            f"estimate on: the step's turn h kappa reached {found['turn_limit']:g} (largest "
            f"{found['worst_turn']:.3g}, now {found['turn']:.3g}; {found['steps_past_turn']} "
            "steps flagged), or its orbit left those the turn's bound is proven on; the step "
            "reaches past half the time within which the error's expansion in powers of the "
            "step converges, or no bound says it does not"
        )
        if found["unproven"]:  # A5.32: the orbit lies outside the proof
            text += f" (now {found['unproven']})"
    else:
        when = f"t = {left.value:.6g} s, " if left is not None else ""
        text = (
            f"the ranges are no longer trustworthy from {when}step {found['left_step']} of the "
            f"estimate on: its remainder passed {found['limit']:g} of the margin (largest "
            f"{found['worst']:.3g}, now {found['share']:.3g}); the run has left the region "
            "where the error's expansion in powers of the step holds"
        )
    return found | {"left_at": _figure_or_none(left), "trusted": trusted, "text": text}


@state_cached
def environment(scene):
    """The scene's environment as plain data (A5.15): its metric, and each field
    with its kind, formulation, whether it is on, its members by name, and its
    scheduled turnings on or off ("schedule": time, on, and whether done; the
    handles are the scene's field_schedule())."""
    found = []
    for name in scene.fields():
        info = scene.field(name)
        entry = {
            "name": name,
            "kind": info["kind"],
            "formulation": info["formulation"],
            "on": info["on"],
            "members": [scene.get_object(i).name for i in info["members"]],
            "member_ids": list(info["members"]),
            "schedule": [
                {"time": figure(c.time), "on": c.on, "done": scene.applied(c)}
                for c in scene.field_schedule(name)
            ],
        }
        if "g" in info:
            entry["g"] = figure(info["g"])
        if "planet" in info:
            entry["planet"] = info["planet"]
        found.append(entry)
    return {"metric": scene.metric.name, "fields": found}


# --- the potential and the field over the plane (Tier 5, A5.12) -----------------------------


def _grid(low, high, count):
    """`count` evenly spaced values from low to high, both ends included."""
    if count < 2:
        return [0.5 * (low + high)]
    return [low + (high - low) * k / (count - 1) for k in range(count)]


def _read_at(read, place, reasons):
    """`read(place)`, or None where the law gives no value there (A5.17): on top of a
    body, where a distance may be zero, or on a kink of the taxicab metric, where the
    potential has no slope. The reason is kept in `reasons`."""
    try:
        return read(place)
    except ArithmeticError as reason:
        reasons.append(str(reason))
        return None


def field_samples(scene, bounds, count, across=0.0, potential=True, field=True, plane=(0, 1)):
    """The environment's potential phi and field g at the nodes of a grid over a stretch
    of a plane, as plain data for a view to draw (A5.12). Each node's values are the
    scene's potential_at and field_at: the potential energy per kilogram, and the
    acceleration, that a test body of one kilogram there would have from every acting
    field.

    `plane` names the two axes the grid spans, (0, 1), the x-y plane, unless chosen; in a
    scene of three axes the third axis is held at `across` metres: (0, 1) with across 0
    is the plane z = 0, (0, 2) the plane y = across, (1, 2) the plane x = across. `bounds`
    is [(low, high), (low, high)] along the two, in metres; `count` is the number of
    nodes along each, (nx, ny), or one number for both. `potential` and `field` choose
    what is read: the one left out is None at every node.

    Returns {"xs", "ys": the nodes' coordinates along the plane's first and second axes;
    "plane", "across"; "phi", "phi_radius": rows of values, one row per second
    coordinate from low to high, each with a value per first coordinate, None where the
    scene gives no potential; "g", "g_radius": rows of the field's components, one per
    axis of the scene, and the largest of their radii, None where it gives no field;
    "g_size": rows of |g|, the engine's length of g; "phi_unit", "g_unit"; "phi_range",
    "g_range": the least and the greatest phi and |g| at the nodes, None where there are
    none; "undefined": each reason a node has no value, once: a place on top of a body,
    or on a kink of the taxicab metric, where the law has no slope (A5.17); "acting":
    the names of the fields that are on}. None on a line, where no field acts (A2.17)."""
    if scene.axes == 1:
        return None
    first, second = plane
    held = ({0, 1, 2} - {first, second}).pop() if scene.axes == 3 else None
    if scene.axes == 2 and tuple(plane) != (0, 1):
        raise ValueError(f"a scene of two axes is the plane (0, 1) itself, not {plane!r}")
    nx, ny = (count, count) if isinstance(count, int) else count
    xs, ys = _grid(*bounds[0], nx), _grid(*bounds[1], ny)
    rows = {key: [] for key in ("phi", "phi_radius", "g", "g_radius", "g_size")}
    reasons, phi_seen, g_seen, units = [], [], [], {}
    for y in ys:
        row = {key: [] for key in rows}
        for x in xs:
            coordinates = [0.0] * scene.axes
            coordinates[first], coordinates[second] = x, y
            if held is not None:
                coordinates[held] = across
            place = Vector(*(Quantity(c) for c in coordinates)) * METRE
            phi = _read_at(scene.potential_at, place, reasons) if potential else None
            g = _read_at(scene.field_at, place, reasons) if field else None
            size = None if g is None else _read_at(lambda _: g.magnitude(), place, reasons)
            if phi is not None:
                units["phi"] = str(phi.dimension)
                phi_seen.append(phi.value)
            if size is None:
                g = None
            else:
                units["g"] = str(g.dimension)
                g_seen.append(size.value)
            parts = None if g is None else g.components
            row["phi"].append(None if phi is None else phi.value)
            row["phi_radius"].append(None if phi is None else phi.radius)
            row["g"].append(None if g is None else [p.value for p in parts])
            row["g_radius"].append(None if g is None else max(p.radius for p in parts))
            row["g_size"].append(None if g is None else size.value)
        for key, found in row.items():
            rows[key].append(found)
    return {
        "xs": xs,
        "ys": ys,
        "plane": [first, second],
        "across": across if scene.axes == 3 else None,
        **rows,
        "phi_unit": units.get("phi"),
        "g_unit": units.get("g"),
        "phi_range": [min(phi_seen), max(phi_seen)] if phi_seen else None,
        "g_range": [min(g_seen), max(g_seen)] if g_seen else None,
        "undefined": list(dict.fromkeys(reasons)),
        "acting": [name for name in scene.fields() if scene.field(name)["on"]],
    }


def field_key(scene):
    """What the potential and the field over the scene's space depend on now, as one
    plain value: the number of axes, the metric, and each field that is on, with its
    formulation and its g if it is uniform, or else its members' masses and places. Two
    moments with one key have one potential and one field everywhere, so a view
    drawing them reads them once (A5.12)."""
    parts = [scene.axes, scene.metric.name]
    for name in scene.fields():
        info = scene.field(name)
        if not info["on"]:
            continue
        if "g" in info:
            parts.append((name, info["formulation"], tuple(_values(info["g"]))))
            continue
        members = tuple(
            (scene.get_object(i).mass.value, tuple(_values(scene.get_object(i).particle.x)))
            for i in info["members"]
        )
        parts.append((name, info["formulation"], members))
    return tuple(parts)


# --- contacts (Tier 7) -----------------------------------------------------------------


def static_record(obj):
    """A static body's shape and angle, as plain data for drawing it (A7.12)."""
    shape = obj.particle.shape
    measures = {"kind": type(shape).__name__.lower()}
    for name in ("radius", "width", "height"):
        if hasattr(shape, name):
            measures[name] = getattr(shape, name).value
    return {
        "shape": shape_text(shape),
        "measures": measures,
        "orientation": figure(obj.particle.orientation),
    }


def contact_rows(scene, object_id=None, last=None, at=None):
    """The contacts so far, island by island, as plain data (A7.17): all, or those that
    touched `object_id`, or those at the moment `at`; the `last` of them, latest last.

    Each row: time; ids and bodies; the moving and the static; each pair with its e; each
    point's place, normal (from body a toward body b), depth and impulse, with the push
    j n on each moving body; whether proven, and why not; the velocities and the island's
    totals before and after; and which laws the contact had to keep, and kept.
    """
    found = []
    for contact in reversed(scene.contacts()):
        if at is not None and contact.time.value != at.value:
            if contact.time.value < at.value:
                break
            continue
        if object_id is not None and object_id not in contact.object_ids:
            continue
        found.append(contact)
        if last is not None and len(found) >= last:
            break
    return [_contact_row(scene, contact) for contact in reversed(found)]


def contact_row(scene, contact):
    """One contact of scene.contacts() as contact_rows reads it."""
    return _contact_row(scene, contact)


def _contact_row(scene, contact):
    names = {obj.id: obj.name for obj in scene.objects()}

    def name(object_id):  # a body removed since keeps its id
        return names.get(object_id, object_id)

    def turning_pair(pair):
        v, omega = pair
        return {"v": figure(v), "omega": figure(omega)}

    points = []
    for point in contact.points:
        a, b = point.ids
        push = [
            {
                "id": object_id,
                "body": name(object_id),
                "vector": figure(sign * point.impulse * point.normal),
            }
            for object_id, sign in ((b, 1.0), (a, -1.0))
            if object_id not in contact.static_ids
        ]
        points.append(
            {
                "ids": [a, b],
                "bodies": [name(a), name(b)],
                "position": figure(point.position),
                "normal": figure(point.normal),
                "depth": figure(point.depth),
                "impulse": figure(point.impulse),
                "push": push,
            }
        )
    laws = ("momentum", "angular momentum", "energy")
    return {
        "time": figure(contact.time),
        "ids": list(contact.object_ids),
        "bodies": [name(i) for i in contact.object_ids],
        "moving": [name(i) for i in contact.moving_ids],
        "static": [name(i) for i in contact.static_ids],
        "pairs": [
            {"ids": [a, b], "bodies": [name(a), name(b)], "e": figure(e)}
            for a, b, e in contact.pairs
        ],
        "points": points,
        "proven": contact.proven,
        "reasons": list(contact.reasons),
        "velocities_before": {
            name(i): turning_pair(p) for i, p in contact.velocities_before.items()
        },
        "velocities_after": {name(i): turning_pair(p) for i, p in contact.velocities_after.items()},
        "before": {law: figure(contact.before[law]) for law in laws},
        "after": {law: figure(contact.after[law]) for law in laws},
        "expected": dict(contact.expected),
        "kept": dict(contact.kept),
    }


def _last_islands(scene):
    """The islands Tier 8's solver solved at the latest step it ran (A8.8)."""
    log = scene.constraint_log()
    if not log:
        return []
    latest = log[-1].time.value
    found = []
    for island in reversed(log):
        if island.time.value != latest:
            break
        found.append(island)
    return list(reversed(found))


def constraints(scene):
    """Each joint now, as plain data (A8.4, A8.5, A8.10, A8.15): its name and kind, its bodies,
    its anchors in the scene, its length and violation, and at the latest step its force on
    the first body, its power and the bound A8.5 sets on that power, |P| |r| / dt; and the
    frame its island's error is carried in, Lohner's turned frame or a box per axis (A8.21)."""
    names = {obj.id: obj.name for obj in scene.objects()}
    framed = {name for _, keys in scene.constraint_state().frames for name in keys}
    rows = {}
    for island in _last_islands(scene):
        for row in island.rows:
            if row["name"] is not None:
                rows.setdefault(row["name"], []).append(row)
    found = []
    for name, joint in scene.joints().items():
        first = scene.get_object(joint.first_id).particle
        p_a = first.point(joint.local_first)
        if joint.second_id is None:
            p_b = joint.local_second
        else:
            p_b = scene.get_object(joint.second_id).particle.point(joint.local_second)
        gap = (p_b - p_a).magnitude()
        if joint.kind == "pulley":  # A8.26: the string's length, the two legs from the tangents
            across = joint.radius * Vector(1.0 * DIMENSIONLESS, 0.0 * DIMENSIONLESS)  # R x
            gap = (p_a - (joint.axle - across)).magnitude() + (
                p_b - (joint.axle + across)
            ).magnitude()
        mine = rows.get(name, [])
        power = None
        bound = None
        for row in mine:
            part = row["power"]
            power = part if power is None else power + part
            size = abs(row["impulse"].value) * abs(row["residual"].value) / scene.step_size.value
            bound = size if bound is None else bound + size
        force = scene.constraint_forces(joint.first_id).get(f"joint {name}")
        found.append({
            "name": name, "kind": joint.kind,
            "bodies": [names[joint.first_id], "a fixed point" if joint.second_id is None
                       else names[joint.second_id]],
            "anchors": [figure(p_a), figure(p_b)],
            "length": None if joint.length is None else figure(joint.length),
            "violation": None if joint.length is None else figure(gap - joint.length),
            "gap": figure(gap),
            "force": None if force is None else figure(force[0]),
            "power": None if power is None else figure(power),
            "power_bound": bound,
            "solved": bool(mine),
            "frame": "Lohner's turned frame" if str(name) in framed else "a box per axis",
        })  # fmt: skip
    return found


def _repose_of(pair):
    """A pair's rest law as its three numbers, or None: a constant static coefficient (A8.24)."""
    law = pair.friction.repose
    if law is None:
        return None
    if hasattr(law, "mu_inf"):  # the saturating form: mu_0, mu_inf, tau
        return {"form": "saturating", "mu0": law.mu0, "mu_inf": law.mu_inf, "tau": law.tau}
    return {"form": "dieterich", "mu0": law.mu0, "b": law.b, "c": law.c}


def friction(scene):
    """Each contact point with friction at the latest step, as plain data (A8.1, A8.2, A8.12):
    where it is, its normal and tangent, its normal force and friction force, the ceiling
    mu_s N, the friction cone's half-angle atan mu_s, and its state, "sticks", "slides" or
    "undecided"; and each pair's totals, the split between its points one solution of many
    (A8.12)."""
    names = {obj.id: obj.name for obj in scene.objects()}
    state = scene.constraint_state()
    dt = scene.step_size
    points, pairs = [], {}
    for island in _last_islands(scene):
        for row in island.rows:
            if row["kind"] != "friction" or row["partner"] is None:
                continue
            a, b = row["ids"]
            pair = state.surfaces.pair(a, b)
            static = None if pair is None else pair.static.value
            if static is not None and pair.friction.repose is not None and row["state"] == "sticks":
                static = row["mu"]  # A8.24: mu_s at the pair's rest time, as the step clamped it
            normal = row["partner"] / dt
            ceiling = None if static is None else static * normal
            half = None if static is None else math.degrees(math.atan(static.value))
            reading = row["state"] if row["state"] in ("sticks", "slides") else "undecided"
            points.append({
                "bodies": [names.get(a, a), names.get(b, b)],
                "position": figure(row["position"]),
                "tangent": figure(row["direction"]),
                "normal_force": figure(normal),
                "friction_force": figure(row["force"]),
                "ceiling": None if ceiling is None else figure(ceiling),
                "cone_degrees": half,
                "state": reading,
            })  # fmt: skip
            key = (names.get(a, a), names.get(b, b))
            total = pairs.setdefault(key, {"normal": None, "friction": None, "points": 0})
            total["normal"] = normal if total["normal"] is None else total["normal"] + normal
            f = row["force"]
            total["friction"] = f if total["friction"] is None else total["friction"] + f
            total["points"] += 1
    totals = [
        {
            "bodies": list(key),
            "normal_force": figure(t["normal"]),
            "friction_force": figure(t["friction"]),
            "points": t["points"],
            "split": "one solution of many (A8.12)" if t["points"] > 1 else "determined",
        }
        for key, t in pairs.items()
    ]
    return {"points": points, "pairs": totals}


def restitution_figure(e):
    """A restitution as plain data (A7.14, A7.23): a number as `figure` gives it; a law of the
    impact speed with value None and its constants, so the sandbox can name it (A7.23)."""
    if not isinstance(e, SpeedLaw):
        return figure(e)
    return {
        "value": None,
        "radius": None,
        "unit": "1",
        "law": {
            "text": e.describe(),
            "C": figure(e.coefficient),
            "p": figure(e.exponent),
            "critical_speed": e.critical_speed,
            "lowest": figure(e.lowest),
            "highest": figure(e.highest),
        },
    }


def pair_restitution_rows(scene):
    """Each pair with its own restitution (A7.14): {"ids", "bodies", "e"}."""
    return [
        {
            "ids": [a, b],
            "bodies": [scene.get_object(a).name, scene.get_object(b).name],
            "e": restitution_figure(e),
        }
        for a, b, e in scene.pair_restitutions()
    ]


def constraint_settings(scene):
    """Tier 8's settings as plain data, for the sandbox's controls (A8.6, A8.7, A8.15, A8.16,
    A8.20, A8.22): the solver, its memory, passes and error frame, the position correction with
    its fraction and slop, each body's surface, each pair of surfaces' coefficients (with where
    each came from), each joint."""
    kind, fraction, slop = scene.position_correction

    def names(object_id):
        return None if object_id is None else scene.get_object(object_id).name

    table = [
        {
            "surfaces": [first, second],
            "static": figure(pair.static.value),
            "kinetic": figure(pair.kinetic.value),
            "static_origin": pair.static.origin,
            "kinetic_origin": pair.kinetic.origin,
            "repose": _repose_of(pair),  # A8.24: the rest law's three numbers, or None
        }
        for first, second, pair in scene.friction_table()
    ]
    resting = [  # A8.24: each touching pair's seconds at rest, its sliding stayed at zero
        {"bodies": sorted(scene.get_object(i).name for i in key), "rest": float(seconds)}
        for key, seconds in sorted(scene.constraint_state().rest.items(), key=lambda kv: sorted(kv[0]))
    ]
    surfaces = {
        obj.id: scene.surface(obj.id)
        for obj in scene.objects()
        if obj.shape is not None or obj.static
    }
    known = {s for s in surfaces.values() if s} | {s for row in table for s in row["surfaces"]}
    return {
        "solver": scene.solver,
        "error_frame": scene.error_frame(),
        "warm_starting": scene.warm_starting,
        "iterations": scene.iterations,
        "correction": kind,
        "fraction": figure(fraction),
        "slop": figure(slop),
        "bodies": [{"id": i, "name": names(i), "surface": s} for i, s in surfaces.items()],
        "surface_names": sorted(known),
        "friction": table,
        "resting": resting,
        "joints": [
            {
                "name": name,
                "kind": joint.kind,
                "first": names(joint.first_id),
                "second": names(joint.second_id),
                "length": None if joint.length is None else figure(joint.length),
            }
            for name, joint in scene.joints().items()
        ],
    }


# --- measured data beside the theories (A0.40) --------------------------------------------


def evidence(scene, preset):
    """The measurements a preset sets beside its theories, as plain rows (A0.40).

    Each row: the theory, the measurement's label and source, the prediction and the
    measured value as figures, sigma, the model error m with its basis and source and the
    combined sigma sqrt(sigma^2 + m^2) where the preset's entry gives a fourth item, a
    ModelError (None otherwise), the separation in sigmas, the least separation the
    prediction's range allows, and the verdict, "agrees", "in tension" or "disagrees",
    which is statistical. "basis" says where sigma comes from: "stated", "probable",
    "scatter about <model>" (it cannot test that model), "unknown" (sigma None, the
    verdict "undecided"), or "upper limit" (the measured figure a bound, the separation
    |prediction| over it, the verdict "allowed" or "excluded"; "confidence" is the text its source
    states for it, "" where it states none, and None for any other basis). [] for a preset with no
    evidence.
    """
    if getattr(preset, "evidence", None) is None:
        return []
    rows = []
    for entry in preset.evidence(scene):
        theory, prediction, measurement = entry[:3]
        model_error = entry[3] if len(entry) > 3 else None  # A0.40: a truncated theory's own error
        found = data.compare(theory, prediction, measurement, model_error)
        source = measurement.source
        rows.append(
            {
                "theory": theory,
                "label": measurement.label,
                "source": source.citation,
                "where": source.where,
                "prediction": figure(prediction),
                "measured": figure(measurement.value),
                "sigma": None if measurement.sigma is None else figure(measurement.sigma),
                "model error": None if model_error is None else figure(model_error.size),
                "model basis": None if model_error is None else model_error.basis,
                "model source": None if model_error is None else model_error.source,
                "combined sigma": None if found.combined is None else figure(found.combined),
                "basis": measurement.basis,
                "confidence": getattr(measurement, "confidence", None),  # upper limits only
                "separation": found.separation,
                "least": found.least,
                "verdict": found.verdict,
                "statistical": True,
            }
        )
    return rows


def model_errors(scene):
    """The model errors the scene carries, one plain row each (A0.40, docs/guides/data.md):
    {"label", "size" (a figure), "basis", "source"}; [] for a scene that carries none.

    A truncated theory's error is declared by Scene.carry_model_error; an explainer reads its
    model errors here, and a comparison combines each with the measured sigma."""
    return [
        {"label": label, "size": figure(found.size), "basis": found.basis, "source": found.source}
        for label, found in scene.model_errors().items()
    ]


def rigidity(scene):
    """A9.20, A9.14: each body with a shape, by id: its material ("rigid by assumption" where
    it has none), and with a material its bar speed, longest chord, crossing time tau, tau
    over the step, and the band of its last contact's blow, Delta v tau (None before one)."""
    last = {}
    for contact in scene.contacts():
        last.update(contact.crossings)
    rows = {}
    for obj in scene.objects():
        if obj.shape is None or obj.static:
            continue
        material = scene.material(obj.id)
        if material is None:
            rows[obj.id] = {"material": None, "flag": limits.RIGID}
            continue
        tau = limits.crossing(obj, material)
        blow = last.get(obj.id)
        rows[obj.id] = {
            "material": material,
            "flag": None,
            "bar_speed": figure(limits.bar_speed(material)),
            "length": figure(limits.longest(obj.shape)),
            "crossing": figure(tau),
            "per_step": figure(tau / scene.step_size),
            "band": None if not isinstance(blow, dict) else figure(blow["band"]),
        }
    return rows


# --- systems in generalized coordinates (Tier 10) -----------------------------------------


def lagrangian_systems(scene):
    """The Systems panel: each system's coordinates, velocities and momenta with Richardson's
    estimate (A10.10), H against its start, and the last symplectic check (A10.7)."""
    return scene.lagrangian_component().rows()


def symmetries(scene):
    """The Noether table: each symmetry of each system's L, promised, evidence or broken
    (A10.6), its quantity at the start and now, and whether a promise was broken (A10.18)."""
    return scene.lagrangian_component().symmetries()


def twins(scene):
    """The twins' graph: each twin's separation from its original, now and step by step
    (A10.20)."""
    return scene.lagrangian_component().twin_rows()


def clouds(scene):
    """Each phase cloud's area with its estimate, beside its start (A10.19)."""
    return scene.lagrangian_component().cloud_rows()


def trajectory(scene, name):
    """One system's run, step by step: its coordinates, momenta and H, for the 3D phase view
    (A10.17)."""
    return scene.lagrangian_component().trajectory(name)


def section(scene, name):
    """The section view: a Poincare section's points, each (q, p) with the window its crossing
    lies within and the run's energy then (A10.14)."""
    return scene.lagrangian_component().section_rows(name)


def phase(scene, name, coordinate=0):
    """The phase view of one system: its path in (q, p), H on a grid for the contours, and
    its clouds."""
    return scene.lagrangian_component().phase(name, coordinate)


def relativity(scene):
    """Special relativity's readings (Tier 13b): each body's β, γ, proper velocity, momentum,
    energy, clock and its lag; the system's 4-momentum and rest mass; the frame (A13.20)."""
    return {
        "relativistic": scene.relativistic,
        "speed_of_light": scene.speed_of_light,
        "frame": scene.inertial_frame(),
        "bodies": relativistic.body_rows(scene) if scene.relativistic else [],
        "system": relativistic.system_row(scene) if scene.relativistic else None,
        "light_clocks": relativistic.light_clock_rows(scene) if scene.relativistic else [],
    }


def newtonian_domain(scene):
    """Each body's Newtonian model error and the moment it passed the tolerance (A13.13)."""
    return relativistic.newtonian_domain(scene)


def spacetime(scene, frame=None):
    """Each world line, light's included, in the chosen frame, for the spacetime diagram;
    nominal values (A13.23)."""
    return relativistic.world_lines(scene, frame)


def simultaneous_reading(scene, observer_id, other_id, t):
    """What a body at rest reads on its clock at the event the observer's momentary rest frame
    calls simultaneous with the observer's own at the moment t (A13.21)."""
    return relativistic.simultaneous_reading(scene, observer_id, other_id, t)


def signals(scene, sender_id, receiver_id, every):
    """Flashes sent each `every` of the sender's own clock, and when each reached the receiver,
    by the scene's clock and by the receiver's (A13.1, A13.20)."""
    return relativistic.signals(scene, sender_id, receiver_id, every)


def moving_frame(scene, beta):
    """The frame the spacetime diagram is read in: its velocity along x at `beta` (decimal
    text), its γ and its rapidity (A13.21)."""
    return relativistic.frame_reading(scene, beta)


def propagation(scene):
    """Every interaction the scene computes at once, with its crossing ratio, the share of
    light's crossing time in the bodies' own time scale, flagged past the model tolerance with
    the assumption it rests on, and its own measure of what acting at once leaves out (A11.52)."""
    return propagation_rows.rows(scene)


def moving_fields(scene):
    """Tier 11c's fields as the sandbox shows them: each grid's reading (its Courant number,
    step, energy, rounding radius, Gauss residual, the phase error of its source's wave),
    each probe's latest E and c B with their radius, the driven charges and the what ifs in
    force (A11.51); None for a scene without grids or driven charges."""
    space = scene.moving_fields
    if not space.grids and not space.charges:
        return None
    probes = []
    for probe in space.probes.values():
        last = probe.E[-1] + probe.cB[-1] if probe.E else (0.0,)
        probes.append(
            {
                "name": probe.name,
                "grid": probe.grid,
                "at_m": probe.at,
                "time_s": probe.times[-1] if probe.times else None,
                "E_V_per_m": probe.E[-1] if probe.E else None,
                "cB_V_per_m": probe.cB[-1] if probe.cB else None,
                "radius_V_per_m": space.grids[probe.grid].radius(max(map(abs, last))),
            }
        )
    return {
        "formulation": space.formulation,
        "what_ifs": space.what_ifs(),
        "grids": [space.grid_reading(name) for name in space.grids],
        "probes": probes,
        "charges": sorted(space.charges),
    }


def layer_reflection(scene):
    """Each absorbing grid's measured reflection (A11.41): the share of a pulse's energy its
    layer returns to the interior, its range from rounding, the pulse's width in cells, and
    whether it lies within the target of 1%; None for a scene without an absorbing grid. The
    first reading of a layer runs two grids for seconds to minutes, then is kept."""
    space = scene.moving_fields
    rows = []
    for name in space.grids:
        found = space.layer_reading(name)
        if found is not None:
            rows.append(dict(found, grid=name))
    return rows or None


def grid_names(scene):
    """The names of the scene's grids of two axes, the ones grid_layers draws."""
    return [n for n, g in scene.moving_fields.grids.items() if g.axes == 2]


def grid_layers(scene, name=None, arrows=16):
    """The first grid of two axes (or `name`), drawn as layers: E and c B in V/m, each with
    the component across the plane as a map and the components in it as arrows, and the shares
    of the field held as E and as B (plain sums of squares, an estimate of the exchange
    outside the discrete energy of A11.39). None where the scene has no such grid. Only read."""
    space = scene.moving_fields
    names = [n for n, g in space.grids.items() if g.axes == 2 and (name is None or n == name)]
    return space.layers(names[0], arrows) if names else None


def retarded_distances(scene):
    """[{source, at, t_r_s, R_m}] at the scene's time: for each ordered pair of driven charges,
    when the news now reaching `at` left `source`, and the distance from the source's place
    then, the R the retarded field falls with (A11.43); each a quantity with its proven range.
    None in the instantaneous formulation or with fewer than two driven charges."""
    space = scene.moving_fields
    if len(space.charges) < 2:
        return None
    rows = space.retarded_distances(scene.time.value)
    if rows is None:
        return None
    return [{"source": s, "at": a, "t_r_s": tr, "R_m": R} for s, a, tr, R in rows]


def momentum_account(scene):
    """The driven charges' forces at the scene's time, their sum, the drivers' share, and the
    rate of the field's interaction momentum that pays for the sum (A11.45, A11.53); None with
    fewer than two driven charges. The rate's quadrature takes seconds: read it at moments."""
    space = scene.moving_fields
    if len(space.charges) < 2:
        return None
    return space.momentum_account(scene.time.value)


def phase_patch(scene):
    """The patch of starting states the scene shows, carried by its map step by step, each
    stage's area read (A5.44; simulation.mixins.phase_patch.reading); None with none."""
    return patches.reading(scene)
