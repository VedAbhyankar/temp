"""Creative-mode assumption ledger compatible with `mathematics.core.enforcement.lifting()` (A0.49).

Allows a `Scene` or programmatic run to lift selected non-`HELD` assumptions (`INPUT`,
`PRECONDITION`, `EVENT`) by exact assumption ID, tier prefix, or globally, recording every
triggered refusal with its simulation timestamp and causal message.

Standard library and `mathematics/` only.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Callable, Iterable

from mathematics.core.enforcement import EVENT, HELD, INPUT, KINDS, PRECONDITION

LIFTABLE_KINDS = (INPUT, PRECONDITION, EVENT)


@dataclass(frozen=True)
class LedgerEntry:
    """One recorded assumption refusal that was lifted during a creative-mode run."""

    assumption_id: str
    kind: str
    message: str
    time_s: float | None = None

    def to_dict(self) -> dict:
        return asdict(self)


class AssumptionLedger:
    """Ledger consumed by `mathematics.core.enforcement.lifting(ledger)`.

    Tracks which `(assumption_id, kind)` pairs are lifted and appends a `LedgerEntry` every time
    `enforce()` encounters a lifted failure.
    """

    def __init__(
        self,
        *,
        lifted_ids: Iterable[str] = (),
        lifted_tiers: Iterable[str] = (),
        kinds: Iterable[str] = LIFTABLE_KINDS,
        lift_all: bool = False,
        clock: Callable[[], float] | None = None,
    ):
        self._ids: dict[str, set[str]] = {}
        self._tiers: dict[str, set[str]] = {}
        self._default_kinds = {k for k in kinds if k in LIFTABLE_KINDS}
        self._lift_all = bool(lift_all)
        self._clock = clock
        self.entries: list[LedgerEntry] = []
        for aid in lifted_ids:
            self.lift(aid)
        for tier in lifted_tiers:
            self.lift_tier(tier)

    def lift(self, assumption_id: str, kinds: Iterable[str] | None = None) -> None:
        """Allow `assumption_id` to be lifted for the given non-`HELD` kinds."""
        use = self._default_kinds if kinds is None else {k for k in kinds if k in LIFTABLE_KINDS}
        if not use:
            raise ValueError(f"liftable kinds must be drawn from {LIFTABLE_KINDS} ({HELD!r} stays enforced)")
        self._ids.setdefault(str(assumption_id).strip(), set()).update(use)

    def unlift(self, assumption_id: str) -> None:
        """Stop lifting `assumption_id`."""
        self._ids.pop(str(assumption_id).strip(), None)

    def lift_tier(self, tier: str, kinds: Iterable[str] | None = None) -> None:
        """Allow every liftable check in `tier` (e.g. '2', '5', '13a') to be lifted."""
        use = self._default_kinds if kinds is None else {k for k in kinds if k in LIFTABLE_KINDS}
        self._tiers.setdefault(str(tier).strip().lower(), set()).update(use)

    def lifts(self, assumption_id: str, kind: str) -> bool:
        """Protocol method called by `enforcement.enforce()`."""
        if kind == HELD or kind not in KINDS:
            return False
        if self._lift_all and kind in self._default_kinds:
            return True
        aid = str(assumption_id).strip()
        if kind in self._ids.get(aid, ()):
            return True
        if aid.startswith("A") and "." in aid:
            tier = aid[1:].split(".", 1)[0].lower()
            if kind in self._tiers.get(tier, ()):
                return True
        return False

    def record(self, assumption_id: str, kind: str, message: str) -> None:
        """Protocol method called by `enforcement.enforce()` when a check is lifted."""
        t_val = None
        if self._clock is not None:
            try:
                t_val = float(self._clock())
            except Exception:  # noqa: BLE001
                t_val = None
        self.entries.append(
            LedgerEntry(
                assumption_id=str(assumption_id),
                kind=str(kind),
                message=str(message),
                time_s=t_val,
            )
        )

    @property
    def active_ids(self) -> list[str]:
        return sorted(self._ids)

    @property
    def active_tiers(self) -> list[str]:
        return sorted(self._tiers)

    def to_dict(self) -> dict:
        return {
            "lift_all": self._lift_all,
            "lifted_ids": self.active_ids,
            "lifted_tiers": self.active_tiers,
            "entries": [e.to_dict() for e in self.entries],
        }
