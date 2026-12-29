"""The assumptions of Tiers 0 to 6 a scene may bend, each registered with its rule.

A bend names our universe's rule and the parameter that bends it; the check that enforces
the assumption, in the scene or the engine, reads the scene's rule on its own line (A0.43).
Tier 7's bends are registered in simulation/mechanics/contacts.py, beside the contacts they bend. The
contract: docs/notes/UNIVERSES.md.
"""

from mathematics.geometry.metric import METRICS
from physics.dynamics import closed_form
from physics.momentum import collisions, descartes
from physics.gravitation import fields
from physics.collision import outline
from mathematics.linalg import lattice
from physics.kinematics.rate_law import PER_SECOND
from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity, require
from simulation.mechanics import interactions
from simulation.epistemic import universe

# --- Tier 1: the metric of space (A1.3, A5.14) ---------------------------------------------


def _metric(name):
    if name not in METRICS:
        raise ValueError(f"a metric is one of {sorted(METRICS)}, not {name!r}")
    return name


def _metric_rule(name):
    return f"distances between places are {METRICS[name].description}"


universe.register_bend(
    "A1.3",
    "The metric of space",
    tier=1,
    ours="distances between places are Euclidean: the square root of the sum of the squares, "
    "the same in every direction",
    parameter="the metric",
    kind="choice",
    choices=tuple(METRICS),
    ours_value="euclidean",
    allowed="euclidean, manhattan or chebyshev",
    meaning="Every distance a field or a collision measures is measured by the metric. Off "
    "Euclidean space a length depends on its direction, so turning a scene changes what it "
    "does, and angular momentum or energy is lost (A5.13).",
    checked=_metric,
    rule=_metric_rule,
)


# --- Tier 1: velocities add (A1.13), re-opened at Stop 1 -------------------------------------

NO_LIMIT = Quantity(0.0, METRE_PER_SECOND)  # ours: no speed limit, relative velocity is u - v (A1.13)


def _limiting_speed(limit):
    """The limiting speed: 0 m/s in our universe, else a speed surely above 0 (A1.13)."""
    require(limit, METRE_PER_SECOND, "a limiting speed")
    if limit.value == 0.0 and limit.radius == 0.0:  # A1.13: ours, Galileo's subtraction
        return limit
    if not limit.lower > 0.0:  # A1.13: a limit that may be zero or negative limits nothing
        raise ValueError(f"a limiting speed is surely above 0 m/s, not {limit!r}")
    return limit


def _limit_rule(limit):
    if limit.value == 0.0:
        return "the velocity of one body seen from another is the difference of their velocities, with no limit"
    return (
        f"the velocity of one body seen from another is Lorentz's composition for the limiting speed "
        f"{limit.value:g} m/s: a speed reaches it for no body, and two velocities add to less than their sum"
    )


universe.register_bend(
    "A1.13",
    "Velocities add",
    tier=1,
    ours="the velocity of one body seen from another is the difference of their velocities, with no limit",
    parameter="the limiting speed c'",
    kind="number",
    unit="m/s",
    ours_value=NO_LIMIT,
    allowed="0 m/s (Galileo's subtraction, no limit), or a speed surely above 0 m/s",
    meaning="A preview of Tier 13a's relativity, said as such: a velocity seen from a moving body is "
    "composed by Lorentz's law for the limiting speed c', where our universe subtracts. No body moves at c' or "
    "faster, the sum of two velocities is less than their sum, and at speeds far below c' the "
    "difference is Galileo's to a part in (v / c')². The bodies' own motion is unchanged.",
    checked=_limiting_speed,
    rule=_limit_rule,
)


# --- Tier 1: the norm of a vector's length (A1.26) -----------------------------------------


def _norm(name):
    if name not in METRICS:
        raise ValueError(f"a norm is one of {sorted(METRICS)}, not {name!r}")
    return name


def _norm_rule(name):
    if name == "euclidean":
        return "a vector's length is Euclid's, √(v · v), the same in every direction"
    return (
        f"a vector's length is {METRICS[name].description}, while distances keep the metric "
        "and the dot product stays Euclid's: a speed, a force's size and ½ m |v|² change as a "
        "vector turns"
    )


def _norm_withholds(scene, name):
    """Energy, where a velocity can turn: ½ m |v|² by another norm is not the integral of the
    work F · v dt, which the dot product makes ½ m v · v (A1.26 bent)."""
    if name == "euclidean" or scene.axes == 1:  # on one axis every norm is |v|
        return {}
    massive = [o for o in scene.objects() if o.mass is not None]
    colliding = [o for o in massive if o.radius is not None]
    turned = (
        scene.acting_fields()
        or scene.gravitation
        or scene.springs()
        or any(scene.forces(o.id) for o in massive)
        or (scene.collision_kind in ("elastic", "stick") and len(colliding) > 1)
    )
    if not massive or not turned:
        return {}
    return {
        "energy": f"½ m |v|² by the {name} norm changes as a velocity turns at a steady "
        "speed, and the work F · v dt changes ½ m v · v, Euclid's, alone"
    }


