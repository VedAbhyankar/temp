"""The Scene's hydrogen-like atoms and the world's own fine-structure constant (Tier 16b, A16b.4, A16b.5).

An atom is a nucleus of charge Z with one electron, at rest; its readings are its levels: Bohr's and Dirac's
(physics/quantum/fine_structure/atom.py) in units of the electron's rest energy and in eV, the fine-structure doublet
of n = 2 beside its leading term, the ground state's E / m c^2, and the tree's edge from quantum mechanics to the Core
Theory, (v/c)^2 = (Z alpha)^2 for the ground state's electron (physics/theories/tree.py, V_OVER_C). A level past
Z alpha = j + 1/2 is refused (A16b.5), and the reading names the refusal. ladder_at(z, alpha) reads the same at any
alpha, for a film that sweeps it.

Derivation: docs/notes/tier_notes/tier16b.md.
"""

from mathematics.enforcement import PRECONDITION, enforce
from mathematics.quantity import DIMENSIONLESS, require
from physics.quantum.fine_structure import atom
from physics.theories import tree

ELECTRON_REST_EV = 510998.95000  # m_e c^2, eV, CODATA 2018 (u = 0.000 15 eV); the scale only, the levels are ratios


MEASURED_ALPHA = atom.MEASURED_ALPHA


def doublet(z, alpha):
    """(Dirac's n = 2 doublet, its leading term (Z alpha)^4 / 32), each over m c^2 (A16b.5)."""
    return atom.splitting(2, z, alpha), atom.splitting_leading(2, z, alpha)


def ladder_at(z, alpha, n_max=3):
    """The reading of a hydrogen-like atom of charge z at this alpha: a dict of plain numbers (A16b.4, A16b.5)."""
    za = z * alpha
    edge = tree.V_OVER_C.of({"speed": za, "light": 1.0})
    out = {"z": z, "alpha": alpha, "z_alpha": za, "edge": edge, "correction": edge * edge,
           "levels": [{"n": n, "j": j, "bohr": b, "dirac": d} for n, j, b, d in atom.ladder(z, alpha, n_max)],
           "rest_ev": ELECTRON_REST_EV}
    try:
        out["ground"] = atom.ground_over_rest(z, alpha)
        out["refused"] = None
    except ArithmeticError as failure:  # A16b.5: past Z alpha = 1 the point nucleus has no 1s level
        out["ground"], out["refused"] = None, str(failure)
    try:
        out["splitting"] = atom.splitting(2, z, alpha)
        out["splitting_leading"] = atom.splitting_leading(2, z, alpha)
    except ArithmeticError:  # A16b.5
        out["splitting"] = out["splitting_leading"] = None
    return out


class Atom:
    kind = "atom"

    def __init__(self, world, name, z, n_max):
        self.world, self.name, self.z, self.n_max = world, name, z, n_max

    def begin(self, time):
        pass

    def reset(self):
        pass

    def advance_to(self, time):
        pass  # an atom at rest in a stationary state: its levels do not change with the clock

    def reading(self):
        return ladder_at(self.z, self.world.alpha_value, self.n_max)


class AtomMixin:
    """The Scene's calls for its atoms and its own alpha (A16b.4)."""

    @property
    def alpha_value(self):
        """alpha of this world: the measured CODATA value (A16b.4), or the world's own where set_fine_structure bent it."""
        return getattr(self, "_own_alpha", atom.MEASURED_ALPHA)

    def set_fine_structure(self, alpha):
        """A "what if" universe with the fine-structure constant at alpha, chosen before a run; flagged (A16b.4)."""
        value = require(alpha, DIMENSIONLESS, "the fine-structure constant").value
        self._own_alpha = atom.checked_alpha(float(value))  # A16b.4

    def add_atom(self, name, z, levels=None):
        """A hydrogen-like atom of nuclear charge z with one electron at rest; its readings list n = 1 .. levels (3
        where not given) (A16b.4)."""
        charge = int(getattr(z, "value", z))
        count = 3 if levels is None else int(getattr(levels, "value", levels))
        enforce("A16b.4", charge >= 1 and 1 <= count <= 6, f"an atom has Z >= 1 and 1 to 6 shells read, not Z = "
                f"{charge}, {count}", ValueError, lift=PRECONDITION)  # A16b.4
        return self.add_system(Atom(self, name, charge, count))

    def atom_reading(self, name):
        system = self.system(name)
        if not isinstance(system, Atom):
            raise ValueError(f"{name!r} is not an atom")
        return system.reading()
