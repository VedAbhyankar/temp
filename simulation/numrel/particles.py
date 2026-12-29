"""Point bodies: each a mass m and a charge q, moving by Hamilton's equations of its action
    S = -m int dtau + q int A_mu dx^mu
in the 3+1 split (with temporal or Lorenz gauge):
    H = alpha E - beta^i pi_i,   pi_i = p_i - q A_i,   E = sqrt(m^2 + gamma^ij pi_i pi_j),
    dx^i/dt = alpha gamma^ij pi_j / E - beta^i,
    dpi_i/dt = -E d_i alpha + pi_k d_i beta^k - (alpha / 2E) d_i gamma^jk pi_j pi_k
               + q alpha (E_i + eps_ijk V^j B^k).

The bodies deposit current J^mu and dust stress-energy onto the grid with a smooth compact kernel
delta = (1 - r^2/R^2)^3 / (4 pi R^3 16/315) of coordinate radius R, and gather forces with the same weights so the
pair is adjoint.
"""

from array import array
import math

from simulation.numrel.bssn_core import (
    ALPHA,
    BETAX,
    CHI,
    GXX,
    PI,
    S2,
    deriv1,
    frac_index,
    invert_sym,
)


def set_potential_index(state, at):
    """Bind the grid variable index `at` of the scalar gauge potential A_t on a BSSN `state`."""
    state.atidx = int(at)


def set_particles(state, n, ps, q, m, r, aidx, ext, vidx):
    """Attach `n` point bodies (phase array `ps`, charges `q`, masses `m`, kernel radii `r`) and hooks to `state`."""
    state.np = int(n)
    state.ps = ps
    state.pstage = ps
    state.pq = q
    state.pm = m
    state.pr = r
    state.aidx = tuple(int(v) for v in aidx)
    state.ext = ext
    state.vidx = tuple(int(v) for v in vidx)
    state.particles_deposit_fn = particles_deposit if state.np > 0 else None
    state.particles_rhs_fn = particles_rhs if state.np > 0 else None


def interp_ag(state, g, pv, xin, offset=0):
    """Value and gradient of grid array `g` (at base `offset`, parity of grid variable `pv`) at point `xin`."""
    nx = state.nx
    sym = state.sym
    cartoon = state.cartoon
    par = state.parity
    s1 = state.str1
    s2 = state.str2
    x = [xin[0], xin[1], xin[2]]
    refl = [0, 0, 0]
    for a in range(3):
        if sym[a] and not (cartoon and a == 1) and x[a] < 0.0:
            x[a] = -x[a]
            refl[a] = 1
    base = [0, 0, 0]
    np_ = [4, 4, 4]
    w = [None, None, None]
    dw = [None, None, None]
    for a in range(3):
        fi = frac_index(state, a, x[a])
        dfi = (frac_index(state, a, x[a] + 1e-6) - frac_index(state, a, x[a] - 1e-6)) / 2e-6
        r = int(math.floor(fi + 0.5))
        if abs(fi - r) < 1e-9 and 2 <= r <= nx[a] - 3:
            np_[a] = 5
            base[a] = r - 2
            w[a] = (0.0, 0.0, 1.0, 0.0, 0.0)
            dw[a] = (dfi / 12.0, -8.0 * dfi / 12.0, 0.0, 8.0 * dfi / 12.0, -dfi / 12.0)
            continue
        b = int(math.floor(fi)) - 1
        if b < 0:
            b = 0
        if b > nx[a] - 4:
            b = nx[a] - 4
        base[a] = b
        np_[a] = 4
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
    s = sx = sy = sz = 0.0
    b0, b1, b2 = base
    for k in range(np_[2]):
        wk = w[2][k]
        dwk = dw[2][k]
        koff = offset + (b2 + k) * s2 + b0
        for j in range(np_[1]):
            wj = w[1][j]
            dwj = dw[1][j]
            row = koff + (b1 + j) * s1
            wjk = wj * wk
            dwj_wk = dwj * wk
            wj_dwk = wj * dwk
            for i in range(np_[0]):
                fv = g[row + i]
                wi = w[0][i]
                s += wi * wjk * fv
                sx += dw[0][i] * wjk * fv
                sy += wi * dwj_wk * fv
                sz += wi * wj_dwk * fv
    sgn = 1
    for a in range(3):
        if refl[a]:
            sgn *= par[pv * 3 + a]
    gr = [sx, sy, sz]
    for a in range(3):
        if refl[a]:
            gr[a] = -gr[a]
    return sgn * s, (sgn * gr[0], sgn * gr[1], sgn * gr[2])


