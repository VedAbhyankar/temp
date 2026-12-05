### The question

In the Third Day of the *Two New Sciences* Salviati tells how the Author timed a bronze ball down a parchment-lined channel in a plank "about 12 cubits long", one end raised "one or two cubits" (pp. 178 to 179): the quarter of the channel took "precisely" half the time of the whole. The Third Day prints no reading; folio 107v prints eight distances in equal times, from a plane Drake reads as 2100 punti long tilted 60 punti. Does a plank that gives the ball a constant acceleration reproduce both records, and does a ball at uniform speed fail to?

### The calculator's answer

On a plank of length $L$ raised by $h$, a sliding ball's acceleration along it and its distance from rest are

$$
a = gh/L
s = ½at²
$$

| plank | $h/L$ | $a$, m/s² |
|---|---|---|
| Third Day, 1 cubit | 1/12 | 0.818 |
| Third Day, 2 cubits | 2/12 | 1.637 |
| folio 107v | 60/2100 | 0.2806 |

Since $s ∝ t²$, the time to a fraction of the length goes as its root, and the time across a plank as the root of its slope:

$$
t(L/4) / t(L) = √(1/4) = ½
t(2h) / t(h) = 1/√2
$$

In equal beats the distances go as $n²$. The cubit (0.5506 to 0.5836 m: Galileo does not say which Florentine braccio) and the punto (0.94 to 0.967 mm) set the seconds, and no ratio of times depends on either.

### In the scene

Three balls start at rest at the top of their channels, each pulled by the Earth's surface pull times its slope. Two are the Third Day's, raised 1 and 2 cubits, with watches at the quarter, half, two thirds, three quarters and whole of 12 cubits. The third is the folio's plane, with a watch at each of its eight distances. The steeper ball and the folio's rest at their last marks; the run stops when the shallower Third Day ball reaches the end of its plank. The step is 1 ms.

### Look

::: figure run
mark: 2.04 | t = 2.04 s: the quarter
mark: 2.884 | t = 2.884 s: the steeper plank's end
caption: The three balls' distances along their channels against time, read from the run: three parabolas from rest, each flattening to rest at its last mark. The shallower Third Day ball passes the quarter of its plank at 2.04 s, half its whole time of 4.079 s.
:::

At $t = 0.467 s$, the folio's ball passes its first mark, 32 punti; the others follow at 0.941, 1.424, 1.891, 2.367, 2.847, 3.319 and 3.782 s. Divided by the mark's number, these times read 0.467 to 0.475 s: equal beats to a part in a hundred, as the folio's table assumes.

At $t = 2.04 s$, the shallower Third Day ball passes the quarter of its plank, and at 2.88 s the half. The steeper ball reaches the end at 2.884 s and rests there.

At $t = 4.079 s$, the shallower ball reaches the end and the run stops:

$$
2.04 s / 4.08 s = 0.500
4.079 s / 2.884 s = 1.414 = √2
$$

the quarter in half the time, as the Third Day says, and the steeper plank faster by $√2$. The cubit's range moves the whole to between 4.02 and 4.14 s and leaves both ratios unchanged.

### What it shows

Constant acceleration down a slope: distances as the squares of the times, so the quarter of the plank in half the time and the time across a plank in proportion to $1/√(h/L)$.

### Try

Lift the first ball three cubits: its time falls to $4.079 s / √3 = 2.355 s$. Change the punto to 2.29 mm (Vergara Caffarelli): the folio's times lengthen by $√(2.29 / 0.94) = 1.56$, and no distance in punti changes.

### The measurement

Galileo wrote no uncertainty, so the verdict depends on the model of his errors. Under the ruler's least count, constant acceleration agrees with five of the eight rows and is in tension with three (3.8σ at the most), none beyond 5σ. Under a tenth of a beat of timing every row agrees. Uniform speed misses every row under either model, by 8.5σ at the least: excluded.

::: figure plot
xlabel: beats, n
ylabel: distance, punti
curve: constant acceleration, d ∝ n² | 32.97*x*x | 0 | 8.3
curve: uniform speed, d ∝ n | 209.5*x | 0 | 8.3 | 4 3
point: folio 107v | 1 | 32
point: folio 107v | 2 | 130
point: folio 107v | 3 | 298
point: folio 107v | 4 | 526
point: folio 107v | 5 | 824
point: folio 107v | 6 | 1192
point: folio 107v | 7 | 1620
point: folio 107v | 8 | 2104
caption: The folio's eight rows against the two laws, each fitted through the origin by least squares: the parabola $d = 32.97n²$ runs through them; the straight line $d = 209.5n$ of uniform speed misses every row.
:::

The beat a rolling ball implies, 0.560 s, is within 2 % of Drake's 0.55 s.

### Where the model stops

The ball slides (A0.14): a real ball rolls, takes 2/7 of its energy into turning and descends at 5/7 of this rate (Tier 6); and the end of each channel is a rest the scene sets at its last mark, where the ball stops at once.

### Sources

G. Galileo, *Dialogues Concerning Two New Sciences*, trans. H. Crew and A. de Salvio (New York: Macmillan, 1914), the Third Day, pp. 178 to 179 (read from the scan at https://archive.org/details/dialoguesconcern010660mbp; the dossier is `docs/lab/experiments/GALILEO_PLANE.md`); the original, *Discorsi* (Leiden, 1638), is unread. Folio 107v: Ms. Gal. 72, in the electronic edition of the Max Planck Institute for the History of Science (https://www.mpiwg-berlin.mpg.de/Galileo_Prototype/HTML/F107_V/C01.HTM), the table read as 32, 130, 298, 526, 824, 1192, 1620, 2104. S. Drake, *Galileo: Pioneer Scientist* (Toronto, 1990), chap. 1, p. 10: the plane over 2100 punti long tilted 60 punti, the punto 0.94 mm, the beat 0.55 s; Drake 1975, p. 101 as quoted by Vergara Caffarelli, 29/30 mm. The braccio fiorentino, 0.5836 m, from the Tuscan tables of 1877 and 0.5512 m for the braccio da terra, as summarised by the search results of 2026-11-30 (the pages were not opened, so the range is labelled); Vergara Caffarelli (2005), p. 7, 550.63 mm. The two models of the folio's errors are Chapter 2, section 2.9, `docs/book/src/02-falling.md`. The water clock of p. 179 is not simulated.
