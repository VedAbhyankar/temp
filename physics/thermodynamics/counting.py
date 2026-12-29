"""Systems small enough to count: entropy as the logarithm of a number of arrangements, the
second law as a tendency, and the arrow of time in a model that runs backwards exactly.

- Einstein's solid: N oscillators sharing q quanta in Omega(N, q) = C(q + N - 1, q) ways.
  Two solids that trade quanta at random visit every arrangement of the pair equally often
  (A12.77), so the share of the time they spend with q_A quanta in the first is
  Omega_A Omega_B over the total.
- Ehrenfest's urns: N numbered balls in two urns; each tick one ball, chosen at random,
  changes urn. The count in the first urn relaxes toward N/2 and fluctuates about it by
  sqrt(N)/2, and every state returns: the state with n balls, on average after
  2^N / C(N, n) ticks (Kac, 1947).
- Kac's ring: N balls on a ring of N sites, some edges marked; each tick every ball moves one
  site on, and a ball that crosses a marked edge changes colour. The motion is deterministic
  and reversible, and returns to its start after N ticks if the marks are even in number,
  2N if odd (A12.78).

Every count is a whole number held exactly; its logarithm carries a proven range (A12.61).
Derivation: docs/notes/tier_notes/tier12.md, "Entropy counted".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.special.exponential import log_of_whole


def einstein_multiplicity(oscillators, quanta):
    """Omega(N, q) = C(q + N - 1, q): the ways N oscillators hold q quanta, exact (A12.77)."""
    if oscillators < 1 or quanta < 0:  # A12.77
        raise ValueError(f"a solid of {oscillators} oscillators cannot hold {quanta} quanta")
    return math.comb(quanta + oscillators - 1, quanta)


def entropy(count):
    """S/k = ln Omega, with its proven range, for a whole count Omega of 1 or more."""
    return log_of_whole(count)


def pair_table(first, second, quanta):
    """[(q_A, Omega_A Omega_B)] for every share q_A of the quanta: the pair's arrangements by
    macrostate, exact whole numbers (A12.77)."""
    return [
        (q, einstein_multiplicity(first, q) * einstein_multiplicity(second, quanta - q))
        for q in range(quanta + 1)
    ]


def pair_probabilities(first, second, quanta):
    """The share of the pair's arrangements with q_A quanta in the first solid, for each q_A:
    exact counts divided by their exact total, then rounded once."""
    table = pair_table(first, second, quanta)
    total = sum(count for _, count in table)
    return [count / total for _, count in table]


def solid_temperature(oscillators, quanta):
    """kT/epsilon of a solid from 1/T = dS/dU, the derivative taken as the exact difference
    ln Omega(N, q + 1) - ln Omega(N, q) = ln((q + N)/(q + 1))."""
    return 1.0 / math.log((quanta + oscillators) / (quanta + 1))


class EinsteinPair:
    """Two Einstein solids in contact: oscillators 0 to N_A - 1 are the first solid's.

    A tick offers `moves` hops: an oscillator chosen at random gives one quantum, if it has
    one, to an oscillator chosen at random. Each hop and its reverse are offered with the
    same chance, so every arrangement of the pair is visited equally often (A12.77)."""

    def __init__(self, first, second, quanta_first, quanta_second):
        if first < 1 or second < 1 or quanta_first < 0 or quanta_second < 0:  # A12.77
            raise ValueError("each solid has an oscillator and 0 or more quanta")
        self.first, self.second = first, second
        self.levels = [0] * (first + second)
        for k in range(quanta_first):
            self.levels[k % first] += 1
        for k in range(quanta_second):
            self.levels[first + k % second] += 1
        self.quanta = quanta_first + quanta_second
        self.quanta_first = quanta_first

    def hop(self, uniform):
        """One offered hop; uniform: the simulation's stream of numbers in [0, 1) (A12.18)."""
        count = len(self.levels)
        giver = min(int(uniform() * count), count - 1)
        taker = min(int(uniform() * count), count - 1)
        if self.levels[giver] == 0 or giver == taker:
            return
        self.levels[giver] -= 1
        self.levels[taker] += 1
        self.quanta_first += (taker < self.first) - (giver < self.first)

    def multiplicity(self):
        """Omega_A Omega_B of the present macrostate, exact."""
        return einstein_multiplicity(self.first, self.quanta_first) * einstein_multiplicity(
            self.second, self.quanta - self.quanta_first
        )


class Urns:
    """Ehrenfest's two urns: `count` balls, a list of which urn each is in (0 or 1)."""

    def __init__(self, count, in_first):
        if not 0 <= in_first <= count:  # A12.77
            raise ValueError(f"{in_first} balls in the first urn of {count}")
        self.places = [0] * in_first + [1] * (count - in_first)
        self.in_first = in_first

    def tick(self, uniform):
        """One ball, chosen at random, changes urn (A12.18)."""
        ball = min(int(uniform() * len(self.places)), len(self.places) - 1)
        self.in_first += 1 if self.places[ball] else -1
        self.places[ball] ^= 1

    def multiplicity(self):
        """C(N, n): the ways to choose which n balls are in the first urn."""
        return math.comb(len(self.places), self.in_first)


def mean_recurrence(count, in_first):
    """Kac's mean time between visits to the state with n of N balls in the first urn:
    2^N / C(N, n) ticks, the inverse of its share of the stationary distribution."""
    return 2**count / math.comb(count, in_first)


def urn_relaxation(count, start, ticks):
    """The mean count in the first urn after `ticks`: N/2 + (n_0 - N/2)(1 - 2/N)^t."""
    return 0.5 * count + (start - 0.5 * count) * (1.0 - 2.0 / count) ** ticks


class KacRing:
    """Kac's ring: colours (0 white, 1 black) on N sites and a set of marked edges; the edge
    k joins site k to site k + 1. A tick moves every ball one site on, forward or backward,
    changing the colour of each ball that crosses a marked edge (A12.78)."""

    def __init__(self, colours, marked):
        self.colours, self.marked = list(colours), [bool(m) for m in marked]
        if len(self.colours) != len(self.marked) or len(self.colours) < 2:  # A12.78
            raise ValueError("a ring has as many edges as sites, and at least two")
        self.direction, self.ticks = 1, 0

    def tick(self):
        """Every ball one site on in the present direction; exact, integer arithmetic."""
        n, c, m = len(self.colours), self.colours, self.marked
        if self.direction > 0:
            self.colours = [c[k - 1] ^ m[k - 1] for k in range(n)]
        else:
            self.colours = [c[(k + 1) % n] ^ m[k] for k in range(n)]
        self.ticks += self.direction

    def reverse(self):
        """Every ball's motion turned round: the next ticks undo the last ones (A12.78)."""
        self.direction = -self.direction

    def difference(self):
        """(black - white) / N: the ring's macrostate."""
        black = sum(self.colours)
        return (2 * black - len(self.colours)) / len(self.colours)


def kac_prediction(marked_share, start, ticks):
    """Boltzmann's count of the ring, every ball's crossing taken as independent of its
    colour (the Stosszahlansatz): delta(t) = (1 - 2 mu)^t delta(0)."""
    return (1.0 - 2.0 * marked_share) ** ticks * start
