"""Write the worlds of Interlude C, "Solving many contacts at once", into worlds/book/.

The worlds are programs of the language, each written from its laws. Two kinds:

- Smooth contacts on the general path: the balls of a Newton's cradle and a row of dominoes, each contact a potential
  of the overlap (Hertz's law or a linear spring, softened by the algebraic ramp of NEWTON_COLLISION_PENDULUMS), the
  dominoes' contacts with a Rayleigh function on the rate of the overlap, the Earth's pull from its centre on every
  point. The compiler forms the Lagrangian and steps it.
- Rigid contacts solved by sequential impulses: a stack of boxes and three touching discs, written with `collisions
  contact` and the solver's settings (`solver tier_8`, `iterations`, `warm_starting`), the rigid body's limit.

A row of many bodies is a list of terms the language cannot sum over, so the programs are written by this script:

    python3 tools/book_figures/intc_worlds.py
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physics.gravitation import units  # noqa: E402

WORLDS = ROOT / "worlds" / "book"
GM = units.EARTH_GM.value
R_EARTH = units.EARTH_RADIUS.value

# The cradle: carbon-steel balls 2 cm across on threads of 15 cm, the nominal moduli of a handbook (model inputs).
RADIUS = 0.01  # m
DENSITY = 7850.0  # kg/m^3
YOUNG, POISSON = 210e9, 0.30  # Pa, 1
THREAD = 0.15  # m
RELEASE = 15.0  # degrees, the striker's start
SPEED = math.sqrt(2 * GM / (R_EARTH + 0.3 - THREAD) ** 2 * (1 - math.cos(math.radians(RELEASE))) * THREAD)  # m/s
SPIN = SPEED / THREAD  # rad/s, the striker's rate as it reaches the others
BALL = DENSITY * 4.0 / 3.0 * math.pi * RADIUS**3  # kg
E_STAR = YOUNG / (2.0 * (1.0 - POISSON**2))  # Pa, the contact modulus of two equal balls
R_STAR = RADIUS / 2.0  # m, the reduced radius
HERTZ = 4.0 / 3.0 * E_STAR * math.sqrt(R_STAR)  # N/m^(3/2): F = HERTZ overlap^(3/2)

# The dominoes: van Leeuwen's aspect ratio d/h = 0.179 and spacing s/h = 0.5, at the size of a common domino.
HEIGHT = 0.048  # m
THICK = 0.179 * HEIGHT  # m
GAP = 0.5 * HEIGHT  # m, between one domino's front face and the next one's back face
PITCH = GAP + THICK  # m
DOMINO = 0.0085  # kg
COUNT = 30
TIP = 0.25  # rad, the first domino's start, past the angle atan(d/h) = 0.177 rad at which it falls


def header(title, description, evidence, step, stop):
    return [f'scene "{title}"', f'  description "{description}"', f'  no_evidence "{evidence}"', "  view plane", "",
            "tier 10", "", "axes 2", f"step {step!r} s", "theory newtonian", ""], f"stop at {stop!r} s"


def cradle(name, count, law, stiffness, gap, step, stop, description):
    """A cradle of `count` balls in a row at the bottom of their swing, the first moving at SPEED into the others; law
    "hertz" (2/5 K x^(5/2)) or "linear" (1/2 k x^2); gap: the space between neighbouring balls at the start, in metres.
    The coordinates are the striker's place and the gaps between neighbours, so that each contact is a function of one
    coordinate."""
    title = {"hertz": "Newton's cradle with Hertz's contact", "linear": "Newton's cradle with linear contact springs"}
    lines, stop_line = header(f"{title[law]}: {name.lower().replace('_', ' ')}", description,
                              "a cradle of nominal steel balls; the measured cradle is a check, not an input", step, stop)
    lines += [f"let ball = {BALL!r} kg", f"let touch = {2 * RADIUS!r} m", "let soft = 1e-12 m", "let root = 1e-9 m"]
    # Hertz's K in N/m^(3/2) is written as K N/m^2 times the root of a metre: the language takes integer powers alone.
    lines.append(f"let stiff = {stiffness!r} N/m^2" if law == "hertz" else f"let stiff = {stiffness!r} N/m")
    lines += ["", "coordinate x1", "  start 0 m", f"  rate {SPEED!r} m/s"]
    for i in range(1, count):
        lines += [f"coordinate g{i}", f"  start {gap!r} m", f"  rate {-SPEED if i == 1 else 0.0!r} m/s"]
    lines.append("")
    for k in range(1, count + 1):
        place = "x1" + "".join(f" + touch + g{i}" for i in range(1, k))
        lines += [f"body Ball{k}", "  mass ball", f"  place = ({place}, 0 m)"]
    lines.append("")
    for i in range(1, count):
        lines.append(f"let overlap{i} = 1 / 2 * (sqrt(g{i}^2 + soft^2) - g{i})")
        if law == "hertz":
            lines.append(f"potential contact{i} = 2 / 5 * stiff * overlap{i}^2 * sqrt(overlap{i} * 1 m + root^2)")
        else:
            lines.append(f"potential contact{i} = 1 / 2 * stiff * overlap{i}^2")
    lines += ["", stop_line]
    return "\n".join(lines) + "\n"


def dominoes(name, stiffness, damping, step, stop, description, count=COUNT, mu=0.0):
    """A row of dominoes, each turning about its front foot (no slip at the table), each a top corner of a quarter of
    its mass and a point of three quarters a third of the way from the centre away from that corner, which carry its
    mass, centre and moment of inertia exactly; the top corner of each presses on the back face of the next through a
    softened spring with a Rayleigh function on the rate of the overlap; each rear foot and each top corner presses on
    the table."""
    lines, stop_line = header(f"A row of dominoes: {name.lower().replace('_', ' ')}", description,
                              "van Leeuwen's row (d/h = 0.179, s/h = 0.5) at the size of a common domino", step, stop)
    lines += [f"let gm = {GM!r} m^3/s^2", f"let tall = {HEIGHT!r} m", f"let thick = {THICK!r} m",
              f"let pitch = {PITCH!r} m", f"let piece = {DOMINO!r} kg", f"let stiff = {stiffness!r} N/m",
              f"let damp = {damping!r} kg/s", "let soft = 0.000001 m"]
    if mu:
        lines += [f"let mu = {mu!r}", "let creep = 0.0001 m/s"]
    lines += ["", "anchor Centre",
              f"  place (0 m, {-R_EARTH!r} m)", ""]
    for i in range(1, count + 1):
        q = f"t{i}"
        px = f"({i - 1} * pitch + thick)"
        # u = (sin q, cos q) up the domino; n = (cos q, -sin q) forward. Top corner C = P + tall u.
        # Centre G = P + tall/2 u - thick/2 n; the heavy point G - (C - G)/3 = P + tall/3 u - 2 thick/3 n.
        lines += [f"coordinate {q}", f"  start {TIP if i == 1 else 0.0!r} rad", "  rate 0 rad/s",
                  f"body Top{i}", f"  mass {DOMINO / 4!r} kg", f"  place = ({px} + tall * sin({q}), tall * cos({q}))",
                  f"body Heavy{i}", f"  mass {3 * DOMINO / 4!r} kg",
                  f"  place = ({px} + tall / 3 * sin({q}) - 2 * thick / 3 * cos({q}), "
                  f"tall / 3 * cos({q}) + 2 * thick / 3 * sin({q}))",
                  f"potential top_weight{i} = -1 * gm * piece / 4 / distance(Top{i}, Centre)",
                  f"potential heavy_weight{i} = -3 * gm * piece / 4 / distance(Heavy{i}, Centre)",
                  # the rear foot R = P - thick n stands at height thick sin q; it may not go below the table
                  f"let heel{i} = -1 * thick * sin({q})",
                  f"potential heel_floor{i} = 1 / 2 * stiff * (1 / 2 * (heel{i} + sqrt(heel{i}^2 + soft^2)))^2",
                  f"let head{i} = -1 * tall * cos({q})",
                  f"potential head_floor{i} = 1 / 2 * stiff * (1 / 2 * (head{i} + sqrt(head{i}^2 + soft^2)))^2", ""]
    for i in range(1, count):
        j = i + 1
        # The overlap of domino i's top corner C_i past domino j's back face, through B_j = P_j - thick n_j:
        # x = (C_i - B_j) . n_j. Its rate: C_i' . n_j - (omega_j) (C_i - B_j) . u_j, omega = (Top.v . n)/tall.
        cx, cy = f"({i - 1} * pitch + thick + tall * sin(t{i}))", f"(tall * cos(t{i}))"
        bx, by = f"({j - 1} * pitch + thick - thick * cos(t{j}))", f"(thick * sin(t{j}))"
        lines += [f"let dx{i} = {cx} - {bx}", f"let dy{i} = {cy} - {by}",
                  f"let press{i} = dx{i} * cos(t{j}) - dy{i} * sin(t{j})",
                  f"let overlap{i} = 1 / 2 * (press{i} + sqrt(press{i}^2 + soft^2))",
                  f"let share{i} = 1 / 2 * (1 + press{i} / sqrt(press{i}^2 + soft^2))",
                  f"let spin{j} = (Top{j}.v.x * cos(t{j}) - Top{j}.v.y * sin(t{j})) / tall",
                  f"let closing{i} = Top{i}.v.x * cos(t{j}) - Top{i}.v.y * sin(t{j}) - spin{j} * "
                  f"(dx{i} * sin(t{j}) + dy{i} * cos(t{j}))",
                  f"potential push{i} = 1 / 2 * stiff * overlap{i}^2",
                  f"dissipation knock{i} = 1 / 2 * damp * share{i} * closing{i}^2"]
        if mu:
            # Coulomb's friction as a Rayleigh function mu N |v_t|, N = stiff overlap the spring's push and v_t the
            # sliding of the corner along the face, Top_i.v . u_j + (press - thick) omega_j; |v_t| softened by creep.
            lines += [f"let slide{i} = Top{i}.v.x * sin(t{j}) + Top{i}.v.y * cos(t{j}) + (press{i} - thick) * spin{j}",
                      f"dissipation rub{i} = mu * stiff * overlap{i} * sqrt(slide{i}^2 + creep^2)"]
        lines.append("")
    lines.append(stop_line)
    return "\n".join(lines) + "\n"


def rigid_stack(name, count, iterations, memory, stop, description):
    lines = [f'scene "{name}"', f'  description "{description}"',
             '  no_evidence "a method case: the stack of a sequential-impulse solver"', "  view plane", "", "tier 8", "",
             "axes 2", "step 0.001 s", "planet earth", "collisions contact", "solver tier_8",
             f"warm_starting {'on' if memory else 'off'}", f"iterations {iterations}", "", "static Floor",
             "  shape box 4.0 m by 1.0 m", "  place (0.0 m, -0.5 m)"]
    for k in range(1, count + 1):
        lines += [f'body "Box {k}"', "  shape box 0.4 m by 0.2 m", f"  place (0.0 m, {0.2 * k - 0.1:.1f} m)",
                  "  velocity (0.0 m/s, 0.0 m/s)", "  mass 1.0 kg"]
    lines += ["", "restitution 0.0", "", f"stop at {stop} s"]
    return "\n".join(lines) + "\n"


def rigid_cradle():
    return "\n".join([
        'scene "Three touching discs struck at once, solved as rigid contacts"',
        '  description "Three discs of 1 kg and radius 0.1 m touch in a row; the first moves at 1 m/s into the other '
        'two. The contacts are rigid, with restitution 1, solved together by sequential impulses: the velocity-level '
        'problem of simultaneous impact, whose answer is (-1/3, 2/3, 2/3) m/s, not one ball out."',
        '  no_evidence "a method case: simultaneous impact in the rigid limit"', "  view plane", "", "tier 7", "",
        "axes 2", "step 0.0001 s", "collisions contact", "",
        'body "Disc 1"', "  shape disc 0.1 m", "  place (-0.2 m, 0.0 m)", "  velocity (1.0 m/s, 0.0 m/s)",
        "  mass 1.0 kg",
        'body "Disc 2"', "  shape disc 0.1 m", "  place (0.0 m, 0.0 m)", "  velocity (0.0 m/s, 0.0 m/s)",
        "  mass 1.0 kg",
        'body "Disc 3"', "  shape disc 0.1 m", "  place (0.2 m, 0.0 m)", "  velocity (0.0 m/s, 0.0 m/s)",
        "  mass 1.0 kg", "", "restitution 1.0", "", "stop at 0.0005 s"]) + "\n"


def rigid_dominoes():
    """Four dominoes as rigid boxes with friction on a table, the first tipped past its balance (the run stops)."""
    w, h, m, th = 0.0075, 0.048, 0.0085, -0.25
    lines = ['scene "Four dominoes as rigid boxes, solved by sequential impulses"',
             '  description "Four dominoes 48 mm by 7.5 mm, 8.5 g, 24 mm apart on a felt table, wood on wood mu = 0.2; '
             'the first is tipped 0.25 rad onto its front corner and let go. The rigid contacts are solved by '
             'sequential impulses with a memory, 20 passes a step."',
             '  no_evidence "a method case: rigid toppling, which the reference engine cannot yet carry far"',
             "  view plane", "", "tier 8", "", "axes 2", "step 0.0005 s", "planet earth", "collisions contact",
             "solver tier_8", "warm_starting on", "iterations 20", "", "static Floor", "  shape box 4.0 m by 0.1 m",
             "  place (0.5 m, -0.05 m)", "  surface felt"]
    for i in range(4):
        x = i * 0.024
        place, angle = f"({x:.6f} m, {h / 2} m)", []
        if i == 0:
            px = x + w / 2
            cx = px + math.cos(th) * (-w / 2) - math.sin(th) * (h / 2)
            cy = math.sin(th) * (-w / 2) + math.cos(th) * (h / 2) + 0.0002
            place, angle = f"({cx:.6f} m, {cy:.6f} m)", [f"  angle {th} rad"]
        lines += [f'body "Domino {i + 1}"', f"  shape box {w} m by {h} m", f"  place {place}",
                  "  velocity (0.0 m/s, 0.0 m/s)", f"  mass {m} kg", "  surface wood"] + angle
    lines += ["", "restitution 0.0", "", "friction between wood and felt", "  static 0.6", "  kinetic 0.5",
              "friction between wood and wood", "  static 0.2", "  kinetic 0.2", "", "stop at 0.3 s"]
    return "\n".join(lines) + "\n"


HERTZ_TEXT = (
    "Five carbon-steel balls 2 cm across, {mass:.5f} kg each, hang touching in a row at the bottom of their threads of "
    "15 cm; the first reaches the others at {speed:.5f} m/s, the speed of a fall from 15 degrees in the Earth's pull at "
    "the ground, and the run starts as it touches them. Over the few milliseconds of the blow the threads and the "
    "Earth's pull are left out: the motion along the row alone. Each pair presses through Hertz's law F = K x^(3/2), K = (4/3) E* sqrt(R*) with E = 210 GPa, "
    "nu = 0.3, R* = 5 mm, written as the potential (2/5) K x^(5/2) of the overlap x, softened over 10^-12 m, its root over 10^-9 m. No energy is lost: the contacts are elastic and there is no air."
)


def write():
    worlds = {
        "NEWTONS_CRADLE_HERTZ": cradle("NEWTONS_CRADLE_HERTZ", 5, "hertz", HERTZ, 0.0, 2.5e-7, 0.002,
                                       HERTZ_TEXT.format(mass=BALL, speed=SPEED)),
        "NEWTONS_CRADLE_LINEAR": cradle(
            "NEWTONS_CRADLE_LINEAR", 5, "linear", 1e5, 0.0, 2.5e-7, 0.006,
            HERTZ_TEXT.format(mass=BALL, speed=SPEED).replace(
                "Each pair presses through Hertz's law F = K x^(3/2), K = (4/3) E* sqrt(R*) with E = 210 GPa, nu = 0.3, "
                "R* = 5 mm, written as the potential (2/5) K x^(5/2) of the overlap x, softened over 10^-12 m.",
                "Each pair presses through a linear spring of 10^5 N/m, the potential (1/2) k x^2 of the overlap x, "
                "softened over 10^-12 m.")),
        "NEWTONS_CRADLE_GAPS": cradle(
            "NEWTONS_CRADLE_GAPS", 5, "hertz", HERTZ, 1e-4, 2.5e-7, 0.003,
            HERTZ_TEXT.format(mass=BALL, speed=SPEED).replace("hang touching", "hang 0.1 mm apart").replace("as it touches them", "0.1 mm short of them")),
        "DOMINO_ROW": dominoes(
            "DOMINO_ROW", 2e4, 15.0, 2e-5, 1.4,
            f"Thirty dominoes {HEIGHT * 1000:.0f} mm tall and {THICK * 1000:.3f} mm thick (d/h = 0.179), 8.5 g each, "
            f"stand {GAP * 1000:.0f} mm apart (s/h = 0.5) on a table. Each turns about its front foot, which does not "
            "slip; its mass, centre and moment of inertia are carried by two points. The top corner of each presses on "
            "the next one's back face through a spring of 2 x 10^4 N/m and a Rayleigh function of 15 kg/s on the rate "
            "of the overlap, near critical damping, so that a domino that strikes stays leaning; there is no friction "
            "between dominoes. The first is let go tipped 0.25 rad. The Earth pulls every point from its centre."),
        "DOMINO_ROW_STIFF": dominoes(
            "DOMINO_ROW_STIFF", 2e5, 47.4, 5e-6, 1.4,
            "DOMINO_ROW with contacts ten times as stiff, 2 x 10^5 N/m, and the Rayleigh coefficient raised by sqrt(10) "
            "to 47.4 kg/s, so that the damping keeps its share of the critical."),
        "DOMINO_ROW_FRICTION": dominoes(
            "DOMINO_ROW_FRICTION", 2e4, 15.0, 2e-5, 1.4,
            "DOMINO_ROW with Coulomb's friction between dominoes, mu = 0.2, written as the Rayleigh function "
            "mu N |v_t| of the spring's push N and the sliding speed v_t of each top corner along the next face, |v_t| "
            "softened below 0.1 mm/s.", mu=0.2),
        "STACK_THREE_FROM_NOTHING": rigid_stack(
            "Three stacked boxes solved from nothing each step", 3, 10, False, 0.2,
            "Three 1 kg boxes 0.4 m by 0.2 m stand on a floor in the Earth's pull. Rigid contacts at the corners, "
            "restitution 0, ten passes of sequential impulses a step, each step started from no impulse."),
        "STACK_THREE_REMEMBERED": rigid_stack(
            "Three stacked boxes solved from the last step's impulses", 3, 10, True, 1,
            "The stack of STACK_THREE_FROM_NOTHING, each step's passes started from the impulses of the step before."),
        "STACK_TEN_REMEMBERED": rigid_stack(
            "Ten stacked boxes solved from the last step's impulses", 10, 30, True, 0.1,
            "Ten 1 kg boxes 0.4 m by 0.2 m on a floor, thirty passes a step, warm started."),
        "STACK_TEN_FROM_NOTHING": rigid_stack(
            "Ten stacked boxes solved from nothing each step", 10, 30, False, 0.03,
            "Ten 1 kg boxes 0.4 m by 0.2 m on a floor, thirty passes a step, each step from no impulse."),
        "CRADLE_RIGID_TOUCHING": rigid_cradle(),
        "DOMINO_ROW_RIGID": rigid_dominoes(),
    }
    for name, text in worlds.items():
        (WORLDS / f"{name}.scene").write_text(text)
    return list(worlds)


if __name__ == "__main__":
    print("\n".join(write()))