def _norm_admits(scene, name):
    """The parts of a scene whose speeds are Euclid's alone refuse a bent norm (A1.26)."""
    if name == "euclidean":
        return
    held = [o.name for o in scene.objects() if o.shape is not None or o.static]
    if held:  # A1.26: a contact's energies are read by Euclid's norm alone
        raise ValueError(f"the rigid and static bodies {', '.join(held)} read Euclid's norm alone")
    if scene.charges():  # A1.26: a charge's speed over c is Euclid's
        raise ValueError("the scene's charges read their speed over c by Euclid's norm alone")
    if scene._relativity.on:  # A1.26: the speed of light bounds a Euclidean speed
        raise ValueError("Einstein's mechanics bounds a speed by Euclid's norm alone")
    if scene.lagrangian_systems() or scene.systems():  # A1.26: their energies are Euclid's
        raise ValueError("the scene's systems read their energies by Euclid's norm alone")


def _norm_changed(scene):
    """The energy is read by the new norm from now: the laws begin a new stretch (A1.26)."""
    scene._laws_restart("the norm changed (A1.26)")  # the scene's own restart (A5.16)


universe.register_bend(
    "A1.26",
    "The norm of a vector's length",
    tier=1,
    ours="a vector's length is Euclid's, √(v · v), the same in every direction",
    parameter="the norm",
    kind="choice",
    choices=tuple(METRICS),
    ours_value="euclidean",
    allowed="euclidean, manhattan or chebyshev (the max norm)",
    meaning="Every length the scene reads of a vector, a speed, a force's size, the kinetic "
    "energy ½ m |v|², is measured by the norm; distances between bodies keep A1.3's metric, "
    "and the dot product, and with it every force and every motion, stays as it is. Off "
    "Euclid's norm a velocity turning at a steady speed changes its length, and energy is no longer kept.",
    checked=_norm,
    rule=_norm_rule,
    when=universe.AT_ANY_MOMENT,
    withholds=_norm_withholds,
    admits=_norm_admits,
    changed=_norm_changed,
)


# --- Tier 1: the number of axes of space (A1.14) --------------------------------------------


def _most_axes(value):
    found = int(value) if isinstance(value, str) else value
    if isinstance(found, bool) or found not in (3, 4):
        raise ValueError(f"space has at most 3 axes, or 4 in a bent universe, not {value!r}")
    return found


def _axes_rule(most):
    if most == 3:
        return "a scene has one axis, two or three"
    return "a scene may have four axes, and gravitation there falls as 1 / r³ by Gauss's law"


def _axes_admits(scene, most):
    """A scene of more axes than the bend allows keeps the bend (A1.14)."""
    if scene.axes > most:  # A1.14
        raise ValueError(f"the scene has {scene.axes} axes; set fewer first (A1.14)")


universe.register_bend(
    "A1.14",
    "The number of axes of space",
    tier=1,
    ours="a scene has one axis, two or three",
    parameter="the most axes a scene may have",
    kind="choice",
    choices=("3", "4"),
    ours_value=3,
    allowed="3, or 4",
    meaning="Space has a fourth axis, w, at right angles to x, y and z. A vector has four "
    "parts and the same operations (Tier 1's Vector holds any number). Gauss's law spreads a "
    "mass's pull over the sphere about it, of area 2π² r³ in four axes, so gravitation falls as "
    "1 / r³; no bound orbit is stable, as Ehrenfest showed in 1917. A four-axis scene holds "
    "bodies with a mass, their pushes and gravitation between them, and refuses a planet, "
    "shapes, springs and charges; the sandbox's views, drawn in two axes or three, do not open "
    "one yet.",
    checked=_most_axes,
    rule=_axes_rule,
    admits=_axes_admits,
)


# --- Tier 1: the handedness of frames (A1.27) ----------------------------------------------

_HANDS = ("right", "left")


def _hand(name):
    if name not in _HANDS:
        raise ValueError(f"a frame is right-handed or left-handed, not {name!r}")
    return name


def _hand_rule(name):
    if name == "right":
        return "coordinate frames are right-handed: x × y = z, a cross product by the right hand"
    return "coordinate frames are left-handed: x × y = -z, and every cross product changes sign"


def _hand_admits(scene, name):
    """A left-handed world reverses the cross products the scene reads through Scene.cross. The
    parts whose forces and torques take the right-handed product of the engine itself refuse it,
    naming what they are (A1.27): charges (the Lorentz force), fields that move, magnetic sources
    (B by Biot and Savart) and rigid or static bodies (their torques and contacts). The same parts
    added after the bend are refused by Scene._hand_refuses."""
    if name == "right":
        return
    # a read of the grids makes an empty FieldSpace: only fields that hold something refuse
    fields = scene._em is not None and not scene._em.holds_nothing()
    if scene.charges() or fields:  # A1.27: the Lorentz force and fields that move
        raise ValueError("charges and fields that move take the right-handed cross product of "
                         "the engine, which a left-handed world does not reach (A1.27)")
    if scene._charges.magnetic:  # A1.27: B, an axial vector, is the engine's right-handed product
        raise ValueError(f"the magnetic sources {', '.join(scene._charges.magnetic)} give B by the "
                         "right-handed cross product of the engine, which a left-handed world "
                         "does not reach (A1.27)")
    held = [o.name for o in scene.objects() if o.shape is not None or o.static]
    if held:  # A1.27: a rigid body's torques and contacts take the engine's product
        raise ValueError(f"the rigid and static bodies {', '.join(held)} take the right-handed "
                         "cross product of the engine, which a left-handed world does not reach "
                         "(A1.27)")


