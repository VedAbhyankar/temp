"""Diagnostics: electric and magnetic parts of the Weyl tensor on the grid, Psi4 on spheres, interpolation, and
horizon metric data.

In vacuum the Weyl tensor's electric part E_ij = C_aibj n^a n^b and magnetic part B_ij = *C_aibj n^a n^b follow from
the 3+1 data (Gauss-Codazzi; Friedrich 1996, Alcubierre section 8.7):
    E_ij = R_ij + K K_ij - K_ik K^k_j,     B_ij = eps_(i|^kl D_k K_l|j).
Psi4 = (E_ij - i B_ij) mbar^i mbar^j on the quasi-Kinnersley frame built at each point by Gram-Schmidt in the
physical metric from the radial vector, the azimuthal vector (-y, x, 0) and their cross product (Baker,
Campanelli & Lousto 2002), m = (e_theta + i e_phi) / sqrt(2).
"""

from array import array
import math

from simulation.numrel.bssn_core import (
    AXX,
    AXY,
    AXZ,
    AYY,
    AYZ,
    AZZ,
    CHI,
    GAMX,
    GXX,
    GXY,
    GXZ,
    GYY,
    GYZ,
    GZZ,
    S2,
    TRK,
    deriv1,
    deriv2,
    frac_index,
    invert_sym,
)

_LC = (
    ((0, 0, 0), (0, 0, 1), (0, -1, 0)),
    ((0, 0, -1), (0, 0, 0), (1, 0, 0)),
    ((0, 1, 0), (-1, 0, 0), (0, 0, 0)),
)
_HORIZON_FIELDS = (CHI, GXX, GXY, GXZ, GYY, GYZ, GZZ, AXX, AXY, AXZ, AYY, AYZ, AZZ, TRK)
_PAIR_I = (0, 0, 0, 1, 1, 2)
_PAIR_J = (0, 1, 2, 1, 2, 2)


