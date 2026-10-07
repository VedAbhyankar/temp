"""Run a preset and print what the sandbox would show, at the moments asked for.

    python tools/run_preset.py KEY                     run to the stop; print the end
    python tools/run_preset.py KEY --at 0.5 1 2        also print at these times (s)
    python tools/run_preset.py KEY --every 100         also print every 100 steps
    python tools/run_preset.py KEY --contacts          also print every contact as it is logged
    python tools/run_preset.py KEY --frame "Pole's front"  named events also in that body's frame
    python tools/run_preset.py KEY --signals 31557600  flashes each 31557600 s of a sender's clock
    python tools/run_preset.py KEY --simultaneous 1 2  what each body reads of a resting one's clock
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

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal  # noqa: E402
from simulation import gas_readings, presets, readings, system_readings  # noqa: E402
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
        if body.get("turning_left_out") is not None:
            left = figure_text(body["turning_left_out"])
            print(f"    the planet's turning, left out: at most {left}")
    system = snapshot["system"]
    if system:
        for key in ("momentum", "mechanical", "angular_momentum"):
            if system.get(key) is not None:
                start = system.get(f"{key}_start")
                kept = system.get(f"{key}_kept" if key != "mechanical" else "energy_kept")
                print(
                    f"  system {key}: {figure_text(system[key])} (start {figure_text(start)}, kept {kept})"
                )
        if "heat" in system:  # A9.18: the springs' energy account
            print(
                f"  system heat: {figure_text(system['heat'])}, drive work: "
                f"{figure_text(system['drive_work'])}, ledger kept {system['ledger_kept']}"
            )
    for row in readings.springs(scene)[:4]:
        print(
            f"  spring {row['name']}: stretch {figure_text(row['stretch'])}, tension "
            f"{figure_text(row['tension'])}, energy {figure_text(row['energy'])}"
        )
    for law in snapshot["laws"]:
        broken = f", from t = {figure_text(law['broken_at'])}" if law.get("broken_at") else ""
        print(f"  law {law['law']}: {law['verdict']}{broken} ({law['reason']})")
    for line in gas_readings.report_lines(scene):
        print(line)
    relativity_report(scene)
    for event in readings.event_rows(scene):
        print(
            f"  event {event['watch']}: window "
            f"{figure_text(event['window']) if event['window'] else 'open'}, validated "
            f"{event['validated']} {event.get('reason') or ''}"
        )
    for line in system_readings.report_lines(scene):
        print(line)
    frame_report(snapshot["frame"])
    lagrangian_report(scene)


def events_report(scene, frame_body=None):
    """The scene's named events in the lab and, when a body is named, in the frame moving at
    its starting velocity; each pair's order and its interval's kind (A13.21, A13.22)."""
    if not scene.relativistic or not scene.events():
        return
    frames = [("the lab", None)]
    if frame_body is not None:
        body = next(o for o in scene.objects() if o.name == frame_body)
        frames.append((f"{frame_body}'s frame", body.start[1]))
    for label, frame in frames:
        for name, (t, place) in scene.events(frame).items():
            print(
                f"  event {name!r} in {label}: t = {figure_text(readings.figure(t), 8)}, x = "
                f"{figure_text(readings.figure(place), 8)}"
            )
    names = list(scene.events())
    for i, first in enumerate(names):
        for second in names[i + 1 :]:
            order, kind = scene.order(first, second)
            print(f"  order of {first!r} and {second!r}: {order} ({kind})")


def signals_report(scene, every):
    """Flashes each body sends every `every` seconds of its own clock to each other body, and
    when each arrived, by the scene's clock and the receiver's (readings.signals)."""
    period = decimal(repr(every), SECOND)
    for sender in scene.objects():
        for receiver in scene.objects():
            if sender is receiver:
                continue
            for row in readings.signals(scene, sender.id, receiver.id, period):
                got = row["received"]
                heard = (
                    "still on its way"
                    if got is None
                    else f"received at t = {figure_text(readings.figure(got), 8)}, the "
                    f"receiver's clock {figure_text(readings.figure(row['receiver_clock']), 8)}"
                )
                print(
                    f"  signal {sender.name} to {receiver.name}, sent at its clock "
                    f"{figure_text(readings.figure(row['sent']), 8)} (t = "
                    f"{figure_text(readings.figure(row['at']), 8)}): {heard}"
                )


def simultaneous_report(scene, moments):
    """What each body reads of a resting body's clock along its own line of simultaneity at
    each moment (readings.simultaneous_reading)."""
    for moment in moments:
        t = decimal(repr(moment), SECOND)
        for observer in scene.objects():
            for other in scene.objects():
                if observer is other:
                    continue
                try:
                    seen = readings.simultaneous_reading(scene, observer.id, other.id, t)
                except ValueError as refused:
                    print(f"  at t = {moment} s {observer.name} reads {other.name}: {refused}")
                    continue
                print(
                    f"  at t = {moment} s {observer.name} reads {other.name}'s clock as "
                    f"{figure_text(readings.figure(seen), 8)}"
                )


def lagrangian_report(scene):
    """Each system in generalized coordinates, its twins, clouds and Noether table, as the
    Systems panel shows them (readings.lagrangian_systems, twins, clouds, symmetries)."""
    for row in readings.lagrangian_systems(scene):
        flag = " (what if: L = T + U)" if row["what_if"] else ""
        print(f"  system {row['name']} ({row['kind']}, {row['method']}){flag}:")
        for c in row["coordinates"]:
            print(
                f"    {c['name']} = {c['q']:.9g} ± {c['q_estimate'] or 0.0:.2g} (Richardson), "
                f"rate {c['q_dot']:.9g}, p {c['p']:.9g}"
            )
        print(
            f"    H = {row['hamiltonian']:.12g} J, start {row['hamiltonian_start']:.12g} J, "
            f"drift {row['hamiltonian_drift']:.4g} J; symplectic check {row['symplectic']}"
        )
        places = "; ".join("(" + ", ".join(f"{x:.6g}" for x in p) + ")" for p in row["places"])
        print(f"    places {places} m")
        if row["eccentricity"]:
            e = row["eccentricity"]
            print(f"    eccentricity vector: size {e['size']:.9g}, at {e['angle']:.6f} degrees")
    for row in readings.twins(scene):
        print(
            f"  twin {row['twin']} of {row['of']} ({row['coordinate']} + {row['offset']:g}): "
            f"separation {row['separation']:.6g}"
        )
    for row in readings.clouds(scene):
        print(
            f"  cloud {row['cloud']} of {row['of']}: area {row['area']:.9g} ± "
            f"{row['estimate']:.2g} (start {row['start_area']:.9g} ± {row['start_estimate']:.2g})"
        )
    for row in readings.symmetries(scene):
        print(
            f"  Noether {row['system']}, {row['symmetry']}: {row['verdict']}; quantity "
            f"{row['start']:.12g} -> {row['now']:.12g} (Richardson's estimate "
            f"{row['estimate']:.2g}), kept {row['kept']}"
        )


def frame_report(frame):
    """The frame the scene is read in, as the Frame panel shows it (readings.frame)."""
    if frame is None:
        return
    print(f"  frame riding {frame['rider']}, its forces counted: {frame['counted']}")
    for body in frame["bodies"]:
        print(
            f"    {body['name']}: x' = {figure_text(body['x'])}, v' = {figure_text(body['v'])}, "
            f"a' = {figure_text(body['a'])}"
        )
        forces = ", ".join(f"{k} {figure_text(f)}" for k, f in body["fictitious"].items())
        print(f"      real {figure_text(body['force'])}; the frame's: {forces}")
        print(
            f"      unexplained {figure_text(body['unexplained'])}: the laws hold {body['holds']}"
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
    for row in found["light_clocks"]:
        if row["refused"]:
            print(f"  light clock {row['name']}: refused, {row['refused']}")
            continue
        speed = readings.figure(row["flash_velocity"].magnitude())
        print(
            f"  light clock {row['name']}: L {figure_text(readings.figure(row['length']))}, gamma "
            f"{figure_text(readings.figure(row['gamma']))}, tick "
            f"{figure_text(readings.figure(row['tick']), 8)}, round trips {row['ticks']}, flash "
            f"at {figure_text(readings.figure(row['flash']))} moving at {figure_text(speed, 8)}"
        )
    for row in readings.newtonian_domain(scene):
        if row["flagged"] is not None:
            moment, u = row["flagged"]
            print(
                f"  {row['name']} left Newton's domain at t = {figure_text(readings.figure(moment))}"
                f", v = {figure_text(readings.figure(u))}; model error now "
                f"{figure_text(readings.figure(row['error']))} (A13.13)"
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
    parser.add_argument("--frame", help="a body whose frame the named events are also read in")
    parser.add_argument("--signals", type=float, help="seconds of a sender's clock per signal")
    parser.add_argument("--simultaneous", nargs="*", type=float, default=[], help="moments, s")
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
    events_report(scene, arguments.frame)
    if arguments.signals:
        signals_report(scene, arguments.signals)
    simultaneous_report(scene, arguments.simultaneous)
    for row in readings.evidence(scene, presets.find_preset(arguments.key)):
        sigma = "none" if row["sigma"] is None else f"{row['sigma']['value']:.3g}"
        apart = "" if row["separation"] is None else f"{row['separation']:.2f} sigma, "
        print(
            f"  evidence: {row['theory']}: {row['prediction']['value']:.6g} against "
            f"{row['label']} {row['measured']['value']:.6g} ± {sigma} ({row['basis']}): "
            f"{apart}{row['verdict']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
