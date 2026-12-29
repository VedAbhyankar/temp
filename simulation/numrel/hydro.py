"""A perfect fluid on the evolving geometry: relativistic hydrodynamics in flux-conservative form.

The fluid is its stress-energy T^mu^nu = rho h u^mu u^nu + p g^mu^nu and its rest-mass current rho u^mu; the
equations are their conservation, nabla_mu T^mu^nu = 0 and nabla_mu (rho u^mu) = 0, written in the 3+1 split as
(Banyuls, Font, Ibanez, Marti & Miralles 1997; Font 2008, Living Rev. Relativity 11, 7, section 2.2)
    d_t (sqrt(gamma) U) + d_i (sqrt(gamma) F^i) = sqrt(gamma) Sigma,
U = (D, S_j, tau) = (rho W, rho h W^2 v_j, rho h W^2 - p - D),
F^i = U (alpha v^i - beta^i) + (0, alpha p delta^i_j, alpha p v^i),
Sigma_D = 0,
Sigma_Sj = (1/2) alpha S^ik d_j gamma_ik + S_i d_j beta^i - (tau + D) d_j alpha,
Sigma_tau = alpha S^ij K_ij - S^j d_j alpha.

Equation of state: the ideal gas p = (Gamma - 1) rho eps (a polytrope p = K rho^Gamma as its isentropic case).
Discretization: finite volumes with monotonized-central slope limiter (van Leer 1977) and HLLE fluxes
(Harten, Lax & van Leer 1983; Einfeldt 1988). Conserved to primitive recovery uses Newton's method on pressure.
"""

from array import array
import math

from simulation.numrel.bssn_core import (
    ALPHA,
    AXX,
    BETAX,
    CHI,
    GXX,
    S2,
    TRK,
    deriv1,
    invert_sym,
)


def set_fluid(state, hyd, gam, rho_atm, k_atm):
    """Configure fluid parameters and buffers on BSSNState."""
    state.hyd = int(hyd)
    state.gam = float(gam)
    state.rho_atm = float(rho_atm)
    state.k_atm = float(k_atm)
    if state.hyd >= 0:
        if state.prim is None or len(state.prim) != 6 * state.npt:
            state.prim = array("d", [0.0]) * (6 * state.npt)
        if state.flx is None or len(state.flx) != 5 * state.npt:
            state.flx = array("d", [0.0]) * (5 * state.npt)
        state.hydro_rhs_fn = hydro_rhs
    else:
        state.hydro_rhs_fn = None


def metric_here(state, U, p):
    """Return (alpha, beta, gamma_down, gamma_up, sqrt_gamma) at grid point p."""
    npt = state.npt
    chi = U[CHI * npt + p]
    if chi < state.chi_floor:
        chi = state.chi_floor
    gt = (
        U[GXX * npt + p],
        U[(GXX + 1) * npt + p],
        U[(GXX + 2) * npt + p],
        U[(GXX + 3) * npt + p],
        U[(GXX + 4) * npt + p],
        U[(GXX + 5) * npt + p],
    )
    gtu, det = invert_sym(gt)
    inv_chi = 1.0 / chi
    gd = (
        (gt[0] * inv_chi, gt[1] * inv_chi, gt[2] * inv_chi),
        (gt[1] * inv_chi, gt[3] * inv_chi, gt[4] * inv_chi),
        (gt[2] * inv_chi, gt[4] * inv_chi, gt[5] * inv_chi),
    )
    gu = (
        (chi * gtu[0][0], chi * gtu[0][1], chi * gtu[0][2]),
        (chi * gtu[1][0], chi * gtu[1][1], chi * gtu[1][2]),
        (chi * gtu[2][0], chi * gtu[2][1], chi * gtu[2][2]),
    )
    al = U[ALPHA * npt + p]
    be = (U[BETAX * npt + p], U[(BETAX + 1) * npt + p], U[(BETAX + 2) * npt + p])
    sg = math.sqrt(det) * (chi ** -1.5)
    return al, be, gd, gu, sg


def atmosphere(state, U, p, sg):
    """Reset cell p to the static atmosphere and write its primitives into state.prim."""
    npt = state.npt
    hyd = state.hyd
    rho = state.rho_atm
    gam = state.gam
    P = state.k_atm * (rho ** gam)
    eps = P / ((gam - 1.0) * rho)
    U[hyd * npt + p] = sg * rho
    U[(hyd + 1) * npt + p] = 0.0
    U[(hyd + 2) * npt + p] = 0.0
    U[(hyd + 3) * npt + p] = 0.0
    U[(hyd + 4) * npt + p] = sg * rho * eps
    prim = state.prim
    prim[p] = rho
    prim[npt + p] = 0.0
    prim[2 * npt + p] = 0.0
    prim[3 * npt + p] = 0.0
    prim[4 * npt + p] = P
    prim[5 * npt + p] = eps


