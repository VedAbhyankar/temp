"""Chapter 18's figures and numbers, "Induction": Faraday's ring of 29 August 1831 drawn from
his description, the pulses at make and at break read from FARADAYS_RING_1831, a magnet carried
through a ring read from MAGNET_THROUGH_A_RING beside the closed form of the flux, and the world
of LENZ_REVERSED.

Every run is the preset's own, loaded by simulation.presets and stepped by the Scene's step(),
one step at a time, with the ring's EMF, current and flux recorded after each step. The
historical figures are those of the record INDUCTION (simulation/datasets/induction.py) and of
Faraday's First Series, paragraphs 27 to 31, as the chapter quotes them. Each drawing returns one
SVG element as text, for {{svg:ch18.NAME}}; the other functions return numbers for {{eval}}.
"""

import functools
import math

from book_figures.ch0_marks import Frame, colour, key, line, segment, svg, text, ticks
from physics.electromagnetism.charge.units import MU0
from simulation import presets


@functools.lru_cache(maxsize=None)
def _record(preset, rings):
    """Run the preset to its stop, one step at a time: [(t, {ring: (emf, current, flux)})], every
    figure a float in SI units, the middle of the Quantity's range; and the scene at the end."""
    scene = presets.load(presets.find_preset(preset))
    system = scene.induction()

    def row():
        return (scene.time.value,
                {n: (system.rings[n].emf.value, system.rings[n].ring.current.value, system.rings[n].flux.value)
                 for n in rings})  # fmt: skip

    rows = [row()]
    while scene.time.value < scene._stop.value - 1e-12:
        scene.step()
        rows.append(row())
    return tuple(rows), scene


def _at(preset, rings, t):
    rows, _ = _record(preset, rings)
    return min(rows, key=lambda r: abs(r[0] - t))


# --- Faraday's ring ---------------------------------------------------------------------------------------------

GALV, BATT = "Galvanometer's coil", "Battery's coil"
FARADAY = ("FARADAYS_RING_1831", (BATT, GALV))


def faraday_pulses():
    """The galvanometer coil's largest current after make and after break, A, and its largest size
    in the last tenth of a millisecond before the break, when the battery's current is steady."""
    rows, _ = _record(*FARADAY)
    make = max((r[1][GALV][1] for r in rows if r[0] < 0.002), key=abs)
    brk = max((r[1][GALV][1] for r in rows if r[0] > 0.002), key=abs)
    steady = max(abs(r[1][GALV][1]) for r in rows if 0.0019 <= r[0] < 0.002)
    return make, brk, steady


def faraday_battery_steady():
    """The battery coil's current just before the break, A."""
    return _at(*FARADAY, 0.00199)[1][BATT][1]


def faraday_charge():
    """The charge carried round the galvanometer's coil by each pulse, C: the current summed over
    the steps of each half of the run, by the trapezium rule on the run's own steps."""
    rows, _ = _record(*FARADAY)
    out = []
    for low, high in ((0.0, 0.002), (0.002, 0.004)):
        part = [r for r in rows if low <= r[0] <= high + 1e-12]
        out.append(sum(0.5 * (a[1][GALV][1] + b[1][GALV][1]) * (b[0] - a[0]) for a, b in zip(part, part[1:])))
    return tuple(out)


