"""Tier 5 - a reset puts every body of a gravitating system back at its start, and the World that steps them is made
from the fresh bodies (A0.24).

Jupiter and its four Galilean moons, from worlds/tier5/GALILEAN_MOONS.scene, step 900 s. The step after a reset is the
first step of the scene as built: each moon's velocity turns by the same amount, and the momentum and the angular
momentum stay kept. (The World was made inside the reset's loop over the bodies, from Jupiter's fresh particle and the
moons' particles of the run before: the moons stood still, and the laws read BROKEN at 900 s.)"""

from pathlib import Path

from mathematics.core.quantity import agrees
from simulation.language.analysis import run as language_run

PROGRAM = Path(__file__).resolve().parents[1] / "worlds" / "tier5" / "GALILEAN_MOONS.scene"


def _built():
    built = language_run.build(PROGRAM.read_text(encoding="utf-8"), file=str(PROGRAM), folder=PROGRAM.parent)
    assert built.ok
    return built.scene


def test_the_step_after_a_reset_is_the_first_step_of_the_scene_as_built():
    fresh, again = _built(), _built()
    again.step()
    again.reset()
    fresh.step()
    again.step()
    for first, second in zip(fresh.objects(), again.objects()):
        for one, other in zip((*first.particle.x, *first.particle.v), (*second.particle.x, *second.particle.v)):
            assert agrees(one, other)
    assert again.law_breaks() == {}