universe.register_bend(
    "A1.27",
    "The handedness of coordinate frames",
    tier=1,
    ours="coordinate frames are right-handed: x × y = z, a cross product by the right hand",
    parameter="the handedness of the frames",
    kind="choice",
    choices=_HANDS,
    ours_value="right",
    allowed="right or left",
    meaning="A cross product a × b is the vector at right angles to a and b, turning a toward b "
    "by the right hand. In a left-handed frame it is the same vector reversed: the angular "
    "velocity ω = r × v / r² of a wheel points down its axle, the triple product of the axes "
    "is -1, and a helix that climbs counterclockwise is left-handed. Every product of two cross "
    "products, a × (b × c), and every measured length and angle stays as it is. The scene reads "
    "the bent product through Scene.cross; the forces of the engine's charges, magnets and rigid "
    "bodies do not, so a scene holding them refuses the bend.",
    checked=_hand,
    rule=_hand_rule,
    admits=_hand_admits,
)


# --- Tier 2: the sign of mass (A2.2) --------------------------------------------------------


def _signs_rule(signs):
    if signs == closed_form.POSITIVE:
        return "every mass is surely positive"
    return (
        "a mass may be negative, surely nonzero: the same number resists a push, feels a pull "
        "and makes one, so a negative mass moves against the force on it"
    )


def _negative(scene):
    """The bodies whose mass is surely negative (A2.2 bent)."""
    return [o for o in scene.objects() if o.mass is not None and o.mass.upper < 0.0]


def _signs_admits(scene, signs):
    """Our universe's rule refuses a scene that already holds a negative mass (A2.2)."""
    held = _negative(scene)
    if signs == closed_form.POSITIVE and held:  # A2.2: ours takes positive masses alone
        names = ", ".join(o.name for o in held)
        raise ValueError(f"the scene holds the negative masses of {names}; remove them first")


def negative_mass_reach(scene):
    """Refuse a step where a negative mass meets code whose own checks keep A2.2 as ours.

    A negative mass moves under pushes, named forces, a planet's weight, mutual gravitation,
    Tier 4's collisions and springs, whose checks read the bend; a collision whose masses may
    sum to zero, and a shape (Tier 6's RigidBody), are refused where they are made, each with
    its reason. Charges, joints, frames and relativity keep masses positive, so a scene with
    them refuses.
    """
    if scene.rule("A2.2") == closed_form.POSITIVE:  # A2.2, as the universe has it
        return
    held = _negative(scene)
    if not held:
        return
    found = []
    for present, what in (
        (scene._charges.charges, "charges"),
        (scene._constraints.joints, "joints"),
        (scene._frame is not None, "a frame riding a body"),
        (scene._relativity.on, "relativity"),
    ):
        if present:
            found.append(what)
    if found:  # A2.2: these keep masses positive, so the bend stops short of them
        raise ValueError(
            f"this universe takes negative masses ({', '.join(o.name for o in held)}) under "
            f"pushes, weight, gravitation, collisions and springs alone; the scene has "
            f"{'; '.join(found)} (A2.2)"
        )


universe.register_bend(
    "A2.2",
    "The sign of mass",
    tier=2,
    ours="every mass is surely positive",
    parameter="the signs a mass may take",
    kind="choice",
    choices=closed_form.SIGNS,
    ours_value=closed_form.POSITIVE,
    allowed="positive, or either sign and surely nonzero",
    meaning="A body's one mass may be negative: it resists a push, feels gravitation's pull and "
    "pulls others, each with its sign (Bondi 1957). A negative mass accelerates against the "
    "force on it. A positive and a negative mass of the same size chase each other without "
    "bound, their momentum and energy kept at zero.",
    checked=closed_form.checked_signs,
    rule=_signs_rule,
    admits=_signs_admits,
)


# --- Tier 2: the second law, or Aristotle's (A2.3) ------------------------------------------


def _medium_rule(medium):
    if medium.value == 0.0:
        return "a net force F gives a mass m the acceleration F / m"
    return (
        f"a net force F gives a body the velocity F / R at every moment, R = {medium.value:g} "
        "kg/s the medium's resistance: Aristotle's law"
    )


def _medium_withholds(scene, medium):
    """Energy, momentum and angular momentum, under Aristotle's law (A2.3 bent)."""
    if medium.value == 0.0:
        return {}
    found = "under v = F / R a body stops the moment its force does, and its speed is no state"
    return {"energy": found, "momentum": found, "angular momentum": found}


def _medium_admits(scene, medium):
    """Aristotle's step moves bodies with a mass by their own weight and pushes: no rigid
    body, spring, charge, collision, gravitation between bodies or relativity (A2.3)."""
    if medium.value == 0.0:
        return
    found = [o.name for o in scene.objects() if o.shape is not None]
    found += [name for name in ("gravitation",) if name in scene._fields]
    found += ["springs"] * any(scene._oscillation.holds(o.id) for o in scene.objects())
    found += ["charges"] * any(scene._charges.holds(o.id) for o in scene.objects())
    found += ["collisions"] * (scene._collisions is not None)
    found += ["relativity"] * scene._relativity.on
    if found:  # A2.3: what Aristotle's step cannot move
        raise ValueError(f"Aristotle's law moves points by their weight and pushes; the scene "
                         f"has {', '.join(found)} (A2.3)")  # fmt: skip


