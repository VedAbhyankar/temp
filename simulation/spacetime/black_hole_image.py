"""A black hole seen from raw null geodesics: the shadow, the photon ring and the lensed disk, from the metric alone.

The world (`World`) names a Kerr-Newman metric (Schwarzschild for a = q = 0) in Kerr-Schild coordinates, a thin disk
of Novikov and Thorne between the ISCO and an outer radius, a sky of black-body stars and a camera that falls freely
on a timelike geodesic. Each pixel's colour is computed from these alone:

1. The camera. Its geodesic is integrated by the emitted rates of Hamilton's equations (rule 5 of spacetime.py) in
   proper time. At each frame its 4-velocity u and the metric there give an orthonormal tetrad (Gram-Schmidt in g):
   e1 along the static observer's look toward the hole as the moving camera sees it (so the frame follows the hole
   through the aberration of the camera's speed, 0.13 c at 60 M), e2 toward the spin axis, e3 to the right.
2. The rays. A pixel looks along n = (e1 + alpha e3 + beta e2)/|...|; the light that reaches it has k = u - n (null,
   k . u = -1). The ray is traced backward, p = -k, by the same emitted rates with Dormand-Prince 5(4) and a relative
   tolerance `rtol` a step; it ends at the horizon (r < r_+ + 0.01 M), on the disk (z changes sign with r_isco <= r
   <= r_out, placed by bisection of an RK4 sub-step), or far away (r > r_esc).
3. The disk. The gas moves on prograde circular geodesics, u_em = u^t (1, -Omega y, Omega x, 0) with Omega(r) from
   the metric (circular.orbit_functions). Its face is a black body at T(r) from the Novikov-Thorne flux
   (disk.temperature_table), times (1 + delta)^(1/4) where delta is the world's flux pattern: modes born at given
   times, sheared by the disk's own Omega(r), each living a few orbits. The observed specific intensity is
   I_nu = g^3 I_nu,em(nu/g) = B_nu(g T) exactly (Liouville: I_nu/nu^3 is constant along a ray), with
   g = (k . u_cam)/(k . u_em) = 1 / (p . u_em): the gravitational redshift and the Doppler shift in one number.
4. The sky. Stars are black bodies at their own temperatures, each a small disc of given angular radius (a Gaussian
   of width sigma) on the celestial sphere; their light reaches the camera shifted by g = 1 / p_0 (a static source at
   infinity), and lensing keeps their surface brightness (Liouville again), so a magnified star covers more of the
   sky at the same surface brightness.
5. Colour. B_lambda(T) integrated against the CIE 1931 2-degree colour matching functions (the multi-lobe fit of Wyman,
   Sloan and Shirley 2013, JCGT 2(2)), to XYZ, then linear sRGB (IEC 61966-2-1 matrix). One exposure holds for the
   whole film; the tone curve is Reinhard's (2002) on luminance, which keeps the hue.

Units: G = c = M = 1 (lengths in G M / c^2); the image is the same for every mass at the same a / M, and the
temperature scale (the accretion rate) is fixed by the hottest ring's t_peak.

Idealizations, each with its limit: the disk is thin and opaque (its thickness h/r ~ 0.01 at these rates); the gas
inside the ISCO is transparent (it falls in within one orbit); the face emits isotropically (no limb darkening,
which would dim the edge-on disk by up to 40 per cent, Chandrasekhar 1950); the sky is at r_esc = 5000 M, so a ray's
remaining bend, 2 M / r_esc = 4e-4 rad, is left out.

Derivation: docs/notes/tier_notes/tier15b.md, "A black hole from raw geodesics".
"""

from __future__ import annotations

import math
import os
import struct
from dataclasses import dataclass, field

from physics.relativity.general import circular, disk, solutions
from mathematics.analysis import symbolic as S
from simulation.language.codegen.emit import hamilton_program, metric_program
from simulation.spacetime.geodesics import _compile_program

H_PLANCK, C_LIGHT, K_BOLTZMANN = 6.62607015e-34, 299792458.0, 1.380649e-23  # exact (SI 2019)


