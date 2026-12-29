"""The theories on two axes: the fundamental limits and coarse-graining (docs/project/plans/action_language.md, part
C, step 2, shaped for milestone A4).

Axis one is the tree of physics.theories.tree: the Core Theory at the root and the limits hbar -> 0, c -> infinity
and weak G below it, here read as a graph, since one theory may be the limit of two (Newtonian mechanics is the slow
limit of special relativity, gravity off, and the weak-field limit of post-Newtonian gravity). Axis two is the
grain: particles, the continuum (Knudsen's number and 1/sqrt(N) of a cell small) and a lumped body in equilibrium
(its internal relaxation time short beside the run's, Biot's lumped capacitance). Any node of axis one can be
coarse-grained, so a place on the grid is a pair (theory, grain).

- domain(place): the domain of validity of a place, every term of every edge above it on both axes; its margin at a
  state is the precision over the largest correction, a labelled estimate; the place holds where the margin is
  above 1.
- lca(a, b): where a coupling between two subsystems lives, their lowest common ancestor on both axes; a coupling
  whose ancestor is the Core Theory alone (classical with quantum) is not derivable from a stepped theory and is
  flagged so (QM/MM couples them by an approximation: Warshel and Levitt, J. Mol. Biol. 103, 227, 1976).
- STATE_MAPS: for an edge a subsystem may cross mid-run, the stated map of its state, so a runtime can hand it up or
  down (milestone A4): the action's (q, p) carry over, and the velocities are derived.

Standard library and mathematics/ only, with the sibling tree.
"""

import math

from physics.theories import tree

TIER = (19, "")  # the grid spans the ladder, as the tree does

BOLTZMANN = 1.380649e-23  # J/K, exact (SI 2019)

PARTICLES, CONTINUUM, LUMPED = "particles", "continuum", "lumped"
GRAINS = (PARTICLES, CONTINUUM, LUMPED)  # fine to coarse
GRAIN_NAMES = {PARTICLES: "particles", CONTINUUM: "a continuum", LUMPED: "a lumped body in equilibrium"}


def _relaxation(state):
    """tau/t: the body's internal relaxation time over the time of the process."""
    tau, t = state.get("relaxation"), state.get("time")
    if tau is None or t is None or t == 0.0:
        return None
    return abs(tau) / abs(t)


RELAXATION = tree.Parameter("tau/t", "tau/t", "the internal relaxation time (L^2/alpha for heat) over the time of the "
                            "process", _relaxation, 1.0)

# the coarse axis's edges: (finer, coarser) -> the terms the coarser grain drops
COARSE_EDGES = {
    (PARTICLES, CONTINUUM): (
        tree.Term(tree.KNUDSEN, 2, 1.0, False, "the Burnett terms of the Chapman-Enskog expansion, of order Kn^2", None,
                  "Chapman and Cowling, The Mathematical Theory of Non-uniform Gases (3rd ed., 1970), chapter 15"),
        tree.Term(tree.FLUCTUATION, 1, 1.0, False, "a cell's fluctuation, 1/sqrt(N) of an extensive quantity", None,
                  "Landau and Lifshitz, Statistical Physics, Part 1 (3rd ed., 1980), section 2"),
    ),
    (CONTINUUM, LUMPED): (
        tree.Term(RELAXATION, 1, 1.0, False, "the body's internal gradients: its temperature not one number while "
                  "heat spreads through it", None, "Incropera and DeWitt, Fundamentals of Heat and Mass Transfer "
                  "(5th ed., 2002), section 5.1 (the lumped capacitance method)"),
    ),
}

# axis one's edges past the tree's own: a theory that is the limit of a second parent
EXTRA_EDGES = {
    (tree.NEWTONIAN, tree.SPECIAL): (
        tree.Term(tree.V_OVER_C, 2, 0.25, True, "the kinetic term's first relativistic correction m v^4/8c^2, "
                  "(v/c)^2/4 of 1/2 m v^2", "A0.1", "Landau and Lifshitz, The Classical Theory of Fields (4th ed., "
                  "1975), section 8 (the free particle's action)"),
    ),
}


