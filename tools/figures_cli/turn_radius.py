"""A proof that kappa rho >= BOUND on every Kepler ellipse the World serves (A5.32).

The quantity. On an ellipse (units a = 1, G M = 1, so the mean motion n = 1; kappa rho has no
dimension and does not change with the units) a body at eccentric anomaly E has

    r = 1 - e cos E,   v^2 = 2 / r - 1,   r' = e sin E / r,   M = E - e sin E.

kappa is the least the World's pull_rate can read for one point mass held still:

    kappa = max( r^(-3/2),  sqrt(v^2 + 3 r'^2) / r ),

the frequency omega = sqrt(G M / r^3) (pull_rate reads sqrt(|J|_F / 2) = ((d + 3) / 4)^(1/4)
omega in d axes, at least omega) and the crossing rate |J v| / |a| = (|v| / r) sqrt(1 + 3 cos^2
alpha), which is sqrt(v^2 + 3 r'^2) / r. rho is the radius of the motion's Taylor series in
time. Kepler's equation t = E - e sin E has critical points where dt/dE = r = 0, at
E = 2 pi k +- i eta, cosh eta = 1 / e, and no finite asymptotic values, so off its critical
values it is a covering, and the branch E(t) through a real state continues over every disc
that holds no critical value; the place x(t) is an entire function of E. The critical values
are t = 2 pi k +- i s, s = eta - tanh eta, for every integer k, so

    rho >= sqrt( dist(M, 2 pi Z)^2 + s^2 ).

By the symmetry E -> 2 pi - E it is enough to take E in [0, pi], where dist(M, 2 pi Z) = M.
Derivation: docs/notes/tier_notes/tier5.md, "The step's turn".

The proof. The domain, e in [0, 1] and E in [0, pi], less the corner e > E_MAX, E < E_CUT
(a near-radial orbit within a step of its collision, which the World flags as unproven, A5.32), is cut
into boxes. On each box a lower bound of kappa rho is found from the monotone parts, each
evaluated at the box's corner where it is least: s falls with e; M rises with E and falls with
e; r's upper bound is the largest of 1 - e c over the corners of e and c = cos E; r^(-3/2) and
sqrt(2 / r - 1 + 3 e^2 sin^2 E / r^2) / r fall with r. Every operation is rounded outward with
math.nextafter: one unit in the last place after +, -, *, / and sqrt, which IEEE 754 rounds
correctly, and LIBM units after cos, sin, acosh and tanh, which the C library computes within
one or two (glibc's measured bounds). A box whose bound falls short of BOUND is halved along E
or e, until every box clears it.

    python3 tools/figures_cli/turn_radius.py          the proof: boxes, time, the least bound found
    python3 tools/figures_cli/turn_radius.py --table  the sampled least kappa rho, orbit by orbit

Run on 2026-10-08, CPython 3.13 on the cloud container: every box of the domain clears 0.7591,
70 795 boxes after 70 792 cuts, in 1.1 s of processor time; the least box bound is 0.759100.
The infimum, approached as e -> 1 at E = 2.419, is 0.75913, so 0.7592 cannot be proven, and
the proof stops there (unproven at e within 3e-13 of 1, E = 2.41906).

Hyperbolas, e >= 1 (radial escapes, e = 1, included). Their critical values n t = i(+-c - 2 pi k),
c = tan psi - psi, cos psi = 1 / e, come as near the real axis as any distance for some e, but
only k = 0 lies on the branch the real motion continues to: the curve e sinh x cos y = x from
i psi out to +-inf + i pi / 2 maps onto the slit [i c, i inf), so the branch is analytic off the
two slits and rho = sqrt(M^2 + c^2) (docs/notes/tier_notes/tier5.md, "The step's turn", On a
hyperbola). prove_hyperbolas covers e in [1, H_LARGE], F in [0, H_TAIL] by boxes, less the
corner e < 1 + H_DELTA, F < H_CUT, and three lemmas cover the rest: the corner (scaled by
x = F^2 / (2 (e - 1))), F >= H_TAIL and e >= H_LARGE.

    python3 tools/figures_cli/turn_radius.py --hyperbolas   the hyperbolas' proof

Run on 2026-10-09: every hyperbola clears 0.7591, 479 boxes after 477 cuts in 0.01 s of
processor time; the corner lemma gives 0.7830, the tail 1.7048, the large-e lemma 0.7858. The
sampled least kappa rho on hyperbolas is 1.000, approached as e -> inf at periapsis, and 4/3 as
e -> 1: the ellipses set the World's bound.
"""

import math
import sys
import time

