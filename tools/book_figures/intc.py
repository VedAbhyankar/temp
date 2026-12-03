"""Interlude C, solving many contacts at once: the numbers the text reads by {{eval:...}}.

Two kinds of number. The presets' runs (simulation/presets/tier8.py: STACK_WITHOUT_MEMORY,
STACK_RESTS, STACK_OF_TEN), read through simulation.run_cache and the scene's constraint log:
each island's normal impulses and the largest residual after each pass (A8.8). And the stack's
minimal model: the boxes upright, each contact two corners, the matrix A = J M^-1 J^T of their
closing speeds written out from the geometry, and projected Gauss-Seidel run on it here, so
that the run can be checked against the model the interlude derives.
"""

import functools
import math

from book_figures import ch12
from book_figures.floats import neumaier_sum

MASS = 1.0  # kg, each box of the presets
WIDTH, HEIGHT = 0.4, 0.2  # m, each box
STEP = 0.001  # s, the presets' step


def inertia(m=MASS, w=WIDTH, h=HEIGHT):
    """A box's moment of inertia about its centre, m (w² + h²)/12, in kg m²."""
    return m * (w * w + h * h) / 12.0


def g():
    """The pull at the ground the presets use, in m/s² (Chapter 12's ground_g)."""
    return ch12.ground_g().value


# --- the matrix of a column of boxes ---------------------------------------------------------


def column(n, corners=2, masses=None):
    """A = J M^-1 J^T for n upright boxes on a floor, in 1/kg: its rows the contacts from the
    floor up, each with the corners at x = -w/2 and +w/2 (corners=2) or one point at the
    centre (corners=1). masses: the boxes' masses from the bottom, 1 kg each by default."""
    masses = masses or [MASS] * n
    offsets = [-WIDTH / 2, WIDTH / 2] if corners == 2 else [0.0]
    rows = [(j, d) for j in range(1, n + 1) for d in offsets]

    def sign(box, j):
        """+1 for the box above contact j, -1 for the box below it, 0 otherwise."""
        return 1 if box == j else (-1 if box == j - 1 else 0)

    def entry(j, d, k, e):
        total = 0.0
        for box in range(1, n + 1):
            m = masses[box - 1]
            total += sign(box, j) * sign(box, k) * (1.0 / m + d * e / inertia(m))
        return total

    return [[entry(j, d, k, e) for (k, e) in rows] for (j, d) in rows]


def pgs(A, b, passes, start=None):
    """Projected Gauss-Seidel on u = A λ + b, λ >= 0, λ·u = 0: each row in turn brought to
    u = 0, its total kept at zero or above. Returns λ and the largest |u| of a pushing row
    after each pass."""
    n = len(A)
    lam = list(start) if start else [0.0] * n
    after = []
    for _ in range(passes):
        for i in range(n):
            u = b[i] + neumaier_sum(A[i][j] * lam[j] for j in range(n))
            lam[i] = max(lam[i] - u / A[i][i], 0.0)
        u = [b[i] + neumaier_sum(A[i][j] * lam[j] for j in range(n)) for i in range(n)]
        after.append(max(abs(u[i]) if lam[i] > 0 else max(-u[i], 0.0) for i in range(n)))
    return lam, after


def gs_rate(A, sweeps=3000):
    """The spectral radius of Gauss-Seidel's error map on A, by the power method: the error
    of A λ = 0 swept from a fixed start, its norm's ratio at the last sweep."""
    n = len(A)
    x = [1.0 + 0.1 * i for i in range(n)]
    ratio = 0.0
    for _ in range(sweeps):
        old = math.sqrt(neumaier_sum(v * v for v in x))
        for i in range(n):
            x[i] = -neumaier_sum(A[i][j] * x[j] for j in range(n) if j != i) / A[i][i]
        new = math.sqrt(neumaier_sum(v * v for v in x))
        ratio, x = new / old, [v / new for v in x]
    return ratio


def column_rate(n):
    """cos²(π/(2n)), Gauss-Seidel's rate on a column of n points, proved in the text."""
    return math.cos(math.pi / (2 * n)) ** 2


def passes_for_tenth(rate):
    """The passes that divide the error by ten at the rate `rate`: ln 10 / (-ln rate)."""
    return math.log(10.0) / -math.log(rate)


