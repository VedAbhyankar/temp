"""The proven error of a run of a linear oscillator (A9.6, A9.7).

A body on a line obeys u'' = -omega_0^2 u - 2 gamma u' + f(t), u its displacement from the
balance. Write its state y = (u, w) and its norm ||y|| = sqrt(omega_0^2 u^2 + w^2), the
square root of twice its energy per kilogram. The exact flow over a step h, phi, keeps a
state's norm or shrinks it while gamma >= 0 (the energy only falls), and lengthens it by at
most e^(2 |gamma| h) below zero. One step of an integrator is Phi. With y_p the motion the
forcing gives on its own (the balance, or the drive's steady swing), the run's global error
e obeys

    e_(n+1) = phi e_n + (Phi - phi)(y_n - y_p(t_n)) + (S(y_p(t_n)) - y_p(t_(n+1))) + r_n

S the integrator's step with the forcing, r_n the step's rounding. So ||e_n|| is at most the
sum of the norms of the local terms, each grown by ||phi|| per step after it. Phi and phi
are worked as matrices with ranges, phi by the closed form itself; the local terms on the
run's own state. The error in u is then at most ||e|| / omega_0, in w at most ||e||.

Verlet and symplectic Euler are stable for omega dt < 2; a larger step is refused (A9.7).

Derivation: docs/notes/tier_notes/tier9.md, "What the integrator leaves out, proven".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, sqrt
from physics.oscillation import closed_form
from mathematics.special import functions

SCHEMES = ("explicit euler", "symplectic euler", "velocity verlet")  # the steps `scheme` writes (A9.6)
STABLE = 2.0  # Verlet and symplectic Euler are stable while omega dt < 2 (A9.7)
_UNIT_X, _UNIT_V = Quantity(1.0, METRE), Quantity(1.0, METRE_PER_SECOND)


def scheme(method, accelerate, u, w, t, h):
    """One step of an integrator on a body moving along a line, accelerate(u, w, t) its
    acceleration: the same arithmetic as the SpringWorld's step (A9.6)."""
    a = accelerate(u, w, t)
    if method == "explicit euler":
        return u + w * h, w + a * h
    if method == "symplectic euler":
        w1 = w + a * h
        return u + w1 * h, w1
    half = h * 0.5
    middle = w + a * half
    u1 = u + middle * h
    a1 = accelerate(u1, middle, t + h)
    guess = middle + a1 * half
    a1 = accelerate(u1, guess, t + h)
    return u1, middle + a1 * half


def checked_step(method, omega, h):
    """A9.7: omega h below 2 for Verlet and symplectic Euler, or the step is refused.
    Forward Euler runs at any step, its bound growing with its state."""
    reach = (omega * h).upper
    if method != "explicit euler" and reach >= STABLE:  # A9.7: beyond it the run grows
        raise ValueError(
            f"omega dt = {reach:.6g} is at or past 2, where {method} is unstable; the largest "
            f"stable step is {STABLE / omega.lower:.6g} s (A9.7)"
        )


class LineBound:
    """The proven global error of a run of one linear oscillator (A9.6).

    omega0 and gamma, the oscillator's; drive: (f, Omega, phi) or None, f the drive's
    amplitude over the mass, phi its phase at t = 0 of the scene's clock."""

    def __init__(self, method, omega0, gamma, drive):
        self.method, self.omega0, self.gamma, self.drive = method, omega0, gamma, drive
        self.error = Quantity(0.0, METRE_PER_SECOND)  # ||e|| so far, a bound
        self._matrices = None

    def particular(self, t):
        """(u_p, w_p): the steady motion the drive gives, P cos + Q sin of (Omega t + phi);
        undamped at resonance, (f / (2 omega_0)) t sin(omega_0 t + phi); none without one."""
        if self.drive is None:
            return Quantity(0.0, METRE), Quantity(0.0, METRE_PER_SECOND)
        f, rate, phase = self.drive
        c, s = closed_form._cos_sin(rate * t + phase)
        if closed_form.at_resonance(self.omega0, self.gamma, rate):
            grow = f / (self.omega0 * 2.0)
            return grow * t * s, grow * (s + self.omega0 * t * c)
        p, q = closed_form.driven_response(f, rate, self.omega0, self.gamma)
        return p * c + q * s, (q * c - p * s) * rate

    def accelerate(self, forced):
        """The oscillator's acceleration as a function of (u, w, t), with or without the drive."""
        omega2, twice = self.omega0 * self.omega0, self.gamma * 2.0

        def acceleration(u, w, t):
            a = -(u * omega2) - w * twice
            if forced and self.drive is not None:
                f, rate, phase = self.drive
                a = a + f * closed_form._cos_sin(rate * t + phase)[0]
            return a

        return acceleration

    def matrices(self, h):
        """Phi - phi, by columns: the integrator's step less the exact flow, on a unit
        displacement and on a unit velocity (A9.6)."""
        if self._matrices is None or self._matrices[0] != h.value:
            zero_x, zero_v = Quantity(0.0, METRE), Quantity(0.0, METRE_PER_SECOND)
            free, start = self.accelerate(False), Quantity(0.0, SECOND)
            columns = []
            for u, w in ((_UNIT_X, zero_v), (zero_x, _UNIT_V)):
                stepped = scheme(self.method, free, u, w, start, h)
                exact = closed_form.damped(u, w, self.omega0, self.gamma, h)
                columns.append((stepped[0] - exact[0], stepped[1] - exact[1]))
            self._matrices = (h.value, columns)
        return self._matrices[1]

    def growth(self, h):
        """||phi|| over one step: 1 while gamma >= 0, e^(2 |gamma| h) below zero."""
        if self.gamma.lower >= 0.0:
            return 1.0
        return functions.exp(abs(self.gamma) * h * 2.0).upper

    def step(self, u, w, t, h, extra_u, extra_w):
        """Carry the bound over one step from the run's own state (u, w) at t (A9.6).
        extra_u, extra_w: the step's rounding and anything else it adds, nonnegative
        quantities. Returns the bounds on the error in u and in w after the step."""
        (xu, xw), (vu, vw) = self.matrices(h)
        pu, pw = self.particular(t)
        a, b = (u - pu) / _UNIT_X, (w - pw) / _UNIT_V
        local_u, local_w = xu * a + vu * b, xw * a + vw * b
        su, sw = scheme(self.method, self.accelerate(True), pu, pw, t, h)
        nu, nw = self.particular(t + h)
        local_u, local_w = local_u + (su - nu), local_w + (sw - nw)
        size = self.norm(abs(local_u) + extra_u, abs(local_w) + extra_w)
        self.error = Quantity((self.error * self.growth(h) + size).upper, METRE_PER_SECOND)
        return self.bounds()

    def norm(self, du, dw):
        """sqrt(omega_0^2 du^2 + dw^2), an upper bound, of the sizes du and dw."""
        du = Quantity(abs(du).upper, METRE)
        dw = Quantity(abs(dw).upper, METRE_PER_SECOND)
        scaled = self.omega0 * du
        return Quantity(sqrt(scaled * scaled + dw * dw).upper, METRE_PER_SECOND)

    def bounds(self):
        """(|e_u|, |e_w|) at most: ||e|| / omega_0 and ||e|| (A9.6)."""
        return Quantity((self.error / self.omega0).upper, METRE), self.error