@dataclass
class World:
    """The showcase world: every number the image depends on."""

    spin: float = 0.0  # a / M
    charge: float = 0.0  # q / M
    disk_outer: float = 20.0  # M
    t_peak: float = 5500.0  # K, the hottest ring in its own frame
    camera_radius: float = 60.0  # M
    camera_inclination: float = 25.0  # degrees, the camera orbit's plane to the disk's plane
    camera_phase: float = -60.0  # degrees, the camera's start on its orbit
    fov: float = 38.0  # degrees, horizontal
    width: int = 640
    height: int = 360
    supersample: int = 2  # rays per pixel along each axis
    rtol: float = 1e-8
    frames: int = 300
    dtau: float = 3.2  # M of the camera's proper time between frames
    stars: int = 4000
    star_sigma: float = 0.0025  # rad, the angular radius of a star's disc
    seed: int = 20261225
    pattern_modes: int = 48
    pattern_amplitude: float = 0.35
    r_escape: float = 5000.0
    max_steps: int = 40000
    extra: dict = field(default_factory=dict)

    def metric(self):
        return solutions.kerr_schild(1.0, self.spin, self.charge)

    def horizon(self):
        return solutions.horizon(1.0, self.spin, self.charge)

    def isco(self):
        if self.charge:
            raise ValueError("the ISCO of Kerr-Newman comes from circular.isco; Bardeen's formula holds for q = 0")
        return solutions.isco(1.0, self.spin)


# ---- the world's tables --------------------------------------------------------------------------------------------


def _cmf(lam):
    """CIE 1931 2-degree x, y, z at wavelength lam in nm (Wyman, Sloan and Shirley 2013, eq. 2, multi-lobe)."""

    def g(mu, s1, s2):
        s = s1 if lam < mu else s2
        return math.exp(-0.5 * ((lam - mu) / s) ** 2)

    x = 1.056 * g(599.8, 37.9, 31.0) + 0.362 * g(442.0, 16.0, 26.7) - 0.065 * g(501.1, 20.4, 26.2)
    y = 0.821 * g(568.8, 46.9, 40.5) + 0.286 * g(530.9, 16.3, 31.1)
    z = 1.217 * g(437.0, 11.8, 36.0) + 0.681 * g(459.0, 26.0, 13.8)
    return x, y, z


def blackbody_rgb(t):
    """Linear sRGB of B_lambda(T) integrated over 360-830 nm in 1 nm steps against the CIE functions (W m^-2 sr^-1
    weighted; the scale is the exposure's)."""
    if t <= 0.0:
        return (0.0, 0.0, 0.0)
    X = Y = Z = 0.0
    for nm in range(360, 831):
        lam = nm * 1e-9
        arg = H_PLANCK * C_LIGHT / (lam * K_BOLTZMANN * t)
        if arg > 700:
            continue
        b = 2 * H_PLANCK * C_LIGHT ** 2 / lam ** 5 / math.expm1(arg) * 1e-9
        x, y, z = _cmf(nm)
        X, Y, Z = X + b * x, Y + b * y, Z + b * z
    r = 3.2406 * X - 1.5372 * Y - 0.4986 * Z
    gg = -0.9689 * X + 1.8758 * Y + 0.0415 * Z
    bb = 0.0557 * X - 0.2040 * Y + 1.0570 * Z
    return (max(r, 0.0), max(gg, 0.0), max(bb, 0.0))


class Rng:
    """The world's own generator: a 64-bit linear congruential sequence (Knuth, MMIX constants), so the sky and the
    flux pattern are fixed by the seed."""

    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFFFFFFFFFF

    def uniform(self):
        self.s = (6364136223846793005 * self.s + 1442695040888963407) & 0xFFFFFFFFFFFFFFFF
        return (self.s >> 11) / float(1 << 53)


def star_catalog(world):
    """[(x, y, z, dilution, T)]: directions uniform on the sphere, temperatures log-uniform 2800-30000 K, and a
    dilution (the star's own solid angle over its disc's 2 pi sigma^2) with a power-law spread of brightness."""
    rng = Rng(world.seed)
    out = []
    for _ in range(world.stars):
        z = 2 * rng.uniform() - 1
        ph = 2 * math.pi * rng.uniform()
        s = math.sqrt(max(0.0, 1 - z * z))
        t = 2800.0 * (30000.0 / 2800.0) ** rng.uniform()
        dil = 0.05 * rng.uniform() ** 6  # few bright, many faint
        out.append((s * math.cos(ph), s * math.sin(ph), z, dil, t))
    return out


