"""Neptune predicted: Le Verrier's and Adams's planets run as they were given, and the inverse
problem worked from a grid of first guesses.

Each run starts at 1690 Jan 1.0 TDB, the year of Flamsteed's first sight of Uranus, from DE441
(simulation/datasets/files/horizons/*_1690_1847.txt), and is stepped by Tier 5's LongRun (A5.29)
to 1847 Jan 1.0. The sky the runs are set beside is DE441's Uranus every 100 days, a stand-in
for the observations Le Verrier and Adams reduced. A predicted planet enters on the ellipse its
author printed, in the ecliptic, carried back to 1690 by Kepler's equation. The runs ship
precomputed (tools/long_runs.py neptune), with their seeds (decision 6).

Derivations: docs/tier_notes/tier5.md, "Uranus wanders, and Neptune is found".
"""

import math
from concurrent.futures import ProcessPoolExecutor

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier5_gravitation.long_run import LongRun
from simulation import predictions
from simulation.datasets import horizons, neptune

DAY = horizons.DAY
AU = predictions.AU
ARCSEC = predictions.ARCSEC
SUFFIX = "1690_1847"
EPOCH = "2338320.500000000"  # 1690 Jan 1.0 TDB
END = 2395662.5  # 1847 Jan 1.0 TDB
FIT_UNTIL = predictions.URANUS_FIT_UNTIL  # 1846 Jan 1.0: the places through 1845
SAMPLE_DAYS = 100
STEPS = (5.0, 2.5)  # days: h and h/2, for the reported runs
GRID_STEP = STEPS[0]  # days: the inverse problem's fits
GRID_AXES_AU = (36.154,)  # Le Verrier's axis, from every first guess
OTHER_AXES_AU = (30.0, 33.0, 38.4)  # each from the best first guess at 36.154 AU
GRID_LONGITUDES = tuple(range(0, 360, 30))  # degrees: the first guesses of the planet's place
GRID_ECCENTRICITIES = (0.0, 0.1)  # first guesses; 0.1 with perihelion opposite the place


def julian_day(year, month, day):
    """The Julian day of a Gregorian date at 0 h (Meeus, Astronomical Algorithms, ch. 7)."""
    if month <= 2:
        year, month = year - 1, month + 12
    a = year // 100
    b = 2 - a + a // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5


ELEMENT_EPOCHS = {
    "Le Verrier": julian_day(1847, 1, 1),
    "Adams, October 1845": julian_day(1845, 10, 1),
    "Adams, Hypothesis II (September 1846)": julian_day(1846, 10, 6),
}


def kepler(mean_anomaly, e):
    """E with E - e sin E = M, by Newton's method from E = M (e below 1, A5.29)."""
    if not 0.0 <= e < 1.0:  # A5.29: an ellipse has 0 <= e < 1
        raise ValueError(f"an ellipse's eccentricity lies in [0, 1), not {e}")
    big_e = mean_anomaly
    for _ in range(50):
        step = (big_e - e * math.sin(big_e) - mean_anomaly) / (1.0 - e * math.cos(big_e))
        big_e -= step
        if abs(step) < 1e-15:
            break
    return big_e


def ellipse_state(a, e, perihelion, mean_longitude, mu, dt):
    """Heliocentric (place, velocity) in the ecliptic, dt seconds after the elements' epoch:
        M = L - varpi + n dt,  n = sqrt(mu / a^3),  E - e sin E = M,
        r = a (1 - e cos E),  tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2),  lambda = nu + varpi,
        v_r = sqrt(mu/p) e sin nu,  v_t = sqrt(mu/p) (1 + e cos nu),  p = a (1 - e^2).
    a in m, angles in rad, mu in m^3/s^2."""
    n = math.sqrt(mu / a**3)
    big_e = kepler((mean_longitude - perihelion + n * dt) % (2 * math.pi), e)
    r = a * (1.0 - e * math.cos(big_e))
    nu = 2.0 * math.atan2(math.sqrt(1 + e) * math.sin(big_e / 2), math.sqrt(1 - e) * math.cos(big_e / 2))
    lam = nu + perihelion
    p = a * (1.0 - e * e)
    vr, vt = math.sqrt(mu / p) * e * math.sin(nu), math.sqrt(mu / p) * (1 + e * math.cos(nu))
    c, s = math.cos(lam), math.sin(lam)
    return [r * c, r * s, 0.0], [vr * c - vt * s, vr * s + vt * c, 0.0]