def geometry(state, U, p, ix):
    """Compute physical Ricci tensor, Christoffels, metric, inverse metric, K_ij, and d_k K_ij at point p."""
    npt = state.npt
    chi = U[CHI * npt + p]
    if chi < state.chi_floor:
        chi = state.chi_floor
    gt = [U[(GXX + a) * npt + p] for a in range(6)]
    At = [U[(AXX + a) * npt + p] for a in range(6)]
    trK = U[TRK * npt + p]

    dchi = deriv1(state, U, CHI * npt, p, ix)
    ddchi = deriv2(state, U, CHI * npt, p, ix)
    dK = deriv1(state, U, TRK * npt, p, ix)
    dgt = [deriv1(state, U, (GXX + a) * npt, p, ix) for a in range(6)]
    ddgt = [deriv2(state, U, (GXX + a) * npt, p, ix) for a in range(6)]
    dAt = [deriv1(state, U, (AXX + a) * npt, p, ix) for a in range(6)]
    dGt = [deriv1(state, U, (GAMX + a) * npt, p, ix) for a in range(3)]

    gtu, _ = invert_sym(gt)
    g = [[gt[S2[i][j]] for j in range(3)] for i in range(3)]

    Gl = [
        [
            [0.5 * (dgt[S2[i][k]][j] + dgt[S2[i][j]][k] - dgt[S2[j][k]][i]) for k in range(3)]
            for j in range(3)
        ]
        for i in range(3)
    ]
    G2 = [
        [
            [sum(gtu[i][l] * Gl[l][j][k] for l in range(3)) for k in range(3)]
            for j in range(3)
        ]
        for i in range(3)
    ]
    Gd = [sum(gtu[j][k] * G2[i][j][k] for j in range(3) for k in range(3)) for i in range(3)]

    Rt = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    for i in range(3):
        for j in range(i, 3):
            s = 0.0
            for l in range(3):
                for m in range(3):
                    s -= 0.5 * gtu[l][m] * ddgt[S2[i][j]][l][m]
            for k in range(3):
                s += 0.5 * (g[k][i] * dGt[k][j] + g[k][j] * dGt[k][i])
                s += 0.5 * Gd[k] * (Gl[i][j][k] + Gl[j][i][k])
            for l in range(3):
                for m in range(3):
                    t = 0.0
                    for k in range(3):
                        t += G2[k][l][i] * Gl[j][k][m] + G2[k][l][j] * Gl[i][k][m] + G2[k][i][m] * Gl[k][l][j]
                    s += gtu[l][m] * t
            Rt[i][j] = Rt[j][i] = s

    dphi = [-dchi[i] / (4.0 * chi) for i in range(3)]
    Dphi = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    lapphi = 0.0
    dphi2 = 0.0
    for i in range(3):
        for j in range(3):
            s = -ddchi[i][j] / (4.0 * chi) + dchi[i] * dchi[j] / (4.0 * chi * chi)
            for k in range(3):
                s -= G2[k][i][j] * dphi[k]
            Dphi[i][j] = s
            lapphi += gtu[i][j] * s
            dphi2 += gtu[i][j] * dphi[i] * dphi[j]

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
    up = [sum(gtu[k][l] * dphi[l] for l in range(3)) for k in range(3)]
    Gam = [
        [
            [
                G2[k][i][j] + 2.0 * ((1.0 if k == i else 0.0) * dphi[j] + (1.0 if k == j else 0.0) * dphi[i] - g[i][j] * up[k])
                for j in range(3)
            ]
            for i in range(3)
        ]
        for k in range(3)
    ]
    gam = [[g[i][j] / chi for j in range(3)] for i in range(3)]
    gamu = [[chi * gtu[i][j] for j in range(3)] for i in range(3)]
    Kij = [[(At[S2[i][j]] + g[i][j] * trK / 3.0) / chi for j in range(3)] for i in range(3)]
    dKij = [[[0.0] * 3 for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            a = At[S2[i][j]] + g[i][j] * trK / 3.0
            for k in range(3):
                dKij[k][i][j] = (
                    (dAt[S2[i][j]][k] + dgt[S2[i][j]][k] * trK / 3.0 + g[i][j] * dK[k] / 3.0) / chi
                    - a * dchi[k] / (chi * chi)
                )
    return Ric, Gam, gam, gamu, Kij, dKij


def weyl(state, U, EB):
    """Fill E_ij (6) and B_ij (6) into EB (12 * npt) at interior points."""
    state.symmetry(U)
    npt = state.npt
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    s1 = state.str1
    s2 = state.str2
    EB[:] = array("d", [0.0]) * (12 * npt)
    for k in range(ng, nx2 - ng):
        koff = k * s2
        for j in range(ng, nx1 - ng):
            joff = koff + j * s1
            for i in range(ng, nx0 - ng):
                p = joff + i
                Ric, Gam, gam, gamu, K, dK = geometry(state, U, p, (i, j, k))
                trK = sum(gamu[a][b] * K[a][b] for a in range(3) for b in range(3))
                Km = [[sum(gamu[a][c] * K[c][b] for c in range(3)) for b in range(3)] for a in range(3)]
                DK = [
                    [
                        [
                            dK[kk][ll][jj] - sum(Gam[m][kk][ll] * K[m][jj] + Gam[m][kk][jj] * K[ll][m] for m in range(3))
                            for jj in range(3)
                        ]
                        for ll in range(3)
                    ]
                    for kk in range(3)
                ]
                det_g = (
                    gam[0][0] * (gam[1][1] * gam[2][2] - gam[1][2] * gam[2][1])
                    - gam[0][1] * (gam[1][0] * gam[2][2] - gam[1][2] * gam[2][0])
                    + gam[0][2] * (gam[1][0] * gam[2][1] - gam[1][1] * gam[2][0])
                )
                sg = math.sqrt(det_g)
                epsu = [
                    [
                        [
                            sg * sum(gamu[kk][a] * gamu[ll][b] * _LC[ii][a][b] for a in range(3) for b in range(3))
                            for ll in range(3)
                        ]
                        for kk in range(3)
                    ]
                    for ii in range(3)
                ]
                for ii in range(3):
                    for jj in range(ii, 3):
                        e = Ric[ii][jj] + trK * K[ii][jj] - sum(K[ii][kk] * Km[kk][jj] for kk in range(3))
                        b = 0.0
                        for kk in range(3):
                            for ll in range(3):
                                b += 0.5 * (epsu[ii][kk][ll] * DK[kk][ll][jj] + epsu[jj][kk][ll] * DK[kk][ll][ii])
                        idx = S2[ii][jj]
                        EB[idx * npt + p] = e
                        EB[(6 + idx) * npt + p] = b


def interp(state, F, nf, par, xs, ys, zs, out=None, offset=0):
    """Tricubic Lagrange interpolation of nf fields at points (xs, ys, zs) with symmetry reflections."""
    n = len(xs)
    if out is None:
        out = array("d", [0.0]) * (n * nf)
    nx = state.nx
    sym = state.sym
    npt = state.npt
    s1 = state.str1
    s2 = state.str2
    for q in range(n):
        x0, x1, x2 = xs[q], ys[q], zs[q]
        r0 = r1 = r2 = 0
        if sym[0] and x0 < 0.0:
            x0 = -x0
            r0 = 1
        if sym[1] and x1 < 0.0:
            x1 = -x1
            r1 = 1
        if sym[2] and x2 < 0.0:
            x2 = -x2
            r2 = 1
        coords = (x0, x1, x2)
        base = [0, 0, 0]
        w = [None, None, None]
        for a in range(3):
            fi = frac_index(state, a, coords[a])
            b = int(math.floor(fi)) - 1
            if b < 0:
                b = 0
            if b > nx[a] - 4:
                b = nx[a] - 4
            base[a] = b
            t = fi - b
            t0 = t
            t1 = t - 1.0
            t2 = t - 2.0
            t3 = t - 3.0
            w[a] = (
                -t1 * t2 * t3 / 6.0,
                t0 * t2 * t3 * 0.5,
                -t0 * t1 * t3 * 0.5,
                t0 * t1 * t2 / 6.0,
            )
        b0, b1, b2 = base
        wx0, wx1, wx2, wx3 = w[0]
        wy = w[1]
        wz = w[2]
        qbase = q * nf
        for f in range(nf):
            g_off = offset + f * npt
            s = 0.0
            for k in range(4):
                wzk = wz[k]
                koff = g_off + (b2 + k) * s2 + b0
                for j in range(4):
                    row = koff + (b1 + j) * s1
                    s += wzk * wy[j] * (wx0 * F[row] + wx1 * F[row + 1] + wx2 * F[row + 2] + wx3 * F[row + 3])
            sgn = 1
            f3 = f * 3
            if r0:
                sgn *= par[f3]
            if r1:
                sgn *= par[f3 + 1]
            if r2:
                sgn *= par[f3 + 2]
            out[qbase + f] = sgn * s
    return out


def psi4_points(state, U, EB, park, xs, ys, zs, out=None):
    """Evaluate Psi4 (re, im pairs) at n points from U and EB."""
    n = len(xs)
    if out is None:
        out = array("d", [0.0]) * (2 * n)
    v1 = interp(state, U, 7, park[:21], xs, ys, zs)
    v2 = interp(state, EB, 12, park[21:], xs, ys, zs)
    floor = state.chi_floor
    for q in range(n):
        chi = v1[q * 7]
        if chi < floor:
            chi = floor
        gam = [[v1[q * 7 + 1 + S2[i][j]] / chi for j in range(3)] for i in range(3)]
        E = [[v2[q * 12 + S2[i][j]] for j in range(3)] for i in range(3)]
        B = [[v2[q * 12 + 6 + S2[i][j]] for j in range(3)] for i in range(3)]
        x, y, z = xs[q], ys[q], zs[q]
        vr = [x, y, z]
        vp = [-y, x, 0.0]
        d6 = (gam[0][0], gam[0][1], gam[0][2], gam[1][1], gam[1][2], gam[2][2])
        gu, det = invert_sym(d6)
        sg = math.sqrt(det)
        cr = (vp[1] * vr[2] - vp[2] * vr[1], vp[2] * vr[0] - vp[0] * vr[2], vp[0] * vr[1] - vp[1] * vr[0])
        vt = [sg * (gu[i][0] * cr[0] + gu[i][1] * cr[1] + gu[i][2] * cr[2]) for i in range(3)]

        def dot(u, w):
            return sum(gam[i][j] * u[i] * w[j] for i in range(3) for j in range(3))

        nr = math.sqrt(dot(vr, vr))
        vr = [c / nr for c in vr]
        a1 = dot(vp, vr)
        vp = [vp[i] - a1 * vr[i] for i in range(3)]
        np_val = math.sqrt(dot(vp, vp))
        vp = [c / np_val for c in vp]
        b1 = dot(vt, vr)
        b2 = dot(vt, vp)
        vt = [vt[i] - b1 * vr[i] - b2 * vp[i] for i in range(3)]
        nt = math.sqrt(dot(vt, vt))
        vt = [c / nt for c in vt]

        Ett = Epp = Etp = Btt = Bpp = Btp = 0.0
        for i in range(3):
            for j in range(3):
                eij = E[i][j]
                bij = B[i][j]
                Ett += eij * vt[i] * vt[j]
                Epp += eij * vp[i] * vp[j]
                Etp += eij * vt[i] * vp[j]
                Btt += bij * vt[i] * vt[j]
                Bpp += bij * vp[i] * vp[j]
                Btp += bij * vt[i] * vp[j]
        out[2 * q] = 0.5 * (Ett - Epp) - Btp
        out[2 * q + 1] = -Etp - 0.5 * (Btt - Bpp)
    return out


def horizon_data(state, U, par, xs, ys, zs, out=None):
    """At n points: gamma_ij (6), gamma^ij (6), Gamma^k_ij (18), K_ij (6), K (1): 37 values per point."""
    n = len(xs)
    if out is None:
        out = array("d", [0.0]) * (37 * n)
    nx = state.nx
    sym = state.sym
    cartoon = state.cartoon
    npt = state.npt
    s1 = state.str1
    s2 = state.str2
    floor = state.chi_floor
    for q in range(n):
        x = [xs[q], ys[q], zs[q]]
        refl = [0, 0, 0]
        for a in range(3):
            if sym[a] and not (cartoon and a == 1) and x[a] < 0.0:
                x[a] = -x[a]
                refl[a] = 1
        base = [0, 0, 0]
        w = [None, None, None]
        dw = [None, None, None]
        for a in range(3):
            fi = frac_index(state, a, x[a])
            fip = frac_index(state, a, x[a] + 1e-6)
            fim = frac_index(state, a, x[a] - 1e-6)
            dfi = (fip - fim) / 2e-6
            b = int(math.floor(fi)) - 1
            if b < 0:
                b = 0
            if b > nx[a] - 4:
                b = nx[a] - 4
            base[a] = b
            t = fi - b
            wa = [0.0] * 4
            dwa = [0.0] * 4
            for l in range(4):
                ww = 1.0
                for m in range(4):
                    if m != l:
                        ww *= (t - m) / (l - m)
                dd = 0.0
                for k in range(4):
                    if k == l:
                        continue
                    pr = 1.0 / (l - k)
                    for m in range(4):
                        if m != l and m != k:
                            pr *= (t - m) / (l - m)
                    dd += pr
                wa[l] = ww
                dwa[l] = dd * dfi
            w[a] = wa
            dw[a] = dwa
        b0, b1, b2 = base
        val = [0.0] * 14
        grad = [[0.0, 0.0, 0.0] for _ in range(14)]
        for f, fld in enumerate(_HORIZON_FIELDS):
            g_off = fld * npt
            s = sx = sy = sz = 0.0
            for k in range(4):
                wk = w[2][k]
                dwk = dw[2][k]
                koff = g_off + (b2 + k) * s2 + b0
                for j in range(4):
                    wj = w[1][j]
                    dwj = dw[1][j]
                    row = koff + (b1 + j) * s1
                    wjk = wj * wk
                    dwj_wk = dwj * wk
                    wj_dwk = wj * dwk
                    for i in range(4):
                        v = U[row + i]
                        wi = w[0][i]
                        s += wi * wjk * v
                        sx += dw[0][i] * wjk * v
                        sy += wi * dwj_wk * v
                        sz += wi * wj_dwk * v
            sgn = 1
            for a in range(3):
                if refl[a]:
                    sgn *= par[fld * 3 + a]
            gr = [sx, sy, sz]
            for a in range(3):
                if refl[a]:
                    gr[a] = -gr[a]
            val[f] = sgn * s
            grad[f] = [sgn * gr[0], sgn * gr[1], sgn * gr[2]]

        chi = floor if val[0] < floor else val[0]
        gt = [[val[1 + S2[i][j]] for j in range(3)] for i in range(3)]
        At = [[val[7 + S2[i][j]] for j in range(3)] for i in range(3)]
        dgt = [[[grad[1 + S2[i][j]][k] for k in range(3)] for j in range(3)] for i in range(3)]
        gam = [[gt[i][j] / chi for j in range(3)] for i in range(3)]
        d6 = tuple(gam[_PAIR_I[a]][_PAIR_J[a]] for a in range(6))
        gamu, _ = invert_sym(d6)
        inv_chi = 1.0 / chi
        inv_chi2 = inv_chi * inv_chi
        dgam = [
            [[dgt[i][j][k] * inv_chi - gt[i][j] * grad[0][k] * inv_chi2 for k in range(3)] for j in range(3)]
            for i in range(3)
        ]
        o = q * 37
        for a in range(6):
            ii, jj = _PAIR_I[a], _PAIR_J[a]
            out[o + a] = gam[ii][jj]
            out[o + 6 + a] = gamu[ii][jj]
        for k in range(3):
            for a in range(6):
                ii, jj = _PAIR_I[a], _PAIR_J[a]
                out[o + 12 + 6 * k + a] = sum(
                    0.5 * gamu[k][l] * (dgam[l][ii][jj] + dgam[l][jj][ii] - dgam[ii][jj][l]) for l in range(3)
                )
        trK = val[13]
        for a in range(6):
            ii, jj = _PAIR_I[a], _PAIR_J[a]
            out[o + 30 + a] = (At[ii][jj] + gt[ii][jj] * trK / 3.0) * inv_chi
        out[o + 36] = trK
    return out


def scan(state, U, out=None):
    """Per variable over evolved interior points: largest magnitude (inf for NaN) and linear index."""
    nvar = state.nvar
    npt = state.npt
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    s1 = state.str1
    s2 = state.str2
    cartoon = state.cartoon
    j_range = (nx1 // 2,) if cartoon else range(ng, nx1 - ng)
    if out is None:
        out = array("d", [0.0]) * (2 * nvar)
    for v in range(nvar):
        mx = -1.0
        at = 0
        off = v * npt
        for k in range(ng, nx2 - ng):
            koff = k * s2
            for j in j_range:
                joff = koff + j * s1
                for i in range(ng, nx0 - ng):
                    p = joff + i
                    a = abs(U[off + p])
                    if not (a <= 1e300):
                        a = math.inf
                    if a > mx:
                        mx = a
                        at = p
        out[2 * v] = mx
        out[2 * v + 1] = float(at)
    return out
