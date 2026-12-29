"""The BSSN form of Einstein's equations with moving-puncture gauges, on a Cartesian grid whose spacing stretches
along each axis (x = F(xbar), xbar the index), method of lines with classical RK4.

Equations: Baumgarte & Shapiro 1999, Shibata & Nakamura 1995 (the conformal split); chi = exp(-4 phi) form of
Campanelli, Lousto, Marronetti & Zlochower 2006; 1+log slicing and the Gamma-driver shift with advection terms
(Alcubierre et al. 2003, van Meter et al. 2006, Bruegmann et al. 2008). Derivation and symbols:
physics/relativity/general/numerical/gravity.py.

Units G = c = 1. Indices of symmetric tensors: xx=0 xy=1 xz=2 yy=3 yz=4 zz=5.
The matter kernel (built from a Lagrangian) fills SRC: rho, S_i (3), S_ij (6) before each right-hand side.
"""

from array import array
import math

CHI = 0
GXX = 1
GXY = 2
GXZ = 3
GYY = 4
GYZ = 5
GZZ = 6
TRK = 7
AXX = 8
AXY = 9
AXZ = 10
AYY = 11
AYZ = 12
AZZ = 13
GAMX = 14
GAMY = 15
GAMZ = 16
ALPHA = 17
BETAX = 18
BETAY = 19
BETAZ = 20
BBX = 21
BBY = 22
BBZ = 23
NGRAV = 24

S2 = ((0, 1, 2), (1, 3, 4), (2, 4, 5))
SYM_PAIRS = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))
CHI_FLOOR = 1e-6
PI = math.pi
_C_D11 = (1.0, -8.0, 0.0, 8.0, -1.0)
_PAIR_I = (0, 0, 0, 1, 1, 2)
_PAIR_J = (0, 1, 2, 1, 2, 2)


def d1(f, p, s):
    """Fourth-order centred first derivative in index units."""
    return (f[p - 2 * s] - 8.0 * f[p - s] + 8.0 * f[p + s] - f[p + 2 * s]) / 12.0


def d2(f, p, s):
    """Fourth-order centred second derivative in index units."""
    return (-f[p - 2 * s] + 16.0 * f[p - s] - 30.0 * f[p] + 16.0 * f[p + s] - f[p + 2 * s]) / 12.0


def d11(f, p, s, t):
    """Fourth-order mixed (or repeated) first derivative in index units."""
    p_m2s = p - 2 * s
    p_ms = p - s
    p_ps = p + s
    p_p2s = p + 2 * s
    t2 = 2 * t
    s0 = f[p_m2s - t2] - 8.0 * f[p_m2s - t] + 8.0 * f[p_m2s + t] - f[p_m2s + t2]
    s1 = f[p_ms - t2] - 8.0 * f[p_ms - t] + 8.0 * f[p_ms + t] - f[p_ms + t2]
    s3 = f[p_ps - t2] - 8.0 * f[p_ps - t] + 8.0 * f[p_ps + t] - f[p_ps + t2]
    s4 = f[p_p2s - t2] - 8.0 * f[p_p2s - t] + 8.0 * f[p_p2s + t] - f[p_p2s + t2]
    return (s0 - 8.0 * s1 + 8.0 * s3 - s4) / 144.0


def upwind(f, p, s, b):
    """Fourth-order lopsided advection derivative in index units."""
    if b > 0.0:
        return (-3.0 * f[p - s] - 10.0 * f[p] + 18.0 * f[p + s] - 6.0 * f[p + 2 * s] + f[p + 3 * s]) / 12.0
    return (3.0 * f[p + s] + 10.0 * f[p] - 18.0 * f[p - s] + 6.0 * f[p - 2 * s] - f[p - 3 * s]) / 12.0


def ko6(f, p, s):
    """Sixth-order Kreiss-Oliger difference along stride s."""
    return (
        f[p - 3 * s]
        - 6.0 * f[p - 2 * s]
        + 15.0 * f[p - s]
        - 20.0 * f[p]
        + 15.0 * f[p + s]
        - 6.0 * f[p + 2 * s]
        + f[p + 3 * s]
    )


def invert_sym(g):
    """Invert a 3x3 symmetric matrix stored as (xx, xy, xz, yy, yz, zz); return (inv_3x3, det)."""
    xx, xy, xz, yy, yz, zz = g
    cxx = yy * zz - yz * yz
    cxy = xz * yz - xy * zz
    cxz = xy * yz - xz * yy
    cyy = xx * zz - xz * xz
    cyz = xy * xz - xx * yz
    czz = xx * yy - xy * xy
    det = xx * cxx + xy * cxy + xz * cxz
    inv_d = 1.0 / det
    u00 = cxx * inv_d
    u01 = cxy * inv_d
    u02 = cxz * inv_d
    u11 = cyy * inv_d
    u12 = cyz * inv_d
    u22 = czz * inv_d
    return ((u00, u01, u02), (u01, u11, u12), (u02, u12, u22)), det


def deriv1(state, f, off, p, ix):
    """Physical first derivatives (dx, dy, dz) of field at base offset `off`."""
    q = off + p
    s1 = state.str1
    s2 = state.str2
    j1x, j1y, j1z = state.j1
    return (
        j1x[ix[0]] * (f[q - 2] - 8.0 * f[q - 1] + 8.0 * f[q + 1] - f[q + 2]) / 12.0,
        j1y[ix[1]] * (f[q - 2 * s1] - 8.0 * f[q - s1] + 8.0 * f[q + s1] - f[q + 2 * s1]) / 12.0,
        j1z[ix[2]] * (f[q - 2 * s2] - 8.0 * f[q - s2] + 8.0 * f[q + s2] - f[q + 2 * s2]) / 12.0,
    )


def deriv2(state, f, off, p, ix):
    """Physical second derivatives 3x3 of field at base offset `off`."""
    q = off + p
    s1 = state.str1
    s2 = state.str2
    j1x, j1y, j1z = state.j1
    j2x, j2y, j2z = state.j2
    jx = j1x[ix[0]]
    jy = j1y[ix[1]]
    jz = j1z[ix[2]]
    dxx = jx * jx * d2(f, q, 1) + j2x[ix[0]] * d1(f, q, 1)
    dyy = jy * jy * d2(f, q, s1) + j2y[ix[1]] * d1(f, q, s1)
    dzz = jz * jz * d2(f, q, s2) + j2z[ix[2]] * d1(f, q, s2)
    dxy = jx * jy * d11(f, q, 1, s1)
    dxz = jx * jz * d11(f, q, 1, s2)
    dyz = jy * jz * d11(f, q, s1, s2)
    return ((dxx, dxy, dxz), (dxy, dyy, dyz), (dxz, dyz, dzz))


