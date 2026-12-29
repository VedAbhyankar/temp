"""General relativity from the metric, checked against known numbers: each figure with its range and its source.

Every figure here comes from a metric (physics.relativity.general) and its geodesics or its components, with nothing
written for the case at hand: the perihelion from a timelike geodesic of Schwarzschild's metric, the deflection and
the Shapiro delay from null geodesics, the ISCO and the photon sphere from the circular family, the frame dragging
from the curl of the weak field's h_0i, the two-mass field from a Poisson solve on a grid.

Each row of `table()` is (check, the run's figure, its error and how the error was found, the reference, its
source). Errors: "step doubling" and "rtol / 32" are estimates of the integrator's error (labelled, A15b.4);
"enclosure" is an interval proven by the arithmetic of mathematics.interval; "inputs" propagates the stated
uncertainties of the inputs by the derivative of the figure (first order).

    python -m simulation.gr_checks
"""

from __future__ import annotations

import math

from physics.relativity.general import circular, solutions, weak_field
from physics.relativity.general import shapiro as shapiro_15c
from simulation.spacetime import geodesics as G

C = 299792458.0
ARCSEC = 206264.80624709636  # arcseconds a radian
MAS = ARCSEC * 1000.0
JULIAN_YEAR = 365.25 * 86400.0
JULIAN_CENTURY = 100 * JULIAN_YEAR
AU = 149597870700.0  # m, exact (IAU 2012 B2)

# the Sun: GM (TCB-compatible, IERS Conventions 2010, Table 1.1), uncertainty 1e10 m^3/s^2 (DE430's fit)
SUN_GM, SUN_GM_SIGMA = 1.32712440041e20, 1e10
R_SUN_IAU2015 = 6.957e8  # m, nominal (Prsa et al. 2016)
R_SUN_ALLEN = 6.960e8  # m, the older value of Allen's Astrophysical Quantities (1973), behind the quoted 1.7505"
# Mercury: JPL approximate positions, Table 1 (J2000): a = 0.38709927 au, e = 0.20563593 (simulation/datasets)
MERCURY_A_AU, MERCURY_E = 0.38709927, 0.20563593
PARK_2017_ADVANCE = 42.9799  # "/century, the GR part (Park et al. 2017, AJ 153, 121), as Wikipedia cites it
# Earth and Gravity Probe B
EARTH_GM = 3.986004418e14  # m^3/s^2, IERS 2010 Table 1.1, uncertainty 8e5
EARTH_C_MOMENT = 8.034e37  # kg m^2, the polar moment C = 0.3307 M a^2 (Yoder 1995, AGU Reference Shelf 1, Table 3)
EARTH_C_SIGMA = 0.002e37  # kg m^2, from the last digit of C/(M a^2) = 0.3307 (a labelled reading)
EARTH_OMEGA = 7.292115e-5  # rad/s, IERS 2010 nominal mean rate
GPB_A, GPB_A_SIGMA = 7027.4e3, 1e3  # m, the orbit's semi-major axis (642 km altitude; Everitt et al. 2015, CQG 32,
# 224001, section 2, as recalled: unverified, so given 1 km)
IM_PEG_DEC = math.radians(16.841)  # the guide star IM Pegasi's declination (Hipparcos; the spin's direction)
EVERITT_FRAME, EVERITT_FRAME_SIGMA, EVERITT_FRAME_GR = -37.2, 7.2, -39.2  # mas/yr (Everitt et al. 2011, PRL 106,
# 221101: measured and the GR prediction)
EVERITT_GEO, EVERITT_GEO_SIGMA, EVERITT_GEO_GR = -6601.8, 18.3, -6606.1  # mas/yr, same source


