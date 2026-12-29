"""Run a preset and print what the sandbox would show, at the moments asked for.

    python tools/run_preset.py KEY                     run to the stop; print the end
    python tools/run_preset.py KEY --at 0.5 1 2        also print at these times (s)
    python tools/run_preset.py KEY --every 100         also print every 100 steps
    python tools/run_preset.py KEY --contacts          also print every contact as it is logged
    python tools/run_preset.py KEY --frame "Pole's front"  named events also in that body's frame
    python tools/run_preset.py KEY --signals 31557600  flashes each 31557600 s of a sender's clock
    python tools/run_preset.py KEY --simultaneous 1 2  what each body reads of a resting one's clock
    python tools/run_preset.py --list                  every preset's key, tier and title
    python tools/run_preset.py KEY --pypy              the same run under PyPy (env PYPY=path names it)
    python tools/run_preset.py KEY --saved             print the preset's saved run (decision 6)
    python tools/run_preset.py KEY --record            run the saved run again and save it
    python tools/run_preset.py KEY --layer             also measure each absorbing layer's reflection

Every number an explainer, a note or a walkthrough quotes is read this way. Each report
gives:

- the clock;
- every body's position and velocity, with their ranges and the calculator's, in the
  sandbox's own text (viz.formatting.figure_text);
- the system's momentum, energy and angular momentum, beside their start;
- the conservation laws and their verdicts;
- whether the World's truncation estimate still holds its premise (A5.6);
- the events, their windows and whether each was validated;
- the stop message.

It reads simulation.readings, as the sandbox does, and computes no physics.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mathematics.core.quantity import SECOND, decimal  # noqa: E402
from simulation.observables import gas_readings, readings, system_readings, tide_readings  # noqa: E402
from simulation import presets
from simulation import run_cache  # noqa: E402
from simulation.presets import saved_runs  # noqa: E402
from viz.chrome.formatting import figure_text  # noqa: E402


def report(scene, label):
    """Print what the sandbox shows of `scene` now, headed by `label`."""
    snapshot = readings.snapshot(scene)
    print(f"--- {label}: t = {figure_text(snapshot['time'], 8)}")
    for body in snapshot["objects"]:
        reading = scene.reading(body["id"])
        calc = readings.figure(reading.calculator_x) if reading.calculator_x is not None else None
        print(f"  {body['name']}: x = {figure_text(body['x'])}, v = {figure_text(body['v'])}")
        print(f"    calculator x = {figure_text(calc) if calc else 'none: no closed form'}")
        turning = body.get("turning")
        if turning and turning.get("orientation") is not None:
            print(
                f"    angle = {figure_text(turning['orientation'])} rad, spin = "
                f"{figure_text(turning['omega'])}, angular momentum = "
                f"{figure_text(turning['angular_momentum'])}"
            )
        elif turning is not None:  # a rigid body: its spin, as the Inspector shows it
            print(f"    omega = {figure_text(turning['omega'], unit='rad/s')}")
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
    estimate = snapshot["world_estimate"]
    if estimate is not None:  # A5.6: whether the World's truncation estimate holds its premise
        flag = "" if estimate["trusted"] else "FLAGGED: "
        print(f"  the World's error estimate (A5.6): {flag}{estimate['text']}")
    for line in gas_readings.report_lines(scene):
        print(line)
    for line in tide_readings.report_lines(scene):
        print(line)
    relativity_report(scene)
    for row in readings.propagation(scene):
        flag = f"; FLAGGED: {row['reason']}" if row["flagged"] else ""
        print(
            f"  at once: {row['interaction']} ({row['assumption']}), crossing ratio "
            f"{row['crossing_ratio']:.3g}; {row['measure']}{flag}"
        )
    fields = readings.moving_fields(scene)
    if fields is not None:
        for flag in fields["what_ifs"]:
            print(f"  what if: {flag}")
        for grid in fields["grids"]:
            print(
                f"  grid {grid['name']}: {grid['cells']} cells of {grid['cell_m']:g} m, "
                f"S = {grid['courant']:g}, dt = {grid['dt_s']:.6g} s, t = {grid['time_s']:.6g} s "
                f"({grid['steps']} steps), energy {grid['energy_J']:.6g} J, rounding "
                f"{grid['rounding_V_per_m']:.2g} V/m, largest {grid['largest_V_per_m']:.6g} V/m, "
                f"Gauss residual {grid['gauss_residual_V_per_m']:.2g} V/m"
            )
            if grid.get("rounding_growth") is not None:  # A11.39: wide near the Courant limit
                print(f"    an error may grow by kappa = {grid['rounding_growth']:.3g}")
            if "cells_per_wavelength" in grid:
                error = grid.get("phase_error", (float("nan"), 0.0))
                print(
                    f"    {grid['cells_per_wavelength']:.4g} cells a wavelength, phase speed "
                    f"error {100 * error[0]:.4f}% along an axis (exact)"
                )
            account = grid.get("energy_account")
            if account is not None:
                absorbed = account["absorbed"]
                drunk = "" if absorbed is None else f", drunk by the edge {absorbed}"
                residual, bound = account["residual"], account["bound"]
                inside = abs(residual) <= bound  # the verdict follows from this comparison
                compared = "within" if inside else "outside"
                if account["holds"] is None:
                    verdict = "bent by a what if"
                else:
                    verdict = "holds" if inside else "FAILS"
                print(
                    f"    Poynting's account: field energy {account['energy']}, at the start "
                    f"{account['energy_at_start']}, given to the currents "
                    f"{account['work_on_currents']}{drunk}; remainder "
                    f"{residual:.2g} {compared} ± {bound:.2g}: {verdict}"
                )
        for probe in fields["probes"]:
            if probe["E_V_per_m"] is None:
                continue
            E = ", ".join(f"{x:.6g}" for x in probe["E_V_per_m"])
            cB = ", ".join(f"{x:.6g}" for x in probe["cB_V_per_m"])
            print(
                f"  probe {probe['name']} at {probe['at_m']} m, t = {probe['time_s']:.6g} s: "
                f"E = ({E}) V/m, c B = ({cB}) V/m, each ± {probe['radius_V_per_m']:.2g}"
            )
        account = readings.momentum_account(scene)
        if account is not None:

            def mN(vector):
                values = [1e3 * float(getattr(x, "value", x)) for x in vector]
                shown = [f"{x:.5f}" if abs(x) >= 1e-3 or x == 0.0 else f"{x:.6g}" for x in values]
                return "(" + ", ".join(shown) + ")"

            print(f"  driven charges, {fields['formulation']} field:")
            for name, force in account["forces"].items():
                print(f"    force on {name}: {mN(force)} mN")
            for row in readings.retarded_distances(scene) or []:
                print(
                    f"    news on {row['at']} left {row['source']} at t_r = "
                    f"{row['t_r_s'].value:.6g} ± {row['t_r_s'].radius:.2g} s, R = "
                    f"{row['R_m'].value:.10g} ± {row['R_m'].radius:.2g} m from there"
                )
            print(
                f"    the forces' sum: {mN(account['sum'])} mN; the drivers': {mN(account['drivers'])} mN"
            )
            if account["field_rate"] is not None:
                verdict = "holds" if account["holds"] else "FAILS"
                print(
                    f"    the field's interaction momentum changes at {mN(account['field_rate'])} "
                    f"mN, estimated within {1e3 * account['estimate']:.2g} mN: momentum counting "
                    f"the field's {verdict}"
                )
    for event in readings.event_rows(scene):
        print(
            f"  event {event['watch']}: window "
            f"{figure_text(event['window']) if event['window'] else 'open'}, validated "
            f"{event['validated']} {event.get('reason') or ''}"
        )
    for line in system_readings.report_lines(scene):
        print(line)
    grid_report(scene, _LINE)
    frame_report(snapshot["frame"])
    lagrangian_report(scene)
    path_report(snapshot)


def path_report(snapshot):
    """Each prescribed path's place, velocity and acceleration, split along T and N and about
    its pole (A1.20 to A1.25)."""
    for row in snapshot.get("paths", []):
        print(f"  path {row['name']} ({row['kind']}): r = {figure_text(row['r'])}, "
              f"v = {figure_text(row['v'])}, a = {figure_text(row['a'])}")  # fmt: skip
        if row["refused"]:
            print(f"    |a| = {figure_text(row['a']['magnitude'])}; split refused: {row['refused']}")
        else:
            print(f"    speed {figure_text(row['speed'])}, T = {figure_text(row['tangent'])}")
            print(f"    tangential dv/dt = {figure_text(row['tangential'])}, normal v^2/rho = "
                  f"{figure_text(row['normal'])}")  # fmt: skip
            signed = f" (signed {figure_text(row['signed'])})" if row["signed"] else ""
            print(f"    curvature {figure_text(row['curvature'])}{signed}")
            if row["radius"]:
                print(f"    rho = {figure_text(row['radius'])}, N = {figure_text(row['unit_normal'])}, "
                      f"centre {figure_text(row['centre'])}")  # fmt: skip
            else:
                print("    N: none, rho unbounded (infinite at an inflection); the curvature's range holds zero (A1.22)")
        polar = row["polar"]
        if polar:
            print(f"    about the pole: r = {figure_text(polar['r'])}, r' = "
                  f"{figure_text(polar['r_rate'])}, theta' = {figure_text(polar['theta_rate'])}")  # fmt: skip
            print(f"    a_r = r'' - r theta'^2 = {figure_text(polar['radial'])}, a_theta = "
                  f"r theta'' + 2 r' theta' = {figure_text(polar['transverse'])}")  # fmt: skip


def saved_report(preset):
    """Print a preset's saved run (simulation.presets.saved_runs): its origin, then its readings
    at each moment it kept, in the words report() uses; the exit code."""
    found = saved_runs.load(preset.key)
    if found is None:
        print(f"{preset.key} has no saved run", file=sys.stderr)
        return 1
    print(saved_runs.provenance(found))
    for moment in found["moments"]:
        print(f"--- {moment['label']}: t = {figure_text(moment['time'], 8)}")
        for body in moment["bodies"]:
            print(f"  {body['name']}: x = {figure_text(body['x'])}, v = {figure_text(body['v'])}")
        system = moment["system"]
        for key in ("momentum", "mechanical", "angular_momentum"):
            if system.get(key) is not None:
                print(
                    f"  system {key}: {figure_text(system[key])} "
                    f"(start {figure_text(system[f'{key}_start'])})"
                )
        for law in moment["laws"]:
            broken = f", from t = {figure_text(law['broken_at'])}" if law.get("broken_at") else ""
            print(f"  law {law['law']}: {law['verdict']}{broken} ({law['reason']})")
    print(f"stopped {found['stopped']}, after {found['steps']} steps")
    return 0


def layer_report(scene):
    """Each absorbing layer's reflection, measured with a pulse of the grid's own width (A11.41)."""
    for row in readings.layer_reflection(scene) or ():
        low, high = row["returned"]
        verdict = "within" if high <= row["target"] else "ABOVE"
        print(
            f"  layer of grid {row['grid']}: returns {100 * low:.6g}% to {100 * high:.6g}% of a "
            f"pulse {row['width']:.4g} cells wide ({row['steps']} steps, interior "
            f"{row['interior']} cells{', an estimate' if row['estimate'] else ''}); "
            f"{verdict} the target of {100 * row['target']:.3g}%"
        )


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
    for name in scene.lagrangian_component().sections:
        cut = readings.section(scene, name)
        points = cut["points"]
        print(f"  section {name} of {cut['system']} ({cut['coordinate']} = {cut['value']:g}): "
              f"{len(points)} points")  # fmt: skip
        for point in points[:3] + points[-2:]:
            coords = ", ".join(f"{q:.6g}" for q in point["q"])
            momenta = ", ".join(f"{p:.6g}" for p in point["p"])
            print(f"    t = {point['t']:.6f} s ± {point['window']:.1g}: q ({coords}), "
                  f"p ({momenta}), H {point['energy']:.9g}")  # fmt: skip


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


_LINE = None  # the run's --line, read by report()


def grid_report(scene, line=None):
    """Each flow and dye grid as the sandbox shows it (system_readings.flow and dye_grid), read by name: a flow's largest
    speed, divergence, steady flag and rate; a dye grid's mass (the sum c dx, kg/m^2), its peak and the peak's place.
    With --line x=X (or y=Y), the flow's profile along the place nearest X (or Y), and the dye's value at the place
    nearest X: the figures an explainer quotes come from here, read by the tool."""
    axis, at = None, None
    if line:
        axis, _, value = line.partition("=")
        if axis not in ("x", "y") or not value:
            raise SystemExit(f"run_preset: --line takes x=VALUE or y=VALUE, not {line!r}")
        at = float(value)
    for name in scene.flow_names():
        row = system_readings.flow(scene, name)
        speeds = [(u * u + v * v) ** 0.5 for u, v in zip(row["u"], row["v"])]
        top = max(range(len(speeds)), key=speeds.__getitem__)
        rate = "none" if row["rate"] is None else f"{row['rate']:.4g} m/s^2"
        print(
            f"  flow {name}: t = {row['time']:.6g} s, largest speed {speeds[top]:.6g} m/s at x = "
            f"{row['x'][top]:.4g}, y = {row['y'][top]:.4g}, largest divergence {row['max_divergence']:.4g} 1/s, "
            f"steady {row['steady']}, rate {rate}"
        )
        if axis is None:
            continue
        coord = row[axis]
        nearest = min(set(coord), key=lambda c: abs(c - at))
        other = "y" if axis == "x" else "x"
        cut = [k for k, c in enumerate(coord) if c == nearest]
        least = min(cut, key=lambda k: row["u"][k])
        print(f"    along {axis} = {nearest:.4g}: least u {row['u'][least]:.6g} at {other} = {row[other][least]:.4g}")
        for k in cut:
            print(f"      {other} = {row[other][k]:.4f}  u = {row['u'][k]:.6g}  v = {row['v'][k]:.6g}")
    for system in scene.systems():
        if getattr(system, "kind", None) != "dye grid":
            continue
        grid = system_readings.dye_grid(scene, system.name)
        name = system.name
        c, x = grid["c"], grid["x"]
        peak = max(range(len(c)), key=c.__getitem__)
        print(
            f"  dye grid {name}: t = {grid['time']:.6g} s, mass {grid['mass']:.8g} kg/m^2, peak {c[peak]:.6g} kg/m^3 "
            f"at x = {x[peak]:.6g} m, speed {grid['speed']:.4g} m/s"
        )
        if axis == "x":
            nearest = min(range(len(x)), key=lambda k: abs(x[k] - at))
            print(f"    along x = {x[nearest]:.6g} m: c = {c[nearest]:.6g} kg/m^3")


def run_under_pypy(argv):
    """Replace this process by the same command under PyPy; exit 2 with a message if it is absent.

    The engine and the simulation are standard-library Python and viz.formatting imports no Qt, so
    the report is the same text (tools/README.md, "PyPy"). PYPY=path names the interpreter; the
    default is /home/user/pypy/bin/pypy3, then pypy3 on the PATH.
    """
    found = os.environ.get("PYPY") or "/home/user/pypy/bin/pypy3"
    if not os.access(found, os.X_OK):
        found = shutil.which("pypy3")
    if not found:
        print(
            "run_preset: PyPy is not installed (set PYPY=/path/to/pypy3, or install pypy3.11; "
            "see tools/README.md); run without --pypy to use this interpreter.",
            file=sys.stderr,
        )
        sys.exit(2)
    rest = [word for word in argv if word != "--pypy"]
    os.execv(found, [found, os.path.abspath(__file__), *rest])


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
    parser.add_argument("--pypy", action="store_true", help="run under PyPy (env PYPY=path)")
    parser.add_argument("--saved", action="store_true", help="print the preset's saved run")
    parser.add_argument("--record", action="store_true", help="run its saved run and save it")
    parser.add_argument("--layer", action="store_true", help="measure each absorbing layer")
    parser.add_argument("--line", help="a profile along a named line, x=VALUE or y=VALUE, for flows and dye grids")
    arguments = parser.parse_args(argv)
    global _LINE
    _LINE = arguments.line
    if (arguments.pypy or os.environ.get("PYPY")) and sys.implementation.name != "pypy":
        run_under_pypy(sys.argv[1:] if argv is None else list(argv))
    if sys.implementation.name == "pypy":
        print(
            "run_preset: PyPy's floats are not bit-identical to CPython's (tools/README.md, "
            '"PyPy"); quote no number from this run in a lesson, a note or the reference file.',
            file=sys.stderr,
        )
    if arguments.list or not arguments.key:
        for preset in presets.ALL:
            print(f"{preset.key:34} tier {preset.tier}  {preset.name}")
        return 0
    preset = presets.find_preset(arguments.key)
    if arguments.record:
        found = saved_runs.record(preset)
        saved_runs.write(found)
        print(saved_runs.provenance(found))
        return 0
    if arguments.saved:
        return saved_report(preset)
    if not (arguments.at or arguments.every or arguments.contacts):
        # the plain run: from the cache when its code is unchanged (simulation/run_cache.py)
        report(presets.load(preset), "start")  # the start: built and read before the run
        scene, steps = run_cache.preset_run(preset)
        report(scene, f"end, after {steps} steps; stopped {readings.stop_label(scene)}")
    else:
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
    if arguments.layer:
        layer_report(scene)
    for row in readings.model_errors(scene):  # A0.40: the truncated theories the scene carries
        print(
            f"  model error: {row['label']}: {row['size']['value']:.3g} ({row['basis']}): "
            f"{row['source']}"
        )
    for row in readings.evidence(scene, presets.find_preset(arguments.key)):
        if row["basis"] == "upper limit":  # A0.40: a bound has no standard uncertainty, so no sigma
            stated = row["confidence"] or "no confidence stated"
            print(
                f"  evidence: {row['theory']}: {row['prediction']['value']:.6g} against "
                f"{row['label']}: upper limit {row['measured']['value']:.6g} ({stated}): "
                f"{row['separation']:.4g} of the limit, {row['verdict']}"
            )
            continue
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
