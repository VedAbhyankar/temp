"""Every interaction a scene computes at once, looked back on at its finite speed (A11.52).

Each force so far acts at once (spec A5): gravitation between bodies (A5.1), the charges'
Coulomb push (A11.8), a planet's pull and a uniform field. Each is the limit of a deeper law
whose influence travels at c, and its test is one ratio, the crossing ratio

    X = (l / c) / T,

the time light takes to cross the interacting bodies' largest separation l, over the time T in
which their configuration changes, T = the least |r_ij| / |v_i - v_j| over their pairs. A
source that does not move (a planet held still, a uniform field) changes nothing, and its
ratio is zero. Where X passes the scene's model tolerance the row is flagged with the
assumption it rests on. Beside each, its own measure of what the instantaneous model leaves
out: for charges the proven bound beta^2 / (1 - beta^2) on Coulomb's field against
Heaviside's (A11.48); for gravitation the post-Newtonian sizes (v/c)^2 and G M / (r c^2),
labelled estimates, since general relativity is beyond the engine. All values are nominal.
Derivation: docs/tier_notes/tier11c.md, "Every force, looked back on".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation.units import G
from engine.tier11c_fields_that_move.propagation import (
    crossing_ratio,
    instantaneous_field_bound,
    rigid_push_bound,
)


def _floats(vector):
    """A position or velocity as a tuple of floats, the scene's axes."""
    if hasattr(vector, "value"):
        return (vector.value,)
    return tuple(component.value for component in vector)


def _scales(bodies):
    """(l, T): the bodies' largest separation and the least |r_ij| / |v_ij| over their pairs,
    infinite where no pair's separation changes."""
    places = [_floats(o.particle.x) for o in bodies]
    speeds = [_floats(o.particle.v) for o in bodies]
    size, time_scale = 0.0, math.inf
    for i in range(len(bodies)):
        for j in range(i + 1, len(bodies)):
            r = math.dist(places[i], places[j])
            v = math.dist(speeds[i], speeds[j])
            size = max(size, r)
            if v > 0.0 and r > 0.0:
                time_scale = min(time_scale, r / v)
    return size, time_scale


def _row(scene, interaction, assumption, bodies, measure, kept, speed=None, carrier="light"):
    """One row of the table. `speed` is the carrier's, light's c unless a chain's sound."""
    c = scene.speed_of_light.value if speed is None else speed
    size, time_scale = _scales(bodies) if len(bodies) > 1 else (0.0, math.inf)
    ratio = 0.0 if math.isinf(time_scale) else crossing_ratio(size, c, time_scale)
    tolerance = scene.model_tolerance.value
    flagged = ratio > tolerance  # A11.52: past the tolerance the assumption is named
    return {
        "interaction": interaction,
        "assumption": assumption,
        "kept": kept,
        "speed_m_per_s": c,
        "size_m": size,
        "time_scale_s": time_scale,
        "crossing_ratio": ratio,
        "flagged": flagged,
        "reason": (
            f"{carrier} crosses {size:.4g} m in {size / c:.4g} s, {ratio:.3g} of the "
            f"{time_scale:.4g} s in which the bodies move: past the tolerance {tolerance:g}, "
            f"{assumption} fails (A11.52)"
            if flagged
            else ""
        ),
        "measure": measure,
    }


def _speed(velocity):
    """|v|, a velocity's length: a vector's magnitude, or a quantity's size on a line."""
    if isinstance(velocity, Vector):
        return velocity.magnitude().value
    return abs(velocity.value)


def _centre_velocity(bodies, mass):
    """Σ m v / M, the velocity of the bodies' centre of mass: a vector, or a quantity on a line."""
    total = None
    for o in bodies:
        share = o.particle.v * o.mass.value
        total = share if total is None else total + share
    return total * (1.0 / mass)


def _fastest(bodies):
    return max((_speed(o.particle.v) for o in bodies), default=0.0)