def faraday_ring_drawing():
    """Faraday's ring as his paragraph 27 describes it: a welded ring of soft iron six inches across,
    of bar seven-eighths of an inch thick; helix A on one side, about nine inches along the ring,
    to the battery; helix B on the other side, half an inch of bare iron at each end, to the
    galvanometer three feet away."""
    cx, cy, outer = 200, 170, 120
    inner = outer * (6 - 2 * 0.875) / 6
    mid = 0.5 * (outer + inner)
    ink, iron = colour("ink-2"), colour("ink-3")
    body = [f'<circle cx="{cx}" cy="{cy}" r="{mid:.1f}" style="fill:none;stroke:{iron};'
            f'stroke-width:{outer - inner:.1f};opacity:0.35"/>']  # fmt: skip
    half_inch = 0.5 / 3.0 * outer / 1.0 / 2.0  # the gaps of bare iron, at the drawing's scale
    span_a = 9.0 / (math.pi * (6 - 0.875)) * 2 * math.pi  # nine inches along the ring's mid-line
    a_start = math.pi - span_a / 2
    gap = 2 * half_inch / mid
    b_start, b_end = a_start + span_a + gap, a_start + 2 * math.pi - gap

    def coil(start, end, turns, name):
        marks = []
        for k in range(turns + 1):
            ang = start + (end - start) * k / turns
            x1, y1 = cx + (inner - 4) * math.cos(ang), cy + (inner - 4) * math.sin(ang)
            x2, y2 = cx + (outer + 4) * math.cos(ang), cy + (outer + 4) * math.sin(ang)
            marks.append(segment(x1, y1, x2, y2, ink=name, width=1.4))
        return "".join(marks)

    body.append(coil(a_start, a_start + span_a, 26, "truth"))
    body.append(coil(b_start, b_end, 40, "range"))
    body.append(text(cx - outer - 12, cy - 70, "A", anchor="end", size=13, weight="bold"))
    body.append(text(cx + outer + 12, cy - 70, "B", size=13, weight="bold"))
    body.append(segment(cx - outer - 4, cy, 40, cy, ink="truth"))
    body.append(text(36, cy - 8, "to the battery,", anchor="start", size=10))
    body.append(text(36, cy + 18, "ten pairs of plates", anchor="start", size=10))
    body.append(segment(cx + outer + 4, cy, 420, cy, ink="range"))
    body.append(f'<circle cx="450" cy="{cy}" r="28" style="fill:none;stroke:{ink};stroke-width:1.4"/>')
    body.append(segment(450, cy + 18, 462, cy - 20, ink="ink-2", width=1.6))
    body.append(text(450, cy + 46, "galvanometer,", anchor="middle", size=10))
    body.append(text(450, cy + 60, "three feet away", anchor="middle", size=10))
    body.append(text(cx, cy + 4, "soft iron", anchor="middle", size=10, italic=True))
    body.append(text(cx, cy + outer + 34, "6 in across; bar 7/8 in thick", anchor="middle", size=10))
    return svg(520, 340, "Faraday's iron ring of 29 August 1831, wound with helices A and B", "".join(body))


def faraday_figure():
    """The galvanometer coil's current against time in FARADAYS_RING_1831, beside the battery coil's."""
    rows, _ = _record(*FARADAY)
    ts = [1e3 * r[0] for r in rows]
    galv = [1e3 * r[1][GALV][1] for r in rows]
    batt = [r[1][BATT][1] for r in rows]
    top = Frame(70, 20, 400, 110, (0, 4), (-0.1, 0.7))
    low = Frame(70, 175, 400, 150, (0, 4), (-25, 25))
    body = [top.axes(ticks(0, 4, 1), ticks(0, 0.6, 0.2, digits=1), "", "battery coil, A"),
            low.axes(ticks(0, 4, 1), ticks(-20, 20, 10), "t, ms", "other coil, mA")]
    body.append(line(top, list(zip(ts, batt))[::5], "truth"))
    body.append(line(low, list(zip(ts, galv))[::2], "range"))
    body.append(segment(low.x(2), low.y(-25), low.x(2), top.y(0.7), ink="ink-3", dash="3 3"))
    body.append(text(low.x(0.05), top.y(0.66), "make", size=10))
    body.append(text(low.x(2.05), top.y(0.66), "break", size=10))
    return svg(520, 370, "The current in Faraday's second coil: a pulse at make, a pulse at break", "".join(body))


# --- a magnet through a ring ------------------------------------------------------------------------------------

