"""Starting data for black holes as punctures (Brandt & Bruegmann 1997): conformally flat space, the conformal factor
psi = 1 + sum_i m_i / (2 r_i) + u, and the Bowen-York extrinsic curvature of each hole's momentum P and spin S
(Bowen & York 1980), which solves the momentum constraint on flat space. The Hamiltonian constraint becomes
    lap u = -(1/8) Ahat_ij Ahat^ij psi^-7,
solved by Newton's method with Jacobi-preconditioned BiCGSTAB on the stretched grid.
Derivation: physics/relativity/general/numerical/initial_data.py.
"""

from array import array
import math
from operator import mul

from simulation.numrel.bssn_core import (
    ALPHA,
    AXX,
    CHI,
    GXX,
    GYY,
    GZZ,
    NGRAV,
    PI,
    S2,
    d1,
    frac_index,
)

TWO_PI = 2.0 * PI


def bowen_york(n, m, pos, mom, spin, x):
    """Compute Bowen-York Ahat_ij (3x3) and Brill-Lindquist psi_BL at point x."""
    Ah = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    psi = 1.0
    x0, x1, x2 = x
    for b in range(n):
        b3 = 3 * b
        d0 = x0 - pos[b3]
        d1_v = x1 - pos[b3 + 1]
        d2_v = x2 - pos[b3 + 2]
        r2 = d0 * d0 + d1_v * d1_v + d2_v * d2_v
        r = math.sqrt(r2)
        if r < 1e-12:
            r = 1e-12
            r2 = r * r
        inv_r = 1.0 / r
        nv = (d0 * inv_r, d1_v * inv_r, d2_v * inv_r)
        P0, P1, P2 = mom[b3], mom[b3 + 1], mom[b3 + 2]
        S0, S1, S2_v = spin[b3], spin[b3 + 1], spin[b3 + 2]
        P = (P0, P1, P2)
        Pn = P0 * nv[0] + P1 * nv[1] + P2 * nv[2]
        Sxn = (
            S1 * nv[2] - S2_v * nv[1],
            S2_v * nv[0] - S0 * nv[2],
            S0 * nv[1] - S1 * nv[0],
        )
        c_p = 1.5 / r2
        c_s = 3.0 / (r2 * r)
        for i in range(3):
            for j in range(3):
                dij = 1.0 if i == j else 0.0
                Ah[i][j] += c_p * (P[i] * nv[j] + P[j] * nv[i] - (dij - nv[i] * nv[j]) * Pn)
                Ah[i][j] += c_s * (Sxn[i] * nv[j] + Sxn[j] * nv[i])
        psi += m[b] / (2.0 * r)
    return Ah, psi


def puncture_terms(state, n, m, pos, mom, spin, AA, psibl):
    """Fill AA = Ahat_ij Ahat^ij and psi_BL at every grid point."""
    nx0, nx1, nx2 = state.nx
    s1 = state.str1
    s2 = state.str2
    xc0, xc1, xc2 = state.xc
    for k in range(nx2):
        zk = xc2[k]
        koff = k * s2
        for j in range(nx1):
            yj = xc1[j]
            joff = koff + j * s1
            for i in range(nx0):
                Ah, psi = bowen_york(n, m, pos, mom, spin, (xc0[i], yj, zk))
                s = 0.0
                for a in range(3):
                    row = Ah[a]
                    s += row[0] * row[0] + row[1] * row[1] + row[2] * row[2]
                p = joff + i
                AA[p] = s
                psibl[p] = psi


def lap2(state, f, p, ix):
    """Flat Laplacian in stretched coordinates, second order."""
    s1 = state.str1
    s2 = state.str2
    i, j, k = ix
    j1x, j1y, j1z = state.j1[0][i], state.j1[1][j], state.j1[2][k]
    j2x, j2y, j2z = state.j2[0][i], state.j2[1][j], state.j2[2][k]
    fp = f[p]
    return (
        j1x * j1x * (f[p + 1] - 2.0 * fp + f[p - 1])
        + j2x * 0.5 * (f[p + 1] - f[p - 1])
        + j1y * j1y * (f[p + s1] - 2.0 * fp + f[p - s1])
        + j2y * 0.5 * (f[p + s1] - f[p - s1])
        + j1z * j1z * (f[p + s2] - 2.0 * fp + f[p - s2])
        + j2z * 0.5 * (f[p + s2] - f[p - s2])
    )


