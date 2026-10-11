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

from engine.tier5_gravitation.units import G
from engine.tier11c_fields_that_move.propagation import crossing_ratio, instantaneous_field_bound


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


def _row(scene, interaction, assumption, bodies, measure, kept):
    c = scene.speed_of_light.value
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
            f"light crosses {size:.4g} m in {size / c:.4g} s, {ratio:.3g} of the "
            f"{time_scale:.4g} s in which the bodies move: past the tolerance {tolerance:g}, "
            f"{assumption} fails (A11.52)"
            if flagged
            else ""
        ),
        "measure": measure,
    }


def _fastest(bodies):
    return max((math.hypot(*_floats(o.particle.v)) for o in bodies), default=0.0)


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
            mass = sum(o.mass.value for o in bodies if o.mass is not None)
            potential = G.value * mass / (size * c * c) if size > 0.0 else 0.0
            measure = (
                f"post-Newtonian sizes, estimated: (v/c)^2 = {(v / c) ** 2:.3g}, "
                f"G M/(r c^2) = {potential:.3g}"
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
