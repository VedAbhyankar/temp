"""The events of a gas in time order: a binary heap written here, on the math module alone.

An entry is a tuple whose first item is its moment, a plain number of seconds, and whose
second is a running number: two entries at one moment come out in the order pushed, so
a run is the same, bit for bit, every time (A12.4).
"""

TIER = (12, "")  # the tier that introduced this module


class EventHeap:
    """A binary heap of tuples, the earliest first."""

    __slots__ = ("_items",)

    def __init__(self):
        self._items = []

    def __len__(self):
        return len(self._items)

    def push(self, entry):
        """Add an entry, sifting it up to its place."""
        items = self._items
        items.append(entry)
        child = len(items) - 1
        while child:
            parent = (child - 1) >> 1
            if items[parent] <= entry:
                break
            items[child] = items[parent]
            child = parent
        items[child] = entry

    def peek(self):
        """The earliest entry, left in place; None when the heap is empty."""
        return self._items[0] if self._items else None

    def pop(self):
        """Remove and return the earliest entry."""
        items = self._items
        last = items.pop()
        if not items:
            return last
        first = items[0]
        size = len(items)
        parent = 0
        while True:
            child = 2 * parent + 1
            if child >= size:
                break
            if child + 1 < size and items[child + 1] < items[child]:
                child += 1
            if last <= items[child]:
                break
            items[parent] = items[child]
            parent = child
        items[parent] = last
        return first

    def clear(self):
        self._items = []
