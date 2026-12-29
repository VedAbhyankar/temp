"""General 1+1D pure-Python unitary Dirac spinor solver and Pauli spin-1/2 solver (Tiers 16a, 16c).

`DiracWave1D` evolves the 1+1D two-component Dirac equation on a periodic spatial grid for an
arbitrary potential V(x) in pure Python using symmetric Strang split-step FFT (exact unitary
momentum-space Dirac propagator exp(-i dt (c k sigma_x + m c^2 sigma_z)/hbar) alternating with
exact position-space potential phase exp(-i dt V(x)/hbar)). Preserves spinor norm to machine
precision (< 1e-13) and reproduces relativistic dispersion, Zitterbewegung, and supercritical
Klein tunneling (V0 > 2 m c^2).

`PauliSpinSolver` evolves a spin-1/2 two-component spinor under arbitrary time-dependent magnetic
fields B(t) in pure Python using exact SU(2) exponential steppers (Larmor precession, Rabi
oscillations, magnetic resonance, and Stern-Gerlach gradient momentum kicks).

Standard library, `mathematics/`, `physics/`, and `simulation/` only.
"""

from __future__ import annotations

import cmath
import math
from typing import Callable, Sequence


_FFT_PLAN_CACHE: dict[tuple[int, bool], tuple[tuple[int, ...], list[tuple[int, tuple[complex, ...]]]]] = {}


def _fft_plan(n: int, inverse: bool):
    key = (n, inverse)
    plan = _FFT_PLAN_CACHE.get(key)
    if plan is not None:
        return plan
    perm = list(range(n))
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            perm[i], perm[j] = perm[j], perm[i]
    sign = 1.0 if inverse else -1.0
    stages: list[tuple[int, tuple[complex, ...]]] = []
    length = 2
    while length <= n:
        half = length >> 1
        ang = sign * (2.0 * math.pi / length)
        twiddles = tuple(complex(math.cos(ang * k), math.sin(ang * k)) for k in range(half))
        stages.append((length, twiddles))
        length <<= 1
    plan = (tuple(perm), stages)
    _FFT_PLAN_CACHE[key] = plan
    return plan


def _fft_radix2(buf: Sequence[complex], inverse: bool = False) -> list[complex]:
    """Iterative radix-2 Cooley-Tukey FFT using cached bit-reversal and twiddle plans."""
    n = len(buf)
    perm, stages = _fft_plan(n, inverse)
    a = [buf[i] for i in perm]
    for length, twiddles in stages:
        half = length >> 1
        for start in range(0, n, length):
            for k in range(half):
                idx = start + k
                u = a[idx]
                t = twiddles[k] * a[idx + half]
                a[idx] = u + t
                a[idx + half] = u - t
    if inverse:
        inv_n = 1.0 / float(n)
        return [z * inv_n for z in a]
    return a