def interp_vg(state, U, v, xin):
    """Value and gradient of grid variable v at point xin."""
    return interp_ag(state, U, v, xin, offset=v * state.npt)


def metric_at(state, U, x):
    """Metric and its gradient at point x: (alpha, dal, beta, dbe, gamma^ij, d_k gamma^ij)."""
    al, dal = interp_vg(state, U, ALPHA, x)
    be = [0.0, 0.0, 0.0]
    dbe = [None, None, None]
    for i in range(3):
        be[i], dbe[i] = interp_vg(state, U, BETAX + i, x)
    chi, dchi = interp_vg(state, U, CHI, x)
    if chi < state.chi_floor:
        chi = state.chi_floor
    gt = [0.0] * 6
    dgt = [None] * 6
    for a in range(6):
        gt[a], dgt[a] = interp_vg(state, U, GXX + a, x)
    gtu, _ = invert_sym(gt)
    gu = [[chi * gtu[i][j] for j in range(3)] for i in range(3)]
    dgu = [[[0.0] * 3 for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            for k in range(3):
                dgtu = 0.0
                for a in range(3):
                    for b in range(3):
                        dgtu -= gtu[i][a] * gtu[j][b] * dgt[S2[a][b]][k]
                dgu[i][j][k] = dchi[k] * gtu[i][j] + chi * dgtu
    return al, dal, tuple(be), dbe, gu, dgu


def body_velocity(state, U, ps, b):
    """Return (vel, pi, E) for body b from state ps."""
    x = (ps[6 * b], ps[6 * b + 1], ps[6 * b + 2])
    al, _, be, _, gu, _ = metric_at(state, U, x)
    pi = (ps[6 * b + 3], ps[6 * b + 4], ps[6 * b + 5])
    pm = state.pm[b]
    e2 = pm * pm + sum(gu[i][j] * pi[i] * pi[j] for i in range(3) for j in range(3))
    E = math.sqrt(e2)
    vel = [
        -be[i] + al * (gu[i][0] * pi[0] + gu[i][1] * pi[1] + gu[i][2] * pi[2]) / E
        for i in range(3)
    ]
    return vel, pi, E


def kernel(r, R):
    """Compact kernel weight at coordinate distance r."""
    if r >= R:
        return 0.0
    u = 1.0 - (r * r) / (R * R)
    return u * u * u / (4.0 * PI * R * R * R * 16.0 / 315.0)


def support(state, a, c, R):
    """Interior index range [lo, hi] of the kernel support along axis a."""
    f0 = frac_index(state, a, c - R)
    f1 = frac_index(state, a, c + R)
    lo = int(math.floor(f0))
    hi = int(math.ceil(f1))
    ng = state.ng
    if lo < ng:
        lo = ng
    if hi > state.nx[a] - ng - 1:
        hi = state.nx[a] - ng - 1
    return lo, hi


def kernel_weight(state, X, R, i, j, k):
    """Return (w, dl) where w = delta(r) dV at grid point (i, j, k)."""
    xg0 = state.xc[0][i]
    xg1 = state.xc[1][j]
    xg2 = state.xc[2][k]
    if state.cartoon:
        r = math.hypot(xg0, xg2 - X[2])
    else:
        dx = xg0 - X[0]
        dy = xg1 - X[1]
        dz = xg2 - X[2]
        r = math.sqrt(dx * dx + dy * dy + dz * dz)
    dl = kernel(r, R)
    if dl == 0.0:
        return 0.0, 0.0
    dV = 1.0 / (state.j1[0][i] * state.j1[2][k])
    dV *= (2.0 * PI * xg0) if state.cartoon else (1.0 / state.j1[1][j])
    return dl * dV, dl


def support_box(state, X, R):
    """Return (lo, hi) index bounds for body at X with radius R."""
    lo = [0, 0, 0]
    hi = [0, 0, 0]
    for a in range(3):
        lo[a], hi[a] = support(state, a, X[a], R)
    if state.cartoon:
        lo[1] = hi[1] = state.nx[1] // 2
        lo[0], hi[0] = support(state, 0, 0.0, R)
    return lo, hi


def kernel_sum(state, X, R):
    """Discrete integral of the kernel weights on the grid."""
    lo, hi = support_box(state, X, R)
    s = 0.0
    for k in range(lo[2], hi[2] + 1):
        for j in range(lo[1], hi[1] + 1):
            for i in range(lo[0], hi[0] + 1):
                w, _ = kernel_weight(state, X, R, i, j, k)
                s += w
    return s


def particles_deposit(state, U, ps):
    """Deposit current J^mu into state.ext and dust stress-energy into state.src."""
    npt = state.npt
    if state.ext is not None:
        state.ext[:] = array("d", [0.0]) * (4 * npt)
    s1 = state.str1
    s2 = state.str2
    floor = state.chi_floor
    ext = state.ext
    src = state.src
    grav_on = state.grav_on
    for b in range(state.np):
        vel, pi, E = body_velocity(state, U, ps, b)
        xb = (ps[6 * b], ps[6 * b + 1], ps[6 * b + 2])
        R = state.pr[b]
        norm = kernel_sum(state, xb, R)
        if norm <= 0.0:
            continue
        inv_norm = 1.0 / norm
        qb = state.pq[b]
        lo, hi = support_box(state, xb, R)
        for k in range(lo[2], hi[2] + 1):
            koff = k * s2
            for j in range(lo[1], hi[1] + 1):
                joff = koff + j * s1
                for i in range(lo[0], hi[0] + 1):
                    w, dl = kernel_weight(state, xb, R, i, j, k)
                    if w == 0.0:
                        continue
                    dl *= inv_norm
                    p = joff + i
                    chi = U[CHI * npt + p]
                    if chi < floor:
                        chi = floor
                    gt = (
                        U[GXX * npt + p],
                        U[(GXX + 1) * npt + p],
                        U[(GXX + 2) * npt + p],
                        U[(GXX + 3) * npt + p],
                        U[(GXX + 4) * npt + p],
                        U[(GXX + 5) * npt + p],
                    )
                    _, det = invert_sym(gt)
                    sg = math.sqrt(det) * (chi ** -1.5)
                    al = U[ALPHA * npt + p]
                    if ext is not None:
                        c = qb * dl / (al * sg)
                        ext[p] += c
                        ext[npt + p] += c * vel[0]
                        ext[2 * npt + p] += c * vel[1]
                        ext[3 * npt + p] += c * vel[2]
                    if grav_on and src is not None:
                        dlsg = dl / sg
                        src[p] += E * dlsg
                        src[npt + p] += pi[0] * dlsg
                        src[2 * npt + p] += pi[1] * dlsg
                        src[3 * npt + p] += pi[2] * dlsg
                        for a in range(3):
                            for c in range(a, 3):
                                src[(4 + S2[a][c]) * npt + p] += (pi[a] * pi[c] / E) * dlsg


def gather_force(state, U, ps, b, pi, E):
    """Gather the gravitational and Lorentz force on body b using the deposit kernel weights."""
    X = (ps[6 * b], ps[6 * b + 1], ps[6 * b + 2])
    R = state.pr[b]
    sw = 0.0
    f0 = f1 = f2 = 0.0
    lo, hi = support_box(state, X, R)
    npt = state.npt
    s1 = state.str1
    s2 = state.str2
    floor = state.chi_floor
    qb = state.pq[b]
    aidx = state.aidx
    vidx = state.vidx
    atidx = state.atidx
    vel_arr = state.vel
    em = qb != 0.0 and aidx[0] >= 0 and vel_arr is not None

    for k in range(lo[2], hi[2] + 1):
        koff = k * s2
        for j in range(lo[1], hi[1] + 1):
            joff = koff + j * s1
            for i in range(lo[0], hi[0] + 1):
                w, _ = kernel_weight(state, X, R, i, j, k)
                if w == 0.0:
                    continue
                ix = (i, j, k)
                p = joff + i
                chi = U[CHI * npt + p]
                if chi < floor:
                    chi = floor
                gt = (
                    U[GXX * npt + p],
                    U[(GXX + 1) * npt + p],
                    U[(GXX + 2) * npt + p],
                    U[(GXX + 3) * npt + p],
                    U[(GXX + 4) * npt + p],
                    U[(GXX + 5) * npt + p],
                )
                gtu, det = invert_sym(gt)
                dchi = deriv1(state, U, CHI * npt, p, ix)
                dgt = [deriv1(state, U, (GXX + a) * npt, p, ix) for a in range(6)]
                dal = deriv1(state, U, ALPHA * npt, p, ix)
                dbe = [deriv1(state, U, (BETAX + a) * npt, p, ix) for a in range(3)]
                al = U[ALPHA * npt + p]
                be = (U[BETAX * npt + p], U[(BETAX + 1) * npt + p], U[(BETAX + 2) * npt + p])
                gu = [[chi * gtu[a][c] for c in range(3)] for a in range(3)]
                fg = [0.0, 0.0, 0.0]
                for a in range(3):
                    val = -E * dal[a] + pi[0] * dbe[0][a] + pi[1] * dbe[1][a] + pi[2] * dbe[2][a]
                    for c in range(3):
                        for d in range(3):
                            dgtu = 0.0
                            for e in range(3):
                                for h in range(3):
                                    dgtu -= gtu[c][e] * gtu[d][h] * dgt[S2[e][h]][a]
                            dgu = dchi[a] * gtu[c][d] + chi * dgtu
                            val -= al / (2.0 * E) * dgu * pi[c] * pi[d]
                    fg[a] = val
                if em:
                    gA = [deriv1(state, U, aidx[c] * npt, p, ix) for c in range(3)]
                    gAt = deriv1(state, U, atidx * npt, p, ix) if atidx >= 0 else (0.0, 0.0, 0.0)
                    sg = math.sqrt(det) * (chi ** -1.5)
                    F = [[gA[c][a] - gA[a][c] for c in range(3)] for a in range(3)]
                    Ei = [
                        (gAt[a] - vel_arr[vidx[a] * npt + p] - (F[a][0] * be[0] + F[a][1] * be[1] + F[a][2] * be[2])) / al
                        for a in range(3)
                    ]
                    Bu = (F[1][2] / sg, F[2][0] / sg, F[0][1] / sg)
                    V = [(gu[a][0] * pi[0] + gu[a][1] * pi[1] + gu[a][2] * pi[2]) / E for a in range(3)]
                    VxB = (
                        sg * (V[1] * Bu[2] - V[2] * Bu[1]),
                        sg * (V[2] * Bu[0] - V[0] * Bu[2]),
                        sg * (V[0] * Bu[1] - V[1] * Bu[0]),
                    )
                    for a in range(3):
                        fg[a] += qb * al * (Ei[a] + VxB[a])
                f0 += w * fg[0]
                f1 += w * fg[1]
                f2 += w * fg[2]
                sw += w
    if sw > 0.0:
        force = [f0 / sw, f1 / sw, f2 / sw]
    else:
        force = [0.0, 0.0, 0.0]
    if state.cartoon:
        force[0] = 0.0
        force[1] = 0.0
    return force


def particles_rhs(state, U, ps, dps):
    """Compute (dx/dt, dpi/dt) for all point bodies."""
    cartoon = state.cartoon
    for b in range(state.np):
        vel, pi, E = body_velocity(state, U, ps, b)
        force = gather_force(state, U, ps, b, pi, E)
        for i in range(3):
            if cartoon and i < 2:
                dps[6 * b + i] = 0.0
                dps[6 * b + 3 + i] = 0.0
            else:
                dps[6 * b + i] = vel[i]
                dps[6 * b + 3 + i] = force[i]


def field_at(state, U, x0, y0, z0):
    """Return [E_x, E_y, E_z, B^x, B^y, B^z, A_x, A_y, A_z] at (x0, y0, z0)."""
    out = [0.0] * 9
    if state.aidx[0] < 0 or state.vel is None:
        return out
    x = (x0, y0, z0)
    al, _, _, _, _, _ = metric_at(state, U, x)
    A = [0.0, 0.0, 0.0]
    gA = [None, None, None]
    vA = [0.0, 0.0, 0.0]
    for j in range(3):
        A[j], gA[j] = interp_vg(state, U, state.aidx[j], x)
        vA[j], _ = interp_ag(state, state.vel, state.aidx[j], x, offset=state.vidx[j] * state.npt)
    if state.atidx >= 0:
        _, gAt = interp_vg(state, U, state.atidx, x)
    else:
        gAt = (0.0, 0.0, 0.0)
    for i in range(3):
        out[i] = (gAt[i] - vA[i]) / al
        out[6 + i] = A[i]
    out[3] = gA[2][1] - gA[1][2]
    out[4] = gA[0][2] - gA[2][0]
    out[5] = gA[1][0] - gA[0][1]
    return out


def body_rates(state, U, R):
    """Return (dx/dt, dpi/dt) for all bodies on the current slice."""
    state.symmetry(U)
    state.pstage = state.ps
    state.rhs(U, R, 0)
    out = [0.0] * (6 * state.np)
    particles_rhs(state, U, state.ps, out)
    return out
