"""Readings of a scene of bonded particles (Tier 9): its blocks, its bonds' strains, its contacts' pushes and the
energy ledger, as plain data a film draws.

A block is a set of bodies joined by springs (a connected set of the spring graph). Its readings are the sums the
laws give: its mass, its centre of mass, its momentum P = sum m v, its angular momentum about its centre
L = sum m (r - c) x (v - V) and its moment of inertia about it I = sum m |r - c|^2, and its spin L / I, the angular
velocity of the rigid turn with the same L. The ledger is the kinetic energy, the energy stored in the springs and
contacts (A9.2, A9.12) and the heat the dashpots and the friction have made (A9.18, A9.34), each with its range;
their sum is the energy, and its change from the start the ledger's drift. Each bond's strain is (l - l_0) / l_0 by
the scene's metric (A1.3); each touching contact's push is its law at the compression (A9.12), and the power its
friction turns to heat is -F . (v_1 - v_2) (A9.33).

Derivation: docs/notes/tier_notes/tier9.md, "Two lattice blocks collide".
"""

import hashlib
import json
from pathlib import Path

from mathematics.core.quantity import Quantity
from mathematics.core.units_energy import JOULE
from physics.energy import energy
from physics.oscillation.spring import measured

SAMPLE = 5  # steps between two samples of the readings in a kept run


def blocks(scene):
    """[(name, [ids])]: each connected set of bodies joined by springs, named by its bodies' common first letters
    ("A" for A00 ... A22), else "Block k"; in the order of their first body."""
    links = {}
    for record in scene.springs().values():
        if record.second is None:
            continue
        links.setdefault(record.first, set()).add(record.second)
        links.setdefault(record.second, set()).add(record.first)
    order = [o.id for o in scene.objects() if o.id in links]
    seen, found = set(), []
    for start in order:
        if start in seen:
            continue
        group, todo = [], [start]
        seen.add(start)
        while todo:
            here = todo.pop()
            group.append(here)
            for there in links[here]:
                if there not in seen:
                    seen.add(there)
                    todo.append(there)
        group.sort(key=order.index)
        names = [scene.get_object(i).name for i in group]
        prefix = names[0]
        for name in names[1:]:
            while not name.startswith(prefix):
                prefix = prefix[:-1]
        found.append((prefix or f"Block {len(found) + 1}", group))
    return found


def block(scene, ids):
    """A block's mass (kg), centre (m), momentum (kg m/s), angular momentum about its centre (kg m^2/s), moment of
    inertia about it (kg m^2), spin L / I (rad/s) and kinetic energy (J), each a Quantity or a Vector with its range.
    In a plane the angular momentum is the component out of the plane."""
    bodies = [scene.get_object(i) for i in ids]
    mass = _sum(o.mass for o in bodies)
    centre = _sum(o.particle.x * o.mass for o in bodies) * (1.0 / mass)
    momentum = _sum(o.particle.v * o.mass for o in bodies)
    drift = momentum * (1.0 / mass)
    turn, inertia = None, None
    for o in bodies:
        r, w = o.particle.x - centre, o.particle.v - drift
        term = (r[0] * w[1] - r[1] * w[0]) * o.mass
        turn = term if turn is None else turn + term
        arm = r.dot(r) * o.mass
        inertia = arm if inertia is None else inertia + arm
    kinetic = _sum(energy.kinetic(o.mass, o.particle.v) for o in bodies)
    return {"mass": mass, "centre": centre, "momentum": momentum, "angular_momentum": turn, "inertia": inertia,
            "spin": turn / inertia, "kinetic": kinetic}


def ledger(scene):
    """The kinetic energy of every held body, the energy stored in its springs and contacts and the heat made, in J,
    and their sum (A9.18)."""
    held = [o for o in scene.objects() if o.mass is not None and _held(scene, o.id)]
    kinetic = _sum(energy.kinetic(o.mass, o.particle.v) for o in held)
    stored = Quantity(0.0, JOULE)
    for record in scene.springs().values():
        stored = stored + record.element.energy(_length(scene, record))
    for record in scene.contact_springs().values():
        stored = stored + record.element.energy(_length(scene, record))
    heat = scene.spring_heat()
    return {"kinetic": kinetic, "stored": stored, "heat": heat, "total": kinetic + stored + heat}


def bonds(scene):
    """[(first id, second id, strain)]: each spring's (l - l_0) / l_0 by the scene's metric, nominal (a float)."""
    found = []
    for record in scene.springs().values():
        if record.second is None:
            continue
        rest = record.element.rest_length.value
        length = _length(scene, record).value
        found.append((record.first, record.second, (length - rest) / rest if rest else 0.0))
    return found


