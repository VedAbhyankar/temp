# 7. Evidence

A prediction of a program is a range the run proves for the model the program states. A measurement is a record of a
historical or modern experiment, with its source and, where its author gave one, its uncertainty. This chapter sets
the two side by side and reads the verdict the compiler returns. The chapter has three steps: expressions over
readings, `compare` for two computed values, and `evidence` for a computed value against a record.

## Expressions over readings

An `ask` takes an expression, and the expression may combine readings with numbers and functions. The answer's range
holds every value the readings allow.

<!-- include: 07_expressions_over_readings.scene -->
```scene
language 1
scene "Expressions over readings: a launch"

tier 1

axes 2
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 deg)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m

stop when landing

ask range = Ball.x at landing
ask flight_time = landing.time
ask average_speed = Ball.x at landing / landing.time
ask speed_at_landing = sqrt((Ball.v.x at landing)^2 + (Ball.v.y at landing)^2)
```

`Ball.x at landing / landing.time` is a distance over a time. `sqrt((Ball.v.x at landing)^2 + (Ball.v.y at
landing)^2)` is the length of the landing velocity. A reading with `at` binds tighter than `/`, and a sample in a
power is bracketed.

<!-- run: run 07_expressions_over_readings.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_expressions_over_readings.scene
07_expressions_over_readings.scene: run to stop when landing.
  landing fires at 2.8815 s (2.8799999999999991 to 2.8830000000000008), proven.
  range = 40.72935059634505 m (40.68692418946818 to 40.77177700322192), proven.
  flight_time = 2.8815 s (2.8799999999999991 to 2.8830000000000008), proven.
  average_speed = 14.134773762396339 m/s (14.11268050978506 to 14.156867015007618), proven.
  speed_at_landing = 19.99856604262322 m/s (19.977724736026734 to 20.019407349219708), proven.
```

The average speed is the range over the flight time, 14.13 m/s. The speed at landing is 20.0 m/s, the speed the ball
was launched with, and its range holds 20 m/s as energy conservation asks. The answers are labelled proven, since each
operation of the expression rounds outward and the readings' ranges are proven.

## Comparing two computed values

`compare A with B` sets two values side by side. The verdict is proven: the two agree where their ranges overlap, and
disagree where they do not, with the gap between the nearest ends.

The program below compares the run's landing time with the closed form sqrt(2h/g). The pull has a range of its own,
the one chapter 1 asked for.

<!-- include: 07_compare_with_formula.scene -->
```scene
language 1
scene "The run against t = sqrt(2h/g)"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

compare landing.time with sqrt(2 * 20 m / (9.82022 m/s^2 +- 0.0000035 m/s^2)) as "the run against sqrt(2h/g)"
```

<!-- run: run 07_compare_with_formula.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_compare_with_formula.scene
07_compare_with_formula.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  the run against sqrt(2h/g) = agree (gap 0.0), proven.
```

The run agrees with the formula, and the gap is 0. A comparison with a wrong value reports the size of the miss.

<!-- include: 07_compare_disagree.scene -->
```scene
language 1
scene "The run against a wrong formula"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

compare landing.time with 2.5 s +- 0.1 s as "the run against a guess of 2.5 s"
```

<!-- run: run 07_compare_disagree.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_compare_disagree.scene
07_compare_disagree.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  the run against a guess of 2.5 s = disagree (gap 0.379999999999999), proven.
```

The gap is the distance between the nearest ends of the two ranges: 2.4 s is the lower end of the guess and 2.020 s the
upper end of the run, 0.38 s apart.

The two sides of a `compare` have one type.

<!-- include: 07_error_compare_units.scene -->
```scene
language 1
scene "Two sides of one comparison, a time and a length"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

compare landing.time with 20 m
```

<!-- run: check 07_error_compare_units.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/07_error_compare_units.scene
tests/language/tutorial/07_error_compare_units.scene:19:27-30: error E409: the two sides differ in type: s and m
  help: one type for both; / 1 rad where an angle is read as a number
tests/language/tutorial/07_error_compare_units.scene: 1 errors.
```

