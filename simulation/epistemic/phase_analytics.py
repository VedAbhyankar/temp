"""Pure-Python phase-space analytics for general dynamical trajectories.

Provides JSON-serializable diagnostics using the Python standard library alone:
- exact symmetric Jacobi eigendecomposition (PCA) and canonical principal-mode projection;
- fixed-point and 2x2 Jacobian linear stability classification;
- interpolated Poincare surface-of-section crossings and dispersion metrics;
- Rosenstein nearest-neighbor maximal Lyapunov exponent and predictability horizon;
- closed-loop symplectic action integral J = (1 / 2 pi) oint p dq and adiabatic drift;
- Hann-windowed FFT spectral peak extraction and winding ratios.
"""

from __future__ import annotations

import cmath
import math


def _is_seq(obj) -> bool:
    return isinstance(obj, (list, tuple))


def _coerce_series(times, q_series, p_series):
    """Return `(ts, q_rows, p_rows)` where rows have shape `(n_samples, n_dof)`."""
    ts = [float(t) for t in times]
    n = len(ts)
    if n < 2:
        raise ValueError("times must contain at least 2 samples")
    if any(not math.isfinite(t) for t in ts):
        raise ValueError("times must be finite")

    def _to_rows(series, name):
        if not series:
            raise ValueError(f"{name} must not be empty")
        if _is_seq(series[0]):
            outer = len(series)
            inner = len(series[0])
            if outer == n:
                rows = [[float(x) for x in row] for row in series]
            elif inner == n:
                rows = [[float(series[d][k]) for d in range(outer)] for k in range(n)]
            else:
                raise ValueError(f"{name} shape ({outer}, {inner}) does not match len(times)={n}")
        else:
            if len(series) != n:
                raise ValueError(f"len({name})={len(series)} does not match len(times)={n}")
            rows = [[float(x)] for x in series]
        width = len(rows[0])
        if width < 1:
            raise ValueError(f"{name} must have at least 1 coordinate")
        for row in rows:
            if len(row) != width or any(not math.isfinite(x) for x in row):
                raise ValueError(f"{name} rows must be finite and have uniform length")
        return rows

    q_rows = _to_rows(q_series, "q_series")
    p_rows = _to_rows(p_series, "p_series")
    if len(q_rows[0]) != len(p_rows[0]):
        raise ValueError("q_series and p_series must have the same number of coordinates")
    return ts, q_rows, p_rows


def _mean(values):
    return sum(values) / len(values)


def _std(values, center=None):
    n = len(values)
    if n < 2:
        return 0.0
    mu = _mean(values) if center is None else center
    var = sum((v - mu) ** 2 for v in values) / (n - 1)
    return math.sqrt(max(0.0, var))


def _median(values):
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def _thin_indices(n: int, max_points: int):
    if n <= max_points:
        return list(range(n))
    step = (n - 1) / (max_points - 1)
    return [round(k * step) for k in range(max_points)]