THROUGH = ("MAGNET_THROUGH_A_RING", ("Ring",))
RADIUS, MOMENT, SPEED = 0.05, 1.0, 1.0


def through_at(t):
    """(EMF V, current A, flux Wb) in the ring at the step nearest t."""
    return _at(*THROUGH, t)[1]["Ring"]


def flux_closed(x, a=RADIUS, m=MOMENT):
    """μ₀ m a² / (2 (a² + x²)^(3/2)): a point dipole's flux through a coaxial ring, Wb."""
    return MU0.value * m * a * a / (2.0 * (a * a + x * x) ** 1.5)


def emf_peak_closed(a=RADIUS, m=MOMENT, v=SPEED):
    """The largest |EMF| = v |dΦ/dx| at x = a/2: 3 μ₀ m v x a² / (2 (a² + x²)^(5/2)), V."""
    x = a / 2.0
    return 3.0 * MU0.value * m * v * x * a * a / (2.0 * (a * a + x * x) ** 2.5)


def through_peak():
    """The run's largest |EMF| and |current| on the approach, and the times at which they fall."""
    rows, _ = _record(*THROUGH)
    approach = [r for r in rows if r[0] < 0.15]
    e = max(approach, key=lambda r: abs(r[1]["Ring"][0]))
    i = max(approach, key=lambda r: abs(r[1]["Ring"][1]))
    return e[1]["Ring"][0], e[0], i[1]["Ring"][1], i[0]


def through_ledger():
    """The energy account at the end of the run: heat, work by the pushes, J."""
    _, scene = _record(*THROUGH)
    ledger = scene.induction().ledger()
    return ledger["heat"], ledger["work by pushes"]


def through_figure():
    """Flux, EMF and current against time as the magnet is carried through the ring at 1 m/s."""
    rows, _ = _record(*THROUGH)
    ts = [1e3 * r[0] for r in rows][::10]
    flux = [1e6 * r[1]["Ring"][2] for r in rows][::10]
    emf = [1e6 * r[1]["Ring"][0] for r in rows][::10]
    cur = [1e3 * r[1]["Ring"][1] for r in rows][::10]
    closed = [1e6 * flux_closed(0.15 - t / 1e3) for t in ts]
    top = Frame(80, 20, 400, 110, (0, 300), (0, 14))
    low = Frame(80, 175, 400, 160, (0, 300), (-250, 250))
    body = [top.axes(ticks(0, 300, 50), ticks(0, 12, 4), "", "flux, μWb"),
            low.axes(ticks(0, 300, 50), ticks(-200, 200, 100), "t, ms", "EMF, μV; current, mA")]
    body.append(line(top, list(zip(ts, closed)), "ink-3", 4.0, opacity=0.5))
    body.append(line(top, list(zip(ts, flux)), "truth", 1.6))
    body.append(line(low, list(zip(ts, emf)), "truth", 1.6))
    body.append(line(low, list(zip(ts, cur)), "range", 1.6, dash="5 3"))
    body.append(key(330, 210, [("truth", "EMF, μV"), ("range", "current, mA")]))
    return svg(520, 380, "A magnet carried through a ring: the flux, the EMF and the current", "".join(body))


# --- Lenz's law reversed ----------------------------------------------------------------------------------------

LENZ = ("LENZ_REVERSED", ("Ring",))


def lenz_reversed():
    """The current at 1, 2 and 3 ms with the sign reversed, A; the growth time read from the last two;
    and the ledger at the end: heat, field gain, work by the pushes, J, and whether it is kept."""
    c = [_at(*LENZ, t)[1]["Ring"][1] for t in (0.001, 0.002, 0.003)]
    tau = 0.001 / math.log(c[2] / c[1])
    _, scene = _record(*LENZ)
    ledger = scene.induction().ledger()
    return c, tau, ledger


