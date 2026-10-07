"""Every force so far, looked back on at its finite speed.

Each interaction the engine computes at once is the limit of a deeper law whose influence
travels at a finite speed. Its test is one ratio, the time a signal takes to cross the scene
over the time in which the sources change (A11.48). Three limits are worked here:

- the instantaneous field of a charge in uniform motion errs by at most beta^2 / (1 - beta^2)
  of itself, Heaviside's field lying between 1 - beta^2 and gamma times Coulomb's;
- a push that crosses a body at the speed of sound c_s moves its far end at most
  dv L / c_s away from where a rigid body's would be (Tier 9's chain);
- a pull of finite speed c_g toward the source's retarded place makes a binary's separation
  grow by about 4 pi v / c_g of itself each orbit, the aberration Laplace feared (1805); the
  same pull carried forward by the source's retarded velocity, the analog of Heaviside's
  field, keeps the orbit circular to first and second order, its drift (16 pi / 3)(v / c_g)^3
  an orbit, third order, estimated.

The binary is a what if: Tier 5's pull keeps instantaneous action, and every reading flags a
delayed pull (A11.51). Derivation: docs/tier_notes/tier11c.md, "Every force, looked back on".
"""

import math

PULLS = ("instantaneous", "retarded", "carried forward")


def crossing_ratio(size, speed, time_scale):
    """The time a signal at `speed` takes to cross `size`, over the sources' `time_scale`:
    an instantaneous model holds where this is small (A11.48)."""
    return size / speed / time_scale


def instantaneous_field_bound(beta):
    """The largest relative error of Coulomb's field from a charge's present place against
    Heaviside's, for a charge in uniform motion at beta = v/c: beta^2 / (1 - beta^2) (A11.48).

    Heaviside's field lies between (1 - beta^2) and gamma = 1/sqrt(1 - beta^2) times Coulomb's,
    and gamma - 1 <= beta^2 / (1 - beta^2), 1 - (1 - beta^2) = beta^2 below it."""
    if not 0.0 <= beta < 1.0:  # A11.43: a source slower than light
        raise ValueError(f"beta must lie in [0, 1), not {beta!r} (A11.43)")
    return beta * beta / (1.0 - beta * beta)


def rigid_push_bound(dv, length, sound_speed):
    """How far a chain's far end can stray from a rigid body's after a push of velocity jump
    dv at one end: dv L / c_s, the distance the near end moves before the push arrives."""
    return dv * length / sound_speed


def delayed_binary(pull, ratio, orbits=1.0, steps_per_orbit=4000):
    """Two equal masses, G m = 1, separation 1, set on a circular orbit about their centre and
    pulled toward each other by a pull of speed c_g = ratio times their speed v (A11.51).

    pull: "instantaneous", toward the other's present place (Newton, Tier 5); "retarded",
    toward its place when the pull left; "carried forward", toward that place carried on by
    its velocity then. Stepped by velocity Verlet; before t = 0 each is on its circle.
    Returns (the separation after `orbits` orbits, the speed of the first mass)."""
    if pull not in PULLS:
        raise ValueError(f"a pull is one of {PULLS}, not {pull!r}")
    v = math.sqrt(0.5)  # v^2 / (1/2) = G m / 1^2
    speed, period = ratio * v, 2.0 * math.pi * 0.5 / v
    dt = period / steps_per_orbit
    places, velocities = [[0.5, 0.0], [-0.5, 0.0]], [[0.0, v], [0.0, -v]]
    history = ([(0.0, (0.5, 0.0), (0.0, v))], [(0.0, (-0.5, 0.0), (0.0, -v))])

    def back_then(j, when):
        if when <= 0.0:  # on its circle before the start
            sign, angle = (1.0 if j == 0 else -1.0), 2.0 * v * when
            return ((sign * 0.5 * math.cos(angle), sign * 0.5 * math.sin(angle)),
                    (-sign * v * math.sin(angle), sign * v * math.cos(angle)))  # fmt: skip
        record = history[j]
        k = min(int(when / dt), len(record) - 2)
        (t0, x0, u0), (t1, x1, u1) = record[k], record[k + 1]
        f = (when - t0) / (t1 - t0)
        return (tuple(a + f * (b - a) for a, b in zip(x0, x1)),
                tuple(a + f * (b - a) for a, b in zip(u0, u1)))  # fmt: skip

    def pull_on(i, now):
        j = 1 - i
        here = places[i]
        if pull == "instantaneous":
            source = places[j]
        else:
            when = now - 1.0 / speed
            for _ in range(40):  # the retarded time: a contraction, |v| / c_g < 1
                there, _ = back_then(j, when)
                when = now - math.dist(here, there) / speed
            there, moving = back_then(j, when)
            source = there
            if pull == "carried forward":
                source = tuple(a + (now - when) * b for a, b in zip(there, moving))
        dx, dy = source[0] - here[0], source[1] - here[1]
        r3 = math.hypot(dx, dy) ** 3
        return dx / r3, dy / r3

    now = 0.0
    kicks = [pull_on(0, now), pull_on(1, now)]
    for _ in range(int(round(orbits * steps_per_orbit))):
        for i in range(2):
            velocities[i] = [u + 0.5 * dt * a for u, a in zip(velocities[i], kicks[i])]
            places[i] = [x + dt * u for x, u in zip(places[i], velocities[i])]
        now += dt
        kicks = [pull_on(0, now), pull_on(1, now)]
        for i in range(2):
            velocities[i] = [u + 0.5 * dt * a for u, a in zip(velocities[i], kicks[i])]
            history[i].append((now, tuple(places[i]), tuple(velocities[i])))
    return math.dist(places[0], places[1]), math.hypot(*velocities[0])