def frac_index(state, axis, x):
    """Fractional index of coordinate x on axis `axis` by cubic Lagrange inverse."""
    xc = state.xc[axis]
    n = state.nx[axis]
    lo = 0
    hi = n - 1
    while hi - lo > 1:
        mid = (lo + hi) >> 1
        if xc[mid] <= x:
            lo = mid
        else:
            hi = mid
    b = lo - 1
    if b < 0:
        b = 0
    if b > n - 4:
        b = n - 4
    x0 = xc[b]
    x1 = xc[b + 1]
    x2 = xc[b + 2]
    x3 = xc[b + 3]
    w0 = ((x - x1) * (x - x2) * (x - x3)) / ((x0 - x1) * (x0 - x2) * (x0 - x3))
    w1 = ((x - x0) * (x - x2) * (x - x3)) / ((x1 - x0) * (x1 - x2) * (x1 - x3))
    w2 = ((x - x0) * (x - x1) * (x - x3)) / ((x2 - x0) * (x2 - x1) * (x2 - x3))
    w3 = ((x - x0) * (x - x1) * (x - x2)) / ((x3 - x0) * (x3 - x1) * (x3 - x2))
    return w0 * b + w1 * (b + 1) + w2 * (b + 2) + w3 * (b + 3)


def index_of(state, p):
    """Return (i, j, k) from linear grid index p."""
    nx0 = state.nx[0]
    return (p % nx0, (p // nx0) % state.nx[1], p // state.str2)


def is_interior(state, ix):
    """True when ix lies inside the evolved interior (away from ghost zones)."""
    ng = state.ng
    nx = state.nx
    return ng <= ix[0] < nx[0] - ng and ng <= ix[1] < nx[1] - ng and ng <= ix[2] < nx[2] - ng


def is_outer(state, ix):
    """True when ix lies in an outer ghost zone."""
    ng = state.ng
    nx = state.nx
    sym = state.sym
    for a in range(3):
        if ix[a] >= nx[a] - ng:
            return True
        if not sym[a] and ix[a] < ng:
            return True
    return False


class BSSNState:
    """Per-grid state and pure-Python BSSN evolution kernels."""

    def __init__(self):
        self.nx = (0, 0, 0)
        self.ng = 4
        self.sym = (0, 0, 0)
        self.nvar = NGRAV
        self.nmat = 0
        self.npt = 0
        self.str0 = 1
        self.str1 = 0
        self.str2 = 0
        self.str = (1, 0, 0)
        self.xc = ([], [], [])
        self.j1 = ([], [], [])
        self.j2 = ([], [], [])
        self.eta = 1.0
        self.ko_sigma = 0.3
        self.chi_floor = CHI_FLOOR
        self.cartoon = False
        self.grav_on = True
        self.excise_alpha = 0.0
        self.bmode = False
        self.n_gh = 0
        self.gh_idx = ()
        self.gh0 = None
        self.gh1 = None
        self.tg0 = 0.0
        self.tg1 = 1.0
        self.curt = 0.0
        self.kind = ()
        self.parity = ()
        self.f0 = ()
        self.src = None
        self.ham = None
        # Optional hooks registered by particles, hydro, and symbolic matter
        self.np = 0
        self.ps = None
        self.pstage = None
        self.pq = None
        self.pm = None
        self.pr = None
        self.aidx = (-1, -1, -1)
        self.vidx = (-1, -1, -1)
        self.atidx = -1
        self.ext = None
        self.vel = None
        self.hyd = -1
        self.gam = 2.0
        self.rho_atm = 1e-10
        self.k_atm = 100.0
        self.prim = None
        self.flx = None
        self.particles_deposit_fn = None
        self.particles_rhs_fn = None
        self.matter_all_fn = None
        self.hydro_rhs_fn = None
        # Precomputed index tables for fast pure-Python loops
        self._sym_pairs = ()
        self._outer_points = ()
        self._cartoon_stencil = None

    def setup(self, nx, ny, nz, ng, symx, symy, symz, nvar, xc, yc, zc, j1x, j1y, j1z, j2x, j2y, j2z, eta, ko, parity,
              f0, src, ham):
        self.nx = (int(nx), int(ny), int(nz))
        self.ng = int(ng)
        self.sym = (int(symx), int(symy), int(symz))
        self.nvar = int(nvar)
        self.nmat = self.nvar - NGRAV
        self.str0 = 1
        self.str1 = int(nx)
        self.str2 = int(nx) * int(ny)
        self.str = (1, self.str1, self.str2)
        self.npt = int(nx) * int(ny) * int(nz)
        self.xc = (list(xc), list(yc), list(zc))
        self.j1 = (list(j1x), list(j1y), list(j1z))
        self.j2 = (list(j2x), list(j2y), list(j2z))
        self.eta = float(eta)
        self.ko_sigma = float(ko)
        self.parity = tuple(int(v) for v in parity)
        self.f0 = tuple(float(v) for v in f0)
        self.src = src
        self.ham = ham
        self._build_tables()

    def _build_tables(self):
        nx0, nx1, nx2 = self.nx
        ng = self.ng
        s1 = self.str1
        s2 = self.str2
        sym = self.sym
        xc0, xc1, xc2 = self.xc
        sym_pairs = []
        for a in range(3):
            pairs = []
            if sym[a]:
                sa = self.str[a]
                if a == 0:
                    for k in range(nx2):
                        koff = k * s2
                        for j in range(nx1):
                            joff = koff + j * s1
                            for i in range(ng):
                                p = joff + i
                                pairs.append((p, p + (2 * ng - 1 - 2 * i)))
                elif a == 1:
                    for k in range(nx2):
                        koff = k * s2
                        for j in range(ng):
                            dq = (2 * ng - 1 - 2 * j) * s1
                            joff = koff + j * s1
                            for i in range(nx0):
                                p = joff + i
                                pairs.append((p, p + dq))
                else:
                    for k in range(ng):
                        dq = (2 * ng - 1 - 2 * k) * s2
                        koff = k * s2
                        for j in range(nx1):
                            joff = koff + j * s1
                            for i in range(nx0):
                                p = joff + i
                                pairs.append((p, p + dq))
            sym_pairs.append(tuple(pairs))
        self._sym_pairs = tuple(sym_pairs)

        outer = []
        for k in range(nx2):
            koff = k * s2
            zk = xc2[k]
            k_int = ng <= k < nx2 - ng
            k_out = k >= nx2 - ng or (not sym[2] and k < ng)
            for j in range(nx1):
                joff = koff + j * s1
                yj = xc1[j]
                j_int = ng <= j < nx1 - ng
                j_out = j >= nx1 - ng or (not sym[1] and j < ng)
                for i in range(nx0):
                    if k_int and j_int and ng <= i < nx0 - ng:
                        continue
                    i_out = i >= nx0 - ng or (not sym[0] and i < ng)
                    if i_out or j_out or k_out:
                        xi = xc0[i]
                        r = math.sqrt(xi * xi + yj * yj + zk * zk)
                        outer.append((joff + i, i, j, k, xi, yj, zk, 1.0 / r))
        self._outer_points = tuple(outer)
        self._cartoon_stencil = None

    def _ensure_cartoon_stencil(self):
        if self._cartoon_stencil is not None:
            return self._cartoon_stencil
        nx0, nx1, nx2 = self.nx
        s1 = self.str1
        s2 = self.str2
        j0 = nx1 // 2
        xc0, xc1 = self.xc[0], self.xc[1]
        stencil = []
        for k in range(nx2):
            koff = k * s2
            for j in range(nx1):
                if j == j0:
                    continue
                y = xc1[j]
                joff = koff + j * s1
                row_base = koff + j0 * s1
                for i in range(nx0):
                    x = xc0[i]
                    rho = math.hypot(x, y)
                    th = math.atan2(y, x)
                    c = math.cos(th)
                    sn = math.sin(th)
                    fi = frac_index(self, 0, rho)
                    b = int(math.floor(fi)) - 2
                    if b < 0:
                        b = 0
                    if b > nx0 - 6:
                        b = nx0 - 6
                    t = fi - b
                    w = []
                    for l in range(6):
                        ww = 1.0
                        for m in range(6):
                            if m != l:
                                ww *= (t - m) / (l - m)
                        w.append(ww)
                    stencil.append((joff + i, row_base + b, w[0], w[1], w[2], w[3], w[4], w[5], c, sn))
        self._cartoon_stencil = tuple(stencil)
        return self._cartoon_stencil

    def set_gravity(self, on):
        self.grav_on = bool(on)

    def set_cartoon(self, on, kind):
        self.cartoon = bool(on)
        self.kind = tuple(int(k) for k in kind)
        self._cartoon_stencil = None

    def set_excision(self, alpha_cut):
        self.excise_alpha = float(alpha_cut)

    def set_parent_boundary(self, idx, g0, g1, t0, t1):
        self.bmode = True
        self.gh_idx = tuple(idx)
        self.n_gh = len(self.gh_idx)
        self.gh0 = g0
        self.gh1 = g1
        self.tg0 = float(t0)
        self.tg1 = float(t1)

    def set_time(self, t):
        self.curt = float(t)

    def scatter(self, U, idx, vals):
        nvar = self.nvar
        npt = self.npt
        for q, p in enumerate(idx):
            base = q * nvar
            for v in range(nvar):
                U[v * npt + p] = vals[base + v]

    def parent_fill(self, U, t):
        if not self.bmode:
            return
        w = (t - self.tg0) / (self.tg1 - self.tg0) if self.tg1 > self.tg0 else 0.0
        omw = 1.0 - w
        nvar = self.nvar
        npt = self.npt
        gh0 = self.gh0
        gh1 = self.gh1
        for g, p in enumerate(self.gh_idx):
            base = g * nvar
            for v in range(nvar):
                U[v * npt + p] = omw * gh0[base + v] + w * gh1[base + v]

    def symmetry(self, U):
        nvar = self.nvar
        npt = self.npt
        par = self.parity
        cartoon = self.cartoon
        for a in range(3):
            if not self.sym[a] or (cartoon and a == 1):
                continue
            pairs = self._sym_pairs[a]
            for v in range(nvar):
                sgn = par[v * 3 + a]
                off = v * npt
                if sgn == 1:
                    for p, q in pairs:
                        U[off + p] = U[off + q]
                else:
                    for p, q in pairs:
                        U[off + p] = -U[off + q]
        if cartoon:
            self.cartoon_fill(U)

    def fill_aux(self, A, n, par, kind):
        npt = self.npt
        cartoon = self.cartoon
        for a in range(3):
            if not self.sym[a] or (cartoon and a == 1):
                continue
            pairs = self._sym_pairs[a]
            for f in range(n):
                sgn = par[f * 3 + a]
                off = f * npt
                if sgn == 1:
                    for p, q in pairs:
                        A[off + p] = A[off + q]
                else:
                    for p, q in pairs:
                        A[off + p] = -A[off + q]

        nx0, nx1, nx2 = self.nx
        ng = self.ng
        sym0, sym1, sym2 = self.sym
        s1 = self.str1
        s2 = self.str2
        for k in range(nx2):
            jk = nx2 - ng - 1 if k >= nx2 - ng else (ng if (not sym2 and k < ng) else k)
            k_hit = jk != k
            koff = k * s2
            jk_off = jk * s2
            for j in range(nx1):
                if cartoon:
                    jj = j
                    j_hit = False
                else:
                    jj = nx1 - ng - 1 if j >= nx1 - ng else (ng if (not sym1 and j < ng) else j)
                    j_hit = jj != j
                joff = koff + j * s1
                jj_off = jk_off + jj * s1
                for i in range(nx0):
                    ji = nx0 - ng - 1 if i >= nx0 - ng else (ng if (not sym0 and i < ng) else i)
                    if not (k_hit or j_hit or ji != i):
                        continue
                    p = joff + i
                    q = jj_off + ji
                    for f in range(n):
                        off = f * npt
                        A[off + p] = A[off + q]

        if not cartoon:
            return
        stencil = self._ensure_cartoon_stencil()
        val = [0.0] * n
        for p, row, w0, w1, w2, w3, w4, w5, c, sn in stencil:
            for f in range(n):
                r = f * npt + row
                val[f] = (
                    w0 * A[r]
                    + w1 * A[r + 1]
                    + w2 * A[r + 2]
                    + w3 * A[r + 3]
                    + w4 * A[r + 4]
                    + w5 * A[r + 5]
                )
            for f in range(n):
                kd = kind[f]
                if kd == 1:
                    out = c * val[f] - sn * val[f + 1]
                elif kd == 2:
                    out = sn * val[f - 1] + c * val[f]
                else:
                    out = val[f]
                A[f * npt + p] = out

    def cartoon_fill(self, U):
        nvar = self.nvar
        npt = self.npt
        kind = self.kind
        stencil = self._ensure_cartoon_stencil()
        val = [0.0] * nvar
        for p, row, w0, w1, w2, w3, w4, w5, c, sn in stencil:
            for v in range(nvar):
                r = v * npt + row
                val[v] = (
                    w0 * U[r]
                    + w1 * U[r + 1]
                    + w2 * U[r + 2]
                    + w3 * U[r + 3]
                    + w4 * U[r + 4]
                    + w5 * U[r + 5]
                )
            R00, R01, R02 = c, -sn, 0.0
            R10, R11, R12 = sn, c, 0.0
            R20, R21, R22 = 0.0, 0.0, 1.0
            Rm = ((R00, R01, R02), (R10, R11, R12), (R20, R21, R22))
            for v in range(nvar):
                kd = kind[v]
                if 1 <= kd <= 2:
                    v0 = v - (kd - 1)
                    out = Rm[kd - 1][0] * val[v0] + Rm[kd - 1][1] * val[v0 + 1]
                elif kd >= 10:
                    a = kd - 10
                    v0 = v - a
                    t00 = val[v0]
                    t01 = val[v0 + 1]
                    t02 = val[v0 + 2]
                    t11 = val[v0 + 3]
                    t12 = val[v0 + 4]
                    t22 = val[v0 + 5]
                    T = ((t00, t01, t02), (t01, t11, t12), (t02, t12, t22))
                    ri = Rm[_PAIR_I[a]]
                    rj = Rm[_PAIR_J[a]]
                    out = 0.0
                    for m in range(3):
                        rm = ri[m]
                        if rm == 0.0:
                            continue
                        tm = T[m]
                        out += rm * (rj[0] * tm[0] + rj[1] * tm[1] + rj[2] * tm[2])
                else:
                    out = val[v]
                U[v * npt + p] = out

    def rhs_point(self, U, R, p, ix, with_ham):
        npt = self.npt
        nvar = self.nvar
        s1 = self.str1
        s2 = self.str2
        i0, j0, k0 = ix
        jx = self.j1[0][i0]
        jy = self.j1[1][j0]
        jz = self.j1[2][k0]
        j2x = self.j2[0][i0]
        j2y = self.j2[1][j0]
        j2z = self.j2[2][k0]
        jx2 = jx * jx
        jx_12 = jx / 12.0
        jy_12 = jy / 12.0
        jz_12 = jz / 12.0
        jx2_12 = (jx * jx) / 12.0
        jy2_12 = (jy * jy) / 12.0
        jz2_12 = (jz * jz) / 12.0
        j2x_12 = j2x / 12.0
        j2y_12 = j2y / 12.0
        j2z_12 = j2z / 12.0
        jxy_144 = (jx * jy) / 144.0
        jxz_144 = (jx * jz) / 144.0
        jyz_144 = (jy * jz) / 144.0
        s1_2 = 2 * s1
        s2_2 = 2 * s2

        def _d1(off):
            q = off + p
            return (
                jx_12 * (U[q - 2] - 8.0 * U[q - 1] + 8.0 * U[q + 1] - U[q + 2]),
                jy_12 * (U[q - s1_2] - 8.0 * U[q - s1] + 8.0 * U[q + s1] - U[q + s1_2]),
                jz_12 * (U[q - s2_2] - 8.0 * U[q - s2] + 8.0 * U[q + s2] - U[q + s2_2]),
            )

        def _d1_d2(off):
            q = off + p
            u0 = U[q]
            xm2 = U[q - 2]
            xm1 = U[q - 1]
            xp1 = U[q + 1]
            xp2 = U[q + 2]
            ym2 = U[q - s1_2]
            ym1 = U[q - s1]
            yp1 = U[q + s1]
            yp2 = U[q + s1_2]
            zm2 = U[q - s2_2]
            zm1 = U[q - s2]
            zp1 = U[q + s2]
            zp2 = U[q + s2_2]
            dx1 = xm2 - 8.0 * xm1 + 8.0 * xp1 - xp2
            dy1 = ym2 - 8.0 * ym1 + 8.0 * yp1 - yp2
            dz1 = zm2 - 8.0 * zm1 + 8.0 * zp1 - zp2
            dx2 = -xm2 + 16.0 * xm1 - 30.0 * u0 + 16.0 * xp1 - xp2
            dy2 = -ym2 + 16.0 * ym1 - 30.0 * u0 + 16.0 * yp1 - yp2
            dz2 = -zm2 + 16.0 * zm1 - 30.0 * u0 + 16.0 * zp1 - zp2
            qm2 = q - 2
            qm1 = q - 1
            qp1 = q + 1
            qp2 = q + 2
            dxy = jxy_144 * (
                (U[qm2 - s1_2] - 8.0 * U[qm2 - s1] + 8.0 * U[qm2 + s1] - U[qm2 + s1_2])
                - 8.0 * (U[qm1 - s1_2] - 8.0 * U[qm1 - s1] + 8.0 * U[qm1 + s1] - U[qm1 + s1_2])
                + 8.0 * (U[qp1 - s1_2] - 8.0 * U[qp1 - s1] + 8.0 * U[qp1 + s1] - U[qp1 + s1_2])
                - (U[qp2 - s1_2] - 8.0 * U[qp2 - s1] + 8.0 * U[qp2 + s1] - U[qp2 + s1_2])
            )
            dxz = jxz_144 * (
                (U[qm2 - s2_2] - 8.0 * U[qm2 - s2] + 8.0 * U[qm2 + s2] - U[qm2 + s2_2])
                - 8.0 * (U[qm1 - s2_2] - 8.0 * U[qm1 - s2] + 8.0 * U[qm1 + s2] - U[qm1 + s2_2])
                + 8.0 * (U[qp1 - s2_2] - 8.0 * U[qp1 - s2] + 8.0 * U[qp1 + s2] - U[qp1 + s2_2])
                - (U[qp2 - s2_2] - 8.0 * U[qp2 - s2] + 8.0 * U[qp2 + s2] - U[qp2 + s2_2])
            )
            qym2 = q - s1_2
            qym1 = q - s1
            qyp1 = q + s1
            qyp2 = q + s1_2
            dyz = jyz_144 * (
                (U[qym2 - s2_2] - 8.0 * U[qym2 - s2] + 8.0 * U[qym2 + s2] - U[qym2 + s2_2])
                - 8.0 * (U[qym1 - s2_2] - 8.0 * U[qym1 - s2] + 8.0 * U[qym1 + s2] - U[qym1 + s2_2])
                + 8.0 * (U[qyp1 - s2_2] - 8.0 * U[qyp1 - s2] + 8.0 * U[qyp1 + s2] - U[qyp1 + s2_2])
                - (U[qyp2 - s2_2] - 8.0 * U[qyp2 - s2] + 8.0 * U[qyp2 + s2] - U[qyp2 + s2_2])
            )
            return (
                (jx_12 * dx1, jy_12 * dy1, jz_12 * dz1),
                (
                    (jx2_12 * dx2 + j2x_12 * dx1, dxy, dxz),
                    (dxy, jy2_12 * dy2 + j2y_12 * dy1, dyz),
                    (dxz, dyz, jz2_12 * dz2 + j2z_12 * dz1),
                ),
            )

        chi = U[p]
        if chi < self.chi_floor:
            chi = self.chi_floor
        gt0 = U[GXX * npt + p]
        gt1 = U[GXY * npt + p]
        gt2 = U[GXZ * npt + p]
        gt3 = U[GYY * npt + p]
        gt4 = U[GYZ * npt + p]
        gt5 = U[GZZ * npt + p]
        trK = U[TRK * npt + p]
        At0 = U[AXX * npt + p]
        At1 = U[AXY * npt + p]
        At2 = U[AXZ * npt + p]
        At3 = U[AYY * npt + p]
        At4 = U[AYZ * npt + p]
        At5 = U[AZZ * npt + p]
        Gt = (U[GAMX * npt + p], U[GAMY * npt + p], U[GAMZ * npt + p])
        al = U[ALPHA * npt + p]
        be0 = U[BETAX * npt + p]
        be1 = U[BETAY * npt + p]
        be2 = U[BETAZ * npt + p]
        BB = (U[BBX * npt + p], U[BBY * npt + p], U[BBZ * npt + p])

        dchi, ddchi = _d1_d2(0)
        dgt = [None] * 6
        ddgt = [None] * 6
        for a in range(6):
            dgt[a], ddgt[a] = _d1_d2((GXX + a) * npt)
        dGt = (_d1(GAMX * npt), _d1(GAMY * npt), _d1(GAMZ * npt))
        dbe = [None] * 3
        ddbe = [None] * 3
        for a in range(3):
            dbe[a], ddbe[a] = _d1_d2((BETAX + a) * npt)
        dal, ddal = _d1_d2(ALPHA * npt)
        dK = _d1(TRK * npt)

        # Advection beta^k d_k f, lopsided, for every gravity variable
        if be0 != 0.0 or be1 != 0.0 or be2 != 0.0:
            adv = [0.0] * NGRAV
            bj0 = be0 * jx
            bj1 = be1 * jy
            bj2 = be2 * jz
            for v in range(NGRAV):
                q = v * npt + p
                s = 0.0
                if be0 != 0.0:
                    s += bj0 * upwind(U, q, 1, be0)
                if be1 != 0.0:
                    s += bj1 * upwind(U, q, s1, be1)
                if be2 != 0.0:
                    s += bj2 * upwind(U, q, s2, be2)
                adv[v] = s
        else:
            adv = (0.0,) * NGRAV

        gtu, _ = invert_sym((gt0, gt1, gt2, gt3, gt4, gt5))
        g = ((gt0, gt1, gt2), (gt1, gt3, gt4), (gt2, gt4, gt5))
        A = ((At0, At1, At2), (At1, At3, At4), (At2, At4, At5))

        # Conformal Christoffels
        Gl = [
            [
                [0.5 * (dgt[S2[i][k]][j] + dgt[S2[i][j]][k] - dgt[S2[j][k]][i]) for k in range(3)]
                for j in range(3)
            ]
            for i in range(3)
        ]
        G2 = [
            [
                [
                    gtu[i][0] * Gl[0][j][k] + gtu[i][1] * Gl[1][j][k] + gtu[i][2] * Gl[2][j][k]
                    for k in range(3)
                ]
                for j in range(3)
            ]
            for i in range(3)
        ]
        Gd = [0.0, 0.0, 0.0]
        for i in range(3):
            G2i = G2[i]
            s = 0.0
            for j in range(3):
                gj = gtu[j]
                g2ij = G2i[j]
                s += gj[0] * g2ij[0] + gj[1] * g2ij[1] + gj[2] * g2ij[2]
            Gd[i] = s

        # Conformal Ricci
        Rt = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
        for i in range(3):
            for j in range(i, 3):
                ddg = ddgt[S2[i][j]]
                s = 0.0
                for l in range(3):
                    gl = gtu[l]
                    ddgl = ddg[l]
                    s -= 0.5 * (gl[0] * ddgl[0] + gl[1] * ddgl[1] + gl[2] * ddgl[2])
                for k in range(3):
                    s += 0.5 * (g[k][i] * dGt[k][j] + g[k][j] * dGt[k][i])
                    s += 0.5 * Gd[k] * (Gl[i][j][k] + Gl[j][i][k])
                for l in range(3):
                    gl = gtu[l]
                    for m in range(3):
                        t = 0.0
                        for k in range(3):
                            t += G2[k][l][i] * Gl[j][k][m] + G2[k][l][j] * Gl[i][k][m] + G2[k][i][m] * Gl[k][l][j]
                        s += gl[m] * t
                Rt[i][j] = Rt[j][i] = s

        # Conformal factor part, phi = -ln(chi)/4
        inv_4chi = 1.0 / (4.0 * chi)
        inv_4chi2 = inv_4chi / chi
        dphi = (-dchi[0] * inv_4chi, -dchi[1] * inv_4chi, -dchi[2] * inv_4chi)
        Dphi = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
        lapphi = 0.0
        dphi2 = 0.0
        for i in range(3):
            for j in range(3):
                val = -ddchi[i][j] * inv_4chi + dchi[i] * dchi[j] * inv_4chi2
                val -= G2[0][i][j] * dphi[0] + G2[1][i][j] * dphi[1] + G2[2][i][j] * dphi[2]
                Dphi[i][j] = val
                gtu_ij = gtu[i][j]
                lapphi += gtu_ij * val
                dphi2 += gtu_ij * dphi[i] * dphi[j]

        Ric = [
            [
                Rt[i][j]
                - 2.0 * Dphi[i][j]
                - 2.0 * g[i][j] * lapphi
                + 4.0 * dphi[i] * dphi[j]
                - 4.0 * g[i][j] * dphi2
                for j in range(3)
            ]
            for i in range(3)
        ]

        # Physical Christoffels and D_i D_j alpha
        up = (
            gtu[0][0] * dphi[0] + gtu[0][1] * dphi[1] + gtu[0][2] * dphi[2],
            gtu[1][0] * dphi[0] + gtu[1][1] * dphi[1] + gtu[1][2] * dphi[2],
            gtu[2][0] * dphi[0] + gtu[2][1] * dphi[1] + gtu[2][2] * dphi[2],
        )
        DDal = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
        trDDal = 0.0
        for i in range(3):
            for j in range(3):
                s = ddal[i][j]
                gij = g[i][j]
                for k in range(3):
                    gam = G2[k][i][j] - 2.0 * gij * up[k]
                    if k == i:
                        gam += 2.0 * dphi[j]
                    if k == j:
                        gam += 2.0 * dphi[i]
                    s -= gam * dal[k]
                DDal[i][j] = s
                trDDal += gtu[i][j] * s
        trDDal *= chi

        Am = [
            [gtu[i][0] * A[0][j] + gtu[i][1] * A[1][j] + gtu[i][2] * A[2][j] for j in range(3)]
            for i in range(3)
        ]
        Au = [
            [Am[i][0] * gtu[j][0] + Am[i][1] * gtu[j][1] + Am[i][2] * gtu[j][2] for j in range(3)]
            for i in range(3)
        ]
        AA = 0.0
        for i in range(3):
            AA += A[i][0] * Au[i][0] + A[i][1] * Au[i][1] + A[i][2] * Au[i][2]
        divb = dbe[0][0] + dbe[1][1] + dbe[2][2]

        # Matter sources
        src = self.src
        if src is not None:
            rho = src[p]
            Sv0 = src[npt + p]
            Sv1 = src[2 * npt + p]
            Sv2 = src[3 * npt + p]
            Sm00 = src[4 * npt + p]
            Sm01 = src[5 * npt + p]
            Sm02 = src[6 * npt + p]
            Sm11 = src[7 * npt + p]
            Sm12 = src[8 * npt + p]
            Sm22 = src[9 * npt + p]
            Sm = ((Sm00, Sm01, Sm02), (Sm01, Sm11, Sm12), (Sm02, Sm12, Sm22))
            trS = chi * (
                gtu[0][0] * Sm00
                + gtu[1][1] * Sm11
                + gtu[2][2] * Sm22
                + 2.0 * (gtu[0][1] * Sm01 + gtu[0][2] * Sm02 + gtu[1][2] * Sm12)
            )
            Sv = (Sv0, Sv1, Sv2)
        else:
            rho = 0.0
            Sv = (0.0, 0.0, 0.0)
            Sm = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
            trS = 0.0

        R[p] = adv[CHI] + (2.0 / 3.0) * chi * (al * trK - divb)
        two_thirds_divb = (2.0 / 3.0) * divb
        for i in range(3):
            for j in range(i, 3):
                idx = S2[i][j]
                s = adv[GXX + idx] - 2.0 * al * A[i][j] - two_thirds_divb * g[i][j]
                s += (
                    g[i][0] * dbe[0][j]
                    + g[i][1] * dbe[1][j]
                    + g[i][2] * dbe[2][j]
                    + g[j][0] * dbe[0][i]
                    + g[j][1] * dbe[1][i]
                    + g[j][2] * dbe[2][i]
                )
                R[(GXX + idx) * npt + p] = s

        R[TRK * npt + p] = adv[TRK] - trDDal + al * (AA + trK * trK / 3.0) + 4.0 * PI * al * (rho + trS)

        eight_pi = 8.0 * PI
        X = [[(-DDal[i][j] + al * (Ric[i][j] - eight_pi * Sm[i][j])) for j in range(3)] for i in range(3)]
        trX = 0.0
        for i in range(3):
            trX += gtu[i][0] * X[i][0] + gtu[i][1] * X[i][1] + gtu[i][2] * X[i][2]
        third_trX = trX / 3.0
        for i in range(3):
            for j in range(i, 3):
                idx = S2[i][j]
                aa = A[i][0] * Am[0][j] + A[i][1] * Am[1][j] + A[i][2] * Am[2][j]
                s = (
                    adv[AXX + idx]
                    + chi * (X[i][j] - g[i][j] * third_trX)
                    - two_thirds_divb * A[i][j]
                    + al * (trK * A[i][j] - 2.0 * aa)
                    + A[i][0] * dbe[0][j]
                    + A[i][1] * dbe[1][j]
                    + A[i][2] * dbe[2][j]
                    + A[j][0] * dbe[0][i]
                    + A[j][1] * dbe[1][i]
                    + A[j][2] * dbe[2][i]
                )
                R[(AXX + idx) * npt + p] = s

        inv_chi = 1.0 / chi
        sixteen_pi_al = 16.0 * PI * al
        Gt_rhs = [0.0, 0.0, 0.0]
        for i in range(3):
            s = adv[GAMX + i] + two_thirds_divb * Gt[i]
            s -= Gt[0] * dbe[i][0] + Gt[1] * dbe[i][1] + Gt[2] * dbe[i][2]
            ddbei = ddbe[i]
            for j in range(3):
                gtu_j = gtu[j]
                gtu_ij = gtu[i][j]
                s += (
                    gtu_j[0] * ddbei[j][0]
                    + gtu_j[1] * ddbei[j][1]
                    + gtu_j[2] * ddbei[j][2]
                    + gtu_ij * (ddbe[0][j][0] + ddbe[1][j][1] + ddbe[2][j][2]) / 3.0
                )
            Aui = Au[i]
            s -= 2.0 * (Aui[0] * dal[0] + Aui[1] * dal[1] + Aui[2] * dal[2])
            t = 0.0
            G2i = G2[i]
            for j in range(3):
                g2ij = G2i[j]
                Auj = Au[j]
                t += g2ij[0] * Auj[0] + g2ij[1] * Auj[1] + g2ij[2] * Auj[2]
            for j in range(3):
                t -= 1.5 * Aui[j] * dchi[j] * inv_chi + (2.0 / 3.0) * gtu[i][j] * dK[j]
            s += 2.0 * al * t
            s -= sixteen_pi_al * (gtu[i][0] * Sv[0] + gtu[i][1] * Sv[1] + gtu[i][2] * Sv[2])
            Gt_rhs[i] = s
            R[(GAMX + i) * npt + p] = s

        R[ALPHA * npt + p] = adv[ALPHA] - 2.0 * al * trK
        eta = self.eta
        for i in range(3):
            R[(BETAX + i) * npt + p] = adv[BETAX + i] + 0.75 * BB[i]
            R[(BBX + i) * npt + p] = adv[BBX + i] + Gt_rhs[i] - adv[GAMX + i] - eta * BB[i]

        if with_ham and self.ham is not None:
            Rs = 0.0
            for i in range(3):
                Rs += gtu[i][0] * Ric[i][0] + gtu[i][1] * Ric[i][1] + gtu[i][2] * Ric[i][2]
            self.ham[p] = chi * Rs + (2.0 / 3.0) * trK * trK - AA - 16.0 * PI * rho

    def rhs(self, U, R, with_ham):
        npt = self.npt
        nvar = self.nvar
        nx0, nx1, nx2 = self.nx
        ng = self.ng
        s1 = self.str1
        s2 = self.str2
        cartoon = self.cartoon
        grav_on = self.grav_on
        hyd = self.hyd

        # Clear R across non-interior regions before populating
        # Zero all of R to match C semantics cleanly (matter_all and hydro_rhs only touch interior)
        R[0 : nvar * npt] = array("d", [0.0]) * (nvar * npt)

        if self.src is not None:
            self.src[:] = array("d", [0.0]) * (10 * npt)
            if self.np > 0 and self.pstage is not None and self.particles_deposit_fn is not None:
                self.particles_deposit_fn(self, U, self.pstage)
            if self.nmat > 0 and self.matter_all_fn is not None:
                self.matter_all_fn(self, U, R, self.src)
        if hyd >= 0 and self.hydro_rhs_fn is not None:
            self.hydro_rhs_fn(self, U, R)

        j_range = (nx1 // 2,) if cartoon else range(ng, nx1 - ng)
        if grav_on or with_ham:
            for k in range(ng, nx2 - ng):
                koff = k * s2
                for j in j_range:
                    joff = koff + j * s1
                    for i in range(ng, nx0 - ng):
                        self.rhs_point(U, R, joff + i, (i, j, k), with_ham)
            if not grav_on:
                for v in range(NGRAV):
                    off = v * npt
                    for k in range(ng, nx2 - ng):
                        koff = off + k * s2
                        for j in j_range:
                            joff = koff + j * s1
                            for i in range(ng, nx0 - ng):
                                R[joff + i] = 0.0

        # Outer boundary (Sommerfeld outgoing condition) when not driven by parent boundary
        if not self.bmode:
            j1x, j1y, j1z = self.j1
            f0 = self.f0
            v_start = 0 if grav_on else NGRAV
            j_mid = nx1 // 2
            for p, i, j, k, x0, y0, z0, inv_r in self._outer_points:
                if cartoon and j != j_mid:
                    continue
                xr = x0 * inv_r * j1x[i]
                yr = y0 * inv_r * j1y[j]
                zr = z0 * inv_r * j1z[k]
                mx0 = 0 if (1 <= i <= nx0 - 2) else (1 if i >= 2 else 2)
                my0 = 0 if (1 <= j <= nx1 - 2) else (1 if j >= 2 else 2)
                mz0 = 0 if (1 <= k <= nx2 - 2) else (1 if k >= 2 else 2)
                for v in range(v_start, nvar):
                    q = v * npt + p
                    if mx0 == 0:
                        dx = 0.5 * (U[q + 1] - U[q - 1])
                    elif mx0 == 1:
                        dx = 0.5 * (3.0 * U[q] - 4.0 * U[q - 1] + U[q - 2])
                    else:
                        dx = -0.5 * (3.0 * U[q] - 4.0 * U[q + 1] + U[q + 2])
                    if my0 == 0:
                        dy = 0.5 * (U[q + s1] - U[q - s1])
                    elif my0 == 1:
                        dy = 0.5 * (3.0 * U[q] - 4.0 * U[q - s1] + U[q - 2 * s1])
                    else:
                        dy = -0.5 * (3.0 * U[q] - 4.0 * U[q + s1] + U[q + 2 * s1])
                    if mz0 == 0:
                        dz = 0.5 * (U[q + s2] - U[q - s2])
                    elif mz0 == 1:
                        dz = 0.5 * (3.0 * U[q] - 4.0 * U[q - s2] + U[q - 2 * s2])
                    else:
                        dz = -0.5 * (3.0 * U[q] - 4.0 * U[q + s2] + U[q + 2 * s2])
                    R[q] = -(xr * dx + yr * dy + zr * dz) - (U[q] - f0[v]) * inv_r

        # Kreiss-Oliger sixth-order dissipation at interior points
        ko_fac = self.ko_sigma / 64.0
        if ko_fac != 0.0:
            j1x, j1y, j1z = self.j1
            s1_2 = 2 * s1
            s1_3 = 3 * s1
            s2_2 = 2 * s2
            s2_3 = 3 * s2
            for v in range(nvar):
                if hyd >= 0 and hyd <= v < hyd + 5:
                    continue
                if not grav_on and v < NGRAV:
                    continue
                off = v * npt
                for k in range(ng, nx2 - ng):
                    jk = j1z[k]
                    koff = off + k * s2
                    for j in range(ng, nx1 - ng):
                        if cartoon and j != nx1 // 2:
                            continue
                        jj = j1y[j]
                        joff = koff + j * s1
                        for i in range(ng, nx0 - ng):
                            q = joff + i
                            u0 = U[q]
                            kx = (
                                U[q - 3]
                                - 6.0 * U[q - 2]
                                + 15.0 * U[q - 1]
                                - 20.0 * u0
                                + 15.0 * U[q + 1]
                                - 6.0 * U[q + 2]
                                + U[q + 3]
                            )
                            ky = (
                                U[q - s1_3]
                                - 6.0 * U[q - s1_2]
                                + 15.0 * U[q - s1]
                                - 20.0 * u0
                                + 15.0 * U[q + s1]
                                - 6.0 * U[q + s1_2]
                                + U[q + s1_3]
                            )
                            kz = (
                                U[q - s2_3]
                                - 6.0 * U[q - s2_2]
                                + 15.0 * U[q - s2]
                                - 20.0 * u0
                                + 15.0 * U[q + s2]
                                - 6.0 * U[q + s2_2]
                                + U[q + s2_3]
                            )
                            R[q] += ko_fac * (j1x[i] * kx + jj * ky + jk * kz)

        # Excision deep inside a horizon where lapse falls below excise_alpha
        if self.excise_alpha > 0.0:
            v1 = hyd if hyd >= 0 else nvar
            al_off = ALPHA * npt
            ecut = self.excise_alpha
            for p in range(npt):
                if U[al_off + p] < ecut:
                    for v in range(NGRAV, v1):
                        R[v * npt + p] = 0.0

    def enforce(self, U):
        """Enforce algebraic constraints: det(gt) = 1, tr(A) = 0, chi >= chi_floor."""
        npt = self.npt
        floor = self.chi_floor
        o_gxx = GXX * npt
        o_gxy = GXY * npt
        o_gxz = GXZ * npt
        o_gyy = GYY * npt
        o_gyz = GYZ * npt
        o_gzz = GZZ * npt
        o_axx = AXX * npt
        o_axy = AXY * npt
        o_axz = AXZ * npt
        o_ayy = AYY * npt
        o_ayz = AYZ * npt
        o_azz = AZZ * npt
        for p in range(npt):
            xx = U[o_gxx + p]
            xy = U[o_gxy + p]
            xz = U[o_gxz + p]
            yy = U[o_gyy + p]
            yz = U[o_gyz + p]
            zz = U[o_gzz + p]
            cxx = yy * zz - yz * yz
            cxy = xz * yz - xy * zz
            cxz = xy * yz - xz * yy
            det = xx * cxx + xy * cxy + xz * cxz
            if det <= 0.0:
                continue
            s = det ** (-1.0 / 3.0)
            inv_ds = 1.0 / (det * s)
            cyy = xx * zz - xz * xz
            cyz = xy * xz - xx * yz
            czz = xx * yy - xy * xy
            g0 = xx * s
            g1 = xy * s
            g2 = xz * s
            g3 = yy * s
            g4 = yz * s
            g5 = zz * s
            U[o_gxx + p] = g0
            U[o_gxy + p] = g1
            U[o_gxz + p] = g2
            U[o_gyy + p] = g3
            U[o_gyz + p] = g4
            U[o_gzz + p] = g5
            a0 = U[o_axx + p]
            a1 = U[o_axy + p]
            a2 = U[o_axz + p]
            a3 = U[o_ayy + p]
            a4 = U[o_ayz + p]
            a5 = U[o_azz + p]
            tr = inv_ds * (
                cxx * a0 + cyy * a3 + czz * a5 + 2.0 * (cxy * a1 + cxz * a2 + cyz * a4)
            )
            tr3 = tr / 3.0
            U[o_axx + p] = a0 - tr3 * g0
            U[o_axy + p] = a1 - tr3 * g1
            U[o_axz + p] = a2 - tr3 * g2
            U[o_ayy + p] = a3 - tr3 * g3
            U[o_ayz + p] = a4 - tr3 * g4
            U[o_azz + p] = a5 - tr3 * g5
            if U[p] < floor:
                U[p] = floor

    def step(self, U, W, dt):
        """One classical RK4 step of dt; W holds at least nvar * npt doubles of scratch."""
        n = self.nvar * self.npt
        K = array("d", [0.0]) * n
        T = array("d", U)
        A = array("d", U)
        c_coef = (0.5, 0.5, 1.0, 0.0)
        w_coef = (1.0 / 6.0, 1.0 / 3.0, 1.0 / 3.0, 1.0 / 6.0)
        stage_t = (0.0, 0.5, 0.5, 1.0)
        np6 = 6 * self.np
        if np6 > 0:
            pk = [0.0] * np6
            pt = [self.ps[i] for i in range(np6)]
            pa = [self.ps[i] for i in range(np6)]
        else:
            pk = pt = pa = None
        for s in range(4):
            self.parent_fill(T, self.curt + stage_t[s] * dt)
            self.symmetry(T)
            self.pstage = pt
            self.rhs(T, K, 0)
            if np6 > 0 and self.particles_rhs_fn is not None:
                self.particles_rhs_fn(self, T, pt, pk)
            wdt = w_coef[s] * dt
            if s < 3:
                cdt = c_coef[s] * dt
                for q in range(n):
                    kq = K[q]
                    A[q] += wdt * kq
                    T[q] = U[q] + cdt * kq
                if np6 > 0:
                    for i in range(np6):
                        pa[i] += wdt * pk[i]
                        pt[i] = self.ps[i] + cdt * pk[i]
                self.enforce(T)
            else:
                for q in range(n):
                    A[q] += wdt * K[q]
                if np6 > 0:
                    for i in range(np6):
                        pa[i] += wdt * pk[i]
        U[:] = A
        if W is not None and len(W) >= n:
            W[0:n] = K
        if np6 > 0:
            for i in range(np6):
                self.ps[i] = pa[i]
        self.pstage = self.ps
        self.curt += dt
        self.parent_fill(U, self.curt)
        self.enforce(U)
        self.symmetry(U)

    def constraint(self, U, R):
        self.symmetry(U)
        self.rhs(U, R, 1)
