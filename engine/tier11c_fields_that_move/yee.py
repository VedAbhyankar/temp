"""Maxwell's equations on a Yee grid of one, two or three axes, held in floats.

E and c B are kept in volts per metre on staggered places, E on the edges of each cell and
B on its faces, and stepped by alternating half-steps (A11.35): Faraday's law moves c B by
the curl of E, Ampere-Maxwell's moves E by the curl of c B less the current. With the
Courant number S = c dt / ds both updates read

    c B  <-  c B - S curl E            E  <-  E + S curl (c B) - (dt / eps0) J

with the curl taken across one cell. Each half-step reports the rounding it may have added
to its GridRounding (A11.39). One class serves a line, a plane and space: the stencil is the
same curl on each, and the axes are a choice, as a Vector's are (Rule 8). Derivation:
docs/tier_notes/tier11c.md, "Two curls that make a wave".
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, require
from engine.tier11c_fields_that_move import units
from engine.tier11c_fields_that_move.grid_rounding import UNIT_ROUNDOFF as UNIT
from engine.tier11c_fields_that_move.grid_rounding import (
    GridRounding,
    courant_against_limit,
    gamma,
)

COMPONENTS = ("Ex", "Ey", "Ez", "Bx", "By", "Bz")
POLARIZATIONS = ("in plane", "across", "both")  # A11.42: which components a flat grid holds
BOUNDARIES = ("periodic", "conducting", "absorbing")  # A11.41
LAWS = ("faraday", "ampere")
LIGHT = units.C.value  # m/s, exact: the definition of the metre
MU0 = units.MU0.value  # N/A^2, CODATA 2018's midpoint
MU0_SHARE = math.nextafter(units.MU0.radius / units.MU0.value * (1.0 + 2.0**-48), math.inf)
_CYCLIC = ((0, 1, 2), (1, 2, 0), (2, 0, 1))  # (a, b, c): curl_a = d_b F_c - d_c F_b
_POLARIZED = {  # the axes of E and of B each polarization holds, by the grid's number of axes
    (1, "in plane"): ((0, 1), (2,)),
    (1, "across"): ((2,), (1,)),
    (2, "in plane"): ((0, 1), (2,)),
    (2, "across"): ((2,), (0, 1)),
}


class CourantError(ValueError):
    """A step too long for the grid: S sqrt(d) above 1 lets some wave grow (A11.36)."""


def courant_limit(axes):
    """The largest stable Courant number on a grid of `axes` axes that a float can hold: the
    largest float S with S^2 d at most 1, judged exactly as the grid's check judges it
    (A11.36). 1.0 on a line, 0.7071067811865475 on a plane (the float nearest 1/sqrt(2),
    which lies below it), 0.5773502691896257 in space (one below the float nearest
    1/sqrt(3), 0.5773502691896258, which lies above it and is refused)."""
    s = 1.0 / math.sqrt(axes)
    while courant_against_limit(s, axes) > 0:  # A11.36: above the limit, step down
        s = math.nextafter(s, 0.0)
    while courant_against_limit(math.nextafter(s, math.inf), axes) <= 0:
        s = math.nextafter(s, math.inf)
    return s


def checked_courant(courant, axes, bounded=True):
    """The float S = c dt / ds a grid of `axes` axes steps with, once proven to lie in (0,
    1/sqrt(d)]; a CourantError otherwise (A11.36). `bounded` False, in a universe that bends
    A11.36, lifts the ceiling and keeps the floor: S surely above 0.

    courant: a float, judged on its exact value n / m by comparing n^2 d with m^2 in
    integers, so that every float at or below the limit is accepted, the largest below it
    included; or a dimensionless Quantity, such as c dt / ds worked out from measured
    values, judged on its whole range [lower, upper]. A range wholly at or below the limit
    is accepted and the grid steps with its value. A range wholly above it is refused. A
    range that straddles the limit is refused too: some values it allows would let a wave
    grow, and the grid cannot tell which value is true."""
    if isinstance(courant, Quantity):
        require(courant, DIMENSIONLESS, "a Courant number S = c dt / ds")
        low, high, value = courant.lower, courant.upper, courant.value
    else:
        low = high = value = float(courant)
    limit = f"1/sqrt({axes}), whose largest float at or below is {courant_limit(axes)!r}"
    if not (math.isfinite(low) and math.isfinite(high) and low > 0.0):  # A11.36
        raise CourantError(
            f"the Courant number S = {courant!r} on {axes} axes must be surely above 0 and at "
            f"most {limit} (A11.36)"
        )
    if not bounded:  # A11.36 as bent: past the limit some wave grows, and the run shows it
        return value
    if courant_against_limit(low, axes) > 0:  # A11.36: surely past the limit
        raise CourantError(
            f"the Courant number S = {courant!r} on {axes} axes is past {limit}: some wave "
            "grows without bound (A11.36)"
        )
    if courant_against_limit(high, axes) > 0:  # A11.36: the range straddles the limit
        raise CourantError(
            f"the Courant number S = {courant!r} on {axes} axes reaches from {low!r} to "
            f"{high!r}, across {limit}: it may be past the limit, where some wave grows "
            "without bound, so it is refused; narrow its range or shorten the step (A11.36)"
        )
    return value


class YeeGrid:
    """E and c B on a staggered grid, stepped half a step at a time (A11.35).

    cells: the number of cells along each axis, one to three of them
    cell: the cell's side ds, in metres (a float: the grid holds floats, A11.39)
    courant: S = c dt / ds, at most 1 / sqrt(d) (A11.36); a float, or a dimensionless
    Quantity whose whole range must lie at or below the limit (checked_courant)
    boundary: "periodic", "conducting" or "absorbing", for every axis or one per axis (A11.41)
    layer: the absorbing layer's thickness in cells; loss: its largest damping alpha per
    half-step; grading: the power its damping rises by with depth; matched: c B damped as E
    is, the matched magnetic loss, or E alone, the unmatched layer that reflects (A11.41)
    polarization: "in plane", "across" or "both" on a grid of one or two axes (A11.42)
    speed: light's speed in m/s, c itself unless a what if slows it (A11.51); with mu0 kept
    as measured, eps0 = 1 / (mu0 speed^2)
    """

    def __init__(self, cells, cell, courant, boundary="periodic", origin=None, layer=12,
                 loss=0.5, polarization="in plane", speed=LIGHT, grading=3, matched=True):  # fmt: skip
        cells = tuple(int(n) for n in cells)
        if not 1 <= len(cells) <= 3 or min(cells) < 2:
            raise ValueError(f"a grid has one to three axes of at least two cells, not {cells}")
        courant = checked_courant(courant, len(cells), self.bounded)  # A11.36, as bent or ours
        self.cells, self.axes, self.cell, self.courant = cells, len(cells), float(cell), courant
        if not speed > 0.0:  # A11.51: a what if may slow light but not stop it
            raise ValueError(f"light's speed must be positive, not {speed!r} (A11.51)")
        sides = (boundary,) * self.axes if isinstance(boundary, str) else tuple(boundary)
        if len(sides) != self.axes or any(side not in BOUNDARIES for side in sides):
            raise ValueError(f"each axis's boundary is one of {BOUNDARIES}, not {boundary!r}")
        if (
            "absorbing" in sides and courant_against_limit(courant, self.axes) == 0
        ):  # A11.39, A11.41
            raise CourantError(
                "an absorbing layer needs S sqrt(d) below 1: at the limit the discrete energy "
                "no longer bounds the rounding (A11.39, A11.41)"
            )
        if "absorbing" in sides and 2 * int(layer) >= min(
            n for n, side in zip(cells, sides) if side == "absorbing"
        ):
            raise ValueError(f"an absorbing layer of {layer} cells leaves no inside (A11.41)")
        if not (loss >= 0.0 and grading > 0.0):  # A11.39, A11.41: a loss only takes energy
            raise ValueError(
                f"a layer's loss must be at least zero and its grading positive, not {loss!r} "
                f"and {grading!r}: a negative loss would feed the field (A11.39, A11.41)"
            )
        self.boundary, self.layer, self.loss = sides, int(layer), float(loss)
        self.grading, self.matched = float(grading), bool(matched)
        if polarization not in POLARIZATIONS:
            raise ValueError(f"a polarization is one of {POLARIZATIONS}, not {polarization!r}")
        if self.axes == 3:
            polarization = "both"  # A11.42: in space every component is held
        self.polarization = polarization
        self.origin = tuple(float(x) for x in origin) if origin is not None else (0.0,) * self.axes
        self.speed = float(speed)
        self.dt = courant * self.cell / self.speed  # s, a float: one cell in S / c (A11.34)
        self.eps0 = 1.0 / (MU0 * self.speed * self.speed)  # F/m, mu0's midpoint (A11.33)
        self._layout()
        self.E = [[0.0] * (self.size + 1) for _ in range(3)]  # the last entry: always zero
        self.cB = [[0.0] * (self.size + 1) for _ in range(3)]
        self.faradays, self.amperes, self.last = 0, 0, None  # half-steps of each law taken
        self.faraday_on, self.ampere_on = True, True  # A11.51: what ifs switch either off
        self.rounding = GridRounding(courant, self.axes, kick_share=_up(2.0 * MU0_SHARE),
                                     bounded=self.bounded)  # fmt: skip
        self.painted, self.sourced = False, False  # what has set the field: A11.33's share
        self._build_updates()

    # --- layout ------------------------------------------------------------------------

    def _layout(self):
        """Index counts per axis (three, the absent ones of size 1) and the flat strides."""
        counts = []
        for a in range(3):
            if a >= self.axes:
                counts.append(1)
            elif self.boundary[a] == "periodic":
                counts.append(self.cells[a])
            else:
                counts.append(self.cells[a] + 1)  # a wall's far node is a place of its own
        self.counts = tuple(counts)
        self.strides = (counts[1] * counts[2], counts[2], 1)
        self.size = counts[0] * counts[1] * counts[2]
        self.sentinel = self.size  # an index whose value is always zero

    def held(self):
        """(E axes, B axes) the grid steps: by its polarization, or all three in space."""
        if self.axes == 3 or self.polarization == "both":
            return (0, 1, 2), (0, 1, 2)
        return _POLARIZED[(self.axes, self.polarization)]

    def half_along(self, field, component, axis):
        """Whether the component sits half a cell along `axis`: E_a along a; B_a along the others."""
        return (axis == component) if field == "E" else (axis != component)

    def live(self, field, component, index3):
        """Whether the place index3 = (i, j, k) of a component holds a value (A11.41).

        Along a wall's axis a component half a cell along it stops one short of the far
        wall; E along the wall's surface is zero on it."""
        for axis in range(self.axes):
            if self.boundary[axis] == "periodic":
                continue
            i, n = index3[axis], self.cells[axis]
            if self.half_along(field, component, axis):
                if i >= n:
                    return False
            elif field == "E" and (i == 0 or i == n):
                return False  # A11.41: tangential E is zero on a wall, an absorbing layer's too
        return True

    def flat(self, index3):
        return sum(i * s for i, s in zip(index3, self.strides))

    def unflat(self, index):
        i, rest = divmod(index, self.strides[0])
        j, k = divmod(rest, self.strides[1])
        return (i, j, k)

    def place(self, field, component, index3):
        """The place of a component's value, in metres, one coordinate per axis."""
        return tuple(
            self.origin[a]
            + (index3[a] + (0.5 if self.half_along(field, component, a) else 0.0)) * self.cell
            for a in range(self.axes)
        )

    def _shift(self, index3, axis, step):
        """The index one place along `axis`, wrapped on a periodic axis; None off the grid."""
        moved = list(index3)
        moved[axis] += step
        if self.boundary[axis] == "periodic":
            moved[axis] %= self.counts[axis]
        elif not 0 <= moved[axis] < self.counts[axis]:
            return None
        return self.flat(moved)

    def _build_updates(self):
        """Each held component's update as lists of flat indices: (target, plus, minus) per
        difference, a dead place reading the zero entry."""
        e_axes, b_axes = self.held()
        self._updates = {"faraday": [], "ampere": []}
        everything = [self.unflat(index) for index in range(self.size)]
        for field, axes, law, step in (("B", b_axes, "faraday", 1), ("E", e_axes, "ampere", -1)):
            for a in axes:
                _, b, c = _CYCLIC[a]
                terms = []
                for along, other in ((b, c), (c, b)):  # d_b F_c, then d_c F_b
                    if along >= self.axes:
                        continue
                    plus, minus = [], []
                    for index3 in everything:
                        if not self.live(field, a, index3):
                            plus.append(self.sentinel)
                            minus.append(self.sentinel)
                            continue
                        here, there = self.flat(index3), self._shift(index3, along, step)
                        there = self.sentinel if there is None else there
                        pair = (there, here) if step == 1 else (here, there)
                        plus.append(pair[0])
                        minus.append(pair[1])
                    terms.append((other, +1.0 if along == b else -1.0, plus, minus,
                                  _gather(plus), _gather(minus)))  # fmt: skip
                if terms:
                    self._updates[law].append((a, terms))
        self._layer = self._absorbing_layer(e_axes, b_axes)
        self.layered = bool(self._layer["E"] or self._layer["B"])
        self.alphas = {
            law: math.fsum(entry[4] for entry in self._layer[field])
            for law, field in (("ampere", "E"), ("faraday", "B"))
        }
        self.absorbed = Absorbed()

    def _absorbing_layer(self, e_axes, b_axes):
        """{"E": [...], "B": [...]}: (component, index, a, b) for each place in an absorbing
        layer, F' = a F + b dF, F the half-step's target and dF what its curl adds.

        The damping alpha = loss (depth / layer)^grading grows from nothing at the layer's
        inner edge, summed over the axes whose layers hold the place; a = (1 - alpha) /
        (1 + alpha) and b = 1 / (1 + alpha), the trapezoidal form of a loss rate 2 alpha / dt.
        E and c B take the same profile, each at its own place: a magnetic loss matched to the
        electric one, sigma* / mu0 = sigma / eps0, so the layer's impedance is free space's
        at every frequency (A11.41); `matched` False leaves c B undamped, the electric loss
        alone, whose impedance differs and which reflects. With any losses alpha >= 0 on E and
        beta >= 0 on c B the discrete energy H = |E^n|^2 + |c B^(n+1/2)|^2 + S c B^(n+1/2) .
        C E^n falls each step by (E^(n+1) + E^n) . alpha (E^(n+1) + E^n) + (c B^(n+3/2) + c
        B^(n+1/2)) . beta (c B^(n+3/2) + c B^(n+1/2)): it cannot rise (A11.39, A11.41)."""
        found = {"E": [], "B": []}
        if "absorbing" not in self.boundary:
            return found
        fields = (("E", e_axes), ("B", b_axes) if self.matched else ("B", ()))
        for field, axes in fields:
            for a in axes:
                for index in range(self.size):
                    index3 = self.unflat(index)
                    if not self.live(field, a, index3):
                        continue
                    alpha = 0.0
                    for axis in range(self.axes):
                        if self.boundary[axis] != "absorbing":
                            continue
                        x = index3[axis] + (0.5 if self.half_along(field, a, axis) else 0.0)
                        depth = max(self.layer - x, x - (self.cells[axis] - self.layer), 0.0)
                        alpha += self.loss * (depth / self.layer) ** self.grading
                    if alpha > 0.0:
                        keep, scale = (1.0 - alpha) / (1.0 + alpha), 1.0 / (1.0 + alpha)
                        found[field].append((a, index, keep, scale, alpha))
        return found

    def inside(self, place):
        """Whether a place, in metres, lies inside the grid and outside its absorbing layer."""
        for a in range(self.axes):
            u = (place[a] - self.origin[a]) / self.cell
            if self.boundary[a] == "absorbing":
                if not self.layer <= u <= self.cells[a] - self.layer:
                    return False
            elif self.boundary[a] == "conducting" and not 0.0 <= u <= self.cells[a]:
                return False
        return True

    bounded = True  # A11.36: S at most 1/sqrt(d); UnboundedGrid bends it

    # --- stepping ----------------------------------------------------------------------

    def half_step(self, law, kicks=None):
        """One half-step of `law`, "faraday" or "ampere"; the two alternate (A11.35).

        kicks: for "ampere", {(axis, flat index): (dt / eps0) J} in V/m, the current's share
        (A11.33), as current_kicks gives them."""
        if law not in LAWS:
            raise ValueError(f"a half-step follows one of {LAWS}, not {law!r}")
        if self.last == law:  # A11.35: E and c B are staggered in time, so the laws alternate
            raise ValueError(
                f"a half-step of {law} follows a half-step of the other law: E and c B are "
                "staggered by half a step, each moved by the other's curl (A11.35)"
            )
        S = self.courant
        source, target = (self.E, self.cB) if law == "faraday" else (self.cB, self.E)
        sign = -1.0 if law == "faraday" else 1.0
        switched_on = self.faraday_on if law == "faraday" else self.ampere_on  # A11.51
        e_axes, b_axes = self.held()
        largest = self.rounding.largest([self.E[a] for a in e_axes], [self.cB[a] for a in b_axes])
        kicks = kicks or {}
        written, olds = 0, {}
        if switched_on:
            for a, terms in self._updates[law]:
                old = olds[a] = target[a]
                if len(terms) == 2:
                    (f1, s1, _, _, p1, m1), (f2, s2, _, _, p2, m2) = terms
                    k1, k2 = sign * S * s1, sign * S * s2
                    g1, g2 = source[f1], source[f2]
                    new = [x + (k1 * (a - b) + k2 * (c - d))
                           for x, a, b, c, d in zip(old, p1(g1), m1(g1), p2(g2), m2(g2))]  # fmt: skip
                else:
                    f1, s1, _, _, p1, m1 = terms[0]
                    k1, g1 = sign * S * s1, source[f1]
                    new = [x + k1 * (a - b) for x, a, b in zip(old, p1(g1), m1(g1))]
                new.append(0.0)
                target[a] = new
                written += self.size
        if law == "ampere":
            self.sourced = self.sourced or bool(kicks)
            for (a, index), kick in kicks.items():
                self.E[a][index] -= kick  # A11.33: the current drains E, (dt / eps0) J
            self.amperes += 1
        else:
            self.faradays += 1
        drunk, sizes = [], []
        for a, index, keep, scale, alpha in self._layer["E" if law == "ampere" else "B"]:  # A11.41
            previous = olds[a][index] if a in olds else target[a][index]
            target[a][index] = now = keep * previous + scale * (target[a][index] - previous)
            both = now + previous
            drunk.append(alpha * both * both)  # A11.39: the loss's fall of the energy
            sizes.append(alpha * abs(both))
        if drunk:
            self.absorbed.append(math.fsum(drunk), math.fsum(sizes), self.alphas[law], drunk)
        self.rounding.injected(written, largest, tuple(kicks.values()), self.layered)
        self.last = law

    @property
    def steps(self):
        """Full steps taken: pairs of half-steps."""
        return min(self.faradays, self.amperes)

    @property
    def time(self):
        """The time of E, in seconds: the Ampere-Maxwell half-steps taken times dt. c B is
        half a step behind or ahead of it (A11.35)."""
        return self.amperes * self.dt

    def step(self, kicks=None):
        """A full step: Faraday's half-step, then Ampere-Maxwell's with the current (A11.35)."""
        self.half_step("faraday")
        self.half_step("ampere", kicks)

    # --- sources -------------------------------------------------------------------------

    def weights(self, field, component, place):
        """[(flat index, weight)] spreading a place, in metres, over the component's nearest
        places by linear weights along each axis; a dead place keeps no weight (A11.40).
        The weights are worked exactly from the floats given and rounded once each."""
        found = [((), (1, 1))]  # (index, weight as numerator and denominator)
        for a in range(3):
            if a >= self.axes:
                found = [(index + (0,), w) for index, w in found]
                continue
            pn, pd = float(place[a]).as_integer_ratio()
            on, od = self.origin[a].as_integer_ratio()
            cn, cd = self.cell.as_integer_ratio()
            # u = (place - origin) / cell - offset, exactly: num / den
            num, den = (pn * od - on * pd) * cd, pd * od * cn
            if self.half_along(field, component, a):
                num, den = 2 * num - den, 2 * den
            i0 = num // den
            rest = num - i0 * den  # f = rest / den, exactly
            spread = []
            for index, (wn, wd) in found:
                for i, part in ((i0, den - rest), (i0 + 1, rest)):
                    if part == 0:
                        continue
                    if self.boundary[a] == "periodic":
                        i %= self.counts[a]
                    elif not 0 <= i < self.counts[a]:
                        continue
                    spread.append((index + (i,), (wn * part, wd * den)))
            found = spread
        return [(self.flat(i3), n / d) for i3, (n, d) in found if self.live(field, component, i3)]

    def current_kicks(self, component, place, strength, kicks=None):
        """Add to `kicks` the Ampere-Maxwell kicks of a current at `place`, along `component`.

        strength: on a line, a sheet's current per unit width K (A/m); on a plane, a line's
        current I (A); in space, a current element I l (A m). Spread over the nearest places
        it is a current density strength / ds^d, and its kick (dt / eps0) J (A11.33)."""
        kicks = {} if kicks is None else kicks
        scale = self.dt / self.eps0 / self.cell**self.axes
        for index, w in self.weights("E", component, place):
            key = (component, index)
            kicks[key] = kicks.get(key, 0.0) + w * scale * strength
        return kicks

    def start_at_rest(self):
        """Set c B half a step back from the painted E as a field released from rest: c B at
        -dt/2 is S/2 times the curl of E, so the first Faraday half-step carries it to -S/2
        times the curl at +dt/2, symmetric about t = 0. Each plane wave of E then reads
        cos(omega n dt) of its painted value at step n, exactly (A11.38)."""
        largest = self.largest()
        for a, terms in self._updates["faraday"]:
            total = self.cB[a]
            for f, s, _, _, plus, minus in terms:
                g, k = self.E[f], 0.5 * self.courant * s
                total = [t + k * (p - m) for t, p, m in zip(total, plus(g), minus(g))]
            self.cB[a] = total[: self.size] + [0.0]
        self.rounding.added(
            3 * self.size, _up(gamma(6) * _up((1.0 + 2.0 * self.courant) * largest))
        )

    # --- painting and reading -----------------------------------------------------------

    def paint(self, field, axis, value_at):
        """Set one component everywhere it lives from value_at(place), in V/m (c B for B).

        Painted floats are the scene's data, taken as exact."""
        array = self.E[axis] if field == "E" else self.cB[axis]
        self.painted = True
        for index in range(self.size):
            index3 = self.unflat(index)
            if self.live(field, axis, index3):
                array[index] = float(value_at(self.place(field, axis, index3)))

    def paint_swirl(self, field, axis, potential_at):
        """Add to E (or c B) the discrete curl of a potential along `axis`: a field whose
        discrete divergence is zero, so Gauss's law is kept (A11.50).

        potential_at(place): the potential where the other field's `axis` component sits,
        in V/m times a cell (the field painted is its difference across one cell). The curl
        is the stencil the half-steps use. Returns the components painted."""
        other = "B" if field == "E" else "E"
        scratch = [0.0] * (self.size + 1)
        for index in range(self.size):
            index3 = self.unflat(index)
            if self.live(other, axis, index3):
                scratch[index] = float(potential_at(self.place(other, axis, index3)))
        target = self.E if field == "E" else self.cB
        self.painted = True
        painted = []
        for a, terms in self._updates["ampere" if field == "E" else "faraday"]:
            for f, s, plus, minus, _, _ in terms:
                if f != axis:
                    continue
                values = target[a]
                for i, (p, m) in enumerate(zip(plus, minus)):
                    if p != m:
                        values[i] += s * (scratch[p] - scratch[m])
                painted.append(a)
        if not painted:  # A11.50: a potential whose curl the grid does not hold
            raise ValueError(
                f"a potential along axis {axis} curls into no component this grid holds "
                f"({self.polarization}); choose another axis (A11.42, A11.50)"
            )
        largest = max(max(scratch), -min(scratch))
        self.rounding.added(self.size * len(painted), _up(2.0 * UNIT * 2.0 * largest))
        return painted

    def radius(self, value=0.0):
        """The radius, in V/m, of a value read from the grid: its rounding, and eps0's share
        of the sources (A11.33). A field made by sources alone is proportional to 1 / eps0 =
        mu0 c^2, so its share is mu0's relative radius times the value; a field also painted
        carries each kick's share as an error instead (A11.39)."""
        rounding = self.rounding.radius(shared=self.painted and self.sourced)
        if self.sourced and not self.painted:
            share = MU0_SHARE * (abs(value) + rounding)
            return math.nextafter(rounding + share * (1.0 + 2.0**-50), math.inf)
        return rounding

    def value(self, field, axis, index3):
        """The float held at a component's place (V/m for E and for c B)."""
        array = self.E[axis] if field == "E" else self.cB[axis]
        return array[self.flat(index3)]

    def at(self, field, axis, place):
        """A component at a place, in V/m, by the same linear weights as a current's (A11.47);
        its rounding is within the grid's radius, the weights summing to at most 1."""
        array = self.E[axis] if field == "E" else self.cB[axis]
        return math.fsum(w * array[index] for index, w in self.weights(field, axis, place))

    def nearest(self, field, axis, place):
        """The index (i, j, k) of the component's place nearest `place`, in metres."""
        found = []
        for a in range(3):
            if a >= self.axes:
                found.append(0)
                continue
            offset = 0.5 if self.half_along(field, axis, a) else 0.0
            i = round((place[a] - self.origin[a]) / self.cell - offset)
            if self.boundary[a] == "periodic":
                i %= self.counts[a]
            else:
                i = min(max(i, 0), self.counts[a] - 1)
            found.append(i)
        return tuple(found)

    def pending_curl(self, law):
        """What the next half-step of `law` would add, component by component: S curl E
        (with Faraday's minus sign) or S curl c B, the lesson mode's drawing."""
        S = self.courant
        source = self.E if law == "faraday" else self.cB
        sign = -1.0 if law == "faraday" else 1.0
        found = {}
        for a, terms in self._updates[law]:
            total = [0.0] * self.size
            for f, s, _, _, plus, minus in terms:
                g, k = source[f], sign * S * s
                total = [t + k * (p - m) for t, p, m in zip(total, plus(g)[: self.size],
                                                            minus(g)[: self.size])]  # fmt: skip
            found[a] = total
        return found

    # --- what the field holds -------------------------------------------------------------

    def largest(self):
        """The largest size of any value held, E or c B, in V/m."""
        return max(max(map(abs, array)) for array in self.E + self.cB)

    def plain_energy_sum(self):
        """The sum of every held value squared, E and c B: (2 / eps0) u summed over cells."""
        return math.fsum(x * x for array in self.E + self.cB for x in array)

    def staggered_energy_sum(self):
        """The discrete energy's sum after a whole step, E^n squared plus c B at n - 1/2
        times c B at n + 1/2 (A11.39): kept exactly by the scheme in exact arithmetic."""
        e_axes, b_axes = self.held()
        coming = self.pending_curl("faraday")
        total = math.fsum(x * x for a in e_axes for x in self.E[a])
        return total + math.fsum(
            x * (x + dx) for a in b_axes for x, dx in zip(self.cB[a], coming.get(a, ()))
        )

    def energy(self):
        """The field's energy, sum of (eps0 / 2)(E^2 + (c B)^2) ds^d over the cells, in joules
        (per metre across a plane's grid, per square metre across a line's) (A11.44)."""
        return 0.5 * self.eps0 * self.plain_energy_sum() * self.cell**self.axes

    def divergence(self):
        """The discrete divergence of E at each node, in V/m per cell: sum over the axes of
        E_a(i + 1/2) - E_a(i - 1/2). Times eps0 / ds it is the charge density Gauss asks.
        A node on a wall reads zero: there E ends on the charge the wall's surface holds,
        induced by the field, and Gauss's law is the wall's (A11.41)."""
        found = [0.0] * self.size
        for index in range(self.size):
            index3 = self.unflat(index)
            if any(
                self.boundary[a] != "periodic" and index3[a] in (0, self.cells[a])
                for a in range(self.axes)
            ):
                continue
            for a in range(self.axes):
                back = self._shift(index3, a, -1)
                found[index] += self.E[a][index] - self.E[a][back]
        return found


