**The question.** A 2 kg ball is let go from rest 20 m above the ground, and nothing but its weight acts on it. How much energy does it have at the top, how is that energy shared on the way down, and how much does the ball have when it reaches the ground?

**The calculator's answer.** Potential energy is measured from the ground below the scene's origin. In the Earth's real pull it is m G M (1/R − 1/(R + h)) = m g₀ h R/(R + h), where g₀ = 9.82022 m/s² is the pull at the ground. At the top that is 2 × 9.82022 × 20 × (1 − 3.1 × 10⁻⁶) = **392.8077 J**, and the kinetic energy is zero. As the ball falls, its weight, (0, −19.6403) N at the top and 6 parts in a million stronger at the ground, does work on it, exactly the potential energy it loses. So kinetic plus potential stays 392.8077 J. The calculator keeps the pull where the fall began: the ball reaches the ground at **2.01823 s**, moving at **19.8193 m/s**, with ½ × 2 × 19.8193² = **392.806 ± 0.002 J** of kinetic energy, which holds the 392.8077 J. The ± is what keeping the pull leaves out, bounded each step and carried: 2 µs on the moment, 42 µm/s on the speed (A5.28).

**In the scene.** A flat scene standing on the Earth (`set_planet("earth")`): its real pull, G M / r² toward its centre 6371 km below the origin, so that y is the height above the ground. The **Ball** has a mass of 2 kg. It starts at (0, 20) m, at rest, and its weight is its only force. It is stepped every 0.1 ms. A watch asks when y reaches 0, and the scene stops there. The readings work out its energies from its state after each step, and nothing in the scene reads them. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.5.* The ball is at y = 18.772725 ± 0.00025 m, falling at 4.91008 m/s. Its kinetic energy is 24.1089 J and its potential energy 368.7036 ± 0.0096 J. Their sum, 392.8125 ± 0.0096 J, holds 392.8077 J. The weight has done 24.1041 ± 0.0096 J of work, read from the potential energy lost over the simulated displacement, while the kinetic energy has grown by 24.1089 J. Euler's position runs high by exactly the 0.000245 m it declares. So the weight's work runs short by 19.64 N × 0.000245 m = 0.0048 J, and the energy's nominal value runs high by as much. The potential energy's range, ± 0.0096 J, is twice that: the potential is worked out from the distance to the Earth's centre, a square root, whose range the engine bounds at twice the least it could be.

*t = 1.* y = 15.090409 ± 0.00049 m, falling at 9.82017 m/s. Kinetic 96.4357 J, potential 296.3817 ± 0.019 J: 392.8173 ± 0.019 J together. The weight's power, F · v, is 192.872 W, twice its 96.436 W at 0.5 s, because the ball moves twice as fast.

*t = 2.* y = 0.36064 ± 0.00098 m, falling at 19.6404 m/s. Kinetic 385.7439 J, potential 7.0831 ± 0.039 J: 392.8270 ± 0.039 J together.

*t = 2.0183.* The landing is noticed, an event. Its window runs from 2.0182 s to 2.0184 s and holds the calculator's 2.01823 s, so the event is **validated**: its window holds the calculator's moment for it. The velocity window, −19.82106 to −19.81909 m/s, gives a kinetic energy between 392.796 and 392.874 J, which holds 392.8077 J. One step past the ground, at y = −0.00042 ± 0.00099 m, the readings give 392.8353 J of kinetic energy and −0.0082 ± 0.039 J of potential energy. Their sum, 392.8272 ± 0.039 J, still holds 392.8077 J. The scene stops.

**What it shows.** The work–energy theorem in its simplest case: the weight's work, the potential energy lost, becomes kinetic energy, ½ m v². Kinetic plus potential, read after every one of the 20 183 steps, holds 392.8077 J in its range. It is a diagnostic of the run, worked out after each step, and nothing in a step uses it. Its nominal value climbs, by 0.0195 J here. That is Euler's drift, ½ m g² t dt (see *Euler's energy drift*).

**Try.** Drop it from 45 m: it starts with 883.814 J and lands at 3.02736 s at 29.7289 m/s, with ½ × 2 × 29.7289² = **883.808 ± 0.008 J** of kinetic energy, which holds the 883.814 J it started with.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_planet("earth")
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("20", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (work, kinetic and potential energy, the work–energy theorem, conservation of mechanical energy).
