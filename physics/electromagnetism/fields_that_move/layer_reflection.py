"""The absorbing layer's reflection, measured by sending a pulse at it (A11.41).

A Gaussian pulse is released from rest at the middle of a test grid whose every axis ends in
the layer under test, and the same pulse on a reference grid that is the test grid's region
with vacuum in place of the layer and walls far beyond it. Both grids step the same equations
at the same places, so in exact arithmetic their difference d = test - reference is the field
the layer adds: zero in the interior until something has come back from the layer. The
reference's walls cannot reach the interior within the run: on the Yee grid a value reaches at
most one cell further along each axis a whole step, and the walls lie farther than half the
run's steps beyond the painted region (A11.41).

What comes back is counted as an energy flowing into the interior. With u' and u'' the E of
the difference before and after an Ampere-Maxwell half-step and v' the c B between them, the
interior's discrete energy H = sum over its E places of u^2 plus sum over its c B places of
v (v - S (C u)), the staggered energy restricted to the interior, changes in a whole step by

    dH = S sum over the pairs (i, j) the curl C joins across the interior's face
             of C_ji v'_j (u'_i + u''_i) (+1 where E_i is inside, -1 where c B_j is),

from the two half-steps' equations, which hold exactly at the interior's places, these being
free of loss (derivation: docs/notes/tier_notes/tier11c.md, "The layer's reflection, measured").
The energy flowing in through each face, summed over the steps where it flows in, divided by
the pulse's energy at the start, is the share returned. A face where returned energy flows in
and out in the same step counts its net inflow; the reading is an estimate of the method, and
its range from rounding is proven: each value of d is within the two grids' rounding radii
(A11.39), carried through each product.
"""

TIER = (11, "c")  # the tier that introduced this module

import math

from physics.electromagnetism.fields_that_move.field_momentum import EnergyAccount
from physics.electromagnetism.fields_that_move.grid_rounding import UNIT_ROUNDOFF as UNIT
from physics.electromagnetism.fields_that_move.grid_rounding import gamma
from physics.electromagnetism.fields_that_move.yee import YeeGrid

TARGET = 0.01  # the share a layer may return and still be called absorbing (A11.41)


def within_target(found, target=TARGET):
    """Whether a measured reflection's upper end lies within `target` (A11.41)."""
    return found["returned"][1] <= target  # A11.41: the reflection as measured


def _up(x):
    return math.nextafter(x * (1.0 + 2.0**-50), math.inf)


def _down(x):
    return math.nextafter(x * (1.0 - 2.0**-50), 0.0) if x > 0.0 else 0.0


