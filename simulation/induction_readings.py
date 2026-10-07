"""What the sandbox reads of a scene's induction: each circuit's current and the voltages round
it, the energy account, the quasi-static ratio, and the induced electric field of the ramped
solenoids sampled for drawing (A11.25, A11.26, A11.31).

Round each ring Kirchhoff's loop law reads EMF = R I + (L dI/dt + sum M dI'/dt) + q/C. The
reading gives each term at the step's end, the coil's term as what the loop law leaves:
EMF - R I - q/C. Derivation: docs/tier_notes/tier11b.md, "Where the energy goes".
"""

from engine.tier0_kinematics_scalar.quantity import METRE, IndeterminateError, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier11a_charge.units import VOLT

UNDEFINED = (IndeterminateError, ZeroDivisionError, ValueError)
DRAWN_CELLS = 15  # the induced field's grid a side, middles for drawing (A11.16)


def drawing(scene):
    """What the views draw of the induction: the count of circuits, and the induced field over
    a square 1.25 times the widest solenoid's radius about the first one's centre; None for a
    scene with no induction."""
    system = system_of(scene)
    if system is None:
        return None
    field = None
    if system.solenoids and scene.axes == 2:
        coils = list(system.solenoids.values())
        reach = 1.25 * max(coil.radius.value for coil in coils)
        cx, cy = (c.value for c in coils[0].centre)
        region = (
            Vector(Quantity(cx - reach, METRE), Quantity(cy - reach, METRE)),
            Vector(Quantity(cx + reach, METRE), Quantity(cy + reach, METRE)),
        )
        field = induced_field(scene, region, DRAWN_CELLS)
    return {"circuits": len(system.rings), "field": field}


def system_of(scene):
    """The scene's induction system, or None: reading never makes one."""
    for system in scene.systems():
        if system.kind == "induction":
            return system
    return None


def circuits(scene):
    """Each ring's and coil's row, the ledger, the what ifs and the quasi-static ratio; None
    for a scene with no induction (A11.31, A11.32, A11.26)."""
    system = system_of(scene)
    if system is None:
        return None
    rows = [_row(name, record) for name, record in system.rings.items()]
    found = system.quasi_static()
    ratio = None
    if found is not None:
        size, shortest, value, flagged = found
        ratio = {"size": size, "time scale": shortest, "ratio": value, "flagged": flagged}
    return {
        "rows": rows,
        "ledger": system.ledger(),
        "what ifs": system.what_ifs(),
        "quasi-static": ratio,
        "solenoids": sorted(system.solenoids),
    }


def _row(name, record):
    """One circuit: its current and every term of its loop law, in volts (A11.22, A11.28)."""
    ring = record.ring
    across_r = record.resistance * ring.current
    across_c = Quantity(0.0, VOLT)
    if record.elastance is not None:
        across_c = record.elastance * record.charge
    row = {
        "name": name,
        "current": ring.current,
        "emf": record.emf,
        "across R": across_r,
        "across C": across_c if record.elastance is not None else None,
        "across L": record.emf - across_r - across_c,
        "flux": None if record.lumped else record.flux,
        "magnetic energy": 0.5 * record.inductance * ring.current * ring.current,
        "charge": record.charge,
        "lumped": record.lumped,
    }
    return row


def induced_field(scene, region, cells):
    """The ramped solenoids' induced E and dB/dt at the centres of a grid over `region`, as
    middles for drawing: [{"x", "E", "dB/dt"}], with each solenoid's centre, radius and rate
    (A11.25). In a plane E lies in the plane and B across it."""
    system = system_of(scene)
    if system is None or not system.solenoids or scene.axes != 2:
        return None
    low, high = [c.value for c in region[0]], [c.value for c in region[1]]
    span = [(b - a) / cells for a, b in zip(low, high)]
    samples = []
    for j in range(cells):
        for i in range(cells):
            point = (low[0] + (i + 0.5) * span[0], low[1] + (j + 0.5) * span[1])
            at = Vector(*(Quantity(v, METRE) for v in point))
            try:
                fields = [coil.electric_at(at) for coil in system.solenoids.values()]
                e = fields[0]
                for more in fields[1:]:
                    e = e + more
                rate = sum(coil.field_rate_at(at).value for coil in system.solenoids.values())
            except UNDEFINED:
                continue
            samples.append({"x": point, "E": tuple(c.value for c in e), "dB/dt": rate})
    coils = [
        {
            "name": name,
            "centre": tuple(c.value for c in coil.centre),
            "radius": coil.radius.value,
            "rate": coil.rate.value,
        }
        for name, coil in system.solenoids.items()
    ]
    return {"samples": samples, "solenoids": coils}
