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
- "bend to register": the program uses a `bend` whose assumption no code registers yet; the spec names the check that registers it, and the program compiles after the build.

A range is written as the run prints it. Where a run's range is wider than the hand's, the run's is quoted and the hand's is shown for the check that it holds the hand's.

The formulations (field 8). `docs/project/depth.md` at this head has no section "A topic's perspectives", so the formulations are those the tiers have: the closed form (the calculator) beside the stepped run; the x-t graph (a body's place against time) and the phase portrait (place against velocity); in Tier 1 the vector form beside the components; and, where the tier has the law, the other statement of it (the polygon of kicks for the circle, Huygens's fall for v^2/r). A Lagrangian or Hamiltonian statement needs a mass (Tier 2) and the action (Tier 5), so Tiers 0 and 1 show none; each spec names the one clause that holds this.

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

The measured distances are not among the text blocks read (the drawing blocks D01 to D03 answered 404); they stay Drake's readings. What the blocks add: Galileo's own prediction beside the record, which the explainer GALILEOS_FOLIO_116V_FLIGHTS does not carry, and his arithmetic's habit of cutting a root to whole punti (spec T0-13).

### 1.2 Galileo, folio 107v: the signs beside the table

The same edition (`F107_V/C01.HTM`) prints the table of the dataset: squares 1, 4, 9, 16, 25, 36, 49, 64; the numbers 1 to 8; the distances 32, 130, 298, 526, 824, 1192, 1620, 2104. It also prints a sign beside four of them: a minus beside 130, a plus beside 298, a plus beside 526, a minus beside 1192, and none beside the rest. The edition's text gives no meaning for them. Successive differences of the distances are 32, 98, 168, 228, 298, 368, 428, 484; the odd-number rule (32 times 1, 3, 5, ... 15) gives 32, 96, 160, 224, 288, 352, 416, 480 `[code]`. The signs do not follow the sign of the departure from k n^2 with k = 33 (130 is below 132 and carries a minus; 526 is below 528 and carries a plus), so the project states them and attaches no meaning: an open item for the owner's list.

### 1.3 Galileo, the *Dialogo* (1632), Second Day: the ship, the stone and the tower

Route: the first edition, Florence 1632, scan at `https://archive.org/details/bub_gb_IikMx4fMvi4C` (file `bub_gb_IikMx4fMvi4C_djvu.txt`, OCR of the Italian, read 2026-11-30; the OCR reads the long s as f and drops some letters). Page numbers are the running heads the OCR gives; each is to be checked on the page image. Wikisource has the Salusbury translation's index only; the Drake translation is a lending copy and was not read. The Edizione Nazionale's pages were not read.

- The cabin. Speaker: Salviati. Pages 180 (foot) to 182 (the page heads read "Del Galileo. 181" and "182 Dialogo secondo"). He says to shut oneself with a friend in the largest room under the deck of a large ship ("inferratevi con qualche amico nella maggiore stanza che sia sotto coverta di alcun gran navilio"), with flies ("mosche"), butterflies ("farfalle"), a large vessel of water with small fish, a bucket hung above dripping into a narrow-mouthed vessel below; the animals fly equally to every side, the fish swim equally to every side, the drops fall into the vessel below, a throw to the friend needs no more strength fore than aft at equal distances, and a jump with the feet together covers equal spaces each way. Then: let the ship move "con quanta si voglia velocità: che (pur che il moto sia uniforme e non fluttuante in qua e in là) voi non riconoscerete una minima mutazione in tutti li nominati effetti". The passage gives no speed, no size and no count. The reply on page 182 is Sagredo's, who remembers asking in his cabin more than once whether the ship moved.
- The stone from the mast. Speaker: Sagredo. Page 148 (head "148 Dialogo secondo"). The stone's fall from the masthead takes two beats of the pulse ("due battute di polso"); in that time the ship has gone twenty braccia ("venti braccia"); the stone's true path is a slanted line longer than the mast, and it still takes the two beats; for a faster ship the slant is longer and the time the same. He then puts a levelled gun ("colubrina livellata") on a tower, shots "di punto bianco" (parallel to the horizon) that fall 1000, 4000, 6000 and 10 000 braccia away ("mille braccia, quattro mila, sei mila, dieci mila"), all in times equal to each other and to the time of a stone dropped straight down from the muzzle.
- The braccio is the project's range, 0.5506 to 0.5836 m (`GALILEOS_INCLINED_PLANE`'s explainer), so 20 braccia are 11.0 to 11.7 m, and the four ranges are 550.6 to 583.6 m, 2202.4 to 2334.4 m, 3303.6 to 3501.6 m and 5506.0 to 5836.0 m `[code]`. The pulse's rate is not given; a labelled range of 60 to 120 beats a minute gives a ship at 20 braccia in two beats of 5.5 to 11.7 m/s `[label]`.

