"""Run a preset and print what the sandbox would show, at the moments asked for.

    python tools/run_preset.py KEY                     run to the stop; print the end
    python tools/run_preset.py KEY --at 0.5 1 2        also print at these times (s)
    python tools/run_preset.py KEY --every 100         also print every 100 steps
    python tools/run_preset.py KEY --contacts          also print every contact as it is logged
    python tools/run_preset.py --list                  every preset's key, tier and title

Every number an explainer, a note or a walkthrough quotes is read this way. Each report
gives:

- the clock;
- every body's position and velocity, with their ranges and the calculator's, in the
  sandbox's own text (viz.formatting.figure_text);
- the system's momentum, energy and angular momentum, beside their start;
- the conservation laws and their verdicts;
- the events, their windows and whether each was validated;
- the stop message.

It reads simulation.readings, as the sandbox does, and computes no physics.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulation import presets, readings  # noqa: E402
from viz.formatting import figure_text  # noqa: E402


def report(scene, label):
    """Print what the sandbox shows of `scene` now, headed by `label`."""
    snapshot = readings.snapshot(scene)
    print(f"--- {label}: t = {figure_text(snapshot['time'], 8)}")
    for body in snapshot["objects"]:
        reading = scene.reading(body["id"])
        calc = readings.figure(reading.calculator_x) if reading.calculator_x is not None else None
        print(f"  {body['name']}: x = {figure_text(body['x'])}, v = {figure_text(body['v'])}")
        print(f"    calculator x = {figure_text(calc) if calc else 'none: no closed form'}")
    system = snapshot["system"]
    if system:
        for key in ("momentum", "mechanical", "angular_momentum"):
            if system.get(key) is not None:
                start = system.get(f"{key}_start")
                kept = system.get(f"{key}_kept" if key != "mechanical" else "energy_kept")
                print(
                    f"  system {key}: {figure_text(system[key])} (start {figure_text(start)}, kept {kept})"
                )
    for law in snapshot["laws"]:
        broken = f", from t = {figure_text(law['broken_at'])}" if law.get("broken_at") else ""
        print(f"  law {law['law']}: {law['verdict']}{broken} ({law['reason']})")
    relativity_report(scene)
    for event in readings.event_rows(scene):
        print(
            f"  event {event['watch']}: validated {event['validated']} {event.get('reason') or ''}"
        )


def relativity_report(scene):
    """Each body's clock, β and γ in a relativistic scene; Newton's model error in another."""
    found = readings.relativity(scene)
    for row in found["bodies"]:
        if row["flash"]:
            print(f"  {row['name']}: a flash, energy {figure_text(readings.figure(row['energy']))}")
            continue
        extra = ""
        if row.get("rest_mass") is not None:
            extra = f", rest mass {figure_text(readings.figure(row['rest_mass']))}"
        if "survival" in row:
            extra += f", surviving share {figure_text(readings.figure(row['survival']))}"
        print(
            f"  {row['name']}: beta {figure_text(readings.figure(row['beta']))}, "
            f"gamma {figure_text(readings.figure(row['gamma']))}, own clock "
            f"{figure_text(readings.figure(row['proper_time']))}, behind the scene's by "
            f"{figure_text(readings.figure(row['lag']))}{extra}"
        )
    if found["system"] and found["system"]["rest_mass"] is not None:
        print(f"  system rest mass {figure_text(readings.figure(found['system']['rest_mass']))}")
    for row in readings.newtonian_domain(scene):
        if row["flagged"] is not None:
            moment, u = row["flagged"]
            print(
                f"  {row['name']} left Newton's domain at t = {figure_text(readings.figure(moment))}"
                f", v = {figure_text(readings.figure(u))}; model error now "
                f"{figure_text(readings.figure(row['error']))} (A13.13)"
            )


def evidence_report(scene, preset):
    """Each theory's prediction beside the measurement, as the Evidence panel shows it."""
    for row in readings.evidence(scene, preset):
        print(
            f"  evidence: {row['theory']}: {figure_text(row['prediction'])} beside "
            f"{row['label']} {figure_text(row['measured'])} -> {row['verdict']}"
        )


def contact_report(row):
    """A contact as the Contacts panel shows it (readings.contact_rows)."""
    proven = "proven" if row["proven"] else f"estimated ({'; '.join(row['reasons'])})"
    print(f"  contact at t = {figure_text(row['time'], 8)}: {', '.join(row['bodies'])}, {proven}")
    for point in row["points"]:
        print(
            f"    point {' / '.join(point['bodies'])} at {figure_text(point['position'])}, "
            f"n = {figure_text(point['normal'])}, depth {figure_text(point['depth'])}, "
            f"j = {figure_text(point['impulse'])}"
        )
    for body, before in row["velocities_before"].items():
        after = row["velocities_after"][body]
        print(
            f"    {body}: v {figure_text(before['v'])} -> {figure_text(after['v'])}, "
            f"omega {figure_text(before['omega'], unit='rad/s')} -> "
            f"{figure_text(after['omega'], unit='rad/s')}"
        )
    for law in ("momentum", "angular momentum", "energy"):
        print(
            f"    {law}: {figure_text(row['before'][law])} -> {figure_text(row['after'][law])}"
            f" (must keep {row['expected'][law]}, kept {row['kept'][law]})"
        )


def main(argv=None):
    """Run the preset `argv` names, reporting at the moments it asks for; the exit code."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("key", nargs="?")
    parser.add_argument("--at", nargs="*", type=float, default=[], help="times to report at, s")
    parser.add_argument("--every", type=int, default=0, help="report every N steps")
    parser.add_argument("--contacts", action="store_true", help="print each contact")
    parser.add_argument("--list", action="store_true", help="list every preset")
    arguments = parser.parse_args(argv)
    if arguments.list or not arguments.key:
        for preset in presets.ALL:
            print(f"{preset.key:34} tier {preset.tier}  {preset.name}")
        return 0
    preset = presets.find_preset(arguments.key)
    scene = presets.load(preset)
    report(scene, "start")
    pending, steps = sorted(arguments.at), 0
    while not scene.stopped and steps < 2_000_000:
        scene.step()
        steps += 1
        if arguments.contacts:
            for row in readings.contact_rows(scene, at=scene.time):
                contact_report(row)
        while pending and scene.time.value >= pending[0] - 1e-12:
            report(scene, f"at {pending.pop(0)} s")
        if arguments.every and steps % arguments.every == 0:
            report(scene, f"step {steps}")
    report(scene, f"end, after {steps} steps; stopped {readings.stop_label(scene)}")
    evidence_report(scene, preset)
    return 0


if __name__ == "__main__":
    sys.exit(main())