universe.register_bend(
    "A2.3",
    "The law of motion",
    tier=2,
    ours="a net force F gives a mass m the acceleration F / m",
    parameter="the medium's resistance R",
    kind="number",
    unit="kg/s",
    ours_value=closed_form.NEWTONS,
    allowed="0 (Newton's law), or surely above 0 and at most 10⁶ kg/s (Aristotle's)",
    meaning="Aristotle's law: a force gives a body a speed, v = F / R, R "
    "the resistance of the medium it moves through. A body stops the moment its force does; "
    "a thrown stone falls straight down from the hand; a heavier body falls faster in "
    "proportion to its weight; and a constant force covers equal distances in equal times. "
    "No momentum or energy is kept.",
    checked=closed_form.checked_resistance,
    rule=_medium_rule,
    withholds=_medium_withholds,
    admits=_medium_admits,
)


# --- Tier 2: inertia the same in every direction (A2.21) -----------------------------------


def _anisotropy_rule(share):
    if share.value == 0.0:
        return "a body's inertia is one number, the same in every direction"
    return (
        f"a body's inertia is the tensor m (1 + δ ŷŷ), δ = {share.value:g}: "
        f"{1 + share.value:g} m along y, m along the other axes"
    )


def _anisotropy_withholds(scene, share):
    """Energy and momentum as the scene reads them, ½ m v² and m v (A2.21 bent)."""
    if share.value == 0.0:
        return {}
    found = "the kept quantities are ½ v · M v and M v, which the readings, ½ m v² and m v, are not"
    return {"energy": found, "momentum": found, "angular momentum": found}


def _anisotropy_admits(scene, share):
    """A mass tensor moves points by the World's step: no line, rigid body, spring, charge,
    collision, relativity or Aristotle's law (A2.21)."""
    if share.value == 0.0:
        return
    found = ["one axis"] * (scene.axes == 1)
    found += [o.name for o in scene.objects() if o.shape is not None]
    found += ["springs"] * any(scene._oscillation.holds(o.id) for o in scene.objects())
    found += ["charges"] * any(scene._charges.holds(o.id) for o in scene.objects())
    found += ["collisions"] * (scene._collisions is not None)
    found += ["relativity"] * scene._relativity.on
    found += ["Aristotle's law (A2.3)"] * scene.universe.is_bent("A2.3")
    if found:  # A2.21: what the mass tensor's step cannot move
        raise ValueError(f"a mass tensor moves points under forces alone; the scene has "
                         f"{', '.join(found)} (A2.21)")  # fmt: skip


universe.register_bend(
    "A2.21",
    "Inertia the same in every direction",
    tier=2,
    ours="a body's inertia is one number, the same in every direction",
    parameter="the anisotropy δ",
    kind="number",
    ours_value=closed_form.ISOTROPIC,
    allowed="a plain number above -0.5 and at most 1",
    meaning="A body's inertia along y is (1 + δ) times its inertia along the other axes: the "
    "mass is the tensor M = m (1 + δ ŷŷ) and a = M⁻¹ F. A push at an angle accelerates the "
    "body at another angle. Its weight stays m g, so it falls at g / (1 + δ) along y. "
    "The kept quantities are M v and ½ v · M v.",
    checked=closed_form.checked_anisotropy,
    rule=_anisotropy_rule,
    withholds=_anisotropy_withholds,
    admits=_anisotropy_admits,
)


# --- Tier 2: Newton's third law for pushes between two bodies (A2.19) ----------------------


def _switch(on):
    if not isinstance(on, bool):
        raise ValueError(f"the third law is on (True) or off (False), not {on!r}")
    return on


def _third_law_rule(on):
    if on:
        return "a push between two bodies acts on both, equal and opposite"
    return "a push between two bodies acts on its first body alone, its reaction never made"


def _third_law_withholds(scene, on):
    """Momentum, energy and angular momentum, where pushes set as pairs act (A2.19 bent)."""
    if on:
        return {}
    massive = [o for o in scene.objects() if o.mass is not None]
    lone, paired = interactions.named_forces(scene, massive)
    return {
        law: reason
        for law, (_, reason) in interactions.promises(lone, paired, third_law=False).items()
    }


def _third_law_changed(scene):
    """Each push set as a pair gains or loses its reaction, as the universe has it (A2.19)."""
    scene.remake_reactions()


universe.register_bend(
    "A2.19",
    "Newton's third law for pushes",
    tier=2,
    ours="a push between two bodies acts on both, equal and opposite",
    parameter="the third law",
    kind="switch",
    ours_value=True,
    allowed="on or off",
    meaning="Off, a push set as a pair acts on its first body alone and its reaction is never "
    "made. The two bodies' total momentum changes by the push's impulse. Collisions, contacts "
    "and gravitation keep their pairs; A4.3 bends a collision's and a contact point's.",
    checked=_switch,
    rule=_third_law_rule,
    withholds=_third_law_withholds,
    changed=_third_law_changed,
)


# --- Tier 4: momentum at a collision (A4.3) -------------------------------------------------


def _reaction_rule(reaction):
    return (
        f"the first body of a colliding pair takes {reaction.value:g} times the impulse it gives "
        "the second: momentum changes at each collision"
    )


