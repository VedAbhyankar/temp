"""The frame a scene is read in: every body's motion seen from a body that moves (A2.20).

The scene steps in its own frame, which is inertial (A2.10). A frame may ride a body
with a mass, its origin at the body's centre and its axes parallel to the scene's.
There each body reads x' = x - X, v' = v - V and a' = a - A, and the first two laws
hold once the frame force -m A is counted. A frame riding a rigid body may also turn
with it (A6.13): then the centrifugal, Coriolis and Euler forces are counted too. The
verdict is checked after every step.

Derivation: docs/notes/tier_notes/tier2.md, "A frame that accelerates"; docs/notes/tier_notes/tier6.md,
"A frame that turns".
"""

import bisect

from mathematics.core.quantity import METRE, SECOND, Quantity
from mathematics.geometry.vector import Vector
from physics.dynamics import frames as moving
from physics.rotation import frames as turning
from simulation.state_cache import state_cached


class FrameError(ValueError):
    """A body whose motion in the frame its counted forces leave unexplained."""


@state_cached
def observe(scene):
    """Every body with a mass as the frame reads it, one row each, in the scene's order.

    Each row: id, name, x, v, a (seen), force (the real net force), fictitious (by
    name), counted (the forces the frame counts), unexplained, holds (A2.20).
    """
    rider = scene.get_object(scene.frame["rider"])
    origin = _state(scene, rider)[:3]
    spin = _spin(rider) if scene.frame.get("turning") else None
    rows = []
    for obj in scene.objects():
        if obj.mass is None:
            continue
        x, v, a, force = _state(scene, obj)
        seen = [moving.seen(mine, its) for mine, its in zip((x, v, a), origin)]
        signs = scene.rule("A2.2")  # A2.2, as the universe has it
        fictitious = {"frame": moving.frame_force(obj.mass, origin[2], signs)}  # A2.20: -m A
        if spin is not None:  # A6.13: read along axes that turn, by the product rule
            theta, omega, alpha = spin
            seen = list(turning.motion(*seen, theta, omega, alpha))
            fictitious = turning.forces(
                obj.mass, seen[0], seen[1], turning.seen(origin[2], theta), omega, alpha, signs
            )  # A2.2, as the universe has it
            force = turning.seen(force, theta)
        counted = force
        if scene.fictitious_forces:  # A2.20: the observer counts the frame's forces
            for extra in fictitious.values():
                counted = counted + extra
        leftover = moving.unexplained(seen[2], counted, obj.mass)
        rows.append(
            {
                "id": obj.id,
                "name": obj.name,
                "x": seen[0],
                "v": seen[1],
                "a": seen[2],
                "force": force,
                "fictitious": fictitious,
                "counted": counted,
                "unexplained": leftover,
                "holds": moving.holds(leftover),  # A2.20: a' - F_counted / m holds zero
            }
        )
    return rows


def drawn(scene):
    """Every body as the frame's drawing takes it now, by id: its place, velocity and
    acceleration read there, and a rigid or static body's angle there, θ_body - θ
    (A2.20, A6.13). A body without a mass is read as one with: x' = x - X, then turned."""
    rider = scene.get_object(scene.frame["rider"])
    origin = _state(scene, rider)[:3]
    spin = _spin(rider) if scene.frame.get("turning") else None
    found = {}
    for obj in scene.objects():
        reading = scene.reading(obj.id)
        seen = [
            moving.seen(mine, its) for mine, its in zip((reading.x, reading.v, reading.a), origin)
        ]
        if spin is not None:  # A6.13: read along axes that turn, by the product rule
            seen = list(turning.motion(*seen, *spin))
        angle = getattr(obj.particle, "orientation", None)
        if angle is not None and spin is not None:
            angle = angle - spin[0]  # A6.13: the frame's axes stand at θ
        found[obj.id] = {"x": seen[0], "v": seen[1], "a": seen[2], "angle": angle}
    return found


def along(scene, vector):
    """A vector of the scene, a force, read along the frame's axes: itself while they stay
    parallel to the scene's (A2.20), Rᵀ u while they turn with the rider (A6.13)."""
    if not scene.frame.get("turning"):
        return vector
    return turning.seen(vector, scene.get_object(scene.frame["rider"]).particle.orientation)


def in_scene(scene, object_id, role, vector):
    """A vector read in the frame's drawing, as the scene itself holds it: the inverse of
    `drawn` and `along`, for an edit made on the drawing (a drag) to reach the scene's body.

    role "position": x = X + R x'
    role "velocity": v = V + R (v' + ω k × x')
    role "acceleration": a = A + R (a' - ω² x' + 2 ω k × v' + α k × x')
    role "force": F = R F'
    X, V, A are the rider's now, R turns the scene's axes by θ (A6.13), ω and α are the
    rider's spin and angular acceleration, and x', v' are the body's own place and
    velocity in the frame now. While the axes stay parallel to the scene's (A2.20), R is
    the identity and ω = α = 0, so x = X + x', v = V + v', a = A + a'. A body's velocity
    and acceleration at a new place are read from where it stands, so a drag of its
    place leaves its velocity in the scene as it was.
    """
    rider = scene.get_object(scene.frame["rider"])
    origin = _state(scene, rider)[:3]
    spin = _spin(rider) if scene.frame.get("turning") else None
    if role == "force":
        return _unturned(vector, spin)
    if role == "position":
        return origin[0] + _unturned(vector, spin)
    place, velocity = (drawn(scene)[object_id][key] for key in ("x", "v"))
    if spin is None:
        return origin[1 if role == "velocity" else 2] + vector
    theta, omega, alpha = spin
    if role == "velocity":  # x = X + R x', differentiated once
        return origin[1] + _unturned(vector + omega * turning.perpendicular(place), spin)
    if role == "acceleration":  # twice; the terms are those of turning.forces, per unit mass
        inward = vector - (omega * omega) * place
        inward = inward + (2.0 * omega) * turning.perpendicular(velocity)
        inward = inward + alpha * turning.perpendicular(place)
        return origin[2] + _unturned(inward, spin)
    raise ValueError(
        f"a frame's drawing is edited as a position, velocity, acceleration or force, not {role!r}"
    )


