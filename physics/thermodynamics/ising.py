"""The Ising model: spins of +1 and -1 on a lattice, each coupled to its nearest neighbours.

    E = -J sum over neighbour pairs of s_i s_j - mu B sum of s_i

A lattice of `side` sites along each of `axes` axes, closed on itself (periodic), so each
site has 2 x axes neighbours. Temperature and field are reduced: t = kT/J and h = mu B/J,
so a lattice has no units of its own (A12.63). It is sampled at a temperature by
Metropolis's single flips or by Wolff's clusters, each reading uniform numbers from a
stream it is given (A12.64). Its energy and magnetization are kept as whole numbers
and changed exactly at each flip.

Derivation: docs/notes/tier_notes/tier12.md, "The Ising model".
"""

TIER = (12, "")  # the tier that introduced this module

import math

ALGORITHMS = ("metropolis", "wolff")


class SpinLattice:
    """Spins of +1 and -1 on a periodic lattice: `side` sites along each of `axes` axes.

    spins: a list in row-major order, or None for every spin up. The energy is held in
    units of J and the magnetization as the sum of the spins, both whole numbers while
    the field is zero (A12.63)."""

    def __init__(self, side, axes, spins=None):
        if side < 2 or axes < 1:  # A12.63
            raise ValueError(
                f"a lattice has at least 2 sites a side and 1 axis, not {side}, {axes}"
            )
        self.side, self.axes = side, axes
        self.count = side**axes
        self.spins = list(spins) if spins is not None else [1] * self.count
        if len(self.spins) != self.count or any(s not in (1, -1) for s in self.spins):
            raise ValueError("a lattice's spins are +1 or -1, one a site")  # A12.63
        self.neighbours = neighbour_table(side, axes)
        self.bond_sum = self._bond_sum()
        self.magnetization = sum(self.spins)

    def _bond_sum(self):
        """The sum over neighbour pairs of s_i s_j, each pair counted once."""
        total = 0
        for i, s in enumerate(self.spins):
            for j in self.neighbours[i][: self.axes]:  # the forward neighbour on each axis
                total += s * self.spins[j]
        return total

    def energy(self, field=0.0):
        """E/J = -(bond sum) - h M."""
        return -self.bond_sum - field * self.magnetization

    def flip(self, i):
        """Turn spin i over, keeping the bond sum and the magnetization exact."""
        s = self.spins[i]
        local = sum(self.spins[j] for j in self.neighbours[i])
        self.spins[i] = -s
        self.bond_sum -= 2 * s * local
        self.magnetization -= 2 * s

    def copy(self):
        twin = SpinLattice.__new__(SpinLattice)
        twin.side, twin.axes, twin.count = self.side, self.axes, self.count
        twin.spins, twin.neighbours = list(self.spins), self.neighbours
        twin.bond_sum, twin.magnetization = self.bond_sum, self.magnetization
        return twin


_TABLES = {}


