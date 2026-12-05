### The question

Folio 107v of Galileo's working papers (Ms. Gal. 72, Florence) holds a table of eight distances, in punti: 32, 130, 298, 526, 824, 1192, 1620 and 2104, beside the counts 1 to 8. Drake reads them as the distances a bronze ball rolled from rest down a grooved plane, about 2100 punti long and tilted 60 punti, in eight equal beats of about 0.55 s. Do the distances grow as the squares of the times?

### The calculator's answer

A constant acceleration $k$ from rest gives, after $n$ beats,

$$ d = ½kn² $$

The least-squares fit through the origin to all eight rows is

$$
k = 2 Σ dn² / Σ n⁴
= 2 × 289 198 / 8772
= 65.94 punti per beat²
$$

and $½kn²$ then gives:

| $n$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| folio, punti | 32 | 130 | 298 | 526 | 824 | 1192 | 1620 | 2104 |
| $½kn²$, punti | 33.0 | 131.9 | 296.7 | 527.5 | 824.2 | 1186.9 | 1615.5 | 2110.0 |

within 6 punti of every row. With Drake's punto of 0.94 mm and beat of 0.55 s,

$$ k = 65.94 × 0.94 mm / (0.55 s)² = 0.2049 m/s² $$

::: figure plot
xlabel: beats, n
ylabel: distance, punti
curve: d = ½kn², k = 65.94 | 0.5*65.94*x*x | 0 | 8.3
point: folio 107v | 1 | 32 | 0.29
point: folio 107v | 2 | 130 | 0.29
point: folio 107v | 3 | 298 | 0.29
point: folio 107v | 4 | 526 | 0.29
point: folio 107v | 5 | 824 | 0.29
point: folio 107v | 6 | 1192 | 0.29
point: folio 107v | 7 | 1620 | 0.29
point: folio 107v | 8 | 2104 | 0.29
caption: The folio's eight distances against the beat count, beside the fitted parabola $d = ½kn²$. At this scale every row lies on the curve; the misses, up to 6 punti, are twenty times the rows' least count.
:::

### In the scene

The Ball starts from rest with 0.2049 m/s², the folio's $k$ in Drake's units. Eight watches mark the folio's distances, 0.03008 to 1.97776 m; the strobe marks every beat, and the run stops after eight beats, 4.4 s. The step is 1 ms.

### Look

::: figure run
mark: 0.542 | t = 0.542 s: 32 punti
mark: 2.750 | t = 2.750 s: 824 punti
mark: 4.394 | t = 4.394 s: 2104 punti
caption: The ball's distance down the plane against time, read from the run: the parabola of the folio's $k$, with three of the eight watched passages marked; each falls within 0.015 beats of a whole beat.
:::

At $t = 0.542 s$, the ball passes 32 punti, at 0.985 beats.

At $t = 1.093 s$, 130 punti, at 1.987 beats.

At $t = 1.654 s$, 298 punti, at 3.007 beats.

At $t = 2.197 s$, 526 punti, at 3.995 beats.

At $t = 2.750 s$, 824 punti, at 5.000 beats.

At $t = 3.308 s$, 1192 punti, at 6.015 beats.

At $t = 3.856 s$, 1620 punti, at 7.011 beats.

At $t = 4.394 s$, the ball passes 2104 punti, at 7.989 beats; at 4.4 s the run stops with the ball at 1.983 m, moving at 0.90 m/s. Every passage falls within 0.015 beats of a whole beat.

### What it shows

Eight distances measured with a ruler and timed, by Drake's account, by singing a tune, fall on a parabola in time to within a few punti: the motion down the plane is uniformly accelerated.

### Try

Edit the first watch to 33 punti (0.03102 m), Drake's reading of the first row: it passes at 0.550 s, 1.000 beats. Build the scene with Vergara Caffarelli's punto of 2.29 mm: the acceleration and the distances grow together by $2.29/0.94$, and every passage comes at the same beat.

### The measurement

Each distance is printed to the whole punto, a standard uncertainty of $1/√12 = 0.29$ punti, and at that size the law of squares agrees with one row, is in tension with two (3.4σ and 4.5σ) and disagrees with five (6.5σ or more): the ruler was finer than the timing. The fitted power of $d = cnᵇ$ is

$$ b = 2.014 ± 0.004 $$

in tension with 2 at 3.9σ (the fit's unrounded figures), and uniform speed, $b = 1$, excluded at 278σ. The tension rests on the first row; read as 33, $b = 2.002 ± 0.003$. A ball rolling without slipping on Drake's plane accelerates at

$$ a = (5/7) g × 60/2100 = 0.200 m/s² $$

within 2 % of the folio's 0.205 m/s².

### Where the model stops

The ball's acceleration is given outright (A0.14); its rolling, which takes 2/7 of the energy into the turn, is Tier 6's.

### Sources

Galileo Galilei, Ms. Gal. 72, folio 107v, text block C01, in the electronic representation of the Biblioteca Nazionale Centrale, the Istituto e Museo di Storia della Scienza and the Max Planck Institute for the History of Science (`simulation/datasets/galileo.py`); S. Drake, *Galileo: Pioneer Scientist* (University of Toronto Press, 1990), p. 10, for the plane, the punto of 0.94 mm and the beat of 0.55 s; R. Vergara Caffarelli (2005) for the rival punto of 2.29 mm; MIT 8.01 Fall 1999 (Lewin), Lec. 2 (uniform acceleration).
