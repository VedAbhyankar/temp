### The question

A speed is a limit of place over time: x(t + h) minus x(t), over h, as h goes to zero. It takes every real value only because a place can be any real number (A0.2). What speeds exist if a place cannot? This world bends A0.2 to a lattice of cells 1 mm long, with a tick of 1 ms, and asks which speeds a body can have and when two bodies reach 100 m.

### The calculator's answer

On the lattice a speed is a whole number of cells a tick. A body at 10 m/s moves 0.01 m = 10 cells a tick; one at 1 m/s moves 1 cell a tick, the slowest body that moves; one at 0.5 m/s would move half a cell, which is no place. The fast body covers 100 m = 100 000 cells in 10 000 ticks, 10 s; the slow one in 100 000 ticks, 100 s. Both are exact: the cell is the least count of the place, and the run's range adds only the float's rounding.

### In the scene

One axis, stepped every 1 ms, bent before the run to a cell of 1 mm (`scene.bend("A0.2", ...)`). Two bodies start at 0 m: Fast at 10 m/s and Slow at 1 m/s, each with a watch at 100 m. The scene stops at the slow watch. A body at 0.5 m/s, or one starting 0.0005 m from the origin, is refused when it is added, naming A0.2: "only whole cells a tick exist". In our universe (A0.2 at 0 m, continuous) the same call is accepted.

### Look

At t = 10 s the fast body crosses 100 m: the run's window for the event is 10 ± 0.0011 s, one tick wide and validated against the calculator. Its place has moved in jumps of 10 cells.

At t = 100 s the slow body crosses 100 m: window 100 ± 0.0011 s, validated. The place column moves in multiples of 1 mm; the velocity column reads 10 m/s and 1 m/s and nothing between.

### What it shows

On the lattice the speeds 10 m/s and 1 m/s are two points of the line of speeds, where the continuum has every point between them; the phase portrait (place against velocity) shows two points where our universe shows a surface. The limit that defines v = dx/dt is the cell going to zero: with a cell of 1 um and a tick of 1 ms the slowest speed falls to 1 mm/s, and the lattice approaches the line. Nothing about a body at a whole number of cells a tick differs from our universe's run, so this universe cannot be told from ours at any speed that is a whole number of cells a tick; it differs in which speeds exist.

### Try

Set the cell to 0.5 mm: the slow body is two cells a tick, the speeds that exist are multiples of 0.5 m/s, and 0.5 m/s is allowed. Set the cell to 3 mm: 10 m/s is 3.33 cells a tick and is refused. Unbend A0.2 (the cell 0 m is ours): every speed is allowed again.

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
