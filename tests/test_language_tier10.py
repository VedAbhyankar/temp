"""Tier 10's statements with no row of their own: the watch of arrival (W3's watch_arrival, A9.22), and every program
of the Tier 10 corpus checks. The rows `system`, `twin`, `phase_cloud` and `section` were removed on 2026-12-25
(docs/language/design_review.md, D12); their kinds are the programs of worlds/action/catalog/.
"""

from pathlib import Path

from simulation.language.lowering import lower
from simulation.language import pipeline
from simulation.language.analysis import run

CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier10"
HEADER = 'scene "Tier 10 check"\naxes 1\ntier 10\nstep 0.01 s\n'
STOP = "stop at 1 s\n"  # every program states its stop (E604); the arrival's own program stops at its watch


def _stopped(text):
    return text if "\nstop " in text else text + STOP


def test_the_watch_of_arrival_lowers_to_watch_arrival_on_a_line():
    """A9.22: `watch W: B.displacement reaches D` is the moment the body first passes its place now moved by D."""
    text = (HEADER + "body Bead\n  place 0 m\n  velocity 1 m/s\n"
            "watch arrive: Bead.displacement reaches 0.5 m\n" + STOP)
    form = lower.lower(_stopped(text), file="example.scene")
    calls = [call for call in form.calls if call.method == "watch_arrival"]
    assert len(calls) == 1
    assert set(calls[0].args) == {"object_id", "displacement", "axis"}
    assert calls[0].args["axis"].value.word == "none", "on a line the axis is None (W3)"


def test_the_watch_of_arrival_finds_the_moment_the_body_passes_its_moved_place():
    text = (HEADER + "body Bead\n  place 0 m\n  velocity 1 m/s\n"
            "watch arrive: Bead.displacement reaches 0.5 m\nstop when arrive\n")
    result = run.run(lower.lower(_stopped(text), file="example.scene"))
    assert result.errors == ()
    watch = result.names[("watch", "arrive")]
    occurrences = result.scene.occurrences(watch)
    assert len(occurrences) == 1, occurrences
    window = occurrences[0].window  # the moment proven to hold the arrival: x = 0.5 m at 1 m/s, so t = 0.5 s
    assert window is not None and window.lower <= 0.5 <= window.upper, occurrences[0]


def test_every_tier10_corpus_program_checks():
    for path in sorted(CORPUS.glob("*.scene")):
        checked = pipeline.check(path.read_text(encoding="utf-8"), file=path.name)
        assert [error.code for error in checked.errors] == [], path.name
