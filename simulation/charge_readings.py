"""What the sandbox reads of a scene's charges: the field layers, field lines, equipotentials,
and each charge's forces, beside Boris's closed form where one holds (A11.6, A11.12, A11.16).

The layers sample E, phi, B and A on a grid. A coarse grid keeps each sample's range; a fine
one keeps the middles alone, for drawing, and says so (A11.16). Field lines and equipotentials
are drawing: traced from nominal samples by fixed steps, with no physics claimed of them.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import METRE, IndeterminateError, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation.calculus import sqrt
from engine.tier11a_charge import closed_form, lorentz, magnetic
from engine.tier11a_charge.units import SPEED_OF_LIGHT
from simulation.charges import speed_of

COARSE = 16  # at most this many cells a side, each sample keeps its range (A11.16)
UNDEFINED = (IndeterminateError, ZeroDivisionError, ValueError)


def _place(values, axes):
    return Vector(*(Quantity(float(v), METRE) for v in values[:axes]))


def _grid(region, cells):
    """The cell centres of `region` (low corner, high corner): a plane of cells x cells, at
    the middle of the third axis in space."""
    low, high = [c.value for c in region[0]], [c.value for c in region[1]]
    span = [(b - a) / cells for a, b in zip(low, high)]
    for j in range(cells):
        for i in range(cells):
            point = [low[0] + (i + 0.5) * span[0], low[1] + (j + 0.5) * span[1]]
            if len(low) == 3:
                point.append(0.5 * (low[2] + high[2]))
            yield point


def _strip(value, ranged):
    """A reading as the layer keeps it: the quantity itself, or its middle alone."""
    if value is None or ranged:
        return value
    if isinstance(value, Vector):
        return tuple(c.value for c in value)
    return value.value


def field_layers(scene, region, cells):
    """E, phi, B and A sampled at the centres of a grid over `region` (A11.16).

    Each sample: {"x", "E", "phi", "B", "A", "ranged"}; None where a field is undefined (on a
    charge, in a wire). ranged: whether the readings keep their ranges, true for cells of
    COARSE a side or fewer; the rest are middles, for drawing.
    """
    ranged, found = cells <= COARSE, []  # A11.16: ranges on a coarse grid, middles on a fine
    for point in _grid(region, cells):
        at = _place(point, scene.axes)
        sample = {"x": tuple(point), "ranged": ranged}
        for key, read in (
            ("E", scene.electric_field_at),
            ("phi", scene.electric_potential_at),
            ("B", scene.magnetic_field_at),
            ("A", scene.vector_potential_at),
        ):
            try:
                sample[key] = _strip(read(at), ranged)
            except UNDEFINED:
                sample[key] = None
        found.append(sample)
    return found


def _direction(scene, kind, point):
    """The unit direction of E or B at a nominal place, or None where it is undefined."""
    at = _place(point, scene.axes)
    try:
        field = scene.electric_field_at(at) if kind == "E" else scene.magnetic_field_at(at)
    except UNDEFINED:
        return None
    if not isinstance(field, Vector):  # a flat scene's B points out of the plane
        return None
    parts = [c.value for c in field]
    size = math.sqrt(compensated_sum(p * p for p in parts))
    return None if size == 0.0 else [p / size for p in parts]


def field_line(scene, start, kind="E", step=0.01, count=400, sign=1.0):
    """The nominal points of one line of E or B from `start`, by fixed steps of `step` metres
    along the field, the midpoint rule (A11.16: drawing). It ends where the field is
    undefined, after `count` steps, or within one step of a charge."""
    points, here = [list(start)], list(start)
    stops = [[c.value for c in scene.get_object(k).particle.x] for k in scene.charges()]
    for _ in range(count):
        first = _direction(scene, kind, here)
        if first is None:
            break
        middle = [h + 0.5 * sign * step * d for h, d in zip(here, first)]
        slope = _direction(scene, kind, middle)
        if slope is None:
            break
        here = [h + sign * step * d for h, d in zip(here, slope)]
        points.append(here)
        if any(math.dist(here, s) < step for s in stops):
            break
    return points


def equipotentials(scene, region, cells, levels):
    """Segments of the curves where phi equals each level, by marching squares on the
    middles of a grid (A11.16: drawing). Each: (level, (x0, y0), (x1, y1))."""
    low, high = [c.value for c in region[0]], [c.value for c in region[1]]
    dx, dy = (high[0] - low[0]) / cells, (high[1] - low[1]) / cells
    values = {}
    for j in range(cells + 1):
        for i in range(cells + 1):
            point = [low[0] + i * dx, low[1] + j * dy] + low[2:3]
            try:
                values[i, j] = scene.electric_potential_at(_place(point, scene.axes)).value
            except UNDEFINED:
                values[i, j] = None
    found = []
    for level in levels:
        for j in range(cells):
            for i in range(cells):
                found.extend(_square(values, i, j, low, dx, dy, level))
    return found


def _square(values, i, j, low, dx, dy, level):
    """The crossings of one level on one cell's edges, joined in pairs."""
    corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
    phis = [values[c] for c in corners]
    if any(p is None for p in phis):
        return []
    cuts = []
    for n in range(4):
        (a, pa), (b, pb) = (corners[n], phis[n]), (corners[(n + 1) % 4], phis[(n + 1) % 4])
        if (pa - level) * (pb - level) < 0.0:
            s = (level - pa) / (pb - pa)
            cuts.append(
                (low[0] + (a[0] + s * (b[0] - a[0])) * dx, low[1] + (a[1] + s * (b[1] - a[1])) * dy)
            )
    return [(level, cuts[k], cuts[k + 1]) for k in range(0, len(cuts) - 1, 2)]