def model_steps(n, passes, steps, memory):
    """The column of n boxes stepped `steps` times at 1 ms: each step the pull adds -g dt to
    every box, then PGS from zero (memory False) or from the last step's λ (memory True).
    Returns (λ of each step, the top box's speed after each step, in m/s)."""
    A = column(n)
    rows = [(j, d) for j in range(1, n + 1) for d in (-WIDTH / 2, WIDTH / 2)]
    v, w = [0.0] * (n + 1), [0.0] * (n + 1)  # box 0 the floor: its speed and spin stay zero
    lam, history, top = None, [], []
    for _ in range(steps):
        for box in range(1, n + 1):
            v[box] -= g() * STEP
        b = [v[j] + w[j] * d - v[j - 1] - w[j - 1] * d for (j, d) in rows]
        lam, _ = pgs(A, b, passes, lam if memory else None)
        dv = [0.0] * (n + 1)
        omega = [0.0] * (n + 1)
        for (j, d), p in zip(rows, lam):
            dv[j] += p / MASS
            dv[j - 1] -= p / MASS
            omega[j] += p * d / inertia()
            omega[j - 1] -= p * d / inertia()
        for box in range(1, n + 1):
            v[box] += dv[box]
            w[box] += omega[box]
        history.append(lam)
        top.append(v[n])
    return history, top


# --- the one box, by hand ---------------------------------------------------------------------


def one_box():
    """The 2 by 2 matrix of a box on a floor at its two corners, in 1/kg: (diagonal,
    off-diagonal), 1/m + (w/2)²/I and 1/m - (w/2)²/I."""
    A = column(1)
    return A[0][0], A[0][1]


def one_box_passes():
    """λ₁ and λ₂ after the first pass, and λ₁ after the second, in units of m g dt."""
    a, c = one_box()
    l1 = 1.0 / a
    l2 = (1.0 - c * l1) / a
    l1b = (1.0 - c * l2) / a
    return l1, l2, l1b


# --- the presets' runs ------------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def log(key_):
    """The constraint log of the preset's run: one island a step (A8.8)."""
    from simulation import presets, run_cache

    return tuple(run_cache.run_preset(presets.find_preset(key_)).constraint_log())


def normals(key_, step):
    """The normal impulses of the step (1 the first), floor up, in N s."""
    return [r["impulse"].value for r in log(key_)[step - 1].rows if r["kind"] == "normal"]


def residuals(key_, step):
    """The largest residual after each pass of the step, in m/s."""
    return list(log(key_)[step - 1].passes)


def share_of_weight(key_, step, boxes=3):
    """The floor's impulse over the step's weight of the stack, boxes m g dt."""
    return neumaier_sum(normals(key_, step)[:2]) / (boxes * MASS * g() * STEP)


def late_rate(key_, step, last=5):
    """The ratio of successive residuals over the step's last passes, their geometric mean."""
    r = residuals(key_, step)
    return (r[-1] / r[-1 - last]) ** (1.0 / last)


def top_speed(key_, at):
    """The top box's vertical velocity at the time `at`, in m/s, from the run's trace."""
    from simulation import presets, run_cache

    scene = run_cache.run_preset(presets.find_preset(key_))
    top = max((o for o in scene.objects() if o.name.startswith("Box")), key=lambda o: int(o.name[4:]))
    trace = scene.trace(top.id)
    times, vy = list(trace.time), list(trace.column("v", 1))
    k = min(range(len(times)), key=lambda i: abs(times[i] - at))
    return vy[k]


# --- the figure -------------------------------------------------------------------------------


def passes_figure():
    """The largest residual after each pass, on a scale of powers of ten, for the stacks solved
    from nothing and from the last step's impulses."""
    from book_figures.ch0_marks import Frame, key, line, svg, ticks, title

    frame = Frame(70, 34, 430, 220, (1, 30), (-11, -1))
    body = [title(70, 16, "what each pass leaves undone, in m/s")]
    body.append(frame.axes(ticks(0, 30, 5), ticks(-11, -1, 2), "pass",
                           "log₁₀ of the largest residual"))  # fmt: skip
    for (key_, step), ink, dash in (
        (("STACK_WITHOUT_MEMORY", 200), "fail", None),
        (("STACK_OF_TEN", 1), "fail", "5 4"),
        (("STACK_OF_TEN", 30), "range", "5 4"),
        (("STACK_RESTS", 1000), "range", None),
    ):
        points = [(k + 1, math.log10(r)) for k, r in enumerate(residuals(key_, step)) if r > 0]
        body.append(line(frame, points, ink, 2.2, dash))
    body.append(key(250, 150, [("fail", "from nothing: three boxes at 0.2 s; ten at 1 ms (dashed)"),
                               ("range", "remembered: three at 1 s; ten at 30 ms (dashed)")]))  # fmt: skip
    return svg(540, 300, "The residual pass by pass, with and without a memory", "".join(body))