def _scalar_ghost_tables(state):
    """Build cached layer tables for fast Robin/Dirichlet scalar ghost filling."""
    cached = getattr(state, "_scalar_ghost_cache", None)
    if cached is not None:
        return cached
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    sym0, sym1, sym2 = state.sym
    s1 = state.str1
    s2 = state.str2
    xc0, xc1, xc2 = state.xc
    layers = []
    for layer in range(ng - 1, -1, -1):
        entries = []
        for k in range(nx2):
            k_hit = (k == nx2 - 1 - layer) or (not sym2 and k == layer)
            koff = k * s2
            zk = xc2[k]
            jk = nx2 - ng - 1 if k >= nx2 - ng else (ng if (not sym2 and k < ng) else k)
            zjk = xc2[jk]
            for j in range(nx1):
                j_hit = (j == nx1 - 1 - layer) or (not sym1 and j == layer)
                joff = koff + j * s1
                yj = xc1[j]
                jj = nx1 - ng - 1 if j >= nx1 - ng else (ng if (not sym1 and j < ng) else j)
                yjj = xc1[jj]
                for i in range(nx0):
                    if not (k_hit or j_hit or i == nx0 - 1 - layer or (not sym0 and i == layer)):
                        continue
                    ji = nx0 - ng - 1 if i >= nx0 - ng else (ng if (not sym0 and i < ng) else i)
                    p = joff + i
                    q = ji + jj * s1 + jk * s2
                    r = xc0[i] * xc0[i] + yj * yj + zk * zk
                    rq = xc0[ji] * xc0[ji] + yjj * yjj + zjk * zjk
                    entries.append((p, q, math.sqrt(rq / r)))
        layers.append(tuple(entries))
    state._scalar_ghost_cache = tuple(layers)
    return state._scalar_ghost_cache


def scalar_ghosts(state, f, dirichlet=False, ghost_val=None):
    """Fill reflection, Robin/Dirichlet outer, and cartoon ghosts of scalar array f."""
    cartoon = state.cartoon
    for a in range(3):
        if not state.sym[a] or (cartoon and a == 1):
            continue
        for p, q in state._sym_pairs[a]:
            f[p] = f[q]

    layers = _scalar_ghost_tables(state)
    if dirichlet:
        if ghost_val is not None:
            for entries in layers:
                for p, _, _ in entries:
                    f[p] = ghost_val[p]
        else:
            for entries in layers:
                for p, _, _ in entries:
                    f[p] = 0.0
    else:
        for entries in layers:
            for p, q, sc in entries:
                f[p] = f[q] * sc

    if cartoon:
        stencil = state._ensure_cartoon_stencil()
        for p, row, w0, w1, w2, w3, w4, w5, _, _ in stencil:
            f[p] = (
                w0 * f[row]
                + w1 * f[row + 1]
                + w2 * f[row + 2]
                + w3 * f[row + 3]
                + w4 * f[row + 4]
                + w5 * f[row + 5]
            )