class Absorbed:
    """The energy an absorbing layer has taken, (V/m)^2 summed as the discrete energy is:
    the sum over the half-steps and the layer's places of alpha (F' + F)^2, F and F' a value
    before and after the half-step, and alpha its damping (A11.39, A11.41). The discrete
    energy falls by exactly this sum in exact arithmetic, so Poynting's account in a layer
    closes with it on both sides (A11.44).

    The floats differ from exact arithmetic by the grid's rounding radius r on every value;
    `bound(r)` holds the sum's error, r being the largest radius over the half-steps."""

    def __init__(self):
        self.parts = []  # each half-step's sum, fsum'd at the end
        self.sizes = 0.0  # sum of alpha |F' + F|
        self.alphas = 0.0  # sum of alpha over the places, once a half-step
        self.terms = 0.0  # sum of the terms' sizes, for their own rounding
        self.count = 0  # terms summed

    def append(self, total, sizes, alphas, terms):
        self.parts.append(total)
        self.sizes = _up(self.sizes + sizes)
        self.alphas = _up(self.alphas + alphas)
        self.terms = _up(self.terms + total)  # every term is at least zero
        self.count += len(terms)

    @property
    def value(self):
        return math.fsum(self.parts)

    def bound(self, r):
        """The error of `value` against exact arithmetic, (V/m)^2, for a radius r (V/m).

        Each F' + F is within e = 2 r + u |F' + F| of its exact value, so each alpha (F' +
        F)^2 within alpha (2 |F' + F| e + e^2); the product's and the sums' own rounding add
        gamma_4 times the terms' sizes."""
        e_sizes = _up(4.0 * r * self.sizes + 2.0 * UNIT * self.terms)  # alpha 2 |s| e
        squares = _up(_up(8.0 * r * r * self.alphas) + 2.0 * _up(4.0 * UNIT * UNIT * self.terms))
        return _up(e_sizes + squares + gamma(4) * self.terms)


def _gather(indices):
    """A function reading the values at `indices` from a list, in their order."""
    return lambda values: list(map(values.__getitem__, indices))


def _up(x):
    return math.nextafter(x * (1.0 + 2.0**-50), math.inf)
