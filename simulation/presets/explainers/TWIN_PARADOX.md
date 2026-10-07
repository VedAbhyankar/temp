### The question

One twin stays home; the other flies out at 0.8 c, meaning to turn at a star 4 light-years away, and comes back. Each sees the other's clock run slow while they coast apart. When they meet again, whose clock reads less, and how does each twin account for the other's?

### The calculator's answer

At 0.8 c, γ = 5/3. The home twin waits 10 years; each coasting year of the traveller is 0.6 of a year on board. The turnaround here lasts T = 0.1 year of the home frame, at a steady proper acceleration α = (8/3) c/T = 253.3 m/s² that carries the proper velocity u = γ v from +4c/3 to −4c/3; u falls at the steady rate α, so T = 2(4c/3)/α. Its proper time is 2(c/α) asinh(4/3) = 0.75 T ln 3 = 0.0823959 year. The traveller coasts 2 × 4.95 years of the home frame, 5.94 years on board, and ages 6.02240 years in all; with an instant turnaround the figure falls to 6.

### In the scene

A relativistic scene in a plane, stepped every 0.01 year, run for 10 years. The home twin rests at the origin. The traveller leaves it at 0.8 c, brakes and reverses from 4.95 to 5.05 years by two scheduled proper accelerations, and coasts home. A watch asks when the traveller's own clock reads 3 years.

### Look

At t = 4.95 years, the traveller's first coasting leg ends 0.8 c × 4.95 years = 3.96 light-years out, its clock at 2.97 years. The farthest point, 3.98500 light-years (3.7701 × 10¹⁶ m), comes at t = 5 years, where the Relativity readings give its β as 0 within its range and its clock 3.01120 years. The 4 light-years of the question is 0.8 c × 5 years, the distance a coast without braking would cover; the 0.05 year of braking before the turn costs 0.015 light-years, so the run turns at 3.985.

At t = 4.99 years, the watch's event, validated; the calculator's moment is 4.98863 years, inside the turnaround.

At t = 10 years, the twins meet. The Relativity readings give the home twin's clock 10.0000 years and the traveller's 6.02240 years.

The home twin's account: the traveller's clock ran at 1/γ = 0.6 while coasting and slower still while turning, 6.02240 years in all. The traveller's account reads the home clock along the traveller's own line of simultaneity, `readings.simultaneous_reading`. At the start of the turnaround that clock reads 1.782 years; at its end, 8.218 years; at the meeting, 10 years. Each coasting leg shows the home clock slow, 1.782 years for 2.97 of the traveller's; the turnaround swings the line of simultaneity across the home clock's world line, and 6.436 years pass there in 0.0824 year of the traveller's. The three parts sum to 10.000 years: both accounts agree on every clock at the meeting.

Signals settle it with no line of simultaneity at all. Each twin sends a flash on every birthday by their own clock (`readings.signals`). The traveller's reach home at 3, 6, 8.97195, 9.32587, 9.65920 and 9.99253 years: every 3 years going out, the Doppler factor √(1.8/0.2) = 3, and three to the year coming back. The home twin's first reaches the traveller at 2.99204 years of the traveller's clock, during the turnaround, and the next eight every 1/3 year of it: 3.35573 to 5.68906 years. The tenth leaves home at the meeting itself.

### What it shows

The twins' situations differ: the traveller turns, felt on board as an acceleration of 26 g for 0.08 year, and the home twin does not. Proper time is the length of a world line, and the bent one is shorter (A13.10). Each twin's reading of the other agrees with the other's own clock at the meeting, and the signals, counted, give the same two ages.

### Try

Change TURN in the build to 0.01 year: the traveller ages 6.00224 years and the home clock's jump during the turnaround grows to 6.4 years in 0.008 year. Load [A year at one g](preset:ONE_G_FOR_A_YEAR), whose ship accelerates for a whole year.

### Build it yourself

```python
TURN = decimal("0.1", DIMENSIONLESS) * YEAR
scene.set_axes(2)
scene.set_step_size(decimal("0.01", DIMENSIONLESS) * YEAR)
scene.set_relativity(True)
home = scene.add_object("Home twin", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
traveller = scene.add_object("Travelling twin", Vector2(ZERO, ZERO), speed("0.8"),
                             NO_ACCELERATION)
brake = Vector2(decimal("-8", DIMENSIONLESS) * C / (3.0 * TURN), 0.0 * METRE_PER_SECOND_SQUARED)
start_turn = decimal("5", DIMENSIONLESS) * YEAR - 0.5 * TURN
scene.schedule_acceleration(traveller.id, start_turn, brake)
scene.schedule_acceleration(traveller.id, start_turn + TURN, NO_ACCELERATION)
scene.watch_proper_time(traveller.id, decimal("3", DIMENSIONLESS) * YEAR)
scene.stop_at_time(decimal("10", DIMENSIONLESS) * YEAR)
```

### Sources

P. Langevin, "L'évolution de l'espace et du temps", Scientia 10, 31 (1911); E. F. Taylor and J. A. Wheeler, Spacetime Physics, 2nd edition (1992), chapter 4; MIT 8.20, Introduction to Special Relativity, the twin paradox.