def pulse_grids(axes, courant, layer, loss, width, polarization="in plane", grading=3.0,
                matched=True, lasting=1.0, interior=None):  # fmt: skip
    """(test grid, reference grid, margin, steps) for a pulse of `width` cells (its standard
    deviation) sent at the layer.

    The interior holds the pulse to 4 widths from its centre each way; on a line it is
    widened to 4 layer + 16 width cells, so that nothing returned can cross it and leave
    before the run ends (its front, back at the face after interior / 2 - 4 width cells,
    leaves the far face after 3 interior / 2 - 4 width, beyond the run's length). The run
    lasts `lasting` times the time the deepest corner of the layer needs to send back to the
    interior's centre, 2 sqrt(d) (interior / 2 + layer) + 4 width cells at S cells a step;
    the reference's walls lie M = (steps - 2 layer) / 2 + 2 cells beyond the test grid, so
    that 2 (layer + M) > steps (A11.41). `interior`, in cells, sets the interior's width."""
    if not interior:
        interior = 2 * math.ceil(4.0 * width)
        if axes == 1:
            interior = 2 * math.ceil(2.0 * layer + 8.0 * width)
    n = interior + 2 * int(layer)
    path = 2.0 * math.sqrt(axes) * (interior / 2.0 + layer) + 4.0 * width
    steps = math.ceil(lasting * path / courant)
    margin = max((steps - 2 * int(layer)) // 2 + 2, 2)  # 2 (layer + margin) > steps (A11.41)
    test = YeeGrid((n,) * axes, 1.0, courant, boundary="absorbing", layer=layer, loss=loss,
                   polarization=polarization, grading=grading, matched=matched)  # fmt: skip
    reference = YeeGrid((n + 2 * margin,) * axes, 1.0, courant, boundary="conducting",
                        origin=(-float(margin),) * axes, polarization=polarization)  # fmt: skip
    centre = n / 2.0

    def inner(place):  # the interior less a cell, so that a swirl's curl stays inside
        return all(layer + 1.0 <= x <= n - layer - 1.0 for x in place)

    def bump(place):
        if not inner(place):
            return 0.0
        return math.exp(-sum((x - centre) ** 2 for x in place) / (2.0 * width * width))

    e_axes, _ = test.held()
    across = [a for a in e_axes if a >= axes]  # E across every axis: divergence-free as it is
    for grid in (test, reference):
        if across:
            grid.paint("E", across[0], bump)
        else:  # A11.50: E along the axes only as a swirl, Gauss's law kept
            grid.paint_swirl("E", 2, lambda place: width * width * bump(place))
        grid.start_at_rest()
    return test, reference, margin, steps


def _pairs(test, margin):
    """The curl's pairs across the interior's faces: (c B component, its flat index, E
    component, its flat index, the curl's sign, +1 where E is inside or -1, the face), and
    the map of each test index to the reference's."""

    def inside(field, a, index):
        return test.inside(test.place(field, a, test.unflat(index)))

    found = []
    for a, terms in test._updates["faraday"]:  # c B_a <- c B_a - S s (E_f[plus] - E_f[minus])
        for f, s, plus, minus, _, _ in terms:
            for j in range(test.size):
                b_in = inside("B", a, j) if test.live("B", a, test.unflat(j)) else None
                if b_in is None:
                    continue
                for i, sign in ((plus[j], s), (minus[j], -s)):
                    if i == test.sentinel or not test.live("E", f, test.unflat(i)):
                        continue
                    e_in = inside("E", f, i)
                    if e_in == b_in:
                        continue
                    outside = test.unflat(j if e_in else i)
                    there = test.place("B" if e_in else "E", a if e_in else f, outside)
                    axis = next(
                        b for b in range(test.axes)
                        if not test.layer <= there[b] <= test.cells[b] - test.layer
                    )  # fmt: skip
                    face = (axis, "low" if there[axis] < test.layer else "high")
                    found.append((a, j, f, i, float(sign), 1.0 if e_in else -1.0, face))
    return found


def _to_reference(test, reference, margin):
    shift = [margin if a < test.axes else 0 for a in range(3)]

    def mapped(index):
        index3 = test.unflat(index)
        return reference.flat(tuple(i + m for i, m in zip(index3, shift)))

    return mapped


def measure_reflection(axes, courant, layer, loss, width, polarization="in plane",
                       grading=3.0, matched=True, check=False, lasting=1.0, interior=None):  # fmt: skip
    """The share of a pulse's energy that the absorbing layer returns to the interior (A11.41).

    axes, courant, layer, loss, grading, matched, polarization: the layer's grid, as YeeGrid
    takes them; width: the pulse's standard deviation in cells. The reflection depends on the
    cells and S alone; the cell's size and light's speed drop out.

    Returns a dict: "returned", (lower, upper), the share flowed back into the interior,
    its range from rounding (the method an estimate); "at_once", the largest share the
    interior held at one step (in floats); "left", the share the test grid still holds at the
    end; "steps", "interior", "width"; with `check`, "worst_gap", the largest difference
    between a step's summed face flux and the interior energy's change, each step."""
    if not width >= 1.0:  # A11.41: a pulse narrower than a cell lies past the grid's band
        raise ValueError(f"a test pulse is at least a cell wide, not {width!r} (A11.41)")
    test, reference, margin, steps = pulse_grids(
        axes, courant, layer, loss, width, polarization, grading, matched, lasting, interior
    )
    mapped = _to_reference(test, reference, margin)
    pairs = [(a, j, mapped(j), f, i, mapped(i), sign, side, face)
             for a, j, f, i, sign, side, face in _pairs(test, margin)]  # fmt: skip
    faces = sorted({p[-1] for p in pairs})
    e_axes, b_axes = test.held()
    interior_e = [(a, i, mapped(i)) for a in e_axes for i in range(test.size)
                  if test.live("E", a, test.unflat(i))
                  and test.inside(test.place("E", a, test.unflat(i)))]  # fmt: skip
    interior_b = [(a, j, mapped(j)) for a in b_axes for j in range(test.size)
                  if test.live("B", a, test.unflat(j))
                  and test.inside(test.place("B", a, test.unflat(j)))]  # fmt: skip
    start = EnergyAccount(test)
    energy, energy_bound = start.W0, start.W0_bound
    S = test.courant

    def held():
        """The interior's energy H of the difference, in floats (V/m)^2."""
        coming_t, coming_r = test.pending_curl("faraday"), reference.pending_curl("faraday")
        total = [(test.E[a][i] - reference.E[a][k]) ** 2 for a, i, k in interior_e]
        for a, j, k in interior_b:
            v = test.cB[a][j] - reference.cB[a][k]
            total.append(v * (v + coming_t[a][j] - coming_r[a][k]))
        return math.fsum(total)

    inflow_low, inflow_high, at_once, worst_gap = 0.0, 0.0, 0.0, 0.0
    before = held() if check else 0.0
    for _ in range(steps):
        test.half_step("faraday")
        reference.half_step("faraday")
        earlier = {(f, i): test.E[f][i] - reference.E[f][k]
                   for _, _, _, f, i, k, _, _, _ in pairs}  # fmt: skip
        test.half_step("ampere")
        reference.half_step("ampere")
        r = _up(test.radius() + reference.radius())  # each value of either grid (A11.39)
        flux = {face: [] for face in faces}
        errors = {face: [] for face in faces}
        for a, j, jr, f, i, ir, sign, side, face in pairs:
            v = test.cB[a][j] - reference.cB[a][jr]
            w = earlier[(f, i)] + (test.E[f][i] - reference.E[f][ir])
            k = S * sign * side
            term = k * v * w
            flux[face].append(term)
            dv = _up(r + UNIT * abs(v))
            dw = _up(2.0 * r + 3.0 * UNIT * abs(w) + 2.0 * UNIT * r)
            errors[face].append(_up(abs(k) * (abs(v) * dw + abs(w) * dv + dv * dw)
                                    + gamma(3) * abs(term)))  # fmt: skip
        step_total = 0.0
        for face in faces:
            value = math.fsum(flux[face])
            bound = _up(math.fsum(errors[face]) + gamma(len(flux[face]) + 1)
                        * math.fsum(map(abs, flux[face])))  # fmt: skip
            inflow_low = _down(inflow_low + max(value - bound, 0.0))
            inflow_high = _up(inflow_high + max(value + bound, 0.0))
            step_total += value
        if check:
            now = held()
            worst_gap = max(worst_gap, abs(now - before - step_total))
            at_once, before = max(at_once, now), now
    low_energy, high_energy = energy - energy_bound, energy + energy_bound
    found = {
        "returned": (_down(inflow_low / high_energy), _up(inflow_high / low_energy)),
        "left": test.staggered_energy_sum() / energy,
        "steps": steps,
        "interior": test.cells[0] - 2 * test.layer,
        "width": width,
    }
    if check:
        found["at_once"] = at_once / energy
        found["worst_gap"] = worst_gap / energy
    return found
