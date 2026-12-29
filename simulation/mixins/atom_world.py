"""The Scene's hydrogen-like atoms and the world's own fine-structure constant (Tier 16b, A16b.4, A16b.5).

An atom is a nucleus of charge Z with one electron, at rest; its readings are its levels: Dirac's, solved numerically
from the radial Dirac equation in the nucleus's Coulomb potential (physics/quantum/fine_structure/radial_dirac.py: an
eigenvalue search for any potential and any kappa), with Dirac's closed form for a point nucleus and Bohr's beside them
as checks (physics/quantum/fine_structure/atom.py), in units of the electron's rest energy and in eV, the fine-structure doublet
of n = 2 beside its leading term, the ground state's E / m c^2, and the tree's edge from quantum mechanics to the Core
Theory, (v/c)^2 = (Z alpha)^2 for the ground state's electron (physics/theories/tree.py, V_OVER_C). A level past
Z alpha = j + 1/2 is refused (A16b.5), and the reading names the refusal. ladder_at(z, alpha) reads the same at any
alpha, for a film that sweeps it.

Derivation: docs/notes/tier_notes/tier16b.md.
"""

from mathematics.core.enforcement import PRECONDITION, enforce
from mathematics.core.quantity import DIMENSIONLESS, require
import functools
import math

from physics.quantum.fine_structure import atom, radial_dirac
from physics.theories import tree

ELECTRON_REST_EV = 510998.95000  # m_e c^2, eV, CODATA 2018 (u = 0.000 15 eV); the scale only, the levels are ratios


MEASURED_ALPHA = atom.MEASURED_ALPHA


def doublet(z, alpha):
    """(Dirac's n = 2 doublet, its leading term (Z alpha)^4 / 32), each over m c^2 (A16b.5): the closed form."""
    return atom.splitting(2, z, alpha), atom.splitting_leading(2, z, alpha)


def solved_level(n, j, z, alpha, l=None):
    """(E_nj - m c^2) / m c^2 from the radial Dirac equation in the Coulomb potential -Z alpha / r, solved numerically
    (radial_dirac.level): kappa from l and j (l = j - 1/2 where not given), the level n - |kappa| (one less for kappa >
    0) of that kappa; None where the solver refuses it (A16b.5: no regular solution at the origin past Z alpha =
    |kappa|)."""
    l = int(round(j - 0.5)) if l is None else l
    kappa = radial_dirac.kappa_of(l, j)
    index = n - abs(kappa) - (1 if kappa > 0 else 0)
    if index < 0:
        raise ValueError(f"no level n = {n}, l = {l}, j = {j} (A16b.2)")
    try:
        return radial_dirac.level(radial_dirac.coulomb(z * atom.checked_alpha(alpha)), kappa, index)
    except ArithmeticError:  # A16b.5: refused by the solver
        return None


@functools.lru_cache(maxsize=4096)
def ladder_at(z, alpha, n_max=3):
    """The reading of a hydrogen-like atom of charge z at this alpha: a dict of plain numbers (A16b.4, A16b.5). Each
    level's "dirac" is solved numerically (solved_level); "closed" is Dirac's formula for a point nucleus, the check,
    and "bohr" Schrodinger's. The doublet 2p3/2 - 2p1/2 is solved from kappa = -2 and kappa = +1."""
    za = z * alpha
    edge = tree.V_OVER_C.of({"speed": za, "light": 1.0})
    levels = []
    for n, j, b, closed in atom.ladder(z, alpha, n_max):
        levels.append({"n": n, "j": j, "bohr": b, "closed": closed, "dirac": solved_level(n, j, z, alpha)})
    out = {"z": z, "alpha": alpha, "z_alpha": za, "edge": edge, "correction": edge * edge, "levels": levels,
           "rest_ev": ELECTRON_REST_EV}
    ground = levels[0]["dirac"]
    out["ground"] = None if ground is None else 1.0 + ground
    out["refused"] = None
    if ground is None:
        try:
            atom.ground_over_rest(z, alpha)
            out["refused"] = f"the solver refuses the 1s level at Z alpha = {za:.6g} (A16b.5)"
        except ArithmeticError as failure:  # A16b.5: past Z alpha = 1 the point nucleus has no 1s level
            out["refused"] = str(failure)
    try:
        out["ground_closed"] = atom.ground_over_rest(z, alpha)
    except ArithmeticError:  # A16b.5
        out["ground_closed"] = None
    out["splitting"] = out["splitting_closed"] = out["splitting_leading"] = None
    if n_max >= 2:
        upper, lower = solved_level(2, 1.5, z, alpha, l=1), solved_level(2, 0.5, z, alpha, l=1)
        if upper is not None and lower is not None:
            out["splitting"] = upper - lower
        try:
            out["splitting_closed"] = atom.splitting(2, z, alpha)
            out["splitting_leading"] = atom.splitting_leading(2, z, alpha)
        except ArithmeticError:  # A16b.5
            pass
    return out


PROTON_RMS_RADIUS_FM = 0.8414  # fm, CODATA 2018, u = 0.0019 fm
REDUCED_COMPTON_FM = 386.15926796  # fm, hbar / (m_e c), CODATA 2018 (u = 0.000 000 12 fm)


def finite_nucleus_dive(rms_radius_fm=PROTON_RMS_RADIUS_FM):
    """(Z alpha where the 1s level of a uniformly charged sphere of this rms radius reaches E = -m c^2, E(1s) / m c^2
    at Z alpha = 1): the same solver in another potential (radial_dirac.uniform_sphere, R = sqrt(5/3) r_rms), bisected
    on its own refusal of a supercritical level to 1e-9 (A16b.5)."""
    radius = math.sqrt(5.0 / 3.0) * rms_radius_fm / REDUCED_COMPTON_FM

    def dived(za):
        return radial_dirac.count(radial_dirac.uniform_sphere(za, radius), -1, radial_dirac.EPS_LOW,
                                  r_start=radius * 1e-3) > 0

    lo, hi = 1.0, 2.0
    while hi - lo > 1e-9:
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if dived(mid) else (mid, hi)
    at_one = 1.0 + radial_dirac.level(radial_dirac.uniform_sphere(1.0, radius), -1, 0, r_start=radius * 1e-3)
    return 0.5 * (lo + hi), at_one


class Atom:
    """Stationary hydrogen-like Dirac atom subsystem of nuclear charge Z and shell count `n_max` (A16b.4)."""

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
        enforce("A16b.4", charge >= 1 and 1 <= count <= 6, f"an atom has Z >= 1 and 1 to 6 shells read (got Z = "
                f"{charge}, {count})", ValueError, lift=PRECONDITION)  # A16b.4
        return self.add_system(Atom(self, name, charge, count))

    def atom_reading(self, name):
        system = self.system(name)
        if not isinstance(system, Atom):
            raise ValueError(f"{name!r} is not an atom")
        return system.reading()