def neighbour_table(side, axes):
    """For each site, its 2 x axes neighbours on the periodic lattice: the forward one along
    each axis first, then the backward ones (A12.63)."""
    key = (side, axes)
    if key not in _TABLES:
        count, strides = side**axes, [side**k for k in range(axes)]
        table = []
        for i in range(count):
            forward, backward = [], []
            for stride in strides:
                place = (i // stride) % side
                forward.append(i + ((place + 1) % side - place) * stride)
                backward.append(i + ((place - 1) % side - place) * stride)
            table.append(tuple(forward + backward))
        _TABLES[key] = table
    return _TABLES[key]


def acceptance(axes, temperature, field):
    """Metropolis's acceptance of a flip, min(1, e^(-dE/kT)), for each spin and each sum of
    its neighbours: table[(s + 1)//2][(S + 2 axes)//2], dE/J = 2 s (S + h) (A12.64).

    The exponential is binary64's, within a few ulps of the exact value: the chain samples
    a temperature within 1e-15 of its own share of t (A12.64)."""
    table = []
    for s in (-1, 1):
        row = []
        for total in range(-2 * axes, 2 * axes + 1, 2):
            rise = 2.0 * s * (total + field)
            row.append(1.0 if rise <= 0.0 else math.exp(-rise / temperature))
        table.append(row)
    return table


def metropolis_sweep(lattice, temperature, field, uniforms, table=None):
    """One sweep: as many attempted flips as sites, each at a site drawn at random, accepted
    with probability min(1, e^(-dE/kT)) (Metropolis et al. 1953; A12.64). Returns the
    number of flips accepted."""
    if temperature <= 0.0:  # A12.63
        raise ValueError(f"a temperature kT/J is above zero, not {temperature}")
    table = table or acceptance(lattice.axes, temperature, field)
    spins, neighbours, count, axes = lattice.spins, lattice.neighbours, lattice.count, lattice.axes
    accepted, bond_change, moment_change = 0, 0, 0
    for _ in range(count):
        i = int(uniforms() * count)
        s = spins[i]
        local = 0
        for j in neighbours[i]:
            local += spins[j]
        chance = table[(s + 1) >> 1][(local + 2 * axes) >> 1]
        if chance >= 1.0 or uniforms() < chance:  # A12.64: detailed balance
            spins[i] = -s
            bond_change -= 2 * s * local
            moment_change -= 2 * s
            accepted += 1
    lattice.bond_sum += bond_change
    lattice.magnetization += moment_change
    return accepted


def wolff_step(lattice, temperature, uniforms):
    """One cluster flip in zero field: a site drawn at random, its cluster grown by adding
    each aligned neighbour with probability 1 - e^(-2J/kT), and the whole cluster turned
    over (U. Wolff, Phys. Rev. Lett. 62, 361 (1989); A12.64). Returns the cluster's size."""
    if temperature <= 0.0:  # A12.63
        raise ValueError(f"a temperature kT/J is above zero, not {temperature}")
    joining = -math.expm1(-2.0 / temperature)  # A12.64: the bond's chance to join the cluster
    spins, neighbours = lattice.spins, lattice.neighbours
    seed = int(uniforms() * lattice.count)
    sign = spins[seed]
    spins[seed] = -sign
    stack, members = [seed], [seed]
    while stack:
        k = stack.pop()
        for j in neighbours[k]:
            if spins[j] == sign and uniforms() < joining:
                spins[j] = -sign
                stack.append(j)
                members.append(j)
    inside = set(members)
    outside_sum = 0  # each bond leaving the cluster turns from sign s_j to -sign s_j
    for k in members:
        for j in neighbours[k]:
            if j not in inside:
                outside_sum += spins[j]
    lattice.bond_sum -= 2 * sign * outside_sum
    lattice.magnetization -= 2 * sign * len(members)
    return len(members)


def wolff_sweep(lattice, temperature, uniforms, clusters):
    """A fixed number of cluster flips (A12.64). The number is fixed before the sweep: a
    sweep ended at the cluster that brings the turned spins to the lattice's count would stop
    at a moment chosen by the state, and favour states that make large clusters."""
    sizes = [wolff_step(lattice, temperature, uniforms) for _ in range(clusters)]
    return sum(sizes)


def clusters_per_sweep(lattice, temperature, uniforms, trials=50):
    """The number of Wolff clusters that turn about as many spins as the lattice holds:
    count / (mean cluster size over `trials` clusters), at least 1. The trial clusters are
    part of the run's settling (A12.64)."""
    sizes = [wolff_step(lattice, temperature, uniforms) for _ in range(trials)]
    return max(1, round(lattice.count * trials / sum(sizes)))


def sweep(lattice, algorithm, temperature, field, uniforms, table=None, clusters=1):
    """One sweep by the named algorithm; Wolff's needs zero field and its fixed number of
    clusters (A12.64)."""
    if algorithm == "metropolis":
        return metropolis_sweep(lattice, temperature, field, uniforms, table)
    if algorithm == "wolff":
        if field != 0.0:  # A12.64: a cluster flip ignores the field's energy
            raise ValueError("Wolff's cluster flips sample zero field alone; use Metropolis")
        return wolff_sweep(lattice, temperature, uniforms, clusters)
    raise ValueError(f"an algorithm is one of {ALGORITHMS}, not {algorithm!r}")


def correlation(lattice, distance):
    """The spin-spin correlation at `distance` along the axes, averaged over every site and
    axis: <s_i s_(i + r e_k)>."""
    side, axes, spins = lattice.side, lattice.axes, lattice.spins
    total = 0
    for k in range(axes):
        stride = side**k
        for i in range(lattice.count):
            place = (i // stride) % side
            j = i + ((place + distance) % side - place) * stride
            total += spins[i] * spins[j]
    return total / (lattice.count * axes)
