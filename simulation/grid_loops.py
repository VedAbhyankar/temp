"""Ampere's law and Maxwell's on a loop of a Yee grid: the charging capacitor's reading.

A square loop lies in a plane across the z axis of a grid in space, round a patch of E_z
places. Its circulation of B is read from the c B_x and c B_y on its four sides. Through the
flat patch it bounds pass the conduction current, read from the sources, and the
displacement current eps0 dPhi/dt, read from the change of E_z over the grid's last step.
On the grid the Ampere-Maxwell half-step makes the change of the patch's E equal S times the
circulation less the current's kicks, so the circulation equals mu0 (I + eps0 dPhi/dt) to the
rounding, on every patch. Ampere's law of 1826 asks mu0 I alone. Derivation:
docs/tier_notes/tier11c.md, "The historical presets".
"""

import math

from engine.tier11c_fields_that_move.yee import MU0


def _patch(centre, half):
    i, j = centre
    return range(i - half, i + half + 1), range(j - half, j + half + 1)


def circulation(grid, k, centre, half):
    """The loop integral of B, in T m, counterclockwise round the patch of E_z places (i, j, k)
    with |i - centre_i| and |j - centre_j| at most `half`, at the time of c B:
        sum over the sides of B . dl, the loop's corners half a cell outside the patch."""
    xs, ys = _patch(centre, half)
    i0, i1, j0, j1 = xs[0], xs[-1], ys[0], ys[-1]
    by, bx = grid.cB[1], grid.cB[0]
    flat = grid.flat
    total = math.fsum(
        [by[flat((i1, j, k))] - by[flat((i0 - 1, j, k))] for j in ys]
        + [bx[flat((i, j0 - 1, k))] - bx[flat((i, j1, k))] for i in xs]
    )
    return total * grid.cell / grid.speed


def last_change_of_flux(grid, k, centre, half, kicks):
    """dPhi/dt of E_z through the patch over the grid's last step, in V m / s: the change the
    last Ampere-Maxwell half-step made, S times the curl of c B less the current's kicks
    (`kicks`, as the grid's sources gave them), summed times ds^2 / dt."""
    xs, ys = _patch(centre, half)
    pending = grid.pending_curl("ampere")[2]
    change = math.fsum(
        pending[grid.flat((i, j, k))] - kicks.get((2, grid.flat((i, j, k))), 0.0)
        for i in xs
        for j in ys
    )
    return change * grid.cell * grid.cell / grid.dt


def current_through(kicks, grid, k, centre, half):
    """The conduction current through the patch, in A: each kick (dt / eps0) J times eps0 ds^2
    / dt."""
    xs, ys = _patch(centre, half)
    total = math.fsum(kicks.get((2, grid.flat((i, j, k))), 0.0) for i in xs for j in ys)
    return total * grid.eps0 * grid.cell * grid.cell / grid.dt


def loop_reading(scene, grid_name, k, centre, half):
    """{circulation, ampere, maxwell} in T m for the loop round the patch: the grid's loop
    integral of B, Ampere's mu0 I and Maxwell's mu0 (I + eps0 dPhi/dt), with I and the
    current the sources gave at the grid's last step."""
    space = scene.moving_fields
    grid = space.grids[grid_name]
    kicks, t = {}, grid.time - 0.5 * grid.dt  # the last step's current, at its half step
    for source in space.sources:
        if source.grid == grid_name:
            grid.current_kicks(source.component, source.at, source.strength(t), kicks)
    current = current_through(kicks, grid, k, centre, half)
    flux_rate = last_change_of_flux(grid, k, centre, half, kicks)
    return {
        "circulation": circulation(grid, k, centre, half),
        "ampere": MU0 * current,
        "maxwell": MU0 * (current + grid.eps0 * flux_rate),
        "current": current,
        "displacement": grid.eps0 * flux_rate,
    }