## Evidence

`evidence "THEORY": PREDICTION against dataset KEY "label"` sets a prediction against a measurement of the project's
datasets. The measurement carries its source and, where the source gives one, a standard uncertainty σ. A measurement
proves no range: it is a number with an error bar, and the verdict reads the separation between the prediction and
the record in standard uncertainties.

- Within 3σ the verdict is "agrees".
- Beyond 5σ the verdict is "disagrees".
- Between 3σ and 5σ the verdict is "in tension".
- A record that gives no σ gives the verdict "undecided".

The dataset `ST_PAULS` holds Newton's Experiment 13 of Book II of the *Principia*: globes dropped from a height of
220 feet, which is 67.056 m, and timed. A globe of mercury took 4 seconds. The program drops a body from that height
on the Earth and sets the landing time against the record.

<!-- include: 07_st_pauls.scene -->
```scene
language 1
scene "Newton's fall of 220 feet at St Paul's, without the air"

tier 0

axes 2
step 0.001 s
planet earth

body Globe
  x (0.0, 67.056) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Globe.y reaches 0.0 m

stop when landing

evidence "a fall in a vacuum": landing.time against dataset ST_PAULS "Exp. 13, mercury globe 1, time of falling"
```

<!-- run: run 07_st_pauls.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_st_pauls.scene
07_st_pauls.scene: run to stop when landing.
  landing fires at 3.6959999999999997 s (3.6949999999999986 to 3.6970000000000009), proven.
  evidence "a fall in a vacuum": in tension, proven.
    prediction 3.6959999999999997 s (3.6949999999999986 to 3.6970000000000009).
    record Exp. 13, mercury globe 1, time of falling: 4.0 s +- 0.07216878364870323 s (0.0721687836487032 to 0.07216878364870327) (one standard uncertainty).
    source: I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (London, 1729), vol. II, Book II, Section VII, Prop. XL, Scholium, Exper. 13 and 14; as reprinted by N. W. Chittenden (New York: Adee, 1846), pp. 351-354, the two tables of Exper. 13 (globes of mercury and of air; theory against experiment), the text and table of Exper. 14 (five bladders).
    separation 4.212 standard uncertainties (at least 4.198).
```

The prediction is 3.696 s. The record is 4.0 s with a standard uncertainty of 0.0722 s, so the separation is 4.2
standard uncertainties and the verdict is "in tension". The lines under the verdict give the prediction's range, the
record with its σ, the source's citation and the separation with its least value.

The record is a fall through air, and the model has no air. The verdict says the two differ by more than the
measurement's error, and the cause lies in the model. Air resistance enters the model with a later tier's drag.

The dataset gives the second mercury globe the same 4 seconds with a standard uncertainty of 0.144 s. The same
prediction against that record is 2.1 standard uncertainties away.

<!-- include: 07_st_pauls_wide_record.scene -->
```scene
language 1
scene "The same fall against a record with a wider uncertainty"

tier 0

axes 2
step 0.001 s
planet earth

body Globe
  x (0.0, 67.056) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Globe.y reaches 0.0 m

stop when landing

evidence "a fall in a vacuum": landing.time against dataset ST_PAULS "Exp. 13, mercury globe 2, time of falling"
```

<!-- run: run 07_st_pauls_wide_record.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_st_pauls_wide_record.scene
07_st_pauls_wide_record.scene: run to stop when landing.
  landing fires at 3.6959999999999997 s (3.6949999999999986 to 3.6970000000000009), proven.
  evidence "a fall in a vacuum": agrees, proven.
    prediction 3.6959999999999997 s (3.6949999999999986 to 3.6970000000000009).
    record Exp. 13, mercury globe 2, time of falling: 4.0 s +- 0.14433756729740646 s (0.1443375672974064 to 0.14433756729740654) (one standard uncertainty).
    source: I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (London, 1729), vol. II, Book II, Section VII, Prop. XL, Scholium, Exper. 13 and 14; as reprinted by N. W. Chittenden (New York: Adee, 1846), pp. 351-354, the two tables of Exper. 13 (globes of mercury and of air; theory against experiment), the text and table of Exper. 14 (five bladders).
    separation 2.106 standard uncertainties (at least 2.099).
```

