"""What the sandbox shows of a wave bench, as plain data: each experiment's curves, marks and
figures, and where its probe stands with the pattern's value there.

A bench's rows come from simulation.wave_bench_sheets; an experiment's sheet is built once per
setting and kept until the bench changes, since the patterns are steady (A11.82). The probe
reads each curve's closed form at its place (A11.85). The view draws these rows and computes
no physics.
"""

from simulation.observables.optics_readings import _fact_text
from simulation.observables.wave_bench_sheets import SHEETS


def sheet_of(bench, experiment):
    """An experiment's sheet, built once for the bench's what-ifs (A11.82)."""
    key = tuple(sorted(bench.what_ifs))
    if key not in experiment.cache:
        experiment.cache[key] = SHEETS[experiment.kind](bench, experiment)
    return experiment.cache[key]


def _probe(experiment, sheet):
    if experiment.probe is None:
        return None
    values = [{"label": c.label, "value": c.f(experiment.probe)}
              for c in sheet.curves if c.f is not None]  # fmt: skip
    return {"x": experiment.probe, "values": values}


def experiment_row(bench, experiment):
    """Plain-data dictionary of curves, marks, facts, and probe readings for one wave-bench experiment (A11.82)."""
    sheet = sheet_of(bench, experiment)
    return {
        "name": experiment.name,
        "kind": experiment.kind,
        "x label": sheet.x_label,
        "x unit": sheet.x_unit,
        "x scale": sheet.x_scale,
        "y label": sheet.y_label,
        "equal": sheet.equal,
        "span": list(experiment.span),
        "curves": [{"label": c.label, "wavelength": None if c.wavelength is None
                    else c.wavelength.value, "x": c.xs, "y": c.ys, "step": c.step}
                   for c in sheet.curves],  # fmt: skip
        "marks": [{"label": label, "x": x} for label, x in sheet.marks],
        "facts": sheet.facts,
        "probe": _probe(experiment, sheet),
    }


def bench_row(scene, name):
    """A wave bench now, as plain data (A11.82 to A11.87)."""
    bench = scene.wave_bench(name)
    return {
        "name": name,
        "kind": bench.kind,
        "what ifs": sorted(bench.what_ifs),
        "experiments": [experiment_row(bench, e) for e in bench.experiments.values()],
    }


def report_lines(scene, name):
    """The bench in words, the lines tools/run_preset.py prints."""
    row = bench_row(scene, name)
    flags = f", what ifs: {', '.join(row['what ifs'])}" if row["what ifs"] else ""
    lines = [f"  {name}: a wave bench of {len(row['experiments'])} experiments{flags}"]
    for e in row["experiments"]:
        lines.append(f"    {e['kind']} {e['name']}: {len(e['curves'])} curves")
        lines.extend(f"      {_fact_text(f)}" for f in e["facts"])
        for mark in e["marks"]:
            place = mark["x"] * e["x scale"]
            lines.append(f"      mark {mark['label']}: {place:.6g} {e['x unit']}")
        if e["probe"]:
            probe = e["probe"]
            lines.append(f"      probe at {probe['x'] * e['x scale']:.6g} {e['x unit']}: "
                         + "; ".join(f"{v['label']} {v['value']:.6g}"
                                     for v in probe["values"]))  # fmt: skip
    return lines
