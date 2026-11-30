### The question

In the Third Day of the *Two New Sciences* Salviati describes how the Author tested the law of fall on a slope, which slows the motion enough to time it: a piece of scantling "about 12 cubits long, half a cubit wide, and three finger-breadths thick", a channel in its edge lined with parchment, a hard, round bronze ball, and one end raised "one or two cubits" (pp. 178 to 179). The record says the quarter of the channel took "precisely" one half of the time of the whole, and that other fractions agreed "a full hundred times". The Third Day prints no reading, so it cannot be tested; the one record of such a plank that prints readings is folio 107v, eight distances in equal times, which Drake reads as a plane a little over 2100 punti long tilted 60 punti (1990, p. 10). Does a plank that gives a ball a constant acceleration reproduce those eight distances, and does a ball at a uniform speed fail to?

### The calculator's answer

The ball starts from rest with a constant acceleration a along the plank, s = ½ a t². On a plank of length L lifted by h the pull along it is g h / L, so the folio's plane, h / L = 60 / 2100, gives a sliding ball 0.2806 m/s², and the Third Day's plank, 1 / 12 and 2 / 12, gives 0.8184 and 1.6367 m/s². In equal times n u the distances are as the squares, d = k n², k = ½ a u² in length. The seconds need two lengths the sources do not fix: the cubit is the Florentine braccio, 0.5836 m in the Tuscan tables of 1877 (the braccio a panno) or 17/18 of it, 0.5512 m (the braccio da terra; Vergara Caffarelli reads 550.63 mm), and Galileo does not say which; the scene carries the range 0.5506 to 0.5836 m, a labelled range, and the plank is 6.61 to 7.00 m. The punto is Drake's, 0.94 mm from the compass to 29/30 mm from folio 166r, carried as that range. Every ratio of times and every distance in punti is independent of both.

### In the scene

A line, stepped every millisecond. Three balls start at rest at the top of the channel. Two are the Third Day's: lifted 1 and 2 cubits, with watches at the quarter, half, two thirds, three quarters and whole of 12 cubits. The third is Drake's plane, 0.2806 m/s², with a watch at each of the folio's eight distances, 32 or 33, 130, 298, 526, 824, 1192, 1620 and 2104 punti. Each pull is the Earth's at its surface times the slope, and the uniform field's model error is carried. A rolling ball gains (5/7) g sin θ against a sliding ball's g sin θ, since part of the energy goes into turning; this run slides, and rolling is Tier 6's. The scene stops when the shallower Third Day ball reaches the end of its plank; it has no end of the plank (a stop is Tier 7's).

### Look

At t = 0.467 s, the folio's ball passes 33 punti, its first mark; at 0.941 s 130 punti, at 1.424 s 298, at 1.891 s 526, at 2.367 s 824, at 2.847 s 1192, at 3.319 s 1620 and at 3.782 s 2104. Divided by the mark's number n, the times read 0.467, 0.470, 0.475, 0.473, 0.473, 0.474, 0.474, 0.473 s: the same time to a part in a hundred, so the equal times the folio's table assumes are the times the plank gives, and the eight windows hold the calculator's moments (each event validated).

At t = 2.04 s the shallower Third Day ball passes the quarter of its plank, and at 2.88 s the half: the quarter took 0.707 of the half's time and 0.500 of the whole's 4.079 s (4.02 to 4.14 s over the range of the braccio, 0.06 s of range in the window), one half, as the Third Day says. At 2.884 s the steeper ball reaches the end: 4.079 / 2.884 = 1.414, the plank twice as steep gives the time over the square root of two.

At the end the folio's ball is at 2.334 m, 2483 punti, moving at 1.144 m/s, past the folio's last mark: nothing ends the plank.

### What it shows

The Evidence panel sets the folio's eight distances beside the law of squares under the two models of the folio's errors that can judge it (Chapter 2, section 2.9). Galileo wrote no uncertainty, so each is a model. Under the least count of a rule of 60 punti, each distance built of whole placements and a remainder, each placement uniform within half a punto, σ is 0.29 punto at the first distance and 1.73 at the last; the scale k fitted by weighted least squares is 32.98 punti per unit squared, and three of the eight readings lie between 3σ and 5σ from k n² (3.8σ at n = 2, 3.7σ at 6, 3.8σ at 8): in tension, none beyond 5σ. Under a tenth of a pulse-beat of timing, taken as the full width of the folio's unit, σ grows from 1.92 punti at n = 1 to 15.3 at n = 8 and every reading lies within 0.5σ: agrees, a σ that is plainly an upper value, "never exceeded" being a bound. The rival, a ball at a uniform speed c n, fitted the same way, misses the readings by 8.5σ to 60σ under the second model: disagrees. The verdict is Chapter 2's: the folio supports constant acceleration and excludes uniform speed, and the least-count model alone leaves three readings in tension, because it leaves the timing out. One constant is taken from the readings, so seven degrees of freedom test the squares; the third model, the table's own scatter, is fitted to the law and is left out here as testing nothing about it. The first distance is read as 33, Drake's; the edition's 32 moves no verdict of the chapter's table.