BOUND = 0.7591  # A5.32: kappa rho >= BOUND is proven over the domain; TURN_LIMIT <= BOUND / 2
E_MAX = 1.0 - 1e-8  # A5.32: above this eccentricity, the corner below E_CUT is left out and flagged
E_CUT = 0.001  # A5.32: the eccentric anomaly below which, past E_MAX, the World flags the orbit
LIBM = 4  # units in the last place allowed to each libm call, twice glibc's largest
SMALLEST = 1e-12  # a box narrower than this that still fails ends the proof unproven

# The proof's run of 2026-10-08: boxes that cleared BOUND, boxes cut, seconds of processor time.
RUN_RECORD = {"boxes": 70795, "cuts": 70792, "seconds": 1.1, "least": 0.759100}
# The hyperbolas' run of 2026-10-09: boxes, cuts, seconds, and the corner, tail and large lemmas.
HYPERBOLA_RECORD = {"boxes": 479, "cuts": 477, "seconds": 0.01, "corner": 0.7830, "tail": 1.7048,
                    "large": 0.7858}  # fmt: skip


def down(x, units=1):
    """x moved `units` floats toward minus infinity."""
    for _ in range(units):
        x = math.nextafter(x, -math.inf)
    return x


def up(x, units=1):
    """x moved `units` floats toward plus infinity."""
    for _ in range(units):
        x = math.nextafter(x, math.inf)
    return x


def s_low(e):
    """A lower bound of s = eta - tanh eta, cosh eta = 1 / e, which falls as e rises."""
    if e <= 0.0:
        return math.inf
    if e >= 1.0:
        return 0.0
    eta = down(math.acosh(down(1.0 / e)), LIBM)  # acosh rises: the least eta
    if eta <= 0.0:
        return 0.0
    return max(0.0, down(eta - up(math.tanh(eta), LIBM)))  # eta - tanh eta rises with eta


def box_low(e1, e2, a1, a2):
    """A lower bound of kappa rho over e in [e1, e2], E in [a1, a2] (a2 may pass pi by a float;
    the bound holds for E up to min(a2, pi))."""
    top = a2 >= math.pi
    sin1 = math.sin(a1)
    sin_low = 0.0 if top else max(0.0, down(min(sin1, math.sin(a2)), LIBM))  # concave on [0, pi]
    m_low = max(0.0, down(a1 - up(e2 * up(sin1, LIBM))))  # M rises with E, falls with e
    s = s_low(e2)
    rho = math.inf if s == math.inf else down(math.sqrt(down(down(m_low * m_low) + down(s * s))))
    c_high = min(1.0, up(math.cos(a1), LIBM))
    c_low = -1.0 if top else max(-1.0, down(math.cos(a2), LIBM))
    r_high = max(up(1.0 - down(e * c)) for e in (e1, e2) for c in (c_low, c_high))
    frequency = down(1.0 / up(r_high * up(math.sqrt(r_high))))
    pull = down(down(3.0 * down(down(e1 * sin_low) ** 2)) / up(r_high * r_high))
    square = down(down(down(2.0 / r_high) - 1.0) + down(pull))
    crossing = down(down(math.sqrt(max(0.0, square))) / r_high)
    kappa = max(frequency, crossing)
    return math.inf if rho == math.inf else down(kappa * rho)


def prove(bound=BOUND, e_max=E_MAX, e_cut=E_CUT):
    """(boxes, cuts, least lower bound over the boxes): every box of the domain clears `bound`,
    or ArithmeticError names the box that could not be made to."""
    top = up(math.pi)
    stack = [(0.0, e_max, 0.0, e_cut), (0.0, e_max, e_cut, top), (e_max, 1.0, e_cut, top)]
    boxes = cuts = 0
    least = math.inf
    while stack:
        e1, e2, a1, a2 = stack.pop()
        low = box_low(e1, e2, a1, a2)
        if low >= bound:
            boxes += 1
            least = min(least, low)
            continue
        if max(e2 - e1, a2 - a1) < SMALLEST:
            raise ArithmeticError(f"unproven at e in [{e1}, {e2}], E in [{a1}, {a2}]: {low}")
        cuts += 1
        if a2 - a1 > 4.0 * (e2 - e1):
            middle = 0.5 * (a1 + a2)
            stack += [(e1, e2, a1, middle), (e1, e2, middle, a2)]
        else:
            middle = 0.5 * (e1 + e2)
            stack += [(e1, middle, a1, a2), (middle, e2, a1, a2)]
    return boxes, cuts, least