def _apply_J(state, v, out, AA, psibl, u, tmp, rho_m, drho_m, dirichlet=False, ghost_val=None):
    tmp[:] = v
    scalar_ghosts(state, tmp, dirichlet=dirichlet, ghost_val=ghost_val)
    npt = state.npt
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    s1 = state.str1
    s2 = state.str2
    j1x, j1y, j1z = state.j1
    j2x, j2y, j2z = state.j2
    out[:] = array("d", [0.0]) * npt
    has_matter = rho_m is not None
    for k in range(ng, nx2 - ng):
        koff = k * s2
        jz = j1z[k]
        jz2 = jz * jz
        j2zk = 0.5 * j2z[k]
        for j in range(ng, nx1 - ng):
            joff = koff + j * s1
            jy = j1y[j]
            jy2 = jy * jy
            j2yj = 0.5 * j2y[j]
            for i in range(ng, nx0 - ng):
                p = joff + i
                jx = j1x[i]
                tp = tmp[p]
                lp = (
                    jx * jx * (tmp[p + 1] - 2.0 * tp + tmp[p - 1])
                    + 0.5 * j2x[i] * (tmp[p + 1] - tmp[p - 1])
                    + jy2 * (tmp[p + s1] - 2.0 * tp + tmp[p - s1])
                    + j2yj * (tmp[p + s1] - tmp[p - s1])
                    + jz2 * (tmp[p + s2] - 2.0 * tp + tmp[p - s2])
                    + j2zk * (tmp[p + s2] - tmp[p - s2])
                )
                psi = psibl[p] + u[p]
                val = lp - 0.875 * AA[p] * (psi ** -8.0) * tp
                if has_matter:
                    p4 = psi ** 4.0
                    val += TWO_PI * (5.0 * p4 * rho_m[p] + p4 * psi * drho_m[p]) * tp
                out[p] = val


def _dotp(a, b):
    return sum(map(mul, a, b))


def solve_hamiltonian(state, AA, psibl, u, rho, drho, newton, maxit, tol):
    """Newton-BiCGSTAB solver for the puncture Hamiltonian constraint; returns max residual."""
    npt = state.npt
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    s1 = state.str1
    s2 = state.str2
    j1x, j1y, j1z = state.j1
    F = array("d", [0.0]) * npt
    r = array("d", [0.0]) * npt
    r0 = array("d", [0.0]) * npt
    pv = array("d", [0.0]) * npt
    v = array("d", [0.0]) * npt
    s = array("d", [0.0]) * npt
    t = array("d", [0.0]) * npt
    x = array("d", [0.0]) * npt
    tmp = array("d", [0.0]) * npt
    diag = array("d", [1.0]) * npt
    z = array("d", [0.0]) * npt
    y = array("d", [0.0]) * npt
    has_matter = rho is not None
    res = 0.0

    for _ in range(newton):
        scalar_ghosts(state, u)
        res = 0.0
        for p in range(npt):
            F[p] = 0.0
            diag[p] = 1.0
        for k in range(ng, nx2 - ng):
            koff = k * s2
            jz2 = j1z[k] * j1z[k]
            for j in range(ng, nx1 - ng):
                joff = koff + j * s1
                jy2 = j1y[j] * j1y[j]
                for i in range(ng, nx0 - ng):
                    p = joff + i
                    psi = psibl[p] + u[p]
                    fp = lap2(state, u, p, (i, j, k)) + 0.125 * AA[p] * (psi ** -7.0)
                    dd = -2.0 * (j1x[i] * j1x[i] + jy2 + jz2) - 0.875 * AA[p] * (psi ** -8.0)
                    if has_matter:
                        p4 = psi ** 4.0
                        fp += TWO_PI * p4 * psi * rho[p]
                        dd += TWO_PI * (5.0 * p4 * rho[p] + p4 * psi * drho[p])
                    F[p] = fp
                    diag[p] = dd
                    af = abs(fp)
                    if af > res:
                        res = af
        if res < tol:
            break
        for p in range(npt):
            x[p] = 0.0
            rp = -F[p]
            r[p] = rp
            r0[p] = rp
            pv[p] = 0.0
            v[p] = 0.0
        rho_b = 1.0
        alpha = 1.0
        omega = 1.0
        bnorm = math.sqrt(_dotp(r, r))
        for _ in range(maxit):
            rho1 = _dotp(r0, r)
            beta = (rho1 / rho_b) * (alpha / omega)
            for p in range(npt):
                pvp = r[p] + beta * (pv[p] - omega * v[p])
                pv[p] = pvp
                y[p] = pvp / diag[p]
            _apply_J(state, y, v, AA, psibl, u, tmp, rho, drho)
            alpha = rho1 / _dotp(r0, v)
            for p in range(npt):
                sp = r[p] - alpha * v[p]
                s[p] = sp
                z[p] = sp / diag[p]
            _apply_J(state, z, t, AA, psibl, u, tmp, rho, drho)
            tt = _dotp(t, t)
            omega = _dotp(t, s) / tt if tt > 0.0 else 0.0
            for p in range(npt):
                x[p] += alpha * y[p] + omega * z[p]
                r[p] = s[p] - omega * t[p]
            rho_b = rho1
            if math.sqrt(_dotp(r, r)) < 1e-10 * bnorm:
                break
        for p in range(npt):
            u[p] += x[p]
    scalar_ghosts(state, u)
    return res