def _solve_linear(mat, rhs):
    """Solve `mat @ x = rhs` by Gaussian elimination with partial pivoting."""
    n = len(rhs)
    a = [list(row) + [float(rhs[i])] for i, row in enumerate(mat)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-14:
            return None
        if pivot != col:
            a[col], a[pivot] = a[pivot], a[col]
        diag = a[col][col]
        for r in range(col + 1, n):
            factor = a[r][col] / diag
            if factor == 0.0:
                continue
            for c in range(col, n + 1):
                a[r][c] -= factor * a[col][c]
    sol = [0.0] * n
    for r in range(n - 1, -1, -1):
        total = a[r][n] - sum(a[r][c] * sol[c] for c in range(r + 1, n))
        sol[r] = total / a[r][r]
    return sol


def jacobi_symmetric_eigen(matrix, *, tol: float = 1e-12, max_sweeps: int = 60):
    """Exact pure-Python Jacobi eigendecomposition for a real symmetric matrix.

    Returns `(eigenvalues, eigenvectors)` sorted descending by eigenvalue, where
    `eigenvectors[k]` is the unit-length eigenvector for `eigenvalues[k]`.
    """
    n = len(matrix)
    if n == 0:
        return [], []
    if n == 1:
        return [float(matrix[0][0])], [[1.0]]

    a = [[0.5 * (float(matrix[i][j]) + float(matrix[j][i])) for j in range(n)] for i in range(n)]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    scale = max((abs(a[i][j]) for i in range(n) for j in range(n)), default=1.0) or 1.0
    threshold = tol * scale

    for _ in range(max_sweeps):
        best_val = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                val = abs(a[i][j])
                if val > best_val:
                    best_val = val
                    p, q = i, j
        if best_val <= threshold:
            break

        app, aqq, apq = a[p][p], a[q][q], a[p][q]
        if abs(apq) <= 1e-300:
            break
        tau = (aqq - app) / (2.0 * apq)
        t = math.copysign(1.0 / (abs(tau) + math.hypot(1.0, tau)), tau) if tau != 0.0 else 1.0
        c = 1.0 / math.hypot(1.0, t)
        s = t * c

        for k in range(n):
            if k != p and k != q:
                akp, akq = a[k][p], a[k][q]
                a[k][p] = a[p][k] = c * akp - s * akq
                a[k][q] = a[q][k] = s * akp + c * akq
        a[p][p] = c * c * app - 2.0 * s * c * apq + s * s * aqq
        a[q][q] = s * s * app + 2.0 * s * c * apq + c * c * aqq
        a[p][q] = a[q][p] = 0.0

        for k in range(n):
            vkp, vkq = v[k][p], v[k][q]
            v[k][p] = c * vkp - s * vkq
            v[k][q] = s * vkp + c * vkq

    pairs = []
    for j in range(n):
        vec = [v[i][j] for i in range(n)]
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        vec = [x / norm for x in vec]
        # Deterministic sign convention: largest-magnitude component positive.
        lead = max(range(n), key=lambda i: abs(vec[i]))
        if vec[lead] < 0.0:
            vec = [-x for x in vec]
        pairs.append((float(a[j][j]), vec))

    pairs.sort(key=lambda item: item[0], reverse=True)
    return [ev for ev, _ in pairs], [vec for _, vec in pairs]


def principal_projection(q_rows, p_rows, *, max_points: int = 2000):
    """Project multi-coordinate `(Q, P)` trajectories onto orthogonal canonical principal modes.

    Applies the same orthogonal basis `V` from the configuration covariance matrix to both
    centered `Q` and centered `P` so the symplectic 2-form `sum dp_i ^ dq_i` is preserved.
    """
    n = len(q_rows)
    d = len(q_rows[0])
    q_mean = [_mean([row[i] for row in q_rows]) for i in range(d)]
    p_mean = [_mean([row[i] for row in p_rows]) for i in range(d)]
    dq = [[row[i] - q_mean[i] for i in range(d)] for row in q_rows]
    dp = [[row[i] - p_mean[i] for i in range(d)] for row in p_rows]

    denom = float(max(1, n - 1))
    cov_q = [[sum(dq[k][i] * dq[k][j] for k in range(n)) / denom for j in range(d)] for i in range(d)]
    trace_q = sum(cov_q[i][i] for i in range(d))
    if trace_q > 0.0:
        basis_cov = cov_q
        basis_source = "configuration_covariance"
    else:
        cov_p = [[sum(dp[k][i] * dp[k][j] for k in range(n)) / denom for j in range(d)] for i in range(d)]
        basis_cov = cov_p
        basis_source = "momentum_covariance"

    eigvals, eigvecs = jacobi_symmetric_eigen(basis_cov)
    clamped = [max(0.0, ev) for ev in eigvals]
    total = sum(clamped)
    if total > 0.0:
        ratios = [ev / total for ev in clamped]
    else:
        ratios = [1.0 / d] * d
    cum_ratios = []
    running = 0.0
    for r in ratios:
        running += r
        cum_ratios.append(min(1.0, running))

    q_modes_full = [[sum(eigvecs[m][i] * dq[k][i] for i in range(d)) for k in range(n)] for m in range(d)]
    p_modes_full = [[sum(eigvecs[m][i] * dp[k][i] for i in range(d)) for k in range(n)] for m in range(d)]

    ortho_err = 0.0
    for i in range(d):
        for j in range(d):
            dot_ij = sum(eigvecs[i][r] * eigvecs[j][r] for r in range(d))
            target = 1.0 if i == j else 0.0
            ortho_err = max(ortho_err, abs(dot_ij - target))

    keep = _thin_indices(n, max_points)
    modes_payload = []
    for m in range(d):
        modes_payload.append(
            {
                "mode": m + 1,
                "eigenvalue": clamped[m],
                "explained_variance_ratio": ratios[m],
                "cumulative_variance_ratio": cum_ratios[m],
                "eigenvector": eigvecs[m],
                "q": [q_modes_full[m][k] for k in keep],
                "p": [p_modes_full[m][k] for k in keep],
            }
        )

    return (
        {
            "n_dof": d,
            "basis_source": basis_source,
            "canonical_symplectic": True,
            "q_mean": q_mean,
            "p_mean": p_mean,
            "eigenvalues": clamped,
            "eigenvectors": eigvecs,
            "explained_variance_ratios": ratios,
            "cumulative_variance_ratios": cum_ratios,
            "orthogonality_error": ortho_err,
            "modes": modes_payload,
        },
        q_modes_full,
        p_modes_full,
    )


def classify_jacobian_2x2(jacobian, *, center_tol: float = 5e-3) -> dict:
    """Classify a 2x2 Jacobian equilibrium from its eigenvalues, trace, and determinant."""
    j00, j01 = float(jacobian[0][0]), float(jacobian[0][1])
    j10, j11 = float(jacobian[1][0]), float(jacobian[1][1])
    tr = j00 + j11
    det = j00 * j11 - j01 * j10
    disc = tr * tr - 4.0 * det
    if disc < 0.0:
        re = 0.5 * tr
        im = 0.5 * math.sqrt(-disc)
        eigvals = [{"re": re, "im": im}, {"re": re, "im": -im}]
        if abs(re) <= center_tol * max(im, 1e-12):
            cls = "center"
        elif re < 0.0:
            cls = "stable_focus"
        else:
            cls = "unstable_focus"
    else:
        root = math.sqrt(disc)
        l1 = 0.5 * (tr + root)
        l2 = 0.5 * (tr - root)
        eigvals = [{"re": l1, "im": 0.0}, {"re": l2, "im": 0.0}]
        if l1 * l2 < 0.0:
            cls = "saddle"
        elif l1 <= 0.0 and l2 <= 0.0:
            cls = "stable_node"
        else:
            cls = "unstable_node"
    return {
        "classification": cls,
        "jacobian": [[j00, j01], [j10, j11]],
        "eigenvalues": eigvals,
        "trace": tr,
        "determinant": det,
    }


def _fit_affine_2d(qs, ps, dqs, dps, weights=None):
    """Fit `[dq, dp] = c + J [q, p]` with optional weights, returning `(c, J, r2)`."""
    m = len(qs)
    if m < 3:
        return None
    w = [1.0] * m if weights is None else weights
    ata = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
    atb_q = [0.0, 0.0, 0.0]
    atb_p = [0.0, 0.0, 0.0]
    for k in range(m):
        wk = w[k]
        row = (qs[k], ps[k], 1.0)
        for i in range(3):
            atb_q[i] += wk * row[i] * dqs[k]
            atb_p[i] += wk * row[i] * dps[k]
            for j in range(3):
                ata[i][j] += wk * row[i] * row[j]
    sol_q = _solve_linear(ata, atb_q)
    sol_p = _solve_linear(ata, atb_p)
    if sol_q is None or sol_p is None:
        return None
    j_mat = [[sol_q[0], sol_q[1]], [sol_p[0], sol_p[1]]]
    c_vec = [sol_q[2], sol_p[2]]

    mean_dq = _mean(dqs)
    mean_dp = _mean(dps)
    ss_tot = sum((dqs[k] - mean_dq) ** 2 + (dps[k] - mean_dp) ** 2 for k in range(m))
    ss_res = sum(
        (dqs[k] - (j_mat[0][0] * qs[k] + j_mat[0][1] * ps[k] + c_vec[0])) ** 2
        + (dps[k] - (j_mat[1][0] * qs[k] + j_mat[1][1] * ps[k] + c_vec[1])) ** 2
        for k in range(m)
    )
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0.0 else 0.0
    return c_vec, j_mat, r2


def _analyze_fixed_points(ts, q_vals, p_vals):
    """Estimate equilibrium points and 2x2 Jacobian stability along `(q_vals, p_vals)`."""
    n = len(ts)
    if n < 5:
        return []
    qs, ps, dqs, dps = [], [], [], []
    for k in range(1, n - 1):
        dt = ts[k + 1] - ts[k - 1]
        if dt <= 0.0:
            continue
        qs.append(q_vals[k])
        ps.append(p_vals[k])
        dqs.append((q_vals[k + 1] - q_vals[k - 1]) / dt)
        dps.append((p_vals[k + 1] - p_vals[k - 1]) / dt)
    if len(qs) < 5:
        return []

    found = []
    global_fit = _fit_affine_2d(qs, ps, dqs, dps)
    if global_fit is not None:
        c_vec, j_mat, r2 = global_fit
        fp = _solve_linear(j_mat, [-c_vec[0], -c_vec[1]])
        if fp is not None and all(math.isfinite(x) for x in fp):
            info = classify_jacobian_2x2(j_mat)
            info["q"] = fp[0]
            info["p"] = fp[1]
            info["fit_r2"] = r2
            info["source"] = "global_ols"
            found.append(info)

    # Also detect distinct slowdown neighborhoods for nonlinear multi-well or saddle passages.
    q_scale = _std(qs) or 1.0
    p_scale = _std(ps) or 1.0
    speeds = [math.hypot(dqs[k] / q_scale, dps[k] / p_scale) for k in range(len(qs))]
    candidates = []
    for k in range(1, len(speeds) - 1):
        if speeds[k] <= speeds[k - 1] and speeds[k] <= speeds[k + 1]:
            candidates.append((speeds[k], k))
    candidates.sort(key=lambda item: item[0])

    for _spd, idx in candidates[:6]:
        if found and found[0]["source"] == "global_ols" and found[0]["fit_r2"] > 0.985:
            break
        qc, pc = qs[idx], ps[idx]
        too_close = any(
            math.hypot((qc - item["q"]) / q_scale, (pc - item["p"]) / p_scale) < 0.35
            for item in found
        )
        if too_close:
            continue
        dists = [math.hypot((qs[k] - qc) / q_scale, (ps[k] - pc) / p_scale) for k in range(len(qs))]
        nearest = sorted(range(len(qs)), key=lambda k: dists[k])[: max(12, min(40, len(qs) // 5))]
        bw = max(dists[nearest[-1]], 1e-6)
        weights = [math.exp(-((dists[k] / bw) ** 2)) for k in nearest]
        fit = _fit_affine_2d(
            [qs[k] for k in nearest],
            [ps[k] for k in nearest],
            [dqs[k] for k in nearest],
            [dps[k] for k in nearest],
            weights=weights,
        )
        if fit is None:
            continue
        c_vec, j_mat, r2 = fit
        if r2 < 0.5:
            continue
        fp = _solve_linear(j_mat, [-c_vec[0], -c_vec[1]])
        if fp is None or not all(math.isfinite(x) for x in fp):
            continue
        if math.hypot((fp[0] - qc) / q_scale, (fp[1] - pc) / p_scale) > 2.5:
            continue
        dup = any(
            math.hypot((fp[0] - item["q"]) / q_scale, (fp[1] - item["p"]) / p_scale) < 0.25
            for item in found
        )
        if dup:
            continue
        info = classify_jacobian_2x2(j_mat)
        info["q"] = fp[0]
        info["p"] = fp[1]
        info["fit_r2"] = r2
        info["source"] = "local_slowdown"
        found.append(info)

    return found


def _poincare_section(ts, q_rows, p_rows, section_q0=None):
    """Interpolated upward Poincare section crossings `q = q_0`, `p > 0` on coordinate 0."""
    q0 = float(_median([row[0] for row in q_rows])) if section_q0 is None else float(section_q0)
    d = len(q_rows[0])
    crossings = []
    cross_indices = []
    for k in range(len(ts) - 1):
        a = q_rows[k][0] - q0
        b = q_rows[k + 1][0] - q0
        if a < 0.0 <= b and b != a:
            frac = -a / (b - a)
            if frac < 0.0 or frac > 1.0:
                continue
            p_cross = p_rows[k][0] + frac * (p_rows[k + 1][0] - p_rows[k][0])
            if p_cross <= 0.0:
                continue
            t_cross = ts[k] + frac * (ts[k + 1] - ts[k])
            entry = {"t": t_cross, "q": q0, "p": p_cross}
            if d > 1:
                entry["other_q"] = [
                    q_rows[k][j] + frac * (q_rows[k + 1][j] - q_rows[k][j]) for j in range(1, d)
                ]
                entry["other_p"] = [
                    p_rows[k][j] + frac * (p_rows[k + 1][j] - p_rows[k][j]) for j in range(1, d)
                ]
            crossings.append(entry)
            cross_indices.append((k, frac, t_cross, q0, p_cross))

    p_vals = [c["p"] for c in crossings]
    p_scale = _std([row[0] for row in p_rows]) or 1.0
    if len(p_vals) >= 2:
        p_mean = _mean(p_vals)
        p_std = _std(p_vals, p_mean)
        p_range = max(p_vals) - min(p_vals)
        dispersion = p_std / max(abs(p_mean), p_scale, 1e-12)
    elif len(p_vals) == 1:
        p_mean = p_vals[0]
        p_std = 0.0
        p_range = 0.0
        dispersion = 0.0
    else:
        p_mean = None
        p_std = None
        p_range = None
        dispersion = None

    transverse_dispersion = None
    if d > 1 and len(crossings) >= 2:
        spreads = []
        for j in range(d - 1):
            oq = [c["other_q"][j] for c in crossings]
            op = [c["other_p"][j] for c in crossings]
            q_ref = _std([row[j + 1] for row in q_rows]) or 1.0
            p_ref = _std([row[j + 1] for row in p_rows]) or 1.0
            spreads.append(math.hypot(_std(oq) / q_ref, _std(op) / p_ref))
        transverse_dispersion = max(spreads)

    effective_disp = dispersion
    if transverse_dispersion is not None:
        effective_disp = max(dispersion or 0.0, transverse_dispersion)

    if len(crossings) < 3 or effective_disp is None:
        regime = "insufficient_crossings"
    elif effective_disp < 0.02:
        regime = "periodic"
    elif effective_disp < 0.15:
        regime = "quasiperiodic"
    else:
        regime = "chaotic_or_aperiodic"

    return (
        {
            "section_q0": q0,
            "direction": "positive_p",
            "n_crossings": len(crossings),
            "points": crossings,
            "p_mean": p_mean,
            "p_std": p_std,
            "p_range": p_range,
            "dispersion": dispersion,
            "transverse_dispersion": transverse_dispersion,
            "regime": regime,
        },
        cross_indices,
    )


def _action_integral(q_vals, p_vals, cross_indices):
    """Compute closed-loop symplectic action integral J = (1 / 2 pi) oint p dq by shoelace area."""
    if len(cross_indices) < 2:
        return {
            "n_loops": 0,
            "j_per_loop": [],
            "j_mean": None,
            "j_std": None,
            "fractional_drift": None,
            "end_to_end_drift": None,
        }

    j_loops = []
    for (k0, _f0, _t0, q0, p0), (k1, _f1, _t1, q1, p1) in zip(cross_indices, cross_indices[1:]):
        loop_q = [q0] + q_vals[k0 + 1 : k1 + 1] + [q1]
        loop_p = [p0] + p_vals[k0 + 1 : k1 + 1] + [p1]
        m = len(loop_q)
        if m < 4:
            continue
        area2 = 0.0
        for idx in range(m):
            nxt = (idx + 1) % m
            area2 += loop_q[idx] * loop_p[nxt] - loop_q[nxt] * loop_p[idx]
        j_loops.append(abs(0.5 * area2) / (2.0 * math.pi))

    if not j_loops:
        return {
            "n_loops": 0,
            "j_per_loop": [],
            "j_mean": None,
            "j_std": None,
            "fractional_drift": None,
            "end_to_end_drift": None,
        }

    j_mean = _mean(j_loops)
    j_std = _std(j_loops, j_mean) if len(j_loops) >= 2 else 0.0
    denom = max(abs(j_mean), 1e-30)
    frac_drift = (max(j_loops) - min(j_loops)) / denom
    end_drift = (j_loops[-1] - j_loops[0]) / max(abs(j_loops[0]), 1e-30)
    return {
        "n_loops": len(j_loops),
        "j_per_loop": j_loops,
        "j_mean": j_mean,
        "j_std": j_std,
        "fractional_drift": frac_drift,
        "end_to_end_drift": end_drift,
    }


def _next_pow2(n: int) -> int:
    p = 1
    while p < n:
        p <<= 1
    return p


def _fft_radix2(values):
    """Iterative Cooley-Tukey radix-2 FFT for pure Python (length must be a power of 2)."""
    n = len(values)
    data = [complex(x) for x in values]
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            data[i], data[j] = data[j], data[i]

    size = 2
    while size <= n:
        half = size // 2
        w_step = cmath.exp(-2j * math.pi / size)
        for start in range(0, n, size):
            w = 1.0 + 0.0j
            for k in range(half):
                u = data[start + k]
                t = w * data[start + k + half]
                data[start + k] = u + t
                data[start + k + half] = u - t
                w *= w_step
        size <<= 1
    return data


def _uniform_resample(ts, ys):
    n = len(ts)
    t0, t1 = ts[0], ts[-1]
    dt = (t1 - t0) / max(1, n - 1)
    if dt <= 0.0:
        return [0.0] * n, 1.0
    out = []
    idx = 0
    for k in range(n):
        tk = t0 + k * dt
        while idx < n - 2 and ts[idx + 1] < tk:
            idx += 1
        span = ts[idx + 1] - ts[idx]
        frac = (tk - ts[idx]) / span if span > 0.0 else 0.0
        out.append(ys[idx] + frac * (ys[idx + 1] - ys[idx]))
    return out, dt


def _spectral_peaks(ts, ys, *, max_peaks: int = 5):
    """Extract dominant positive-frequency peaks using a Hann-windowed radix-2 FFT."""
    n = len(ts)
    if n < 8:
        return []
    uniform, dt = _uniform_resample(ts, ys)
    mu = _mean(uniform)
    centered = [x - mu for x in uniform]
    if max(abs(x) for x in centered) < 1e-15:
        return []
    window = [0.5 * (1.0 - math.cos(2.0 * math.pi * k / (n - 1))) for k in range(n)]
    win_sum = sum(window) or 1.0
    n_fft = min(4096, _next_pow2(max(256, n * 2)))
    if n_fft < n:
        n_fft = _next_pow2(n)
    padded = [centered[k] * window[k] for k in range(n)] + [0.0] * (n_fft - n)
    spec = _fft_radix2(padded)
    half = n_fft // 2
    mags = [2.0 * abs(spec[k]) / win_sum for k in range(half)]
    total_power = sum(m * m for m in mags[1:]) or 1.0
    df = 1.0 / (n_fft * dt)

    raw_peaks = []
    for k in range(1, half - 1):
        if mags[k] >= mags[k - 1] and mags[k] > mags[k + 1] and mags[k] > 0.0:
            # Quadratic interpolation on log magnitude for sub-bin accuracy.
            a, b, c = mags[k - 1], mags[k], mags[k + 1]
            denom = a - 2.0 * b + c
            delta = 0.5 * (a - c) / denom if abs(denom) > 1e-18 else 0.0
            delta = max(-0.5, min(0.5, delta))
            freq = (k + delta) * df
            raw_peaks.append((mags[k], freq, k))

    raw_peaks.sort(key=lambda item: item[0], reverse=True)
    selected = []
    min_bin_sep = max(3, n_fft // max(16, n))
    for amp, freq, bin_k in raw_peaks:
        if any(abs(bin_k - prev_k) < min_bin_sep for _, prev_k in selected):
            continue
        selected.append(((amp, freq), bin_k))
        if len(selected) >= max_peaks:
            break

    top_amp = selected[0][0][0] if selected else 1.0
    peaks = []
    for (amp, freq), _ in selected:
        if amp < 0.03 * top_amp:
            continue
        peaks.append(
            {
                "frequency_hz": freq,
                "omega_rad_s": 2.0 * math.pi * freq,
                "amplitude": amp,
                "relative_power": (amp * amp) / total_power,
            }
        )
    return peaks


def _analyze_spectrum(ts, q_modes_full, primary_q):
    peaks_primary = _spectral_peaks(ts, primary_q)
    mode_peaks = [_spectral_peaks(ts, mode_q, max_peaks=3) for mode_q in q_modes_full]
    mode_dom = [pk[0]["frequency_hz"] for pk in mode_peaks if pk]

    winding_ratios = []
    if len(mode_dom) >= 2 and mode_dom[0] > 0.0:
        f0 = mode_dom[0]
        winding_ratios = [f / f0 for f in mode_dom[1:]]
    elif len(peaks_primary) >= 2 and peaks_primary[0]["frequency_hz"] > 0.0:
        f0 = peaks_primary[0]["frequency_hz"]
        winding_ratios = [pk["frequency_hz"] / f0 for pk in peaks_primary[1:]]

    return {
        "dominant_peaks": peaks_primary,
        "mode_dominant_frequencies_hz": mode_dom,
        "winding_ratios": winding_ratios,
    }


def _rosenstein_lyapunov(ts, q_rows, p_rows, dominant_freq_hz=None):
    """Estimate maximal Lyapunov exponent via Rosenstein nearest-neighbor log divergence."""
    n = len(ts)
    if n < 30:
        return {
            "lambda_max": 0.0,
            "horizon_s": None,
            "theiler_window": 0,
            "fit_r2": 0.0,
            "n_reference_points": 0,
            "fit_lag_range": [0, 0],
        }

    dt = (ts[-1] - ts[0]) / max(1, n - 1)
    if dt <= 0.0:
        return {
            "lambda_max": 0.0,
            "horizon_s": None,
            "theiler_window": 0,
            "fit_r2": 0.0,
            "n_reference_points": 0,
            "fit_lag_range": [0, 0],
        }

    d = len(q_rows[0])
    q_mu = [_mean([r[j] for r in q_rows]) for j in range(d)]
    p_mu = [_mean([r[j] for r in p_rows]) for j in range(d)]
    q_sd = [_std([r[j] for r in q_rows], q_mu[j]) or 1.0 for j in range(d)]
    p_sd = [_std([r[j] for r in p_rows], p_mu[j]) or 1.0 for j in range(d)]

    state = [
        [(q_rows[k][j] - q_mu[j]) / q_sd[j] for j in range(d)]
        + [(p_rows[k][j] - p_mu[j]) / p_sd[j] for j in range(d)]
        for k in range(n)
    ]
    dim2 = 2 * d

    if dominant_freq_hz and dominant_freq_hz > 0.0:
        est_period_steps = int(round(1.0 / (dominant_freq_hz * dt)))
    else:
        est_period_steps = max(4, n // 20)
    theiler = max(4, min(n // 6, est_period_steps))
    max_k = max(12, min(n // 4, 160))
    usable = n - max_k
    if usable <= 2 * theiler + 2:
        return {
            "lambda_max": 0.0,
            "horizon_s": None,
            "theiler_window": theiler,
            "fit_r2": 0.0,
            "n_reference_points": 0,
            "fit_lag_range": [0, 0],
        }

    stride = max(1, usable // 220)
    refs = list(range(0, usable, stride))
    pairs = []
    for i in refs:
        xi = state[i]
        best_d2 = math.inf
        best_j = -1
        for j in range(usable):
            if abs(i - j) <= theiler:
                continue
            xj = state[j]
            d2 = 0.0
            for c in range(dim2):
                diff = xi[c] - xj[c]
                d2 += diff * diff
            if 1e-24 < d2 < best_d2:
                best_d2 = d2
                best_j = j
        if best_j >= 0:
            pairs.append((i, best_j))

    if len(pairs) < 8:
        return {
            "lambda_max": 0.0,
            "horizon_s": None,
            "theiler_window": theiler,
            "fit_r2": 0.0,
            "n_reference_points": len(pairs),
            "fit_lag_range": [0, 0],
        }

    mean_log_d = []
    for k in range(max_k):
        logs = []
        for i, j in pairs:
            xi = state[i + k]
            xj = state[j + k]
            d2 = 0.0
            for c in range(dim2):
                diff = xi[c] - xj[c]
                d2 += diff * diff
            if d2 > 1e-28:
                logs.append(0.5 * math.log(d2))
        if not logs:
            break
        mean_log_d.append(_mean(logs))

    if len(mean_log_d) < 8:
        return {
            "lambda_max": 0.0,
            "horizon_s": None,
            "theiler_window": theiler,
            "fit_r2": 0.0,
            "n_reference_points": len(pairs),
            "fit_lag_range": [0, 0],
        }

    # Fit slope over the initial linear scaling region before saturation.
    y0 = mean_log_d[0]
    y_max = max(mean_log_d)
    rise = y_max - y0
    if rise < 0.05:
        k_end = len(mean_log_d) - 1
    else:
        sat_level = y0 + 0.85 * rise
        k_end = next((k for k in range(2, len(mean_log_d)) if mean_log_d[k] >= sat_level), len(mean_log_d) - 1)
        k_end = max(6, min(k_end, len(mean_log_d) - 1))

    xs = [k * dt for k in range(1, k_end + 1)]
    ys = mean_log_d[1 : k_end + 1]
    mx, my = _mean(xs), _mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    slope = sxy / sxx if sxx > 0.0 else 0.0
    r2 = (sxy * sxy) / (sxx * syy) if sxx > 0.0 and syy > 0.0 else 0.0
    horizon = (1.0 / slope) if slope > 1e-4 else None

    return {
        "lambda_max": float(slope),
        "horizon_s": float(horizon) if horizon is not None else None,
        "theiler_window": int(theiler),
        "fit_r2": float(r2),
        "n_reference_points": int(len(pairs)),
        "fit_lag_range": [1, int(k_end)],
    }


def analyze_phase_space(
    times,
    q_series,
    p_series,
    *,
    label: str = "",
    section_q0: float | None = None,
) -> dict:
    """Compute canonical phase-space analytics as a JSON-serializable dict.

    Returns principal canonical modes, equilibrium fixed-point stability, Poincare
    surface-of-section crossings, maximal Lyapunov exponent and predictability horizon,
    closed-loop symplectic action integral J = (1 / 2 pi) oint p dq, and FFT spectrum.
    """
    ts, q_rows, p_rows = _coerce_series(times, q_series, p_series)
    pca_info, q_modes_full, p_modes_full = principal_projection(q_rows, p_rows)

    n_dof = len(q_rows[0])
    if n_dof == 1:
        primary_q = [row[0] for row in q_rows]
        primary_p = [row[0] for row in p_rows]
        section_q = q_rows
        section_p = p_rows
    else:
        primary_q = q_modes_full[0]
        primary_p = p_modes_full[0]
        section_q = [[q_modes_full[m][k] for m in range(n_dof)] for k in range(len(ts))]
        section_p = [[p_modes_full[m][k] for m in range(n_dof)] for k in range(len(ts))]

    fixed_points = _analyze_fixed_points(ts, primary_q, primary_p)
    poincare, cross_indices = _poincare_section(ts, section_q, section_p, section_q0=section_q0)
    action_int = _action_integral(primary_q, primary_p, cross_indices)
    spectrum = _analyze_spectrum(ts, q_modes_full, primary_q)
    dom_freq = (
        spectrum["dominant_peaks"][0]["frequency_hz"] if spectrum["dominant_peaks"] else None
    )
    lyapunov = _rosenstein_lyapunov(ts, q_rows, p_rows, dominant_freq_hz=dom_freq)

    return {
        "label": str(label),
        "n_samples": len(ts),
        "n_dof": n_dof,
        "time_span": [ts[0], ts[-1]],
        "principal_modes": pca_info,
        "fixed_points": fixed_points,
        "poincare_section": poincare,
        "lyapunov": lyapunov,
        "action_integral": action_int,
        "spectrum": spectrum,
    }