def printed_elements(name):
    """(a in m, e, varpi, L, mass over the Sun's, epoch JD): an author's printed elements, the
    longitudes moved from the mean equinox of the epoch to that of J2000 by -p_A (the
    ecliptic's own turn, about 70 arcseconds by 1847, left out: an estimate)."""
    el = neptune.ELEMENTS[name]
    jd = ELEMENT_EPOCHS[name]
    shift = predictions.precession_in_longitude(jd)
    if "a_au" in el:
        a = float(el["a_au"]) * AU
    else:  # Adams's Hypothesis II: a = a_Uranus / (a/a'), his Uranus 19.191
        a = float(neptune.ADAMS_URANUS_A_AU) / float(el["a_over_uranus"]) * AU
    varpi = math.radians(neptune.degrees(*el["perihelion_deg"]) - shift)
    mean = math.radians(neptune.degrees(*el["mean_longitude_deg"]) - shift)
    return a, float(el["e"]), varpi, mean, neptune.mass_over_sun(name), jd


def sun_gm():
    return horizons.gm("Sun").value


def longitude_of_date(name_or_elements, jd):
    """The planet's true heliocentric longitude on its ellipse at jd, from the mean equinox of
    the date, in degrees: the prediction as its author would have read it."""
    el = printed_elements(name_or_elements) if isinstance(name_or_elements, str) else name_or_elements
    a, e, varpi, mean, mass, epoch = el
    x, _ = ellipse_state(a, e, varpi, mean, sun_gm() * (1 + mass), (jd - epoch) * DAY)
    lon = math.degrees(math.atan2(x[1], x[0])) % 360.0
    return (lon + predictions.precession_in_longitude(jd)) % 360.0, math.hypot(x[0], x[1]) / AU


def start(pullers=("Jupiter", "Saturn"), shift=(0.0,) * 6, unseen=None):
    """A LongRun at 1690 Jan 1.0: the Sun with the inner planets folded in, `pullers` and
    Uranus from DE441, Uranus moved by shift (m, m/s); `unseen`, (a, e, varpi, L, mass over
    the Sun's, epoch JD), a planet on that ellipse carried to 1690 by Kepler's equation, about
    the centre of mass of the bodies inside it: set about the Sun alone, it takes on the Sun's
    13 m/s swing about that centre, and its run drifts 1.25 degrees from its ellipse by 1847."""
    names = ["Sun"] + list(pullers) + ["Uranus"]
    gms, places, velocities = [], [], []
    for name in names:
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_{SUFFIX}.txt", EPOCH)
        gms.append(horizons.gm(name))
        places.append(x)
        velocities.append(v)
    run = LongRun(names, gms, places, velocities)
    _fold(run)
    u = run.index("Uranus")
    run.x[u] = [run.x[u][k] + shift[k] for k in range(3)]
    run.v[u] = [run.v[u][k] + shift[3 + k] for k in range(3)]
    if unseen is not None:
        a, e, varpi, mean, mass, epoch = unseen
        gm = sun_gm() * mass
        if not gm > 0.0:  # A5.29: a body's G M is zero or above; a planet that pulls, above
            raise ValueError("an unseen planet needs a mass above zero")
        inner = compensated_sum(run.gms)  # the planet circles the centre of mass of every body inside it
        cx = [compensated_sum(g * p[k] for g, p in zip(run.gms, run.x)) / inner for k in range(3)]
        cv = [compensated_sum(g * w[k] for g, w in zip(run.gms, run.v)) / inner for k in range(3)]
        x, v = ellipse_state(a, e, varpi, mean, inner + gm, (float(EPOCH) - epoch) * DAY)
        run.names.append("Unseen planet")
        run.gms.append(gm)
        run.x.append([cx[k] + x[k] for k in range(3)])
        run.v.append([cv[k] + v[k] for k in range(3)])
        run._a = None
    return run


def _fold(run):
    """The Sun and the four inner planets as one body at their centre of mass (the reasoning
    and its check: predictions._fold_inner_planets)."""
    total = run.gms[0]
    x = [total * c for c in run.x[0]]
    v = [total * c for c in run.v[0]]
    for name in predictions.INNER:
        xi, vi = horizons.state(f"b{horizons.HORIZONS_ID[name]}_{SUFFIX}.txt", EPOCH)
        gm = horizons.gm(name).value
        total += gm
        x = [a + gm * c.value for a, c in zip(x, xi)]
        v = [a + gm * c.value for a, c in zip(v, vi)]
    run.gms[0] = total
    run.x[0] = [c / total for c in x]
    run.v[0] = [c / total for c in v]
    run._a = None