def faraday_mutual():
    """The coupling read back from the run, R₂ |Q| / I₁ with Q the charge of the make pulse, H,
    beside the engine's mutual inductance of the two coaxial rings at the preset's gap, and R₂."""
    from physics.electromagnetism.induction.flux import mutual_inductance_of_rings
    from simulation.presets.tier11b import FARADAY_GAP, FARADAY_RADIUS

    _, scene = _record(*FARADAY)
    r2 = scene.induction().rings[GALV].resistance.value
    from_run = r2 * abs(faraday_charge()[0]) / faraday_battery_steady()
    m = mutual_inductance_of_rings(FARADAY_RADIUS, FARADAY_RADIUS, FARADAY_GAP)
    return from_run, getattr(m, "value", m), r2


# --- the copper pipe and the bar on rails -----------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def _ran(preset):
    scene = presets.load(presets.find_preset(preset))
    scene.run()
    return scene


def _body(scene, name):
    return next(obj for obj in scene.objects() if obj.name == name)


def pipe_k(stack=1):
    """The wall's drag coefficient F/v for a stack of n magnets, kg/s, by the engine's closed form, the moment from the
    stack's measured face field (Levin's eq. (12))."""
    from physics.electromagnetism.induction.eddy import drag_coefficient_of_wall
    from simulation.presets import tier11b as t

    moment = t.stack_moment(stack)
    return drag_coefficient_of_wall(moment, t.PIPE_INNER, t.PIPE_OUTER, t.PIPE_CONDUCTIVITY).value


def pipe_constants():
    """Levin's pipe and magnet as the record INDUCTION holds them, SI, and one magnet's moment from its face field."""
    from simulation.presets import tier11b as t

    return {"length": t.PIPE_LENGTH.value, "inner": t.PIPE_INNER.value, "outer": t.PIPE_OUTER.value,
            "sigma": t.PIPE_CONDUCTIVITY.value, "mass": t.MAGNET_MASS.value,
            "moment": t.ONE_MOMENT.value}  # fmt: skip


def pipe_run():
    """COPPER_PIPE_BRAKE to its stop: the time the magnet leaves the bottom, s, and its speed then, m/s."""
    scene = _ran("COPPER_PIPE_BRAKE")
    return scene.time.value, abs(_body(scene, "Magnet").particle.v[1].value)


def stacks_run():
    """COPPER_PIPE_STACKS at 3 s: each stack's speed, m/s, and the time of passage L/v, s."""
    scene = _ran("COPPER_PIPE_STACKS")
    length = pipe_constants()["length"]
    out = []
    for label in ("1 magnet", "2 magnets", "3 magnets"):
        v = abs(_body(scene, label).particle.v[1].value)
        out.append((v, length / v))
    return out


def implied_pull():
    """k v_t / M for one magnet, from the run's terminal speed: the pull the brake balances, m/s²."""
    return pipe_k(1) * stacks_run()[0][0] / pipe_constants()["mass"]


def levin_times():
    """Levin's three times of passage, s, from the record INDUCTION."""
    from simulation.datasets.induction import INDUCTION

    keys = ("time of passage, one magnet", "time of passage, two magnets stuck together",
            "time of passage, three magnets stuck together")  # fmt: skip
    return tuple(INDUCTION[k].value.value for k in keys)


def _record_values(keys):
    from simulation.datasets.induction import INDUCTION

    return tuple(INDUCTION[k].value.value for k in keys)


_STACKS = ("one magnet", "two magnets stuck together", "three magnets stuck together")


def levin_fields():
    """The fields Levin measured at the centre of a flat face of one, two and three magnets, T (his Table I)."""
    return _record_values(tuple(f"field at the centre of a flat face, {s}" for s in _STACKS))


def levin_speeds():
    """Levin's Table I: the measured terminal speeds and his model's, m/s, each a tuple for n = 1, 2, 3."""
    return (_record_values(tuple(f"terminal speed measured, {s}" for s in _STACKS)),
            _record_values(tuple(f"terminal speed of the paper's model, {s}" for s in _STACKS)))  # fmt: skip


