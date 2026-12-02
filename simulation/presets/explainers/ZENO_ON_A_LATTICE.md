### The question

Zeno cuts Achilles's catch-up into endless stages, each a tenth of the one before: in our universe infinitely many, their times summing to 11.1111 s. What becomes of the stages if space is a lattice of 1 mm cells and time ticks every 1 ms (A0.2 bent)?

### The calculator's answer

Achilles at 10 m/s starts at 0 m; the tortoise at 1 m/s at 100 m. The stage gaps are 100, 10, 1, 0.1, 0.01 and 0.001 m; the next, 0.1 mm, is a tenth of a cell and has no place on the lattice. In cells, Achilles gains 9 cells a tick on a gap of 100 000: after 11 111 ticks the gap is 1 cell, and one tick later it is −8. They never share a cell, and the meeting falls in the tick from 11.111 s to 11.112 s, which holds 100/9 = 11.1111 s.

### In the scene

One axis, cell 1 mm, step 1 ms. Achilles at 0 m at 10 m/s, the Tortoise at 100 m at 1 m/s, and a meeting watch that stops the run.

### Look

At t = 10 s, the first stage ends with the tortoise at 110 m; at 11 s the gap is 1.1 m, at 11.1 s 1.1 cm, at 11.11 s 1.1 mm.

At t = 11.111 s, the gap is one cell.

At t = 11.112 s, Achilles is 8 cells past the tortoise, at 111.12 m to its 111.112 m, and the run stops.

### What it shows

On the lattice Zeno's stages are finite in number: six of them, then a single tick in which Achilles passes. The count of ticks, 11 112, reaches the continuum's 11.1111 s to within the tick, so the lattice and the continuum agree on the meeting and differ in whether the stages end.

### Try

Halve the cell and the tick together: the meeting's window halves. Give the tortoise 0.5 m/s: refused as it is added, half a cell a tick (A0.2).

### Where the model stops

An alternate universe (A0.2 bent); no experiment has found a least length of space.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
scene.bend("A0.2", decimal("0.001", METRE))
achilles = scene.add_object("Achilles", x=decimal("0", METRE), v=decimal("10", METRE_PER_SECOND),
                            a=0.0 * METRE_PER_SECOND_SQUARED)
tortoise = scene.add_object("Tortoise", x=decimal("100", METRE), v=decimal("1", METRE_PER_SECOND),
                            a=0.0 * METRE_PER_SECOND_SQUARED)
scene.stop_when(scene.watch_meeting(achilles.id, tortoise.id))
```

### Sources

Zeno's Achilles and the tortoise (Aristotle, *Physics* VI.9, 239b); the stage table of ACHILLES_AND_THE_TORTOISE beside the lattice's six stages; the lattice is this project's labelled choice (A0.2 bent), logged in `docs/notes/tier_notes/tier0.md`, entry 37.
