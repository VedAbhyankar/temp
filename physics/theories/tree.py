"""The tree of theories as data: the Core Theory at the root, each other node a theory reached from its parent by a
limit, and walk(node, states), which climbs from a node to the root over a run's states.

A node holds its action, as text, and the modules that step it where the engine implements it; the root is only
stated. An edge from a node to its parent holds its terms: each a small parameter computed from a run's state,
the power and coefficient with which it enters the first omitted term, that term in words, the registry id that
states the expansion, and a source. A node may also hold idealizations, terms of its own with the same form (a source
held still, a uniform field), which the walk reads at its first step.

A state is a dict of plain readings in SI units, each optional: "speed" (m/s), "potential" (|U|/m, J/kg: the
potential energy per unit mass, G M / r for gravity), "mass" (kg), "source_mass" (kg), "height" and "radius" (m, a
body's height above a planet's surface and the planet's radius), "time" (s, since the start), "extent" (m, the size of
the motion over the run), "sound_speed" (m/s), "particles" (a count), "free_path" and "size" (m). A parameter whose
readings a state lacks is not read there. The parameters and corrections are labelled estimates in binary64 at the
readings' nominal values; they are no proven ranges: they judge the regime, and the run's own ranges stay proven.

The refusal rule is the model error's (docs/guides/data.md, item 72): a truncated theory is refused only where its
expansion breaks down, where its successive terms stop decreasing. Each parameter carries the value at which that
happens, the radius of its expansion: v/c at 1 (the series of the Lorentz factor), Phi/c^2 at 1/2 (A15a.1, where
1 + 2 Phi/c^2 reaches zero), the others at 1, where the omitted term is as large as the term it corrects. Below the
radius the walk reports the leading correction; at or past it the walk refuses (A19.7).

Standard library and mathematics/ only.
"""


import math

from mathematics.core.enforcement import enforce

TIER = (19, "")  # the tree spans the ladder

C = 299792458.0  # m/s, exact (SI 2019)
PLANCK_H = 6.62607015e-34  # J s, exact (SI 2019)
HBAR = PLANCK_H / (2.0 * math.pi)  # J s, from the exact h (binary64, a relative rounding of 2^-52)


class RegimeError(ValueError):
    """A limit refused: its small parameter lies at or past the radius of its expansion (A19.7)."""


class Parameter:
    """A small parameter: its symbol, what it measures, the function of a state that computes it (None where the
    state lacks a reading), and the radius of its expansion."""

    __slots__ = ("key", "symbol", "meaning", "of", "radius")

    def __init__(self, key, symbol, meaning, of, radius):
        self.key, self.symbol, self.meaning, self.of, self.radius = key, symbol, meaning, of, radius

    def __repr__(self):
        return f"Parameter({self.symbol!r})"


def _ratio(top, bottom):
    def of(state):
        a, b = state.get(top), state.get(bottom)
        if a is None or b is None or b == 0.0:
            return None
        return abs(a) / abs(b)
    return of


def _per_c2(state):
    u, c = state.get("potential"), state.get("light", C)  # "light": the world's own c, where a program sets it
    return None if u is None else abs(u) / (c * c)


def _spread(state):
    """hbar t / (m L^2): a wave packet as wide as the motion's extent L spreads by hbar t / (2 m L) in a time t
    (Feynman and Hibbs 1965, equation 3-6 and problem 3-1), so the classical path holds while this stays small."""
    t, m, size = state.get("time"), state.get("mass"), state.get("extent")
    if t is None or m is None or size is None or m == 0.0 or size == 0.0:
        return None
    return state.get("hbar", HBAR) * abs(t) / (abs(m) * size * size)  # "hbar": the world's own, where bent


def _fluctuation(state):
    n = state.get("particles")
    return None if n is None or n <= 0 else 1.0 / math.sqrt(n)


def _over_c(state):
    v = state.get("speed")
    return None if v is None else abs(v) / state.get("light", C)