def mercury():
    """(advance "/century, step-doubling error, inputs error, the closed form 6 pi m/(a(1-e^2)) per orbit scaled by the
    run's own period)."""
    m = SUN_GM / C ** 2
    a, e = MERCURY_A_AU * AU, MERCURY_E
    g = solutions.schwarzschild(m)

    def per_century(n):
        adv, period, _ = G.perihelion_advance(g, a * (1 - e), a * (1 + e), n)
        return adv * ARCSEC * JULIAN_CENTURY / period

    fine, err = G.step_doubling(per_century, 8000)
    # inputs: the advance per century scales as GM^(3/2) / (a^(5/2) (1 - e^2)); a and e to their last digits
    rel = math.sqrt((1.5 * SUN_GM_SIGMA / SUN_GM) ** 2 + (2.5 * 0.5e-8 / MERCURY_A_AU) ** 2
                    + (2 * e / (1 - e * e) * 0.5e-8) ** 2)
    return fine, err, fine * rel


def deflection():
    """(deflection " at b = R_sun (IAU 2015), the rtol estimate, the same at R_sun = 6.960e8 m, 4m/b + 15 pi m^2/(4b^2))."""
    m = SUN_GM / C ** 2
    g = solutions.schwarzschild(m)
    out = []
    for b in (R_SUN_IAU2015, R_SUN_ALLEN):
        fine, _ = G.deflection(g, b, 1e4 * b, 1e-13)
        coarse, _ = G.deflection(g, b, 1e4 * b, 32e-13)
        out.append((fine * ARCSEC, abs(fine - coarse) * ARCSEC))
    b = R_SUN_IAU2015
    closed = (4 * m / b + 15 * math.pi * m * m / (4 * b * b)) * ARCSEC
    return out[0][0], out[0][1], out[1][0], closed


def shapiro():
    """(round-trip delay in microseconds at Cassini's 2002 geometry from the null geodesic, Tier 15c's quadrature of
    the same delay, the first-order closed form): the geometry of physics.relativity.general.shapiro."""
    p = shapiro_15c.SHAPIRO_DELAY_CASSINI
    gm, r_e, r_p, b = p["gm"], p["r_e"], p["r_p"], p["b"]
    m = gm / C ** 2
    metric = solutions.schwarzschild(m)
    r0 = shapiro_15c.turning_radius(gm, b)
    A = lambda r: 1 - 2 * m / r  # noqa: E731 (g_00 of the run's own metric, read by circular.equatorial)
    start = [0.0, r0, math.pi / 2, 0.0, 1 / A(r0), 0.0, 0.0, b / r0 ** 2]  # E = 1, L = b: v^0 = 1/A, v^phi = b/r^2
    run = G.AdaptiveGeodesic(metric, start, r_p * 1.02, rtol=1e-13)
    legs = []
    for target in (r_e, r_p):
        rs = [x[1] - target for x in run.x]
        lam, idx = G.crossing(run, rs, after=2, rising=True)
        ts = [run.lam[i] for i in idx]
        legs.append((G._cubic_at(ts, [run.x[i][0] for i in idx], lam), G._cubic_at(ts, [run.x[i][3] for i in idx], lam)))
    light = legs[0][0] + legs[1][0]
    psi = legs[0][1] + legs[1][1]
    rho_e, rho_p = shapiro_15c.isotropic_radius(gm, r_e), shapiro_15c.isotropic_radius(gm, r_p)
    chord = math.sqrt((rho_e + rho_p) ** 2 - 4.0 * rho_e * rho_p * math.cos(0.5 * psi) ** 2)
    geodesic = 2.0 * (light - chord) / C
    return geodesic * 1e6, shapiro_15c.integrated_round_trip(gm, r_e, r_p, b) * 1e6, \
        shapiro_15c.closed_form_round_trip(gm, r_e, r_p, b) * 1e6


def radii():
    """Enclosures (in m = G M / c^2) of the Schwarzschild ISCO and photon sphere, and Kerr's (a = 0.9 m) prograde
    ones, from the circular family of each metric."""
    s = solutions.schwarzschild(1.0)
    k = solutions.kerr(1.0, 0.9)
    return {"isco": circular.isco(s, 4.0, 9.0), "photon": circular.photon_orbit(s, 2.5, 4.0),
            "kerr_isco": circular.isco(k, 2.0, 6.0), "kerr_photon": circular.photon_orbit(k, 1.5, 3.0),
            "kerr_isco_bpt": solutions.isco(1.0, 0.9),
            "kerr_photon_bpt": 2 * (1 + math.cos(2 / 3 * math.acos(-0.9)))}