def puncture_state(state, U, n, m, pos, mom, spin, u):
    """Fill BSSN metric state from psi = psi_BL + u and Bowen-York extrinsic curvature."""
    npt = state.npt
    nx0, nx1, nx2 = state.nx
    s1 = state.str1
    s2 = state.str2
    xc0, xc1, xc2 = state.xc
    for k in range(nx2):
        zk = xc2[k]
        koff = k * s2
        for j in range(nx1):
            yj = xc1[j]
            joff = koff + j * s1
            for i in range(nx0):
                p = joff + i
                Ah, psi = bowen_york(n, m, pos, mom, spin, (xc0[i], yj, zk))
                if u is not None:
                    psi += u[p]
                for v in range(NGRAV):
                    U[v * npt + p] = 0.0
                U[CHI * npt + p] = psi ** -4.0
                U[GXX * npt + p] = 1.0
                U[GYY * npt + p] = 1.0
                U[GZZ * npt + p] = 1.0
                psi_m6 = psi ** -6.0
                for ii in range(3):
                    for jj in range(ii, 3):
                        U[(AXX + S2[ii][jj]) * npt + p] = psi_m6 * Ah[ii][jj]
                U[ALPHA * npt + p] = psi ** -2.0


def matter_sources(state, U, R):
    """Evaluate matter and fluid sources into state.src on the current slice."""
    state.symmetry(U)
    state.src[:] = array("d", [0.0]) * (10 * state.npt)
    if state.nmat > 0 and state.matter_all_fn is not None:
        state.matter_all_fn(state, U, R, state.src)
    if state.hyd >= 0 and state.hydro_rhs_fn is not None:
        state.hydro_rhs_fn(state, U, R)


def drho(state, rho0, rho1, psibl, u, eps, out):
    """Finite-difference d rho / d psi from rho(psi) and rho(psi * (1 + eps))."""
    for p in range(state.npt):
        out[p] = (rho1[p] - rho0[p]) / ((psibl[p] + u[p]) * eps)


def scale_u(state, u, psibl, eps, out):
    """v = u (1 + eps) + psibl * eps so that psibl + v = (psibl + u)(1 + eps)."""
    one_p = 1.0 + eps
    for p in range(state.npt):
        out[p] = u[p] * one_p + psibl[p] * eps


def charged_field(state, U, n, q, pos, pi_index, base=None):
    """Write charged punctures' Coulomb field E^i = psi^-6 Et^i into Maxwell momenta Pi_A."""
    npt = state.npt
    nx0, nx1, nx2 = state.nx
    s1 = state.str1
    s2 = state.str2
    xc0, xc1, xc2 = state.xc
    sqrt4pi = math.sqrt(4.0 * PI)
    for k in range(nx2):
        zk = xc2[k]
        koff = k * s2
        for j in range(nx1):
            yj = xc1[j]
            joff = koff + j * s1
            for i in range(nx0):
                p = joff + i
                xi = xc0[i]
                Et0 = Et1 = Et2 = 0.0
                for b in range(n):
                    b3 = 3 * b
                    d0 = xi - pos[b3]
                    d1_v = yj - pos[b3 + 1]
                    d2_v = zk - pos[b3 + 2]
                    r2 = d0 * d0 + d1_v * d1_v + d2_v * d2_v
                    r = math.sqrt(r2)
                    if r < 1e-12:
                        continue
                    c = q[b] / (sqrt4pi * r2 * r)
                    Et0 += c * d0
                    Et1 += c * d1_v
                    Et2 += c * d2_v
                psi6 = U[CHI * npt + p] ** 1.5
                Et = (Et0, Et1, Et2)
                for a in range(3):
                    bv = base[a * npt + p] if base is not None else 0.0
                    U[(pi_index + a) * npt + p] = bv - psi6 * Et[a]