def sky():
    """[(JD, longitude, latitude)]: DE441's Uranus, heliocentric, every 100 days from 1690."""
    return _directions("Uranus")


def _directions(name):
    out = []
    for jd, _, _, _ in horizons.rows(f"b{horizons.HORIZONS_ID[name]}_{SUFFIX}.txt"):
        d, _ = predictions._heliocentric(name, SUFFIX, jd)
        out.append((float(jd), *predictions.ecliptic_direction(d)))
    return out


def track(run, h_days):
    """Run to 1847 Jan 1.0; Uranus's [(JD, longitude, latitude)] every 100 days, and the unseen
    planet's heliocentric (longitude J2000 in degrees, distance in AU) at the end."""
    begin = float(EPOCH)
    per = round(SAMPLE_DAYS / h_days)
    rows = []

    def record():
        d, _ = run.relative("Uranus", "Sun")
        rows.append((begin + run.time / DAY, *predictions.ecliptic_direction(d)))

    record()
    for i in range(1, round((END - begin) / h_days) + 1):
        run.step(h_days * DAY)
        if i % per == 0:
            record()
    found = None
    if "Unseen planet" in run.names:
        d, _ = run.relative("Unseen planet", "Sun")
        found = (math.degrees(math.atan2(d[1], d[0])) % 360.0, math.sqrt(compensated_sum(c * c for c in d)) / AU)
    return rows, found


def _shift(p):
    return [p[0] * 1e9, p[1] * 1e9, p[2] * 1e9, p[3], p[4], p[5]]


def damped_least_squares(model, guess, scales, iterations=15):
    """Gauss-Newton (predictions.least_squares's step), the step halved up to six times while
    it raises the sum of squares; a model that throws (A5.29) counts as a raise. (p, r(p))."""
    p = list(guess)
    r0 = model(p)
    s0 = compensated_sum(c * c for c in r0)
    for _ in range(iterations):
        columns = []
        for k, step in enumerate(scales):
            q = list(p)
            q[k] += step
            columns.append([(a - b) / step for a, b in zip(model(q), r0)])
        n = len(p)
        normal = [[compensated_sum(a * b for a, b in zip(columns[i], columns[j])) for j in range(n)] for i in range(n)]
        right = [-compensated_sum(a * b for a, b in zip(columns[i], r0)) for i in range(n)]
        delta = predictions._solve(normal, right)
        for _ in range(7):
            q = [a + b for a, b in zip(p, delta)]
            try:
                r1 = model(q)
                s1 = compensated_sum(c * c for c in r1)
            except (ValueError, ZeroDivisionError, OverflowError):
                s1 = math.inf
            if s1 < s0:
                break
            delta = [d / 2 for d in delta]
        else:
            break
        converged = all(abs(d) < 1e-6 * s for d, s in zip(delta, scales))
        p, r0, s0 = q, r1, s1
        if converged:
            break
    return p, r0


def fit_uranus(sky_rows, unseen=None, pullers=("Jupiter", "Saturn"), h=STEPS[0]):
    """Uranus's start fitted to the places through 1845 with `unseen` held as printed."""

    def model(p):
        rows, _ = track(start(pullers, _shift(p), unseen), h)
        return predictions._flat(predictions.residuals(rows, sky_rows, FIT_UNTIL))

    return damped_least_squares(model, [0.0] * 6, [0.01] * 6, iterations=6)


def report(sky_rows, p, unseen=None, pullers=("Jupiter", "Saturn")):
    """The fitted run's residuals and the unseen planet's place on 1847 Jan 1.0, at h and h/2."""
    out = {}
    for label, h in zip(("h", "half"), STEPS):
        rows, found = track(start(pullers, _shift(p), unseen), h)
        res = predictions.residuals(rows, sky_rows)
        out[label] = {"residuals": res,
                      "rms_to_1845_arcsec": predictions.rms(predictions._flat(predictions.residuals(rows, sky_rows, FIT_UNTIL)))}  # fmt: skip
        if found is not None:
            out[label]["longitude_1847_of_date_deg"] = found[0] + predictions.precession_in_longitude(END)
            out[label]["distance_1847_au"] = found[1]
    return out


def galle_jd():
    """Galle's moment, 1846 Sep 23, 12 h 0 m 14.6 s Berlin mean time, as the Horizons file of it
    gives it (its first row, 11 h 00 m TDB)."""
    return float(horizons.rows("b8_galle.txt")[0][0])