def gravity_probe_b(samples=720):
    """(frame dragging, geodetic) in mas/yr, each the orbit average of the precession over a polar circular orbit,
    projected across the gyroscope's spin (toward IM Pegasi, in the orbit's plane), and each one's input error."""
    m = EARTH_GM / C ** 2
    spin = weak_field.G_NEWTON * EARTH_C_MOMENT * EARTH_OMEGA / C ** 3  # G J / c^3, m^2, along +z
    src = [{"m": m, "place": (0.0, 0.0, 0.0), "spin_vector": (0.0, 0.0, spin)}]
    a = GPB_A
    v = math.sqrt(EARTH_GM / a) / C
    # the polar orbit in the x-z plane; the spin S points at declination delta in that plane
    s_hat = (math.cos(IM_PEG_DEC), 0.0, math.sin(IM_PEG_DEC))
    lt, geo = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    for k in range(samples):  # the rectangle rule is exact for a trigonometric polynomial of degree < samples
        th = 2 * math.pi * k / samples
        p = (a * math.cos(th), 0.0, a * math.sin(th))
        beta = (-v * math.sin(th), 0.0, v * math.cos(th))
        w = weak_field.frame_dragging(src, p)
        q = weak_field.geodetic(src, p, beta)
        for i in range(3):
            lt[i] += w[i] / samples
            geo[i] += q[i] / samples

    def across(w):  # |Omega x S|: the rate the spin's direction turns
        c = (w[1] * s_hat[2] - w[2] * s_hat[1], w[2] * s_hat[0] - w[0] * s_hat[2], w[0] * s_hat[1] - w[1] * s_hat[0])
        return math.sqrt(sum(x * x for x in c)) * C * JULIAN_YEAR * MAS

    f, g = across(lt), across(geo)
    f_err = f * math.sqrt((EARTH_C_SIGMA / EARTH_C_MOMENT) ** 2 + (3 * GPB_A_SIGMA / a) ** 2)
    g_err = g * 2.5 * GPB_A_SIGMA / a
    return f, f_err, g, g_err