def _outlined(obj):
    """Whether a body meets others at Tier 7's contact points: a shape with an outline (A7.13)."""
    return obj.shape is not None and outline.has_outline(obj.shape)


def _reaction_withholds(scene, reaction):
    """Momentum, angular momentum and energy, where two bodies can collide, or two moving
    shapes touch at a contact (A4.3 bent)."""
    if scene.collision_kind not in ("elastic", "stick", "contact"):
        return {}
    if scene.collision_kind == "contact":  # A4.3 at Tier 7's points: two moving shapes
        colliding = [o for o in scene.objects() if not o.static and _outlined(o)]
    else:
        colliding = [o for o in scene.objects() if o.mass is not None and o.radius is not None]
    if len(colliding) < 2:
        return {}
    where = "contact point" if scene.collision_kind == "contact" else "collision"
    found = (
        f"a {where}'s impulses are no pair: the first body takes {reaction.value:g} times "
        "the impulse it gives"
    )
    return {
        "momentum": found,
        "angular momentum": found,
        "energy": found + f", so the energy a {where} gives depends on the frame",
    }


universe.register_bend(
    "A4.3",
    "Momentum at a collision",
    tier=4,
    ours="the impulses of a collision are a pair, equal and opposite, so the momentum is kept",
    parameter="the reaction λ",
    kind="number",
    ours_value=collisions.PAIR,
    allowed="a plain number within 0 and 2",
    meaning="At a collision, and at a contact point between two moving shapes, the first body "
    "takes λ times the impulse it gives the second. The pair's momentum changes by (1 - λ) "
    "times the second's impulse, and the kinetic energy a collision gives depends on the frame "
    "it is watched from. A static body takes no impulse, so its contacts keep λ = 1.",
    checked=collisions.checked_reaction,
    rule=_reaction_rule,
    withholds=_reaction_withholds,
)


# --- Tier 4: the collision law (A4.16) ------------------------------------------------------

NEWTON_LAW = "newton"  # our universe's law: the pair's impulses are equal and opposite (A4.3)
DESCARTES_LAW = "descartes"  # Descartes's seven rules of impact, for bodies on a line


def _law_checked(value):
    if value not in (NEWTON_LAW, DESCARTES_LAW):
        raise ValueError(
            f"a collision's law is {NEWTON_LAW} or {DESCARTES_LAW}, not {value!r} (A4.16)"
        )
    return value


def _law_rule(value):
    if value == DESCARTES_LAW:
        return (
            "two bodies on a line collide by Descartes's seven rules of impact: the scalar "
            "quantity of motion, size times speed, is kept; the vector momentum is not"
        )
    return "a collision's impulses are a pair, so the vector momentum is kept (A4.3)"


def _law_admits(scene, value):
    """Descartes's rules are for two bodies meeting along a line; in more axes they act along
    the line of centres, and only where no shape or Einstein's collision takes the collision (A4.16)."""
    if value != DESCARTES_LAW:
        return
    if scene.collision_kind == "contact":  # A4.16: shapes meet at Tier 7's points, each at its own outline
        raise ValueError("Descartes's rules take no shapes' contacts (A4.16)")
    if scene._relativity.on:  # A4.16: Einstein's collisions keep their own 4-momentum (A13.9)
        raise ValueError("Descartes's rules are not Einstein's collisions (A4.16)")


def _law_withholds(scene, value):
    """The momentum and the energy a collision gives, where Descartes's rules decide it (A4.16)."""
    if value != DESCARTES_LAW or scene.collision_kind not in ("elastic", "stick"):
        return {}
    colliding = [o for o in scene.objects() if o.mass is not None and o.radius is not None]
    if len(colliding) < 2:
        return {}
    found = (
        "Descartes's rules keep the quantity of motion, size times speed, and not the vector "
        "momentum, which changes where a body rebounds or stands still (A4.16)"
    )
    return {"momentum": found, "energy": "Descartes's rules keep no energy either (A4.16)"}


universe.register_bend(
    "A4.16",
    "The collision law",
    tier=4,
    ours="a collision's impulses are a pair, so the vector momentum is kept",
    parameter="the law",
    kind="choice",
    choices=(NEWTON_LAW, DESCARTES_LAW),
    ours_value=NEWTON_LAW,
    allowed="newton, or descartes (along the line of centres)",
    meaning="Two bodies on a line that meet collide by Descartes's seven rules of impact "
    "(Principia philosophiae, 1644, Part II, arts. 46-52), with his quantity of motion, size "
    "times speed, kept. A body at rest, larger than the one that strikes it, is not moved by "
    "any blow (rule 4); the vector momentum is not kept, and nor is the kinetic energy.",
    checked=_law_checked,
    rule=_law_rule,
    withholds=_law_withholds,
    admits=_law_admits,
)


# --- Tier 5: the power of distance in gravitation's law (A5.3) ------------------------------


def _power(value):
    return fields.checked_power(int(value) if isinstance(value, str) else value)


def _power_rule(power):
    if power == fields.INVERSE_SQUARE:
        return "the pull between two bodies is G m1 m2 / r², the inverse square"
    return (
        f"the pull between two bodies is G m1 m2 / r² (1 m / r)^{power - 2}, falling as "
        f"1 / r^{power}: Newton's at 1 m, weaker beyond it and stronger within"
    )


