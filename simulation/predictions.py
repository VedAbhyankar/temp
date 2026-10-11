"""Newton's world, predictions made and tested: the long runs behind the presets of Halley's
comet, Uranus and Neptune, and Mercury's perihelion.

Each run starts from JPL's Horizons (simulation/datasets/horizons.py) and is stepped by Tier 5's
LongRun (engine/tier5_gravitation/long_run.py, A5.29), at a step h and again at h/2: the
finer result is quoted, its truncation estimated as |r_h - r_(h/2)| / 3 (Richardson, p = 2).
The runs take minutes, so each ships precomputed in simulation/datasets/files/runs/, with
its seed (the start, the bodies, the steps), and tests/test_tier5_predictions.py re-runs them
under the slow mark (docs/plans/decisions.md, decision 6). tools/long_runs.py writes them.

Derivations: docs/tier_notes/tier5.md, "Predictions made and tested".
"""

import json
import math
from decimal import Decimal
from pathlib import Path

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation.long_run import LongRun, closest_approaches, richardson
from simulation.datasets import horizons

RUNS = Path(__file__).resolve().parent / "datasets" / "files" / "runs"
DAY = horizons.DAY

# Halley's comet: the start is the epoch of the orbit fitted to the 1682 observations,
# 1682 Aug 31.0 TDB, Horizons record 90000026; the planets there from DE441.
HALLEY_EPOCH = "2335640.500000000"
HALLEY_DURATION = 29000  # days: past the return under the Sun alone, 28 302 days on
HALLEY_STEPS = (1.0 / 16.0, 1.0 / 32.0)  # days: h and h/2
HALLEY_SETS = {
    "the Sun alone": ("Sun",),
    "the Sun, Jupiter and Saturn": ("Sun", "Jupiter", "Saturn"),
    "the planets known in 1759": ("Sun", "Mercury", "Venus", "Earth and Moon", "Mars",
                                  "Jupiter", "Saturn"),  # fmt: skip
    "every planet": ("Sun",) + horizons.PLANETS,
}


def halley_start(pullers):
    """The comet and the pulling bodies at the 1682 epoch, as a LongRun.

    Under the Sun alone the comet is set relative to the Sun, the Sun at rest: the
    two-body problem whose closed form is Kepler's ellipse (A5.29's check)."""
    names = list(pullers) + ["Halley"]
    gms, places, velocities = [], [], []
    for name in names:
        filename = (
            "halley_1682.txt" if name == "Halley" else f"b{horizons.HORIZONS_ID[name]}_1682.txt"
        )
        x, v = horizons.state(filename, HALLEY_EPOCH)
        gms.append(horizons.gm(name))
        places.append(x)
        velocities.append(v)
    if tuple(pullers) == ("Sun",):
        places = [x - places[0] for x in places]
        velocities = [v - velocities[0] for v in velocities]
    return LongRun(names, gms, places, velocities)


def halley_return(pullers, h_days):
    """The Julian days (TDB) of the comet's closest approaches to the Sun, stepped by h."""
    run = halley_start(pullers)
    start = float(HALLEY_EPOCH)
    times = closest_approaches(run, "Halley", "Sun", h_days * DAY, HALLEY_DURATION * DAY)
    return [start + t / DAY for t in times]


def kepler_period(pullers=("Sun",)):
    """The comet's period from its 1682 state under the Sun alone, in days, by Kepler's third
    law: 1/a = 2/r - v^2/(G M) (vis viva), T = 2 pi sqrt(a^3 / (G M))."""
    run = halley_start(pullers)
    d, u = run.relative("Halley", "Sun")
    r = math.sqrt(compensated_sum(c * c for c in d))
    v2 = compensated_sum(c * c for c in u)
    gm = run.gms[run.index("Sun")]
    a = 1.0 / (2.0 / r - v2 / gm)
    return 2.0 * math.pi * math.sqrt(a**3 / gm) / DAY, a


def compute_halley():
    """Every set's perihelion dates at h and h/2, and the estimate: the precomputed run's body."""
    results = {}
    for label, pullers in HALLEY_SETS.items():
        coarse, fine = (halley_return(pullers, h) for h in HALLEY_STEPS)
        results[label] = {
            "pullers": list(pullers),
            "perihelia_h": coarse,
            "perihelia_half": fine,
            "return_jd": fine[-1],
            "truncation_days": richardson(coarse[-1], fine[-1]),
        }
    period, a = kepler_period()
    return {
        "seed": {
            "start": "Horizons, 1682 Aug 31.0 TDB: record 90000026 (SAO/1682) and DE441",
            "epoch_jd": HALLEY_EPOCH,
            "steps_days": list(HALLEY_STEPS),
            "duration_days": HALLEY_DURATION,
            "integrator": "velocity verlet, binary64 (A5.29)",
        },
        "kepler_period_days": period,
        "kepler_semi_major_axis_m": a,
        "runs": results,
    }


def precomputed(name):
    """A precomputed run, as tools/long_runs.py wrote it."""
    return json.loads((RUNS / f"{name}.json").read_text(encoding="utf-8"))


def jd_text(jd):
    """A Julian day as a Gregorian date with its decimal day, '1759 Mar 13.06' (Meeus,
    Astronomical Algorithms, ch. 7), for the explainers."""
    z, f = divmod(jd + 0.5, 1.0)
    alpha = int((z - 1867216.25) / 36524.25)
    a = z + 1 + alpha - int(alpha / 4)
    b = a + 1524
    c = int((b - 122.1) / 365.25)
    d = int(365.25 * c)
    e = int((b - d) / 30.6001)
    day = b - d - int(30.6001 * e) + f
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return f"{int(year)} {names[int(month) - 1]} {day:.2f}"


def seconds_between(jd_text_late, jd_text_early):
    """The seconds between two Julian days printed as texts, worked exactly in decimals."""
    return str((Decimal(jd_text_late) - Decimal(jd_text_early)) * Decimal(86400))