def hydro_prims(state, U):
    """Recover primitive variables (rho, vx, vy, vz, p, eps) at every grid point."""
    npt = state.npt
    hyd = state.hyd
    gam = state.gam
    gam_m1 = gam - 1.0
    rho_atm = state.rho_atm
    rho_cut = rho_atm * 1.0001
    prim = state.prim
    o_d = hyd * npt
    o_sx = (hyd + 1) * npt
    o_sy = (hyd + 2) * npt
    o_sz = (hyd + 3) * npt
    o_tau = (hyd + 4) * npt
    p_vx = npt
    p_vy = 2 * npt
    p_vz = 3 * npt
    p_P = 4 * npt
    p_eps = 5 * npt
    for p in range(npt):
        _, _, _, gu, sg = metric_here(state, U, p)
        inv_sg = 1.0 / sg
        D = U[o_d + p] * inv_sg
        tau = U[o_tau + p] * inv_sg
        if not (D > rho_cut) or not (tau > 0.0):
            atmosphere(state, U, p, sg)
            continue
        S0 = U[o_sx + p] * inv_sg
        S1 = U[o_sy + p] * inv_sg
        S2_v = U[o_sz + p] * inv_sg
        gu0, gu1, gu2 = gu
        S2_norm = (
            S0 * (gu0[0] * S0 + gu0[1] * S1 + gu0[2] * S2_v)
            + S1 * (gu1[0] * S0 + gu1[1] * S1 + gu1[2] * S2_v)
            + S2_v * (gu2[0] * S0 + gu2[1] * S1 + gu2[2] * S2_v)
        )
        pmin = math.sqrt(S2_norm) - tau - D
        if pmin < 0.0:
            pmin = 0.0
        P = prim[p_P + p]
        if not (P > pmin):
            P = max(pmin * 1.000001, gam_m1 * tau)
        rho = D
        W = 1.0
        eps = 0.0
        ok = False
        for _ in range(60):
            Q = tau + D + P
            v2 = S2_norm / (Q * Q)
            if v2 >= 1.0:
                v2 = 1.0 - 1e-12
            W = 1.0 / math.sqrt(1.0 - v2)
            rho = D / W
            eps = (tau + D * (1.0 - W) + P * (1.0 - W * W)) / (D * W)
            h = 1.0 + eps + P / rho
            cs2 = gam * P / (rho * h)
            f = gam_m1 * rho * eps - P
            df = v2 * cs2 - 1.0
            Pn = P - f / df
            if Pn <= pmin:
                Pn = 0.5 * (P + pmin)
            if abs(Pn - P) <= 1e-13 * (P + 1e-300):
                P = Pn
                ok = True
                break
            P = Pn
        if not ok or not (eps > 0.0) or not (rho > rho_atm):
            atmosphere(state, U, p, sg)
            continue
        inv_Q = 1.0 / (tau + D + P)
        prim[p] = rho
        prim[p_vx + p] = (gu0[0] * S0 + gu0[1] * S1 + gu0[2] * S2_v) * inv_Q
        prim[p_vy + p] = (gu1[0] * S0 + gu1[1] * S1 + gu1[2] * S2_v) * inv_Q
        prim[p_vz + p] = (gu2[0] * S0 + gu2[1] * S1 + gu2[2] * S2_v) * inv_Q
        prim[p_P + p] = P
        prim[p_eps + p] = eps


def mc(a, b, c):
    """Monotonized-central slope limiter of (b - a, c - b)."""
    l = b - a
    r = c - b
    if l * r <= 0.0:
        return 0.0
    s = 0.5 * (l + r)
    m = 2.0 * (abs(l) if abs(l) < abs(r) else abs(r))
    mag = abs(s) if abs(s) < m else m
    return mag if s > 0.0 else -mag


def face_state(gam, pr, a, al, be, gd, gu):
    """Undensitized conserved state U5, flux F5 along axis a, and characteristic speeds (lp, lm)."""
    rho, v0, v1, v2_c, P = pr
    v = (v0, v1, v2_c)
    vd0 = gd[0][0] * v0 + gd[0][1] * v1 + gd[0][2] * v2_c
    vd1 = gd[1][0] * v0 + gd[1][1] * v1 + gd[1][2] * v2_c
    vd2 = gd[2][0] * v0 + gd[2][1] * v1 + gd[2][2] * v2_c
    v2 = vd0 * v0 + vd1 * v1 + vd2 * v2_c
    if v2 >= 1.0:
        v2 = 1.0 - 1e-12
    W = 1.0 / math.sqrt(1.0 - v2)
    eps = P / ((gam - 1.0) * rho)
    h = 1.0 + eps + P / rho
    D = rho * W
    rhW2 = rho * h * W * W
    U5 = (D, rhW2 * vd0, rhW2 * vd1, rhW2 * vd2, rhW2 - P - D)
    va = v[a]
    tv = al * va - be[a]
    F5 = [U5[0] * tv, U5[1] * tv, U5[2] * tv, U5[3] * tv, U5[4] * tv]
    F5[1 + a] += al * P
    F5[4] += al * P * va
    cs2 = gam * P / (rho * h)
    disc = cs2 * (1.0 - v2) * (gu[a][a] * (1.0 - v2 * cs2) - va * va * (1.0 - cs2))
    if disc < 0.0:
        disc = 0.0
    den = 1.0 - v2 * cs2
    sq = math.sqrt(disc)
    lp = al / den * (va * (1.0 - cs2) + sq) - be[a]
    lm = al / den * (va * (1.0 - cs2) - sq) - be[a]
    return U5, F5, lp, lm


