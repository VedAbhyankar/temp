"""Einstein's relation read from runs: D from a disc's mean squared displacement, the
mobility μ from its mean drift under a steady force, and their ratio against k T.

In equilibrium the mean squared displacement along an axis and the mean drift under a small
force F switched on at t = 0 are one integral of the velocity's correlation C(s):

    ⟨Δx²(t)⟩ = 2 ∫₀ᵗ (t − s) C(s) ds,     ⟨Δx(t)⟩_F = (F / k T) ∫₀ᵗ (t − s) C(s) ds,

so ⟨Δx(t)⟩_F = F ⟨Δx²(t)⟩ / (2 k T) at every t, and the slopes over any one window give
D / μ = k T exactly, in the limit of a small force (A12.102). Over a window past the velocity's
memory the slopes are 2 D and μ F (Einstein 1905, Ann. Phys. 17, 549).

Plain numbers in SI units. Derivation: docs/tier_notes/tier12.md, "Einstein's relation in
the gas".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum

LEAST_PAIRS = 3  # A12.102: a jackknife needs three pairs of runs at least


def slope(xs, ys):
    """The least-squares slope of ys against xs."""
    if len(xs) < 2 or len(xs) != len(ys):  # A12.102: a slope needs two points
        raise ValueError(f"a slope needs two points or more, not {len(xs)}")
    mx, my = math.fsum(xs) / len(xs), math.fsum(ys) / len(ys)
    spread = math.fsum((x - mx) ** 2 for x in xs)
    return math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys)) / spread


def _in_window(times, window):
    start, end = window
    picked = [k for k, t in enumerate(times) if start - 1e-15 <= t <= end + 1e-15]
    if len(picked) < 2:  # A12.102: a window holds two samples at least
        raise ValueError(f"the window {window} holds {len(picked)} samples, not two")
    return picked


def diffusion(times, runs, window, first=0):
    """D = (slope of ⟨Δr²⟩ over the window) / (2 d), the axes from `first` on of every run:
    first = 1 reads a driven run across its force (A12.102)."""
    picked = _in_window(times, window)
    axes = len(runs[0][0]) - first
    means = [math.fsum(compensated_sum(c * c for c in run[k][first:]) for run in runs) / len(runs)
             for k in picked]  # fmt: skip
    return slope([times[k] for k in picked], means) / (2.0 * axes)


def mobility(times, runs, force, window):
    """μ = (slope of ⟨Δx⟩ along the force over the window) / F (A12.102)."""
    if force <= 0.0:  # A12.102: a force along the first axis, surely positive
        raise ValueError(f"a force above zero, not {force}")
    picked = _in_window(times, window)
    means = [math.fsum(run[k][0] for run in runs) / len(runs) for k in picked]
    return slope([times[k] for k in picked], means) / force


def jackknife(values):
    """The jackknife's standard error from the leave-one-out values: √((n−1)/n Σ (θᵢ − θ̄)²)."""
    n = len(values)
    centre = math.fsum(values) / n
    return math.sqrt((n - 1) / n * math.fsum((v - centre) ** 2 for v in values))


def relation(times, free, driven, force, window, temperature, boltzmann):
    """D from the free runs and the driven runs across the force, μ from the driven along it,
    and D / (μ k T), each with its jackknife error over the pairs, one pair left out at a time
    (A12.102): a dict of (value, error)."""
    if len(free) != len(driven) or len(free) < LEAST_PAIRS:  # A12.102
        raise ValueError(f"pairs of runs, {LEAST_PAIRS} at least, not {len(free)}, {len(driven)}")
    k_t, axes = boltzmann * temperature, len(free[0][0])

    def read(f, d):
        # A12.102: D from every axis of the free runs and the driven runs' axes across the force,
        # which a small force changes only at second order
        across = diffusion(times, d, window, first=1)
        dif = (axes * diffusion(times, f, window) + (axes - 1) * across) / (2 * axes - 1)
        mob = mobility(times, d, force, window)
        return dif, mob, dif / (mob * k_t)

    whole = read(free, driven)
    leave = [read(free[:i] + free[i + 1:], driven[:i] + driven[i + 1:]) for i in range(len(free))]
    names = ("diffusion", "mobility", "ratio")
    return {
        name: (whole[j], jackknife([row[j] for row in leave]))
        for j, name in enumerate(names)
    }