def prediction(name, sky_rows):
    """An author's planet as printed: its place at its epoch, at Galle's moment and on 1847 Jan
    1.0 on its ellipse; Uranus's start fitted with it, the residuals at h and h/2."""
    el = printed_elements(name)
    p, _ = fit_uranus(sky_rows, el)
    return {
        "elements_j2000": list(el),
        "at_epoch": longitude_of_date(el, el[5]),
        "at_galle": longitude_of_date(el, galle_jd()),
        "at_1847": longitude_of_date(el, END),
        "uranus_shift": p,
        **report(sky_rows, p, el),
    }


def _family_model(sky_rows, a, h):
    def unseen(p):
        e = math.hypot(p[8], p[9])
        return (a, e, math.atan2(p[8], p[9]), p[7], p[6] * 1e16 / sun_gm(), END)

    def model(p):
        rows, _ = track(start(shift=_shift(p), unseen=unseen(p)), h)
        return predictions._flat(predictions.residuals(rows, sky_rows, FIT_UNTIL))

    return model, unseen


def family_member(args):
    """One fit of the inverse problem: the axis a fixed, Uranus's start, the planet's G M
    (10^16 m^3/s^2), its mean longitude on 1847 Jan 1.0 and (e sin varpi, e cos varpi) free,
    from one first guess. None where the fit fails (A5.29)."""
    a_au, lon0, e0 = args
    sky_rows = sky()
    a = a_au * AU
    model, unseen = _family_model(sky_rows, a, GRID_STEP)
    varpi0 = math.radians(lon0 + 180.0)
    guess = [0.0] * 6 + [1.0, math.radians(lon0), e0 * math.sin(varpi0), e0 * math.cos(varpi0)]
    try:
        p, r = damped_least_squares(model, guess, [0.01] * 6 + [0.01, 0.001, 0.001, 0.001], iterations=6)
    except (ValueError, ZeroDivisionError, OverflowError):
        return {"axis_au": a_au, "guess_deg": lon0, "guess_e": e0, "failed": True}
    el = unseen(p)
    fine, _ = _family_model(sky_rows, a, STEPS[0])
    return {
        "axis_au": a_au, "guess_deg": lon0, "guess_e": e0, "failed": False,
        "rms_arcsec": predictions.rms(fine(p)), "rms_at_grid_step_arcsec": predictions.rms(r),
        "gm_m3_s2": p[6] * 1e16, "e": el[1],
        "perihelion_of_date_deg": (math.degrees(el[2]) + predictions.precession_in_longitude(END)) % 360,
        "at_galle_deg": longitude_of_date(el, galle_jd())[0],
        "at_1822_deg": longitude_of_date(el, julian_day(1822, 1, 1))[0],
        "parameters": p,
    }  # fmt: skip


def conjunction_jd():
    """The JD of Uranus's and Neptune's heliocentric conjunction from DE441's samples, the
    longitude difference crossing zero, interpolated linearly."""
    u, n = _directions("Uranus"), _directions("Neptune")
    last = None
    for (jd, lu, _), (_, ln, _) in zip(u, n):
        d = (lu - ln + math.pi) % (2 * math.pi) - math.pi
        if last is not None and last[1] < 0.0 <= d:
            return last[0] + (jd - last[0]) * (-last[1]) / (d - last[1])
        last = (jd, d)
    return None


def drift_deg(a_fit_au, a_true_au, years):
    """How far a planet on a circle of a_fit falls behind one of a_true in `years`, both at the
    same place at the start, from Kepler's third law: n = 360 deg / a^1.5 a year (a in AU):
        drift = 360 (a_true^-1.5 - a_fit^-1.5) years."""
    return 360.0 * (a_true_au**-1.5 - a_fit_au**-1.5) * years


def _known(_=None):
    sky_rows = sky()
    known, _ = fit_uranus(sky_rows)
    return {"parameters": known, **report(sky_rows, known)}


def _prediction(name):
    return prediction(name, sky())