def _unturned(vector, spin):
    """R u for a vector u read along the axes of the frame: Rᵀ with θ negated (A6.13)."""
    return vector if spin is None else turning.seen(vector, -spin[0])


def path(scene, object_id, indices):
    """The body's recorded places at the samples `indices`, read from the frame as it stood
    then: x'(t) = Rᵀ(θ(t)) (x(t) - X(t)) (A2.20, A6.13). X(t) is the rider's sample at
    the same step boundary; θ(t) is the rider's turning calculator then, which every
    step checks against its simulated angle (A6.11). Each place is a Vector of Quantity
    with its ranges."""
    trace, rider = scene.trace(object_id), scene.get_object(scene.frame["rider"])
    track = scene.trace(rider.id)
    spins = rider.spins if scene.frame.get("turning") else None
    places = []
    for i in indices:
        j = _rider_sample(trace, track, i)  # the rider then
        d = _place(trace, i) - _place(track, j)  # A2.20: x - X
        if spins is not None:
            d = turning.seen(d, _angle_then(spins, trace, i))  # A6.13: Rᵀ(θ(t)) d
        places.append(d)
    return places


def stack_axes(scene, indices, from_frame):
    """The axes of the frame a drawing is not made from, as the drawing reads them at the
    rider's samples `indices`, for a view that stacks the plane through time: a list of
    (t, origin, angle), the origin a Vector of Quantity and the angle the Quantity turn of
    the other frame's x axis from the drawing's, or None while the frame's axes stay
    parallel to the scene's (A2.20).

    Drawn from the scene (from_frame False), the other frame is the rider's: its origin is
    the rider's place X(t) and its axes stand at θ(t). Drawn from the frame (from_frame
    True), the other is the scene's: its origin lies at Rᵀ(θ) (0 - X) = -x' of the rider's
    own, and its axes stand at -θ (A6.13)."""
    rider = scene.get_object(scene.frame["rider"])
    track = scene.trace(rider.id)
    spins = rider.spins if scene.frame.get("turning") else None
    rows = []
    for i in indices:
        origin, angle = _place(track, i), None
        if spins is not None:
            angle = _angle_then(spins, track, i)  # the rider's turning calculator then (A6.11)
        if from_frame:
            origin = -origin if angle is None else turning.seen(-origin, angle)
            angle = None if angle is None else -angle
        rows.append((track.time[i], origin, angle))
    return rows


def _rider_sample(trace, track, i):
    """The rider's sample at the step boundary of the trace's i-th: the latest not later."""
    return max(bisect.bisect_right(track.time, trace.time[i]) - 1, 0)


def _angle_then(spins, trace, i):
    """The rider's angle θ at the trace's i-th sample, from the turning calculator whose phase
    stood then; every step checks it against the simulated angle (A6.11)."""
    t = Quantity(trace.time[i], SECOND, trace.time_radius[i])
    phase = max(
        (s for s in spins if s.t0.value <= trace.time[i]), key=lambda s: s.t0.value,
        default=spins[0],
    )  # fmt: skip
    return phase.state(t)[0]


def _place(trace, i):
    """A trace's i-th recorded place, a Vector of Quantity with each axis's range."""
    return Vector(
        *(
            Quantity(trace.column("x", axis)[i], METRE, trace.radii("x", axis)[i])
            for axis in range(trace.axes)
        )
    )


def check(scene):
    """After every step, with the frame's forces counted, every body's motion in the frame
    is explained by them, or FrameError names the body (A2.20, A6.13)."""
    if scene.frame is None or not scene.fictitious_forces:
        return
    rider = scene.get_object(scene.frame["rider"]).name
    for row in observe(scene):
        if row["holds"]:
            continue
        left = (
            f"{row['name']} accelerates at {row['a']} with {row['counted']} counted on it: "
            f"{row['unexplained']} is left unexplained"
        )
        if scene.frame["turning"]:  # A6.13: the four forces of a frame that turns
            raise FrameError(f"in the frame riding {rider}, turning with it, {left} (A6.13)")
        raise FrameError(f"in the frame riding {rider}, {left} (A2.20)")  # A2.20: the verdict


def _state(scene, obj):
    """The body's place, velocity, acceleration and net force now, F = m a (A2.3), every
    force in it: named forces, fields, pulls and springs."""
    acceleration = scene.acceleration_now(obj.id)
    return obj.particle.x, obj.particle.v, acceleration, obj.mass * acceleration


def _spin(rider):
    """The rider's angle, spin and angular acceleration now, α = Σ τ (1/I) (A6.13)."""
    body = rider.particle
    total = None
    for torque in rider.torques.values():
        total = torque if total is None else total + torque
    alpha = 0.0 * body.omega * (1.0 / SECOND) if total is None else total * (1 / body.inertia)
    return body.orientation, body.omega, alpha