def _power_admits(scene, power):
    """A planet's pull stays the inverse square: a scene standing on one keeps A5.3. In a
    space of d axes above three, Gauss's law sets the power at d - 1 (A1.14)."""
    if scene.axes > 3 and power != scene.axes - 1:  # A5.3, A1.14: Gauss's law in d axes
        raise ValueError(f"in {scene.axes} axes Gauss's law makes the pull fall as "
                         f"1 / r^{scene.axes - 1} (A1.14)")  # fmt: skip
    if scene.planet is not None and power != fields.INVERSE_SQUARE:  # A5.3
        raise ValueError(f"the scene stands on {scene.planet}, whose pull is the inverse square")


def _power_changed(scene):
    """The scene's gravitation, where it has one, pulls by the universe's power (A5.3)."""
    found = scene._fields.get("gravitation")  # the field object the scene holds
    if found is not None:
        found.power = scene.rule("A5.3")  # A5.3, as the universe has it


universe.register_bend(
    "A5.3",
    "The power of distance in gravitation",
    tier=5,
    ours="the pull between two bodies is G m1 m2 / r², the inverse square",
    parameter="the power n",
    kind="choice",
    choices=("2", "3", "4"),
    ours_value=fields.INVERSE_SQUARE,
    allowed="2, 3 or 4",
    meaning="The pull between two bodies falls as 1 / r^n, equal to Newton's at 1 m. Energy, "
    "momentum and angular momentum are all kept, yet for n of 3 or more no circular orbit is "
    "stable: a body a little too slow spirals into the other, a little too fast spirals away.",
    checked=_power,
    rule=_power_rule,
    admits=_power_admits,
    changed=_power_changed,
)


# --- Tier 5: Newton's constant in time (A5.2) -----------------------------------------------


def _rate_rule(rate):
    if rate.value == 0.0:
        return "G is the same at every moment, CODATA's 6.67430e-11 m³ kg⁻¹ s⁻²"
    return f"G changes in time as G0 exp(λ t), its rate Ġ / G = λ = {rate.value:g} per second"


def _rate_withholds(scene, rate):
    """Energy, where G changes and gravitation acts between bodies (A5.2 bent).

    The pull stays central and its pairs equal and opposite, so momentum and angular
    momentum are kept at every moment; the potential energy -G(t) m1 m2 / r changes at fixed
    places at Ġ / G times itself, a power no force accounts for."""
    if rate.value == 0.0 or "gravitation" not in scene._fields:
        return {}
    return {"energy": "G changes in time, so the pull's potential energy changes at fixed places"}


def _rate_admits(scene, rate):
    """A planet's G M is measured now and held fixed: a scene on one keeps A5.2."""
    if scene.planet is not None and rate.value != 0.0:  # A5.2
        raise ValueError(f"the scene stands on {scene.planet}, whose G M is measured and fixed")


def _rate_changed(scene):
    """The scene's gravitation, where it has one, changes G at the universe's rate (A5.2)."""
    found = scene._fields.get("gravitation")  # the field object the scene holds
    if found is not None:
        found.rate = fields.checked_rate(scene.rule("A5.2"))  # A5.2, as the universe has it
        found.at(scene.time)


universe.register_bend(
    "A5.2",
    "Newton's constant in time",
    tier=5,
    ours="G is the same at every moment, CODATA's 6.67430e-11 m³ kg⁻¹ s⁻²",
    parameter="the rate Ġ / G",
    kind="number",
    unit="1/s",
    ours_value=fields.STEADY,
    allowed="a plain rate within -1 and 1 per second",
    meaning="Newton's constant changes in time as G0 exp(λ t). Dirac's large-number hypothesis "
    "of 1937 asked for a G that changes, falling as 1 / t. The pull stays central and its pairs "
    "equal and opposite, so momentum and angular momentum are kept; energy is not. A slow "
    "change keeps r G on a round orbit: a growing G draws the orbit in.",
    checked=fields.checked_rate,
    rule=_rate_rule,
    withholds=_rate_withholds,
    admits=_rate_admits,
    changed=_rate_changed,
)


# --- Tier 0: time steps forward (A0.17), re-opened at Stop 1 ---------------------------------


def _arrow(value):
    if value not in ("forward", "backward"):
        raise ValueError(f"time steps forward or backward, not {value!r}")
    return value


def _arrow_rule(value):
    if value == "forward":
        return "time steps forward: a step is surely a positive time"
    return (
        "time steps backward: a step is surely a negative time, and the Euler step runs from the end of a "
        "motion toward its start, its declared error (A0.16) the same size"
    )


def _arrow_changed(scene):
    """A step size of the wrong sign takes the other sign, its size kept (A0.17)."""
    step = scene.step_size
    if (scene.rule("A0.17") == "backward") != (step.value < 0.0):
        scene.set_step_size(-1.0 * step)


universe.register_bend(
    "A0.17",
    "Time steps forward",
    tier=0,
    ours="time steps forward: a step is surely a positive time",
    parameter="the direction of the step",
    kind="choice",
    choices=("forward", "backward"),
    ours_value="forward",
    allowed="forward (ours) or backward",
    meaning="The equations of kinematics are the same for a negative step, so nothing in them points the arrow "
    "of time; the Euler step that runs forward does not run back to where it began, and the round trip misses "
    "by twice the forward step's truncation. A backward run takes bodies of one axis with no mass, and no watch.",
    checked=_arrow,
    rule=_arrow_rule,
    changed=_arrow_changed,
)


