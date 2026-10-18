"""Chapter 12's figures and numbers, "Constraint and friction": a constraint as a plane in the
space of velocities, the stack with and without the memory of its pushes, the coefficients of
friction against Leonardo's quarter, the wedge of friction on a slope, Coulomb's oak sleds
against the law of one time scale, the cue ball that slides and then rolls, and the pendulum
on a joint.

Each figure function returns one SVG element as text, for {{svg:ch12.NAME}}; the other
functions give the numbers the text reads by {{eval:...}}. The runs are the presets' own
(simulation/presets/tier8.py, tier8_history.py), read through simulation.run_cache, so a run is
made once per change of the code it depends on; the closed forms are the engine's arithmetic
on quantities.
"""

import functools
import math

from book_figures.ch0_marks import (
    Frame,
    arrow,
    dots,
    key,
    line,
    number,
    segment,
    svg,
    text,
    ticks,
    title,
)
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS

# --- the ground's pull ---------------------------------------------------------------------


def ground_g():
    """The planet's pull at its surface, G M / R², the field every scene of the chapter stands
    in (A5.27), in m/s²."""
    return EARTH_GM * (1.0 / (EARTH_RADIUS * EARTH_RADIUS))


def along_slope(degrees_):
    """g sin θ: the pull along a slope tilted θ, in m/s²."""
    return ground_g() * math.sin(math.radians(degrees_))


def across_slope(degrees_):
    """g cos θ: the press into a slope tilted θ per unit mass, in m/s²."""
    return ground_g() * math.cos(math.radians(degrees_))


# --- a condition and its row -----------------------------------------------------------------


def box_corner_k():
    """K = 1/m + (r × n)²/I for the stack's bottom box at a corner on the floor: 1 kg, 0.4 m by
    0.2 m, the corner 0.2 m to the side of the centre, n straight up; in 1/kg."""
    mass = decimal("1", KILOGRAM)
    width, height = decimal("0.4", METRE), decimal("0.2", METRE)
    inertia = mass * (width * width + height * height) * (1.0 / 12.0)
    arm = decimal("0.2", METRE)  # r × n for n = (0, 1) is the corner's sideways offset
    return 1.0 / mass + arm * arm * (1.0 / inertia), inertia


ROD_MASSES = ("1", "2")  # kg, the two bodies joined by a rod along their line
ROD_SPEEDS = ("2", "-0.5")  # m/s, their velocities before the rod acts


def rod_pair():
    """Two bodies on a line joined by a rod that keeps their distance: the condition
    v₂ − v₁ = 0, the row J = (−1, 1), K = 1/m₁ + 1/m₂, the impulse λ = (0 − J w)/K and the
    velocities after, each body changed by λ Jᵢ/mᵢ. Returns a dict of quantities."""
    m1, m2 = (decimal(m, KILOGRAM) for m in ROD_MASSES)
    v1, v2 = (decimal(v, METRE_PER_SECOND) for v in ROD_SPEEDS)
    rate = v2 - v1
    k = 1.0 / m1 + 1.0 / m2
    impulse = (0.0 * METRE_PER_SECOND - rate) * (1.0 / k)
    after1, after2 = v1 - impulse * (1.0 / m1), v2 + impulse * (1.0 / m2)
    common = (m1 * v1 + m2 * v2) * (1.0 / (m1 + m2))
    return {"m1": m1, "m2": m2, "v1": v1, "v2": v2, "rate": rate, "k": k, "impulse": impulse,
            "after1": after1, "after2": after2, "common": common}  # fmt: skip


