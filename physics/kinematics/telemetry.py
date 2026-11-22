"""The telemetry registry: every quantity the implemented tiers compute about a body.

Each tier registers the quantities it computes, once, and a body's telemetry() reads
them out together (spec: Simulation & Telemetry Layer). An entry is never replaced or
removed (A1.12). Tier 1 registers position, velocity, acceleration and speed.
"""

TIER = (1, "")  # the tier that introduced this module


class TelemetryEntry:
    """One registered quantity: its name, tier, kind of body, meaning, and how to read it."""

    __slots__ = ("name", "tier", "kind", "meaning", "read")

    def __init__(self, name, tier, kind, meaning, read):
        self.name, self.tier, self.kind, self.meaning, self.read = name, tier, kind, meaning, read

    def __repr__(self):
        return f"TelemetryEntry({self.name!r}, tier {self.tier})"


class TelemetryRegistry:
    """The registered quantities, in the order registered."""

    def __init__(self):
        self._entries = []

    def register(self, name, tier, kind, meaning, read):
        """Add a quantity; one already registered for that kind of body is refused (A1.12)."""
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
