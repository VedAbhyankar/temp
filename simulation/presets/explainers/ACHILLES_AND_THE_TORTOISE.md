### The question

Achilles runs at 10 m/s; a tortoise, given 100 m of start, crawls at 1 m/s. Zeno of Elea argued that Achilles never passes it. By the time he reaches the place the tortoise started from, it has moved on; by the time he reaches that place, it has moved on again; and so on without end. Infinitely many steps, each taking some time: how can they ever be done? When, and where, does Achilles draw level?

### The calculator's answer

Two answers, one number. The first is Zeno's own sum. Achilles reaches the tortoise's start, 100 m, at 10 s, when the tortoise is at 110 m. He reaches 110 m at 11 s, when it is at 111 m; 111 m at 11.1 s; 111.1 m at 11.11 s. Each step takes a tenth of the one before, so the steps' times add as a geometric series:

t = 10 s × (1 + 1/10 + 1/100 + …) = 10 s / (1 − 1/10) = 100/9 s = 11.111… s.

The series has infinitely many terms and a finite sum, since its partial sums, 10, 11, 11.1, 11.11, … s, rise toward 100/9 s and stay below it, each closer than the last. The second answer is the meeting: set Achilles's position 10t equal to the tortoise's 100 + t, so 9t = 100 and t = 100/9 s, at 111.11… m. The gap closes at 10 − 1 = 9 m/s, and Zeno's infinitely many steps are the one stretch of 100/9 s, cut into pieces.

### In the scene

A line. Achilles at x = 0 m moving at 10 m/s; the Tortoise at 100 m moving at 1 m/s; neither accelerates. One clock steps both every millisecond. Four watches ask when Achilles reaches 100, 110, 111 and 111.1 m, the first four of Zeno's places, and a fifth when he meets the tortoise, where the scene stops.

### Look

At t = 10 s, Achilles reaches 100 m, the tortoise's start; the event's window runs from 9.9989 to 10.0011 s and holds the calculator's 10 s, so it is validated. The tortoise is at 110 m, 10 m ahead.

At t = 11 s, Achilles reaches 110 m; the tortoise is at 111 m, 1 m ahead. The step took 1 s.

At t = 11.1 s, Achilles reaches 111 m; the tortoise is at 111.1 m, 0.1 m ahead. The step took 0.1 s.

At t = 11.11 s, Achilles reaches 111.1 m; the tortoise is at 111.11 m, 0.01 m ahead. Each window is 2.2 ms wide, so the sandbox could tell two more of Zeno's steps apart before they merge into one step of the clock.

At t = 11.112 s, the meeting is noticed. Its window runs from 11.11099 to 11.11201 s (11.1115 ± 0.00051 s) and holds the calculator's 11.1111 s. At the noticed step, 11.112 s, Achilles is at 111.12 m and the tortoise at 111.112 m; the calculator's meeting, at 11.1111 s, is at 111.111 m. The scene stops. Every position carries a range of rounding alone, from ± 1.8 × 10⁻¹³ m at 0.5 s to ± 1.6 × 10⁻¹⁰ m for the tortoise at 11.112 s, since neither body accelerates and Euler leaves nothing out of a step of constant velocity.

### What it shows

Infinitely many steps can take a finite time when each is a fixed fraction of the last: a convergent series. Zeno's argument counts the steps and stops there; the sum of their times, 100/9 s, is where the meeting happens. The clock of the scene meets the paradox from the other side: it cuts the run into equal steps of 1 ms, 11 112 of them, and the meeting falls inside one.

### Try

Give the tortoise 5 m/s: the steps then shrink by half each time, 10, 5, 2.5 s, …, and the meeting comes at 10 s / (1 − 1/2) = 20 s, at 200 m. Give it 10 m/s and the steps never shrink: Achilles never draws level, and the meeting watch never fires.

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
