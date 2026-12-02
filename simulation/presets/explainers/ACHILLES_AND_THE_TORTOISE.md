### The question

Achilles runs at 10 m/s; a tortoise, given 100 m of start, crawls at 1 m/s. Zeno of Elea argued that Achilles never passes it. By the time he reaches the place the tortoise started from, it has moved on; by the time he reaches that place, it has moved on again; and so on without end. Infinitely many steps, each taking some time: how can they ever be done? When, and where, does Achilles draw level?

### The calculator's answer

Zeno's steps can be timed one by one. Achilles reaches the tortoise's start, 100 m, at 10 s; the tortoise is then at 110 m. He reaches 110 m 1 s later, when it is at 111 m; 111 m after another 0.1 s; and so on. Each step takes a tenth of the time of the one before, because the tortoise covers a tenth of what Achilles covers in the same time. The steps' times form a geometric series of ratio 1/10:

t = 10 s × (1 + 1/10 + 1/100 + …) = 10 s / (1 − 1/10) = 100/9 s = 11.111… s.

The series has infinitely many terms and a finite sum. Its partial sums, 10, 11, 11.1, 11.11 s, …, rise toward 100/9 s and stay below it, each closer than the last.

The same moment comes from the two positions directly. Achilles is at x_A = 10t, the tortoise at x_T = 100 + t (x in metres, t in seconds). They are level when 10t = 100 + t, so 9t = 100 and t = 100/9 s, at 111.1 m. The gap closes at the difference of the speeds, 9 m/s, and Zeno's infinitely many steps are that one stretch of 100/9 s, cut into ever smaller pieces.

### In the scene

Achilles starts at 0 m at 10 m/s, the Tortoise at 100 m at 1 m/s, both on one line, neither speeding up. Four watches mark when Achilles reaches 100, 110, 111 and 111.1 m, the first four of Zeno's places; a fifth asks when he meets the tortoise, and the run stops there. The clock steps every millisecond.

### Look

At t = 10 s, Achilles reaches 100 m, where the tortoise started. The tortoise is now at 110 m, 10 m ahead.

At t = 11 s, Achilles reaches 110 m; the tortoise is at 111 m, 1 m ahead. This step of Zeno's took 1 s.

At t = 11.1 s, Achilles reaches 111 m; the tortoise is at 111.1 m, 0.1 m ahead, after a step of 0.1 s.

At t = 11.11 s, Achilles reaches 111.1 m and the tortoise is 1 cm ahead. The next of Zeno's steps would take 1 ms, the length of one tick of the scene's clock, and the one after it a tenth of a tick: from here the clock cannot tell Zeno's steps apart.

At t = 11.112 s, the meeting is noticed and the run stops. The watch places it between 11.111 s and 11.112 s, around the 100/9 s = 11.1111 s worked out above, at 111.11 m. In that last tick Achilles passes the tortoise: he now reads 111.12 m to the tortoise's 111.112 m.

### What it shows

Infinitely many steps take a finite time when each is a fixed fraction of the last: the series converges. Zeno counts the steps; the sum of their times, 100/9 s, is where the meeting happens. The clock of the scene meets the paradox from the other side: it cuts the run into 11 112 equal steps of 1 ms, and the meeting falls inside one of them.

### Try

Give the tortoise 5 m/s. Each of Zeno's steps now takes half the time of the last, 10, 5, 2.5 s, …, and the meeting comes at 10 s / (1 − 1/2) = 20 s, at 200 m. Give it 10 m/s and the steps never shrink: the gap stays 100 m and the meeting watch never fires (CHASE_AT_EQUAL_SPEEDS).

### Where the model stops

Both runners are points moving at speeds that never vary (A0.13); a real Achilles needs a stride and some seconds to reach 10 m/s.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
achilles = scene.add_object(
    "Achilles",
    x=0.0 * METRE,
    v=decimal("10", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
tortoise = scene.add_object(
    "Tortoise",
    x=decimal("100", METRE),
    v=decimal("1", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
for place in ("100", "110", "111", "111.1"):
    scene.watch_position(achilles.id, decimal(place, METRE))
scene.stop_when(scene.watch_meeting(achilles.id, tortoise.id))
```

### Sources

Aristotle, *Physics*, Book VI, chapter 9, 239b14 (Zeno's Achilles); MIT 18.01 Fall 2006 (Jerison), Lec. 37, "Infinite Series" (recorded in 2007, its notes numbered lecture 36: the geometric series and its sum); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion along a line).
