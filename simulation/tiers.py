"""The tier labels in their order: 0 to 10, then 11a to 11d, 12, 13a, 13b, 14a to 14e, 15a to 15d, 16a to 16c,
17a to 17d, 18a to 18d, 19 (docs/plans/tier15_onward.md). A tier is named by its number, or by its number and a
letter for a sub-tier: 11a, 13b. The order is the list's: a label is compared by its position, never as a number,
so that 11a comes after 10 and before 11b.

The names of the tiers are the presentation's (viz/tiers.py reads these labels and attaches the names); the
language and the presets read the order from here.
"""

LABELS = (
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
    "11a", "11b", "11c", "11d", "12", "13a", "13b",
    "14a", "14b", "14c", "14d", "14e",
    "15a", "15b", "15c", "15d",
    "16a", "16b", "16c",
    "17a", "17b", "17c", "17d",
    "18a", "18b", "18c", "18d",
    "19",
)


def key(tier):
    """A tier as the label that names it: 7 and "7" give "7", " 11A " gives "11a"."""
    return str(tier).strip().lower()


def position(tier):
    """A tier's place in LABELS, the order it is compared by. Raises ValueError for a label not in the list."""
    label = key(tier)
    if label not in LABELS:
        raise ValueError(f"{tier!r} is not a tier label; the labels are {', '.join(LABELS)}")
    return LABELS.index(label)


def later_of(first, second):
    """The later of two tiers, by position, as the label that names it."""
    return key(first) if position(first) >= position(second) else key(second)
