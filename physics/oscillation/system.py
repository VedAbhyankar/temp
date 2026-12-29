"""Bodies joined by springs and dashpots: the forces they give one another.

A SpringSystem holds the bodies' masses, by their place in a list, and the springs, dashpots,
drag and drives that act on them. A spring or a dashpot joins two bodies, or a body and a
fixed point. Each spring's pull is equal and opposite on its two ends (A9.1), so the springs
between bodies keep the system's momentum. Masses whose spring has fallen below its solid
length have met and move as one lump, by Tier 4's perfectly inelastic collision (A9.13).

Derivation: docs/notes/tier_notes/tier9.md, "Waves, from Newton's second law".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import Quantity
from mathematics.geometry.vector import Vector
from physics.dynamics.closed_form import POSITIVE, checked_signs, checked_total
from mathematics.core.units_dynamics import NEWTON
from mathematics.core.units_energy import JOULE
from physics.oscillation import spring as elements


class Link:
    """One spring or dashpot: `element`, the indices of its two ends (`second` None for a
    fixed point at `anchor`), and for a spring that can close up, the separation it started
    with, `reference`, against which a meeting is read (A9.13)."""

    __slots__ = ("element", "first", "second", "anchor", "reference")

    def __init__(self, element, first, second=None, anchor=None, reference=None):
        if (second is None) == (anchor is None):
            raise ValueError("a link joins a body to a second body or to a fixed point")
        self.element, self.first, self.second = element, first, second
        self.anchor, self.reference = anchor, reference

    def ends(self, positions):
        """Where its two ends are."""
        there = self.anchor if self.second is None else positions[self.second]
        return positions[self.first], there


class SpringSystem:
    """The masses, and every spring, dashpot, drag and drive acting on them, by name."""

    def __init__(self, masses, signs=POSITIVE):
        self.masses = list(masses)
        self.signs = checked_signs(signs)  # A2.2: the signs its masses may take, as bent
        self.springs, self.dashpots, self.drags, self.drives = {}, {}, {}, {}
        self.contacts = {}  # name -> Link of a ContactSpring (A9.12)
        self.airs = {}  # index -> AirDrag: drag as the square of the speed (A9.27)
        self.metric = None  # A1.3: the scene's metric; None is Euclid's
        self.lump = list(range(len(self.masses)))  # each body's lump: masses that met (A9.13)

    def add_spring(self, name, spring, first, second=None, anchor=None, reference=None):
        """A spring from body `first` to body `second`, or to the fixed point `anchor`."""
        self.springs[name] = Link(spring, first, second, anchor, reference)

    def add_dashpot(self, name, dashpot, first, second=None, anchor=None):
        self.dashpots[name] = Link(dashpot, first, second, anchor)

    def add_contact(self, name, contact, first, second=None, anchor=None):
        """A contact spring from body `first` to body `second`, or to the fixed point `anchor`."""
        self.contacts[name] = Link(contact, first, second, anchor)

    def set_drag(self, index, damping):
        """Linear drag on one body, -b v (A9.3); None takes it away."""
        if damping is None:
            self.drags.pop(index, None)
        else:
            self.drags[index] = elements.checked_damping(damping)

    def set_air_drag(self, index, drag):
        """Quadratic air drag on one body, -kappa |v| v (A9.27); None takes it away."""
        if drag is None:
            self.airs.pop(index, None)
        else:
            self.airs[index] = drag

    def set_drive(self, index, name, drive):
        """A driving force on one body (A9.4); None takes it away."""
        if drive is None:
            self.drives.pop((index, name), None)
        else:
            self.drives[(index, name)] = drive

    def holds(self, index):
        """Whether any spring, dashpot, drag or drive acts on the body."""
        links = [*self.springs.values(), *self.dashpots.values(), *self.contacts.values()]
        return (
            any(index in (link.first, link.second) for link in links)
            or index in self.drags
            or index in self.airs
            or any(i == index for i, _ in self.drives)
        )

    def forces(self, positions, velocities, time):
        """Each body's force from the springs, dashpots, drag and drives, in newtons."""
        axes = positions[0].axes
        found = [Vector.zero(axes, NEWTON) for _ in positions]
        for link in self.springs.values():
            here, there = link.ends(positions)
            if self.lump[link.first] == (None if link.second is None else self.lump[link.second]):
                continue  # A9.13: a spring inside a lump pulls on nothing outside it
            pull = link.element.pull(here, there, self.metric)  # A9.1: equal and opposite on its ends
            found[link.first] = found[link.first] + pull
            if link.second is not None:
                found[link.second] = found[link.second] - pull
        for link in self.contacts.values():
            here, there = link.ends(positions)
            push = link.element.pull(here, there, self.metric)  # A9.12: apart along the line, or nothing
            if link.element.friction is not None:  # A9.33: friction across the normal, equal and opposite
                far = Vector.zero(axes, velocities[0].dimension) if link.second is None else velocities[link.second]
                push = push + link.element.rub(here, there, velocities[link.first], far, self.metric)
            found[link.first] = found[link.first] + push
            if link.second is not None:
                found[link.second] = found[link.second] - push
        for link in self.dashpots.values():
            here, there = link.ends(positions)
            moving = Vector.zero(axes, velocities[0].dimension)
            far = moving if link.second is None else velocities[link.second]
            push = link.element.pull(here, there, velocities[link.first], far, self.metric)
            found[link.first] = found[link.first] + push
            if link.second is not None:
                found[link.second] = found[link.second] - push
        for index, damping in self.drags.items():
            found[index] = found[index] + elements.drag(damping, velocities[index])
        for index, air in self.airs.items():  # A9.27: -kappa |v| v, a scalar times v
            found[index] = found[index] + air.force(velocities[index])
        for (index, _), drive in self.drives.items():
            found[index] = found[index] + drive.at(time)
        return found

    def pushes(self, positions, time, sides=None):
        """Each body's force from the forces that depend on places alone: the springs, the contacts' pushes and the
        drives, in newtons (A9.34: the Stormer-Verlet split's kicks). sides: the places whose separations choose each
        link's branch at a kink of a bent metric, or None for the places themselves."""
        axes = positions[0].axes
        found = [Vector.zero(axes, NEWTON) for _ in positions]
        for table, contact in ((self.springs, False), (self.contacts, True)):
            for link in table.values():
                here, there = link.ends(positions)
                if not contact and self.lump[link.first] == (None if link.second is None else self.lump[link.second]):
                    continue  # A9.13: a spring inside a lump pulls on nothing outside it
                side = None if sides is None else _side(link, sides)
                pull = link.element.pull(here, there, self.metric, side)  # A9.1, A9.12: equal and opposite
                found[link.first] = found[link.first] + pull
                if link.second is not None:
                    found[link.second] = found[link.second] - pull
        for (index, _), drive in self.drives.items():
            found[index] = found[index] + drive.at(time)
        return found

    def kinks(self, positions, reach_margin):
        """The links whose force law has a kink in the scene's metric, with the kink's linear forms: [(link, forms)],
        each form a list of (axis, sign) whose signed sum of the separation's components is zero on the kink (A1.3,
        A9.34). Manhattan: each component s_i; Chebyshev: s_i - s_j and s_i + s_j. Euclid's length is smooth away from
        zero: none. A contact is listed while its ends are within its reach and `reach_margin` (a length in m), since
        apart it gives no force."""
        name = None if self.metric is None else self.metric.name
        if name in (None, "euclidean"):
            return []
        axes = positions[0].axes
        if name == "manhattan":
            forms = [[(i, 1.0)] for i in range(axes)]
        else:
            forms = [f for i in range(axes) for j in range(i + 1, axes) for f in ([(i, 1.0), (j, -1.0)], [(i, 1.0), (j, 1.0)])]
        found = [(link, forms) for link in self.springs.values()]
        for link in self.contacts.values():
            here, there = link.ends(positions)
            if self._length(there - here).value < link.element.reach.value + reach_margin:
                found.append((link, forms))
        for link in self.dashpots.values():  # a dashpot's line jumps at a kink as a spring's does
            found.append((link, forms))
        return found

    def accelerations(self, forces):
        """Each body's acceleration from its whole force: F / m; the bodies of a lump share
        the lump's, its whole force over its whole mass (A9.13)."""
        found = [f * (1.0 / m) for f, m in zip(forces, self.masses)]
        for members in self.lumps():
            total = forces[members[0]]
            mass = self.masses[members[0]]
            for i in members[1:]:
                total, mass = total + forces[i], mass + self.masses[i]
            shared = total * (1.0 / checked_total(mass, "a lump"))  # A2.2: surely not 0
            for i in members:
                found[i] = shared
        return found

    def lumps(self):
        """The lumps of more than one body, each a list of indices, smallest first."""
        found = {}
        for i, root in enumerate(self.lump):
            found.setdefault(root, []).append(i)
        return [members for members in found.values() if len(members) > 1]

    def energy(self, positions):
        """The energy stored in every spring and contact spring, in joules (A9.2, A9.12)."""
        total = Quantity(0.0, JOULE)
        for link in self.springs.values():
            here, there = link.ends(positions)
            euclid = self.metric is None or self.metric.name == "euclidean"
            if link.element.rest_length.value == 0.0 and link.element.cubic is None and euclid:
                separation = there - here  # A9.2: 1/2 k |s|^2 by Euclid's dot; a bent metric's by its length
                total = total + separation.dot(separation) * link.element.stiffness * 0.5
            else:
                total = total + link.element.energy(self._length(there - here))
        for link in self.contacts.values():
            here, there = link.ends(positions)
            total = total + link.element.energy(self._length(there - here))  # A9.12
        return total

    def _length(self, separation):
        """A separation's length by the scene's metric (A1.3)."""
        return separation.magnitude() if self.metric is None else self.metric.length(separation)

    def meetings(self, positions):
        """The springs whose two ends have met, read on the nominal places: their separation
        has turned past the one they started with (A9.13). [(name, link)]."""
        found = []
        for name, link in self.springs.items():
            if link.reference is None or link.second is None:
                continue
            if self.lump[link.first] == self.lump[link.second]:
                continue
            here, there = link.ends(positions)
            if (there - here).nominal().dot(link.reference).value <= 0.0:  # A9.13
                found.append((name, link))
        return found

    def merge(self, first, second):
        """The lumps of two bodies become one (A9.13). Returns the new lump's members."""
        old, new = self.lump[second], self.lump[first]
        self.lump = [new if root == old else root for root in self.lump]
        return [i for i, root in enumerate(self.lump) if root == new]


def stuck(masses, positions, velocities, members):
    """Where a lump of bodies that met is, and how fast it moves: the centre of mass of its
    members and their total momentum over their total mass, by Tier 4's perfectly inelastic
    collision (A9.13)."""
    mass = masses[members[0]]
    place = positions[members[0]] * masses[members[0]]
    momentum = velocities[members[0]] * masses[members[0]]
    for i in members[1:]:
        mass = mass + masses[i]
        place = place + positions[i] * masses[i]
        momentum = momentum + velocities[i] * masses[i]
    mass = checked_total(mass, "a lump")  # A2.2: masses that met may sum to zero where bent
    return place * (1.0 / mass), momentum * (1.0 / mass)


def _side(link, sides):
    """The separation of a link's ends at the places `sides`, which chooses its branch at a kink (A9.34)."""
    here, there = link.ends(sides)
    return there - here