# Hyperbolas (A5.32). Units |a| = 1, G M = 1, n = 1; F the hyperbolic anomaly, F >= 0 by the
# symmetry F -> -F. r = e cosh F - 1, v^2 = 2 / r + 1, r' = e sinh F / r, M = e sinh F - F; the
# branch F(M) through the real motion is analytic off the slits {i y : |y| >= c}, c = tan psi -
# psi = sqrt(e^2 - 1) - arccos(1 / e), so rho = sqrt(M^2 + c^2) (docs/notes/tier_notes/tier5.md, "The
# step's turn", On a hyperbola). Boxes cover e in [1, H_LARGE], F in [0, H_TAIL], less the
# near-radial corner e < 1 + H_DELTA, F < H_CUT, which corner_low covers; tail_low covers
# F >= H_TAIL and large_low e >= H_LARGE: every e >= 1 and every F.
H_DELTA = 0.1  # A5.32: the corner lemma's reach in e - 1
H_CUT = 0.5  # A5.32: the corner lemma's reach in F
H_TAIL = 4.0  # A5.32: past this F the tail lemma
H_LARGE = 12.0  # A5.32: past this e the large-eccentricity lemma


def c_low(e):
    """A lower bound of c = sqrt(e^2 - 1) - arccos(1 / e), which rises with e (0 at e = 1)."""
    if e <= 1.0:
        return 0.0
    root = down(math.sqrt(max(0.0, down(down(e * e) - 1.0))))
    angle = up(math.acos(max(-1.0, down(1.0 / e))), LIBM)  # arccos falls: the largest angle
    return max(0.0, down(root - angle))


def hyperbola_box_low(e1, e2, f1, f2):
    """A lower bound of kappa rho over e in [e1, e2] (e1 >= 1), F in [f1, f2] (0 <= f1)."""
    sinh1 = max(0.0, down(math.sinh(f1), LIBM))
    m_low = max(0.0, down(down(e1 * sinh1) - f1))  # M rises with e and with F
    c = c_low(e1)
    rho = down(math.sqrt(down(down(m_low * m_low) + down(c * c))))
    r_high = up(up(e2 * up(math.cosh(f2), LIBM)) - 1.0)  # r rises with e and with F
    frequency = down(1.0 / up(r_high * up(math.sqrt(r_high))))
    rate = down(down(e1 * sinh1) / r_high)  # r' = e sinh F / r, at least
    square = down(down(down(2.0 / r_high) + 1.0) + down(3.0 * down(rate * rate)))
    crossing = down(down(math.sqrt(square)) / r_high)
    return down(max(frequency, crossing) * rho)


def tail_low(f):
    """kappa rho >= sqrt(1 + 3 tanh^2 F) (tanh F - F / cosh F) for every e >= 1 and every F
    past f: v >= 1, r' >= tanh F, M / r >= tanh F - F / cosh F, each rising with F."""
    t = down(math.tanh(f), LIBM)
    first = down(math.sqrt(down(1.0 + down(3.0 * down(t * t)))))
    second = down(t - up(f / down(math.cosh(f), LIBM)))
    return down(first * second)


def large_low(e):
    """kappa rho >= 1 - (1 + pi / 2) / e for every e' >= e and every F: kappa >= 1 / r,
    r <= e cosh F, c >= e - 1 - pi / 2 and M >= (1 - 1 / e) sinh F."""
    return down(1.0 - up(up(1.0 + up(up(math.pi) / 2.0)) / e))


def corner_g_low(x1, x2, delta=H_DELTA):
    """A lower bound over x in [x1, x2] of the corner's scaled bound
    G(x) = 2^(3/2) sqrt(2 + 8 x) sqrt((sqrt(x) / 2 + x^(3/2) / 6)^2 + 1 / (9 (1 + delta)^3))
    / (1 + x)^2: its rising parts at x1, the falling one at x2."""
    root = down(math.sqrt(x1))
    reach = down(down(root / 2.0) + down(down(x1 * root) / 6.0))
    floor = down(1.0 / up(9.0 * up(up(up(1.0 + delta) * up(1.0 + delta)) * up(1.0 + delta))))
    spread = down(math.sqrt(down(down(reach * reach) + floor)))
    speed = down(math.sqrt(down(2.0 + down(8.0 * x1))))
    top = down(down(down(math.sqrt(8.0)) * speed) * spread)
    return down(top / up(up(1.0 + x2) * up(1.0 + x2)))