def contacts(scene):
    """[(first id, second id, push in N, friction's power in W)] for each contact that pushes, nominal floats
    (A9.12, A9.33)."""
    found = []
    for record in scene.contact_springs().values():
        if record.second is None:
            continue
        here = scene.get_object(record.first).particle
        there = scene.get_object(record.second).particle
        length = _length(scene, record)
        if length.value >= record.element.reach.value:
            continue
        push = record.element.push(length).value
        rub = record.element.rub(here.x, there.x, here.v, there.v, scene.metric)
        power = -rub.dot(here.v - there.v).value  # A9.33: the sliding's energy turned to heat
        found.append((record.first, record.second, push, power))
    return found


# --- a run, kept as plain data ------------------------------------------------------------------------------------------------------

def _key(scene, end):
    """A key of the run: the bodies' starts, the springs, contacts and dashpots, the step, the integrator, the end."""
    parts = [repr(end), repr(scene.step_size), scene.integrator, scene.metric.name]
    parts += [f"{o.name} {o.mass} {o.particle.x} {o.particle.v}" for o in scene.objects()]
    for table in (scene.springs(), scene.contact_springs(), scene.dashpots()):
        parts += [f"{name} {r.first} {r.second} {vars(r.element) if hasattr(r.element, '__dict__') else ''}"
                  f"{[getattr(r.element, s, None) for s in getattr(r.element, '__slots__', ())]}"
                  for name, r in table.items()]  # fmt: skip
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def run_record(scene, end, cache=None, log=print):
    """The run of a scene to the clock `end` (s), as plain data: the bodies' names, each step's places, and every
    SAMPLE steps the readings. Read back from `cache` (a run.json) when its key matches; written there after a run."""
    key = _key(scene, end)
    if cache is not None and Path(cache).exists():
        kept = json.loads(Path(cache).read_text())
        if kept.get("key") == key:
            log(f"lattice: the run read back from {cache}")
            return kept
    ids = [o.id for o in scene.objects()]
    index = {i: k for k, i in enumerate(ids)}
    groups = blocks(scene)
    reach = {}
    for r in scene.contact_springs().values():
        for i in (r.first, r.second):
            if i is not None:
                reach[index[i]] = max(reach.get(index[i], 0.0), 0.5 * r.element.reach.value)
    record = {"key": key, "names": [scene.get_object(i).name for i in ids], "metric": scene.metric.name,
              "blocks": [(name, [index[i] for i in group]) for name, group in groups],
              "radius": [reach.get(k, 0.02) for k in range(len(ids))],
              "bonds": [(index[a], index[b]) for a, b, _ in bonds(scene)],
              "times": [], "places": [], "samples": []}  # fmt: skip

    def keep(sample):
        record["times"].append(scene.time.value)
        record["places"].append([[round(c.value, 9) for c in scene.get_object(i).particle.x] for i in ids])
        if sample:
            record["samples"].append(_sample(scene, groups, index))

    keep(True)
    steps = 0
    while scene.time.value < end - 0.5 * scene.step_size.value:
        scene.step()
        steps += 1
        keep(steps % SAMPLE == 0)
        if steps % 500 == 0:
            last = record["samples"][-1]["ledger"] if record["samples"] else None
            log(f"lattice: t = {scene.time.value:.4f} s, energy {last['total']:.6f} J" if last else "")
    if cache is not None:
        Path(cache).write_text(json.dumps(record))
    return record


def _sample(scene, groups, index):
    found = {"t": scene.time.value, "blocks": [], "ledger": {}}
    for name, group in groups:
        b = block(scene, group)
        found["blocks"].append({"name": name, "centre": [c.value for c in b["centre"]],
                                "momentum": [c.value for c in b["momentum"]],
                                "momentum_radius": max(c.radius for c in b["momentum"]),
                                "spin": b["spin"].value, "spin_radius": b["spin"].radius,
                                "kinetic": b["kinetic"].value})  # fmt: skip
    led = ledger(scene)
    found["ledger"] = {k: v.value for k, v in led.items()}
    found["ledger"]["radius"] = led["total"].radius
    found["strains"] = [round(s, 6) for _, _, s in bonds(scene)]
    found["contacts"] = [(index[a], index[b], round(p, 6), round(w, 6)) for a, b, p, w in contacts(scene)]
    return found


def _length(scene, record):
    here = scene.get_object(record.first).particle.x
    there = record.anchor if record.second is None else scene.get_object(record.second).particle.x
    return measured(there - here, scene.metric)[0]  # A1.3: the scene's metric


def _held(scene, object_id):
    return any(object_id in (r.first, r.second) for table in (scene.springs(), scene.contact_springs())
               for r in table.values())  # fmt: skip


def _sum(terms):
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total
