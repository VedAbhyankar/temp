"""A reading made once for each state of the scene.

A reading of the scene (the snapshot, the system's totals, the laws, the frame's rows) is an exact
function of the scene's state, and the state is named by `Scene.state_key()`: the scene and the
count of the calls that may have changed it (a step, an edit by any public call; scene.py). So a
reading taken twice at one key is one reading: the first is kept and given again, and the next call
that changes the state, a step or an edit, makes the key new and the reading is taken afresh. The
value is the one the function computes, with the ranges it computes; nothing is rounded or
interpolated, and no reading is kept across a change.

The key is read before the reading is taken, so a reading that itself counted a call would be kept
under a key already out of date, and not given again: the cost is a reading taken again.
The kept value is the object the function returned; a caller does not change it.
"""

import functools
import weakref

_KEPT = weakref.WeakKeyDictionary()  # scene -> {function name: (key, value)}; a copy has its own


def state_cached(read):
    """`read(scene)`, taken once for each state of the scene (state_key)."""
    name = read.__qualname__

    @functools.wraps(read)
    def once_per_state(scene):
        key = scene.state_key()
        kept = _KEPT.get(scene)
        if kept is None:
            kept = _KEPT[scene] = {}
        found = kept.get(name)
        if found is not None and found[0] == key:
            return found[1]
        value = read(scene)
        kept[name] = (key, value)
        return value

    once_per_state.uncached = read
    return once_per_state


def state_value(scene, name, compute):
    """`compute()`, taken once for each state of the scene under `name` (a hashable): the
    per-argument form of `state_cached`, for a reading that takes a body's id."""
    key = scene.state_key()
    kept = _KEPT.get(scene)
    if kept is None:
        kept = _KEPT[scene] = {}
    found = kept.get(name)
    if found is not None and found[0] == key:
        return found[1]
    value = compute()
    kept[name] = (key, value)
    return value