V_OVER_C = Parameter("v/c", "v/c", "the speed over the speed of light", _over_c, 1.0)
PHI_OVER_C2 = Parameter("Phi/c^2", "|U|/(m c^2)", "the potential energy per unit mass over c^2 (G M/(r c^2) for "
                        "gravity): the binding energy over the rest energy", _per_c2, 0.5)
QUANTUM = Parameter("hbar/S", "hbar t/(m L^2)", "hbar over the action m L^2/t of the motion: a wave packet's spread "
                    "over the run, over the motion's extent", _spread, 1.0)
MASS_RATIO = Parameter("m/M", "m/M", "the body's mass over the source's", _ratio("mass", "source_mass"), 1.0)
HEIGHT = Parameter("h/R", "h/R", "the height over the planet's radius", _ratio("height", "radius"), 1.0)
SOUND = Parameter("v/c_s", "v/c_s", "the speed over the speed of sound in the body", _ratio("speed", "sound_speed"),
                  1.0)
FLUCTUATION = Parameter("1/sqrt(N)", "1/sqrt(N)", "one over the root of the number of particles: the relative "
                        "fluctuation of an extensive quantity", _fluctuation, 1.0)
KNUDSEN = Parameter("Kn", "Kn", "the mean free path over the size of the system (Knudsen's number)",
                    _ratio("free_path", "size"), 1.0)
PARAMETERS = (V_OVER_C, PHI_OVER_C2, QUANTUM, MASS_RATIO, HEIGHT, SOUND, FLUCTUATION, KNUDSEN)


class Term:
    """A small parameter as it enters an edge: the first omitted term is coefficient * parameter^power of the term
    it corrects; exact says whether the coefficient is computed (True) or an order of magnitude (False)."""

    __slots__ = ("parameter", "power", "coefficient", "exact", "omitted", "assumption", "source")

    def __init__(self, parameter, power, coefficient, exact, omitted, assumption, source):
        self.parameter, self.power, self.coefficient, self.exact = parameter, power, coefficient, exact
        self.omitted, self.assumption, self.source = omitted, assumption, source

    def correction(self, value):
        """The leading correction's share at a parameter's value, a labelled estimate."""
        return self.coefficient * value ** self.power


class Node:
    """A theory: its key, name, action (text), the modules that step it (empty for the root, which is only stated), its
    parent, the kind of the limit from the parent, the terms of that edge, its idealizations and its cost rank
    (lower is cheaper to step; infer tries the cheapest first)."""

    __slots__ = ("key", "name", "action", "stepped_by", "parent", "limit", "terms", "idealizations", "rank", "tiers")

    def __init__(self, key, name, action, stepped_by, parent, limit, terms, idealizations=(), rank=0, tiers=""):
        self.key, self.name, self.action, self.stepped_by = key, name, action, tuple(stepped_by)
        self.parent, self.limit, self.terms = parent, limit, tuple(terms)
        self.idealizations, self.rank, self.tiers = tuple(idealizations), rank, tiers

    def __repr__(self):
        return f"Node({self.key!r})"


# ---- the sources (the spec's Literature Map where it reaches, standard texts past it) ----------------------------

_LL_FIELDS = "Landau and Lifshitz, The Classical Theory of Fields (4th ed., 1975)"
_FEYNMAN_HIBBS = "Feynman and Hibbs, Quantum Mechanics and Path Integrals (1965)"
_BLANCHET = "Blanchet, Gravitational radiation from post-Newtonian sources, Living Reviews in Relativity 17, 2 (2014)"
_SUSSKIND_CFT = "Susskind, The Theoretical Minimum: Classical Field Theory (Stanford, 2012)"

CORE = "core"
FIELDS = "classical_fields"
POST_NEWTONIAN = "post_newtonian"
NEWTONIAN = "newtonian"
RIGID = "rigid"
SPECIAL = "special_relativistic"
QUANTUM_MECHANICS = "quantum_mechanics"
THERMODYNAMICS = "thermodynamics"

