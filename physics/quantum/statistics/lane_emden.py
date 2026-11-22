"""The Lane-Emden equation of a polytrope, integrated in pure Python (Lane 1870; Emden 1907; Chandrasekhar 1939).

A polytrope of index n has pressure P = K rho^(1 + 1/n). Its structure, with radius r = alpha xi and density
rho = rho_c theta^n, obeys Lane's equation

    (1 / xi^2) d/dxi ( xi^2 dtheta/dxi ) = -theta^n,   theta(0) = 1,  theta'(0) = 0.

Near the centre theta = 1 - xi^2/6 + n xi^4/120 - ..., theta' = -xi/3 + n xi^3/30 - ..., and the series starts the
integration at xi_0 = 1e-3, where its truncation error (of order xi_0^5 in theta) is below 1e-15. The solution first
reaches zero at the surface xi_1; the mass is M = 4 pi alpha^3 rho_c omega_n, with omega_n = -xi_1^2 theta'(xi_1).

The integration is classical fourth-order Runge-Kutta (RK4). Its global error falls as h^4, so the step h = 1e-3
gives an error near 1e-12 in xi_1 and omega. The surface is found exactly within the last step by bisection on the
RK4 step's size. The returned error is (omega(h) - omega(h/2)) / 15: Richardson's estimate of the error of the
h/2 result, which is the one returned.

The table values this module must reproduce are xi_1 = 6.89685 and omega_3 = 2.01824 for n = 3 (Chandrasekhar 1939,
table 4), and xi_1 = 3.65375, omega_(3/2) = 2.71406 for n = 3/2.
"""

TIER = (14, "d")  # the tier that introduced this module

_START = 1e-3  # the centre's series is used from here: its error is of order _START^5, below 1e-15


def _slope(n, xi, theta, phi):
    """d(theta)/d(xi) = phi and d(phi)/d(xi) = -theta^n - 2 phi / xi. A negative theta is clamped in theta^n only
    inside an RK4 stage that passes the surface, so the power is real."""
    return phi, -max(theta, 0.0) ** n - 2.0 * phi / xi


def _rk4_step(n, xi, theta, phi, h):
    k1t, k1p = _slope(n, xi, theta, phi)
    k2t, k2p = _slope(n, xi + h / 2, theta + h / 2 * k1t, phi + h / 2 * k1p)
    k3t, k3p = _slope(n, xi + h / 2, theta + h / 2 * k2t, phi + h / 2 * k2p)
    k4t, k4p = _slope(n, xi + h, theta + h * k3t, phi + h * k3p)
    return (
        theta + h / 6 * (k1t + 2 * k2t + 2 * k3t + k4t),
        phi + h / 6 * (k1p + 2 * k2p + 2 * k3p + k4p),
    )


def _integrate(n, step):
    """xi_1 and omega_n for one step size, the surface found by bisection in the step that crosses zero."""
    xi = _START
    theta = 1.0 - xi * xi / 6.0 + n * xi**4 / 120.0
    phi = -xi / 3.0 + n * xi**3 / 30.0
    while True:
        next_theta, next_phi = _rk4_step(n, xi, theta, phi, step)
        if next_theta <= 0.0:
            low, high = 0.0, step  # theta(xi + low) > 0 >= theta(xi + high)
            for _ in range(200):
                mid = 0.5 * (low + high)
                if _rk4_step(n, xi, theta, phi, mid)[0] > 0.0:
                    low = mid
                else:
                    high = mid
                if high - low < 1e-17:
                    break
            s = 0.5 * (low + high)
            _, phi_surface = _rk4_step(n, xi, theta, phi, s)
            xi_surface = xi + s
            return xi_surface, -xi_surface * xi_surface * phi_surface
        xi += step
        theta, phi = next_theta, next_phi


def solve_lane_emden(n, step=1e-3):
    """(xi_1, omega_n, error) for the polytrope of index n > 0: the surface radius in the scaled variable, the
    constant -xi_1^2 theta'(xi_1), and Richardson's error of omega_n (see the module)."""
    if n <= 0:
        raise ValueError(f"a polytrope's index is positive; got {n}")
    xi1, omega = _integrate(n, step)
    _, omega_half = _integrate(n, step / 2)
    return xi1, omega_half, abs(omega - omega_half) / 15.0