def fundamental_edges():
    """{(child, parent): terms} of axis one: the tree's edges (thermodynamics aside, a grain of axis two) and the
    extra ones."""
    edges = {(k, n.parent): n.terms for k, n in tree.NODES.items()
             if n.parent is not None and k != tree.THERMODYNAMICS}
    edges.update(EXTRA_EDGES)
    return edges


EDGES = fundamental_edges()


def parents(node):
    """List of parent theory keys immediately above `node` on the fundamental-limits axis."""
    return [p for (c, p) in EDGES if c == node]


def ancestors(node):
    """The node and every theory above it on axis one."""
    seen, todo = [], [node]
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.append(n)
            todo.extend(parents(n))
    return seen


class Place:
    """A place on the grid: a theory of axis one and a grain of axis two."""

    __slots__ = ("theory", "grain")

    def __init__(self, theory, grain=PARTICLES):
        if theory not in tree.NODES or theory == tree.THERMODYNAMICS:
            raise KeyError(f"no theory {theory!r} on axis one; the theories are "
                           + ", ".join(k for k in tree.NODES if k != tree.THERMODYNAMICS))
        if grain not in GRAINS:
            raise KeyError(f"no grain {grain!r}; the grains are {', '.join(GRAINS)}")
        self.theory, self.grain = theory, grain

    def __eq__(self, other):
        return isinstance(other, Place) and (self.theory, self.grain) == (other.theory, other.grain)

    def __hash__(self):
        return hash((self.theory, self.grain))

    def __repr__(self):
        return f"Place({self.theory!r}, {self.grain!r})"

    def name(self):
        return f"{tree.SHORT[self.theory]}, {GRAIN_NAMES[self.grain]}"


class Bound:
    """One term of a place's domain at a state: the edge, the term, the parameter's value (None: not read), its
    correction and the margin, the precision share over the correction (above 1 inside the domain)."""

    __slots__ = ("edge", "term", "value", "correction", "margin")

    def __init__(self, edge, term, value, share):
        self.edge, self.term, self.value = edge, term, value
        self.correction = None if value is None else term.correction(value)
        broken = value is not None and value >= term.parameter.radius
        if value is None:
            self.margin = math.inf
        elif broken:
            self.margin = 0.0  # A19.7: past the radius of its expansion the term corrects nothing
        else:
            self.margin = math.inf if self.correction == 0.0 else share / self.correction


class Domain:
    """The domain of validity of a place: every term of every edge above it on both axes. A state is a dict of
    readings (tree's module docstring, and "relaxation", s); `share` is the run's precision as a share of the quantity
    the subsystem resolves (its position's precision over the motion's extent, say)."""

    __slots__ = ("place", "terms")

    def __init__(self, place):
        self.place = place
        terms = []
        for child in ancestors(place.theory):
            for (c, p), ts in EDGES.items():
                if c == child:
                    terms.extend(((c, p), t) for t in ts)
        for t in tree.NODES[place.theory].idealizations:
            terms.append(((place.theory, None), t))
        grain = GRAINS.index(place.grain)
        for k in range(grain):
            terms.extend(((GRAINS[k], GRAINS[k + 1]), t) for t in COARSE_EDGES[(GRAINS[k], GRAINS[k + 1])])
        self.terms = tuple(terms)

    def bounds(self, state, share):
        return [Bound(edge, term, term.parameter.of(state), share) for edge, term in self.terms]

    def margin(self, state, share):
        """(margin, the binding Bound or None): the least margin over the terms read at the state."""
        read = [b for b in self.bounds(state, share) if b.value is not None]
        if not read:
            return math.inf, None
        worst = min(read, key=lambda b: b.margin)
        return worst.margin, worst

    def holds(self, state, share):
        return self.margin(state, share)[0] > 1.0


def domain(place):
    """Construct the `Domain` of validity for a `(theory, grain)` grid `Place`."""
    return Domain(place)


def lca(a, b):
    """The place of a coupling between subsystems at places a and b: the lowest theory above both on axis one (the
    one of least rank among their common ancestors, the Core Theory last) and the finer of their grains."""
    common = [n for n in ancestors(a.theory) if n in ancestors(b.theory)]
    lowest = [n for n in common if not any(n != m and n in ancestors(m) for m in common)]
    theory = min(lowest, key=lambda n: (tree.NODES[n].rank or math.inf) if n != tree.CORE else math.inf)
    return Place(theory, GRAINS[min(GRAINS.index(a.grain), GRAINS.index(b.grain))])