def _simpson(func, lo, hi, n):
    h = (hi - lo) / n
    total = func(lo) + func(hi) + sum((4 if i % 2 else 2) * func(lo + i * h) for i in range(1, n))
    return total * h / 3


@functools.lru_cache(maxsize=None)
def levin_f(x, steps=4000):
    """Levin's scaling function, his eq. (7): the integral over all y of
    [(y^2 + 1)^(-3/2) - ((y + x)^2 + 1)^(-3/2)]^2, by Simpson's rule after y = tan(theta), whose integrand vanishes at
    theta = -pi/2 and pi/2 (it falls as y^-6 there, times sec^2 theta ~ y^2). An estimate, its step's error unbounded;
    at x = 0.01 it gives f/x^2 within 1e-4 of the small-x limit 45 pi/128."""

    def integrand(theta):
        if abs(abs(theta) - math.pi / 2) < 1e-12:
            return 0.0
        y = math.tan(theta)
        return ((y * y + 1) ** -1.5 - ((y + x) ** 2 + 1) ** -1.5) ** 2 / math.cos(theta) ** 2

    return _simpson(integrand, -math.pi / 2, math.pi / 2, steps)


@functools.lru_cache(maxsize=None)
def levin_model(stack, thick=False):
    """Levin's two-monopole model of a stack of n magnets, his eq. (13), with the record's figures and g = 9.8 m/s^2:
    the terminal speed, m/s, and the time of passage L/v, s. With `thick`, the wall's w f(h/a)/a^2 of eq. (8) becomes
    the integral of f(h/a)/a^2 da from the inner to the outer radius, a thick wall cut into thin ones."""
    from simulation.presets import tier11b as t

    c = pipe_constants()
    a1, a2 = c["inner"], c["outer"]
    r, h = t.MAGNET_RADIUS.value, stack * t.MAGNET_HEIGHT.value
    field, mass, rho = levin_fields()[stack - 1], stack * c["mass"], 1.0 / c["sigma"]
    wall = (a2 - a1) * levin_f(h / a1) / a1**2
    if thick:
        wall = _simpson(lambda a: levin_f(h / a, 2000) / a**2, a1, a2, 40)
    v = 2 * mass * 9.8 * rho * h**2 / (math.pi * field**2 * r**4 * wall * (h**2 + r**2))
    return v, c["length"] / v


def levin_poles():
    """The pole strength q_m = p/h of each stack, A m, from its measured face field (Levin's eq. (12))."""
    from simulation.presets import tier11b as t

    return tuple(t.stack_moment(n).value / (n * t.MAGNET_HEIGHT.value) for n in (1, 2, 3))


def dipole_thin_time():
    """COPPER_PIPE_BRAKE's time with the wall taken thin at the inner radius, w/a^4 in place of (a1^-3 - a2^-3)/3:
    the run's time scaled by the ratio of the two drags, the approximation of Levin's eqs. (6) and (10), s."""
    c = pipe_constants()
    a1, a2 = c["inner"], c["outer"]
    return pipe_run()[0] * ((a2 - a1) / a1**4) / ((a1**-3 - a2**-3) / 3)


def bar_run():
    """BAR_ON_RAILS at its stop, 0.2 s: the bar's speed, m/s, beside 2 e^(-t/tau) with
    tau = m R/(B l)², and the ledger's heat beside the kinetic energy lost, J."""
    scene = _ran("BAR_ON_RAILS")
    v = abs(_body(scene, "Bar").particle.v[0].value)
    tau = 0.1 * 0.01 / (0.5 * 0.2) ** 2
    t = scene.time.value
    ledger = scene.induction().ledger()
    return {"t": t, "v": v, "closed": 2.0 * math.exp(-t / tau), "tau": tau,
            "heat": ledger["heat"], "lost": 0.5 * 0.1 * (4.0 - v * v)}  # fmt: skip