def rows(scene):
    """The propagation table: one row for each interaction the scene computes at once."""
    found = []
    c = scene.speed_of_light.value
    objects = {o.id: o for o in scene.objects()}
    for name in scene.acting_fields():
        info = scene.field(name)
        bodies = [objects[i] for i in info["members"] if i in objects]
        if info["kind"] == "gravitation":
            v = _fastest(bodies)
            size, _ = _scales(bodies)
            mass = compensated_sum(o.mass.value for o in bodies if o.mass is not None)
            potential = G.value * mass / (size * c * c) if size > 0.0 else 0.0
            measure = (
                f"post-Newtonian sizes, estimated: (v/c)^2 = {(v / c) ** 2:.3g}, "
                f"G M/(r c^2) = {potential:.3g}"
            )
            if len(bodies) == 2 and all(o.mass is not None for o in bodies):
                (m1, m2), relative = (o.mass.value for o in bodies), math.dist(
                    *(_floats(o.particle.v) for o in bodies)
                )
                if min(m1, m2) < 0.0:  # A2.2 bent: no circular orbit about a negative mass
                    measure += (
                        "; the widening of a circular orbit by a retarded pull (A11.51) has no "
                        "value here: a negative mass keeps no body on a circle (A2.2)"
                    )
                    found.append(
                        _row(scene, f"gravitation ({name})", "A5.1", bodies, measure, True)
                    )
                    continue
                spread = 8.0 * math.pi * m1 * m2 * relative / ((m1 + m2) ** 2 * c)
                measure += (
                    f"; a pull toward the other's retarded place, a what if (A11.51), would "
                    f"widen a circular orbit by about 8 pi m1 m2 v_rel/((m1 + m2)^2 c) = "
                    f"{spread:.3g} of its separation an orbit (4 pi v/c for equal masses), "
                    f"first order, estimated"
                )
            found.append(_row(scene, f"gravitation ({name})", "A5.1", bodies, measure, True))
        elif info["kind"] in ("planet's pull", "uniform field"):
            found.append(
                {
                    "interaction": f"{info['kind']} ({name})",
                    "assumption": "A5.1",
                    "kept": True,
                    "speed_m_per_s": c,
                    "size_m": 0.0,
                    "time_scale_s": math.inf,
                    "crossing_ratio": 0.0,
                    "flagged": False,
                    "reason": "",
                    "measure": "a source held still: its field changes nothing, and its delay "
                    "shows nowhere",
                }
            )
    found += _chain_rows(scene, objects)
    found += _driven_rows(scene)
    charged = [objects[i] for i in scene.charges() if i in objects]
    if len(charged) > 1 and scene.electrostatics:
        beta = min(_fastest(charged) / c, 1.0 - 2.0**-52)
        measure = (
            f"Coulomb's field against Heaviside's, proven for uniform motion: within "
            f"beta^2/(1 - beta^2) = {instantaneous_field_bound(beta):.3g} (A11.48)"
        )
        found.append(
            _row(scene, "Coulomb's push between charges", "A11.8", charged, measure, False)
        )
    return found


def _chain_rows(scene, objects):
    """Contact, looked back on: a push down Tier 9's chain crosses it at the speed of sound
    c_s = a sqrt(k/m), after a delay; a rigid body is the limit of c_s infinite (A7.21). Its own
    measure is the farthest the far end can stray from a rigid body's, dv L / c_s, for the
    velocity jump dv the push gives (the bound of tier11c.propagation.rigid_push_bound)."""
    found = []
    for name, chain in scene.chains().items():
        if chain.get("spacing") is None:  # a slinky's stiffness is its own: no uniform c_s
            continue
        bodies = [objects[i] for i in chain["ids"] if i in objects]
        speed = chain["spacing"].value * math.sqrt(
            chain["stiffness"].value / chain["mass"].value
        )  # A9.14: the continuum's wave speed, the chain's at long wavelengths
        mass = compensated_sum(o.mass.value for o in bodies)
        # the chain's centre of mass moves as a rigid body of its mass would
        jump = _speed(_centre_velocity(bodies, mass)) if bodies else 0.0
        length = (len(bodies) - 1) * chain["spacing"].value
        measure = (
            f"sound at c_s = {speed:.4g} m/s, a rigid body's limit of infinite speed (A7.21); "
            f"the centre of mass moves at {jump:.3g} m/s, and the far end can stray from a "
            f"rigid body's moving so by at most dv L / c_s = "
            f"{rigid_push_bound(jump, length, speed):.3g} m"
        )
        found.append(
            _row(scene, f"contact along the chain ({name})", "A7.21", bodies, measure, False,
                 speed=speed, carrier="sound")  # fmt: skip
        )
    return found


def _driven_rows(scene):
    """The electromagnetic force between driven charges (A11.49): in the retarded or grid
    formulation it is carried at c and no assumption of action at once is made; in the
    instantaneous one it acts at once, and its ratio at the scene's time is tested."""
    space = scene.moving_fields
    if len(space.charges) < 2:
        return []
    now = scene.time.value
    places = [
        [float(getattr(x, "value", x)) for x in p.position(now)] for _, p in space.charges.values()
    ]
    speeds = [
        [float(getattr(x, "value", x)) for x in p.velocity(now)] for _, p in space.charges.values()
    ]
    size, time_scale = 0.0, math.inf
    for i in range(len(places)):
        for j in range(i + 1, len(places)):
            r, v = math.dist(places[i], places[j]), math.dist(speeds[i], speeds[j])
            size = max(size, r)
            if v > 0.0 and r > 0.0:
                time_scale = min(time_scale, r / v)
    c = space.speed
    ratio = 0.0 if math.isinf(time_scale) else crossing_ratio(size, c, time_scale)
    at_once = space.formulation == "instantaneous"
    flagged = at_once and ratio > scene.model_tolerance.value  # A11.52
    return [
        {
            "interaction": f"electromagnetic force between driven charges ({space.formulation})",
            "assumption": "A11.49",
            "kept": at_once,
            "speed_m_per_s": c,
            "size_m": size,
            "time_scale_s": time_scale,
            "crossing_ratio": ratio,
            "flagged": flagged,
            "reason": (
                f"light crosses {size:.4g} m in {size / c:.4g} s, {ratio:.3g} of the "
                f"{time_scale:.4g} s in which the charges move: past the tolerance "
                f"{scene.model_tolerance.value:g}, acting at once fails (A11.52)"
                if flagged
                else ""
            ),
            "measure": (
                "the field read at the present place, as if news arrived at once: outside its "
                "domain wherever the ratio is not small (A11.48)"
                if at_once
                else f"each force read from the other's place a light-travel time earlier "
                f"(Lienard and Wiechert); light crosses the largest separation, {size:.6g} m, "
                f"in {size / c:.6g} s"
            ),
        }
    ]