NODES = {
    CORE: Node(
        CORE, "the Core Theory (the Standard Model with general relativity as an effective field theory)",
        "S = ∫ d⁴x √−g [R/16πG − ¼ F_μν F^μν + ψ̄ i D̸ ψ + |D φ|² − V(φ) + (ψ̄ y ψ φ + h.c.)], evaluated by the path "
        "integral Z = ∫ Dφ exp(i S/ħ)",
        (), None, "", (), rank=6, tiers="17d, 15a-15d"),
    FIELDS: Node(
        FIELDS, "classical field theory (Maxwell's electromagnetism and general relativity)",
        "S = ∫ d⁴x √−g [R/16πG − (1/4μ₀) F_μν F^μν] − Σ m c ∫ ds − Σ q ∫ A_μ dx^μ, made stationary",
        ("physics.relativity.general", "physics.electromagnetism.fields_that_move"), CORE,
        "the classical limit ħ → 0: the path integral is dominated by the stationary path",
        (Term(QUANTUM, 1, 0.5, True, "the quantum spread of the path, ħ t/(2 m L) over L; with it Ehrenfest's "
              "correction <F(x)> − F(<x>) ≈ σ² F''/2", None,
              f"{_FEYNMAN_HIBBS}, section 2-3 (the classical limit) and problem 3-1 (the spreading packet); "
              "Ehrenfest, Z. Phys. 45, 455 (1927)"),),
        rank=5, tiers="11a-11d, 15a-15d"),
    POST_NEWTONIAN: Node(
        POST_NEWTONIAN, "post-Newtonian gravity (Einstein, Infeld and Hoffmann)",
        "L = Σ ½ m v² + Σ m v⁴/8c² + Σ_{a<b} (G m_a m_b / r_ab)[1 + (3(v_a² + v_b²) − 7 v_a·v_b − (v_a·n)(v_b·n))/2c² "
        "− G(m_a + m_b)/(2 r_ab c²)]",
        ("physics.relativity.general.perihelion",), FIELDS,
        "the weak field and slow motion of general relativity, expanded in 1/c²",
        (Term(PHI_OVER_C2, 2, 1.0, False, "the second post-Newtonian terms, of order (G M/r c²)²", "A15a.1",
              f"{_BLANCHET}, sections 1.2 and 7"),
         Term(V_OVER_C, 4, 1.0, False, "the second post-Newtonian terms, of order (v/c)⁴; radiation reaction at "
              "(v/c)⁵", "A0.1", f"{_BLANCHET}, sections 1.2 and 7")),
        rank=2, tiers="15a, 15b"),
    NEWTONIAN: Node(
        NEWTONIAN, "Newtonian gravity and particle mechanics",
        "S = ∫ dt [Σ ½ m v² + Σ_{a<b} G m_a m_b / r_ab − U_ext], made stationary (Hamilton's principle)",
        ("physics.kinematics", "physics.dynamics", "physics.gravitation", "physics.analytical.lagrangian"),
        POST_NEWTONIAN, "slow motion and a weak field: the first order in 1/c² dropped",
        (Term(V_OVER_C, 2, 0.25, True, "the kinetic term's first relativistic correction m v⁴/8c², (v/c)²/4 of "
              "½ m v²", "A0.1", f"{_LL_FIELDS}, section 8 (the free particle's action) and section 106 (the "
              "Lagrangian to second order)"),
         Term(PHI_OVER_C2, 1, 1.0, False, "the first post-Newtonian terms of the potential, of order G M/(r c²) "
              "of it", "A15a.1", f"{_LL_FIELDS}, section 106; Weinberg, Gravitation and Cosmology (1972), "
              "chapter 9")),
        (Term(MASS_RATIO, 1, 1.0, True, "the source's recoil: the reduced mass m/(1 + m/M) in place of m", None,
              "Goldstein, Poole and Safko, Classical Mechanics (3rd ed., 2002), section 3.1"),
         Term(HEIGHT, 1, 2.0, True, "the field's fall with height, 2 h/R of g (G M/(R + h)² expanded)", "A5.21",
              "Lewin, MIT 8.01 (Fall 1999), lecture 14 (orbits, the pull of a planet); simulation/mechanics/uniform_field.py")),
        rank=1, tiers="0-5, 9, 10"),
    RIGID: Node(
        RIGID, "rigid bodies and contact",
        "S = ∫ dt [½ M v² + ½ ω·I ω − U] with holonomic constraints and g(q) ≥ 0; an impact law at contact",
        ("physics.rotation", "physics.collision", "physics.constraints"), NEWTONIAN,
        "an idealization: a body's parts held at fixed distances, so a push crosses it at once",
        (Term(SOUND, 1, 1.0, False, "the body's elastic waves: a push takes L/c_s to cross it", "A6.14",
              "Timoshenko and Goodier, Theory of Elasticity (3rd ed., 1970), chapter 15 (the propagation of waves "
              "in elastic solid media)"),),
        rank=0, tiers="6-8"),
    SPECIAL: Node(
        SPECIAL, "special-relativistic mechanics",
        "S = −Σ m c² ∫ dt √(1 − v²/c²) − Σ q ∫ (φ − v·A) dt",
        ("physics.relativity.special",), FIELDS,
        "gravity switched off: G M/(r c²) → 0, flat spacetime",
        (Term(PHI_OVER_C2, 1, 1.0, False, "gravity's first effect, a clock's rate and a ruler's length changed by "
              "Φ/c²", "A15a.1", "Carroll, Spacetime and Geometry (2004), section 4.1 (the Newtonian limit)"),),
        rank=3, tiers="13b"),
    QUANTUM_MECHANICS: Node(
        QUANTUM_MECHANICS, "nonrelativistic quantum mechanics",
        "S = ∫ dt d³x ψ* (i ħ ∂_t + ħ²∇²/2m − V) ψ; equivalently the path integral over paths of ∫ (½ m v² − V) dt",
        ("physics.quantum.waves", "physics.quantum.atom"), CORE,
        "slow motion at a fixed number of particles: energies far below m c²",
        (Term(V_OVER_C, 2, 1.0, False, "the Pauli terms of the Dirac equation: fine structure, of order (v/c)² of "
              "the energy", None, "Sakurai, Advanced Quantum Mechanics (1967), section 3-3 (the nonrelativistic "
              "approximation)"),),
        rank=4, tiers="14a-14e"),
    THERMODYNAMICS: Node(
        THERMODYNAMICS, "thermodynamics",
        "no action: equilibrium makes F = −k T ln Z least (or S = k ln Ω greatest); coarse-grained from the "
        "particles' mechanics",
        ("physics.thermodynamics",), NEWTONIAN,
        "coarse-graining: many particles, each region near equilibrium",
        (Term(FLUCTUATION, 1, 1.0, False, "the fluctuation of an extensive quantity, 1/√N of it", None,
              "Landau and Lifshitz, Statistical Physics, Part 1 (3rd ed., 1980), section 2"),
         Term(KNUDSEN, 2, 1.0, False, "the Burnett terms of the Chapman-Enskog expansion, of order Kn²", None,
              "Chapman and Cowling, The Mathematical Theory of Non-uniform Gases (3rd ed., 1970), chapter 15")),
        rank=0, tiers="12"),
}