# --- Tier 0: space and time are continuous (A0.2), re-opened at Stop 1 -----------------------

CONTINUOUS = Quantity(0.0, METRE)  # ours: a place is any real number, no cell (A0.2)


def _cell(cell):
    """The lattice's cell: 0 m in our universe (continuous), else a length surely above 0 (A0.2)."""
    require(cell, METRE, "a lattice cell")
    if cell.value == 0.0 and cell.radius == 0.0:  # A0.2: ours, a place is any real number
        return cell
    if not cell.lower > 0.0:  # A0.2: a cell that may be zero or negative is no cell
        raise ValueError(f"a cell is a length surely above 0 m, not {cell!r}")
    return cell


def _cell_rule(cell):
    if cell.value == 0.0:
        return "space is continuous: a place and a speed take any real value"
    return (
        f"space is a lattice of cells {cell.value:g} m long: a place is a whole number of cells, and a "
        "velocity is a whole number of cells a step"
    )


def lattice_admits(scene, name, x, v):
    """A0.2 bent: a body's place and its velocity over one step are whole cells, or the call is refused."""
    cell = scene.rule("A0.2")
    if cell.value == 0.0:  # A0.2: ours, any real place
        return
    if not lattice.whole_cells(x, cell):  # A0.2 bent
        raise ValueError(f"{name} stands at {x!r}, which is {lattice.cells_of(x, cell)!r} cells: only whole "
                         "cells are places (A0.2 bent)")  # fmt: skip
    if not lattice.whole_cells(v * scene.step_size, cell):  # A0.2 bent
        raise ValueError(f"a velocity of {v!r} is {lattice.cells_of(v * scene.step_size, cell)!r} cells a "
                         "tick, and only whole cells a tick exist (A0.2 bent)")  # fmt: skip


def _cell_admits(scene, cell):
    """The scene's bodies are of one axis and no mass, or the bend is refused (A0.2)."""
    if cell.value == 0.0:
        return
    if scene.axes != 1:
        raise ValueError("a lattice holds the bodies of one axis and no mass (A0.2 bent)")


universe.register_bend(
    "A0.2",
    "Space and time are continuous",
    tier=0,
    ours="space is continuous: a place and a speed take any real value",
    parameter="the lattice's cell",
    kind="number",
    unit="m",
    ours_value=CONTINUOUS,
    allowed="0 m (continuous, ours), or a length surely above 0 m",
    meaning="A speed is a limit of place over time, and it takes every real value only because a place can be any "
    "real number. On a lattice of cells with a tick of one length of time, a speed is a whole number of cells a "
    "tick, the slowest is one cell a tick, and a race that Zeno cuts into endless stages has a last stage. A "
    "body of one axis with no mass takes the lattice; a place or a velocity off it is refused at the call.",
    checked=_cell,
    rule=_cell_rule,
    admits=_cell_admits,
)


# --- Tier 0: a register keeps a set count of binary places (A0.44), re-opened at Stop 1 ------


def _register_rule_checked(rule):
    if rule not in ("chop", "nearest", "exact"):
        raise ValueError(f"a register chops, rounds to the nearest or keeps the number exactly, not {rule!r}")
    return rule


def _register_rule(rule):
    return {
        "chop": "a register cuts its number after its binary places toward zero, and its clock falls behind",
        "nearest": "a register rounds its number to the nearest of its binary places: its error is smaller "
        "and of the other sign than a cut's",
        "exact": "a register keeps its number as the real number it is: no places are lost, and its clock keeps time",
    }[rule]


def _register_changed(scene):
    """A register already set is held again by the universe's rule (A0.44)."""
    register = scene.clock_register()
    if register is not None:
        scene.set_clock_register(register[0], register[2])


universe.register_bend(
    "A0.44",
    "A register keeps a set count of binary places",
    tier=0,
    ours="a register cuts its number after its binary places toward zero, and its clock falls behind",
    parameter="how the register holds its number",
    kind="choice",
    choices=("chop", "nearest", "exact"),
    ours_value="chop",
    allowed="chop (ours), nearest or exact",
    meaning="A tenth of a second in 23 binary places is 838860.8 ticks of 2^-23 s. A cut keeps 838860 and the "
    "clock lags 9.5367e-08 s a tick; rounding to the nearest keeps 838861 and the clock runs ahead a quarter "
    "as fast; a register that keeps the tenth exactly has no lag, and the Patriot's gate holds for ever.",
    checked=_register_rule_checked,
    rule=_register_rule,
    changed=_register_changed,
)


# --- Tier 0: every range holds the truth (A0.8), re-opened at Stop 1 -------------------------


def _truth(on):
    if not isinstance(on, bool):
        raise ValueError(f"ranges hold the truth or not: on or off, not {on!r}")
    return on


def _truth_rule(on):
    if on:
        return "every range holds the exact value: its ends are rounded outward"
    return (
        "a range carries the operands' spread and none of the arithmetic's own rounding: its ends are "
        "where the float arithmetic put them, and the exact value may lie outside"
    )