### 1.4 Huygens, the kinematic form of v^2/r

From the dossier `docs/lab/experiments/HUYGENS_HOROLOGIUM.md` (the Latin read as OCR, the statements without proof): Theorem I, equal bodies on unequal circles in equal times: the forces are as the circumferences; II, equal speeds on unequal circles: inversely as the diameters; III, equal circles, unequal speeds: in the duplicate ratio of the speeds; IV, equal forces on unequal circles: the times of a circuit as the square roots of the diameters; V, the speed gained in falling through a quarter of the diameter gives a force equal to the weight. Written for an acceleration (a body without a mass has no weight and no force in Tiers 0 and 1), they are: a = (2 pi / T)^2 r (I), a = v^2 / r (II and III together), T proportional to the square root of r at equal a (IV), and a body falling from rest with the acceleration a through the distance r / 2 gains v^2 = a r (V). The fall is v^2 = 2 a (r / 2), the closed form of Tier 0; the circle's a = v^2 / r is the closed form of Tier 1. The Latin proofs do not exist (Huygens says he put them off), and Part III of the book (evolutes) was not read in the dossier's passes.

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
3. `axes 1`; `step 0.01 s` `[label]`: the steps are small against the shortest time, 2.5 s. Five bodies named by their speed, each from x = 0 m at 2, 5, 10, 20 and 40 m/s, `a` = 0 m/s^2; speeds `[label]`: they step by a factor between 2 and 2.5, so the five points on the hyperbola t = L / v spread evenly in its logarithm; each has a control. One watch each: x reaches 100.0 m (`[label]`, a round length). `stop when` the slowest watch.
4. Windows `[run]`: 50 ± 0.011 s, 20 ± 0.011 s (the two slowest; the others are 10, 5 and 2.5 s `[hand]` with windows of the same width). End at t = 50.01 ± 1.5e-14 s: positions 100.02, 250.05, 500.1, 1000.2, 2000.4 m, calculators equal. The product v t at each event is 100 m `[hand]`.
5. At t = 2.5 s the 40 m/s cart passes 100 m: the other four are at 5, 12.5, 25 and 50 m; look at the order of the arrivals. At 5 s the 20 m/s cart passes; at 10 s the 10 m/s cart; at 20 s the 5 m/s cart; at 50 s the 2 m/s cart: each arrival comes at 100 / v, so doubling the speed halves the time (read the five times in a column and form the product). Try: a body at 0 m/s never arrives (a watch on it has no moment, A0.19).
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

8. The x-t graph (five straight lines through the origin, slopes 2 to 40) with the 100 m line crossing them; the phase portrait (five horizontal lines at the speeds). No Lagrangian: a body without a mass.

### T0-02 CRUISING_ON_A_LATTICE