GAPS = (
    ("neutrino masses", "the oscillations of solar and atmospheric neutrinos need masses the Standard Model's "
     "renormalizable action does not hold", "Particle Data Group, Review of Particle Physics (2024), review 14"),
    ("dark matter", "the rotation of galaxies and the acoustic peaks of the microwave background need matter that "
     "no field of the Core Theory supplies", "Particle Data Group (2024), review 27 (dark matter)"),
    ("the matter-antimatter asymmetry", "the baryon-to-photon ratio 6.1e-10 is larger than the Standard Model's CP "
     "violation can make", "Particle Data Group (2024), review 24 (big-bang nucleosynthesis); Sakharov, JETP Lett. "
     "5, 24 (1967)"),
    ("dark energy as a constant", "the cosmological constant enters the action as a parameter, Λ/8πG, with no "
     "explanation of its size", "Weinberg, Rev. Mod. Phys. 61, 1 (1989)"),
)

# ---- the edges of the ideal parts (decision I2 of docs/project/plans/action_language.md) ---------------------------
#
# An ideal part (worlds/parts/ideal/) is a part of the rigid node: a constraint in place of a body's elastic resolution.
# Each of its edges joins the rigid node to the Newtonian one, and its `idealization` row writes the small parameter
# as an expression of the run. The run states the value under "ideal.KEY"; a part that is not in the world is not read.


