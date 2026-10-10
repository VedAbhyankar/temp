**The question.** A car that hits a wall at 100 km/h is stopped as hard as if it had fallen from a height. From what height? And a car at 200 km/h, twice as fast: does it match a fall from twice the height?

**The calculator's answer.** A car falling from rest gains the kinetic energy ½ m v² that the Earth's pull loses as potential energy, m g h near the ground, so v² = 2 g h and h = v²/(2g). With g = 9.82022 m/s² at the ground, 100 km/h = 27.7778 m/s needs h = 27.7778²/(2 × 9.82022) = **39.287 m**, and 200 km/h = 55.5556 m/s needs **157.146 m**: four times the height, since the speed counts twice in ½ m v². The scene drops the cars from 39.29 m and 157.15 m in the Earth's real pull, whose potential energy at the start, m φ(h), is **578 751 J** and **2 314 815 J** for 1500 kg: at the ground they reach √(2 × 578 751 J / 1500 kg) = **27.779 m/s** (100.004 km/h) and **55.5556 m/s** (200.000 km/h). The calculator puts the first car at the ground at **2.828772 s** and the second at **5.657469 s**, twice as long, since the time of a fall grows as √h.

**In the scene.** A flat scene, stepped every 2 ms, with the Earth's real pull. **Car at 100 km/h**, 1500 kg, starts at rest at (0, 39.29) m; **Car at 200 km/h**, 1500 kg, at rest at (8, 157.15) m. Each car has a watch for its vertical velocity reaching −27.7778 or −55.5556 m/s and one for reaching y = 0; the second car's landing stops the scene. The scene has no ground, which is Tier 7's contact: past y = 0 the first car falls on.

**Look.**

*t = 1.* Both cars have fallen 4.9 m and move at 9.820 m/s, the first a little faster (9.82011 m/s against 9.81974 m/s), since the pull is stronger 118 m lower. The second car has drifted 0.006 mm toward x = 0: the pull points at the Earth's centre, straight below the origin.

*t = 2.83.* The first car reaches 100 km/h and the ground in the same step. The speed's window, 2.828 to 2.830 s, holds the calculator's 2.828667 s, and the landing's window, 2.828 to 2.832 s, holds 2.828772 s: both **validated**. The car's kinetic energy is ½ × 1500 × 27.79² J, the 578 751 J of potential energy it had at the start: the Readings' mechanical energy holds its start within its range.

*t = 5.66.* The second car reaches the ground: the window, 5.656 to 5.660 s, holds the calculator's 5.657469 s, **validated**, and it reaches 200 km/h in the same window. It moves at 55.5806 m/s at the step just past y = 0, and has gained four times the first car's kinetic energy in twice the time. The scene stops.

**What it shows.** Kinetic energy is ½ m v², so a speed twice as large carries four times the energy, and takes four times the height, the distance or the braking work to make or to stop. Energy answers "how fast at the bottom" without the time of the fall: the time, √(2h/g), doubles while the height quadruples. The real pull weakens with height, and the potential energy of 157.15 m is 2 314 815 J, 57 J less than the 2 314 872 J of m g h with the ground's g, 9.820223 m/s²: the fraction h/R = 2.5 × 10⁻⁵. A uniform field is the near-ground limit of the planet's pull (A5.21).

**Try.** Drop a third car from 9.82 m, set at the start: it reaches the ground at 50 km/h, a quarter of the first car's height for half its speed. Set the first car's mass to 750 kg: it lands with half the energy at the same 100 km/h.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_planet("earth")
for name, along, height, speed in (
    ("Car at 100 km/h", "0", "39.29", "-27.7778"),
    ("Car at 200 km/h", "8", "157.15", "-55.5556"),
):
    car = scene.add_body(
        name,
        x=Vector2(decimal(along, METRE), decimal(height, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1500", KILOGRAM),
    )
    scene.watch_velocity(car.id, decimal(speed, METRE_PER_SECOND), axis=1)
    ground = scene.watch_position(car.id, 0.0 * METRE, axis=1)
scene.stop_when(ground)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (kinetic and gravitational potential energy, the conservation of mechanical energy); G. Petit and B. Luzum (eds.), *IERS Conventions (2010)*, Table 1.1 (the Earth's G M); H. Moritz, *Geodetic Reference System 1980* (the Earth's mean radius, 6 371 008.8 m).
