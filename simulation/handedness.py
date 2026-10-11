"""The readings a frame's handedness reads (A1.27): the scene's own axes and their triple
product, a body's turning about its pole as ω = r × v / r² along the axle, and a helix's
triad with its triple product. Each takes the scene's cross product (Scene.cross), so a bent
universe changes exactly what the cross product gives and nothing else: a product of two
cross products, or a measured length or angle, reads the same in either handedness.

Derivation: docs/tier_notes/tier1.md, "Handedness" (re-opening 12).
"""

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier1_vectors import handedness as chirality
from engine.tier1_vectors import helix
from engine.tier1_vectors.vector import Vector3

NAMES = {chirality.RIGHT: "right", chirality.LEFT: "left"}
# x̂, ŷ and ẑ, the scene's axes (A1.10): the frame whose handedness is read
AXES = (
    Vector3(Quantity(1.0), Quantity(0.0), Quantity(0.0)),
    Vector3(Quantity(0.0), Quantity(1.0), Quantity(0.0)),
    Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0)),
)


def frame(scene):
    """The scene's frame x, y, z: its handedness as the scene's cross product reads it (A1.27),
    and the triple product x · (y × z) whose sign gives it, a quantity.

    {"handedness": "right" or "left", "sign": +1 or -1, "triple": the triple product, "axes": AXES}
    """
    sign = scene.handedness
    triple = chirality.triple_product(*AXES, handed=sign)  # A1.27: the sign is the handedness
    return {"handedness": NAMES[sign], "sign": sign, "triple": triple, "axes": AXES}


def turning(scene, name):
    """A body on a prescribed circle or helix about its pole, read at the scene's time (A1.27):

        r = x - pole,   r × v (the scene's cross product),   ω = r × v / r²

    ω is a vector along the axle in space, a number in a plane. {"r", "v", "cross", "omega",
    "pole", "handedness"}; r and v are the body's from its pole and its velocity.
    """
    entry = scene.prescribed_paths()[name]
    state = scene.path_state(name)
    r = state.r - entry.pole  # the place seen from the pole, the wheel's centre
    cross = scene.cross(r, state.v)  # A1.27: the scene's cross product, its sign by the bend
    squared = r.dot(r)
    omega = cross * (Quantity(1.0, squared.dimension) / squared)
    return {"r": r, "v": state.v, "cross": cross, "omega": omega, "pole": entry.pole,
            "handedness": NAMES[scene.handedness]}  # fmt: skip


def about_origin(scene, object_id):
    """A body's r × v about the origin at the scene's time, for the sandbox's frame view (A1.27):
    r and v, the scene's cross product r × v, and the vector the view draws. Out of a plane that
    vector is (0, 0, r × v): the scalar of two axes drawn along the z axis that leaves the plane.
    """
    reading = scene.reading(object_id)
    cross = scene.cross(reading.x, reading.v)  # A1.27: the scene's cross product
    if scene.axes == 2:
        zero = Quantity(0.0, cross.dimension)
        vector = Vector3(zero, zero, cross)
    else:
        vector = cross
    return {"r": reading.x, "v": reading.v, "cross": cross, "vector": vector,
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