def velocity_plane():
    """The two bodies' velocities as one point w = (v₁, v₂); the rod's condition, the line
    v₂ = v₁; the impulse's change of w along M⁻¹ Jᵀ, which lands on the line at the common
    velocity; and the plain perpendicular Jᵀ beside it."""
    found = rod_pair()
    v1, v2 = found["v1"].value, found["v2"].value
    a1, a2 = found["after1"].value, found["after2"].value
    frame = Frame(70, 34, 300, 300, (-1.5, 2.5), (-1.5, 2.5))
    body = [title(70, 16, "two velocities as one point, and the rod's condition")]
    body.append(frame.axes(ticks(-1, 2, 1, " m/s"), ticks(-1, 2, 1, " m/s"),
                           "v₁, the 1 kg body", "v₂, the 2 kg body"))  # fmt: skip
    body.append(line(frame, [(-1.5, -1.5), (2.5, 2.5)], "truth", 2.2))
    body.append(text(frame.x(1.55), frame.y(2.25), "v₂ = v₁: the motions", "end", "truth", 11))
    body.append(text(frame.x(1.55), frame.y(2.25) + 14, "the rod allows", "end", "truth", 11))
    x0, y0 = frame.x(v1), frame.y(v2)
    body.append(arrow(x0, y0, frame.x(a1) - x0, frame.y(a2) - y0, "range", 2.2))
    # the plain perpendicular, (−1, 1), from the same start, to the line
    mid = (v1 + v2) / 2.0
    body.append(segment(x0, y0, frame.x(mid), frame.y(mid), "ink-3", 1.4, "4 3"))
    body.append(dots(frame, [(v1, v2)], "ink", 4.0))
    body.append(dots(frame, [(a1, a2)], "range", 4.5))
    body.append(text(x0 + 8, y0 + 4, f"before, ({number(v1, 3)}, {number(v2, 3)})", "start", "ink", 11))
    body.append(text(frame.x(a1) - 8, frame.y(a2) - 10,
                     f"after, both at {number(a1, 4)}", "end", "range", 11))  # fmt: skip
    body.append(key(80, 380, [("range", "the rod's impulse: Δw = λ M⁻¹ Jᵀ, momentum kept"),
                              ("ink-3", "the plain perpendicular Jᵀ = (−1, 1)", "dash")]))  # fmt: skip
    return svg(440, 410, "Two velocities as one point and the rod's condition", "".join(body))


# --- the stack, with and without a memory ----------------------------------------------------


@functools.lru_cache(maxsize=None)
def _stack(key_):
    """(times, heights of the top box's centre, radii) from the preset's run."""
    from simulation import presets, run_cache

    scene = run_cache.run_preset(presets.find_preset(key_))
    top = next(o for o in scene.objects() if o.name == "Box 3")
    trace = scene.trace(top.id)
    return tuple(trace.time), tuple(trace.column("x", 1)), tuple(trace.radii("x", 1))


def stack_drop(key_, at):
    """How far the top box's centre stands below its start, 0.5 m, at the time `at`, in m."""
    times, heights, _ = _stack(key_)
    k = min(range(len(times)), key=lambda i: abs(times[i] - at))
    return 0.5 - heights[k]


def stack_radius(key_, at):
    """The range's radius of the top box's height at the time `at`, in m."""
    times, _, radii = _stack(key_)
    k = min(range(len(times)), key=lambda i: abs(times[i] - at))
    return radii[k]


def stack_memory():
    """The top box's sinking below its start against time, solved afresh each step and solved
    from the last step's pushes, in micrometres."""
    frame = Frame(70, 34, 430, 220, (0, 1.0), (0, 520))
    body = [title(70, 16, "how far the top box of three has sunk")]
    body.append(frame.axes(ticks(0, 1, 0.2, " s"), ticks(0, 500, 100), "time",
                           "sunk below its start, µm"))  # fmt: skip
    for key_, ink in (("STACK_WITHOUT_MEMORY", "fail"), ("STACK_RESTS", "range")):
        times, heights, _ = _stack(key_)
        points = [(t, (0.5 - y) * 1e6) for t, y in zip(times, heights)][::5]
        body.append(line(frame, points, ink, 2.2))
    last = stack_drop("STACK_WITHOUT_MEMORY", 0.2) * 1e6
    body.append(dots(frame, [(0.2, last)], "fail", 4.0))
    body.append(text(frame.x(0.2) + 8, frame.y(last) + 4, f"{number(last, 3)} µm at 0.2 s, and the run stops",
                     "start", "fail", 11))  # fmt: skip
    rests = stack_drop("STACK_RESTS", 1.0) * 1e6
    body.append(text(frame.x(1.0), frame.y(rests) - 8, f"{number(rests, 2)} µm at 1 s", "end", "range", 11))
    body.append(key(300, 90, [("fail", "each step's pushes found from nothing"),
                              ("range", "each step started from the last step's pushes")]))  # fmt: skip
    return svg(540, 300, "The top box of a stack, with and without a memory", "".join(body))
