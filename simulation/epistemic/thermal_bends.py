"""The assumptions of Tier 12 a scene may bend, each registered with its rule (A0.43).

- A12.3: molecules meet. Bent, a gas's discs pass through one another: no collision ever
  shares energy among them, and a gas started at one speed keeps it.
- A12.83: erasing a bit costs k T ln 2 at least (Landauer). Bent, the demon's memory is
  wiped for nothing, and Szilard's engine turns a single bath's heat into work.
- A12.90: the liquid kicks a grain. Bent, its molecules pass through a Brownian grain, which
  keeps the velocity it was drawn with at T and flies straight.

Each check that enforces an assumption reads the scene's rule on its own line: the gas in
simulation/gases.py, the demon in simulation/demon.py, the grains in simulation/brownian.py.
None withdraws a conservation law: energy and momentum are kept at every wall and stroke.
What each bends is a statistical law, equipartition or the second law, read in the
readings. The contract: docs/notes/UNIVERSES.md.
"""

from simulation.mixins import brownian
from simulation.epistemic import universe


def _switch(on):
    if not isinstance(on, bool):
        raise ValueError(f"on (True) or off (False), not {on!r}")
    return on


# --- A12.3: molecules meet -----------------------------------------------------------------


def _meet_rule(on):
    if on:
        return "two molecules that touch collide, elastically, along their line of centres"
    return "molecules pass through one another: no two ever collide"


def _meet_changed(scene):
    """Each gas rebuilt from its seed with its discs meeting or not (A12.3)."""
    for gas in scene.gases():
        gas.meet = scene.rule("A12.3")  # A12.3, as the universe has it
        gas.build()


universe.register_bend(
    "A12.3",
    "Molecules meet",
    tier=12,
    ours="two molecules that touch collide, elastically, along their line of centres",
    parameter="collisions",
    kind="switch",
    ours_value=True,
    allowed="on or off",
    meaning="Off, the discs of a gas pass through one another and meet only the walls. "
    "Nothing shares energy between molecules: a gas started at one speed keeps that speed "
    "for ever, and Maxwell's distribution never comes. Energy and momentum at the walls are kept.",
    checked=_switch,
    rule=_meet_rule,
    changed=_meet_changed,
)


# --- A12.83: the price of a bit (Landauer) --------------------------------------------------


def _price_rule(on):
    if on:
        return "erasing one bit gives at least k T ln 2 of heat to the surroundings"
    return "a memory is wiped for nothing: erasing a bit costs no work and gives no heat"


def _price_changed(scene):
    """Each demon's erasure priced as the universe has it, back at its start (A12.83)."""
    for system in scene.systems():
        if system.kind == "szilard engine":
            system.set_price(scene.rule("A12.83"))  # A12.83, as the universe has it
            system.reset()


universe.register_bend(
    "A12.83",
    "Erasing a bit costs k T ln 2",
    tier=12,
    ours="erasing one bit gives at least k T ln 2 of heat to the surroundings",
    parameter="the price of a bit",
    kind="switch",
    ours_value=True,
    allowed="on or off",
    meaning="Off, the demon's memory is reset to a standard state with no work and no heat. "
    "Szilard's engine then draws k T ln 2 of work a turn from a single bath and pays nothing: "
    "Kelvin's statement of the second law fails, with every stroke's books still balanced.",
    checked=_switch,
    rule=_price_rule,
    changed=_price_changed,
)


# --- A12.90: the liquid kicks a grain ------------------------------------------------------


def _kicks_rule(on):
    if on:
        return "a grain in a liquid is kicked by its molecules and dragged by it, D = k T / ζ"
    return "a liquid's molecules pass through a grain: it keeps its velocity and flies straight"


universe.register_bend(
    "A12.90",
    "The liquid kicks its grains",
    tier=12,
    ours="a grain in a liquid is kicked by its molecules and dragged by it, D = k T / ζ",
    parameter="the kicks",
    kind="switch",
    ours_value=True,
    allowed="on or off",
    meaning="Off, the liquid's molecules pass through each Brownian grain: no kick, no drag. "
    "A grain keeps the velocity it was drawn with at T, so its distance grows in proportion to t, "
    "and Einstein's relation counts no atoms.",
    checked=_switch,
    rule=_kicks_rule,
    changed=brownian.kicks_changed,
)