# Uranus wanders, Neptune is found. The start is 1781 Jan 1.0 TDB, the year Herschel found
# Uranus; the planets there from DE441. The sky the runs are set beside is Uranus's place as
# DE441 gives it every 100 days to 1846 Dec 27: its heliocentric direction, a stand-in for
# the observations Le Verrier reduced, which DE441 was fitted to among many others.
URANUS_EPOCH = "2371557.500000000"
URANUS_END = "2395662.500000000"  # 1847 Jan 1.0 TDB, Le Verrier's epoch for the new planet
URANUS_SAMPLE_DAYS = 100
URANUS_FIT_UNTIL = 2395295.5  # 1846 Jan 1.0: the fits use the places through 1845
URANUS_STEPS = (5.0, 2.5)  # days: h and h/2
ARCSEC = math.pi / (180.0 * 3600.0)
AU = 149597870700.0  # m, exact (IAU 2012, resolution B2)


def ecliptic_direction(d):
    """(longitude, latitude) in radians of a heliocentric vector in the ecliptic frame."""
    return math.atan2(d[1], d[0]) % (2 * math.pi), math.atan2(d[2], math.hypot(d[0], d[1]))


def _heliocentric(name, filename_suffix, jd):
    x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_{filename_suffix}.txt", jd)
    sx, sv = horizons.state(f"b10_{filename_suffix}.txt", jd)
    return [c.value for c in (x - sx)], [c.value for c in (v - sv)]


def uranus_sky():
    """[(JD, longitude, latitude)]: Uranus's heliocentric direction from DE441, every 100 days."""
    sky = []
    for jd, _, _, _ in horizons.rows("b7_1781_1847.txt"):
        d, _ = _heliocentric("Uranus", "1781_1847", jd)
        sky.append((float(jd), *ecliptic_direction(d)))
    return sky


def uranus_start(pullers, uranus_shift=(0.0,) * 6, unseen=None):
    """A LongRun at 1781 Jan 1.0: the Sun, `pullers` and Uranus from DE441, Uranus's place
    moved by uranus_shift[:3] (m) and its velocity by uranus_shift[3:] (m/s); `unseen`, a
    planet (G M in m^3/s^2, radius in m, longitude in rad) on a circle in the ecliptic about
    the Sun, prograde: Adams's first trial of 1843 (Monthly Notices 7, 149), at a radius set
    beforehand."""
    names = ["Sun"] + list(pullers) + ["Uranus"]
    gms, places, velocities = [], [], []
    for name in names:
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1781_1847.txt", URANUS_EPOCH)
        gms.append(horizons.gm(name))
        places.append(x)
        velocities.append(v)
    run = LongRun(names, gms, places, velocities)
    _fold_inner_planets(run)
    u = run.index("Uranus")
    run.x[u] = [run.x[u][k] + uranus_shift[k] for k in range(3)]
    run.v[u] = [run.v[u][k] + uranus_shift[3 + k] for k in range(3)]
    if unseen is not None:
        gm, radius, longitude = unseen
        speed = math.sqrt(run.gms[0] / radius)  # a circle: v^2 / r = G M / r^2
        sun_x, sun_v = run.x[0], run.v[0]
        run.names.append("Unseen planet")
        run.gms.append(gm)
        run.x.append([sun_x[0] + radius * math.cos(longitude),
                      sun_x[1] + radius * math.sin(longitude), sun_x[2]])  # fmt: skip
        run.v.append([sun_v[0] - speed * math.sin(longitude),
                      sun_v[1] + speed * math.cos(longitude), sun_v[2]])  # fmt: skip
        run._a = None
    return run


INNER = ("Mercury", "Venus", "Earth and Moon", "Mars")


def _fold_inner_planets(run):
    """The Sun becomes the Sun and the four inner planets as one body at their centre of
    mass, with their G M summed. Seen from Uranus, 19 AU out, they span 1.5 AU at most, and
    what they pull beyond a point mass falls as (1.5 / 19)^2 of their 6 parts in a million.
    Checked by runs (2026-10-07): with Neptune, every planet stepped at half a day keeps
    Uranus within 0.01 arcseconds of DE441 to 1847; folded, at 2.5 days, within 0.05 rms,
    the step's own share. Left out entirely, the inner planets' mass moves Uranus by 49
    arcseconds over the 66 years."""
    total = run.gms[0]
    x = [run.gms[0] * c for c in run.x[0]]
    v = [run.gms[0] * c for c in run.v[0]]
    for name in INNER:
        xi, vi = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1781_1847.txt", URANUS_EPOCH)
        gm = horizons.gm(name).value
        total += gm
        x = [a + gm * c.value for a, c in zip(x, xi)]
        v = [a + gm * c.value for a, c in zip(v, vi)]
    run.gms[0] = total
    run.x[0] = [c / total for c in x]
    run.v[0] = [c / total for c in v]
    run._a = None


def uranus_track(run, h_days):
    """Run to 1847 Jan 1.0; [(JD, longitude, latitude)] of Uranus every 100 days, and the
    unseen planet's heliocentric (longitude, latitude, distance) at the end, if there is one."""
    start, end = float(URANUS_EPOCH), float(URANUS_END)
    per = round(URANUS_SAMPLE_DAYS / h_days)
    track = []

    def record(state):
        d, _ = state.relative("Uranus", "Sun")
        track.append((start + state.time / DAY, *ecliptic_direction(d)))

    record(run)
    count = round((end - start) / h_days)
    for i in range(1, count + 1):
        run.step(h_days * DAY)
        if i % per == 0:
            record(run)
    found = None
    if "Unseen planet" in run.names:
        d, _ = run.relative("Unseen planet", "Sun")
        found = (*ecliptic_direction(d), math.sqrt(compensated_sum(c * c for c in d)))
    return track, found