def pattern_modes(world, span):
    """[(m, kappa, psi, amplitude, t_birth, lifetime, ln r_centre, ln r_width)] of the disk's flux pattern: births
    spread over the film's coordinate-time span and one lifetime before it."""
    rng = Rng(world.seed + 1)
    out = []
    for _ in range(world.pattern_modes):
        m = 1 + int(6 * rng.uniform())
        kappa = -8 + 16 * rng.uniform()
        psi = 2 * math.pi * rng.uniform()
        amp = world.pattern_amplitude * (0.4 + 0.6 * rng.uniform())
        life = 120.0 + 160.0 * rng.uniform()
        birth = -life + (span + 2 * life) * rng.uniform()
        rc = math.log(world.isco() * 1.1) + (math.log(world.disk_outer) - math.log(world.isco() * 1.1)) * rng.uniform()
        out.append((m, kappa, psi, amp, birth, life, rc, 0.25 + 0.35 * rng.uniform()))
    return out


def _bl_metric(world):
    return solutions.kerr(1.0, world.spin, world.charge)


def disk_tables(world, points=2000):
    """(r grid, T(r), Omega(r)) of the disk, and the trapezoid's estimate of T's relative error."""
    r_in = world.isco()
    table, err = disk.temperature_table(_bl_metric(world), r_in, world.disk_outer, world.t_peak, points)
    om, _, _ = circular.orbit_functions(_bl_metric(world))
    omegas = [S.evaluate(om, {"r": r}) for r, _ in table]
    return [r for r, _ in table], [t for _, t in table], omegas, err


# ---- pure-Python Kerr-Newman null-geodesic renderer ------------------------------------------------------------------


_DA = (
    (),
    (1.0 / 5.0,),
    (3.0 / 40.0, 9.0 / 40.0),
    (44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0),
    (19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0),
    (9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0, -5103.0 / 18656.0),
    (35.0 / 384.0, 0.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0, 11.0 / 84.0),
)
_DE = (71.0 / 57600.0, 0.0, -71.0 / 16695.0, 71.0 / 1920.0, -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0)


