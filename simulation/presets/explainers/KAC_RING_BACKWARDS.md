### The question

Loschmidt's objection in its sharpest form: reverse every velocity of a gas that has spread, and it must gather again. Is that so for Kac's ring, and what does it take?

### The calculator's answer

Turn every ball of the ring round at tick 100. A ball that crossed edge k going clockwise crosses it again going counter-clockwise, and its colour changes back at the same marks in the reverse order (A12.78). So the state at tick 100 + s equals the state at tick 100 − s, exactly, and at tick 200 every ball is white again.

### In the scene

The ring of 2000 sites with 200 marks, from seed 1; a reversal scheduled at 100 s; the scene stops at 300 s.

### Look

At t = 100 s, δ = −0.014, ln W = 1382.07: the colours have evened out, near the largest count.

At t = 150 s, δ = −0.052, the value it had at t = 50.

At t = 199 s, δ = −0.800, the value it had at t = 1.

At t = 200 s, δ = −1, ln W = 0: every ball white, as at the start.

At t = 300 s, δ = −0.014: the ring has run on past its start into the same evening-out, now with time running the other way.

### What it shows

Reversed, the ring retraces its history exactly, and its entropy falls from 1382 to 0 in 100 ticks. Nothing in the ring forbids it; it takes a reversal of every ball at once, with no error. Kac's ring runs in whole numbers, so its reversal is exact. A gas of discs runs on real numbers and loses the digits of its state at each collision: each meeting multiplies the error of a disc's direction by about 28, and the error of the whole gas by about 1081 for each collision per disc. Half the places are no longer proven by 2.4 collisions per disc, and a gas turned after 4.8 misses its start by 2.8 diameters ([Loschmidt's gas run backwards](preset:REVERSED_GAS)), so a gas reversed late does not return. The arrow of time in a real gas is the arrow of a start of very few arrangements, guarded by the impossibility of reversing every molecule exactly.

### Try

Reverse at tick 1000: the ring returns at 2000, which is also its own period, and continues with δ = −1 at 2000 as the unreversed ring does.

### Build it yourself

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_kac_ring("Ring of 2000", 2000, 0.1, seed=1)
scene.reverse_ring("Ring of 2000", at=decimal("100", SECOND))
scene.stop_at_time(decimal("300", SECOND))
```

### Sources

J. Loschmidt, *Sitzungsberichte der Akademie der Wissenschaften Wien* 73, 128 (1876); L. Boltzmann, *Sitzungsberichte der Akademie der Wissenschaften Wien* 75, 62 (1877). M. Kac, *Probability and Related Topics in Physical Sciences* (1959), chapter III. Stanford Statistical Mechanics (Susskind), Lec. 7.