def _multipole_ghosts(state, rhs, ub):
    """Compute multipole expansion up to quadrupole for outer Dirichlet ghosts."""
    Q = 0.0
    D = [0.0, 0.0, 0.0]
    M = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    cartoon = state.cartoon
    axes = [a for a in range(3) if state.sym[a] and not (cartoon and a == 1)]
    ns = len(axes)
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    s1 = state.str1
    s2 = state.str2
    xc0, xc1, xc2 = state.xc
    j1x, j1y, j1z = state.j1
    j_range = (nx1 // 2,) if cartoon else range(ng, nx1 - ng)
    for k in range(ng, nx2 - ng):
        koff = k * s2
        zk = xc2[k]
        inv_jz = 1.0 / j1z[k]
        for j in j_range:
            joff = koff + j * s1
            yj = xc1[j]
            inv_jy = 1.0 / j1y[j]
            for i in range(ng, nx0 - ng):
                p = joff + i
                xi = xc0[i]
                dV = (1.0 / j1x[i]) * inv_jz * ((2.0 * PI * xi) if cartoon else inv_jy)
                w = rhs[p] * dV
                for im in range(1 << ns):
                    x = [xi, yj, zk]
                    for c in range(ns):
                        if im & (1 << c):
                            x[axes[c]] = -x[axes[c]]
                    if cartoon:
                        rho2 = x[0] * x[0]
                        Q += w
                        D[2] += w * x[2]
                        M[2][2] += w * (2.0 * x[2] * x[2] - rho2)
                        m00 = w * (0.5 * rho2 - x[2] * x[2])
                        M[0][0] += m00
                        M[1][1] += m00
                        continue
                    r2 = x[0] * x[0] + x[1] * x[1] + x[2] * x[2]
                    Q += w
                    for a in range(3):
                        D[a] += w * x[a]
                        for b in range(3):
                            M[a][b] += w * (3.0 * x[a] * x[b] - (r2 if a == b else 0.0))
    inv_4pi = -1.0 / (4.0 * PI)
    for k in range(nx2):
        zk = xc2[k]
        koff = k * s2
        for j in range(nx1):
            yj = xc1[j]
            joff = koff + j * s1
            for i in range(nx0):
                xi = xc0[i]
                x = (xi, yj, zk)
                r2 = xi * xi + yj * yj + zk * zk
                r = math.sqrt(r2)
                v = Q / r
                r3 = r2 * r
                r5 = r3 * r2
                for a in range(3):
                    v += D[a] * x[a] / r3
                for a in range(3):
                    for b in range(3):
                        v += 0.5 * M[a][b] * x[a] * x[b] / r5
                ub[joff + i] = v * inv_4pi


def poisson(state, rhs, u, maxit, multipole=False):
    """Solve flat Poisson equation lap u = rhs on interior points by Jacobi-BiCGSTAB."""
    npt = state.npt
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    s1 = state.str1
    s2 = state.str2
    j1x, j1y, j1z = state.j1
    ub = None
    dirichlet = bool(multipole)
    if dirichlet:
        ub = array("d", [0.0]) * npt
        _multipole_ghosts(state, rhs, ub)
    r = array("d", [0.0]) * npt
    r0 = array("d", [0.0]) * npt
    pv = array("d", [0.0]) * npt
    v = array("d", [0.0]) * npt
    s = array("d", [0.0]) * npt
    t = array("d", [0.0]) * npt
    y = array("d", [0.0]) * npt
    z = array("d", [0.0]) * npt
    diag = array("d", [1.0]) * npt
    tmp = array("d", [0.0]) * npt
    zero = array("d", [0.0]) * npt
    one = array("d", [1.0]) * npt

    scalar_ghosts(state, u, dirichlet=dirichlet, ghost_val=ub)
    for k in range(ng, nx2 - ng):
        koff = k * s2
        jz2 = j1z[k] * j1z[k]
        for j in range(ng, nx1 - ng):
            joff = koff + j * s1
            jy2 = j1y[j] * j1y[j]
            for i in range(ng, nx0 - ng):
                p = joff + i
                diag[p] = -2.0 * (j1x[i] * j1x[i] + jy2 + jz2)
                r[p] = rhs[p] - lap2(state, u, p, (i, j, k))
    r0[:] = r
    rho_b = 1.0
    alpha = 1.0
    omega = 1.0
    bnorm = math.sqrt(_dotp(r, r)) + 1e-300
    for _ in range(maxit):
        rho1 = _dotp(r0, r)
        beta = (rho1 / rho_b) * (alpha / omega)
        for p in range(npt):
            pvp = r[p] + beta * (pv[p] - omega * v[p])
            pv[p] = pvp
            y[p] = pvp / diag[p]
        _apply_J(state, y, v, zero, one, zero, tmp, None, None, dirichlet=dirichlet, ghost_val=None)
        alpha = rho1 / _dotp(r0, v)
        for p in range(npt):
            sp = r[p] - alpha * v[p]
            s[p] = sp
            z[p] = sp / diag[p]
        _apply_J(state, z, t, zero, one, zero, tmp, None, None, dirichlet=dirichlet, ghost_val=None)
        tt = _dotp(t, t)
        omega = _dotp(t, s) / tt if tt > 0.0 else 0.0
        for p in range(npt):
            u[p] += alpha * y[p] + omega * z[p]
            r[p] = s[p] - omega * t[p]
        rho_b = rho1
        if math.sqrt(_dotp(r, r)) < 1e-12 * bnorm:
            break
    scalar_ghosts(state, u, dirichlet=dirichlet, ghost_val=ub)
    res = 0.0
    for k in range(ng, nx2 - ng):
        koff = k * s2
        for j in range(ng, nx1 - ng):
            joff = koff + j * s1
            for i in range(ng, nx0 - ng):
                p = joff + i
                e = abs(lap2(state, u, p, (i, j, k)) - rhs[p])
                if e > res:
                    res = e
    return res


def gradient(state, f, gx, gy, gz):
    """Gradient of grid scalar f: fourth-order inside, second-order one-sided at faces."""
    nx0, nx1, nx2 = state.nx
    s1 = state.str1
    s2 = state.str2
    j1x, j1y, j1z = state.j1
    for k in range(nx2):
        koff = k * s2
        jk = j1z[k]
        mk = 0 if 2 <= k <= nx2 - 3 else (1 if 1 <= k <= nx2 - 2 else (2 if k >= 2 else 3))
        for j in range(nx1):
            joff = koff + j * s1
            jj = j1y[j]
            mj = 0 if 2 <= j <= nx1 - 3 else (1 if 1 <= j <= nx1 - 2 else (2 if j >= 2 else 3))
            for i in range(nx0):
                p = joff + i
                if 2 <= i <= nx0 - 3:
                    dx = d1(f, p, 1)
                elif 1 <= i <= nx0 - 2:
                    dx = 0.5 * (f[p + 1] - f[p - 1])
                elif i >= 2:
                    dx = 0.5 * (3.0 * f[p] - 4.0 * f[p - 1] + f[p - 2])
                else:
                    dx = -0.5 * (3.0 * f[p] - 4.0 * f[p + 1] + f[p + 2])
                if mj == 0:
                    dy = d1(f, p, s1)
                elif mj == 1:
                    dy = 0.5 * (f[p + s1] - f[p - s1])
                elif mj == 2:
                    dy = 0.5 * (3.0 * f[p] - 4.0 * f[p - s1] + f[p - 2 * s1])
                else:
                    dy = -0.5 * (3.0 * f[p] - 4.0 * f[p + s1] + f[p + 2 * s1])
                if mk == 0:
                    dz = d1(f, p, s2)
                elif mk == 1:
                    dz = 0.5 * (f[p + s2] - f[p - s2])
                elif mk == 2:
                    dz = 0.5 * (3.0 * f[p] - 4.0 * f[p - s2] + f[p - 2 * s2])
                else:
                    dz = -0.5 * (3.0 * f[p] - 4.0 * f[p + s2] + f[p + 2 * s2])
                gx[p] = j1x[i] * dx
                gy[p] = jj * dy
                gz[p] = jk * dz
