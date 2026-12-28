# Stop 1: the specs for the missing cells of Tiers 0 and 1

Written 2026-11-30 on `stop01/specs`, from `stop01/worlds` at df5191d7, for the build sprints of `docs/project/stop.md` ("How a stop's building runs"). The cells are those of `docs/project/stops/stop01_families.md`. A builder on the cheapest rung builds each spec as written; where a spec cannot fix a number, it says which run fixes it.

## 0. How to read a spec

Each spec has the eight fields of the brief, numbered:

1. the topic, the member of the family, the key (the preset's name, in capitals as the registry writes it);
2. the law it shows, in one sentence;
3. the Scene calls in order, each number with its source: a dossier's locator, a record's key, or a labelled assumption with its range and the reason;
4. the readings the explainer quotes, with expected values and ranges;
5. the explainer's stages, each with its moment and what to look at;
6. for an alternate universe: the assumption id, the check on its line that changes, and the refusal in our universe;
7. the program, as a person writes it in the scene language (`simulation/language/MANUAL.md`);
8. the formulations in which the topic is shown.

Tags on a number or a program:

- `[run]`: read from `python tools/world.py run FILE.scene` on 2026-11-30 at this head, the program as printed here (a program tagged "compiles" was compiled and run);
- `[hand]`: worked by hand from the formula given beside it;
- `[code]`: computed with the project's own function or a short script of the standard library (`surface_pull("earth")` is 9.82022 ± 3.5e-06 m/s^2);
- `[label]`: a labelled assumption: a chosen value with its reason, and its sandbox control;
- "bend to register": the program uses a `bend` whose assumption no code registers yet. The spec names the check that
  registers it, and the program compiles after the build.

A range is written as the run prints it. Where a run's range is wider than the hand's, the run's is quoted and the hand's is shown for the check that it holds the hand's.

The formulations (field 8). `docs/project/depth.md` at this head has no section "A topic's perspectives", so the
formulations are those the tiers have: the closed form (the calculator) beside the stepped run. The x-t graph (a body's
place against time) and the phase portrait (place against velocity). In Tier 1 the vector form beside the components.
And, where the tier has the law, the other statement of it (the polygon of kicks for the circle, Huygens's fall for
v^2/r). A Lagrangian or Hamiltonian statement needs a mass (Tier 2) and the action (Tier 5), so Tiers 0 and 1 show none.
Each spec names the one clause that holds this.

## 1. The sources read for this sprint

### 1.1 Galileo, folio 116v (Ms. Gal. 72): read, and what it holds

Route: the electronic edition of the Max Planck Institute for the History of Science, "Galileo's Notes on Motion" (`https://www.mpiwg-berlin.mpg.de/Galileo_Prototype/HTML/F116_V/C01.HTM` to `C12.HTM`, and the overview `F116_V.HTM`), fetched by `curl` on 2026-11-30 (the web-fetch tool refused the domain; `curl` reads it). Not reached: the Museo Galileo's digital Ms. Gal. 72, Drake's *Galileo at Work* (1978, pp. 127-130, 132, 135 as the overview lists), Drake 1990 pp. 106-114: not tried this sprint (listed in section 6).

The overview says: the folio is 306 mm by 207 mm, watermark crown (Drake's type C1), part of a larger sheet with folio 117, "contains drawings, calculations, experiment", related to the Discorsi 3/06-pr-03. The text blocks C01 to C12 are Galileo's calculations, as transcribed (the edition's square brackets are its own):

| Block | Transcription | The project's check |
|---|---|---|
| C01 | 1600 * 800 = 128000; sqrt 128000 = 1131 | 1600 x 800 = 1 280 000, root 1131.37 (the edition prints one zero fewer) |
| C02 | 62 + 22 + 1 [= 85] | sum 85 |
| C03 | 143062 / 141604 / 284900 | sum of the first two is 284 666, not 284 900 (as transcribed) |
| C04 | (80 * 60) : 30; 80 * 60 = 4800; 4800 : 30 = 1600 | 4800 / 30 = 160 (as transcribed) |
| C05 | (80 * 80) : 30; 80 * 80 = 6400; 6400 : 30 = 213 1/3 | 213.33 |
| C06 | (800 * 800) : 300; 640000; 640000 : 300 = 2133; 2133 * 800 = 1706400; sqrt 1706400 = 1306 | 2133.33 cut to 2133; root of 1 706 400 = 1306.3 |
| C07 | (828 * 800) : 300; 662400; 662400 : 300 = 2208; 2208 * 800 = 1766400; sqrt 1766400 = 1329 | root 1329.06 |
| C08 | 2667 * 800 = 2133600; sqrt 2133600 = 1460 | root 1460.68 (written 1460: a cut; a rounding gives 1461) |
| C09 | (1000 * 800) : 300; 800000; 800000 : 300 = 2666 | 2666.67 cut to 2666 (C08 uses 2667) |
| C10 | 1640 * 820 = 32800 + 1312[000] = 1344800; sqrt 1344800 = 115[9] | root 1159.66 |
| C11 | 1394 / 1603 / 1866 | not identified |
| C12 | 236 / 247 / 59 | not identified |

`[code]` for the checks. Blocks C06 to C09 are one rule applied four times: from the anchor of height 300 and distance 800, the distance for height h is the square root of h x 800^2 / 300, so the square of the distance goes in proportion to the height (the parabola's law, for a ball that leaves a table horizontally). The five distances the dataset keeps (`simulation/datasets/galileo.py`, `DISTANCES_116V`, read by Drake's Table 1b) against that rule:

| Height (punti) | Observed | Galileo's rule from 300 to 800 | Observed over rule |
|---|---|---|---|
| 1000 | 1500 | 1460.6 | 1.027 |
| 828 | 1340 | 1329.1 | 1.008 |
| 800 | 1328 | 1306.4 | 1.017 |
| 600 | 1172 | 1131.4 | 1.036 |
| 300 | 800 | 800.0 | 1.000 |

The measured distances are not among the text blocks read (the drawing blocks D01 to D03 answered 404). They stay
Drake's readings. What the blocks add: Galileo's own prediction beside the record, which the explainer
GALILEOS_FOLIO_116V_FLIGHTS does not carry, and his arithmetic's habit of cutting a root to whole punti (spec T0-13).

### 1.2 Galileo, folio 107v: the signs beside the table

The same edition (`F107_V/C01.HTM`) prints the table of the dataset: squares 1, 4, 9, 16, 25, 36, 49, 64; the numbers 1
to 8; the distances 32, 130, 298, 526, 824, 1192, 1620, 2104. It also prints a sign beside four of them: a minus beside
130, a plus beside 298, a plus beside 526, a minus beside 1192, and none beside the rest. The edition's text gives no
meaning for them. Successive differences of the distances are 32, 98, 168, 228, 298, 368, 428, 484. The odd-number rule
(32 times 1, 3, 5, ... 15) gives 32, 96, 160, 224, 288, 352, 416, 480 `[code]`. The signs do not follow the sign of the
departure from k n^2 with k = 33 (130 is below 132 and carries a minus; 526 is below 528 and carries a plus), so the
project states them and attaches no meaning: an open item for the owner's list.

### 1.3 Galileo, the *Dialogo* (1632), Second Day: the ship, the stone and the tower

Route: the first edition, Florence 1632, scan at `https://archive.org/details/bub_gb_IikMx4fMvi4C` (file
`bub_gb_IikMx4fMvi4C_djvu.txt`, OCR of the Italian, read 2026-11-30; the OCR reads the long s as f and drops some
letters). Page numbers are the running heads the OCR gives. Each is to be checked on the page image. Wikisource has the
Salusbury translation's index only. The Drake translation is a lending copy and was not read. The Edizione Nazionale's
pages were not read.

- The cabin. Speaker: Salviati. Pages 180 (foot) to 182 (the page heads read "Del Galileo. 181" and "182 Dialogo
  secondo"). He says to shut oneself with a friend in the largest room under the deck of a large ship ("inferratevi con
  qualche amico nella maggiore stanza che sia sotto coverta di alcun gran navilio"), with flies ("mosche"), butterflies
  ("farfalle"), a large vessel of water with small fish, a bucket hung above dripping into a narrow-mouthed vessel
  below. The animals fly equally to every side, the fish swim equally to every side, the drops fall into the vessel
  below, a throw to the friend needs no more strength fore than aft at equal distances, and a jump with the feet
  together covers equal spaces each way.

  Then: let the ship move "con quanta si voglia velocità: che (pur che il moto sia uniforme e non fluttuante in qua e in
  là) voi non riconoscerete una minima mutazione in tutti li nominati effetti". The passage gives no speed, no size and
  no count. The reply on page 182 is Sagredo's, who remembers asking in his cabin more than once whether the ship moved.
- The stone from the mast. Speaker: Sagredo. Page 148 (head "148 Dialogo secondo"). The stone's fall from the masthead
  takes two beats of the pulse ("due battute di polso"). In that time the ship has gone twenty braccia ("venti
  braccia").

  The stone's true path is a slanted line longer than the mast, and it still takes the two beats. For a faster ship the
  slant is longer and the time the same. He then puts a levelled gun ("colubrina livellata") on a tower, shots "di punto
  bianco" (parallel to the horizon) that fall 1000, 4000, 6000 and 10 000 braccia away ("mille braccia, quattro mila,
  sei mila, dieci mila"), all in times equal to each other and to the time of a stone dropped straight down from the
  muzzle.
- The braccio is the project's range, 0.5506 to 0.5836 m (`GALILEOS_INCLINED_PLANE`'s explainer), so 20 braccia are 11.0
  to 11.7 m, and the four ranges are 550.6 to 583.6 m, 2202.4 to 2334.4 m, 3303.6 to 3501.6 m and 5506.0 to 5836.0 m
  `[code]`. The pulse's rate is not given. A labelled range of 60 to 120 beats a minute gives a ship at 20 braccia in
  two beats of 5.5 to 11.7 m/s `[label]`.

### 1.4 Huygens, the kinematic form of v^2/r

From the dossier `docs/lab/experiments/HUYGENS_HOROLOGIUM.md` (the Latin read as OCR, the statements without proof):
Theorem I, equal bodies on unequal circles in equal times: the forces are as the circumferences. II, equal speeds on
unequal circles: inversely as the diameters. III, equal circles, unequal speeds: in the duplicate ratio of the speeds.
IV, equal forces on unequal circles: the times of a circuit as the square roots of the diameters. V, the speed gained in
falling through a quarter of the diameter gives a force equal to the weight.

Written for an acceleration (a body without a mass has no weight and no force in Tiers 0 and 1), they are: a = (2 pi /
T)^2 r (I), a = v^2 / r (II and III together), T proportional to the square root of r at equal a (IV), and a body
falling from rest with the acceleration a through the distance r / 2 gains v^2 = a r (V). The fall is v^2 = 2 a (r / 2),
the closed form of Tier 0. The circle's a = v^2 / r is the closed form of Tier 1. The Latin proofs do not exist (Huygens
says he put them off), and Part III of the book (evolutes) was not read in the dossier's passes.

### 1.5 The YBC 7289 tablet

Read: the English Wikipedia article "YBC 7289" (secondary), which gives the tablet's square of side 30, its diagonal numbers 1;24,51,10 (the diagonal's ratio, 1.41421296..., "good to about six decimal digits") and 42;25,35 (42.4263888...), the date as "between 1800 and 1600 BC". The primary is D. Fowler and E. Robson, "Square root approximations in Old Babylonian mathematics: YBC 7289 in context", *Historia Mathematica* 25 (1998), 366-378, unread (listed in section 6). The project's check `[code]`: 1;24,51,10 = 1.414212963, against the square root of 2 = 1.414213562; 42;25,35 = 42.426388889, against 30 times the square root of 2 = 42.426406871.

## 2. The cells that need a later tier or a reading

| Cell | Needs | Why |
|---|---|---|
| Measurement, historical apparatus (second members) | Tier 9 | Galileo's two pendulums of lead and cork (First Day, pp. 84 to 85; dossier `GALILEO_PENDULUM.md`) and Huygens's seconds pendulum of three horary feet (Part IV, dossier `HUYGENS_HOROLOGIUM.md`) need a restoring force |
| Projectiles, coupled effect (second member) | Tier 2 | Newton's drops from St Paul's (Principia, Book II; `NEWTONS_DROPS_FROM_ST_PAULS`) need drag as a force on a body with a mass; the preview of T1-02 is Tier 1's own member |
| Curvature, coupled effect | Tier 2 | the friction a car needs on a bend (a_n = F / m) has no force before Tier 2 |
| Constant speed, historical apparatus | a reading | the Third Day's definition and theorems of uniform motion (Crew and de Salvio, pp. 148 to 153): a search of the OCR text for "uniform motion" found nothing; the sprint reads the pages by number |
| Handedness, historical apparatus | a reading | Hamilton's quaternions (1843) or Gibbs's *Elements of Vector Analysis* (1881 to 1884) are unread |
| The arithmetic of ranges, alternate universe | an owner decision | section 5 |

## 3. Tier 0 specs

### T0-01 CRUISING_SWEEP

1. Constant speed on a line; sweep.
2. The time to cover a fixed distance is that distance over the speed.
3. `axes 1`; `step 0.01 s` `[label]`: the steps are small against the shortest time, 2.5 s. Five bodies named by their
   speed, each from x = 0 m at 2, 5, 10, 20 and 40 m/s, `a` = 0 m/s^2. Speeds `[label]`: they step by a factor between 2
   and 2.5, so the five points on the hyperbola t = L / v spread evenly in its logarithm. Each has a control. One watch
   each: x reaches 100.0 m (`[label]`, a round length). `stop when` the slowest watch.
4. Windows `[run]`: 50 ± 0.011 s, 20 ± 0.011 s (the two slowest; the others are 10, 5 and 2.5 s `[hand]` with windows of the same width). End at t = 50.01 ± 1.5e-14 s: positions 100.02, 250.05, 500.1, 1000.2, 2000.4 m, calculators equal. The product v t at each event is 100 m `[hand]`.
5. At t = 2.5 s the 40 m/s cart passes 100 m: the other four are at 5, 12.5, 25 and 50 m. Look at the order of the
   arrivals. At 5 s the 20 m/s cart passes. At 10 s the 10 m/s cart. At 20 s the 5 m/s cart.

   At 50 s the 2 m/s cart: each arrival comes at 100 / v, so doubling the speed halves the time (read the five times in
   a column and form the product). Try: a body at 0 m/s never arrives (a watch on it has no moment, A0.19).
6. Not an alternate universe.
7. Program (compiles `[run]`; the file's first lines):

```
scene "Cruising at five speeds"
axes 1
tier 0
step 0.01 s

body "Cart 2 m/s"
  x 0.0 m
  v 2.0 m/s
  a 0.0 m/s^2
# ... the same for 5, 10, 20 and 40 m/s
watch w2: "Cart 2 m/s".x reaches 100.0 m
# ... w5, w10, w20, w40
stop when w2
```

8. The x-t graph (five straight lines through the origin, slopes 2 to 40) with the 100 m line crossing them. The phase
   portrait (five horizontal lines at the speeds). No Lagrangian: a body without a mass.

### T0-02 CRUISING_ON_A_LATTICE

1. Constant speed on a line; alternate universe.
2. A speed is a limit of place over time, and it takes every real value only because a place can be any real number. On
   a lattice of cells of one length with a tick of one length of time, a speed is a whole number of cells a tick.
3. Bend A0.2 (`bend A0.2 1 mm`: the cell, `[label]`: 1 mm, so that the cell is far below a body's size yet a thousand times above the float's resolution at 1 m). `axes 1`; `step 1 ms` (the tick, `[label]`). Bodies: "Fast" at x = 0 m, v = 10 m/s (10 cells a tick); "Slow" at 0 m, v = 1 m/s (1 cell a tick). Watches: each reaches 100.0 m. Our universe's fall, tried in this world, is refused (see 6). `stop when` the slow watch.
4. The fast body reaches 100 m at tick 10 000: t = 10.000 s with a window of one tick; the slow at 100.000 s `[hand]: 100 m / 1 mm = 100 000 cells`. Both exact (no range from the step: the lattice's cell is the range). A third body at 0.5 m/s (0.5 cell a tick) is refused at its line.
5. Moments: t = 10 s (the fast cart crosses; look at the readout: the place changes in jumps of one cell, the velocity
   is one of two values). T = 100 s (the slow one). What to look at: the place column in the sandbox moves only in
   multiples of 1 mm. The velocity is a whole number of cells a tick, so there is no 0.5 m/s. Try: set the cell to 1 um
   and the tick to 1 ms: the lowest nonzero speed falls to 1 mm/s. The lattice approaches the line, and the speeds with
   it (this is the limit that defines v = dx/dt).
6. A0.2, "Space and time are continuous", lists no enforcing check today (its entry in `physics/assumptions/tier0.py`
   names the step only). The check to add: on the line of the Euler step in `physics/kinematics/line_particle.py` (the
   step that holds A0.17's `enforce` at line 63), `enforce("A0.2", on_lattice(x) and on_lattice(v * dt), ...)` when the
   universe's cell is set. Register the bend in `simulation/universe.py` (`register_bend("A0.2", ...)`, allowed:
   "continuous" (ours) or a length surely above zero, before a run). In our universe: `bend A0.2 1 mm` is refused as an
   unregistered assumption today (A0.43) and, once registered, our value "continuous" admits any real place. A place or
   a velocity off the lattice in the bent universe is refused at the Scene call naming A0.2: "a velocity of 0.5 m/s is
   0.5 cells a tick, and only whole cells a tick exist (A0.2 bent)".
7. Program (bend to register):

```
scene "Cruising on a lattice"
axes 1
tier 0
step 1 ms
bend A0.2 1 mm

body Fast
  x 0.0 m
  v 10.0 m/s
  a 0.0 m/s^2

body Slow
  x 0.0 m
  v 1.0 m/s
  a 0.0 m/s^2

watch fast_there: Fast.x reaches 100.0 m
watch slow_there: Slow.x reaches 100.0 m
stop when slow_there
```

8. Closed form against the stepped run on the lattice (the calculator's exact line against the staircase). The phase
   portrait shows two points, where the continuum shows a line. No Lagrangian statement.

### T0-03 TWO_CARS_THAT_MAY_HAVE_MET

1. Constant speed on a line, breakdown; also the arithmetic of ranges, breakdown.
2. Two bodies at equal nominal speeds whose speeds carry a range cannot be told apart from two that close: the relative velocity's range holds zero, and the calculator refuses to give a moment (A0.11, A0.19).
3. `axes 1`; `step 0.01 s`. "Car ahead" at x = 5.0 m, "Car behind" at 0.0 m, each at v = 3.0 m/s ± 0.05 m/s (the speedometer's half-unit, `[label]`), a = 0. Watch meet: "Car behind" meets "Car ahead" on x. `stop at 80 s`.
4. `[run]` (compiles): at 80 s the cars stand at 245 ± 4.1 m and 240 ± 4.1 m, v = 3 ± 0.051 m/s. The run prints a
   refusal: "the velocity Quantity(0.0, m/s, radius=0.10000000000000053) may be zero within its error range (A0.11): the
   ranges cannot decide whether it holds (A0.11)". By hand the gap is 5 ± 0.1 t m, so the ranges first overlap at t = 5
   / 0.1 = 50 s `[hand]`. Quote the refusal's id and text as printed.
5. Moments: t = 0 (gap 5 m, ranges far apart). T = 25 s (gap 5 ± 2.5 m: the cars are surely apart). T = 50 s (the gap's
   range reaches zero: they may have met). T = 80 s (gap ± 8 m: the order of the two cars is undecided). What to look
   at: the position ranges of the two cars overlap from 50 s on.

   At the end the meeting watch has refused. Try: narrow the speeds' range to ± 0.01 m/s: the overlap comes at 250 s.
   Widen the gap to 20 m: at 200 s.
6. Not an alternate universe.
7. Program (compiles `[run]` as `logs/p/TWO_CARS.scene` of this sprint):

```
scene "Two cars that may have met"
axes 1
tier 0
step 0.01 s

body "Car ahead"
  x 5.0 m
  v 3.0 m/s +- 0.05 m/s
  a 0.0 m/s^2

body "Car behind"
  x 0.0 m
  v 3.0 m/s +- 0.05 m/s
  a 0.0 m/s^2

watch meet: "Car behind" meets "Car ahead" on x
stop at 80 s
```

8. The x-t graph with a band for each car (the bands widen linearly and cross at 50 s). The phase portrait (two boxes
   that overlap).

### T0-04 MEETING_OF_RANGES

1. The arithmetic of ranges in motion, coupled effect (a meeting of two bodies that both carry ranges).
2. The moment two bodies meet is a quotient of their inputs, and its range is the quotient's range.
3. `axes 1`; `step 0.001 s`. Achilles at 0 m, v = 10.0 m/s ± 0.1 m/s; Tortoise at 100.0 m ± 0.5 m, v = 1.0 m/s ± 0.05 m/s `[label]` (speedometer-sized least counts); a = 0. Watch meet. `stop when meet`.
4. `[run]` (compiles): the event window 11.115 ± 0.25 s, validated True; stops at 11.112 s with Achilles at 111.12 ± 1.2 m and Tortoise at 111.112 ± 1.1 m. By hand `[hand]`: the shortest time is 99.5 / (10.1 − 0.95) = 10.874 s, the longest 100.5 / (9.9 − 1.05) = 11.356 s, centre 11.115, radius 0.241 s, inside the run's 0.25.
5. Moments: t = 0 (the gap 100 ± 0.5 m). T = 10.874 s (the earliest the meeting can be). T = 11.115 s (the centre). T =
   11.356 s (the latest). Look at the meeting window opening and closing on the x-t graph where the two bands cross.

   At the stop both ranges contain the same point. Try: halve each speed's range: the window's radius halves, to about
   0.12 s.
6. Not an alternate universe.
7. Program (compiles `[run]`):

```
scene "The meeting of two ranges"
axes 1
tier 0
step 0.001 s

body Achilles
  x 0.0 m
  v 10.0 m/s +- 0.1 m/s
  a 0.0 m/s^2

body Tortoise
  x 100.0 m +- 0.5 m
  v 1.0 m/s +- 0.05 m/s
  a 0.0 m/s^2

watch meet: Achilles meets Tortoise on x
stop when meet
```

8. The x-t graph with two bands and the window drawn where they overlap. The closed form of the interval, t = (x_T -
   x_A) / (v_A - v_T), evaluated at its corners.

### T0-05 ZENO_SPEED_RATIOS

1. The chase and Zeno; sweep (across the speed ratio r = v_tortoise / v_Achilles).
2. The stages of Zeno's race are a geometric series of ratio r, whose sum is the finite meeting time 100 / (v_A − v_T).
3. `axes 1`; `step 0.001 s`. Four races in four pairs, each Achilles at 0 m, 10 m/s, a tortoise 100 m ahead at v_T = 5, 2, 1, 0.1 m/s (r = 0.5, 0.2, 0.1, 0.01; `[label]`: the ratios span two decades). Four watches: Achilles meets Tortoise. Because one scene holds one watch per meeting, the preset holds four tortoises and one Achilles, with a watch for each pair. `stop at 21 s`.
4. Meeting times `[hand]`: 100 / (10 − v_T) = 20, 12.5, 11.111, 10.101 s. Number of Zeno's stages with a gap of at least 1 mm (a gap below a millimetre is under the least count of the scene's place, `[label]`) `[hand]`: 17, 8, 6 and 3 (stage k has the gap 100 r^k m, and stage k exists while that is at least 0.001 m). The run's event windows are quoted beside these times.
5. Moments: t = 10 s (every race finishes its first stage: Achilles at 100 m; the tortoises are at 150, 120, 110 and 101 m, that is 100 + v_T t at t = 10 s `[hand]`: 100 + 5 × 10, 100 + 2 × 10, 100 + 1 × 10, 100 + 0.1 × 10); t = 10.101 s (the r = 0.01 race ends); t = 11.111 s; t = 12.5 s; t = 20 s. Look at how the meeting time falls as r falls toward 0 (it tends to 10 s, the first stage). Try: r = 1 (v_T = 10 m/s) is T0-07: no meeting.
6. Not an alternate universe.
7. Program (written from the manual's forms; not compiled):

```
scene "Zeno's race at four speed ratios"
axes 1
tier 0
step 0.001 s

body Achilles
  x 0.0 m
  v 10.0 m/s
  a 0.0 m/s^2
body "Tortoise r=0.5"
  x 100.0 m
  v 5.0 m/s
  a 0.0 m/s^2
# ... the tortoises at 2, 1 and 0.1 m/s
watch m50: Achilles meets "Tortoise r=0.5" on x
# ... m20, m10, m01
stop at 21 s
```

8. The x-t graph (Achilles's line crosses four lines); the stage table as a staircase of times; no Lagrangian statement.

Built, after a correction: the spec's tortoise places at 10 s were 100 + v_T × 1 s (105, 102, 101 and 100.1 m), not 100 + v_T × 10 s. Corrected to 150, 120, 110 and 101 m `[hand]`; the run's traces read 149.99999, 119.99999, 110.00000 and 101.00000 m at t = 10 s. The meeting windows are as the spec expects: 20 ± 0.0011 s, 12.5 ± 0.0011 s, 11.1115 ± 0.00051 s and 10.1015 ± 0.00051 s. Registered as ZENO_SPEED_RATIOS; the explainer quotes the corrected places.

### T0-06 TORTOISE_SPEEDS_UP

1. The chase and Zeno; coupled effect (an acceleration joins the constant speed).
2. When the pursued body speeds up, the gap's equation is a quadratic with two roots: the pursuer catches it, and the pursued catches the pursuer again.
3. `axes 1`; `step 0.001 s`. Achilles at 0 m, v = 10.0 m/s, a = 0. Tortoise at 100.0 m, v = 1.0 m/s, a = 0.1 m/s^2
   (`[label]`: small enough that the first meeting stays near Zeno's 11 s). Watch first: Achilles meets Tortoise. `stop
   at 200 s` so that the second meeting is inside the run (the program stopped at 20 s is the compiled one).
4. `[run]` (compiles, stop at 20 s): the first meeting window 11.8975 ± 0.00051 s, validated True. Achilles at 200 m,
   Tortoise at 139.999 ± 0.0011 m and 3 m/s at 20 s. By hand `[hand]` from 0.05 t^2 − 9 t + 100 = 0: t = 11.8975 s and
   168.1025 s. Whether the scene's meeting watch reports a second event is to be read from the first run at 200 s. If it
   does not, the second root is quoted from the calculator's roots (`line_closed_form._real_roots`).
5. Moments: t = 10 s (Achilles at the tortoise's start; the tortoise at 115 m: 100 + 1 × 10 + 0.05 × 10² = 115 m
   `[hand]`); 11.8975 s (first meeting: the tortoise at 118.97 m moving at 2.19 m/s `[hand]`). T = 100 s (Achilles at
   1000 m, the tortoise at 100 + 100 + 500 = 700 m `[hand]`: it has begun to gain). T = 168.10 s (second meeting: the
   tortoise at 17.81 m/s passes Achilles). Look at the gap's sign on the x-t graph: parabola above, line below. Try: set
   a = 0.2 m/s^2: the roots move to 12.98 s and 77.02 s `[hand]` (0.1 t^2 − 9 t + 100 = 0, t = (9 ∓ sqrt(41)) / 0.2).
   Read both from the run.
6. Not an alternate universe.
7. Program (compiles `[run]`):

```
scene "The tortoise speeds up"
axes 1
tier 0
step 0.001 s

body Achilles
  x 0.0 m
  v 10.0 m/s
  a 0.0 m/s^2

body Tortoise
  x 100.0 m
  v 1.0 m/s
  a 0.1 m/s^2

watch first: Achilles meets Tortoise on x
stop at 200 s
```

8. The x-t graph (a line and a parabola, two crossings). The phase portrait (Achilles's point fixed in v, the tortoise's
   moving up).

Built, after a correction: the spec's place at 10 s was wrong: 100 + 1 × 10 + 0.05 × 10² = 115 m `[hand]`, where the spec had 110.5 m (an arithmetic slip). The run's trace reads 114.9995 m at 10 s. The first meeting's window 11.8975 ± 0.00051 s agrees with the hand value; the second root 168.1025 s (from t² − 180 t + 2000 = 0) has the run's window 168.103 ± 0.0021 s. Registered as TORTOISE_SPEEDS_UP.

### T0-07 CHASE_AT_EQUAL_SPEEDS

1. The chase and Zeno; breakdown.
2. A body in pursuit at the speed of its quarry never closes the gap. The meeting has no moment (A0.19), and Zeno's
   series has ratio 1 and diverges.
3. `axes 1`; `step 0.01 s`. Achilles at 0 m, 10.0 m/s; Tortoise at 100.0 m, 10.0 m/s. Watch meet: Achilles meets Tortoise on x. `stop at 30 s`.
4. `[run]` (compiles): no event; at 30 s Achilles 300 ± 4.6e-11 m, Tortoise 400 ± 8.2e-11 m, both 10 m/s: the gap is 100 m at every moment `[hand]`.
5. Moments: t = 0, 10 s, 30 s (the gap column reads 100 m each time). What to look at: the meeting watch stays pending.
   The Evidence panel shows no moment. Try: the tortoise at 9.99 m/s: the meeting at 100 / 0.01 = 10 000 s (beyond the
   stop). At 9 m/s: at 100 s.
6. Not an alternate universe.
7. Program (compiles `[run]`):

```
scene "A chase at equal speeds"
axes 1
tier 0
step 0.01 s

body Achilles
  x 0.0 m
  v 10.0 m/s
  a 0.0 m/s^2

body Tortoise
  x 100.0 m
  v 10.0 m/s
  a 0.0 m/s^2

watch meet: Achilles meets Tortoise on x
stop at 30 s
```

8. The x-t graph (two parallel lines); the phase portrait (one point).

### T0-08 ZENO_ON_A_LATTICE

1. The chase and Zeno; alternate universe.
2. On a lattice the stages of Zeno's race end after six, because the seventh gap is a tenth of a cell: Achilles passes the tortoise between two ticks, in finite steps.
3. Bend A0.2 as in T0-02 (cell 1 mm, tick 1 ms, `[label]`). Achilles at 0 m, v = 10 m/s (10 cells a tick). Tortoise at
   100.0 m, v = 1 m/s (1 cell a tick). Head start 100 m (the project's own CHASE-style numbers; the tortoise's stages
   `[hand]` as T0-05). Watch meet.
4. `[hand]`: the stage gaps are 100, 10, 1, 0.1, 0.01 and 0.001 m (stages 0 to 5). The stage times 10, 1, 0.1, 0.01,
   0.001 and 0.0001 s sum to 11.1111 s. The next gap, 0.1 mm, is a tenth of a cell and has no lattice stage. In cells,
   Achilles gains nine a tick: after tick 11 111 the gap is 1 cell (100 000 − 99 999) and after tick 11 112 it is −8
   cells: they never share a cell, and the meeting is bracketed in the tick (11.111 s, 11.112 s), which holds 100 / 9 =
   11.1111 s `[hand, code]`.
5. Moments: t = 10 s (stage 0 ends; tortoise at 110 m); 11 s; 11.1 s; 11.11 s; 11.111 s (gap = one cell); 11.112 s
   (passed). Look at the gap column shrinking by 9 cells a tick and the last stage with no room. Try: halve the cell to
   0.5 mm with the tick 0.5 ms: the same time to a tick of 0.5 ms. The continuum is the limit of the cell going to zero.
6. As T0-02: the check on the Euler step's line in `physics/kinematics/line_particle.py` and the bend registered in
   `simulation/universe.py`. The meeting watch's A0.21 bracket (`continuity brackets every event`) then returns the
   one-tick window. In our universe `bend A0.2 1 mm` is refused (A0.43, "only a registered assumption bends") and the
   infinite series is the explainer's calculator answer.
7. Program (bend to register):

```
scene "Zeno's race on a lattice"
axes 1
tier 0
step 1 ms
bend A0.2 1 mm

body Achilles
  x 0.0 m
  v 10.0 m/s
  a 0.0 m/s^2

body Tortoise
  x 100.0 m
  v 1.0 m/s
  a 0.0 m/s^2

watch meet: Achilles meets Tortoise on x
stop when meet
```

8. The x-t graph on the lattice (staircases); the stage table of ACHILLES_AND_THE_TORTOISE beside the lattice's six stages.

### T0-09 TIMED_FINISH

1. Measurement and its least count; coupled effect (a clock's step decides a race).
2. Two finishes 0.03 s apart are told apart only by a clock whose step is below about 0.009 s. The step is the least
   count.
3. `axes 1`; step is the sandbox control, run at 0.001 s, 0.01 s and 0.05 s. Two runners: A at 0 m, v = 10.00 m/s ±
   0.005 m/s. B at 0 m, v = 10.03 m/s ± 0.005 m/s (`[label]`: the 0.03 s gap is a typical margin of a close race; the
   speeds' ranges are the half-unit of the last digit). Watches: each reaches 100.0 m. `stop when` A's watch.
4. By hand `[hand]`: A's time 9.995 to 10.005 s; B's 9.9651 to 9.9751 s. The separation of the ranges 0.020 s to 0.040
   s. The run's windows are the calculator's ranges widened by the clock's step `[run]`: 9.970 ± 0.011 s and 10.000 ±
   0.011 s at 0.01 s; 9.9705 ± 0.0056 s and 10.0005 ± 0.0056 s at 0.001 s; 9.975 ± 0.026 s and 10 ± 0.051 s at 0.05 s.
   The centres differ by 10.000 − 9.970 = 0.030 s `[hand]`, so at 0.01 s the windows are apart by 0.030 − 2 × 0.011 =
   0.008 s `[hand]`, B's window first. At 0.05 s the half-widths sum to 0.077 s, more than 0.030 s, and the windows
   overlap `[hand]`. The verdict (agrees or disagrees, Evidence panel) is read at each of the three steps.
5. Moments: t = 9.97 s (B's window); 10.00 s (A's). At step 0.001 s the windows are apart by 0.019 s: B won; at 0.01 s they are apart by 0.008 s: B won; at 0.05 s they overlap: a tie by the project's rule (A0.9, agree when ranges overlap). Look at the windows drawn on the time axis.
6. Not an alternate universe. (The Patriot's own coupled effect, a clock's lag becoming a distance, is `PATRIOT_CLOCK`'s gap reading.)
7. Program (written from the manual; not compiled):

```
scene "A timed finish"
axes 1
tier 0
step 0.01 s

body A
  x 0.0 m
  v 10.00 m/s +- 0.005 m/s
  a 0.0 m/s^2

body B
  x 0.0 m
  v 10.03 m/s +- 0.005 m/s
  a 0.0 m/s^2

watch a_finishes: A.x reaches 100.0 m
watch b_finishes: B.x reaches 100.0 m
stop when a_finishes
```

8. The x-t graph with the finish line and the two windows; the closed form t = L / v with its interval.

Built, after a correction: the spec's 'touch' was wrong. At 0.01 s the windows are B's 9.970 ± 0.011 s and A's 10.000 ±
0.011 s. The centres differ by 0.030 s and each window reaches 0.011 s, so they are apart by 0.008 s and B's window ends
first `[hand]`, as the run gives. Registered as TIMED_FINISH at the spec's step of 0.01 s. The steps 0.001 s (apart, B)
and 0.05 s (overlap, a tie) are read from runs of the same build.

### T0-10 CLOCK_THAT_ROUNDS

1. Measurement and its least count; alternate universe.
2. A register that rounds its tick to the nearest place drifts one fourth as far as one that cuts it, and in the other direction.
3. Bend A0.44 to "nearest" (values: "chop" (ours), "nearest", "exact"). The scene of `PATRIOT_CLOCK`: `clock register 0.1 s places 23`, the Scud at the dataset's speed (the value that gives 575.546 m for the lag 0.343323 s, 1676.4 m/s, read from `PATRIOT_CLOCK`'s explainer), `stop at 100 h`.
4. `[code]`: 0.1 s in 23 places is 838860.8 ticks: the chop keeps 838860 (error 9.5367e-08 s a tick, the clock behind).
   Nearest keeps 838861 (error −2.3842e-08 s a tick, the clock ahead). Lags after 1, 8, 20, 48, 72 and 100 h: chop
   0.00343323, 0.0274658, 0.0686646, 0.164795, 0.247192, 0.343323 s (these equal the GAO figures `PATRIOT_CLOCK` reads:
   0.0034, 0.0275, 0.0687, 0.1648, 0.2472, 0.3433 s); nearest −0.000858307, −0.00686646, −0.0171661, −0.0411987,
   −0.0617981, −0.0858307 s (a quarter, ahead). The gate's error at 100 h: +575.546 m behind (chop) against −143.887 m
   ahead (nearest).
5. Moments: t = 1 h, 20 h and 100 h. Look at the sign of the lag and the ratio 4.000 between the two columns.
6. Assumption A0.44 ("A register keeps a set count of binary places"). The check on its line is
   `mathematics/register.py`, `chopped` (the `if low != high` branch at line 29 refuses a range that spans a tick). Add
   `rounded_to_nearest` beside it and let the Scene's bent value choose. A range that spans the half-tick refuses the
   same way. Our universe's refusal: `bend A0.44 nearest` is refused today (A0.43), and once registered, a register that
   rounds is refused in our universe by A0.44's own text ("cut after its binary places toward zero").
7. Program (bend to register; `clock register` compiles today):

```
scene "A clock that rounds"
axes 1
tier 0
step 1 h
bend A0.44 nearest
clock register 0.1 s places 23
# the Scud and the gate as the Patriot preset writes them
stop at 100 h
```

(Take the body lines from `python tools/world.py write PATRIOT_CLOCK`.)

8. The drift against time as a straight line in each universe (slopes in a ratio of 1 to −4).

### T0-11 CLOCK_WITHOUT_A_LEAST_COUNT

1. Measurement and its least count; alternate universe.
2. A clock with unbounded places has no lag, and so the Patriot's gate holds for ever. Only a register of a set count of
   places gives a lag.
3. Bend A0.44 to "exact": the register keeps a tenth of a second as the real number it is. Same scene as T0-10.
4. Lag at every hour: 0 s with the range of the exact tick (no cut), so the gate error is 0 ± the float's rounding. At
   100 h, the chop's 575.546 m is the loss in our universe `[code]`.
5. Moments: 1, 20, 100 h; look at the lag column reading 0 beside PATRIOT_CLOCK's. Try: set the places to 24 in our universe: the lag changes by the run's figure (the cut is the fractional part of 0.1 x 2^places, 0.6 of a tick at 24 places against 0.8 at 23, so the lag does not halve exactly `[hand]`: 0.6 x 2^-24 s a tick against 0.8 x 2^-23 s).
6. A0.44 as in T0-10; the check is the same line, which in this universe has no cut. Our universe's refusal: a register with no places count is refused by A0.44 (a register keeps a set count).
7. Program (bend to register): as T0-10 with `bend A0.44 exact` and no `clock register` line.
8. The same drift graph as T0-10 with a flat line.

### T0-12 RANGE_IN_MOTION

1. The arithmetic of ranges in motion; base case.
2. A body's place at a time is an interval whose ends are the place of the most and the least favourable inputs.
3. `axes 1`; `step 0.001 s`. "Cart" at x = 0.0 m ± 0.01 m, v = 3.0 m/s ± 0.05 m/s, a = 2.0 m/s^2 ± 0.1 m/s^2 (`[label]`: the half-units of the last digit, so that each input has the range a plain reading has). `stop at 5.0 s`.
4. `[run]` (compiles): at 5 s, x = 39.995 ± 1.6 m, v = 13 ± 0.56 m/s, calculator x = 40 ± 1.6 m. By hand `[hand]`: x is
   monotone in each input, so its range is exact: from 2.95 x 5 + 0.5 x 1.9 x 25 − 0.01 = 38.49 to 3.05 x 5 + 0.5 x 2.1
   x 25 + 0.01 = 41.51 m (radius 1.51, the run's 1.6 holds it). V from 12.45 to 13.55 m/s (radius 0.55; the run's 0.56
   holds it).
5. Moments: t = 0 (the box 0.01 m wide); t = 1 s (radius 0.11 m `[hand]`: 0.01 + 0.05 + 0.05); t = 5 s (1.51 m). Look at the band widening as t^2: the acceleration's range dominates after 1 s.
6. Not an alternate universe.
7. Program (compiles `[run]`; the watch of the earlier draft was dropped, since a crossing inside the range has no surely bracketed event):

```
scene "A range in motion"
axes 1
tier 0
step 0.001 s

body Cart
  x 0.0 m +- 0.01 m
  v 3.0 m/s +- 0.05 m/s
  a 2.0 m/s^2 +- 0.1 m/s^2

stop at 5.0 s
```

8. The x-t graph with its band; the phase portrait with the box (x range by v range) moving and growing.

### T0-13 GALILEOS_TRUNCATED_ROOTS

1. The arithmetic of ranges in motion; historical apparatus (a record's own arithmetic).
2. A number Galileo wrote after cutting a root to whole punti is the range of every value that cuts to it, [n, n + 1).
   The cut is the register's chop of A0.44.
3. Datasets: add to `simulation/datasets/galileo.py` a record `CALCULATIONS_116V` with keys and locators: each `stated` value with its source (the electronic edition's block, section 1.1): block C06 1306 (height 800), C07 1329 (828), C08 1460 (from 2667 x 800), C01 1131 (height 600), C10 115[9] (the edition's brackets kept), each with the least count one punto, read as the range [n, n + 1) (radius 0.5 punto about n + 0.5). Scene: five bodies at rest, each at x = (n + 0.5) punti ± 0.5 punti, the punto 0.94 mm to 0.9667 mm as in `GALILEOS_INCLINED_PLANE`; `stop at 0.001 s`. Evidence rows: each written root against the exact root of the folio's own inputs.
4. Exact roots `[code]`: 1306.39, 1329.06, 1460.68, 1131.37, 1159.66, each inside its written range [n, n + 1). A
   rounding would write 1306, 1329, 1461, 1131 and 1160, so two of the five (1460 and 1159 [bracketed in the edition])
   show a cut. The quotient of block C09, 800000 / 300, is written 2666 (a cut of 2666.67), and block C08 uses 2667 for
   the same quotient (a rounding).
5. Moments: the start only (a record). Four stages as Evidence rows: the rule (square of the distance as the height),
   the five roots, the cut against the round, the observed distances beside the rule (section 1.1's table: the ratios
   1.027, 1.008, 1.017, 1.036). What to look at: every observed distance is above the rule's, by 0.8 % to 3.6 %, and the
   rule's own cut is at most 1 punto, 0.1 % of 1000.
6. Not an alternate universe.
7. Program (needs the dataset; written for `body` at rest):

```
scene "Galileo's own roots on folio 116v"
axes 1
tier 0
step 0.001 s
# five bodies at rest at the written roots, each as x ... m +- 0.5 punto (unit written in metres from the record)
stop at 0.001 s
```

8. The number line with five ranges and five exact values; the x-t graph is a record (no motion).

Built: the five roots are placed as the range [n, n + 1) punti from the dataset's punto (PUNTO to PUNTO_166R), which is the spec's ±0.5 punto about n + 0.5 with the punto's own range. The record CALCULATIONS_116V was added to simulation/datasets/galileo.py (each written root as its midpoint n + 0.5 punti, the least count one punto).

### T0-14 RANGE_BY_ITS_INPUT

1. The arithmetic of ranges in motion; sweep (across the acceleration's range).
2. The position's radius grows as r_x + r_v t + r_a t^2 / 2.
3. `axes 1`; `step 0.001 s`. Four carts as T0-12 with a = 2.0 m/s^2 and ranges ± 0, 0.05, 0.1, 0.2 m/s^2 (`[label]`); `stop at 5.0 s`.
4. Radii at 5 s `[hand]`: 0.01 + 0.25 + 12.5 r_a = 0.26, 0.885, 1.51, 2.76 m; the run's will be a little wider as in T0-12 (1.6 against 1.51), and the preset quotes the run's.
5. Moments: t = 5 s with the four bands side by side. Look at the radius against r_a on a straight line of slope 12.5 m per (m/s^2).
6. Not an alternate universe.
7. Program: T0-12's body repeated four times with the four ranges on `a`.
8. The x-t graph with four bands; the sweep drawn with the formula's line over the four points.

### T0-16 GALILEOS_SHIP_CABIN

1. Relative motion on a line; historical apparatus.
2. A jump with the feet together covers equal spaces fore and aft on the deck however fast the ship goes, because velocities add by subtraction and the ship's share cancels on the deck (A1.13).
3. `axes 1`; `step 0.001 s`. Source: Salviati, *Dialogo* (1632), Second Day, pages 180 to 182 (section 1.3). Bodies: "Mark on the deck" at 0 m, v = 5 m/s (the ship; `[label]`: Galileo gives no speed, 5 m/s is about 10 knots); "Jumper, forward" at 0 m, v = 7 m/s; "Jumper, aft" at 0 m, v = 3 m/s (the jumper's push of 2 m/s relative to the deck, `[label]`: a standing jump); `stop at 0.8 s` (the hang time of such a jump, `[label]`: 0.8 s, which needs a rise of g t^2 / 8 = 0.79 m, `[hand]` with 9.82 m/s^2).
4. `[run]` (compiles as `logs/p/SHIP_CABIN.scene`): at 0.8 s the forward jumper at 5.6 m, the aft at 2.4 m, the mark at
   4.0 m. Against the deck the jumps are +1.6 m and −1.6 m `[hand]` from the run's places. On the shore frame they are
   5.6 m and 2.4 m.
5. Moments: t = 0 (all three at one place). T = 0.4 s (forward 2.8, aft 1.2, mark 2.0: relative ±0.8 m); t = 0.8 s
   (landing: ±1.6 m on the deck against 5.6 and 2.4 m on the shore). What to look at: the sandbox's frame control: in
   the deck frame the two jumps are mirror images. In the shore frame they differ by a factor 2.33. The text's list
   (flies, fish, drops, a throw to a friend) is quoted with its page and the speaker, and the explainer says that the
   passage prints no figure.
6. Not an alternate universe.
7. Program (compiles `[run]`):

```
scene "Galileo's cabin: the jump fore and aft"
axes 1
tier 0
step 0.001 s

body "Jumper, forward"
  x 0.0 m
  v 7.0 m/s
  a 0.0 m/s^2

body "Jumper, aft"
  x 0.0 m
  v 3.0 m/s
  a 0.0 m/s^2

body "Mark on the deck"
  x 0.0 m
  v 5.0 m/s
  a 0.0 m/s^2

stop at 0.8 s
```

8. Two x-t graphs, shore and deck frames side by side. The Galilean transformation x' = x − u t as a shear of the phase
   portrait.

### T0-17 DECK_SPEED_SWEEP

1. Relative motion on a line; sweep (across the ship's speed u).
2. The deck jump is 1.6 m for every u; the shore jump is (u ± 2 m/s) x 0.8 s.
3. As T0-16, five scenes (or five ships in one scene) with u = 0, 2, 5, 10, 20 m/s (`[label]`, spanning a ship at rest
   to a fast ferry). Jumpers at u ± 2 m/s.
4. `[hand]`: deck jumps ±1.6 m; shore forward 1.6, 3.2, 5.6, 9.6, 17.6 m; shore aft −1.6, 0.0, 2.4, 6.4, 14.4 m.
5. Moments: t = 0.8 s for each u. Look at the aft jump on the shore reaching zero at u = 2 m/s (the jumper stands still against the shore) and turning forward above it.
6. Not an alternate universe.
7. Program: T0-16 five times with the speeds changed (the first body's names carry u).
8. The shore jump against u as two straight lines of slope 0.8 s. The deck jump as a flat line at ±1.6 m.

### T0-18 SHIP_THAT_FLUTTERS

1. Relative motion on a line; breakdown.
2. The cabin shows nothing only while the ship's motion is uniform. An acceleration of the ship makes the two jumps
   unequal by a t^2, which a jumper reads (Galileo's "pur che il moto sia uniforme e non fluttuante in qua e in là").
3. T0-16 with the mark on the deck at a = 0.5 m/s^2 (`[label]`: a ship pitching in a swell; sets the asymmetry to 0.32 m).
4. `[run]` (compiles as the flutter of this sprint): at 0.8 s the jumpers at 5.6 m and 2.4 m, the mark at 4.1598 ±
   0.00021 m, v = 5.4 m/s. Against the deck the jumps are +1.44 m and −1.76 m `[hand]`: 2 t − a t^2 / 2 and −2 t − a t^2
   / 2. Their sum is −a t^2 = −0.32 m.
5. Moments: t = 0.4 s (relative +0.76, −0.84 m `[hand]`: 0.8 − 0.04 and −0.8 − 0.04); t = 0.8 s (1.44 and −1.76). Look at the mirror symmetry lost: the jump aft is longer on the deck. Try a = 0: T0-16.
6. Not an alternate universe.
7. Program (compiles `[run]`):

```
scene "A ship that flutters"
axes 1
tier 0
step 0.001 s

body "Jumper, forward"
  x 0.0 m
  v 7.0 m/s
  a 0.0 m/s^2

body "Jumper, aft"
  x 0.0 m
  v 3.0 m/s
  a 0.0 m/s^2

body "Mark on the deck"
  x 0.0 m
  v 5.0 m/s
  a 0.5 m/s^2

stop at 0.8 s
```

8. Deck-frame x-t graph with the parabola of the accelerating frame. No Lagrangian statement (the fictitious force of an
   accelerating frame is Tier 3's).

### T0-19 TIME_RUN_BACKWARDS

1. Constant acceleration (a throw and its return), second member of the alternate-universe cell. Also the second
   statement of what "time" is in Tier 0.
2. The equations of kinematics are the same for a negative step, so nothing in them points the arrow of time. And the
   Euler step that runs forward does not run back to where it began.
3. Bend A0.17 to "backward" (values: "forward" (ours), "backward"). Two programs. Forward: "Ball" at x = 0 m, v = 20 m/s, a = −surface_pull(earth), step 0.001 s, stop at 2 s. Backward: "Ball" at x = 20.36938 m, v = 0.35956 m/s (the forward run's end `[code]`), same a, step −0.001 s, stop at −2 s.
4. `[code]` (the Euler recurrence in the standard library, h = 0.001 s, 2000 steps each way): forward end x = 20.369380,
   v = 0.359560 m/s (the calculator, 20.35956 m, differs by half a g h T, 0.00982 m). Back x = 0.019640 m, v = 20.0
   exactly. The predicted error a T h = 0.019640 m (the derivation: x_back − x_0 = −a n h^2). So the round trip misses
   by twice the forward truncation.
5. Moments: t = 0 (the throw, 20 m/s). T = 1 s (x = 15.09 m, v = 10.18 m/s `[hand]`, the exact motion). T = 2 s (the
   forward run ends, 0.36 m/s short of the apex, which falls at 2.0366 s `[hand]`). Then the backward run's t = −1 s and
   t = −2 s (back at 0.0196 m). Look at the closure gap in the phase portrait (the return path ends 0.0196 m above the
   origin). Try: halve the step: the gap halves.
6. The check on its line: `Particle1D.step` in `physics/kinematics/line_particle.py`, `enforce("A0.17", decide(dt, ">",
   Quantity(0.0, SECOND)), ...)` at line 63, and the Scene's `_checked_step_size` in `simulation/scene.py` line 809 (`if
   dt.lower <= 0.0`, A0.35). The bend changes both to "dt is surely of the universe's sign". The creative-mode lift
   already runs the particle's step backward
   (`tests/test_tier0_enforcement.py::test_a_lifted_a0_17_runs_both_steps_backward_with_the_bound_holding`), so the
   sprint adds the scene's windows, the watches' bracket order and the clock to it. Refusal in our universe, today: "a
   step size must be a surely positive time" (A0.35), naming A0.17.
7. Program (bend to register):

```
scene "Time run backwards"
axes 1
tier 0
step -0.001 s
bend A0.17 backward

body Ball
  x 20.36938 m
  v 0.35956 m/s
  a -surface_pull(earth)

stop at -2 s
```

8. The phase portrait of the two runs (a loop that fails to close by 0.0196 m). The x-t graph of both. The reversible
   statement is the Hamiltonian one of Tier 5 (velocity Verlet, which is its own time reverse). Tiers 0 and 1 show the
   Euler step's failure of it.

## 4. Tier 1 specs

### T1-01 VERTICAL_THROW_APEX

1. Vectors and their components; breakdown.
2. A direction is the vector over its length, and the length of a vector at the top of a vertical throw is zero, so the tangent is refused there (A1.21, A1.28) while a ball thrown at 45 degrees keeps the direction (1, 0) at its top.
3. `axes 2`; `step 0.001 s`. A path "Ball" of kind `constant_acceleration` at x = (0, 0) m, v = (0, 20) m/s, a = (0, −surface_pull(earth)) (`[label]` the 20 m/s: a throw a hand can give; the 45-degree companion has `v polar(20 m/s, 45 degrees)`). The stop is at the apex time v / g = 2.0366 s `[code]`, height 20.3661 m.
4. `[run]` (compiles; stop at 2.037 s, 0.4 ms past the apex): r = (0, 20.3661 ± 1.3e-7) m, v = (0, −0.00379497 ± 1.3e-7) m/s, speed 0.00379497 m/s, T = (0, −1 ± 6.4e-5), N refused (A1.22: "the curvature's range holds zero"). At the apex itself the speed's range holds zero and the tangent is refused by A1.21, the text to be read from the run at a stop of 2.0366 s (the first run decides the wording; quote it). The 45-degree ball at its top: v = (14.142, 0), T = (1, 0) `[hand]`.
5. Moments: t = 1 s (v = (0, 10.18) m/s `[hand]`, T = (0, 1)). T = 2.0366 s (the apex: the direction has no value). T =
   2.037 s (T = (0, −1): the direction has flipped through zero). Look at the arrow of velocity shrinking to a point and
   reappearing reversed. Try the 45-degree ball: the arrow shrinks to its horizontal part and stays a vector.
6. Not an alternate universe.
7. Program (compiles `[run]` for the vertical throw):

```
scene "Straight up: the apex"
axes 2
tier 1
step 0.001 s

path Ball
  kind constant_acceleration
  x (0.0, 0.0) m
  v (0.0, 20.0) m/s
  a (0.0 m/s^2, -surface_pull(earth))

stop at 2.0366 s
```

8. Vector form (an arrow) beside components (two numbers); the phase portrait in y (the vertical axis passes through zero speed).

### T1-02 AIR_PREVIEW

1. Projectiles; coupled effect (the air, Tier 9's drag, previewed).
2. A drag that grows with the speed shortens the range and the flight. Tier 1 can show a first-order preview with its
   model error carried, and Tier 9 owns the law.
3. `axes 2`; `step 0.001 s`; body "Ball" at (0, 0) m, v = polar(20 m/s, 45 degrees), a = (0, −surface_pull(earth)). The
   drag as scheduled changes (A0.26, item 58: they superpose): 12 windows of 0.25 s, each acceleration set from the
   vacuum velocity at the window's start, a = −k |v_vac| v_vac, with k = 0.005 per metre `[label]`: chosen to take about
   a seventh of the range; the sandbox's control. No source read (a baseball's and a cannon ball's k are Tier 9's to
   take from their datasets). The windows `[code]`, in m/s^2 as (ax, ay): from 0.00 s (−1.4142, −1.4142); 0.25 (−1.2973,
   −1.0721); 0.50 (−1.1942, −0.7796); 0.75 (−1.1089, −0.5314); 1.00 (−1.0457, −0.3196); 1.25 (−1.0087, −0.1332); 1.50
   (−1.0009, 0.0416); 1.75 (−1.0229, 0.2201); 2.00 (−1.0729, 0.4171); 2.25 (−1.1473, 0.6452); 2.50 (−1.2416, 0.9138);
   2.75 (−1.3518, 1.2296). Watches: top: Ball.v.y reaches 0.0 m/s. Landing: Ball.y reaches 0.0 m.
   `carry_model_error("the preview's drag set from the vacuum velocity", ...)` with the size below.
4. `[code]` (a standard-library integration, step 1e-4 s, trapezoid velocity update; the figures are the sprint's, and
   Tier 9's engine reproduces them): vacuum range 40.732 m, flight 2.880 s. With the full quadratic drag 35.274 m, 2.767
   s (the range drops 13.4 %). The windowed preview 34.088 m, 2.717 s. So the preview's own model error is 1.19 m on the
   range (3.4 % of the true range) at k = 0.005 per metre. At k = 0.01 per metre: true 31.297 m, preview 28.377 m, error
   2.92 m. The explainer quotes the model error as the first omitted term and says the preview over-counts the drag,
   since the vacuum velocity is larger than the true one.
5. Moments: t = 0 (the drag acts along the velocity, 2.0 m/s^2 in size against g). T = 1.5 s (the top of the vacuum
   path: the drag has no vertical part against the weight, +0.04 m/s^2). T = 2.72 s (the preview lands, 0.16 s before
   the vacuum ball). The vacuum ball's range beside it. Look at the two parabolas and the asymmetry of the drag path: it
   falls steeper than it rises. Try: k = 0.01 per metre; the angle for the longest range moves below 45 degrees (Tier 9
   reads it).
6. Not an alternate universe.
7. Program (the language admits one `accelerate` line per window; the vector form of `accelerate` is to be read by the builder from `MANUAL.md` and the compiler; if the grammar admits only a scalar the window is two lines, one per axis):

```
scene "An air preview"
axes 2
tier 1
step 0.001 s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 degrees)
  a (0.0 m/s^2, -surface_pull(earth))
accelerate Ball by (-1.4142 m/s^2, -1.4142 m/s^2) from 0 s to 0.25 s
accelerate Ball by (-1.2973 m/s^2, -1.0721 m/s^2) from 0.25 s to 0.5 s
# ... ten more windows, from the table above
watch top: Ball.v.y reaches 0.0 m/s
watch landing: Ball.y reaches 0.0 m
stop when landing
```

8. Components against vector (the drag couples the axes: the x equation holds the y speed). The phase portrait (x, v_x)
   loses its flat line. No Lagrangian: Tier 5 gives the energy equation, Tier 9 the drag. The later-tier members of this
   cell: Newton's drops from St Paul's (`NEWTONS_DROPS_FROM_ST_PAULS`, Tier 2), the cannon range table
   `CANNON_RANGE_TABLE` named in the tier notes (it needs Tier 9's drag table; the backlog item
   "tests/test_tier1_families.py fails on main" is closed by correcting `docs/notes/tier_notes/tier1.md` to name
   AIR_PREVIEW, or by building the table in Tier 9).

### T1-03 GALILEOS_CANNON_ON_THE_TOWER

1. Projectiles; historical apparatus (second member).
2. Shots fired level from a tower at any speed fall to the ground in the one time of a stone dropped from the muzzle, since the horizontal and vertical parts are independent (Sagredo, Second Day, page 148: A1.5).
3. Source: Galileo, *Dialogo* (1632), Second Day, page 148, Sagredo (section 1.3). `axes 2`; `step 0.001 s`. The tower's height is not given: 50 m `[label]`, a tall tower, kept short enough that a shot of 10 000 braccia (5.5 to 5.8 km) leaves the field's uniform part only slightly (the model error is carried). The braccio 0.5671 m ± 0.0165 m (the midpoint and half-width of 0.5506 to 0.5836 m, section 1.3 and the explainer of `GALILEOS_INCLINED_PLANE`). Four bodies at (0, 50) m: shots of 1000, 4000, 6000 and 10 000 braccia, each with v = (n braccio / fall time, 0) where the fall time is sqrt(2 H / g) = 3.1911 s `[code]` and a = (0, −surface_pull(earth)). Four watches: each reaches y = 0 m. Model errors: `uniform_field_model_error(50 m, "earth")` and `turning_model_error(5836 m, "earth")` = 0.00899556 m/s^2 `[code]`. `stop when` the last watch.
4. `[run]` (compiles for the 1000 and 10 000 braccia shots): speeds 177.713 ± 5.2 and 1777.13 ± 52 m/s. Both land in the
   window 3.192 ± 0.0011 s, validated, with the vertical speed −31.3462 m/s. Landings at 567.1 ± 17 m and 5671 ± 170 m
   `[hand]` (the run's step adds 0.001 s of drift at the stop). By hand `[code]`: 4000 braccia 710.8 ± 20.7 m/s and 6000
   braccia 1066.2 ± 31.0 m/s.
5. Moments: t = 0 (four balls leave at 178 to 1777 m/s from one point; look at the arrows' lengths). T = 1.6 s (the four
   balls at one height, 37.43 m above the ground, 12.57 m below the muzzle `[hand]`: 0.5 x 9.82022 x 1.6^2); t = 3.19 s
   (all four land together). Look at the one vertical column of the four balls at every instant. The explainer quotes
   Sagredo's list of the four ranges and says Galileo's distances need no air and no turning of the field. The 10
   000-braccia shot is T1-04's first row.
6. Not an alternate universe.
7. Program (compiles `[run]` with two of the four shots):

```
scene "Galileo's gun on the tower"
axes 2
tier 1
step 0.001 s

let braccio = 0.5671 m +- 0.0165 m
let fall = sqrt(2 * 50 m / surface_pull(earth))

body "Shot 1000 braccia"
  x (0.0, 50.0) m
  v (1000 * braccio / fall, 0.0 m/s)
  a (0.0 m/s^2, -surface_pull(earth))
# ... 4000, 6000 and 10000 braccia
watch near: "Shot 1000 braccia".y reaches 0.0 m
# ... the other three
stop when far
```

8. The x-t graphs of four shots against one y-t graph (one curve for all four); vector and components.

### T1-04 LONG_SHOT

1. Projectiles; breakdown (the second member, beside THROWN_AT_A_WALL): the range past the field's turning.
2. The uniform field is a model whose direction turns by d / R over a flight of ground distance d. Beyond a distance the
   model's error is carried and then dominates.
3. `axes 2`; `step 0.001 s`. Three level-ground shots at 45 degrees, to 1, 10 and 100 km in the uniform field, with speeds sqrt(R_target g) = 99.10, 313.37 and 990.97 m/s `[hand]`, flight times sqrt(2) v / g = 14.27, 45.13 and 142.7 s `[hand]`. Each carries `turning_model_error(d, "earth")`: 1.54139e-3, 1.54139e-2 and 0.154139 m/s^2 `[code]`, which are 1.6e-4, 1.6e-3 and 1.6e-2 of g. Watches: each lands. `stop at 150 s`.
4. The landings are the uniform field's: 1000, 10 000 and 100 000 m by construction `[hand]`, with ranges that grow with
   the model error. The explainer reads the three errors and the rows' verdicts from the run. The true path under the
   planet's point-mass pull is Tier 5's (`LONG_SHOT` there). This member stops at the carried error.
5. Moments: the three landings, each with the model error beside the position's range. Look at the error's growth by ten
   for each ten of range. Try: the model error equals g x 1.6 % at 100 km. At what range would the error reach 10 % of
   g? (a range of 640 km `[hand]`: d = 0.1 R).
6. Not an alternate universe.
7. Program: three bodies as in `GALILEOS_CANNON_ON_THE_TOWER` with `v polar(speed, 45 degrees)` and `model error` lines from the value above.
8. Components beside the vector; the planet's pull (Tier 5) is the other formulation.

### T1-05 A_WORLD_WHERE_THE_AXES_TALK

1. Projectiles; alternate universe.
2. The parabola exists because the two axes are independent (A1.5; Huygens's third hypothesis, Part II of the
   *Horologium*: "both can be considered separately, neither being impeded by the other", in the dossier). A rate k that
   couples them bends it.
3. Bend A1.5 to a coupling k in 1/s (values: 0 (ours), or a plain rate with its range), meaning a_x = −k v_y (a horizontal acceleration against the vertical velocity). `axes 2`; `step 0.001 s`. Body "Ball" at (0, 0) m, v = polar(20 m/s, 45 degrees), a = (0, −surface_pull(earth)). Four balls with k = 0, 0.05, 0.1, 0.2 per second `[label]`: small against the flight time's inverse (0.35 per second), so the path stays a bent parabola. Watch: each lands.
4. `[code]` (the closed form x(t) = v_x t − k (v_y t^2 / 2 − g t^3 / 6); y as in our universe): range 40.732, 39.755,
   38.777, 36.822 m for k = 0, 0.05, 0.1, 0.2 per second. The top of the flight stays at 10.183 m and falls at half the
   range (the path stays symmetric). The landing velocity stays (14.142, −14.142) m/s. The range falls by k times (2/3)
   H T = 19.55 m per unit k `[hand]`.
5. Moments: the top (t = 1.44 s); the landing (t = 2.88 s). Look at the four paths on one set of axes: the same height, shorter ranges. Try k = −0.1 per second: the range grows.
6. Assumption A1.5 ("The axes are independent"). The check is on the line that steps each axis from its own components
   (`physics/kinematics/vector_particle.py`, the Euler step; `physics/kinematics/vector_closed_form.py` for the
   calculator, to be located by `grep -n "A1.5"`), changed to add k times the other axis's velocity. The bend registers
   in `simulation/universe.py` before a run. Our universe's refusal: `bend A1.5 0.1 1/s` is refused today (A0.43). Once
   registered, our value 0 admits no coupling and a call that couples the axes is refused naming A1.5.
7. Program (bend to register):

```
scene "A world where the axes talk"
axes 2
tier 1
step 0.001 s
bend A1.5 0.1 1/s

body Ball
  x (0.0, 0.0) m
  v polar(20 m/s, 45 degrees)
  a (0.0 m/s^2, -surface_pull(earth))

watch landing: Ball.y reaches 0.0 m
stop when landing
```

8. Components (the coupling is a matrix, `[[0, −k], [0, 0]]`, acting on the velocity: the matrix of A1.29) beside the
   vector. The phase portrait (x, v_x) now drifts.

### T1-06 YBC_7289_DIAGONAL

1. The metric and taxicab space; historical apparatus.
2. The diagonal of a square of side s is s times 1.41421356..., the Euclidean length of (s, s). The Babylonian scribe's
   1;24,51,10 holds it to six places, and the same displacement is 2 s in the taxicab norm and s in the max norm.
3. Source (secondary, section 1.5): the tablet's square of side 30 with the diagonal marked 42;25,35 and the ratio
   1;24,51,10. The unit of "30" is not stated in the number. It is taken as 30 m `[label]`, since the ratio is
   dimensionless. `axes 2`; `step 0.001 s`. Body "Corner" at (30, 30) m at rest. The distance from the origin is read
   under A1.3's three values. Evidence rows: the tablet's 42;25,35 = 42.42638889 ± 1/7200 (half a unit of the last
   sexagesimal place) against the project's 30 sqrt(2) = 42.42640687 m `[code]`: they agree; the ratio 1;24,51,10 =
   1.414212963 ± 1/432 000 against sqrt(2) = 1.414213562: agree (the difference, 6.0e-7, is a seventh of the last
   place).
4. Readings: Euclidean 42.4264 m; taxicab 60 m; max 30 m `[hand]`. The tablet's two numbers as above.
5. Moments: the start only (a record scene). Four stages as Evidence rows: the square; the diagonal as the scene's norm,
   the square root of a sum of squares (A1.3); the tablet's number. The same displacement in two other metrics. Look at
   the three numbers for one displacement. The explainer says it reads the tablet through Wikipedia and lists the
   primary for the owner.
6. Not an alternate universe (the other two metrics are the sandbox's switch on A1.3, already registered).
7. Program (compiles with `bend A1.3 manhattan` as a variant; run in Euclid):

```
scene "YBC 7289: the diagonal of a square of side 30"
axes 2
tier 1
step 0.001 s

body Corner
  x (30.0, 30.0) m
  v (0.0, 0.0) m/s
  a (0.0, 0.0) m/s^2

stop at 0.001 s
```

8. The vector (30, 30) and its components; three unit circles (a circle, a diamond, a square) as the metric's three pictures.

### T1-07 NORMS_AROUND_THE_CIRCLE

1. The metric and taxicab space. Sweep and breakdown (the same speed read under three norms at seven headings, and the
   same velocity read in turned axes).
2. A speed is the norm of the velocity. At one speed in the Euclidean norm, the taxicab and max norms read 10 (cos t +
   sin t) and 10 max(cos t, sin t), so a length depends on the axes chosen, which Euclid's does not.
3. Bend A1.26 (registered: euclidean, manhattan, chebyshev; at any moment). `axes 2`; `step 0.01 s`. Seven bodies at the origin with v = polar(10 m/s, theta) at theta = 0, 15, 30, 45, 60, 75, 90 degrees (`[label]`: steps of 15 degrees), a = 0. `stop at 1 s`.
4. Euclid: 10.000 m/s at every heading `[hand]`. Taxicab `[code]`: 10.0, 12.2474, 13.6603, 14.1421, 13.6603, 12.2474,
   10.0 m/s. Max: 10.0, 9.6593, 8.6603, 7.0711, 8.6603, 9.6593, 10.0 m/s. The bodies at 1 s `[run]` (compiles, two
   headings): (10, 0) m and (7.07107, 7.07107) m. The run prints the Euclidean speed in its path readout. The taxicab
   and max readings are the sandbox's speed reading under A1.26 (to be confirmed on the first sandbox run).
5. Moments: the seven headings read at t = 1 s. Look at the polar plot: a circle, a diamond (to 14.14 at 45 degrees) and
   a square (to 7.07 at 45 degrees). The explainer's closing note: the work-energy theorem, d(½ m v . v) / dt = F . v,
   holds for the norm that comes from the dot product only (`docs/notes/tier_notes/tier1.md`, the energy passage). The
   demonstration with a mass is Tier 2's.
6. Not an alternate universe (the switch is registered).
7. Program (compiles `[run]` with two headings; the rest are the same lines at the other angles):

```
scene "Ten metres a second at seven headings"
axes 2
tier 1
step 0.01 s
bend A1.26 manhattan

body "Heading 0"
  x (0.0, 0.0) m
  v polar(10 m/s, 0 degrees)
  a (0.0, 0.0) m/s^2
# ... 15, 30, 45, 60, 75 and 90 degrees
stop at 1.0 s
```

8. Three unit circles; the vector beside its components in turned axes.

### T1-08 TWO_NORMS_AT_ONCE

1. The metric and taxicab space. Coupled effect (the norm of a vector and the distance between bodies are two Scene
   choices, A1.26 and A1.3).
2. With Euclid's distance and the taxicab norm of velocity, a pair closing along a line reads a closing speed of 14 m/s while the distance between them falls at 10 m/s.
3. `axes 2`; `step 0.001 s`; A1.3 left at euclidean (before a run), `bend A1.26 manhattan` (at any moment). Body A at
   (0, 0) m, v = (6, 0) m/s. Body B at (30, 40) m, v = (0, −8) m/s (`[label]`: a 3-4-5 triangle scaled by ten, so the
   numbers are whole). Watches by axis: A.x reaches 30.0 m and B.y reaches 0.0 m (the first draft's `A meets B` is
   refused: "which axis?"; the compiled form needs `on x`, and the two bodies meet only at (30, 0) m). `stop at 5.0 s`.
4. `[hand]`: the gap B − A is (30, 40): Euclid 50 m, taxicab 70 m, max 40 m. The relative velocity (−6, −8): 10, 14, 8
   m/s; the distance falls at (30 x 6 + 40 x 8) / 50 = 10 m/s. The pair meets at 5.0 s at (30, 0) m. The 14 and the 10
   are the two readings. Their ratio is the metric's.
5. Moments: t = 0 (gap 50 m, relative speed 14 m/s under the taxicab norm). T = 2.5 s (gap (15, 20): 25 m, 35 m, 20 m);
   t = 5 s (the meeting). Look at the two arrows: the relative velocity in Euclid's length and in the taxicab length.
   Try the norm back to Euclid: the closing speed reads 10.
6. Not an alternate universe (both switches are registered).
7. Program (the first line's `meets` is replaced by two position watches; compile to confirm):

```
scene "Two norms at once"
axes 2
tier 1
step 0.001 s
bend A1.26 manhattan

body A
  x (0.0, 0.0) m
  v (6.0, 0.0) m/s
  a (0.0, 0.0) m/s^2

body B
  x (30.0, 40.0) m
  v (0.0, -8.0) m/s
  a (0.0, 0.0) m/s^2

watch a_there: A.x reaches 30.0 m
watch b_there: B.y reaches 0.0 m
stop at 5.0 s
```

8. The vector (relative velocity) beside its components; three unit circles.

### T1-09 TAXICAB_CIRCLE

1. Curvilinear motion, uniform circular motion and curvature; alternate universe (one preset for three cells).
2. In a world whose distance is the taxicab one, a circle is a diamond, its circumference is four times its diameter, and the acceleration of a body round it is zero on the sides and a kick at the corners, so v^2 / r has no value.
3. Bends A1.3 and A1.26 to manhattan (both registered; the first before a run). `axes 2`; `step 0.001 s`. A path of kind `polygon` at centre (0, 0) m, radius 10.0 m, phase 0, period 8.0 s, kicks 4 (Newton's polygon; its vertices (10, 0), (0, 10), (−10, 0), (0, −10) m are the points at taxicab distance 10 m from the origin `[hand]`). `stop at 8.0 s`.
4. `[run]` (compiles; stop at 3 s): r = (−5, 5) m, v = (−5, −5) m/s, a = (0, 0), normal v^2 / rho = 0 and N refused
   (A1.22). The path readout's Euclidean speed is 7.07107 m/s. `[hand]`: the taxicab speed is |−5| + |−5| = 10 m/s on
   every side. The taxicab length of a side is 20 m and of the circle 80 m, so circumference over diameter (80 / 20) is
   4, not 3.14159. Each corner kicks the velocity by (0, −10) m/s every 2 s. In a Euclidean world the same period and
   radius for a true circle give v = 7.854 m/s and a = 6.169 m/s^2 `[hand]`.
5. Moments: t = 1 s (mid-side: a = 0); t = 2 s (the first corner: the velocity jumps from (−5, 5) to (−5, −5) m/s). T =
   4 s, 6 s (the other corners); t = 8 s (back). Look at the acceleration arrow: absent between the corners and a spike
   at them. The circle and the radius readings. Try the Euclid switch: A1.3 back to euclidean: the same path is the
   inscribed square of `NEWTONS_POLYGON`.
6. Assumptions A1.3 ("Lengths are measured by the scene's metric") and A1.26. Both registered, `bend` lines compile
   today. Our universe's refusal: the other metrics are refused in our universe by their own values (euclidean is ours).
   The check is the sandbox's, on the readings' lines that take a norm.
7. Program (compiles `[run]` as printed):

```
scene "A circle in a taxicab world"
axes 2
tier 1
step 0.001 s
bend A1.3 manhattan
bend A1.26 manhattan

path Stone
  kind polygon
  centre (0.0, 0.0) m
  radius 10.0 m
  phase 0.0
  period 8.0 s
  kicks 4
  pole (0.0, 0.0) m

stop at 8.0 s
```

8. The orbit drawn in both metrics. The acceleration as an impulse train (the polygon-of-kicks statement of the circle,
   the Tier 1 formulation Newton used). Lagrangian and Hamiltonian forms need a mass.

### T1-10 HUYGENS_THEOREMS_ON_CIRCLES

1. Uniform circular motion and v^2 / r; sweep (across the radius and the speed).
2. The acceleration of a body round a circle is v^2 / r: it grows as the square of the speed at one radius (Huygens III), falls with the radius at one speed (II), and grows with the radius at one period (I).
3. Source: `HUYGENS_HOROLOGIUM.md`, Part V, Theorems I to V in the Latin as the dossier reads it (section 1.4). The
   kinematic form is the project's. `axes 2`; `step 0.001 s`. Three sets of paths of kind `circle` about the origin:
   - at one speed 3 m/s, radii 1, 2, 4 m (omega 3, 1.5, 0.75 rad/s);
   - at one radius 2 m, speeds 1, 2, 3, 4 m/s (omega 0.5, 1, 1.5, 2 rad/s);
   - at one period 2 pi s (omega 1 rad/s), radii 1, 2, 4 m (Theorem I).
   Each `[label]` for its numbers: round values that spread the ratio. Then a fall: "Faller" at (5, 0) m, v = 0, a = (0, −18) m/s^2, beside the circle of radius 2 m at 3 rad/s (Theorem V).
4. `[code]` and `[hand]`: first set a = 9, 4.5, 2.25 m/s^2 (periods 2.094, 4.189, 8.378 s). Second set 0.5, 2, 4.5, 8
   m/s^2. Third set a = 1, 2, 4 m/s^2 with v = 1, 2, 4 m/s. Theorem IV: at a = 4 m/s^2, radii 1 and 4 m have speeds 2
   and 4 m/s and periods 3.14 and 6.28 s, a ratio 2 = the square root of 4. Theorem V `[run]` (compiles as
   HUYGENS_FALL): the circle's normal v^2 / rho = 18 ± 2e-13 m/s^2 at speed 6. The faller reaches 6 m/s in the window
   0.3335 ± 0.00051 s and falls 1.0 m (half the radius) in 0.334 ± 0.0011 s, so the speed the fall gains through r / 2
   is the circle's speed: v^2 = a r = 36.
5. Moments: for the first set, t = 0 (the three radii). For the fall, t = 0.3333 s (speed 6 m/s after 1 m): the same
   speed as the ball on the circle. Look at the readings table: a against v^2 / r in three columns. Try: v = 6 m/s at r
   = 2 m (a = 18) and a Faller at a = 18: the identity holds for any pair.
6. Not an alternate universe.
7. Program (compiles `[run]` for the fall and the circle):

```
scene "Huygens: the fall through half the radius"
axes 2
tier 1
step 0.001 s

path Ball
  kind circle
  centre (0.0, 0.0) m
  radius 2.0 m
  phase 0.0
  rate 3.0 rad/s
  pole (0.0, 0.0) m

body Faller
  x (5.0, 0.0) m
  v (0.0, 0.0) m/s
  a (0.0 m/s^2, -18.0 m/s^2)

watch fall: Faller.v.y reaches -6.0 m/s
watch half: Faller.y reaches -1.0 m
stop when half
```

8. The circle's polar form (a_r = −r omega^2) beside the Cartesian (a = −omega^2 r vector). The fall as a Tier 0 line.
   The polygon of kicks. Not Lagrangian: the dossier gives no proofs and the force law is Tier 5's.

### T1-11 ACCELERATION_OFF_CENTRE

1. Uniform circular motion and v^2 / r; breakdown.
2. When the speed on a circle changes, the acceleration is a_t T + (v^2 / r) N and points away from the centre by the
   angle arctan(a_t / a_n). A = v^2 / r is only its normal part.
3. `axes 2`; `step 0.001 s`. A path of kind `circle`, centre (0, 0) m, radius 2.0 m, phase 0, rate 0 rad/s, rate_change 1.0 rad/s^2 (`[label]`: a wheel spun up from rest), pole at the centre. `stop at 3.0 s`.
4. `[run]` (compiles): at 3 s r = (−0.421592, −1.95506) m, v = (5.86518, −1.26477) m/s, a = (5.74938, 17.174) m/s^2,
   speed 6 m/s, tangential dv/dt = 2 ± 3.1e-13 m/s^2, normal v^2 / rho = 18 ± 3.7e-13 m/s^2, rho = 2 m, a_r = −18 m/s^2,
   a_theta = 2 m/s^2. `[hand]` (R = 2 m, alpha = 1 rad/s^2): a_n = alpha^2 t^2 R = 0.5, 2, 8, 18 m/s^2 and a_t = 2 m/s^2
   at t = 0.5, 1, 2, 3 s; |a| = 2.0616, 2.8284, 8.2462, 18.1108 m/s^2. The angle from the centre line 75.96, 45.00,
   14.04, 6.34 degrees.
5. Moments: t = 0.5 s (almost wholly tangential: 76 degrees off); t = 1 s (45 degrees: a_n = a_t); t = 3 s (6 degrees off: the formula is a good guide). Look at the acceleration arrow and its two parts. The explainer quotes the run's `a_r` and `a_theta`.
6. Not an alternate universe.
7. Program (compiles `[run]`):

```
scene "A wheel spun up: the pull is not toward the centre"
axes 2
tier 1
step 0.001 s

path Rim
  kind circle
  centre (0.0, 0.0) m
  radius 2.0 m
  phase 0.0
  rate 0.0 rad/s
  rate_change 1.0 rad/s^2
  pole (0.0, 0.0) m

stop at 3.0 s
```

8. The tangent-normal split beside the polar split (a_r, a_theta); both are in `tier1.md`. Phase portrait in the angle.

### T1-12 CYCLOID_EVOLUTE

1. Curvature and evolutes; historical apparatus (Huygens; the reading is pending).
2. The cycloid's radius of curvature is 4 R |sin(theta / 2)| and its centres of curvature trace an equal cycloid, the evolute Huygens used to make the pendulum isochronous.
3. Source: Huygens, *Horologium Oscillatorium* (1673), Part III (evolutes) and Part II (the cycloid), whose propositions
   the dossier lists as unread. The preset needs the proposition's number read from the Latin file named in the dossier.
   The numbers are the project's: a path of kind `cycloid`, start (0, 0) m, radius 1.0 m, rate 1.0 rad/s, so that theta
   = t. `axes 2`; `step 0.001 s`. Stops at t = pi / 2 and pi.
4. `[hand]` (derived from rho = (x'^2 + y'^2)^(3/2) / |x' y'' − y' x''| with x = R (theta − sin theta), y = R (1 − cos
   theta): the numerator is 8 R^3 sin^3(theta / 2) and the denominator 2 R^2 sin^2(theta / 2), so rho = 4 R sin(theta /
   2)): 0 at the cusp, 2.8284 m at theta = pi / 2, 4 m at the top. `[run]` (compiles, stop at 1.571 s): rho = 2.82872 ±
   3.3e-14 m, centre of curvature (2.571, −1.0002) m, which is the evolute's point. The formula at theta = 1.571 gives
   2.82872.
5. Moments: the cusp (rho = 0: the tangent is refused, A1.21); theta = pi / 2. The top (rho = 4 R, the centre of
   curvature 2 R below the arch). Look at the circle of curvature touching the arch. Try R = 2 m: every rho doubles.
6. Not an alternate universe.
7. Program (compiles `[run]` as printed):

```
scene "The cycloid's radius of curvature"
axes 2
tier 1
step 0.001 s

path Rim
  kind cycloid
  start (0.0, 0.0) m
  radius 1.0 m
  rate 1.0 rad/s

stop at 3.1416 s
```

8. The arch and its evolute drawn together; the polar split about a pole is the other statement. The cycloid's isochronism proofs are Tier 9's (pendulum).

### T1-13 HANDEDNESS_SWEEP

1. Handedness; sweep (across the sign and size of the angular velocity).
2. The velocity of a point on a turning wheel is omega x r, and reversing the sense of rotation reverses the sign of the cross product.
3. `axes 3`; `step 0.001 s`. Four paths of kind `helix`, radius 0.5 m, climb 0 m/s, rate −4, −2, 2, 4 rad/s (`[label]`; the existing RIGHT_HAND_WHEEL is 2 rad/s). `stop at 0.7854 s` (a quarter turn at 2 rad/s).
4. `[run]` (compiles for ±2 rad/s): valve at +2 rad/s: r = (−0.0006, 0.5, 0) m, v = (−1.0, −0.0012, 0) m/s, a = (0.0024,
   −2, 0) m/s^2. At −2 rad/s: r = (−0.0006, −0.5, 0) m, v = (−1.0, +0.0012, 0) m/s, a = (0.0024, +2, 0) m/s^2. Speed 1
   m/s, rho 0.5 m for both. `[hand]` for ±4: speed 2 m/s, a = 8 m/s^2. omega as a vector along +z for the positive rates
   and −z for the negative (the sandbox's overlay).
5. Moments: t = 0 (the four valves at (0.5, 0, 0)). T = 0.3927 s (an eighth of a turn at 2 rad/s: look at the senses). T
   = 0.7854 s (a quarter turn: the +2 valve at +y and the −2 valve at −y with the same x velocity). Look at the
   right-hand rule on the omega arrow. Try the left-handed switch (A1.27): `LEFT_HANDED_WORLD`.
6. Not an alternate universe (the switch is registered and already has its member).
7. Program (compiles `[run]` for two paths):

```
scene "Valves on wheels turning both ways"
axes 3
tier 1
step 0.001 s

path "Valve, 2 rad/s"
  kind helix
  radius 0.5 m
  rate 2.0 rad/s
  climb 0.0 m/s
# ... the valves at -2, 4 and -4 rad/s
stop at 0.7854 s
```

8. The vector (omega, r, v as arrows) beside the components; the cross product as the determinant (A1.30).

### The retrofits to existing explainers from the sources read

- `STONE_FROM_THE_MASTHEAD` / `STONE_FROM_THE_MAST` and `PASSING_SHIPS`: cite the *Dialogo* (1632), Second Day, page 148
  (Sagredo) for the two beats and the twenty braccia, and pages 180 to 182 (Salviati) for the cabin. State that the
  cabin passage prints no speed and no size. Labelled range for the ship: 20 braccia in two beats of a pulse of 60 to
  120 a minute is 5.5 to 11.7 m/s `[code]`.
- `GALILEOS_FOLIO_116V_FLIGHTS`: add Galileo's own rule (section 1.1: 1306, 1329, 1460, 1131 from the anchor 300 to 800) as a second prediction row beside the table, with the five ratios 1.000, 1.008, 1.017, 1.027, 1.036, and cite the electronic edition's blocks by name (C06 to C09, C01).
- `GALILEOS_FOLIO_107V`: add the four signs of folio 107v as an unexplained record (section 1.2).

## 5. The one cell with no spec: the arithmetic of ranges, alternate universe

The candidate bends are A0.7 (binary64 arithmetic, a world with fewer bits), A0.8 ("every range holds the truth", a
world whose readings carry no ranges) and A0.9 ("validated by overlapping ranges", a world that compares by equality).
None is built: A0.7 needs a quantity type of another width through the whole of `mathematics/`, A0.8 withdraws the
project's central guarantee, and A0.9's bend would make every validated event false. The recommendation, for the owner
(note 94: the coordinating session decides): the alternate universe of this topic is T0-11 (a clock with no least count)
and T0-10 (a register that rounds), which bend A0.44, the assumption about the numbers a clock holds. The topic's cell
then reads "T0-10, T0-11". If the owner wants a bend of A0.8, it is a design of its own (a `Scene` that drops ranges)
and a sprint of its own.

## 6. Sources for the owner

1. Museo Galileo's digital Ms. Gal. 72 (folio 116v's page image and its drawings D01 to D03): not tried. The Max Planck edition read here gives the folio's text blocks; its drawing pages answered 404.
2. Drake, *Galileo at Work* (Chicago, 1978), pp. 127 to 130, 132, 135 (the table of 116v's measured distances and his
   reading of the five heights); *Galileo: Pioneer Scientist* (Toronto, 1990), pp. 106 to 114, 116, 121; Naylor, *Isis*
   71 (1980), 550 to 570, on 107v and 116v. Paywalled or lending copies. The folio's measured distances stand on Drake's
   Table 1b as quoted.
3. The four signs of folio 107v (section 1.2): their meaning (Drake 1990, p. 10 or Naylor 1980).
4. Fowler and Robson, *Historia Mathematica* 25 (1998), 366 to 378: the primary for YBC 7289.
5. The Third Day's uniform motion (Crew and de Salvio, 1914, pp. 148 to 153): the archive.org text
   `dialoguesconcern010660mbp` is on disk in the sprint's scratch. The word search for "uniform motion" found nothing,
   so the page is to be read by number.
6. The Edizione Nazionale's Galilei, *Opere*, vol. 7, p. 212 (the cabin) and the 1632 page images, to confirm the page numbers read from the OCR's running heads (180 to 182, and 148).
7. Experiments of `docs/lab/experiments.md` for Stop 1 with no preset and no source read (the routes are untried this
   sprint): Stevin and de Groot (1586), Riccioli and Grimaldi (1640s), Benzenberg and Reich (1802 to 1831). Benzenberg
   and Reich needs the rotating frame (the Earth's turning), which is Tier 3 or later. Riccioli's pendulum clock needs
   Tier 9.
8. Hamilton (1843) or Gibbs (1881 to 1884) for the handedness historical cell.
9. Huygens, *Horologium Oscillatorium* Part III, the proposition numbers on evolutes (the Latin file named in the dossier).

## 7. The presets of Tiers 0 and 1 whose explainers are not yet narrated stage by stage

The test applied: the explainer's "Look" section holds fewer than three moments written as "At t = ...", each with a
number from the run and what to look at. By that count 34 of the 62 Tier 0 and 1 explainers pass (at least three) and 27
fail (below); `GALILEOS_INCLINED_PLANE` is the form (its Look paragraphs run from the first mark to the end) and is left
out of both. A pass by count is no proof of the stage-by-stage narration of `docs/project/depth.md`, which the build
sprints judge as they rewrite. The stages named are the moments the preset's own watches fix. The builder adds, for
each, what to look at and one "try" (depth.md, "An explainer"), with the numbers read from the run.

- `CRUISING` (2 moments now): t = 0 (every body's place and velocity); the moment of: Bike.x reaches 100.0 m; the end of the run.
- `CHASE` (2 moments now): t = 0 (every body's place and velocity); the moment of: "Police car" meets Speeder; the end of the run.
- `HEAD_ON` (2 moments now): t = 0 (every body's place and velocity); the moment of: "Eastbound train" meets "Westbound train"; the end of the run.
- `DROPPED_AND_THROWN` (2 moments now): t = 0 (every body's place and velocity); the moment of: "Dropped ball" meets "Thrown ball"; the end of the run.
- `ONE_MEETING_ON_THREE_WORLDS` (2 moments now): t = 0 (every body's place and velocity). The moment of: "Dropped on
  Earth" meets "Thrown on Earth". The moment of: "Dropped on Moon" meets "Thrown on Moon". The moment of: "Dropped on
  Jupiter" meets "Thrown on Jupiter". The end of the run.
- `SAME_UPWARD_SPEED` (2 moments now): t = 0 (every body's place and velocity). The moment of: "Slow ball".y reaches 0.0
  m. The moment of: "Fast ball".y reaches 0.0 m. The end of the run.
- `ROLLED_OFF_A_TABLE` (2 moments now): t = 0 (every body's place and velocity). The moment of: "Rolled ball".y reaches
  0.0 m. The moment of: "Dropped ball".y reaches 0.0 m. The end of the run.
- `MONKEY_AND_HUNTER` (2 moments now): t = 0 (every body's place and velocity); the moment of: Dart meets Monkey on x; the end of the run.
- `KICK_TO_THE_SIDE` (2 moments now): t = 0 (every body's place and velocity). The moment of: "Straight kick".y reaches
  0.0 m. The moment of: "Kick turned 30 degrees".y reaches 0.0 m. The end of the run.
- `RIVER_CROSSING` (2 moments now): t = 0 (every body's place and velocity); the moment of: Boat.y reaches 100.0 m; the end of the run.
- `GALILEOS_CHORDS` (2 moments now): t = 0 (every body's place and velocity). The moment of: "Down the diameter".y
  reaches 0.0 m. The moment of: "Chord 30 degrees from the vertical".y reaches 4.9 m. The moment of: "Chord 60 degrees
  from the vertical".y reaches 14.7 m. The end of the run.
- `THROWN_AT_A_WALL` (2 moments now): t = 0 (every body's place and velocity). The moment of: Ball.v.y reaches 0.0 m/s.
  The moment of: Ball.x reaches 10.0 m. The end of the run.
- `CROSSING_STRAIGHT_OVER` (2 moments now): t = 0 (every body's place and velocity); the moment of: Boat.y reaches 100.0 m; the end of the run.
- `BALL_FROM_A_MOVING_CART` (2 moments now): t = 0 (every body's place and velocity). The moment of: Ball.v.y reaches
  0.0 m/s. The moment of: Ball.y reaches 0.0 m. The end of the run.
- `CLIMB_IN_A_CROSSWIND` (2 moments now): t = 0 (every body's place and velocity). The moment of: Plane.z reaches 2000.0
  m. The moment of: Plane.y reaches 300.0 m. The end of the run.
- `CATCH_ON_A_TRAIN` (2 moments now): t = 0 (every body's place and velocity). The moment of: "Ball on the platform"
  meets "Catcher on the platform" on x. The moment of: "Ball on the train" meets "Catcher on the train" on x. The end of
  the run.
- `FIRED_BACKWARDS_FROM_A_TRAIN` (2 moments now): t = 0 (every body's place and velocity). The moment of: "Ball fired
  backwards".y reaches 0.0 m. The moment of: "Ball fired forwards".y reaches 0.0 m. The end of the run.
- `ONE_BALL_TWO_TRAINS` (2 moments now): t = 0 (every body's place and velocity); the moment of: Ball.y reaches 0.0 m; the end of the run.
- `PROJECTILE_DECOMPOSED` (2 moments now): t = 0 (the velocity split into its two parts). The top (the vertical part
  zero, the tangent along x). The end at 2.886 s (the normal part v^2 / rho against g cos(theta)).
- `MOON_CENTRIPETAL_AS_NEWTON` (2 moments now): t = 0; a quarter of the orbit. The end at 2 361 600 s (27.33 days), each
  with the Moon's fall toward the centre read from the run.
- `NEWTONS_POLYGON` (1 moment now): t = 0; each kick of the polygon; the end at 2 360 594.88 s, with the polygon's departure from the circle read from the run.
- `STONE_FROM_THE_MAST` (2 moments now): t = 0 (every body's place and velocity); the moment of: "Stone from the masthead".y reaches 0.0 m; the end of the run.
- `GALILEOS_FOLIO_116V_FLIGHTS` (1 moment now): one moment for each of the five heights, in the order of the landings (the slides, then the rolls), each with the distance in punti beside the folio's and Galileo's own rule (section 1.1).
- `RIGHT_HAND_WHEEL` (2 moments now): t = 0 (the valve at its start); a quarter turn (omega x r on the arrow); the end at 3 s (1.5 turns at 2 rad/s).
- `MIRROR_HELIX` (1 moment now): t = 0; the first turn (the helix's sense against its mirror image); the end at 3 s.
- `LEFT_HANDED_WORLD` (1 moment now): t = 0; a quarter turn (the cross product's sign turned by A1.27); the end at 3 s.
- `FLAT_CROSS_PRODUCT` (1 moment now): t = 0 (every body's place and velocity); the moment of: Ball.y reaches 0.0 m; the end of the run.

Two further defects the worklist (`docs/project/stops/stop01.md`, section 3) lists: a literal 9.8 in `LEDGE_THROW` and in `BALL_FROM_A_MOVING_CART`, to be replaced by the planet's pull.

## 8. The tally

- Cells that read "missing" in the family table before this sprint: 35 of 84 (49 filled).
- Specs: 31 in all, 13 for Tier 1 (T1-01 to T1-13) and 18 for Tier 0 (T0-01 to T0-14 and T0-16 to T0-19; T0-15 is the cell with no spec, section 5), with the three retrofits of section 4.
- Cells covered by a spec: 30 (T1-09 covers three cells, T0-03 two, T1-07 two, and T0-10 with T0-11 one). One more, the
  relative-motion alternate universe, is filled by the existing `SPEEDS_THAT_DO_NOT_ADD` (Tier 1; its ships move along
  x).
- Cells with no spec: constant speed, historical apparatus (a reading). Handedness, historical apparatus (a reading).
  Curvature, coupled effect (Tier 2). The arithmetic of ranges, alternate universe (section 5, an owner decision).
- Later-tier members named in the table: Galileo's pendulums and Huygens's seconds pendulum (Tier 9), Newton's drops (Tier 2), Kater's pendulum (Tier 6).