def hydro_rhs(state, U, R):
    """Compute fluid fluxes and geometric sources at interior points, and add stress-energy to state.src."""
    hydro_prims(state, U)
    npt = state.npt
    hyd = state.hyd
    gam = state.gam
    nx0, nx1, nx2 = state.nx
    ng = state.ng
    s1 = state.str1
    s2 = state.str2
    cartoon = state.cartoon
    prim = state.prim
    flx = state.flx
    j_int_range = (nx1 // 2,) if cartoon else range(ng, nx1 - ng)

    for k in range(ng, nx2 - ng):
        koff = k * s2
        for j in range(ng, nx1 - ng):
            joff = koff + j * s1
            for i in range(ng, nx0 - ng):
                p = joff + i
                for c in range(5):
                    R[(hyd + c) * npt + p] = 0.0

    for a in range(3):
        st = state.str[a]
        st2 = 2 * st
        i_lo = ng - 1 if a == 0 else ng
        i_hi = nx0 - ng
        if cartoon:
            if a == 1:
                j_lo, j_hi = nx1 // 2 - 1, nx1 // 2 + 1
            else:
                j_lo, j_hi = nx1 // 2, nx1 // 2 + 1
        else:
            j_lo = ng - 1 if a == 1 else ng
            j_hi = nx1 - ng
        k_lo = ng - 1 if a == 2 else ng
        k_hi = nx2 - ng

        for k in range(k_lo, k_hi):
            koff = k * s2
            for j in range(j_lo, j_hi):
                joff = koff + j * s1
                for i in range(i_lo, i_hi):
                    p = joff + i
                    prL = [0.0] * 5
                    prR = [0.0] * 5
                    for c in range(5):
                        off = c * npt
                        q = off + p
                        fp = prim[q]
                        fps = prim[q + st]
                        prL[c] = fp + 0.5 * mc(prim[q - st], fp, fps)
                        prR[c] = fps - 0.5 * mc(fp, fps, prim[q + st2])
                    al0, be0, gd0, gu0, sg0 = metric_here(state, U, p)
                    al1, be1, gd1, gu1, sg1 = metric_here(state, U, p + st)
                    al = 0.5 * (al0 + al1)
                    sg = 0.5 * (sg0 + sg1)
                    be = (0.5 * (be0[0] + be1[0]), 0.5 * (be0[1] + be1[1]), 0.5 * (be0[2] + be1[2]))
                    gd = tuple(
                        tuple(0.5 * (gd0[ii][jj] + gd1[ii][jj]) for jj in range(3)) for ii in range(3)
                    )
                    gu = tuple(
                        tuple(0.5 * (gu0[ii][jj] + gu1[ii][jj]) for jj in range(3)) for ii in range(3)
                    )
                    for side, pr in ((0, prL), (1, prR)):
                        v0, v1, v2_c = pr[1], pr[2], pr[3]
                        v2 = (
                            v0 * (gd[0][0] * v0 + gd[0][1] * v1 + gd[0][2] * v2_c)
                            + v1 * (gd[1][0] * v0 + gd[1][1] * v1 + gd[1][2] * v2_c)
                            + v2_c * (gd[2][0] * v0 + gd[2][1] * v1 + gd[2][2] * v2_c)
                        )
                        if v2 >= 1.0 or pr[0] <= 0.0 or pr[4] <= 0.0:
                            q = p + st if side else p
                            for c in range(5):
                                pr[c] = prim[c * npt + q]
                    UL, FL, lpL, lmL = face_state(gam, prL, a, al, be, gd, gu)
                    UR, FR, lpR, lmR = face_state(gam, prR, a, al, be, gd, gu)
                    lp = max(0.0, lpL, lpR)
                    lm = min(0.0, lmL, lmR)
                    denom = lp - lm
                    if denom > 0.0:
                        inv_d = 1.0 / denom
                        lplm = lp * lm
                        for c in range(5):
                            F_val = (lp * FL[c] - lm * FR[c] + lplm * (UR[c] - UL[c])) * inv_d
                            flx[c * npt + p] = sg * F_val
                    else:
                        for c in range(5):
                            flx[c * npt + p] = sg * 0.5 * (FL[c] + FR[c])

        j1a = state.j1[a]
        xc1 = state.xc[1]
        for k in range(ng, nx2 - ng):
            koff = k * s2
            for j in j_int_range:
                joff = koff + j * s1
                if cartoon and a == 1:
                    jac = 1.0 / (xc1[j + 1] - xc1[j])
                elif a == 1:
                    jac = j1a[j]
                elif a == 2:
                    jac = j1a[k]
                else:
                    jac = 0.0
                for i in range(ng, nx0 - ng):
                    p = joff + i
                    ja = j1a[i] if a == 0 else jac
                    for c in range(5):
                        R[(hyd + c) * npt + p] -= ja * (flx[c * npt + p] - flx[c * npt + p - st])

    # Sources and fluid stress-energy for gravity
    grav_on = state.grav_on
    src = state.src
    floor = state.chi_floor
    for k in range(ng, nx2 - ng):
        koff = k * s2
        for j in j_int_range:
            joff = koff + j * s1
            for i in range(ng, nx0 - ng):
                p = joff + i
                ix = (i, j, k)
                al, be, gd, gu, sg = metric_here(state, U, p)
                rho = prim[p]
                v0 = prim[npt + p]
                v1 = prim[2 * npt + p]
                v2_c = prim[3 * npt + p]
                P = prim[4 * npt + p]
                eps = prim[5 * npt + p]
                h = 1.0 + eps + P / rho
                v = (v0, v1, v2_c)
                vd = (
                    gd[0][0] * v0 + gd[0][1] * v1 + gd[0][2] * v2_c,
                    gd[1][0] * v0 + gd[1][1] * v1 + gd[1][2] * v2_c,
                    gd[2][0] * v0 + gd[2][1] * v1 + gd[2][2] * v2_c,
                )
                v2 = vd[0] * v0 + vd[1] * v1 + vd[2] * v2_c
                W2 = 1.0 / (1.0 - v2)
                rhW2 = rho * h * W2
                E = rhW2 - P
                chi = U[CHI * npt + p]
                if chi < floor:
                    chi = floor
                inv_chi = 1.0 / chi
                inv_chi2 = inv_chi * inv_chi
                dchi = deriv1(state, U, CHI * npt, p, ix)
                dgt = [deriv1(state, U, (GXX + c) * npt, p, ix) for c in range(6)]
                dal = deriv1(state, U, ALPHA * npt, p, ix)
                dbe = [deriv1(state, U, (BETAX + c) * npt, p, ix) for c in range(3)]
                Sd = (rhW2 * vd[0], rhW2 * vd[1], rhW2 * vd[2])
                Sup = [[rhW2 * v[ii] * v[kk] + P * gu[ii][kk] for kk in range(3)] for ii in range(3)]
                for jj in range(3):
                    s = -E * dal[jj] + Sd[0] * dbe[0][jj] + Sd[1] * dbe[1][jj] + Sd[2] * dbe[2][jj]
                    dchij = dchi[jj] * inv_chi2
                    for ii in range(3):
                        for kk in range(3):
                            idx = S2[ii][kk]
                            gt_ik = U[(GXX + idx) * npt + p]
                            dg = dgt[idx][jj] * inv_chi - gt_ik * dchij
                            s += 0.5 * al * Sup[ii][kk] * dg
                    R[(hyd + 1 + jj) * npt + p] += sg * s
                trK = U[TRK * npt + p]
                st_val = 0.0
                for ii in range(3):
                    for kk in range(3):
                        idx = S2[ii][kk]
                        Kik = (U[(AXX + idx) * npt + p] + U[(GXX + idx) * npt + p] * trK / 3.0) * inv_chi
                        st_val += al * Sup[ii][kk] * Kik
                st_val -= rhW2 * (v0 * dal[0] + v1 * dal[1] + v2_c * dal[2])
                R[(hyd + 4) * npt + p] += sg * st_val
                if grav_on and src is not None:
                    src[p] += E
                    src[npt + p] += Sd[0]
                    src[2 * npt + p] += Sd[1]
                    src[3 * npt + p] += Sd[2]
                    for ii in range(3):
                        for kk in range(ii, 3):
                            src[(4 + S2[ii][kk]) * npt + p] += rhW2 * vd[ii] * vd[kk] + P * gd[ii][kk]


def fluid_prims(state, U, out=None):
    """Recover primitive variables now (6 * npt doubles: rho, vx, vy, vz, p, eps)."""
    if state.hyd < 0:
        return out
    state.symmetry(U)
    hydro_prims(state, U)
    if out is None:
        return array("d", state.prim)
    out[:] = state.prim
    return out
