### The question

In the Third Day of the *Two New Sciences* Salviati tells how the Author timed a bronze ball down a parchment-lined channel in a plank "about 12 cubits long", one end raised "one or two cubits" (pp. 178 to 179): the quarter of the channel took "precisely" half the time of the whole. The Third Day prints no reading; folio 107v prints eight distances in equal times, from a plane Drake reads as 2100 punti long tilted 60 punti. Does a plank that gives the ball a constant acceleration reproduce both records, and does a ball at uniform speed fail to?

### The calculator's answer

On a plank of length L raised by h, a sliding ball's acceleration along it is g h / L, and from rest s = ½ a t². The Third Day's planks, h/L = 1/12 and 2/12, give 0.818 and 1.637 m/s²; the folio's, 60/2100, gives 0.2806 m/s². Since s ∝ t², a quarter of the length takes √(1/4) = ½ of the time, and doubling the slope divides every time by √2. In equal beats the distances go as n². The cubit (0.5506 to 0.5836 m: Galileo does not say which Florentine braccio) and the punto (0.94 to 0.967 mm) set the seconds, and no ratio of times depends on either.

### In the scene

Three balls start at rest at the top of their channels, each pulled by the Earth's surface pull times its slope. Two are the Third Day's, raised 1 and 2 cubits, with watches at the quarter, half, two thirds, three quarters and whole of 12 cubits. The third is the folio's plane, with a watch at each of its eight distances. The run stops when the shallower Third Day ball reaches the end of its plank. The step is 1 ms.

### Look

At t = 0.467 s, the folio's ball passes its first mark, 33 punti; the others follow at 0.941, 1.424, 1.891, 2.367, 2.847, 3.319 and 3.782 s. Divided by the mark's number, these times read 0.467 to 0.475 s: equal beats to a part in a hundred, as the folio's table assumes.

At t = 2.04 s, the shallower Third Day ball passes the quarter of its plank, and at 2.88 s the half. The steeper ball reaches the end at 2.884 s.

At t = 4.079 s, the shallower ball reaches the end and the run stops: the quarter took 2.04 / 4.08 = 0.500 of the whole, as the Third Day says, and the steeper plank's time is shorter by 4.079 / 2.884 = 1.414 = √2. The cubit's range moves the whole to between 4.02 and 4.14 s and leaves both ratios unchanged.

### What it shows

Constant acceleration down a slope: distances as the squares of the times, so the quarter of the plank in half the time and the time across a plank in proportion to 1/√(slope).

### Try

Lift the first ball three cubits: its time falls to 4.079 / √3 = 2.355 s. Change the punto to 2.29 mm (Vergara Caffarelli): the folio's times lengthen by √(2.29 / 0.94) = 1.56, and no distance in punti changes.

### The measurement

Galileo wrote no uncertainty, so the folio is judged under two models of its errors, and the choice of model sets the verdict. Under the ruler's least count (σ from 0.29 punti at the first distance to 1.73 at the last), constant acceleration agrees with five rows and is in tension with three (3.8σ at n = 2, 3.7σ at 6, 3.8σ at 8), none beyond 5σ. Under a tenth of a beat of timing (σ from 1.9 to 15.3 punti), every row agrees within 0.5σ, and the rival, uniform speed, misses every row by 8.5σ to 60σ: excluded. The beat the sliding plane implies, 0.473 s, sits beside Drake's 0.55 s, which he prints with no uncertainty, so that comparison is undecided; a rolling ball, at 5/7 of the slide's acceleration, implies 0.560 s, 2 % from Drake's.

### Where the model stops

The ball slides (A0.14): a real ball rolls, takes 2/7 of its energy into turning and descends at 5/7 of this rate (Tier 6); and nothing ends the plank, so the folio's ball runs past its last mark to 2.33 m.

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