1. Constant speed on a line; alternate universe.
2. A speed is a limit of place over time, and it takes every real value only because a place can be any real number; on a lattice of cells of one length with a tick of one length of time, a speed is a whole number of cells a tick.
3. Bend A0.2 (`bend A0.2 1 mm`: the cell, `[label]`: 1 mm, so that the cell is far below a body's size yet a thousand times above the float's resolution at 1 m). `axes 1`; `step 1 ms` (the tick, `[label]`). Bodies: "Fast" at x = 0 m, v = 10 m/s (10 cells a tick); "Slow" at 0 m, v = 1 m/s (1 cell a tick). Watches: each reaches 100.0 m. Our universe's fall, tried in this world, is refused (see 6). `stop when` the slow watch.
4. The fast body reaches 100 m at tick 10 000: t = 10.000 s with a window of one tick; the slow at 100.000 s `[hand]: 100 m / 1 mm = 100 000 cells`. Both exact (no range from the step: the lattice's cell is the range). A third body at 0.5 m/s (0.5 cell a tick) is refused at its line.
5. Moments: t = 10 s (the fast cart crosses; look at the readout: the place changes in jumps of one cell, the velocity is one of two values); t = 100 s (the slow one). What to look at: the place column in the sandbox moves only in multiples of 1 mm; the velocity is a whole number of cells a tick, so there is no 0.5 m/s. Try: set the cell to 1 um and the tick to 1 ms: the lowest nonzero speed falls to 1 mm/s; the lattice approaches the line, and the speeds with it (this is the limit that defines v = dx/dt).
6. A0.2, "Space and time are continuous", lists no enforcing check today (its entry in `physics/assumptions/tier0.py` names the step only). The check to add: on the line of the Euler step in `physics/kinematics/line_particle.py` (the step that holds A0.17's `enforce` at line 63), `enforce("A0.2", on_lattice(x) and on_lattice(v * dt), ...)` when the universe's cell is set. Register the bend in `simulation/universe.py` (`register_bend("A0.2", ...)`, allowed: "continuous" (ours) or a length surely above zero, before a run). In our universe: `bend A0.2 1 mm` is refused as an unregistered assumption today (A0.43) and, once registered, our value "continuous" admits any real place; a place or a velocity off the lattice in the bent universe is refused at the Scene call naming A0.2: "a velocity of 0.5 m/s is 0.5 cells a tick, and only whole cells a tick exist (A0.2 bent)".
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

8. Closed form against the stepped run on the lattice (the calculator's exact line against the staircase); the phase portrait shows two points, where the continuum shows a line. No Lagrangian statement.

### T0-03 TWO_CARS_THAT_MAY_HAVE_MET

1. Constant speed on a line, breakdown; also the arithmetic of ranges, breakdown.
2. Two bodies at equal nominal speeds whose speeds carry a range cannot be told apart from two that close: the relative velocity's range holds zero, and the calculator refuses to give a moment (A0.11, A0.19).
3. `axes 1`; `step 0.01 s`. "Car ahead" at x = 5.0 m, "Car behind" at 0.0 m, each at v = 3.0 m/s ± 0.05 m/s (the speedometer's half-unit, `[label]`), a = 0. Watch meet: "Car behind" meets "Car ahead" on x. `stop at 80 s`.
4. `[run]` (compiles): at 80 s the cars stand at 245 ± 4.1 m and 240 ± 4.1 m, v = 3 ± 0.051 m/s; the run prints a refusal: "the velocity Quantity(0.0, m/s, radius=0.10000000000000053) may be zero within its error range (A0.11): the ranges cannot decide whether it holds (A0.11)". By hand the gap is 5 ± 0.1 t m, so the ranges first overlap at t = 5 / 0.1 = 50 s `[hand]`. Quote the refusal's id and text as printed.
5. Moments: t = 0 (gap 5 m, ranges far apart); t = 25 s (gap 5 ± 2.5 m: the cars are surely apart); t = 50 s (the gap's range reaches zero: they may have met); t = 80 s (gap ± 8 m: the order of the two cars is undecided). What to look at: the position ranges of the two cars overlap from 50 s on; at the end the meeting watch has refused. Try: narrow the speeds' range to ± 0.01 m/s: the overlap comes at 250 s; widen the gap to 20 m: at 200 s.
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

8. The x-t graph with a band for each car (the bands widen linearly and cross at 50 s); the phase portrait (two boxes that overlap).

### T0-04 MEETING_OF_RANGES

1. The arithmetic of ranges in motion, coupled effect (a meeting of two bodies that both carry ranges).
2. The moment two bodies meet is a quotient of their inputs, and its range is the quotient's range.
3. `axes 1`; `step 0.001 s`. Achilles at 0 m, v = 10.0 m/s ± 0.1 m/s; Tortoise at 100.0 m ± 0.5 m, v = 1.0 m/s ± 0.05 m/s `[label]` (speedometer-sized least counts); a = 0. Watch meet. `stop when meet`.
4. `[run]` (compiles): the event window 11.115 ± 0.25 s, validated True; stops at 11.112 s with Achilles at 111.12 ± 1.2 m and Tortoise at 111.112 ± 1.1 m. By hand `[hand]`: the shortest time is 99.5 / (10.1 − 0.95) = 10.874 s, the longest 100.5 / (9.9 − 1.05) = 11.356 s, centre 11.115, radius 0.241 s, inside the run's 0.25.
5. Moments: t = 0 (the gap 100 ± 0.5 m); t = 10.874 s (the earliest the meeting can be); t = 11.115 s (the centre); t = 11.356 s (the latest). Look at the meeting window opening and closing on the x-t graph where the two bands cross; at the stop both ranges contain the same point. Try: halve each speed's range: the window's radius halves, to about 0.12 s.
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

8. The x-t graph with two bands and the window drawn where they overlap; the closed form of the interval, t = (x_T - x_A) / (v_A - v_T), evaluated at its corners.

### T0-05 ZENO_SPEED_RATIOS

1. The chase and Zeno; sweep (across the speed ratio r = v_tortoise / v_Achilles).
2. The stages of Zeno's race are a geometric series of ratio r, whose sum is the finite meeting time 100 / (v_A − v_T).
3. `axes 1`; `step 0.001 s`. Four races in four pairs, each Achilles at 0 m, 10 m/s, a tortoise 100 m ahead at v_T = 5, 2, 1, 0.1 m/s (r = 0.5, 0.2, 0.1, 0.01; `[label]`: the ratios span two decades). Four watches: Achilles meets Tortoise. Because one scene holds one watch per meeting, the preset holds four tortoises and one Achilles, with a watch for each pair. `stop at 21 s`.
4. Meeting times `[hand]`: 100 / (10 − v_T) = 20, 12.5, 11.111, 10.101 s. Number of Zeno's stages with a gap of at least 1 mm (a gap below a millimetre is under the least count of the scene's place, `[label]`) `[hand]`: 17, 8, 6 and 3 (stage k has the gap 100 r^k m, and stage k exists while that is at least 0.001 m). The run's event windows are quoted beside these times.
5. Moments: t = 10 s (every race finishes its first stage: Achilles at 100 m; the tortoises are at 105, 102, 101, 100.1 m); t = 10.101 s (the r = 0.01 race ends); t = 11.111 s; t = 12.5 s; t = 20 s. Look at how the meeting time falls as r falls toward 0 (it tends to 10 s, the first stage). Try: r = 1 (v_T = 10 m/s) is T0-07: no meeting.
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

### T0-06 TORTOISE_SPEEDS_UP

1. The chase and Zeno; coupled effect (an acceleration joins the constant speed).
2. When the pursued body speeds up, the gap's equation is a quadratic with two roots: the pursuer catches it, and the pursued catches the pursuer again.
3. `axes 1`; `step 0.001 s`. Achilles at 0 m, v = 10.0 m/s, a = 0; Tortoise at 100.0 m, v = 1.0 m/s, a = 0.1 m/s^2 (`[label]`: small enough that the first meeting stays near Zeno's 11 s). Watch first: Achilles meets Tortoise. `stop at 200 s` so that the second meeting is inside the run (the program stopped at 20 s is the compiled one).
4. `[run]` (compiles, stop at 20 s): the first meeting window 11.8975 ± 0.00051 s, validated True; Achilles at 200 m, Tortoise at 139.999 ± 0.0011 m and 3 m/s at 20 s. By hand `[hand]` from 0.05 t^2 − 9 t + 100 = 0: t = 11.8975 s and 168.1025 s. Whether the scene's meeting watch reports a second event is to be read from the first run at 200 s; if it does not, the second root is quoted from the calculator's roots (`line_closed_form._real_roots`).
5. Moments: t = 10 s (Achilles at the tortoise's start; the tortoise at 110.5 m); 11.8975 s (first meeting: the tortoise at 118.97 m moving at 2.19 m/s `[hand]`); t = 100 s (Achilles at 1000 m, the tortoise at 100 + 100 + 500 = 700 m `[hand]`: it has begun to gain); t = 168.10 s (second meeting: the tortoise at 17.81 m/s passes Achilles). Look at the gap's sign on the x-t graph: parabola above, line below. Try: set a = 0.2 m/s^2: the roots move to 12.98 s and 77.02 s `[hand]` (0.1 t^2 − 9 t + 100 = 0, t = (9 ∓ sqrt(41)) / 0.2); read both from the run.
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

8. The x-t graph (a line and a parabola, two crossings); the phase portrait (Achilles's point fixed in v, the tortoise's moving up).

### T0-07 CHASE_AT_EQUAL_SPEEDS

1. The chase and Zeno; breakdown.
2. A body in pursuit at the speed of its quarry never closes the gap; the meeting has no moment (A0.19), and Zeno's series has ratio 1 and diverges.
3. `axes 1`; `step 0.01 s`. Achilles at 0 m, 10.0 m/s; Tortoise at 100.0 m, 10.0 m/s. Watch meet: Achilles meets Tortoise on x. `stop at 30 s`.
4. `[run]` (compiles): no event; at 30 s Achilles 300 ± 4.6e-11 m, Tortoise 400 ± 8.2e-11 m, both 10 m/s: the gap is 100 m at every moment `[hand]`.
5. Moments: t = 0, 10 s, 30 s (the gap column reads 100 m each time); what to look at: the meeting watch stays pending; the Evidence panel shows no moment. Try: the tortoise at 9.99 m/s: the meeting at 100 / 0.01 = 10 000 s (beyond the stop); at 9 m/s: at 100 s.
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
3. Bend A0.2 as in T0-02 (cell 1 mm, tick 1 ms, `[label]`). Achilles at 0 m, v = 10 m/s (10 cells a tick); Tortoise at 100.0 m, v = 1 m/s (1 cell a tick); head start 100 m (the project's own CHASE-style numbers; the tortoise's stages `[hand]` as T0-05). Watch meet.
4. `[hand]`: the stage gaps are 100, 10, 1, 0.1, 0.01 and 0.001 m (stages 0 to 5); the stage times 10, 1, 0.1, 0.01, 0.001 and 0.0001 s sum to 11.1111 s; the next gap, 0.1 mm, is a tenth of a cell and has no lattice stage. In cells, Achilles gains nine a tick: after tick 11 111 the gap is 1 cell (100 000 − 99 999) and after tick 11 112 it is −8 cells: they never share a cell, and the meeting is bracketed in the tick (11.111 s, 11.112 s), which holds 100 / 9 = 11.1111 s `[hand, code]`.
5. Moments: t = 10 s (stage 0 ends; tortoise at 110 m); 11 s; 11.1 s; 11.11 s; 11.111 s (gap = one cell); 11.112 s (passed). Look at the gap column shrinking by 9 cells a tick and the last stage with no room. Try: halve the cell to 0.5 mm with the tick 0.5 ms: the same time to a tick of 0.5 ms; the continuum is the limit of the cell going to zero.
6. As T0-02: the check on the Euler step's line in `physics/kinematics/line_particle.py` and the bend registered in `simulation/universe.py`; the meeting watch's A0.21 bracket (`continuity brackets every event`) then returns the one-tick window. In our universe `bend A0.2 1 mm` is refused (A0.43, "only a registered assumption bends") and the infinite series is the explainer's calculator answer.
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
2. Two finishes 0.03 s apart are told apart only by a clock whose step is below about 0.009 s; the step is the least count.
3. `axes 1`; step is the sandbox control, run at 0.001 s, 0.01 s and 0.05 s. Two runners: A at 0 m, v = 10.00 m/s ± 0.005 m/s; B at 0 m, v = 10.03 m/s ± 0.005 m/s (`[label]`: the 0.03 s gap is a typical margin of a close race; the speeds' ranges are the half-unit of the last digit). Watches: each reaches 100.0 m. `stop when` A's watch.
4. By hand `[hand]`: A's time 9.995 to 10.005 s; B's 9.9651 to 9.9751 s; the separation of the ranges 0.020 s to 0.040 s. The windows of the run widen by 1.1 step on each side (as in the sweep of T0-01) `[run]`; the windows' overlap, hand estimate: 2.2 step + 0.01 s greater than 0.03 s for a step above 0.009 s. The verdict (agrees or disagrees, Evidence panel) is read at each of the three steps.
5. Moments: t = 9.97 s (B's window); 10.00 s (A's). At step 0.001 s the windows are apart: B won; at 0.01 s they touch: undecided; at 0.05 s they overlap: a tie by the project's rule (A0.9, agree when ranges overlap). Look at the windows drawn on the time axis.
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

### T0-10 CLOCK_THAT_ROUNDS

1. Measurement and its least count; alternate universe.
2. A register that rounds its tick to the nearest place drifts one fourth as far as one that cuts it, and in the other direction.
3. Bend A0.44 to "nearest" (values: "chop" (ours), "nearest", "exact"). The scene of `PATRIOT_CLOCK`: `clock register 0.1 s places 23`, the Scud at the dataset's speed (the value that gives 575.546 m for the lag 0.343323 s, 1676.4 m/s, read from `PATRIOT_CLOCK`'s explainer), `stop at 100 h`.
4. `[code]`: 0.1 s in 23 places is 838860.8 ticks: the chop keeps 838860 (error 9.5367e-08 s a tick, the clock behind); nearest keeps 838861 (error −2.3842e-08 s a tick, the clock ahead). Lags after 1, 8, 20, 48, 72 and 100 h: chop 0.00343323, 0.0274658, 0.0686646, 0.164795, 0.247192, 0.343323 s (these equal the GAO figures `PATRIOT_CLOCK` reads: 0.0034, 0.0275, 0.0687, 0.1648, 0.2472, 0.3433 s); nearest −0.000858307, −0.00686646, −0.0171661, −0.0411987, −0.0617981, −0.0858307 s (a quarter, ahead). The gate's error at 100 h: +575.546 m behind (chop) against −143.887 m ahead (nearest).
5. Moments: t = 1 h, 20 h and 100 h. Look at the sign of the lag and the ratio 4.000 between the two columns.
6. Assumption A0.44 ("A register keeps a set count of binary places"); the check on its line is `mathematics/register.py`, `chopped` (the `if low != high` branch at line 29 refuses a range that spans a tick); add `rounded_to_nearest` beside it and let the Scene's bent value choose; a range that spans the half-tick refuses the same way. Our universe's refusal: `bend A0.44 nearest` is refused today (A0.43), and once registered, a register that rounds is refused in our universe by A0.44's own text ("cut after its binary places toward zero").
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
2. A clock with unbounded places has no lag, and so the Patriot's gate holds for ever; only a register of a set count of places gives a lag.
3. Bend A0.44 to "exact": the register keeps a tenth of a second as the real number it is. Same scene as T0-10.
4. Lag at every hour: 0 s with the range of the exact tick (no cut), so the gate error is 0 ± the float's rounding; at 100 h, the chop's 575.546 m is the loss in our universe `[code]`.
5. Moments: 1, 20, 100 h; look at the lag column reading 0 beside PATRIOT_CLOCK's. Try: set the places to 24 in our universe: the lag changes by the run's figure (the cut is the fractional part of 0.1 x 2^places, 0.6 of a tick at 24 places against 0.8 at 23, so the lag does not halve exactly `[hand]`: 0.6 x 2^-24 s a tick against 0.8 x 2^-23 s).
6. A0.44 as in T0-10; the check is the same line, which in this universe has no cut. Our universe's refusal: a register with no places count is refused by A0.44 (a register keeps a set count).
7. Program (bend to register): as T0-10 with `bend A0.44 exact` and no `clock register` line.
8. The same drift graph as T0-10 with a flat line.

### T0-12 RANGE_IN_MOTION

1. The arithmetic of ranges in motion; base case.
2. A body's place at a time is an interval whose ends are the place of the most and the least favourable inputs.
3. `axes 1`; `step 0.001 s`. "Cart" at x = 0.0 m ± 0.01 m, v = 3.0 m/s ± 0.05 m/s, a = 2.0 m/s^2 ± 0.1 m/s^2 (`[label]`: the half-units of the last digit, so that each input has the range a plain reading has). `stop at 5.0 s`.
4. `[run]` (compiles): at 5 s, x = 39.995 ± 1.6 m, v = 13 ± 0.56 m/s, calculator x = 40 ± 1.6 m. By hand `[hand]`: x is monotone in each input, so its range is exact: from 2.95 x 5 + 0.5 x 1.9 x 25 − 0.01 = 38.49 to 3.05 x 5 + 0.5 x 2.1 x 25 + 0.01 = 41.51 m (radius 1.51, the run's 1.6 holds it); v from 12.45 to 13.55 m/s (radius 0.55; the run's 0.56 holds it).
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
2. A number Galileo wrote after cutting a root to whole punti is the range of every value that cuts to it, [n, n + 1); the cut is the register's chop of A0.44.
3. Datasets: add to `simulation/datasets/galileo.py` a record `CALCULATIONS_116V` with keys and locators: each `stated` value with its source (the electronic edition's block, section 1.1): block C06 1306 (height 800), C07 1329 (828), C08 1460 (from 2667 x 800), C01 1131 (height 600), C10 115[9] (the edition's brackets kept), each with the least count one punto, read as the range [n, n + 1) (radius 0.5 punto about n + 0.5). Scene: five bodies at rest, each at x = (n + 0.5) punti ± 0.5 punti, the punto 0.94 mm to 0.9667 mm as in `GALILEOS_INCLINED_PLANE`; `stop at 0.001 s`. Evidence rows: each written root against the exact root of the folio's own inputs.
4. Exact roots `[code]`: 1306.39, 1329.06, 1460.68, 1131.37, 1159.66, each inside its written range [n, n + 1); a rounding would write 1306, 1329, 1461, 1131 and 1160, so two of the five (1460 and 1159 [bracketed in the edition]) show a cut. The quotient of block C09, 800000 / 300, is written 2666 (a cut of 2666.67), and block C08 uses 2667 for the same quotient (a rounding).
5. Moments: the start only (a record); four stages as Evidence rows: the rule (square of the distance as the height), the five roots, the cut against the round, the observed distances beside the rule (section 1.1's table: the ratios 1.027, 1.008, 1.017, 1.036). What to look at: every observed distance is above the rule's, by 0.8 % to 3.6 %, and the rule's own cut is at most 1 punto, 0.1 % of 1000.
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
4. `[run]` (compiles as `logs/p/SHIP_CABIN.scene`): at 0.8 s the forward jumper at 5.6 m, the aft at 2.4 m, the mark at 4.0 m; against the deck the jumps are +1.6 m and −1.6 m `[hand]` from the run's places; on the shore frame they are 5.6 m and 2.4 m.
5. Moments: t = 0 (all three at one place); t = 0.4 s (forward 2.8, aft 1.2, mark 2.0: relative ±0.8 m); t = 0.8 s (landing: ±1.6 m on the deck against 5.6 and 2.4 m on the shore). What to look at: the sandbox's frame control: in the deck frame the two jumps are mirror images; in the shore frame they differ by a factor 2.33. The text's list (flies, fish, drops, a throw to a friend) is quoted with its page and the speaker, and the explainer says that the passage prints no figure.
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

8. Two x-t graphs, shore and deck frames side by side; the Galilean transformation x' = x − u t as a shear of the phase portrait.

### T0-17 DECK_SPEED_SWEEP

1. Relative motion on a line; sweep (across the ship's speed u).
2. The deck jump is 1.6 m for every u; the shore jump is (u ± 2 m/s) x 0.8 s.
3. As T0-16, five scenes (or five ships in one scene) with u = 0, 2, 5, 10, 20 m/s (`[label]`, spanning a ship at rest to a fast ferry); jumpers at u ± 2 m/s.
4. `[hand]`: deck jumps ±1.6 m; shore forward 1.6, 3.2, 5.6, 9.6, 17.6 m; shore aft −1.6, 0.0, 2.4, 6.4, 14.4 m.
5. Moments: t = 0.8 s for each u. Look at the aft jump on the shore reaching zero at u = 2 m/s (the jumper stands still against the shore) and turning forward above it.
6. Not an alternate universe.
7. Program: T0-16 five times with the speeds changed (the first body's names carry u).
8. The shore jump against u as two straight lines of slope 0.8 s; the deck jump as a flat line at ±1.6 m.

### T0-18 SHIP_THAT_FLUTTERS

1. Relative motion on a line; breakdown.
2. The cabin shows nothing only while the ship's motion is uniform; an acceleration of the ship makes the two jumps unequal by a t^2, which a jumper reads (Galileo's "pur che il moto sia uniforme e non fluttuante in qua e in là").
3. T0-16 with the mark on the deck at a = 0.5 m/s^2 (`[label]`: a ship pitching in a swell; sets the asymmetry to 0.32 m).
4. `[run]` (compiles as the flutter of this sprint): at 0.8 s the jumpers at 5.6 m and 2.4 m, the mark at 4.1598 ± 0.00021 m, v = 5.4 m/s; against the deck the jumps are +1.44 m and −1.76 m `[hand]`: 2 t − a t^2 / 2 and −2 t − a t^2 / 2; their sum is −a t^2 = −0.32 m.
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

8. Deck-frame x-t graph with the parabola of the accelerating frame; no Lagrangian statement (the fictitious force of an accelerating frame is Tier 3's).

### T0-19 TIME_RUN_BACKWARDS

1. Constant acceleration (a throw and its return), second member of the alternate-universe cell; also the second statement of what "time" is in Tier 0.
2. The equations of kinematics are the same for a negative step, so nothing in them points the arrow of time; and the Euler step that runs forward does not run back to where it began.
3. Bend A0.17 to "backward" (values: "forward" (ours), "backward"). Two programs. Forward: "Ball" at x = 0 m, v = 20 m/s, a = −surface_pull(earth), step 0.001 s, stop at 2 s. Backward: "Ball" at x = 20.36938 m, v = 0.35956 m/s (the forward run's end `[code]`), same a, step −0.001 s, stop at −2 s.
4. `[code]` (the Euler recurrence in the standard library, h = 0.001 s, 2000 steps each way): forward end x = 20.369380, v = 0.359560 m/s (the calculator, 20.35956 m, differs by half a g h T, 0.00982 m); back x = 0.019640 m, v = 20.0 exactly; the predicted error a T h = 0.019640 m (the derivation: x_back − x_0 = −a n h^2). So the round trip misses by twice the forward truncation.
5. Moments: t = 0 (the throw, 20 m/s); t = 1 s (x = 15.09 m, v = 10.18 m/s `[hand]`, the exact motion); t = 2 s (the forward run ends, 0.36 m/s short of the apex, which falls at 2.0366 s `[hand]`); then the backward run's t = −1 s and t = −2 s (back at 0.0196 m). Look at the closure gap in the phase portrait (the return path ends 0.0196 m above the origin). Try: halve the step: the gap halves.
6. The check on its line: `Particle1D.step` in `physics/kinematics/line_particle.py`, `enforce("A0.17", decide(dt, ">", Quantity(0.0, SECOND)), ...)` at line 63, and the Scene's `_checked_step_size` in `simulation/scene.py` line 809 (`if dt.lower <= 0.0`, A0.35). The bend changes both to "dt is surely of the universe's sign"; the creative-mode lift already runs the particle's step backward (`tests/test_tier0_enforcement.py::test_a_lifted_a0_17_runs_both_steps_backward_with_the_bound_holding`), so the sprint adds the scene's windows, the watches' bracket order and the clock to it. Refusal in our universe, today: "a step size must be a surely positive time" (A0.35), naming A0.17.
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

8. The phase portrait of the two runs (a loop that fails to close by 0.0196 m); the x-t graph of both. The reversible statement is the Hamiltonian one of Tier 5 (velocity Verlet, which is its own time reverse); Tiers 0 and 1 show the Euler step's failure of it.

<!-- next part -->
