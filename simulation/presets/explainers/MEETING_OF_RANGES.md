### The question

Achilles runs at 10 m/s from the start; a tortoise 100 m ahead walks at 1 m/s. Each speed and the tortoise's place carry the least count of a speedometer or a tape: 10.0 ± 0.1 m/s, 1.0 ± 0.05 m/s, 100.0 ± 0.5 m. When do they meet, and how sure is the answer?

### The calculator's answer

With the central values they meet at 100 / 9 = 11.11 s. The inputs allow a gap as small as 99.5 m closing as fast as 10.1 − 0.95 = 9.15 m/s, a meeting at 10.874 s, and a gap of 100.5 m closing at 9.9 − 1.05 = 8.85 m/s, a meeting at 11.356 s. The meeting is a moment somewhere in 11.115 ± 0.241 s.

### In the scene

Achilles at 0 m with 10.0 ± 0.1 m/s; the Tortoise at 100.0 ± 0.5 m with 1.0 ± 0.05 m/s. A watch stops the run at the meeting. The step is 1 ms.

### Look

At t = 0 s, the gap is 100 ± 0.5 m.

At t = 10.874 s, the earliest moment the inputs allow, the two bands on the x–t graph first touch.

At t = 11.112 s, the run stops with Achilles at 111.12 ± 1.2 m and the tortoise at 111.112 ± 1.1 m. The meeting's window is 11.115 ± 0.25 s.

### What it shows

Here the range is the answer: the least counts of the instruments make the meeting a stretch of half a second. A single moment, 11.11 s, would claim a precision the measurements do not have.

### Try

Halve each input's least count: the window's radius halves too, to about 0.12 s.

### Where the model stops

The speeds hold steady, each at one unknown value inside its range (A0.13); a runner whose speed wanders within the range is another problem.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
achilles = scene.add_object("Achilles", x=decimal("0.0", METRE),
                            v=between(decimal("9.9", METRE_PER_SECOND), decimal("10.1", METRE_PER_SECOND)),
                            a=decimal("0.0", METRE_PER_SECOND_SQUARED))
tortoise = scene.add_object("Tortoise", x=between(decimal("99.5", METRE), decimal("100.5", METRE)),
                            v=between(decimal("0.95", METRE_PER_SECOND), decimal("1.05", METRE_PER_SECOND)),
                            a=decimal("0.0", METRE_PER_SECOND_SQUARED))
meet = scene.watch_meeting(achilles.id, tortoise.id)
scene.stop_when(meet)
```

### Sources

Zeno's race as Aristotle's *Physics* VI.9 reports it, the calculator's arithmetic is the project's; the ranges are labelled assumptions with the speedometer's and the tape's least counts.
