### The question

Zeno's race cuts Achilles' catch-up into endless stages: Achilles runs the 100 m of the tortoise's head start, the tortoise has moved 10 m, Achilles runs those 10 m, and so on, each stage a tenth of the one before. In our universe the stages are infinitely many and their times sum to a finite 11.1111 s. What becomes of the stages if space is a lattice of cells (A0.2 bent)?

### The calculator's answer

Achilles at 10 m/s starts at 0 m; the tortoise at 1 m/s starts at 100 m. The stage gaps are 100, 10, 1, 0.1, 0.01 and 0.001 m, with stage times 10, 1, 0.1, 0.01, 0.001 and 0.0001 s, summing to 11.1111 s. The next gap, 0.1 mm, is a tenth of a 1 mm cell and has no stage on the lattice. In cells, Achilles gains nine cells a tick: the gap is 100 000 cells, then 99 991, and after 11 111 ticks it is 1 cell; after the next tick it is minus 8 cells. They never share a cell, and the meeting lies in the tick between 11.111 s and 11.112 s, which holds 100 / 9 = 11.1111 s.

### In the scene

One axis, stepped every 1 ms, cell 1 mm. Achilles at 0 m and 10 m/s, the tortoise at 100 m and 1 m/s, a watch for their meeting, a stop at it. The scene stops after 11 112 steps at t = 11.112 s: Achilles at 111.12 m, the tortoise at 111.112 m. The meeting watch reports a window of 11.1115 ± 0.00051 s, validated against the calculator.

### Look

At t = 10 s stage 0 ends and the tortoise stands at 110 m. At t = 11 s the gap is 1.1 m; at 11.1 s it is 1.1 cm; at 11.11 s, 1.1 mm.

At t = 11.111 s the gap is one cell. At t = 11.112 s Achilles has passed the tortoise by 8 cells: the stop's window is the single tick from 11.111 s to 11.112 s.

### What it shows

The infinite series is the calculator's answer, and the lattice's is a finite count of ticks: 11 112. The sum of the stage times is the time of the continuum, 11.1111 s, to within the tick, so the lattice reaches the same answer by finitely many steps. Zeno's paradox needs places finer than any cell; this universe has none, and Achilles passes between two ticks. The continuum is the limit of the cell going to zero: with a cell of 0.5 mm and a tick of 0.5 ms the bracket narrows to a tick of 0.5 ms around the same 11.1111 s.

### Try

Halve the cell and the tick together: the window halves. Give the tortoise 0.5 m/s: refused at the call (half a cell a tick, A0.2). Unbend A0.2: the watch finds the root of the calculator, with a window of one step of the stepping, and the stages go on without end.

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