def _ideal(key):
    def of(state):
        v = state.get("ideal." + key)
        return None if v is None else abs(v)
    return of


_MORIN = "Morin, Introduction to Classical Mechanics (Cambridge, 2008), chapter 3 (strings, pulleys and planes)"


def _ideal_term(key, symbol, meaning, power, coefficient, exact, omitted, source):
    return Term(Parameter("ideal." + key, symbol, meaning, _ideal(key), 1.0), power, coefficient, exact, omitted,
                "A19.7", source)


IDEAL = {
    "string_mass": _ideal_term(
        "string_mass", "m_s/m", "the string's mass over the mass it moves", 1, 1.0, False,
        "the string's own inertia and weight, a share m_s/m of the load's", _MORIN),
    "string_stretch": _ideal_term(
        "string_stretch", "sqrt(m/k)/t", "the time the string takes to stretch under the load, sqrt(m/k), over the "
        "motion's time", 2, 1.0, False, "the string's stretch T/(k L), the square of the ratio of the times, with "
        "the waves along it", "French, Vibrations and Waves (1971), chapter 6 (the continuous string)"),
    "pulley_inertia": _ideal_term(
        "pulley_inertia", "I/(m r^2)", "the wheel's moment of inertia over the moving mass times r^2", 1, 1.0, True,
        "the wheel's turning energy 1/2 I (v/r)^2, a share I/(m r^2) of the moving mass", _MORIN),
    "friction": _ideal_term(
        "friction", "mu cot(theta)", "Coulomb's coefficient over the slope's tangent", 1, 1.0, True,
        "Coulomb's friction mu N, a share mu cot(theta) of the pull along the slope",
        "Pfeiffer and Glocker, Multibody Dynamics with Unilateral Contacts (1996), chapter 7; " + _MORIN),
    "sound": _ideal_term(
        "sound", "v/c_s", "the speed over the speed of sound in the body", 1, 1.0, False,
        "the body's elastic waves: a push takes L/c_s to cross it",
        "Timoshenko and Goodier, Theory of Elasticity (3rd ed., 1970), chapter 15"),
    "spring_mass": _ideal_term(
        "spring_mass", "m_s/m", "the spring's mass over the load's", 1, 1.0 / 6.0, True,
        "the spring's own inertia: the frequency falls by m_s/(6 m), Rayleigh's third of the spring's mass",
        "Rayleigh, The Theory of Sound, vol. 1 (2nd ed., 1894)"),
    "spring_cubic": _ideal_term(
        "spring_cubic", "k3 A^2/k", "the cubic stiffness times the amplitude squared over the linear stiffness", 1,
        3.0 / 8.0, True, "the spring's nonlinearity: the frequency moves by 3 k3 A^2/(8 k)",
        "Landau and Lifshitz, Mechanics (3rd ed., 1976), section 28 (anharmonic oscillations)"),
    "chain_links": _ideal_term(
        "chain_links", "1/N", "one over the number of links", 1, 1.0, False,
        "the links' finite size: a link leaves the edge whole, and its impacts take energy",
        "Wong and Yasui, Falling chains, Am. J. Phys. 74, 490 (2006)"),
}