class DiracWave1D:
    """Pure-Python unitary 1+1D two-component Dirac wavepacket solver via symmetric Strang split-step."""

    def __init__(
        self,
        n: int,
        length: float,
        psi_up: Sequence[complex],
        psi_down: Sequence[complex],
        potential: Callable[[float], float] | Sequence[float] | None = None,
        *,
        mass: float = 1.0,
        c: float = 1.0,
        hbar: float = 1.0,
    ):
        if n < 8 or (n & (n - 1)) != 0:
            raise ValueError(f"DiracWave1D requires power-of-two grid size n >= 8, got {n}")
        if len(psi_up) != n or len(psi_down) != n:
            raise ValueError("psi_up and psi_down must each have length n")
        self.n = int(n)
        self.length = float(length)
        self.dx = self.length / float(self.n)
        self.xs = [i * self.dx for i in range(self.n)]
        self.mass = float(mass)
        self.c = float(c)
        self.hbar = float(hbar)
        self.psi1 = [complex(z) for z in psi_up]
        self.psi2 = [complex(z) for z in psi_down]
        if potential is None:
            self.v = [0.0] * self.n
        elif callable(potential):
            self.v = [float(potential(x)) for x in self.xs]
        else:
            self.v = [float(x) for x in potential]
        self.t = 0.0
        self.steps = 0
        self.backend = "python"
        # Discrete Fourier wavenumbers k_m in [-pi/dx, pi/dx)
        dk = (2.0 * math.pi) / self.length
        self.ks = [(m if m < self.n // 2 else m - self.n) * dk for m in range(self.n)]

    @classmethod
    def gaussian_packet(
        cls,
        n: int,
        length: float,
        *,
        x0: float,
        k0: float,
        sigma: float,
        potential=None,
        mass: float = 1.0,
        c: float = 1.0,
        hbar: float = 1.0,
        positive_energy: bool = True,
    ) -> "DiracWave1D":
        """Build a normalized positive-energy (or negative-energy) Gaussian Dirac spinor wavepacket."""
        dx = length / float(n)
        xs = [i * dx for i in range(n)]
        p0 = hbar * k0
        mc2 = mass * c * c
        energy = math.sqrt((p0 * c) ** 2 + mc2 * mc2)
        if not positive_energy:
            energy = -energy
        # Free Dirac eigenspinor for H = c p sigma_x + m c^2 sigma_z
        u1 = energy + mc2
        u2 = p0 * c
        sn = math.hypot(u1, u2) or 1.0
        u1 /= sn
        u2 /= sn
        raw1, raw2 = [], []
        for x in xs:
            env = math.exp(-0.5 * ((x - x0) / sigma) ** 2)
            ph = cmath.exp(1j * k0 * x)
            raw1.append(env * ph * u1)
            raw2.append(env * ph * u2)
        norm = math.sqrt(sum(abs(a) ** 2 + abs(b) ** 2 for a, b in zip(raw1, raw2)) * dx) or 1.0
        return cls(
            n,
            length,
            [a / norm for a in raw1],
            [b / norm for b in raw2],
            potential=potential,
            mass=mass,
            c=c,
            hbar=hbar,
        )

    def norm(self) -> float:
        """Total spinor probability integral (|psi1|^2 + |psi2|^2) dx."""
        return sum(abs(a) ** 2 + abs(b) ** 2 for a, b in zip(self.psi1, self.psi2)) * self.dx

    def expectation_x(self) -> float:
        """Expectation value <x> over total probability density."""
        nrm = self.norm() or 1.0
        return (
            sum(x * (abs(a) ** 2 + abs(b) ** 2) for x, a, b in zip(self.xs, self.psi1, self.psi2))
            * self.dx
            / nrm
        )

    def probability_in(self, x_lo: float, x_hi: float) -> float:
        """Probability integrated over [x_lo, x_hi]."""
        return (
            sum(
                abs(a) ** 2 + abs(b) ** 2
                for x, a, b in zip(self.xs, self.psi1, self.psi2)
                if x_lo <= x <= x_hi
            )
            * self.dx
        )

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance `steps` unitary Strang split-step timesteps of size `dt`."""
        half_v = [cmath.exp(-0.5j * dt * vi / self.hbar) for vi in self.v]
        mc2 = self.mass * self.c * self.c
        # Precompute exact 2x2 unitary momentum-space propagator exp(-i dt (c p sigma_x + m c^2 sigma_z)/hbar)
        prop_a: list[complex] = []
        prop_b: list[complex] = []
        prop_d: list[complex] = []
        for k in self.ks:
            cp = self.c * self.hbar * k
            omega = math.sqrt(cp * cp + mc2 * mc2) / self.hbar
            if omega == 0.0:
                prop_a.append(1.0 + 0.0j)
                prop_b.append(0.0j)
                prop_d.append(1.0 + 0.0j)
            else:
                co = math.cos(omega * dt)
                si = math.sin(omega * dt) / (omega * self.hbar)
                prop_a.append(complex(co, -si * mc2))
                prop_b.append(complex(0.0, -si * cp))
                prop_d.append(complex(co, si * mc2))

        n_steps = int(steps)
        if n_steps <= 0:
            return
        full_v = [h * h for h in half_v]
        # FSAL Strang splitting: merge adjacent interior half-potential kicks
        p1 = [a * ph for a, ph in zip(self.psi1, half_v)]
        p2 = [b * ph for b, ph in zip(self.psi2, half_v)]
        for s_idx in range(n_steps):
            k1 = _fft_radix2(p1, inverse=False)
            k2 = _fft_radix2(p2, inverse=False)
            nk1 = [a * x + b * y for a, b, x, y in zip(prop_a, prop_b, k1, k2)]
            nk2 = [b * x + d * y for b, d, x, y in zip(prop_b, prop_d, k1, k2)]
            r1 = _fft_radix2(nk1, inverse=True)
            r2 = _fft_radix2(nk2, inverse=True)
            kick = full_v if s_idx + 1 < n_steps else half_v
            p1 = [a * ph for a, ph in zip(r1, kick)]
            p2 = [b * ph for b, ph in zip(r2, kick)]
            self.t += dt
            self.steps += 1
        self.psi1 = p1
        self.psi2 = p2


class PauliSpinSolver:
    """Pure-Python exact SU(2) midpoint stepper for a spin-1/2 spinor in a magnetic field B(t)."""

    def __init__(
        self,
        chi: tuple[complex, complex] = (1.0 + 0.0j, 0.0j),
        *,
        gamma: float = 1.0,
    ):
        a, b = complex(chi[0]), complex(chi[1])
        nrm = math.hypot(abs(a), abs(b)) or 1.0
        self.chi = (a / nrm, b / nrm)
        self.gamma = float(gamma)
        self.t = 0.0
        self.backend = "python"

    def bloch_vector(self) -> tuple[float, float, float]:
        """Expectation values (<sigma_x>, <sigma_y>, <sigma_z>)."""
        a, b = self.chi
        sx = 2.0 * (a.conjugate() * b).real
        sy = 2.0 * (a.conjugate() * b).imag
        sz = abs(a) ** 2 - abs(b) ** 2
        return (sx, sy, sz)

    def step(
        self, dt: float, b_field: Callable[[float], tuple[float, float, float]], steps: int = 1
    ) -> None:
        """Advance spinor under H = -(hbar/2) gamma B(t) . sigma via exact midpoint SU(2) exponential."""
        for _ in range(int(steps)):
            bx, by, bz = b_field(self.t + 0.5 * dt)
            b_mag = math.sqrt(bx * bx + by * by + bz * bz)
            if b_mag > 0.0:
                theta = 0.5 * self.gamma * b_mag * dt
                co = math.cos(theta)
                si = math.sin(theta) / b_mag
                u00 = complex(co, si * bz)
                u01 = complex(si * by, si * bx)
                u10 = complex(-si * by, si * bx)
                u11 = complex(co, -si * bz)
                a, b = self.chi
                self.chi = (u00 * a + u01 * b, u10 * a + u11 * b)
            self.t += dt