class PurePythonBlackHoleRenderer:
    """Pure-Python relativistic ray tracer for `World`, using compiled Hamilton geodesic equations."""

    def __init__(self, world):
        self.world = world
        metric = world.metric()
        self.rates = _compile_program("bh_rates", hamilton_program(metric))
        self.gmet = _compile_program("bh_gmet", metric_program(metric))
        self.rs, self.ts, self.oms, _ = disk_tables(world)
        self.r_in, self.r_out = self.rs[0], self.rs[-1]
        self.r_hor = world.horizon()
        self.a_spin = world.spin
        self.modes = pattern_modes(world, world.frames * world.dtau * 1.2)
        self.stars = star_catalog(world)
        lt0, lt1, nb = math.log(300.0), math.log(2.0e5), 600
        self.lt0, self.lt1, self.nb = lt0, lt1, nb
        self.bb = [blackbody_rgb(math.exp(lt0 + (lt1 - lt0) * k / (nb - 1))) for k in range(nb)]

    def _kr(self, y):
        a2 = self.a_spin * self.a_spin
        w = y[1] * y[1] + y[2] * y[2] + y[3] * y[3] - a2
        return math.sqrt(0.5 * (w + math.sqrt(w * w + 4.0 * a2 * y[3] * y[3])))

    def _lerp(self, tab, r):
        s = (r - self.r_in) / (self.r_out - self.r_in) * (len(tab) - 1)
        k = max(0, min(len(tab) - 2, int(s)))
        f = s - k
        return tab[k] * (1.0 - f) + tab[k + 1] * f

    def _bbrgb(self, temp, weight, col):
        if temp <= 300.0:
            return
        s = (math.log(temp) - self.lt0) / (self.lt1 - self.lt0) * (self.nb - 1)
        k = max(0, min(self.nb - 2, int(s)))
        f = min(1.0, max(0.0, s - k))
        c0, c1 = self.bb[k], self.bb[k + 1]
        col[0] += weight * (c0[0] * (1.0 - f) + c1[0] * f)
        col[1] += weight * (c0[1] * (1.0 - f) + c1[1] * f)
        col[2] += weight * (c0[2] * (1.0 - f) + c1[2] * f)

    def _pattern(self, r, ph, t):
        d = 0.0
        lr = math.log(r)
        om = self._lerp(self.oms, r)
        for m in self.modes:
            age = (t - m[4]) / m[5]
            rr = (lr - m[6]) / m[7]
            if abs(age) > 3.0 or abs(rr) > 3.0:
                continue
            d += m[3] * math.exp(-age * age - 0.5 * rr * rr) * math.cos(m[0] * (ph - om * (t - m[4])) + m[1] * lr + m[2])
        return -0.9 if d < -0.9 else d

    def _rk4(self, y, h):
        k1 = self.rates(y)
        k2 = self.rates([y[j] + 0.5 * h * k1[j] for j in range(8)])
        k3 = self.rates([y[j] + 0.5 * h * k2[j] for j in range(8)])
        k4 = self.rates([y[j] + h * k3[j] for j in range(8)])
        return [y[j] + (h / 6.0) * (k1[j] + 2.0 * k2[j] + 2.0 * k3[j] + k4[j]) for j in range(8)]

    @staticmethod
    def _dotg(g, a, b):
        return sum(g[4 * i + j] * a[i] * b[j] for i in range(4) for j in range(4))

    def trace_ray(self, y0):
        """Trace one null ray backward from camera `(x, p)`; returns `(code, [r, g, b])`."""
        y = list(y0)
        col = [0.0, 0.0, 0.0]
        h = 0.5
        r = self._kr(y)
        k = [self.rates(y)] + [None] * 6
        rtol = self.world.rtol
        for _ in range(self.world.max_steps):
            hmax = 0.2 * r
            if h > hmax:
                h = hmax
            for st in range(1, 7):
                t = [y[j] + h * sum(_DA[st][i] * k[i][j] for i in range(st)) for j in range(8)]
                k[st] = self.rates(t)
            yn = t
            err = 0.0
            for j in range(8):
                e = h * sum(_DE[i] * k[i][j] for i in range(7))
                sc = rtol * (r + 1.0 if j < 4 else abs(y[j]) + 1.0)
                ratio = abs(e) / sc
                if ratio > err:
                    err = ratio
            if not math.isfinite(err):
                return 3, col
            if err > 1.0:
                h *= max(0.2, 0.9 * (err ** -0.2))
                continue
            rn = self._kr(yn)
            if y[3] * yn[3] <= 0.0 and y[3] != yn[3]:
                lo, hi, z0 = 0.0, 1.0, y[3]
                for _ in range(40):
                    mid = 0.5 * (lo + hi)
                    tmp = self._rk4(y, h * mid)
                    if (tmp[3] > 0.0) == (z0 > 0.0):
                        lo = mid
                    else:
                        hi = mid
                tmp = self._rk4(y, h * 0.5 * (lo + hi))
                rh = self._kr(tmp)
                if self.r_in <= rh <= self.r_out:
                    g = self.gmet(tmp)
                    om = self._lerp(self.oms, rh)
                    u = [1.0, -om * tmp[2], om * tmp[1], 0.0]
                    nn = self._dotg(g, u, u)
                    if nn >= 0.0:
                        return 2, col
                    inv_n = 1.0 / math.sqrt(-nn)
                    u = [c * inv_n for c in u]
                    pu = sum(tmp[4 + i] * u[i] for i in range(4))
                    gred = 1.0 / pu
                    temp = self._lerp(self.ts, rh) * ((1.0 + self._pattern(rh, math.atan2(tmp[2], tmp[1]), tmp[0])) ** 0.25)
                    if gred > 0.0:
                        self._bbrgb(gred * temp, 1.0, col)
                    return 1, col
            y = yn
            k[0] = k[6]
            r = rn
            if r < self.r_hor + 0.01:
                return 2, col
            if r > self.world.r_escape:
                return 0, col
            h *= min(5.0, max(0.2, 0.9 * (err ** -0.2) if err > 0.0 else 5.0))
        return 3, col

    def render_frame(self, cam, width, height, fov_deg=55.0, ss=1, out_path=None):
        """Render a single linear RGB float frame at camera state `cam = [x0..x3, p0..p3]`."""
        g = self.gmet(cam)
        dx = self.rates(cam)
        u = dx[:4]

        def project(v, e, sign):
            s = self._dotg(g, v, e) * sign
            return [v[i] - s * e[i] for i in range(4)]

        def normal(v):
            n = math.sqrt(abs(self._dotg(g, v, v)))
            return [c / n for c in v]

        us = normal([1.0, 0.0, 0.0, 0.0])
        es = normal(project([0.0, -cam[1], -cam[2], -cam[3]], us, -1.0))
        e1 = normal(project([es[i] - us[i] for i in range(4)], u, -1.0))
        e2 = normal(project(project([0.0, 0.0, 0.0, 1.0], u, -1.0), e1, 1.0))
        fw = [-cam[1], -cam[2], -cam[3]]
        rt = [fw[1], -fw[0], 0.0]
        e3 = normal(project(project(project([0.0, rt[0], rt[1], rt[2]], u, -1.0), e1, 1.0), e2, 1.0))

        tx = math.tan(0.5 * math.radians(fov_deg))
        ty = tx * height / width
        pixels = []
        for j in range(height):
            for i in range(width):
                acc = [0.0, 0.0, 0.0]
                for sj in range(ss):
                    for si in range(ss):
                        al = (2.0 * (i + (si + 0.5) / ss) / width - 1.0) * tx
                        be = (1.0 - 2.0 * (j + (sj + 0.5) / ss) / height) * ty
                        nn = math.sqrt(1.0 + al * al + be * be)
                        q = [(e1[a] + al * e3[a] + be * e2[a]) / nn - u[a] for a in range(4)]
                        p = [sum(g[4 * a + b] * q[b] for b in range(4)) for a in range(4)]
                        _, c = self.trace_ray(cam[:4] + p)
                        acc[0] += c[0]
                        acc[1] += c[1]
                        acc[2] += c[2]
                scale = 1.0 / (ss * ss)
                pixels.extend((acc[0] * scale, acc[1] * scale, acc[2] * scale))
        if out_path is not None:
            os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
            with open(out_path, "wb") as fh:
                fh.write(struct.pack(f"<{len(pixels)}f", *pixels))
        return pixels


