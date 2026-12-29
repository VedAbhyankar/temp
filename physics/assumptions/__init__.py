"""The assumptions registries of the physics engine, one module per tier (`tier5.py`, `tier11a.py`, ...).

Each module declares `ASSUMPTIONS`, `TIER` and `LAYER`, and simulation/epistemic/registry.py finds them here. The
package's own `ASSUMPTIONS` gathers every entry of every module in the order of `MODULES`: by tier (11a
before 11b before 12), then by module name. It is read on first use, so that importing one registry does
not import them all. A new tier's registry is added to `MODULES` (tests/test_assumptions_doc.py checks it).
"""

MODULES = (
    "tier0",
    "tier1",
    "tier2",
    "tier3",
    "tier4",
    "tier5",
    "tier6",
    "tier7",
    "tier8",
    "tier9",
    "tier10",
    "tier11a",
    "tier11b",
    "tier11c",
    "tier11d",
    "tier12",
    "tier12_statistical",
    "tier13a",
    "tier13b",
    "tier14a",
    "tier14b",
    "tier14c",
    "tier14d",
    "tier14e",
    "tier15a",
    "tier15b",
    "tier15c",
    "tier15d",
    "tier16a",
    "tier16b",
    "tier16c",
    "tier17a",
    "tier17b",
    "tier17c",
    "tier17d",
    "tier18a",
    "tier18b",
    "tier18c",
    "tier18d",
    "tier19",
)


def __getattr__(name):
    if name == "ASSUMPTIONS":
        gathered = tuple(
            entry
            for module in MODULES
            for entry in __import__(f"{__name__}.{module}", fromlist=["ASSUMPTIONS"]).ASSUMPTIONS
        )
        globals()["ASSUMPTIONS"] = gathered
        return gathered
    raise AttributeError(name)
