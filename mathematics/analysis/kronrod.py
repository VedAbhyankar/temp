"""Definite integrals by adaptive Gauss-Kronrod quadrature: the `integral` of the equation row (annex C.7).

The 15-point Kronrod rule K15 extends the 7-point Gauss rule G7 on the same panel: its nodes hold G7's and eight more,
so one panel's 15 values of the integrand give both sums (Kronrod 1965; the table of QUADPACK's qk15, Piessens et al.
1983). G7 is exact for polynomials of degree 13 and K15 for degree 22. On a panel of width h, |K15 - G7| is the error
of G7, of order h^14, and bounds the error of K15, of order h^23, from above where the integrand is smooth on the
panel: it is the error estimate kept here, labelled as an estimate (the bound is unproven).

The adaptive rule splits the panel with the largest estimate in two until the sum of the estimates is below
max(atol, rtol |I|), or refuses after LIMIT panels (A10.45). The nodes are interior, so an integrand with an
integrable singularity at an end (sqrt(x), exp(-1/sqrt(x))) is never evaluated there.

The integrand may itself hold an integral: the rule is called within the integrand, each with its own panels.
"""

TIER = (10, "")  # the tier that introduced this module: the equation row's laws with no action

import math

NODES = (0.991455371120812639206854697526329, 0.949107912342758524526189684047851,
         0.864864423359769072789712788640926, 0.741531185599394439863864773280788,
         0.586087235467691130294144845693013, 0.405845151377397166906606412076961,
         0.207784955007898467600689403773245, 0.0)
KRONROD = (0.022935322010529224963732008058970, 0.063092092629978553290700663189204,
           0.104790010322250183839876322541518, 0.140653259715525918745189590510238,
           0.169004726639267902826583426598550, 0.190350578064785409913256402421014,
           0.204432940075298892414161999234649, 0.209482141084727828012999174891714)
GAUSS = (0.129484966168869693270611432679082, 0.279705391489276667901467771423780,
         0.381830050505118944950369775488975, 0.417959183673469387755102040816327)  # at NODES[1], [3], [5], [7]
LIMIT = 2000  # A10.45: the panels an integral may use
RTOL = [1e-14]  # the relative tolerance; a run sets a thousandth of its own for its integrals (A10.45)


class QuadratureError(ValueError):
    """An integral the rule does not bring within its tolerance, or an integrand outside its domain."""


def panel(f, a, b):
    """(K15, |K15 - G7|, K15 of |f|) on [a, b]."""
    centre, half = 0.5 * (a + b), 0.5 * (b - a)
    fc = f(centre)
    kronrod, gauss, size = KRONROD[7] * fc, GAUSS[3] * fc, KRONROD[7] * abs(fc)
    for j in range(7):
        x = half * NODES[j]
        f1, f2 = f(centre - x), f(centre + x)
        kronrod += KRONROD[j] * (f1 + f2)
        size += KRONROD[j] * (abs(f1) + abs(f2))
        if j % 2 == 1:
            gauss += GAUSS[j // 2] * (f1 + f2)
    return kronrod * half, abs((kronrod - gauss) * half), abs(size * half)


def _heap_push(heap, item):
    """Push `item` onto min-heap `heap` (pure math module, zero extra imports)."""
    heap.append(item)
    idx = len(heap) - 1
    while idx > 0:
        parent = (idx - 1) >> 1
        if heap[idx][0] < heap[parent][0]:
            heap[idx], heap[parent] = heap[parent], heap[idx]
            idx = parent
        else:
            break


def _heap_pop(heap):
    """Pop and return the smallest item from min-heap `heap`."""
    top = heap[0]
    last = heap.pop()
    if heap:
        heap[0] = last
        n = len(heap)
        idx = 0
        while True:
            left = (idx << 1) + 1
            right = left + 1
            smallest = idx
            if left < n and heap[left][0] < heap[smallest][0]:
                smallest = left
            if right < n and heap[right][0] < heap[smallest][0]:
                smallest = right
            if smallest == idx:
                break
            heap[idx], heap[smallest] = heap[smallest], heap[idx]
            idx = smallest
    return top


def integral(f, a, b, rtol=None, atol=0.0):
    """(I, error) of the integral of f from a to b, b < a allowed (the integral's sign turns). A10.45: refused where
    LIMIT panels do not bring the estimate below max(atol, rtol |I|), or where f is not finite at a node."""
    rtol = RTOL[0] if rtol is None else rtol
    if a == b:
        return 0.0, 0.0
    try:
        value, error, size = panel(f, a, b)
        heap = [(-error, a, b, value, size)]  # min-heap keyed by -error
        total, spread, mass = value, error, size
        count = 1
        # the rounding floor: the sums' own rounding, a few ulps of the integral of |f| (an integral of 0 by
        # cancellation stops there)
        while spread > max(atol, rtol * abs(total), 1e-15 * mass):
            if count >= LIMIT:  # A10.45: the panels an integral may use
                raise QuadratureError(f"the integral from {a:.6g} to {b:.6g} does not reach a relative error of "
                                      f"{rtol:.0e} in {LIMIT} panels (estimate {spread:.3g} of {total:.6g})")
            e, lo, hi, v, m = _heap_pop(heap)
            mid = 0.5 * (lo + hi)
            v1, e1, m1 = panel(f, lo, mid)
            v2, e2, m2 = panel(f, mid, hi)
            _heap_push(heap, (-e1, lo, mid, v1, m1))
            _heap_push(heap, (-e2, mid, hi, v2, m2))
            total += v1 + v2 - v
            spread += e1 + e2 + e
            mass += m1 + m2 - m
            count += 1
        total = math.fsum(item[3] for item in heap)
        spread = math.fsum(-item[0] for item in heap)
    except (ZeroDivisionError, OverflowError) as error:
        raise QuadratureError(f"the integrand leaves its domain between {a:.6g} and {b:.6g} ({error})") from None
    if not math.isfinite(total):
        raise QuadratureError(f"the integral from {a:.6g} to {b:.6g} is not finite")
    return total, spread


def value(f, a, b):
    """The integral alone, at the present tolerance (the form an emitted expression calls)."""
    return integral(f, a, b)[0]