def corner_low(bound=BOUND, delta=H_DELTA, cut=H_CUT):
    """A lower bound of kappa rho over e in [1, 1 + delta], F in [0, cut]: min G / cosh^2(cut),
    G over x = F^2 / (2 (e - 1)) in [0, 1] by boxes, at least 4/3 past 1 and at e = 1."""
    cosh = up(math.cosh(cut), LIBM)
    stretch = up(cosh * cosh)
    stack, least = [(0.0, 1.0)], down(4.0 / 3.0)
    while stack:
        x1, x2 = stack.pop()
        low = corner_g_low(x1, x2, delta)
        if down(low / stretch) >= bound:
            least = min(least, low)
            continue
        if x2 - x1 < SMALLEST:
            raise ArithmeticError(f"corner unproven at x in [{x1}, {x2}]: {low}")
        stack += [(x1, 0.5 * (x1 + x2)), (0.5 * (x1 + x2), x2)]
    return down(least / stretch)


def prove_hyperbolas(bound=BOUND):
    """(boxes, cuts, least box bound, corner, tail, large): every hyperbola e >= 1 at every place
    clears `bound`, or ArithmeticError names the box or lemma that does not."""
    lemmas = corner_low(bound), tail_low(H_TAIL), large_low(H_LARGE)
    for name, low in zip(("corner", "tail", "large"), lemmas):
        if low < bound:
            raise ArithmeticError(f"the {name} lemma gives {low}, under {bound}")
    edge = 1.0 + H_DELTA
    stack = [(1.0, edge, H_CUT, H_TAIL), (edge, H_LARGE, 0.0, H_TAIL)]
    boxes = cuts = 0
    least = math.inf
    while stack:
        e1, e2, f1, f2 = stack.pop()
        low = hyperbola_box_low(e1, e2, f1, f2)
        if low >= bound:
            boxes += 1
            least = min(least, low)
            continue
        if max(e2 - e1, f2 - f1) < SMALLEST:
            raise ArithmeticError(f"unproven at e in [{e1}, {e2}], F in [{f1}, {f2}]: {low}")
        cuts += 1
        if f2 - f1 > e2 - e1:
            middle = 0.5 * (f1 + f2)
            stack += [(e1, e2, f1, middle), (e1, e2, middle, f2)]
        else:
            middle = 0.5 * (e1 + e2)
            stack += [(e1, middle, f1, f2), (middle, e2, f1, f2)]
    return (boxes, cuts, least) + lemmas


def sampled(e, places=8000):
    """The least kappa rho over `places` evenly spaced anomalies of the ellipse e, in floats,
    and omega rho at periapsis: an estimate, beside the proof."""
    s = math.inf if e == 0.0 else math.acosh(1.0 / e) - math.sqrt(1.0 - e * e)

    def product(anomaly):
        r = 1.0 - e * math.cos(anomaly)
        rate = e * math.sin(anomaly) / r
        kappa = max(r**-1.5, math.sqrt(2.0 / r - 1.0 + 3.0 * rate * rate) / r)
        mean = anomaly - e * math.sin(anomaly)
        return kappa * math.hypot(min(mean, 2.0 * math.pi - mean), s)

    least = min((product(2.0 * math.pi * (j + 0.5) / places), j) for j in range(places))
    periapsis = (1.0 - e) ** -1.5 * s
    return least[0], 2.0 * math.pi * (least[1] + 0.5) / places, periapsis


def main(argv):
    """The proof, or with --table the sampled table."""
    if "--table" in argv:
        print("ellipse e   least kappa rho (sampled)   at E   omega rho at periapsis")
        for e in (0.0001, 0.1, 0.5, 0.8, 0.95, 0.99, 0.999, 0.9999, 0.99999):
            least, at, periapsis = sampled(e)
            print(f"{e!s:<10} {least:12.4f} {at:18.3f} {periapsis:12.4f}")
        return
    if "--hyperbolas" in argv:
        start = time.process_time()
        boxes, cuts, least, corner, tail, large = prove_hyperbolas()
        seconds = time.process_time() - start
        print(f"proven: kappa rho >= {BOUND} on every hyperbola, e >= 1, F >= 0; {boxes} boxes, "
              f"{cuts} cuts, {seconds:.2f} s; least box bound {least:.6f}; corner lemma "
              f"{corner:.4f}, tail {tail:.4f}, large e {large:.4f}")  # fmt: skip
        return
    start = time.process_time()
    boxes, cuts, least = prove()
    seconds = time.process_time() - start
    print(f"proven: kappa rho >= {BOUND} on e in [0, 1], E in [0, pi], less e > {E_MAX}, "
          f"E < {E_CUT}; {boxes} boxes, {cuts} cuts, {seconds:.1f} s; least box bound "
          f"{least:.6f}; half the bound {BOUND / 2}")  # fmt: skip


if __name__ == "__main__":
    main(sys.argv[1:])
