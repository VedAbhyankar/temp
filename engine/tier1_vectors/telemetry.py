"""The telemetry registry: every quantity the implemented tiers can compute
about a body, registered once by the tier that computes it, and read out
together by the body's telemetry() (spec: Simulation & Telemetry Layer).

It opens at Tier 1, with position, velocity, acceleration and speed. A later
tier adds its own entries; none is ever replaced or removed (A1.12), so a
quantity appears in a body's telemetry exactly when some tier has the code
that computes it.
"""


class TelemetryEntry:
    """One registered quantity: its name, the tier that computes it, the kind of
    body it applies to, what it means, and how to read it from such a body."""

    __slots__ = ("name", "tier", "kind", "meaning", "read")

    def __init__(self, name, tier, kind, meaning, read):
        self.name, self.tier, self.kind, self.meaning, self.read = name, tier, kind, meaning, read

    def __repr__(self):
        return f"TelemetryEntry({self.name!r}, tier {self.tier})"


class TelemetryRegistry:
    def __init__(self):
        self._entries = []

    def register(self, name, tier, kind, meaning, read):
        """Add a quantity; one already registered for that kind of body is
        refused, and the first entry stays (A1.12)."""
        if any(e.name == name and issubclass(kind, e.kind) for e in self._entries):
            raise ValueError(
                f"{name!r} is already registered for {kind.__name__}: entries only grow"
            )
        self._entries.append(TelemetryEntry(name, tier, kind, meaning, read))

    def entries(self, kind=None):
        """Every entry, or every one applying to bodies of `kind`, in the order registered."""
        return [e for e in self._entries if kind is None or issubclass(kind, e.kind)]

    def read(self, body):
        """Every registered quantity of `body`, by name, in the order registered."""
        return {e.name: e.read(body) for e in self._entries if isinstance(body, e.kind)}


TELEMETRY = TelemetryRegistry()
