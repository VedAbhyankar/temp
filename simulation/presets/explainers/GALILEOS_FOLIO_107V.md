### The question

Folio 107v of Galileo's working papers (Ms. Gal. 72, Florence) holds a table of eight distances, in punti: 32, 130, 298, 526, 824, 1192, 1620 and 2104, beside the counts 1 to 8. Drake reads them as the distances a bronze ball rolled from rest down a grooved plane, about 2100 punti long and tilted 60 punti, in eight equal beats of about 0.55 s. Do the distances grow as the squares of the times?

### The calculator's answer

A constant acceleration k from rest gives d = ½ k n² after n beats. The least-squares fit through the origin to all eight rows is k = 2 Σ d n² / Σ n⁴ = 2 × 289 198 / 8772 = 65.94 punti per beat squared, and ½ k n² then gives 33.0, 131.9, 296.7, 527.5, 824.2, 1186.9, 1615.5 and 2110.0 punti: within 6 punti of every row. With Drake's punto of 0.94 mm and beat of 0.55 s, k = 0.2049 m/s².

### In the scene

The Ball starts from rest with 0.2049 m/s², the folio's k in Drake's units. Eight watches mark the folio's distances, 0.03008 to 1.97776 m; the strobe marks every beat, and the run stops after eight beats, 4.4 s. The step is 1 ms.

### Look

At t = 0.542 s, the ball passes 32 punti, at 0.985 beats.

At t = 1.093 s, 130 punti, at 1.987 beats.

At t = 1.654 s, 298 punti, at 3.007 beats.

At t = 2.197 s, 526 punti, at 3.995 beats.

At t = 2.750 s, 824 punti, at 5.000 beats.

At t = 3.308 s, 1192 punti, at 6.015 beats.

At t = 3.856 s, 1620 punti, at 7.011 beats.

At t = 4.394 s, 2104 punti, at 7.989 beats; at 4.4 s the run stops with the ball at 1.983 m, moving at 0.90 m/s. Every passage falls within 0.015 beats of a whole beat.

### What it shows

Eight distances measured with a ruler and timed, by Drake's account, by singing a tune, fall on a parabola in time to within a few punti: the motion down the plane is uniformly accelerated.

### Try

Edit the first watch to 33 punti (0.03102 m), Drake's reading of the first row: it passes at 0.550 s, 1.000 beats. Build the scene with Vergara Caffarelli's punto of 2.29 mm: the acceleration and the distances grow together by 2.29/0.94, and every passage comes at the same beat.

### The measurement

Each distance is printed to the whole punto, so its standard uncertainty is 1/(2√3) = 0.29 punti, and at that small σ the verdicts turn on the row. Beside ½ k n², row 5 agrees (0.7σ), rows 1 and 3 are in tension (3.4σ, 4.5σ) and rows 2, 4, 6, 7 and 8 disagree (6.5σ to 20.7σ): the ruler was finer than the timing. The power b of d = c nᵇ fitted to the table is 2.014 ± 0.004: the law of squares is in tension at 3.9σ, and uniform speed, b = 1, is excluded at 278σ. The tension rests on the first row; read as 33, b = 2.002 ± 0.003, 0.7σ from 2. A ball rolling without slipping on Drake's plane accelerates at (5/7) g sin θ = 0.200 m/s², within 2 % of the folio's 0.205 m/s².

### Where the model stops

The ball's acceleration is given outright (A0.14); its rolling, which takes 2/7 of the energy into the turn, is Tier 6's.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
k = folio_107v_acceleration() * PUNTO / (TEMPO * TEMPO)
ball = scene.add_object("Ball", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=k)
for distance in DISTANCES_107V:
    scene.watch_position(ball.id, decimal(distance, DIMENSIONLESS) * PUNTO)
scene.stop_at_time(decimal("8", DIMENSIONLESS) * TEMPO)
```

### Sources

Galileo Galilei, Ms. Gal. 72, folio 107v, text block C01, in the electronic representation of the Biblioteca Nazionale Centrale, the Istituto e Museo di Storia della Scienza and the Max Planck Institute for the History of Science (`simulation/datasets/galileo.py`); S. Drake, *Galileo: Pioneer Scientist* (University of Toronto Press, 1990), p. 10, for the plane, the punto of 0.94 mm and the beat of 0.55 s; R. Vergara Caffarelli (2005) for the rival punto of 2.29 mm; MIT 8.01 Fall 1999 (Lewin), Lec. 2 (uniform acceleration).
