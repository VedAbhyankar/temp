"""Each catalogue system written with the action's rows, against the catalogue's own run (decision A8.7).

    python tools/bench/catalog_parity.py               every program of worlds/action/catalog/
    python tools/bench/catalog_parity.py PENDULUM      one program, by its key
    python tools/bench/catalog_parity.py FOUCAULT_PANTHEON   a preset (PRESETS): its program in the corpus, its own run

A program of worlds/action/catalog/ writes one system of physics/analytical/catalog.py (KINDS) with the rows
`coordinate`, `particle`, `potential`, `lagrangian` and `hamiltonian`. The tool runs the program to its stop. It then
makes the catalogue's system of the same kind on a fresh Scene, with the program's start, integrator, substep, step
and stop, and runs it. It compares the coordinates q and the momenta p at the stop.

The verdicts, one line per program, as a terse table:
    equal         q and p equal bit for bit
    agree         each |difference| at most TOLERANCE times the scale of the value (the two L differ by rounding)
    differ        a difference above that bound; the line gives the largest

Standard library and the simulation's own modules (tools/ reads simulation/).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.language import pipeline  # noqa: E402
from simulation.language.analysis import run as language_run
from simulation.scene import Quantity, Scene  # noqa: E402  (tools/ reads simulation/)

FOLDER = ROOT / "worlds" / "action" / "catalog"
# the program's key -> (the catalogue's kind, its parameters, the planet the catalogue system stands on)
KINDS = {
    "PENDULUM": ("pendulum", {}),
    "DOUBLE_PENDULUM": ("double pendulum", {}),
    "TRIPLE_PENDULUM": ("triple pendulum", {}),
    "SPRING_PENDULUM": ("spring pendulum", {}),
    "BEAD_ON_A_HOOP": ("bead on a hoop", {}),
    "BEAD_ON_A_CYCLOID": ("bead on a cycloid", {}),
    "BEAD_ON_A_LINE": ("bead on a line", {}),
    "CENTRAL_POWER": ("central power", {}),
    "THROWN_BALL": ("thrown ball", {}),
    "SUN_AND_JUPITER": ("sun and jupiter", {}),
    "FOUCAULT_PENDULUM": ("foucault pendulum", {}),  # decision A9.1: the row `frame turning`
    "EASTWARD_FALL": ("eastward fall", {}),
}
TURNING_GROUND = ("foucault pendulum", "eastward fall")  # A5.30: the catalogue's kinds on a turning planet's ground
# A preset of a catalogue system, its program of the action's rows in the corpus -> (the corpus folder, the kind). The
# tool runs the preset's own build to its stop and compares its one system with the program's.
CORPUS = ROOT / "tests" / "language" / "corpus"
PRESETS = {"FOUCAULT_PANTHEON": ("tier10", "foucault pendulum")}
# The two systems of the run are the same Lagrangian written two ways; their terms are summed in other orders, so the
# states part by rounding, which a step can grow. The bound is relative, 1e-9 of the value's scale over the run.
TOLERANCE = 1e-9


def _program_run(path):
    """The program's run to its stop: (scene, the action's record, the stop's time)."""
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
    if checked.errors or checked.form is None:
        first = checked.errors[0].message if checked.errors else checked.lowering
        raise ValueError(f"the program does not lower: {first}")
    result = language_run.run(checked.form)
    if not result.ok:
        raise ValueError(f"the program does not run: {result.errors[0].message}")
    [record] = result.scene.lagrangian_systems().values()
    return result.scene, record


def _catalogue_run(program_scene, record, kind, parameters):
    """The catalogue's system of `kind` on a fresh Scene, from the program's start, by its integrator and substep."""
    scene = Scene()
    scene.set_axes(program_scene.axes)
    scene.set_step_size(program_scene.step_size)
    if program_scene.planet is not None and kind in TURNING_GROUND:
        # A5.30: the catalogue's turning ground takes the scene's turning planet, at the program's latitude
        scene.set_planet(program_scene.planet, turning=True, latitude=record.system.parameters["latitude"])
    elif program_scene.planet is not None:
        scene.set_planet(program_scene.planet)
    names = record.system.coordinates
    q, q_dot = record.start  # floats, as the record holds its start
    start = (tuple(Quantity(v, d) for v, d in zip(q, names.dimensions)),
             tuple(Quantity(v, d) for v, d in zip(q_dot, names.velocity_dimensions())))
    made = scene.add_lagrangian_system("catalogue", kind, start, parameters)
    scene.set_system_integrator("catalogue", record.method, record.dt)
    scene.stop_at_time(program_scene.time)
    scene.run()
    return made


def _scale(a, b):
    return max(abs(a), abs(b), 1.0)


def _preset_run(key):
    """A preset's own run to its stop, built by its function on a fresh Scene: its one system's record."""
    from simulation import presets
    preset = next(p for p in presets.ALL if p.key == key)
    scene = Scene()
    preset.build(scene)
    scene.run()
    [made] = scene.lagrangian_systems().values()
    return made


def compare(key):
    if key in PRESETS:  # decision A9.1: a preset's program of the action's rows against the preset's own run
        tier, kind = PRESETS[key]
        program_scene, record = _program_run(CORPUS / tier / f"{key}.scene")
        made = _preset_run(key)
    else:
        kind, parameters = KINDS[key]
        program_scene, record = _program_run(FOLDER / f"{key}.scene")
        made = _catalogue_run(program_scene, record, kind, parameters)
    if made.method != record.method:
        raise ValueError(f"the integrators differ: {record.method} against {made.method}")
    ours, theirs = record.phase, made.phase
    pairs = list(zip(ours.q, theirs.q)) + list(zip(ours.p, theirs.p))
    worst = max((abs(a - b) / _scale(a, b) for a, b in pairs), default=0.0)
    if all(a == b for a, b in pairs):
        verdict = "equal"
    elif worst <= TOLERANCE:
        verdict = "agree"
    else:
        verdict = "differ"
    moved = f"{record.start[0][0]:.6g} -> {ours.q[0]:.6g}"  # q_1 at the start and the stop: the run moved
    return key, kind, record.method, f"{program_scene.time.value:.6g}", moved, verdict, f"{worst:.2e}"


def main(argv=None):
    keys = (argv if argv is not None else sys.argv[1:]) or sorted(p.stem for p in FOLDER.glob("*.scene"))
    rows = [("program", "kind", "integrator", "t s", "q1", "verdict", "worst")]
    for key in keys:
        try:
            rows.append(compare(key))
        except Exception as failure:  # noqa: BLE001 - one line per program, the reason as written
            rows.append((key, (KINDS.get(key) or PRESETS.get(key, ("?", "?")))[0], "-", "-", "-", "fails", str(failure)[:80]))
    widths = [max(len(str(row[i])) for row in rows) for i in range(len(rows[0]))]
    for row in rows:
        print("  ".join(str(cell).ljust(width) for cell, width in zip(row, widths)).rstrip())
    return 1 if any(row[5] in ("differ", "fails") for row in rows[1:]) else 0


if __name__ == "__main__":
    sys.exit(main())