universe.register_bend(
    "A0.8",
    "Every range holds the truth",
    tier=0,
    ours="every range holds the exact value: its ends are rounded outward",
    parameter="whether ranges are rounded outward",
    kind="switch",
    ours_value=True,
    allowed="on (ours) or off",
    meaning="Outward rounding is what lets a range stand for the exact answer: it counts each operation's "
    "rounding error in its ends. A world without it keeps ranges that look as narrow and may miss the "
    "exact value, and a validation by overlapping ranges (A0.9) can then fail on a correct motion, or pass "
    "a wrong one. The stepped run of a scene steps in the universe's arithmetic.",
    checked=_truth,
    rule=_truth_rule,
)


# --- Tier 1: the axes are independent (A1.5), re-opened at Stop 1 ----------------------------

NO_COUPLING = Quantity(0.0, PER_SECOND)  # ours: no axis follows another (A1.5)


def _coupling(rate):
    """The coupling k: 0 per second in our universe, else a plain rate, either sign (A1.5)."""
    require(rate, PER_SECOND, "a coupling rate")
    return rate


def _coupling_rule(rate):
    if rate.value == 0.0 and rate.radius == 0.0:
        return "the axes are independent: each moves under its own velocity and acceleration alone"
    return (
        f"the horizontal acceleration is pulled by {-rate.value:g} per second times the vertical velocity: "
        "the axes talk, a_x = a_x - k v_y"
    )


universe.register_bend(
    "A1.5",
    "The axes are independent",
    tier=1,
    ours="the axes are independent: each moves under its own velocity and acceleration alone",
    parameter="the coupling k",
    kind="number",
    unit="1/s",
    ours_value=NO_COUPLING,
    allowed="0 per second (independent axes, ours), or a rate of either sign",
    meaning="The parabola exists because the two axes do not impede one another (Huygens, Horologium, Part II). "
    "A rate k that couples them, a_x = -k v_y, bends the path: its range changes by about 2/3 k H T for a "
    "flight of height H and time T, its top stays at the same height, and a calculator for the plane carries "
    "the coupling's cubic term. It is an acceleration of the space, so a mass does not divide it. A body of two "
    "axes takes it on its forward Euler step and on its action's step, with a mass or without, and a watch on "
    "the second axis; a body that another step moves (the World's integrator, a spring, a charge) refuses it.",
    checked=_coupling,
    rule=_coupling_rule,
)


# --- Tier 5: the gravitational mass apart from the inertial mass (A5.48) -----------------------


def _masses_apart(on):
    if not isinstance(on, bool):
        raise ValueError(f"the two masses may differ (on) or not (off), not {on!r}")
    return on


def _masses_rule(on):
    if on:
        return ("a body may have a gravitational mass apart from its inertial mass: gravitation reads the first and "
                "its kinetic energy the second")
    return "a body's gravitational mass is its inertial mass: every body falls alike (Galileo, Eotvos)"


universe.register_bend(
    "A5.48",
    "The gravitational mass is the inertial mass",
    tier=5,
    ours="the mass gravitation acts on is the mass in the kinetic energy, to 3e-15 (MICROSCOPE, Ti against Pt)",
    parameter="a gravitational mass apart from the inertial mass",
    kind="switch",
    ours_value=False,
    allowed="on or off",
    meaning="On, a particle's gravitational_mass may differ from its mass, as a composition-dependent fifth force "
    "would make it. Energy is still kept; bodies of different make fall differently and a torsion balance twists.",
    checked=_masses_apart,
    rule=_masses_rule,
)


# --- Tier 5: a body inside a body's radius (A5.47) -------------------------------------------


def _inside_rule(on):
    if on:
        return ("a body may lie inside a body with a radius and feel the point-mass pull there, "
                "G M / r^2, where a uniform sphere's pull falls linearly to zero at its centre")
    return ("a body whose place may lie inside a body's radius is refused, since the point-mass "
            "pull is not the sphere's inside it")


def _inside_changed(scene):
    """The scene's gravitation, where it has one, takes the universe's choice (A5.47)."""
    found = scene._fields.get("gravitation")  # the field object the scene holds
    if found is not None:
        found.inside_allowed = bool(scene.rule("A5.47"))  # A5.47, as the universe has it


universe.register_bend(
    "A5.47",
    "A body inside a body's radius",
    tier=5,
    ours="a body whose place may lie inside a body's radius is refused: the point-mass pull "
    "G M / r² holds only outside a sphere (Principia I, Props. 70-73)",
    parameter="the pull inside a radius",
    kind="switch",
    ours_value=False,
    allowed="on or off",
    meaning="On, a body inside a body with a radius feels the point-mass pull G M / r² there. "
    "The pull stays central and its pairs equal and opposite, so momentum and energy are kept; "
    "it is wrong inside a uniform sphere, whose pull falls linearly to zero at the centre.",
    checked=_switch,
    rule=_inside_rule,
    changed=_inside_changed,
)


def register_all():
    """Import every module that registers a bend on `simulation.universe.BENDS`."""
    from simulation.mechanics import charges, constraints, contacts, oscillation
    from simulation.epistemic import flow_bends, late_bends, thermal_bends  # noqa: F401
    from simulation.mixins import fields_that_move  # noqa: F401
    from simulation.tier_assumptions import tier0  # noqa: F401

    return universe.BENDS
