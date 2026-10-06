**The question.** A ball falls from rest. How far does it fall in its first second, its second, its third and its fourth?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The ball has fallen ½gt² by time t: 4.9, 19.6, 44.1 and 78.4 m at 1, 2, 3 and 4 s. In the successive seconds that is **4.9, 14.7, 24.5 and 34.3 m**, in the ratio **1 : 3 : 5 : 7**. In general the k-th second covers ½g(2k − 1): the odd numbers, Galileo's first corollary to his law of fall.

**In the scene.** The **Ball** starts at x = 80 m, at rest, with a = −9.8 m/s², stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock); the scene stops at t = 4 s. The strobe leaves a mark every second, and the spacing of the marks is the answer.

**Look.**

*t = 1.* x = 75.1049 m ± 0.0049 m, a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included (calculator: 75.1 m). The ball has fallen 4.8951 m.

*t = 2.* x = 60.4098 m ± 0.0098 m (calculator: 60.4 m): 14.6951 m in the second second, three times the first.

*t = 3.* x = 35.9147 m ± 0.0147 m (calculator: 35.9 m): 24.4951 m in the third, five times.

*t = 4.* x = 1.6196 m ± 0.0196 m (calculator: 1.6 m): 34.2951 m in the fourth, seven times. The scene stops.

**What it shows.** Equal times, odd-number distances: the signature of motion whose speed grows uniformly. Each second's distance is its average speed times one second, and the average speeds, 4.9, 14.7, 24.5 and 34.3 m/s, are the speeds at the half seconds. Forward Euler covers each second 0.0049 m short, ½·g·dt × 1 s, the same shortfall every second, so its ratios are 1 : 3.002 : 5.004 : 7.006, the odd numbers to within a tenth of a percent.

**Try.** Change the strobe to 0.5 s: the half-second distances run 1.225, 3.675, 6.125... m, still as 1 : 3 : 5 : 7 : 9 : .... Set the ball's starting velocity to −5 m/s, thrown down: the distances are no longer odd numbers, but their differences are all still 9.8 m.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
scene.add_object(
    "Ball",
    x=decimal("80", METRE),
    v=0.0 * METRE_PER_SECOND,
    a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
)
scene.stop_at_time(decimal("4", SECOND))
```

**Sources.** Galileo, *Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion", Theorem II, Corollary I; tr. H. Crew and A. de Salvio (1914). MIT 8.01 Fall 1999 (Lewin), Lec. 2.
