### The question

A speed is the limit of distance over time as the time shrinks, and it can take any real value because a place can (A0.2). In this world a place is a whole number of cells 1 mm long and the clock ticks every 1 ms. Which speeds can a body have, and when do two bodies reach 100 m?

### The calculator's answer

On the lattice a speed is a whole number of cells per tick: 1 cell per tick is 1 m/s, the slowest speed that moves; 10 cells per tick is 10 m/s; 0.5 m/s would be half a cell, which is no place. The fast body covers 100 000 cells in 10 000 ticks, 10 s; the slow one in 100 000 ticks, 100 s.

### In the scene

One axis with A0.2 bent to a cell of 1 mm and a step of 1 ms. Fast starts at 0 m at 10 m/s, Slow at 0 m at 1 m/s, each with a watch at 100 m; the run stops at the slow watch. A body at 0.5 m/s, or one starting half a cell from a cell's edge, is refused as it is added, naming A0.2.

### Look

At t = 10 s, the fast body crosses 100 m, its place having moved in jumps of 10 cells.

At t = 100 s, the slow body crosses 100 m. The velocity column has read 10 m/s and 1 m/s throughout and nothing between.

### What it shows

On the lattice the speeds form a ladder of steps of 1 m/s. At speeds on the ladder the motion matches our universe's run step for step; the worlds differ in which speeds exist. As the cell shrinks the ladder's rungs close up: a cell of 1 µm with the same tick allows speeds in steps of 1 mm/s, and the limit is the continuum of our universe.

### Try

Set the cell to 0.5 mm: speeds come in steps of 0.5 m/s, and 0.5 m/s is allowed. Set it to 3 mm: 10 m/s is 3.33 cells a tick and is refused. Set the cell to 0 m, ours: every speed is allowed again.

### Where the model stops

An alternate universe (A0.2 bent); no experiment has found a least length of space, down to the scales probed by colliders.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
scene.bend("A0.2", decimal("0.001", METRE))  # a lattice of cells 1 mm long
fast = scene.add_object("Fast", x=decimal("0", METRE), v=decimal("10", METRE_PER_SECOND),
                        a=0.0 * METRE_PER_SECOND_SQUARED)
slow = scene.add_object("Slow", x=decimal("0", METRE), v=decimal("1", METRE_PER_SECOND),
                        a=0.0 * METRE_PER_SECOND_SQUARED)
scene.watch_position(fast.id, decimal("100", METRE))
scene.stop_when(scene.watch_position(slow.id, decimal("100", METRE)))
```

### Sources

The definition of a speed as a limit of place over time (Newton's *Principia*, Book I, Lemma 1; Leibniz and Newton's calculus); the lattice is this project's labelled choice (cell 1 mm, tick 1 ms, A0.2 bent), logged in `docs/notes/tier_notes/tier0.md`, entry 37.