def residuals(track, sky, until=None):
    """Observed minus computed, in arcseconds: [(JD, longitude * cos(latitude), latitude)]."""
    rows = []
    for (jd, lon, lat), (jd_sky, lon_sky, lat_sky) in zip(track, sky):
        if until is not None and jd > until:
            break
        dlon = (lon_sky - lon + math.pi) % (2 * math.pi) - math.pi
        rows.append((jd, dlon * math.cos(lat_sky) / ARCSEC, (lat_sky - lat) / ARCSEC))
    return rows


def _flat(rows):
    return [c for _, a, b in rows for c in (a, b)]


def least_squares(model, guess, scales, iterations=8):
    """Gauss-Newton: the parameters p minimizing sum r(p)^2, r = model(p) a list of
    residuals; each slope by a finite difference of its scale; the normal equations solved
    by Gaussian elimination. Returns (p, r(p))."""
    p = list(guess)
    for _ in range(iterations):
        r0 = model(p)
        columns = []
        for k, step in enumerate(scales):
            q = list(p)
            q[k] += step
            columns.append([(a - b) / step for a, b in zip(model(q), r0)])
        n = len(p)
        normal = [
            [compensated_sum(a * b for a, b in zip(columns[i], columns[j])) for j in range(n)] for i in range(n)
        ]
        right = [-compensated_sum(a * b for a, b in zip(columns[i], r0)) for i in range(n)]
        delta = _solve(normal, right)
        p = [a + b for a, b in zip(p, delta)]
        if all(abs(d) < 1e-6 * s for d, s in zip(delta, scales)):
            break
    return p, model(p)