def two_masses(n=41):
    """The weak field's h_00 of two uniform balls (1 and 0.5 solar masses, radius 1.2e9 m, 3.2e9 m apart) from the grid
    Poisson solve, against -2 (Phi_1 + Phi_2)/c^2 of the two point masses (the grid's own masses), at the grid points
    outside 1.6 radii of either ball: the largest relative difference, at n and at (n + 1)/2."""
    M = 1.989e30
    R, half = 1.2e9, 5e9
    c1, c2 = (-1.6e9, 0.0, 0.0), (1.6e9, 0.0, 0.0)
    b1, b2 = weak_field.ball(c1, R, M), weak_field.ball(c2, R, 0.5 * M)
    gm = weak_field.G_NEWTON / weak_field.C_LIGHT ** 2
    out = []
    for size in ((n + 1) // 2, n):
        u, h, _, _ = weak_field.poisson_grid(lambda x, y, z: b1(x, y, z) + b2(x, y, z), half, size)
        coords = [-half + h * i for i in range(size)]
        cells = [(i, j, l) for i in range(size) for j in range(size) for l in range(size)]
        m1 = sum(b1(coords[i], coords[j], coords[l]) for i, j, l in cells) * h ** 3
        m2 = sum(b2(coords[i], coords[j], coords[l]) for i, j, l in cells) * h ** 3
        worst = 0.0
        for i, j, l in cells:
            p = (coords[i], coords[j], coords[l])
            d1, d2 = math.dist(p, c1), math.dist(p, c2)
            if d1 < 1.6 * R or d2 < 1.6 * R or max(abs(x) for x in p) > 0.6 * half:
                continue
            ref = -gm * (m1 / d1 + m2 / d2)
            worst = max(worst, abs(u[(i * size + j) * size + l] - ref) / abs(ref))
        out.append(worst)
    return out[1], out[0]


def table():
    """Run the benchmark general-relativity checks (Mercury, deflection, Shapiro, ISCO, GP-B, Poisson) and return rows."""
    rows = []
    adv, err, inp = mercury()
    rows.append(("Mercury's perihelion advance (\"/century)", f"{adv:.4f}", f"step doubling {abs(err):.1e}; inputs "
                 f"{inp:.1e}", f"{PARK_2017_ADVANCE} (GR part; Park et al. 2017); 42.98 +- 0.04 measured",
                 "Schwarzschild timelike geodesic, RK4"))
    d, derr, d_allen, closed = deflection()
    rows.append(("light deflection at the solar limb (\")", f"{d:.5f} (b = 6.957e8 m); {d_allen:.5f} (b = 6.960e8 m)",
                 f"rtol/32 {derr:.1e}", f"1.7505 at R_sun = 6.960e8 m; closed form 4m/b + 15 pi m^2/4b^2 = "
                 f"{closed:.5f}", "Schwarzschild null geodesic, DOPRI5"))
    sh, sh15c, sh1 = shapiro()
    rows.append(("Shapiro delay, Cassini 2002 round trip (us)", f"{sh:.4f}", f"against Tier 15c's quadrature "
                 f"{abs(sh - sh15c):.1e}", f"first order {sh1:.4f}; gamma - 1 = (2.1 +- 2.3)e-5 measured (Bertotti, "
                 "Iess and Tortora 2003)", "Schwarzschild null geodesic, DOPRI5"))
    r = radii()
    rows.append(("ISCO, Schwarzschild (G M/c^2)", f"[{r['isco'].lo:.15g}, {r['isco'].hi:.15g}]", "enclosure",
                 "6 (Kaplan 1949)", "dE/dr = 0 on the circular family"))
    rows.append(("photon sphere, Schwarzschild (G M/c^2)", f"[{r['photon'].lo:.15g}, {r['photon'].hi:.15g}]",
                 "enclosure", "3 (Hilbert 1917)", "N^2 = 0 on the circular family"))
    rows.append(("ISCO, Kerr a = 0.9 prograde", f"[{r['kerr_isco'].lo:.12g}, {r['kerr_isco'].hi:.12g}]", "enclosure",
                 f"{r['kerr_isco_bpt']:.12g} (Bardeen, Press and Teukolsky 1972)", "Boyer-Lindquist metric"))
    rows.append(("photon orbit, Kerr a = 0.9 prograde", f"[{r['kerr_photon'].lo:.12g}, {r['kerr_photon'].hi:.12g}]",
                 "enclosure", f"{r['kerr_photon_bpt']:.12g} (Bardeen et al. 1972)", "Boyer-Lindquist metric"))
    f, ferr, g, gerr = gravity_probe_b()
    rows.append(("Gravity Probe B frame dragging (mas/yr)", f"{f:.2f}", f"inputs {ferr:.2f}",
                 f"{-EVERITT_FRAME_GR} predicted, {-EVERITT_FRAME} +- {EVERITT_FRAME_SIGMA} measured (Everitt 2011)",
                 "curl of h_0i of the weak field"))
    rows.append(("Gravity Probe B geodetic (mas/yr)", f"{g:.1f}", f"inputs {gerr:.1f}",
                 f"{-EVERITT_GEO_GR} predicted, {-EVERITT_GEO} +- {EVERITT_GEO_SIGMA} measured (Everitt 2011)",
                 "(gamma + 1/2) v x grad Phi"))
    fine, coarse = two_masses()
    rows.append(("two balls: grid h_00 against the sum of point potentials", f"{fine:.2e} (n = 41)",
                 f"{coarse:.2e} at n = 21", "0 (Poisson's equation is linear; Newton's shell theorem)",
                 "red-black SOR, quadrupole boundary"))
    return rows


if __name__ == "__main__":
    for row in table():
        print(" | ".join(row))