The verdict is "agrees". The prediction has not changed, and the record's uncertainty has doubled. A verdict is as
strong as the record behind it.

A record printed with no uncertainty gives no verdict. Newton's moon test records a body's fall in one second at the
Earth's surface, 4.9037 m, and prints it with no σ.

<!-- include: 07_newtons_moon_test.scene -->
```scene
language 1
scene "A body's fall in the first second, at the Earth's surface"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

ask fall = 20 m - Ball.y at 1 s as "the fall in the first second"
evidence "Newton's pull at the surface": 20 m - Ball.y at 1 s against dataset NEWTON_MOON "Newton's moon test, a body's fall at the Earth's surface in one second"
```

<!-- run: run 07_newtons_moon_test.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_newtons_moon_test.scene
07_newtons_moon_test.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  fall = 4.905172021110944 m (4.900261823818621 to 4.9100822184032679), proven.
  evidence "Newton's pull at the surface": undecided, proven.
    prediction 4.905172021110944 m (4.900261823818621 to 4.9100822184032679).
    record Newton's moon test, a body's fall at the Earth's surface in one second: 4.903671086086448 m (4.903671086086446 to 4.9036710860864509), printed with no uncertainty (no sigma).
    source: I. Newton, The Mathematical Principles of Natural Philosophy, translated by A. Motte, London: Benjamin Motte (1729), Book III, Proposition IV, Theorem IV; the same text in Motte's translation as revised by W. Davis, New York: Daniel Adee (1846), p. 391 to 392, 'the mean distance of 60 diameters in the syzygies'; 'one revolution of the moon, in respect of the fixed stars, to be completed in 27 d. 7 h. 43'; 'the circumference of the earth to amount to 123249600 Paris feet'; 'the versed sine of that arc, which the moon, in the space of one minute of time, would by its mean motion describe at the distance of 60 semi-diameters of the earth, is nearly 15 1/12 Paris feet, or more accurately 15 feet, 1 inch, and 1 line 4/9'; 'a pendulum oscillating seconds in the latitude of Paris will be 3 Paris feet, and 8 lines 1/2 in length, as Mr. Huygens has observed'; 'the space which a heavy body describes by falling in one second of time ... is therefore 15 Paris feet, 1 inch, 1 line 7/9' (the 1846 edition, p. 392, as Wikisource transcribes it, page 398 of its scan, validated).
    prediction minus record: 0.0015009350244961084 m (-0.0034092622678301154 to 0.006411132316822332). With no sigma the verdict is undecided (A0.40).
```

The prediction, 4.905 m with a range of 4.900 m to 4.910 m, holds the record, and the compiler reports the difference
between them as a range: −0.0034 m to 0.0064 m. The verdict is "undecided", since a figure with no σ gives no
standard uncertainty to measure a separation in (A0.40).

## The errors

An `evidence` line sets a prediction against a record of the datasets. A bare number is E204. A bare number belongs in
a `compare`.

<!-- include: 07_error_evidence_value.scene -->
```scene
language 1
scene "Evidence against a bare number"
axes 2
tier 0
step 0.001 s
planet earth

body Ball
  mass 1.0 kg
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s

watch landing: Ball.y reaches 0.0 m
evidence "a fall in a vacuum": landing.time against 2.0 s
stop when landing
```

<!-- run: check 07_error_evidence_value.scene -->
```console
$ python tools/world_next.py check tests/language/tutorial/07_error_evidence_value.scene
tests/language/tutorial/07_error_evidence_value.scene:14:53-57: error E204: evidence sets a prediction against a dataset record; found a value.
  help: dataset KEY "label", or compare
