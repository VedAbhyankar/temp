"""The radius of Kepler's motion in time, in units of the World's pull rate (A5.31).

Kepler's motion x(t) is analytic in t, and its Taylor series about a state converges out to
the nearest time, real or complex, at which the body meets the centre: rho, the radius. On an
ellipse (a = 1, G M = 1, mean motion n = 1) the distance r = 1 - e cos E vanishes where
cos E = 1/e, at E = 2 pi k +- i eta, eta = arcosh(1/e), and t(E) = E - e sin E; on a hyperbola
r = e cosh H - 1 vanishes at H = +- i psi, psi = arccos(1/e), and t(H) = e sinh H - H. This
script finds, over eccentricities and places on each orbit, the smallest product kappa rho,
where kappa is the least value World's pull_rate can read for one point mass:

    kappa = max( omega, (|v| / r) sqrt(1 + 3 cos^2 alpha) ),   omega = sqrt(G M / r^3)

alpha the angle between the velocity and the line from the centre.

    python3 tools/turn_radius.py

Derivation: docs/tier_notes/tier5.md, "The step's turn".
"""

import cmath
import math

ELLIPSES = (
    0.0001,
    0.01,
    0.1,
    0.3,
    0.5,
    0.7,
    0.8,
    0.9,
    0.95,
    0.99,
    0.999,
    0.9999,
    0.99999,
    0.9999999,
)
HYPERBOLAS = (1.00001, 1.0001, 1.01, 1.1, 1.5, 2.0, 3.0, 5.0, 10.0, 100.0, 1e4)


def radius_on_ellipse(e, anomaly):
    """rho from the place at eccentric anomaly `anomaly` on the ellipse `e`."""
    eta = math.acosh(1.0 / e)
    now = anomaly - e * math.sin(anomaly)
    base = anomaly // (2.0 * math.pi) * 2.0 * math.pi
    meets = [complex(base + 2.0 * math.pi * k, s * eta) for k in (-1, 0, 1, 2) for s in (1, -1)]
    return min(abs(m - e * cmath.sin(m) - now) for m in meets)


def radius_on_hyperbola(e, anomaly):
    """rho from the place at hyperbolic anomaly `anomaly` on the hyperbola `e`.

    Only H = +- i psi lies on the sheet the real orbit is on.
    """
    psi = math.acos(1.0 / e)
    now = e * math.sinh(anomaly) - anomaly
    return min(abs(e * cmath.sinh(m) - m - now) for m in (complex(0, psi), complex(0, -psi)))


def rate(r, speed, radial):
    """(kappa, omega) at distance r, speed `speed`, radial speed `radial`, G M = 1."""
    along = radial / speed if speed > 0.0 else 0.0
    omega = math.sqrt(1.0 / r**3)
    return max(omega, speed / r * math.sqrt(1.0 + 3.0 * along * along)), omega


def ellipse_state(e, anomaly):
    """(kappa, omega) at eccentric anomaly `anomaly`: r' = e sin E / r with n = 1."""
    r = 1.0 - e * math.cos(anomaly)
    return rate(r, math.sqrt(max(2.0 / r - 1.0, 0.0)), e * math.sin(anomaly) / r)


def hyperbola_state(e, anomaly):
    """(kappa, omega) at hyperbolic anomaly `anomaly`: r' = e sinh H / r with n = 1."""
    r = e * math.cosh(anomaly) - 1.0
    return rate(r, math.sqrt(2.0 / r + 1.0), e * math.sinh(anomaly) / r)


def smallest(radius, state, e, anomalies):
    """(the least kappa rho, the anomaly it falls at, omega rho at periapsis).

    The least over the evenly spaced `anomalies`, then refined by golden section over a
    spacing on either side of it, 80 times, to an anomaly within 1e-15 of the least: on the
    near-radial ellipses kappa rho changes by up to 0.17 between neighbouring places, and the
    places alone read the least 1.5e-4 high.
    """
    product = lambda x: radius(e, x) * state(e, x)[0]  # noqa: E731
    _, at = min((product(x), x) for x in anomalies)
    spacing = anomalies[1] - anomalies[0]
    low, high = at - spacing, at + spacing
    for _ in range(80):
        left, right = low + 0.382 * (high - low), low + 0.618 * (high - low)
        low, high = (low, right) if product(left) < product(right) else (left, high)
    at = (low + high) / 2.0
    return product(at), at, radius(e, 0.0) * state(e, 0.0)[1]


def main():
    """Print each orbit's least kappa rho and the least over all."""
    worst = (math.inf, None)
    around = [2.0 * math.pi * (j + 0.5) / 8000 for j in range(8000)]
    print("orbit        least kappa rho   at anomaly   omega rho at periapsis")
    for e in ELLIPSES:
        least, at, periapsis = smallest(radius_on_ellipse, ellipse_state, e, around)
        worst = min(worst, (least, f"ellipse e = {e:g}, E = {at:.3f}"))
        print(f"ellipse {e!s:<9} {least:11.4f} {at:12.3f} {periapsis:16.4f}")
    across = [x / 200 + 0.0025 for x in range(-1600, 1600)]
    for e in HYPERBOLAS:
        least, at, periapsis = smallest(radius_on_hyperbola, hyperbola_state, e, across)
        worst = min(worst, (least, f"hyperbola e = {e:g}, H = {at:.3f}"))
        print(f"hyperbola {e:<8g} {least:10.4f} {at:12.3f} {periapsis:16.4f}")
    print(f"least over every orbit: kappa rho = {worst[0]:.4f}, on the {worst[1]}")


if __name__ == "__main__":
    main()