The last row sets the unit the run's plane implies, u = √(2 k punto / a) = 0.473 s (0.47 to 0.48 s over the punto's range), beside Drake's beat of 0.55 s, which he prints without an uncertainty, so the verdict is undecided. The sliding ball needs a beat 14 % shorter than Drake's; a ball rolling on its equator accelerates at 5/7 of the slide, which lengthens the unit by √(7/5) to 0.560 s, 2 % above Drake's. That agreement is Tier 6's to test, with a rolling body.

### Try

Change the cubit to 0.5836 m or to 0.5506 m: every time on the Third Day's plank scales by the square root of the change and every ratio of times is unchanged, which is why the text could leave the cubit unstated. Change the punto to 2.29 mm (Vergara Caffarelli): the folio's times lengthen by √(2.29 / 0.94) = 1.56, and no distance in punti changes. Lift the first ball three cubits: its time falls to 4.079 / √3 = 2.355 s. Read the first distance as 32: the scale moves to 32.9 and the verdicts of the table do not change. Switch the scene to two or three axes: the same motion runs along x with y and z at zero.

### Build it yourself

```python
from simulation.datasets.galileo import DISTANCES_107V, PUNTO, PUNTO_166R
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.001", SECOND))
pull = surface_pull("earth")  # the Earth's pull at its surface
cubit = between(decimal("0.5506", METRE), decimal("0.5836", METRE))  # the braccio fiorentino, a range
plank = decimal("12", DIMENSIONLESS) * cubit
for lift in ("1", "2"):
    ball = scene.add_object(f"Ball, plank lifted {lift} cubit" + ("s" if lift == "2" else ""),
                            x=0.0 * METRE, v=0.0 * METRE_PER_SECOND,
                            a=pull * (decimal(lift, DIMENSIONLESS) / decimal("12", DIMENSIONLESS)))  # sin(theta) = h / L
    for top, bottom in ((1, 4), (1, 2), (2, 3), (3, 4), (1, 1)):
        reached = scene.watch_position(ball.id, decimal(str(top), DIMENSIONLESS) / decimal(str(bottom), DIMENSIONLESS) * plank)
    if lift == "1":
        whole = reached
folio = scene.add_object("Ball, folio 107v's plane (60 in 2100 punti)", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND,
                         a=pull * (decimal("60", DIMENSIONLESS) / decimal("2100", DIMENSIONLESS)))  # sin(theta) = 60 / 2100
for distance in DISTANCES_107V:  # where the folio's ball stood at each equal time, in Drake's punti
    scene.watch_position(folio.id, decimal(distance, DIMENSIONLESS) * between(PUNTO, PUNTO_166R))
scene.carry_model_error("the uniform field over the plank", uniform_field_model_error(decimal("1", METRE), "earth"),
                        "first omitted term", "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)")
scene.stop_when(whole)
```

### Sources

G. Galileo, *Dialogues Concerning Two New Sciences*, trans. H. Crew and A. de Salvio (New York: Macmillan, 1914), the Third Day, pp. 178 to 179 (read from the scan at https://archive.org/details/dialoguesconcern010660mbp; the dossier is `docs/lab/experiments/GALILEO_PLANE.md`); the original, *Discorsi* (Leiden, 1638), is unread. Folio 107v: Ms. Gal. 72, in the electronic edition of the Max Planck Institute for the History of Science (https://www.mpiwg-berlin.mpg.de/Galileo_Prototype/HTML/F107_V/C01.HTM), the table read as 32, 130, 298, 526, 824, 1192, 1620, 2104. S. Drake, *Galileo: Pioneer Scientist* (Toronto, 1990), chap. 1, p. 10: the plane over 2100 punti long tilted 60 punti, the punto 0.94 mm, the beat 0.55 s; Drake 1975, p. 101 as quoted by Vergara Caffarelli, 29/30 mm. The braccio fiorentino, 0.5836 m, from the Tuscan tables of 1877 and 0.5512 m for the braccio da terra, as summarised by the search results of 2026-11-30 (the pages were not opened, so the range is labelled); Vergara Caffarelli (2005), p. 7, 550.63 mm. The two models of the folio's errors are Chapter 2, section 2.9, `docs/book/src/02-falling.md`. The water clock of p. 179 is not simulated.