QUANTUM_BRANCH = (tree.QUANTUM_MECHANICS,)


class Coupling:
    """A coupling between two subsystems: its kind (dissipation, contact, a field), the subsystems, the place it lives
    at, and whether that place derives it (False for classical with quantum, an approximation with its own model
    error), with the reason."""

    __slots__ = ("kind", "label", "between", "place", "derivable", "note")

    def __init__(self, kind, label, between, places):
        self.kind, self.label, self.between = kind, label, tuple(between)
        a, b = places
        self.place = lca(a, b)
        quantum = [p.theory in QUANTUM_BRANCH for p in places]
        if any(quantum) and not all(quantum):
            self.derivable = False
            self.note = ("not derivable: classical with quantum meet only at the Core Theory, which is stated, not "
                         "stepped; an approximation (QM/MM, Warshel and Levitt 1976) with its own model error")
        elif self.place.theory == tree.CORE:
            self.derivable = False
            self.note = "not derivable: the only common theory is the Core Theory, stated, not stepped"
        else:
            self.derivable = True
            self.note = f"in {self.place.name()}"

    def __repr__(self):
        return f"Coupling({self.kind!r}, {self.between}, {self.place!r})"


# The maps of a subsystem's state across an edge, for a runtime that hands it over mid-run (milestone A4). The rule:
# the action's phase-space point (q, p) carries over, and the velocities are derived by the new theory's Legendre
# transform. The canonical momentum is continuous at the crossing: under one force both theories obey dp/dt = F
# (Hamilton's equation, p = F t from rest in each), so p is one quantity in both, while v = dH/dp is the theory's own.
# Keeping v instead would make p jump by gamma. Each map is the map in words and a function of a state dict ("mass",
# kg; "momentum", kg m/s, a list) giving the readings of the theory it goes to.
def _to_special(state):
    """v = p / sqrt(m^2 + |p|^2/c^2), the inverse of p = gamma m v (Landau and Lifshitz, Fields, section 9)."""
    p, m = state["momentum"], state["mass"]
    light = state.get("light", tree.C)  # the world's own c, where a program sets it
    scale = math.sqrt(m * m + sum(c * c for c in p) / (light * light))
    return dict(state, velocity=[c / scale for c in p], gamma=scale / m)


def _to_newtonian(state):
    return dict(state, velocity=[c / state["mass"] for c in state["momentum"]], gamma=1.0)


def _to_post_newtonian(state):
    """For a free particle alone: p = m v (1 + v^2/2c^2) inverted to first order, v = p/m (1 - p^2/(2 m^2 c^2)); a
    particle in gravitation has the velocity terms of the pairs too, and the runtime solves p = dL/dv by Newton's
    method (simulation/action_world.py, decision S2)."""
    p, m = state["momentum"], state["mass"]
    square = sum(c * c for c in p) / (m * m * state.get("light", tree.C) ** 2)
    return dict(state, velocity=[c / m * (1.0 - 0.5 * square) for c in p], gamma=1.0 + 0.5 * square)


STATE_MAPS = {
    (tree.NEWTONIAN, tree.SPECIAL): ("q and p carry over; v = p/sqrt(m^2 + p^2/c^2)", _to_special),
    (tree.SPECIAL, tree.NEWTONIAN): ("q and p carry over; v = p/m", _to_newtonian),
    (tree.NEWTONIAN, tree.POST_NEWTONIAN): ("q and p carry over; v solves p = dL_1PN/dv (Newton's method)",
                                            _to_post_newtonian),
    (tree.POST_NEWTONIAN, tree.NEWTONIAN): ("q and p carry over; v = p/m", _to_newtonian),
}


def particles_of_a_solid(heat_capacity):
    """N, the number of atoms of a solid of heat capacity C (J/K) by Dulong and Petit's C = 3 N k_B, an estimate that
    holds above the Debye temperature (Kittel, Introduction to Solid State Physics, 8th ed., 2005, chapter 5)."""
    return heat_capacity / (3.0 * BOLTZMANN)