def compute_neptune(workers=4):
    """Every prediction run as printed, the runs without a planet and with Neptune, and the
    inverse problem's family: the precomputed run's body."""
    sky_rows = sky()
    grid = [(a, lon, e) for a in GRID_AXES_AU for lon in GRID_LONGITUDES for e in GRID_ECCENTRICITIES]
    with ProcessPoolExecutor(workers) as pool:
        known = pool.submit(_known)
        made = {name: pool.submit(_prediction, name) for name in neptune.ELEMENTS}
        family = list(pool.map(family_member, grid))
        seed = min((f for f in family if not f["failed"]), key=lambda f: f["rms_arcsec"])
        axes = list(pool.map(family_member, [(a, seed["guess_deg"], seed["guess_e"]) for a in OTHER_AXES_AU]))
        known = known.result()
        made = {name: job.result() for name, job in made.items()}
    return {
        "seed": {
            "start": "Horizons, 1690 Jan 1.0 TDB: DE441; the inner planets folded into the Sun",
            "epoch_jd": EPOCH, "end_jd": END, "fit_until_jd": FIT_UNTIL,
            "steps_days": list(STEPS), "grid_step_days": GRID_STEP,
            "grid": {"axes_au": list(GRID_AXES_AU), "other_axes_au": list(OTHER_AXES_AU),
                     "longitudes_deg": list(GRID_LONGITUDES),
                     "eccentricities": list(GRID_ECCENTRICITIES), "count": len(grid)},
            "sky": "DE441's Uranus, every 100 days, heliocentric, ecliptic of J2000",
            "integrator": "velocity verlet, binary64 (A5.29); fits by damped Gauss-Newton",
        },
        "galle_jd": galle_jd(),
        "known_planets": known,
        "neptune": report(sky_rows, [0.0] * 6, pullers=("Jupiter", "Saturn", "Neptune")),
        "predictions": made,
        "family": family,
        "other_axes": axes,
        "conjunction_jd": conjunction_jd(),
    }  # fmt: skip


def reduced_place(distance_au):
    """Galle's sighting reduced to the Sun as Le Verrier reduced it, in degrees from the mean
    equinox of the date. Galle saw a direction from the Earth; a heliocentric longitude needs a
    distance as well. DE441's Neptune is seen from DE441's Earth at Galle's moment, and the
    planet set on that line at `distance_au` from the Sun:
        u = (N - E) / |N - E|,   |E + t u| = rho,   t = -(E . u) + sqrt((E . u)^2 - |E|^2 + rho^2),
    E and N heliocentric. At Neptune's own distance it gives DE441's place; at Le Verrier's
    33.06 AU, his reduction. Light time and aberration are left out: together under 0.01 degree
    (Neptune moves 0.006 degree a day; aberration is 20.5 arcseconds; an estimate)."""
    jd = horizons.rows("b8_galle.txt")[0][0]
    sun, _ = horizons.state("b10_galle.txt", jd)
    earth, _ = horizons.state("b399_galle.txt", jd)
    planet, _ = horizons.state("b8_galle.txt", jd)
    e = [c.value for c in earth - sun]
    line = [c.value for c in planet - earth]
    length = math.sqrt(compensated_sum(c * c for c in line))
    u = [c / length for c in line]
    along = compensated_sum(a * b for a, b in zip(e, u))
    rho = distance_au * AU
    t = -along + math.sqrt(along * along - compensated_sum(c * c for c in e) + rho * rho)
    place = [a + t * b for a, b in zip(e, u)]
    lon = math.degrees(predictions.ecliptic_direction(place)[0])
    return (lon + predictions.precession_in_longitude(float(jd))) % 360.0


def axis_check(workers=4):
    """The axes 30, 33 and 38.4 AU fitted from 12 first guesses each (mean longitudes every 30
    degrees, e = 0): the check that the best first guess at 36.154 AU finds their least. Run on
    demand (python -c "from simulation import neptune; print(neptune.axis_check())"), about 20
    minutes on four cores, and kept out of the precomputed run."""
    grid = [(a, lon, 0.0) for a in OTHER_AXES_AU for lon in GRID_LONGITUDES]
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(family_member, grid))


def predicted_state(name, jd):
    """An author's planet on its printed ellipse at jd: heliocentric (place, velocity) in m and
    m/s, in the ecliptic of J2000."""
    a, e, varpi, mean, mass, epoch = printed_elements(name)
    return ellipse_state(a, e, varpi, mean, sun_gm() * (1 + mass), (jd - epoch) * DAY)


def precomputed():
    """The precomputed run, as tools/long_runs.py neptune wrote it."""
    return predictions.precomputed("neptune")


def best_by_axis(family):
    """{axis: the fit leaving the least rms}, over the grid's fits that did not fail."""
    best = {}
    for fit in family:
        if fit["failed"]:
            continue
        key = str(fit["axis_au"])
        if key not in best or fit["rms_arcsec"] < best[key]["rms_arcsec"]:
            best[key] = fit
    return best
