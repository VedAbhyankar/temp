"""The broad phase: which pairs of bodies might touch (A7.2).

Every pair is tried, N (N - 1) / 2 of them: at Tier 7 a scene holds a few
bodies, and a faster search waits for a scene too slow without it. A pair goes
on to the narrow phase unless its bounding boxes are surely apart: on some axis
the top of one box lies surely below the bottom of the other, the one range
wholly beneath the other. Boxes whose ranges leave it undecided go on, since
the narrow phase decides whether the shapes touch: passing a pair on costs
time, and drops no contact. Two static bodies never meet: neither moves.
"""


def apart(first, second):
    """Whether two bounding boxes, each (low, high), are surely apart: on some
    axis one's high end lies surely below the other's low end (A7.2)."""
    (low_a, high_a), (low_b, high_b) = first, second
    return any(
        high_a[i].upper < low_b[i].lower or high_b[i].upper < low_a[i].lower
        for i in range(low_a.axes)
    )


def pairs(boxes, fixed):
    """The pairs (i, j), i < j, of bodies whose bounding boxes `boxes` are not
    surely apart, every pair tried once; `fixed[i]` says body i is static, and two
    static bodies are never paired (A7.2)."""
    found = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if fixed[i] and fixed[j]:  # A7.2: neither moves
                continue
            if not apart(boxes[i], boxes[j]):  # A7.2
                found.append((i, j))
    return found
