"""A closed box: a sheet of charge carriers and the field between perfectly conducting walls,
each holding energy, the two computed apart and their sum kept within a proven range (A11.88).

The carriers, a charge q and a mass mu per square metre of a sheet on a line's grid (per metre
of a line across a plane's), sit on one node of E's component along which they move. They move
along their own sheet, so the charge stays where it is and Gauss's law is kept; a neutral
lattice holds the opposite charge, at rest. Their current kicks E by (dt / eps0) J, and the
field at the node pushes them, q E per square metre. Newton's law for the carriers and
Ampere-Maxwell's half-step are solved together, at the step's midpoint:

    v^(n+1) = v^n + (q dt / mu) (E^n + E^(n+1)) / 2,   k = (dt / eps0) q (v^n + v^(n+1)) / 2 / ds^d

E^(n+1) = E* - k, E* the field after the curl's share. The carriers' energy changes by
mu (v^(n+1) - v^n)(v^(n+1) + v^n) / 2 = q dt vbar Ebar, and the grid's staggered energy by
-(eps0 / 2) ds^d k . (E^n + E^(n+1)) = -q dt vbar Ebar (field_momentum.EnergyAccount): the
sum of the two is kept exactly, in exact arithmetic. The midpoint rule is the energy-
conserving particle push of Markidis and Lapenta (J. Comput. Phys. 230, 7037, 2011); the
explicit leapfrog push, which reads E at one time and v at another, keeps no such sum.

The carriers' velocity is held as an exact fraction, and each step rounds once, to the float
kick the grid takes. Two roundings remain, each at most half an ulp of its float: the kick's,
eta, and the grid's subtraction E* - k, rho. They make the carriers' energy change differ from
the field's loss by 2 mu vbar delta, delta = eta (1/b + a/2) - a rho / 2, a = q dt / (2 mu),
b = q dt / (eps0 ds^d); that is bounded a priori from the floats' sizes, and added to the
field account's proven rounding bound. Derivation: docs/tier_notes/tier11c.md, "A closed box".
"""

import math
from engine.tier11c_fields_that_move.exact import Exact

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier11c_fields_that_move import units
from engine.tier11c_fields_that_move.field_momentum import EnergyAccount
from engine.tier11c_fields_that_move.yee import MU0_SHARE


def _half_ulp(x):
    """Half an ulp of the float x: the largest error of a correctly rounded result x."""
    return Exact.of(math.ulp(x)) / 2


def _up(x):
    """A float at or above the fraction x."""
    f = float(x)
    return f if Exact.of(f) >= x else math.nextafter(f, math.inf)


class ChargedSheetInCavity:
    """Charge carriers on one node of a grid between conducting walls, and the field (A11.88).

    grid: a YeeGrid of one or two axes, every boundary "conducting", after a whole step
    node: the node's index along each axis; component: the axis the carriers move along, one
    across the grid's axes that the grid's E holds
    charge, mass: q (C) and mu (kg) per square metre of the sheet, or per metre of the line
    velocity: the carriers' starting velocity, m/s"""

    def __init__(self, grid, node, component, charge, mass, velocity):
        if any(side != "conducting" for side in grid.boundary):  # A11.88: a closed box
            raise ValueError(
                f"a closed box has conducting walls on every axis; this grid has {grid.boundary}"
            )
        if not component >= grid.axes or component not in grid.held()[0]:  # A11.88
            raise ValueError(
                f"the carriers move along their own sheet, an axis across the grid's {grid.axes} "
                f"that its E holds; axis {component} is refused (A11.88)"
            )
        index3 = tuple(node) + (0,) * (3 - len(node))
        if len(node) != grid.axes or not grid.live("E", component, index3):  # A11.41, A11.88
            raise ValueError(f"the node {node} holds no E along axis {component} (A11.41)")
        if not mass > 0.0:  # A11.88: carriers with a mass
            raise ValueError(f"the carriers' mass must be positive, not {mass!r}")
        self.grid, self.component, self.key = grid, component, (component, grid.flat(index3))
        self.charge, self.mass = float(charge), float(mass)
        self.account = EnergyAccount(grid)  # A11.44: refused in mid-step
        self.v = Exact.of(float(velocity))
        q, dt, eps0 = Exact.of(self.charge), Exact.of(grid.dt), Exact.of(grid.eps0)
        volume = Exact.of(grid.cell) ** grid.axes
        self.a = q * dt / (2 * Exact.of(self.mass))  # (m/s) per (V/m)
        self.b = q * dt / (eps0 * volume)  # (V/m) per (m/s)
        self.scale = eps0 * volume / 2  # J per (V/m)^2, exact for the grid's floats
        self.start = self.kinetic_exact()
        self.matter_bound = Exact.of(0)  # the coupling's rounding, summed, in J

    def kinetic_exact(self):
        """mu v^2 / 2, exact for the carriers' fraction (J per square metre or per metre)."""
        return Exact.of(self.mass) * self.v * self.v / 2

    def _kicks(self, grid):
        """After Faraday's half-step: the midpoint solve, the kick rounded once (A11.88)."""
        comp, index = self.key
        E_now = grid.E[comp][index]
        E_star = E_now + grid.pending_curl("ampere")[comp][index]  # the grid's own sum, bit for bit
        drive = self.v + self.a * (Exact.of(E_now) + Exact.of(E_star)) / 2
        vbar = drive / (1 + self.a * self.b / 2)
        kick = float(self.b * vbar)
        self._pending = (E_now, kick)
        return {self.key: kick}

    def step(self):
        """One whole step of the box: the field and the carriers together (A11.44, A11.88)."""
        self.account.step(self._kicks)
        E_now, kick = self._pending
        E_next = self.grid.E[self.key[0]][self.key[1]]
        vbar = Exact.of(kick) / self.b  # the carriers' mean velocity is the kick's, exactly
        self.v = 2 * vbar - self.v
        eta, rho = _half_ulp(kick), _half_ulp(E_next)  # each one rounding, at most half an ulp
        delta = eta * (1 / abs(self.b) + abs(self.a) / 2) + abs(self.a) * rho / 2  # |delta|
        self.matter_bound += 2 * Exact.of(self.mass) * abs(vbar) * delta

    def reading(self):
        """The box's energy, the carriers' and the field's computed apart (A11.88): each now
        and at the start, their sum's change, and the proven bound on its size from rounding;
        `holds` when the change lies within it. The field's energy in joules carries eps0's
        measured share as its range; the sum is the model's, with eps0 at its midpoint."""
        found = self.account.reading()
        W, _ = self.account._staggered()
        field_change = self.scale * (Exact.of(W) - Exact.of(self.account.W0))
        matter_change = self.kinetic_exact() - self.start
        change = field_change + matter_change
        bound = Exact.of(found["bound"]) * (1 + Exact(1, 2**40)) + self.matter_bound
        dimension = units.JOULE / units.METRE ** (3 - self.grid.axes)
        carriers = self.kinetic_exact()
        return {
            "carriers": Quantity(float(carriers), dimension, _up(abs(carriers) * 2**-52)),
            "carriers_at_start": Quantity(float(self.start), dimension, _up(self.start * 2**-52)),
            "field": found["energy"],
            "field_at_start": found["energy_at_start"],
            "change": Quantity(float(change), dimension, _up(bound + abs(change) * 2**-52)),
            "bound": _up(bound),
            "holds": None if found["holds"] is None else abs(change) <= bound,  # A11.88
            "eps0_share": MU0_SHARE,
            "velocity": float(self.v),
            "steps": found["steps"],
        }
