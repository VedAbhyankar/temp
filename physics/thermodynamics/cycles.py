"""Quasi-static processes of an ideal gas, and the engines' cycles built from them.

A gas of N molecules with f quadratic terms each holds U = (f/2) N k T and obeys P V = N k T.
Each leg's work, heat and change of entropy follow from the first law, dU = dQ - P dV, along
a path of equilibrium states (A12.71). A cycle is a list of legs that ends where it began; its
efficiency is its net work over the heat it takes in (A12.72). Carnot's, Otto's, Stirling's
and Diesel's closed forms stand beside the sums, and Curzon and Ahlborn's efficiency at
greatest power beside Carnot's bound. V is a length, an area or a volume, as the gas has 1, 2
or 3 axes. Derivation: docs/notes/tier_notes/tier12.md, "Engines".
"""

TIER = (12, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, require
from mathematics.special.exponential import log, power
from physics.thermodynamics.units import JOULE_PER_KELVIN, KELVIN

KINDS = ("isothermal", "adiabatic", "isochoric", "isobaric")
ONE = Quantity(1.0)


class State:
    """An equilibrium state of the gas: its temperature and its size V; P = N k T / V."""

    __slots__ = ("temperature", "size", "pressure")

    def __init__(self, temperature, size, nk):
        self.temperature, self.size = temperature, size
        self.pressure = nk * temperature / size

    def __repr__(self):
        return f"State(T={self.temperature!r}, V={self.size!r})"


class Leg:
    """One quasi-static process from one state to another, with its first-law books.

    work: done by the gas, the integral of P dV; heat: taken in by the gas; energy: dU;
    entropy: dS = the integral of dQ/T. stored: heat lent to a regenerator and taken back
    within the cycle, counted neither in nor out (A12.72)."""

    __slots__ = ("kind", "start", "end", "work", "heat", "energy", "entropy", "stored")

    def __init__(self, kind, start, end, work, heat, energy, entropy, stored=False):
        self.kind, self.start, self.end = kind, start, end
        self.work, self.heat, self.energy, self.entropy = work, heat, energy, entropy
        self.stored = stored

    def path(self, nk, terms, points=64):
        """(V, P) pairs along the leg, as plain numbers, for a P-V diagram and its area."""
        t1, t2 = self.start.temperature.value, self.end.temperature.value
        v1, v2 = self.start.size.value, self.end.size.value
        out = []
        for i in range(points + 1):
            s = i / points
            if self.kind == "isothermal":
                v = v1 * (v2 / v1) ** s
                t = t1
            elif self.kind == "adiabatic":
                v = v1 * (v2 / v1) ** s
                t = t1 * (v1 / v) ** (2.0 / terms)
            elif self.kind == "isochoric":
                v, t = v1, t1 + s * (t2 - t1)
            else:
                v = v1 + s * (v2 - v1)
                t = t1 * v / v1
            out.append((v, nk.value * t / v))
        return out

    def __repr__(self):
        return f"Leg({self.kind}, W={self.work.value:.6g} J, Q={self.heat.value:.6g} J)"


def _checked(nk, terms, temperatures):
    require(nk, JOULE_PER_KELVIN, "N k")
    if isinstance(terms, bool) or not isinstance(terms, int) or terms < 1:  # A12.71
        raise ValueError(f"a molecule has 1 or more quadratic terms, not {terms!r}")
    for t in temperatures:
        require(t, KELVIN, "a temperature")
        if t.lower <= 0.0:  # A12.71: an absolute temperature lies above zero
            raise ValueError(f"a temperature lies above 0 K, not {t!r}")


def isothermal(nk, terms, temperature, size_from, size_to):
    """At fixed T: W = Q = N k T ln(V2/V1), dU = 0, dS = N k ln(V2/V1) (A12.71)."""
    _checked(nk, terms, [temperature])
    ratio = log(size_to / size_from)
    work = nk * temperature * ratio
    start, end = State(temperature, size_from, nk), State(temperature, size_to, nk)
    return Leg("isothermal", start, end, work, work, 0.0 * work, nk * ratio)


def adiabatic(nk, terms, temperature, size_from, size_to):
    """With no heat: T V^(2/f) is kept, W = (f/2) N k (T1 - T2), dS = 0 (A12.71)."""
    _checked(nk, terms, [temperature])
    end_temperature = temperature * power(size_from / size_to, Quantity(2.0 / terms))
    work = 0.5 * terms * nk * (temperature - end_temperature)
    start, end = State(temperature, size_from, nk), State(end_temperature, size_to, nk)
    return Leg("adiabatic", start, end, work, 0.0 * work, -work, 0.0 * nk)


def isochoric(nk, terms, size, temperature_from, temperature_to, stored=False):
    """At fixed V: W = 0, Q = dU = (f/2) N k (T2 - T1), dS = (f/2) N k ln(T2/T1) (A12.71)."""
    _checked(nk, terms, [temperature_from, temperature_to])
    heat = 0.5 * terms * nk * (temperature_to - temperature_from)
    entropy = 0.5 * terms * nk * log(temperature_to / temperature_from)
    start = State(temperature_from, size, nk)
    end = State(temperature_to, size, nk)
    return Leg("isochoric", start, end, 0.0 * heat, heat, heat, entropy, stored)


def isobaric(nk, terms, size_from, temperature_from, temperature_to):
    """At fixed P: W = N k (T2 - T1), Q = (f/2 + 1) N k (T2 - T1), V2 = V1 T2/T1 (A12.71)."""
    _checked(nk, terms, [temperature_from, temperature_to])
    work = nk * (temperature_to - temperature_from)
    heat = (0.5 * terms + 1.0) * work
    entropy = (0.5 * terms + 1.0) * nk * log(temperature_to / temperature_from)
    start = State(temperature_from, size_from, nk)
    end = State(temperature_to, size_from * temperature_to / temperature_from, nk)
    return Leg("isobaric", start, end, work, heat, heat - work, entropy)


class Cycle:
    """Legs that close: the gas ends where it began (A12.72).

    name: whose cycle; nk, terms: the gas; legs: in order."""

    def __init__(self, name, nk, terms, legs):
        self.name, self.nk, self.terms, self.legs = name, nk, terms, list(legs)
        first, last = self.legs[0].start, self.legs[-1].end
        for a, b in ((first.temperature, last.temperature), (first.size, last.size)):
            if abs(a - b).lower > 0.0:  # A12.72: a cycle returns to its first state
                raise ValueError(f"{name}'s legs end at {b!r}, away from their start {a!r}")
        for leg in self.legs:
            if leg.heat.lower < 0.0 < leg.heat.upper and not leg.stored:  # A12.72
                raise ValueError(f"{leg!r}: its heat may be taken in or given out")

    def net_work(self):
        """The work done by the gas over one turn: the area the cycle encloses on P-V."""
        return _total([leg.work for leg in self.legs])

    def heat_in(self):
        """The heat taken in from outside over one turn (A12.72)."""
        return _total([leg.heat for leg in self.legs if leg.heat.value > 0 and not leg.stored])

    def heat_out(self):
        """The heat given out over one turn, as a positive amount (A12.72)."""
        return -_total([leg.heat for leg in self.legs if leg.heat.value < 0 and not leg.stored])

    def efficiency(self):
        """eta = W / Q_in: the share of the heat taken in that leaves as work (A12.72)."""
        return self.net_work() / self.heat_in()

    def energy_change(self):
        """The sum of dU over the legs: zero within its range for a closed cycle."""
        return _total([leg.energy for leg in self.legs])

    def entropy_change(self):
        """The sum of dS over the legs: Clausius's integral of dQ/T, zero when reversible."""
        return _total([leg.entropy for leg in self.legs])

    def reversed(self):
        """The cycle run backwards, a refrigerator: every leg's work, heat and dS negated."""
        legs = [
            Leg(leg.kind, leg.end, leg.start, -leg.work, -leg.heat, -leg.energy, -leg.entropy,
                leg.stored)  # fmt: skip
            for leg in reversed(self.legs)
        ]
        return Cycle(f"{self.name}, reversed", self.nk, self.terms, legs)

    def path(self, points=64):
        """(V, P) pairs around the cycle, leg after leg."""
        return [pair for leg in self.legs for pair in leg.path(self.nk, self.terms, points)]


def _total(values):
    total = None
    for v in values:
        total = v if total is None else total + v
    return total


def carnot(nk, terms, hot, cold, size_from, size_to):
    """Carnot's cycle: isothermal expansion at T_h from V1 to V2, adiabatic expansion to T_c,
    isothermal compression at T_c, adiabatic compression back to V1."""
    _checked(nk, terms, [hot, cold])
    stretch = power(hot / cold, Quantity(0.5 * terms))  # V3/V2 = V4/V1 = (T_h/T_c)^(f/2)
    legs = [
        isothermal(nk, terms, hot, size_from, size_to),
        adiabatic(nk, terms, hot, size_to, size_to * stretch),
        isothermal(nk, terms, cold, size_to * stretch, size_from * stretch),
        adiabatic(nk, terms, cold, size_from * stretch, size_from),
    ]
    return Cycle("Carnot", nk, terms, legs)


def otto(nk, terms, coldest, size, ratio, hottest):
    """Otto's cycle: adiabatic compression of V by `ratio` from T_1, heating at the smallest
    volume to T_3, adiabatic expansion, cooling at the largest volume back to T_1."""
    _checked(nk, terms, [coldest, hottest])
    small = size / ratio
    squeeze = adiabatic(nk, terms, coldest, size, small)
    if not squeeze.end.temperature.upper < hottest.lower:  # A12.72: the heating heats
        raise ValueError(f"compression alone reaches {squeeze.end.temperature!r}, above T_3")
    expand = adiabatic(nk, terms, hottest, small, size)
    heat = isochoric(nk, terms, small, squeeze.end.temperature, hottest)
    cool = isochoric(nk, terms, size, expand.end.temperature, coldest)
    return Cycle("Otto", nk, terms, [squeeze, heat, expand, cool])


def stirling(nk, terms, hot, cold, size_from, size_to, regenerator=True):
    """Stirling's cycle: isothermal expansion at T_h, cooling at the larger volume, isothermal
    compression at T_c, heating at the smaller volume. With a regenerator, the heat given
    out in the cooling is stored and given back in the heating (A12.72)."""
    _checked(nk, terms, [hot, cold])
    legs = [
        isothermal(nk, terms, hot, size_from, size_to),
        isochoric(nk, terms, size_to, hot, cold, stored=regenerator),
        isothermal(nk, terms, cold, size_to, size_from),
        isochoric(nk, terms, size_from, cold, hot, stored=regenerator),
    ]
    return Cycle("Stirling" + (" with a regenerator" if regenerator else ""), nk, terms, legs)


def diesel(nk, terms, coldest, size, ratio, cutoff):
    """Diesel's cycle: adiabatic compression by `ratio`, heating at fixed pressure while V
    grows by the cut-off ratio, adiabatic expansion, cooling at the largest volume."""
    _checked(nk, terms, [coldest])
    small = size / ratio
    squeeze = adiabatic(nk, terms, coldest, size, small)
    t2 = squeeze.end.temperature
    burn = isobaric(nk, terms, small, t2, t2 * cutoff)
    expand = adiabatic(nk, terms, burn.end.temperature, burn.end.size, size)
    cool = isochoric(nk, terms, size, expand.end.temperature, coldest)
    return Cycle("Diesel", nk, terms, [squeeze, burn, expand, cool])


def carnot_efficiency(hot, cold):
    """Carnot's bound on every engine between two temperatures: eta = 1 - T_c / T_h."""
    return ONE - cold / hot


def otto_efficiency(ratio, terms):
    """eta = 1 - r^(1 - gamma), gamma = 1 + 2/f: Otto's cycle at compression ratio r."""
    return ONE - power(ratio, Quantity(-2.0 / terms))


def stirling_efficiency(hot, cold, ratio, terms, regenerator=True):
    """Carnot's eta with a regenerator; without one,
    eta = (T_h - T_c) ln r / (T_h ln r + (f/2)(T_h - T_c))."""
    if regenerator:
        return carnot_efficiency(hot, cold)
    spread = log(ratio)
    return (hot - cold) * spread / (hot * spread + 0.5 * terms * (hot - cold))


def diesel_efficiency(ratio, cutoff, terms):
    """eta = 1 - (rho^gamma - 1) / (gamma (rho - 1) r^(gamma - 1)), rho the cut-off ratio."""
    gamma = Quantity(1.0 + 2.0 / terms)
    top = power(cutoff, gamma) - ONE
    return ONE - top / (gamma * (cutoff - ONE) * power(ratio, gamma - ONE))


def curzon_ahlborn(hot, cold):
    """The efficiency of an engine run at its greatest power, its heat crossing finite
    conductances: eta = 1 - sqrt(T_c / T_h) (Curzon and Ahlborn, 1975)."""
    return ONE - power(cold / hot, Quantity(0.5))


def refrigerator_performance(hot, cold):
    """Carnot's bound on a refrigerator: the heat drawn from the cold over the work,
    T_c / (T_h - T_c)."""
    return cold / (hot - cold)


def adiabatic_exponent(terms):
    """gamma = C_P / C_V = 1 + 2/f for an ideal gas whose molecules hold f quadratic terms."""
    return Quantity(1.0 + 2.0 / terms, DIMENSIONLESS)
