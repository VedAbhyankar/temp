"""The readings a frame's handedness reads (A1.27): the scene's own axes and their triple
product, a body's turning about its pole as ω = r × v / r² along the axle (for a helix, r and v across the axle), and a helix's
triad with its triple product. Each takes the scene's cross product (Scene.cross), so a bent
universe changes exactly what the cross product gives and nothing else: a product of two
cross products, or a measured length or angle, reads the same in either handedness.

Derivation: docs/notes/tier_notes/tier1.md, "Handedness" (re-opening 12).
"""

from mathematics.core.quantity import Quantity
from mathematics.geometry import handedness as chirality
from physics.kinematics import helix
from mathematics.geometry.vector import Vector3

NAMES = {chirality.RIGHT: "right", chirality.LEFT: "left"}
# x̂, ŷ and ẑ, the scene's axes (A1.10): the frame whose handedness is read
AXES = (
    Vector3(Quantity(1.0), Quantity(0.0), Quantity(0.0)),
    Vector3(Quantity(0.0), Quantity(1.0), Quantity(0.0)),
    Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0)),
)


_TRIPLES = {}  # handedness sign -> the triple product of AXES, a Quantity (which never changes)


def frame(scene):
    """The scene's frame x, y, z: its handedness as the scene's cross product reads it (A1.27),
    and the triple product x · (y × z) whose sign gives it, a quantity.

    {"handedness": "right" or "left", "sign": +1 or -1, "triple": the triple product, "axes": AXES}
    """
    sign = scene.handedness
    triple = _TRIPLES.get(sign)  # x · (y × z) of the fixed axes depends on the sign alone: read once for each
    if triple is None:
        triple = _TRIPLES[sign] = chirality.triple_product(*AXES, handed=sign)  # A1.27: the sign is the handedness
    return {"handedness": NAMES[sign], "sign": sign, "triple": triple, "axes": AXES}


def turning(scene, name, t=None):
    """A body on a prescribed circle or helix about its pole, read at the scene's time (A1.27):

        r = x - pole,   r × v (the scene's cross product),   ω = r × v / r²

    ω is a vector along the axle in space, a number in a plane; "vector" is ω in three axes, the
    number of a plane set along z. {"r", "v", "cross", "omega", "vector", "pole", "handedness"};
    r and v are the body's from its pole and its velocity. `t`: the moment read, the scene's time when None.
    """
    entry = scene.prescribed_paths()[name]
    state = scene.path_state(name, t)
    r = state.r - entry.pole  # the place seen from the pole, the wheel's centre
    v = state.v
    if entry.path.kind == "helix" and r.axes == 3:
        # a helix turns about its axle, the z axis through the pole: ω is taken about the axle point at
        # the body's height (the climb along z neither turns nor lies off the axle), so r and v are
        # their parts across the axle
        r = Vector3(r[0], r[1], Quantity(0.0, r[2].dimension))
        v = Vector3(v[0], v[1], Quantity(0.0, v[2].dimension))
    cross = scene.cross(r, v)  # A1.27: the scene's cross product, its sign by the bend
    squared = r.dot(r)
    omega = cross * (Quantity(1.0) / squared)  # 1 / r², a dimension of 1 / m²: ω is in 1/s
    return {"r": r, "v": v, "cross": cross, "omega": omega, "vector": _along_z(omega),
            "pole": entry.pole, "handedness": NAMES[scene.handedness]}  # fmt: skip


def _along_z(value):
    """A cross product as a vector of three axes: in space the vector itself, in a plane its
    single component, a scalar, set along the z axis that leaves the plane, (0, 0, value)."""
    if isinstance(value, Quantity):
        zero = Quantity(0.0, value.dimension)
        return Vector3(zero, zero, value)
    return value


def about_origin(scene, object_id, state=None):
    """A body's r × v about the origin at the scene's time, for the sandbox's frame view (A1.27):
    r and v, the scene's cross product r × v, and the vector the view draws. Out of a plane that
    vector is (0, 0, r × v): the scalar of two axes drawn along the z axis that leaves the plane.
    `state`: the body's (x, v) at another moment (a recorded sample), the scene's reading now when None.
    """
    if state is None:
        from simulation.observables.reading_core import reading_of  # the state's one reading of the body

        reading = reading_of(scene, object_id)
        place, velocity = reading.x, reading.v
    else:
        place, velocity = state
    cross = scene.cross(place, velocity)  # A1.27: the scene's cross product
    return {"r": place, "v": velocity, "cross": cross, "vector": _along_z(cross),
            "handedness": NAMES[scene.handedness]}  # fmt: skip


def triad(scene, name):
    """A helix's triad at the scene's time: v, a and j, and their triple product v · (a × j) in
    the scene's frame (A1.27). For a right-handed helix it is c R² ω⁵, positive, and for its
    mirror image the negative of that. {"v", "a", "j", "triple", "handedness"}
    """
    entry = scene.prescribed_paths()[name]
    parts = entry.path.parts
    if entry.path.kind != "helix":  # A1.27: only a helix has a triad this reads
        raise ValueError(f"{name!r} is not a helix, and has no triad to read")
    v, a, j = helix.helix_triad(parts["radius"], parts["rate"], parts["climb"], scene.time)
    triple = chirality.triple_product(v, a, j, handed=scene.handedness)  # A1.27
    return {"v": v, "a": a, "j": j, "triple": triple, "handedness": NAMES[scene.handedness]}


ORIGIN = Vector3(Quantity(0.0), Quantity(0.0), Quantity(0.0))


def snapshot(scene, figure, t=None, states=None):
    """The sandbox's reading of the frame and its cross products (A1.27), as plain data, each
    figure made by `figure` (the readings' own): the handedness and the triple product of the
    scene's axes, the axes as vectors, and each cross product the view draws with the point it
    is taken about. A prescribed path's ω = r × v / r² is taken about its pole; a body's r × v
    about the origin. A line has no frame to read, and a scene of four axes no cross product
    (A1.27): None.

    {"handedness", "triple", "axes": [vector, ...], "vectors": [{"name", "symbol", "at", "vector"}]}

    `t`: the moment the paths are read at (the scene's time when None); `states`: {object id: (x, v)} of the bodies
    at that moment, where it is not the scene's (a recorded sample); the scene's own readings when None.
    """
    if scene.axes < 2 or scene.axes > 3:  # A1.10: a line has no cross product. A1.27: a cross
        # product and handedness exist in three axes; in four, the bivector r ∧ v stands in for
        # the cross product, and no bivector is read here yet, so the readings are left out.
        return None
    here = frame(scene)
    vectors = []
    for name, entry in scene.prescribed_paths().items():
        if entry.still:  # a guide curve has no rider to turn
            continue
        try:
            turned = turning(scene, name, t)
        except ArithmeticError:  # a body at its pole has no r² to divide by: nothing to read
            continue
        vectors.append({"name": name, "symbol": "ω", "at": figure(entry.pole),
                        "vector": figure(turned["vector"])})  # fmt: skip
    for obj in scene.objects():
        read = about_origin(scene, obj.id, None if states is None else states[obj.id])
        vectors.append({"name": obj.name, "symbol": "r × v", "at": figure(ORIGIN),
                        "vector": figure(read["vector"])})  # fmt: skip
    return {"handedness": here["handedness"], "triple": figure(here["triple"]),
            "axes": [figure(axis) for axis in AXES], "vectors": vectors}  # fmt: skip
