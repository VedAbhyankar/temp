**The question.** Folio 107v of Galileo's working papers (Ms. Gal. 72, Florence) holds a table of eight distances, in punti: 32, 130, 298, 526, 824, 1192, 1620 and 2104, beside the counts 1 to 8. Drake reads them as the distances a bronze ball rolled from rest down a grooved plane, about 2100 punti long and tilted 60 punti, in eight equal times, beats of about 0.55 s. Do the distances grow as the squares of the times, and what constant acceleration do they give?

**The calculator's answer.** A constant acceleration k from rest gives d = ½ k n² after n beats. Fit k to all eight rows by least squares through the origin:

k = 2 Σ d n² / Σ n⁴ = 2 × 289 198 / 8772 = 65.9366 punti per beat squared.

The law then gives ½k n² = 32.97, 131.87, 296.72, 527.49, 824.21, 1186.86, 1615.45 and 2109.97 punti, against the folio's 32, 130, 298, 526, 824, 1192, 1620 and 2104: within 6 punti of every row, 0.3 % of the longest. In SI, with Drake's punto of 0.94 mm and beat of 0.55 s, k = 65.9366 × 0.00094 m / 0.3025 s² = 0.204894 m/s². The punto and the beat set the scale of the drawing alone: a run read in punti and beats gives the same numbers whatever their sizes.

**In the scene.** A line, stepped every millisecond. The **Ball** starts from rest at 0 with acceleration 0.204894 m/s², the folio's k in Drake's units. Eight watches ask when it passes each of the folio's distances, 32 to 2104 punti (0.03008 to 1.97776 m). The strobe marks every beat, 0.55 s, and the scene stops after eight beats, 4.4 s.

**Look.**

*t = 0.542 s.* The ball passes 32 punti, in a window 0.541 to 0.543 s that holds the calculator's moment, so the event is validated. In beats: 0.985.

*t = 1.093 s.* 130 punti, at 1.987 beats.

*t = 1.654 s.* 298 punti, at 3.007 beats.

*t = 2.197 s.* 526 punti, at 3.995 beats.

*t = 2.750 s.* 824 punti, at 5.000 beats.

*t = 3.308 s.* 1192 punti, at 6.015 beats.

*t = 3.856 s.* 1620 punti, at 7.011 beats.

*t = 4.394 s.* 2104 punti, at 7.989 beats. At 4.4 s the scene stops, the ball at 1.98292 ± 0.00045 m, 2109.5 punti, moving at 0.901533 m/s. Every passage falls within 0.015 beats of a whole beat. The Evidence panel sets each row beside ½k n²: undecided, since the folio prints no uncertainty. It also sets the power b of d = c nᵇ, fitted to the table with c and b both free, 2.0141 ± 0.0036 (its σ from the scatter about that power law): the law of squares, b = 2, is in tension at 3.9σ, and a uniform speed, b = 1, disagrees at 278σ. The σ rests on eight rows and two fitted constants, six degrees of freedom: under Student's t a deviation of 3.9σ or more comes by chance in about 1 of 130 tables, against 1 in 10 000 for a σ known exactly.

**What it shows.** Eight readings with a rule of 60 punti, timed, by Drake's account, by singing a tune, fall on a parabola in time to within a few punti. The tension in the power rests on the first row: Drake reads it as 33, and then b = 2.0024 ± 0.0034, 0.7σ from 2. Drake's apparatus gives a check from outside the table. A solid ball rolling without slipping down a slope θ accelerates at (5/7) g sin θ; with sin θ = 60/2100 and g = 9.80 m/s² that is 0.200 m/s², 2.4 % below the folio's 0.205 m/s². The plane's length is "slightly over 2100 punti", so the check is good to a few per cent; rolling itself is Tier 6's.

**Try.** Read the first row as Drake does, 33: edit the first watch to 33 punti (0.03102 m) and see it pass at 0.550 s, 1.000 beats. Build the scene with Vergara Caffarelli's punto of 2.29 mm in place of PUNTO: the acceleration and the distances grow by 2.29/0.94 together, and every passage comes at the same beat.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
k = folio_107v_acceleration() * PUNTO / (TEMPO * TEMPO)
ball = scene.add_object("Ball", x=0.0 * METRE, v=0.0 * METRE_PER_SECOND, a=k)
for distance in DISTANCES_107V:
    scene.watch_position(ball.id, decimal(distance, DIMENSIONLESS) * PUNTO)
scene.stop_at_time(decimal("8", DIMENSIONLESS) * TEMPO)
```

**Sources.** Galileo Galilei, Ms. Gal. 72, folio 107v, text block C01, in the electronic representation of the Biblioteca Nazionale Centrale, the Istituto e Museo di Storia della Scienza and the Max Planck Institute for the History of Science (`simulation/datasets/galileo.py`); S. Drake, *Galileo: Pioneer Scientist* (University of Toronto Press, 1990), p. 10, for the plane, the punto of 0.94 mm and the beat of 0.55 s; R. Vergara Caffarelli (2005) for the rival punto of 2.29 mm; MIT 8.01 Fall 1999 (Lewin), Lec. 2 (uniform acceleration).