def judge_ideal(states):
    """Decision I2: each ideal part's edge (rigid to Newtonian) that the states read, as a Step."""
    states = list(states)
    out = []
    for term in IDEAL.values():
        values = [v for v in (term.parameter.of(s) for s in states) if v is not None]
        if values:
            out.append(Step(RIGID, NEWTONIAN, term, max(values)))
    return out


ORDER = tuple(sorted((k for k in NODES if NODES[k].rank), key=lambda k: NODES[k].rank))  # the stepping chain
NAMES = {"newtonian": NEWTONIAN, "post-newtonian": POST_NEWTONIAN, "post_newtonian": POST_NEWTONIAN,
         "special": SPECIAL, "special-relativistic": SPECIAL, "relativistic": SPECIAL, "quantum": QUANTUM_MECHANICS,
         "fields": FIELDS, "general": FIELDS, "core": CORE, "rigid": RIGID, "thermodynamics": THERMODYNAMICS}


SHORT = {CORE: "the Core Theory", FIELDS: "classical fields", POST_NEWTONIAN: "post-Newtonian",
         NEWTONIAN: "Newtonian", RIGID: "rigid bodies", SPECIAL: "special-relativistic",
         QUANTUM_MECHANICS: "quantum mechanics", THERMODYNAMICS: "thermodynamics"}


def path(node):
    """The nodes from `node` up to the root, `node` first."""
    chain = [node]
    while NODES[chain[-1]].parent is not None:
        chain.append(NODES[chain[-1]].parent)
    return chain


class Step:
    """One term read over a run: the edge (child, parent) or the idealization's node, the term, the parameter's
    largest value over the states (None where no state read it), its share as a correction, and whether the
    expansion breaks down there."""

    __slots__ = ("child", "parent", "term", "largest", "correction", "breaks")

    def __init__(self, child, parent, term, largest):
        self.child, self.parent, self.term, self.largest = child, parent, term, largest
        self.correction = None if largest is None else term.correction(largest)
        self.breaks = largest is not None and largest >= term.parameter.radius

    def line(self):
        p = self.term.parameter
        where = f"{SHORT[self.child]} to {SHORT[self.parent]}" if self.parent else f"{SHORT[self.child]}, idealized"
        if self.largest is None:
            return f"{where}: {p.symbol} not read (the run holds no reading of it)"
        size = "" if self.term.exact else "of order "
        verdict = (f"past the radius {p.radius:g} of its expansion: refused" if self.breaks else
                   f"its correction {size}{self.correction:.2g} ({self.term.omitted})")
        return f"{where}: {p.symbol} at most {self.largest:.3g}; {verdict}"


def judge(node, states):
    """Every term from `node` to the root, its idealizations first, read over `states`: a list of Step."""
    states = list(states)

    def largest(term):
        values = [v for v in (term.parameter.of(s) for s in states) if v is not None]
        return max(values) if values else None

    steps = [Step(node, None, t, largest(t)) for t in NODES[node].idealizations]
    for child in path(node)[:-1]:
        steps.extend(Step(child, NODES[child].parent, t, largest(t)) for t in NODES[child].terms)
    return steps


def walk(node, states):
    """judge(node, states), refusing where a parameter is at or past the radius of its expansion (A19.7)."""
    if node not in NODES:
        raise KeyError(f"no theory {node!r} in the tree; the nodes are {', '.join(NODES)}")
    steps = judge(node, states)
    for step in steps:
        p = step.term.parameter
        why = "" if not step.breaks else (
            f"{NODES[step.child].name}: {p.symbol} reaches {step.largest:.3g} over the run, at or past "
            f"{p.radius:g}, where the expansion in it breaks down ({p.meaning}; "
            f"{step.term.assumption or 'no registry id'}; {step.term.source})")
        # A19.7: a limit holds only below the radius of its expansion, where its terms still decrease
        enforce("A19.7", step.breaks is False, why, RegimeError)
    return steps
