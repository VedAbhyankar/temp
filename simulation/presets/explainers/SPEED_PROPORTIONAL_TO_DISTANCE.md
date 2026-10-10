**The question.** In the Third Day of *Two New Sciences* (1638) Sagredo proposes, and Galileo had once held, that a falling body's speed grows in proportion to the distance it has fallen. Salviati refutes it: under that rule a body would cover any distance in the same time as half of it, which no motion from rest can do. What does the rule do to a ball let go from rest?

**The calculator's answer.** Speed in proportion to the distance is the rate law

dx/dt = k x,

with k in 1/s. Its solutions are x(t) = x₀ e^{kt}. A ball let go from rest at the place it falls from has x₀ = 0, and then x = 0 at every time: it never moves. The law is Lipschitz in x, |kx − ky| ≤ |k| |x − y|, so one motion passes through each start (the Picard–Lindelöf theorem), and the motion through x₀ = 0 is rest. A ball given 1 mm of start grows by e in each 1/k: with k = 1/s it is at 2.718 mm after 1 s, 7.389 mm after 2 s and 20.09 mm after 3 s. Galileo's own law, a constant acceleration, starts from rest at once: x = ½ a t², 0.5 m after 1 s at a = 1 m/s².

**In the scene.** A line, stepped every millisecond for 3 s. Two bodies on the rate law v = k x with k = 1/s (`add_rate_object`, A0.45): **Sagredo's ball, from rest** at x = 0, and **Sagredo's ball, nudged 1 mm** at x = 1 mm. Beside them **Galileo's ball**, from rest at 1 m/s². Forward Euler steps the rate bodies, x ← x + k x dt, and declares each step's error, |x| u²/(2(1 − u)) with u = k dt = 0.001. The scene checks them every step against x₀ e^{kt} (A0.47).

**Look.**

*t = 1 s.* Sagredo's ball from rest is at 0 m exactly, a range of radius zero: each step adds k × 0 × dt = 0. The nudged ball is at 2.71692 ± 0.0014 mm, holding e × 1 mm = 2.71828 mm; Euler's (1 + k dt)¹⁰⁰⁰ = 2.71692 runs behind the exponential. Galileo's ball is at 0.4995 ± 0.0005 m, holding the calculator's 0.5 m.

*t = 2 s.* From rest: 0 m. Nudged: 7.38168 ± 0.0074 mm, holding e² mm = 7.38906 mm. Galileo's: 1.999 ± 0.001 m.

*t = 3 s.* From rest: still 0 m. Nudged: 20.0555 ± 0.030 mm, holding e³ mm = 20.0855 mm. Galileo's: 4.4985 ± 0.0015 m, holding 4.5 m.

**What it shows.** A speed in proportion to the distance gives a body at rest no way to start: Salviati's refutation, as a run. The rule is wrong in a second way too. A body that has started grows without bound at a rate set by k alone, so the time to fall from 1 mm to 2 mm equals the time from 1 m to 2 m, ln 2 / k = 0.693 s. Galileo's inclined planes gave distances as the squares of the times, the constant acceleration of the third ball. The true law does make the speed a function of the distance, v = √(2ax), and that one can start: √x has no Lipschitz bound at zero, and x = ½at² leaves rest.

**Try.** Give the from-rest ball a position of 10⁻¹² m: it reaches 2 × 10⁻¹¹ m in 3 s, still a nothing. Set the step to 1 s and the rate body refuses it: k dt = 1 breaks the step's bound (A0.45).

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
rate = decimal("1", PER_SECOND)
scene.add_rate_object("Sagredo's ball, from rest", x=0.0 * METRE, rate=rate)
scene.add_rate_object("Sagredo's ball, nudged 1 mm", x=decimal("0.001", METRE), rate=rate)
scene.add_object(
    "Galileo's ball", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=decimal("1", METRE_PER_SECOND_SQUARED)
)
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** Galileo Galilei, *Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion", the discussion of the definition before Theorem I, pp. 167 to 168 in the translation of H. Crew and A. de Salvio (Macmillan, 1914); MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (Euler's method); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (rates of change). Galileo gives no figures for the rule; k = 1/s and the 1 mm nudge are chosen.