def _solve(matrix, right):
    """Gaussian elimination with partial pivoting."""
    n = len(right)
    a = [row[:] + [b] for row, b in zip(matrix, right)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[pivot] = a[pivot], a[i]
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            a[r] = [x - f * y for x, y in zip(a[r], a[i])]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (a[i][n] - compensated_sum(a[i][j] * x[j] for j in range(i + 1, n))) / a[i][i]
    return x


def rms(values):
    return math.sqrt(compensated_sum(v * v for v in values) / len(values))


def precession_in_longitude(jd):
    """p_A, the general precession in longitude from J2000 to the date, in degrees: IAU 2006
    (Capitaine, Wallace and Chapront 2003, A&A 412, 567; as coded in ERFA's p06e.c), to the
    second power of t, Julian centuries from J2000; the higher terms reach 2e-4 arcseconds at
    t = -1.5. A longitude in the ecliptic of J2000 plus p_A is the longitude from the mean
    equinox of the date, as Le Verrier counted it, to within the tilt between the two
    ecliptics, about 70 arcseconds by 1847, whose share of a longitude near the ecliptic is a
    fraction of an arcsecond (an estimate)."""
    t = (jd - 2451545.0) / 36525.0
    return (5028.796195 * t + 1.1054348 * t * t) / 3600.0


BOUVARD_UNTIL = 2386166.5  # 1821 Jan 1.0: Bouvard's tables of 1821 rest on the places to 1820
UNSEEN_RADII_AU = (30.0, 33.0, 36.154, 38.4)  # the unseen planet's circles tried (see notes)
START_LONGITUDES = (0.0, 90.0, 180.0, 270.0)  # degrees: each fit's first guesses


def _shift(p):
    """Uranus's start moved by p[0:3] in units of 10^9 m and p[3:6] in m/s."""
    return [p[0] * 1e9, p[1] * 1e9, p[2] * 1e9, p[3], p[4], p[5]]


def _uranus_fit(sky, until, pullers=("Jupiter", "Saturn"), radius=None, guess=None):
    """Uranus's start, and with `radius` an unseen planet's G M (10^16 m^3/s^2) and starting
    longitude, fitted to the places through `until`, at the coarser step."""

    def model(p):
        unseen = None if radius is None else (p[6] * 1e16, radius, p[7])
        track, _ = uranus_track(uranus_start(pullers, _shift(p), unseen), URANUS_STEPS[0])
        return _flat(residuals(track, sky, until))

    scales = [0.01] * 6 + ([] if radius is None else [0.01, 0.001])
    guess = [0.0] * 6 if guess is None else guess
    return least_squares(model, guess, scales, iterations=10)


def _uranus_report(sky, p, radius=None, pullers=("Jupiter", "Saturn")):
    """The fitted run's residuals and, with an unseen planet, its place on 1847 Jan 1.0, at
    h and h/2."""
    out = {}
    for label, h in zip(("h", "half"), URANUS_STEPS):
        unseen = None if radius is None else (p[6] * 1e16, radius, p[7])
        track, found = uranus_track(uranus_start(pullers, _shift(p), unseen), h)
        out[label] = {"residuals": residuals(track, sky)}
        if found is not None:
            out[label]["longitude_j2000_deg"] = math.degrees(found[0])
            out[label]["latitude_deg"] = math.degrees(found[1])
            out[label]["distance_au"] = found[2] / AU
    return out


def compute_uranus():
    """Bouvard's fit and its failure, Le Verrier's fit without a new planet, the inverse problem
    for each radius tried, and the run with Neptune: the precomputed run's body."""
    sky = uranus_sky()
    bouvard, _ = _uranus_fit(sky, BOUVARD_UNTIL)
    known, known_r = _uranus_fit(sky, URANUS_FIT_UNTIL)
    unseen = {}
    for radius_au in UNSEEN_RADII_AU:
        best = None
        for start in START_LONGITUDES:
            try:
                p, r = _uranus_fit(sky, URANUS_FIT_UNTIL, radius=radius_au * AU,
                                   guess=known + [1.0, math.radians(start)])  # fmt: skip
            except (ValueError, ZeroDivisionError, OverflowError):
                continue  # A5.29: a guess that throws a planet onto Uranus is dropped
            if p[6] > 0 and (best is None or rms(r) < best[2]):
                best = (p, start, rms(r))
        p, start, spread = best
        unseen[str(radius_au)] = {
            "parameters": p,
            "first_guess_deg": start,
            "rms_arcsec": spread,
            "gm_m3_s2": p[6] * 1e16,
            **_uranus_report(sky, p, radius_au * AU),
        }
    neptune = _uranus_report(sky, [0.0] * 6, pullers=("Jupiter", "Saturn", "Neptune"))
    return {
        "seed": {
            "start": "Horizons, 1781 Jan 1.0 TDB: DE441; the inner planets folded into the Sun",
            "epoch_jd": URANUS_EPOCH,
            "end_jd": URANUS_END,
            "steps_days": list(URANUS_STEPS),
            "sky": "DE441's Uranus, every 100 days, heliocentric, ecliptic of J2000",
            "fit_until_jd": URANUS_FIT_UNTIL,
            "bouvard_until_jd": BOUVARD_UNTIL,
            "integrator": "velocity verlet, binary64 (A5.29); fits by Gauss-Newton",
        },
        "bouvard": {"parameters": bouvard, **_uranus_report(sky, bouvard)},
        "known_planets": {
            "parameters": known,
            "rms_arcsec": rms(known_r),
            **_uranus_report(sky, known),
        },
        "unseen_planet": unseen,
        "neptune": neptune,
        "precession_1847_deg": precession_in_longitude(float(URANUS_END)),
    }


def neptune_longitude(suffix):
    """DE441's Neptune, heliocentric: (JD, longitude in the ecliptic of J2000 and from the mean
    equinox of the date, in degrees) for the files b8_<suffix>, b10_<suffix>, first row."""
    jd = horizons.rows(f"b8_{suffix}.txt")[0][0]
    d, _ = _heliocentric("Neptune", suffix, jd)
    lon = math.degrees(ecliptic_direction(d)[0])
    return float(jd), lon, lon + precession_in_longitude(float(jd))


# Mercury's perihelion. The start is 1850 Jan 1.0 TDB, near the middle of the observations
# Le Verrier and Newcomb reduced; the run spans a Julian century.
MERCURY_EPOCH = "2396758.500000000"
MERCURY_CENTURY = 36525  # days
MERCURY_STEPS = (0.125, 0.0625)  # days: h and h/2
MERCURY_SAMPLE_DAYS = 5
PLANETS_BEYOND_MERCURY = ("Venus", "Earth and Moon", "Mars", "Jupiter", "Saturn", "Uranus",
                          "Neptune")  # fmt: skip


def mercury_start(pullers):
    """The Sun, `pullers` and Mercury at 1850 Jan 1.0 TDB from DE441, as a LongRun."""
    names = ["Sun"] + list(pullers) + ["Mercury"]
    gms, places, velocities = [], [], []
    for name in names:
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1850.txt", MERCURY_EPOCH)
        gms.append(horizons.gm(name))
        places.append(x)
        velocities.append(v)
    return LongRun(names, gms, places, velocities)


def perihelion_longitude(run, body="Mercury", centre="Sun"):
    """The longitude of perihelion, varpi = Omega + omega, of the osculating ellipse of `body`
    about `centre`, in radians, in the ecliptic of J2000. From the relative place d and
    velocity u, with mu = G (M + m):

        h = d x u,  e = u x h / mu - d / |d|   (the Laplace-Runge-Lenz vector over mu)
        node n = z x h,  Omega = atan2(n_y, n_x),  omega = the angle from n to e in the plane,

    omega past pi where e points below the ecliptic."""
    d, u = run.relative(body, centre)
    mu = run.gms[run.index(centre)] + run.gms[run.index(body)]
    h = _cross(d, u)
    r = math.sqrt(compensated_sum(c * c for c in d))
    uh = _cross(u, h)
    e = [uh[k] / mu - d[k] / r for k in range(3)]
    n = [-h[1], h[0], 0.0]
    node = math.atan2(n[1], n[0])
    cos_w = compensated_sum(a * b for a, b in zip(n, e)) / (
        math.sqrt(compensated_sum(c * c for c in n)) * math.sqrt(compensated_sum(c * c for c in e))
    )
    omega = math.acos(max(-1.0, min(1.0, cos_w)))
    if e[2] < 0.0:
        omega = 2 * math.pi - omega
    return node + omega


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def perihelion_rate(pullers, h_days):
    """Mercury's perihelion's rate over the century from 1850, arcseconds a Julian century:
    the slope of a straight line fitted by least squares to varpi sampled every 5 days, the
    angle unwound."""
    run = mercury_start(pullers)
    per = round(MERCURY_SAMPLE_DAYS / h_days)
    times, angles = [0.0], [perihelion_longitude(run)]
    for i in range(1, round(MERCURY_CENTURY / h_days) + 1):
        run.step(h_days * DAY)
        if i % per == 0:
            a = perihelion_longitude(run)
            a += 2 * math.pi * round((angles[-1] - a) / (2 * math.pi))
            times.append(run.time / DAY / MERCURY_CENTURY)
            angles.append(a)
    n = len(times)
    mt, ma = compensated_sum(times) / n, compensated_sum(angles) / n
    slope = compensated_sum((t - mt) * (a - ma) for t, a in zip(times, angles)) / compensated_sum(
        (t - mt) ** 2 for t in times
    )
    return slope / ARCSEC


def compute_mercury():
    """The rate under the Sun alone (the integrator's own), with each planet alone, and with
    them all, at h and h/2: the precomputed run's body."""
    rates = {}
    sets = {"the Sun alone": ()}
    sets.update({name: (name,) for name in PLANETS_BEYOND_MERCURY})
    sets["every planet"] = PLANETS_BEYOND_MERCURY
    for label, pullers in sets.items():
        rates[label] = [perihelion_rate(pullers, h) for h in MERCURY_STEPS]
    return {
        "seed": {
            "start": "Horizons, 1850 Jan 1.0 TDB: DE441",
            "epoch_jd": MERCURY_EPOCH,
            "duration_days": MERCURY_CENTURY,
            "steps_days": list(MERCURY_STEPS),
            "sample_days": MERCURY_SAMPLE_DAYS,
            "integrator": "velocity verlet, binary64 (A5.29); slope by least squares",
        },
        "rates_arcsec_per_century": rates,
    }


# Halley's own orbit of 1682, as the Synopsis prints it (London, 1705, English edition, p. 7,
# "The Astronomical Elements of the Motions in a Parabolick Orb"): the ascending node in
# Taurus 21 deg 16' 30"; the inclination 17 deg 56' 0"; the perihelion in Aquarius 2 deg 52'
# 45"; the perihelion distance 58328 parts of the Earth's mean distance, 100000 (log
# 9.765877); the perihelion at London, Sept. 4, 7 h 39 m, Julian calendar (Sept. 14
# Gregorian); 108 deg 23' 45" from the node to the perihelion; retrograde. Longitudes count
# from the equinox of 1682. He took the period as 76 years (Maskelyne 1786; Rigaud 1835, p. 16).
HALLEY_NODE_DEG = 30.0 + 21.0 + 16.0 / 60.0 + 30.0 / 3600.0  # Taurus begins at 30 deg
HALLEY_INCLINATION_DEG = 17.0 + 56.0 / 60.0
HALLEY_PERIHELION_DEG = 300.0 + 2.0 + 52.0 / 60.0 + 45.0 / 3600.0  # Aquarius begins at 300
HALLEY_Q_AU = 0.58328
HALLEY_PERIOD_YEARS = 76.0
JULIAN_YEAR_DAYS = 365.25


def julian_day_halley(year, month, day, hours, minutes):
    """The Julian day of a date as Halley's table prints it: the Julian calendar, the hours of
    equated (mean) time at London counted from noon, the astronomer's day. His example on
    p. 16 shows the count: 7 h P.M. on 1665 March 1 is 96 d 19 h 8 m after "Novemb. 24, 11 h
    52 m", which holds only when both hours run from noon. Meeus, Astronomical Algorithms,
    ch. 7, with B = 0 for the Julian calendar:
        JD = INT(365.25 (Y + 4716)) + INT(30.6001 (M + 1)) + D - 1524.5,  D = day + 1/2 + t."""
    if month <= 2:
        year, month = year - 1, month + 12
    noon = day + 0.5 + (hours + minutes / 60.0) / 24.0
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + noon - 1524.5


# The table's "Temp. equat. Perihelii": 1682 Sept. 4, 7 h 39 m, Julian (Sept. 14, 19 h 39 m
# Gregorian, civil): JD 2335655.31875. London lies 0.1 deg west of Greenwich (24 s), and TDB
# ran ahead of UT by about 10 s in 1682: both under 0.001 days, named and left out.
HALLEY_TP_JD = "2335655.318750000"


def ecliptic_state(q, e, inclination, node, perihelion_arg, gm, since_perihelion):
    """(place, velocity) in m and m/s of a body on a Kepler ellipse about a mass of `gm`, at
    `since_perihelion` seconds after perihelion: angles in radians, the frame the ecliptic.
    Kepler's equation M = E - e sin E solved by Newton's method; then
    r = a (1 - e cos E), the orbit-plane place a (cos E - e), b sin E, rotated by
    R3(node) R1(inclination) R3(perihelion_arg)."""
    a = q / (1.0 - e)
    n = math.sqrt(gm / a**3)
    mean = n * since_perihelion
    big_e = mean
    for _ in range(50):
        big_e -= (big_e - e * math.sin(big_e) - mean) / (1.0 - e * math.cos(big_e))
    b = a * math.sqrt(1.0 - e * e)
    r = a * (1.0 - e * math.cos(big_e))
    rate = n * a / r  # dE/dt
    xo, yo = a * (math.cos(big_e) - e), b * math.sin(big_e)
    vxo, vyo = -a * math.sin(big_e) * rate, b * math.cos(big_e) * rate
    co, so = math.cos(node), math.sin(node)
    ci, si = math.cos(inclination), math.sin(inclination)
    cw, sw = math.cos(perihelion_arg), math.sin(perihelion_arg)

    def turn(x, y):
        x1, y1 = cw * x - sw * y, sw * x + cw * y
        return [co * x1 - so * ci * y1, so * x1 + co * ci * y1, si * y1]

    return turn(xo, yo), turn(vxo, vyo)


def halley_1705_elements(a=None):
    """Halley's elements as an ellipse in the ecliptic of J2000: (q, e, i, node, argument of
    perihelion) in m and radians. The period of 76 years gives a by Kepler's third law,
    a^3 = G M T^2 / (4 pi^2), unless `a` (m) is given. His longitudes are carried from the equinox of 1682 to that of
    J2000 by the general precession, p_A (precession_in_longitude); the slow turn of the
    ecliptic between, under 0.05 deg, is left out (an estimate). His motion is retrograde, so
    the inclination is 180 deg less his 17 deg 56', and the argument of perihelion is the node
    less the perihelion, 108 deg 23' 45", as his table's last column prints."""
    gm = horizons.gm("Sun").value
    period = HALLEY_PERIOD_YEARS * JULIAN_YEAR_DAYS * DAY
    if a is None:
        a = (gm * period**2 / (4.0 * math.pi**2)) ** (1.0 / 3.0)
    q = HALLEY_Q_AU * AU
    shift = -precession_in_longitude(float(HALLEY_TP_JD))  # from 1682's equinox to J2000's
    node = math.radians(HALLEY_NODE_DEG + shift)
    argument = math.radians((HALLEY_NODE_DEG - HALLEY_PERIHELION_DEG) % 360.0)
    return q, 1.0 - q / a, math.radians(180.0 - HALLEY_INCLINATION_DEG), node, argument


def shifted_elements(a_au, shift=None):
    """Halley's elements of 1682 with the semi-major axis `a_au`, each of the four others moved
    by `shift`: {"q_au", "i_deg", "node_deg", "w_deg"} to an amount, the eccentricity then
    e = 1 - q/a. The trace of A5.31: which of Halley's elements carries the return's miss."""
    q, _, inclination, node, argument = halley_1705_elements(a_au * AU)
    shift = shift or {}
    q += shift.get("q_au", 0.0) * AU
    inclination += math.radians(shift.get("i_deg", 0.0))
    node += math.radians(shift.get("node_deg", 0.0))
    argument += math.radians(shift.get("w_deg", 0.0))
    return q, 1.0 - q / (a_au * AU), inclination, node, argument


def _start_from_elements(pullers, suffix, jd, elements, since_perihelion):
    """A LongRun at `jd` from DE441's bodies (files b*_<suffix>) and the comet placed by
    `elements` about the Sun, `since_perihelion` seconds after its perihelion."""
    names = list(pullers) + ["Halley"]
    gms, places, velocities = [], [], []
    for name in pullers:
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_{suffix}.txt", jd)
        gms.append(horizons.gm(name))
        places.append(x)
        velocities.append(v)
    run = LongRun(names[:-1], gms, places, velocities)
    q, e, inclination, node, argument = elements
    d, u = ecliptic_state(q, e, inclination, node, argument, run.gms[0], since_perihelion)
    if tuple(pullers) == ("Sun",):
        run.x[0], run.v[0] = [0.0] * 3, [0.0] * 3
    run.names.append("Halley")
    run.gms.append(0.0)
    run.x.append([run.x[0][k] + d[k] for k in range(3)])
    run.v.append([run.v[0][k] + u[k] for k in range(3)])
    run._a = None
    return run


def halley_1705_return(pullers, h_days):
    """The Julian days of the comet's perihelia from Halley's own orbit, started at his
    perihelion of 1682 and run past 1759."""
    run = _start_from_elements(pullers, "halley1705", HALLEY_TP_JD, halley_1705_elements(), 0.0)
    start = float(HALLEY_TP_JD)
    times = closest_approaches(run, "Halley", "Sun", h_days * DAY, HALLEY_DURATION * DAY)
    return [start + t / DAY for t in times]


# Halley's comet as Clairaut made it (A5.31). Halley's 76 years is a mean of past revolutions,
# so it already holds the planets' pulls; Clairaut worked their pulls over the revolution from
# 1607 to 1682 as well. As an integration: the semi-major axis of the comet's ellipse at the
# 1682 perihelion is chosen so that the run backward among the planets meets Halley's
# perihelion of 1607; the run forward from the same state gives the return. Halley's table,
# p. 7, prints for 1607 "Oct. 16. 3.50" (d. h. m., equated time), node in Taurus 20 deg 21',
# inclination 17 deg 2', perihelion in Aquarius 2 deg 16', perihelion distance 58680.
HALLEY_1607_JD = julian_day_halley(1607, 10, 16, 3, 50)  # 1607 Oct 26, 15 h 50 m Gregorian
CLAIRAUT_SETS = ("the Sun alone", "the Sun, Jupiter and Saturn", "the planets known in 1759",
                 "every planet")  # fmt: skip
# The first semi-major axis tried for each set, from a trial run at h of the reviewer's (AU);
# Kepler's from the 27 352 days under the Sun alone. The shoot moves each.
CLAIRAUT_GUESS_AU = {"the Sun alone": 17.766, "the Sun, Jupiter and Saturn": 18.1436,
                     "the planets known in 1759": 18.1445, "every planet": 18.1453}  # fmt: skip
CLAIRAUT_MISS_DAYS = 0.01  # A5.31: the run backward meets 1607 within this
CLAIRAUT_BACK_DAYS = 28500  # past the 27 352 days to 1607


def previous_perihelion(pullers, a_au, h_days, shift=None):
    """The Julian day of the comet's perihelion before 1682, run backward among `pullers`
    from Halley's 1682 elements with the semi-major axis `a_au` (the others moved by `shift`).
    Newton's law and Verlet are symmetric in time, so the run with every velocity reversed is
    the run backward (A5.31)."""
    elements = shifted_elements(a_au, shift)
    run = _start_from_elements(pullers, "halley1705", HALLEY_TP_JD, elements, 0.0)
    run.v = [[-c for c in w] for w in run.v]
    times = closest_approaches(run, "Halley", "Sun", h_days * DAY, CLAIRAUT_BACK_DAYS * DAY)
    earlier = [t for t in times if t > 0.5 * CLAIRAUT_BACK_DAYS * DAY]  # past the start's own
    return float(HALLEY_TP_JD) - earlier[0] / DAY


def clairaut_shoot(pullers, h_days, a_au, shift=None):
    """The semi-major axis (AU) whose run backward meets HALLEY_1607_JD, and each try as
    (a, miss in days). The first correction takes Kepler's slope, d(miss)/da = -3 T / (2 a);
    the rest are secant steps on the last two tries (A5.31)."""
    tries = [(a_au, previous_perihelion(pullers, a_au, h_days, shift) - HALLEY_1607_JD)]
    period = float(HALLEY_TP_JD) - HALLEY_1607_JD
    a_au = a_au + tries[0][1] / (1.5 * period / a_au)  # the miss falls as a grows
    while True:
        miss = previous_perihelion(pullers, a_au, h_days, shift) - HALLEY_1607_JD
        tries.append((a_au, miss))
        if abs(tries[-1][1]) < CLAIRAUT_MISS_DAYS:  # A5.31: met 1607 within 0.01 days
            return a_au, tries
        if len(tries) >= 6:  # A5.31: a shoot that does not close is refused
            raise ValueError(f"A5.31: the shoot to 1607 did not close: {tries}")
        (a0, f0), (a1, f1) = tries[-2:]
        a_au = a1 - f1 * (a1 - a0) / (f1 - f0)


def clairaut_return(pullers, a_au, h_days, shift=None):
    """The Julian days of the perihelia after 1682, run forward among `pullers` from Halley's
    1682 elements with the semi-major axis `a_au` (the others moved by `shift`)."""
    elements = shifted_elements(a_au, shift)
    run = _start_from_elements(pullers, "halley1705", HALLEY_TP_JD, elements, 0.0)
    times = closest_approaches(run, "Halley", "Sun", h_days * DAY, HALLEY_DURATION * DAY)
    return [float(HALLEY_TP_JD) + t / DAY for t in times]


def clairaut_set(job):
    """One set at one step, job = (label, h in days): the shoot to 1607 and the run forward."""
    label, h_days = job
    a_au, tries = clairaut_shoot(HALLEY_SETS[label], h_days, CLAIRAUT_GUESS_AU[label])
    return {"a_au": a_au, "tries": tries,
            "perihelia": clairaut_return(HALLEY_SETS[label], a_au, h_days)}  # fmt: skip


def compute_halley_clairaut(jobs=map):
    """Every set of CLAIRAUT_SETS shot to 1607 and run forward, at h and h/2: the precomputed
    run's body. jobs: a map over (label, h) pairs, the built-in one or a process pool's."""
    keys = [(label, h) for label in CLAIRAUT_SETS for h in HALLEY_STEPS]
    done = dict(zip(keys, jobs(clairaut_set, keys)))
    runs = {}
    for label in CLAIRAUT_SETS:
        coarse, fine = done[(label, HALLEY_STEPS[0])], done[(label, HALLEY_STEPS[1])]
        estimate = richardson(coarse["perihelia"][-1], fine["perihelia"][-1])
        runs[label] = {"h": coarse, "half": fine, "return_jd": fine["perihelia"][-1],
                       "truncation_days": estimate}  # fmt: skip
    return {
        "seed": {
            "start": "Halley's elements (Synopsis, 1705, p. 7) at his perihelion, 1682 Sept. 4, "
            "7 h 39 m, Julian, hours from noon (JD 2335655.31875); DE441's planets there",
            "target_1607_jd": HALLEY_1607_JD,
            "first_guess_au": CLAIRAUT_GUESS_AU,
            "miss_days": CLAIRAUT_MISS_DAYS,
            "steps_days": list(HALLEY_STEPS),
            "integrator": "velocity verlet, binary64 (A5.29); backward by reversed velocities",
        },
        "runs": runs,
        "sao_1607_jd": {"h": sao_previous_perihelion(HALLEY_STEPS[0]),
                        "half": sao_previous_perihelion(HALLEY_STEPS[1])},  # fmt: skip
    }


# The SAO/1682 orbit as Horizons prints it (record 90000026): its epoch 2335640.5 "may be
# 2335641.0 (hour ambiguous: 12h/0h)".
SAO_1682 = {"q_au": 0.5826210000000001, "e": 0.967933, "tp": 2335655.7793999999,
            "node": 55.5669, "w": 109.2214, "i": 162.2649}  # fmt: skip


def sao_return_from_epoch(epoch_jd, suffix, h_days):
    """The SAO orbit's return when its printed elements are taken to hold at `epoch_jd`:
    the comet placed on that ellipse at that moment, among DE441's planets."""
    e = SAO_1682["e"]
    elements = (SAO_1682["q_au"] * AU, e, math.radians(SAO_1682["i"]),
                math.radians(SAO_1682["node"]), math.radians(SAO_1682["w"]))  # fmt: skip
    since = (float(epoch_jd) - SAO_1682["tp"]) * DAY
    pullers = ("Sun",) + horizons.PLANETS
    run = _start_from_elements(pullers, suffix, epoch_jd, elements, since)
    times = closest_approaches(run, "Halley", "Sun", h_days * DAY, HALLEY_DURATION * DAY)
    return [float(epoch_jd) + t / DAY for t in times]


def sao_previous_perihelion(h_days):
    """The perihelion before 1682 of the orbit fitted to 1682-1836, run backward among every
    planet from its epoch, 2335640.5: what Newton's law gives for 1607 from the true state."""
    elements = (SAO_1682["q_au"] * AU, SAO_1682["e"], math.radians(SAO_1682["i"]),
                math.radians(SAO_1682["node"]), math.radians(SAO_1682["w"]))  # fmt: skip
    since = (float(HALLEY_EPOCH) - SAO_1682["tp"]) * DAY
    run = _start_from_elements(("Sun",) + horizons.PLANETS, "1682", HALLEY_EPOCH, elements, since)
    run.v = [[-c for c in w] for w in run.v]  # the run backward (A5.31)
    times = closest_approaches(run, "Halley", "Sun", h_days * DAY, CLAIRAUT_BACK_DAYS * DAY)
    return float(HALLEY_EPOCH) - [t for t in times if t > 0.5 * CLAIRAUT_BACK_DAYS * DAY][0] / DAY


def compute_halley_1705():
    """Halley's own orbit run three ways at h and h/2, and the SAO orbit from either epoch the
    header allows: the precomputed run's body."""
    runs = {}
    for label in ("the Sun alone", "the Sun, Jupiter and Saturn", "every planet"):
        pullers = HALLEY_SETS[label]
        coarse, fine = (halley_1705_return(pullers, h) for h in HALLEY_STEPS)
        runs[label] = {"perihelia_h": coarse, "perihelia_half": fine, "return_jd": fine[-1],
                       "truncation_days": richardson(coarse[-1], fine[-1])}  # fmt: skip
    epochs = {}
    for epoch, suffix in (("2335640.500000000", "1682"), ("2335641.000000000", "1682noon")):
        epochs[epoch] = sao_return_from_epoch(epoch, suffix, HALLEY_STEPS[1])
    q, e, inclination, node, argument = halley_1705_elements()
    return {
        "seed": {
            "start": "Halley's elements (Synopsis, 1705, p. 7) at his perihelion, "
            "1682 Sept. 4, 7 h 39 m, Julian, hours from noon (JD 2335655.31875); "
            "DE441's planets there",
            "period_years": HALLEY_PERIOD_YEARS,
            "steps_days": list(HALLEY_STEPS),
            "integrator": "velocity verlet, binary64 (A5.29)",
        },
        "elements_j2000": {"q_m": q, "e": e, "i_deg": math.degrees(inclination),
                           "node_deg": math.degrees(node),
                           "argument_deg": math.degrees(argument)},  # fmt: skip
        "runs": runs,
        "sao_epochs": epochs,
    }


def halley_1705_state():
    """The comet at Halley's perihelion of 1682 on his orbit, barycentric, as Vectors of
    quantities in m and m/s for a scene: the Sun's DE441 state plus the comet's place and
    velocity about the Sun (ecliptic_state)."""
    sun_x, sun_v = horizons.state("b10_halley1705.txt", HALLEY_TP_JD)
    q, e, inclination, node, argument = halley_1705_elements()
    gm = horizons.gm("Sun").value
    d, u = ecliptic_state(q, e, inclination, node, argument, gm, 0.0)
    x = Vector(*(c + Quantity(dk, METRE) for c, dk in zip(sun_x, d)))
    v = Vector(*(c + Quantity(uk, METRE_PER_SECOND) for c, uk in zip(sun_v, u)))
    return x, v


# The trace of the shoot's miss (A5.31), with Jupiter and Saturn at h. Halley's errors of 1682
# are his elements less the SAO/1682 orbit's (record 90000026, ecliptic and equinox J2000):
# moving each to the fitted value and shooting again shows how much of the miss it carries.
# His errors of 1607, his elements of that year (Synopsis, p. 7: node in Taurus 20 deg 21',
# inclination 17 deg 2', perihelion in Aquarius 2 deg 16', perihelion distance 58680) less the
# SAO/1607 orbit's (record 90000025: q 0.583615 AU, i 162.9055, node 53.7701, w 107.5503 deg),
# are a second sample of the size of his errors, independent of 1682 and of 1759: each moves
# his 1682 element by that much, and the shifts of the return, in quadrature, are the
# prediction's standard uncertainty from his elements, an estimate (A0.40, A5.31).
SAO_1607 = {"q_au": 0.583615, "i": 162.9055, "node": 53.7701, "w": 107.5503}
HALLEY_1607_ELEMENTS = {"node_deg": 30.0 + 20.0 + 21.0 / 60.0, "i_deg": 17.0 + 2.0 / 60.0,
                        "perihelion_deg": 300.0 + 2.0 + 16.0 / 60.0, "q_au": 0.58680}  # fmt: skip
TRACE_SET = "the Sun, Jupiter and Saturn"


def halley_errors(year):
    """Halley's elements less the fitted orbit's, for 1682 or 1607, as a shift: q in AU, the
    angles in degrees, his longitudes carried to J2000 by the general precession."""
    if year == 1682:
        q, _, inclination, node, argument = halley_1705_elements()
        fitted = SAO_1682
        mine = {"q_au": q / AU, "i": math.degrees(inclination), "node": math.degrees(node),
                "w": math.degrees(argument)}  # fmt: skip
    else:
        h, fitted = HALLEY_1607_ELEMENTS, SAO_1607
        mine = {"q_au": h["q_au"], "i": 180.0 - h["i_deg"],  # retrograde, as for 1682
                "node": h["node_deg"] - precession_in_longitude(HALLEY_1607_JD),
                "w": (h["node_deg"] - h["perihelion_deg"]) % 360.0}  # fmt: skip
    return {"q_au": mine["q_au"] - fitted["q_au"], "i_deg": mine["i"] - fitted["i"],
            "node_deg": mine["node"] - fitted["node"], "w_deg": mine["w"] - fitted["w"]}  # fmt: skip


def trace_jobs():
    """The shifts tried: each of Halley's 1682 errors taken out alone, then all four; each of
    his 1607 errors added to his 1682 element."""
    errors_1682, errors_1607 = halley_errors(1682), halley_errors(1607)
    jobs = [("1682 " + k, {k: -v}) for k, v in errors_1682.items()]
    jobs.append(("1682 all four", {k: -v for k, v in errors_1682.items()}))
    jobs += [("1607 " + k, {k: v}) for k, v in errors_1607.items()]
    return jobs


def trace_one(job):
    """One shift of the trace: the shoot to 1607 and the run forward, Jupiter and Saturn at h."""
    name, shift = job
    pullers, h = HALLEY_SETS[TRACE_SET], HALLEY_STEPS[0]
    a_au, tries = clairaut_shoot(pullers, h, CLAIRAUT_GUESS_AU[TRACE_SET], shift)
    return {"shift": shift, "a_au": a_au, "tries": tries,
            "return_jd": clairaut_return(pullers, a_au, h, shift)[-1]}  # fmt: skip


def compute_halley_trace(jobs=map):
    """The trace of the shoot's miss and the prediction's uncertainty from Halley's elements:
    the precomputed run's body. jobs: a map over trace_jobs(), the built-in or a pool's."""
    specs = trace_jobs()
    done = dict(zip([name for name, _ in specs], jobs(trace_one, specs)))
    base = precomputed("halley_clairaut")["runs"][TRACE_SET]["h"]
    for each in done.values():
        each["moves_days"] = each["return_jd"] - base["perihelia"][-1]
    from_1607 = [done[k]["moves_days"] for k in done if k.startswith("1607")]
    return {
        "seed": {
            "set": TRACE_SET,
            "step_days": HALLEY_STEPS[0],
            "errors_1682": halley_errors(1682),
            "errors_1607": halley_errors(1607),
            "base_return_jd": base["perihelia"][-1],
            "integrator": "velocity verlet, binary64 (A5.29); backward by reversed velocities",
        },
        "trace": done,
        "sigma_days": math.sqrt(compensated_sum(m * m for m in from_1607)),  # A5.31: in quadrature
    }