def charge_rows(scene):
    """Each charge's reading: its charge, its electric and magnetic forces, the magnetic part's
    power (which agrees with zero, A11.6), its speed over c and the Newtonian flag (A11.14),
    and every "what if" in force (A11.18)."""
    rows, betas, bent = [], scene.betas(), scene.what_ifs()
    for k, q in scene.charges().items():
        electric, magnetic_force, power = scene.charge_forces(k)
        beta, fast = betas[k]
        rows.append({
            "id": k,
            "name": scene.get_object(k).name,
            "charge": q,
            "electric force": electric,
            "magnetic force": magnetic_force,
            "magnetic power": power,
            "power agrees with zero": power.lower <= 0.0 <= power.upper,
            "beta": beta,
            "newtonian bound": _short(beta),
            "flag": "past the Newtonian limit (A11.14)" if fast else "",
            "what if": bent,
        })  # fmt: skip
    return rows


def cyclotron(scene, object_id):
    """A charge in one uniform B and nothing else: the exact circle beside Boris's (A11.12).

    {"radius", "period", "frequency", "boris radius factor", "boris phase lag a turn",
    "newtonian phase a turn"}; None where any other force acts.
    """
    sources = list(scene.sources().values())
    if len(sources) != 1 or not isinstance(sources[0][1], magnetic.UniformMagneticField):
        return None
    if len(scene.charges()) != 1 or scene.forces(object_id) or scene.gravity is not None:
        return None
    obj, q = scene.get_object(object_id), scene.charge_of(object_id)
    field = sources[0][1].field
    size = sqrt(field.dot(field)) if isinstance(field, Vector) else abs(field)
    speed = speed_of(obj.particle.v)
    radius, omega, period = closed_form.cyclotron(q, obj.mass, size, speed)
    omega_dt = omega * scene.step_size
    turns = 2.0 * math.pi / omega_dt.value
    beta = speed / SPEED_OF_LIGHT
    return {
        "radius": radius,
        "angular frequency": omega,
        "period": period,
        "omega dt": omega_dt,
        "boris radius factor": lorentz.boris_radius_factor(omega_dt),
        "boris phase lag a turn": -turns * lorentz.boris_phase_error(omega_dt),
        "newtonian phase a turn": 2.0 * math.pi * _short(beta),
    }


def _short(beta):
    """1 - 1/gamma = beta^2 / (1 + sqrt(1 - beta^2)), written without the cancellation."""
    return beta * beta / (1.0 + sqrt(1.0 - beta * beta))