def build(world, workdir=None):
    """Return a pure-Python renderer instance for `world`."""
    _ = workdir
    return PurePythonBlackHoleRenderer(world)


def camera_start(world):
    """The camera's (x, p) at tau = 0: on its orbit's plane (inclined by camera_inclination to the disk), at the
    world's radius, with the circular speed of Schwarzschild at that radius (u_phi = L / r, L^2 = r^2 / (r - 3) in
    M = 1), u^0 from g(u, u) = -1; p = g u. For a != 0 the orbit is a geodesic near a circle."""
    r, inc, ph = world.camera_radius, math.radians(world.camera_inclination), math.radians(world.camera_phase)
    pos = [r * math.cos(ph), r * math.sin(ph) * math.cos(inc), r * math.sin(ph) * math.sin(inc)]
    direction = [-math.sin(ph), math.cos(ph) * math.cos(inc), math.cos(ph) * math.sin(inc)]
    speed = math.sqrt(r * r / (r - 3.0)) / r
    metric = world.metric()
    g = metric.components_at([0.0] + pos)
    gm = [[x.mid for x in row] for row in g]
    ui = [0.0] + [speed * d for d in direction]
    a = gm[0][0]
    b = 2 * sum(gm[0][i] * ui[i] for i in range(1, 4))
    c = sum(gm[i][j] * ui[i] * ui[j] for i in range(1, 4) for j in range(1, 4)) + 1.0
    u0 = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
    u = [u0] + ui[1:]
    p = [sum(gm[i][j] * u[j] for j in range(4)) for i in range(4)]
    return [0.0] + pos + p