tests/language/tutorial/07_error_evidence_value.scene: 1 errors.
```

## A label the dataset does not hold

A record names a measurement by its label, and the label must be one the dataset holds. The program below names a
label that the dataset of Saint Paul's experiments does not hold. The checker reports the record (E712), and the
help lists the labels the dataset does hold; the first line is quoted.

<!-- include: 07_error_unknown_label.scene -->
```scene
language 1
scene "A record the dataset does not hold"
axes 2
tier 0
step 0.001 s
planet earth

body Ball
  mass 1.0 kg
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s

watch landing: Ball.y reaches 0.0 m
evidence "a fall in a vacuum": landing.time against dataset ST_PAULS "Exp. 99, a globe that never fell"
stop when landing
```

<!-- run: check 07_error_unknown_label.scene ::first 1 -->
```console
$ python tools/world_next.py check tests/language/tutorial/07_error_unknown_label.scene
tests/language/tutorial/07_error_unknown_label.scene:14:53-103: error E712: the dataset ST_PAULS has no measurement "Exp. 99, a globe that never fell"
```

## Exercises

1. Compare the landing time of the 20 m drop on the Earth with sqrt(2h/g) written with the Moon's pull, 1.62 m/s² ±
   0.005 m/s². The two disagree.
2. Run the St Paul's drop against the record of the air globe, `Exp. 13, air globe 1, time of falling` (8.5 s).
   What verdict does a model with no air give?

<!-- include: 07_exercise_1_answer.scene -->
```scene
language 1
scene "Exercise 1: the Earth's drop against the Moon's formula"

tier 0

axes 2
step 0.001 s
planet earth

body Ball
  x (0.0, 20.0) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Ball.y reaches 0.0 m

stop when landing

compare landing.time with sqrt(2 * 20 m / (1.62 m/s^2 +- 0.005 m/s^2)) as "the Earth's run against the Moon's formula"
```

<!-- run: run 07_exercise_1_answer.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_exercise_1_answer.scene
07_exercise_1_answer.scene: run to stop when landing.
  landing fires at 2.019 s (2.0179999999999994 to 2.0200000000000009), proven.
  the Earth's run against the Moon's formula = disagree (gap 2.941389383568336), proven.
```

<!-- include: 07_exercise_2_answer.scene -->
```scene
language 1
scene "Exercise 2: the fall of 220 feet against the air globe"

tier 0

axes 2
step 0.001 s
planet earth

body Globe
  x (0.0, 67.056) m
  v (0.0, 0.0) m/s
  mass 1.0 kg

watch landing: Globe.y reaches 0.0 m

stop when landing

evidence "a fall in a vacuum": landing.time against dataset ST_PAULS "Exp. 13, air globe 1, time of falling"
```

<!-- run: run 07_exercise_2_answer.scene -->
```console
$ python tools/world_next.py run tests/language/tutorial/07_exercise_2_answer.scene
07_exercise_2_answer.scene: run to stop when landing.
  landing fires at 3.6959999999999997 s (3.6949999999999986 to 3.6970000000000009), proven.
  evidence "a fall in a vacuum": disagrees, proven.
    prediction 3.6959999999999997 s (3.6949999999999986 to 3.6970000000000009).
    record Exp. 13, air globe 1, time of falling: 8.5 s +- 0.07216878364870323 s (0.0721687836487032 to 0.07216878364870327) (one standard uncertainty).
    source: I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (London, 1729), vol. II, Book II, Section VII, Prop. XL, Scholium, Exper. 13 and 14; as reprinted by N. W. Chittenden (New York: Adee, 1846), pp. 351-354, the two tables of Exper. 13 (globes of mercury and of air; theory against experiment), the text and table of Exper. 14 (five bladders).
    separation 66.57 standard uncertainties (at least 66.55).
```

An air globe falls in 8.5 s where a body in a vacuum falls in 3.7 s. The separation is far beyond 5σ, and the verdict
is "disagrees".
