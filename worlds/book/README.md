# worlds/book

The worlds of the book's chapters, each written by its laws (`docs/project/GOAL.md`). A world starts from an
ephemeris (JPL Horizons, DE441; masses of Park et al. 2021) or from the proposition's own numbers, runs through the
general path, and prints the closed form or the historical figure as a check beside the run, with its source.

| World | Chapter | Check |
|---|---|---|
| `ARCHIMEDES_LEVER`, `ARCHIMEDES_LEVER_TIPPED` | Prologue 1 | the law of the lever; the tipped time against the uniform-pull closed form |
| `INCOMMENSURABLE_LEVER`, `INCOMMENSURABLE_LEVER_RATIONAL` | Prologue 1 | Prop. 7: sqrt(2) kg and 1 kg balance; 1.4142 kg tips at 22.6408 s against the small-angle 22.6428 s |
| `HALF_MOON` | Prologue 2 | the angle at the Earth at the quarter within 89.84 to 89.87 degrees; Aristarchus' 87 disagrees |
| `MARS_RETROGRADE_1580` | 3 | stations of 11 October and 24 December 1580, the arc of 17.4 degrees |
| `VENUS_PHASES_1610` | 4 | diameter 9.7 to 66.0 arcsec, elongation 45 to 47.8 degrees |
| `MERCURY_TRANSIT_1631` | 4 | the transit of 7 November 1631 |
| `HUYGENS_*`, `WALLIS_SOFT_BODIES`, `DESCARTES_RULES_BY_CONTACT` | 7 | the collision rules; see each program |
| `GALILEO_116V_RAMP`, `GALILEO_116V_FLIGHT` | 6 | the throw from 1000 punti as a chained run (rule 6.4.6): 3.6314 m/s at the edge against sqrt(10 g h/7); 1538.09 punti beside sqrt(20 hH/7) = 1538.06 and Galileo's 1500 |
| `CONICAL_PENDULUM` | 8 | Horologium Part V: three circles in a parabolic bowl in one period, 1.41776 s, against 2 pi sqrt(p/g) |
| `GALILEO_CHORDS_TWO_*`, `GALILEO_CHORDS_FOUR_*` | 11 | Third Day, Thm. XXII: two and four chords from 90 degrees, chained at their corners: 0.598380 s and 0.592785 s against one chord's 0.638218 s; written by `tools/book_figures/galileo_chords_worlds.py` |
| `JUPITER_MOONS_THIRD_LAW` | 10 | Book III, Phen. I: the four moons' periods from one inverse-square pull against Newton's table; the third law within the run |
| `NEWTON_OVERTAKING_RELEASE`, `NEWTON_OVERTAKING` | 9 | the Scholium's third case as a chained run: 14 parts overtake 5; the chords after the blow 5.0008 and 13.9997 feet against Newton's 5 and 14 |
| `STEPPED_FALL` | Interlude A | the quotients of the distances in seconds 2, 3, 4 by the first: 3.000003083, 5.000015413, 7.000043157, Galileo's 3, 5, 7 plus the first-order excess of a pull that grows with descent |
| `MOON_TEST`, `MOON_MONTH` | 10 | the Moon's fall in a minute against an apple's in a second; Newton's 15 1/12 Paris feet and Huygens's 15.096 |
| `CENTRAL_FORCES` | 10 | Book I, Props. 1, 10, 11 and 45: equal areas for four laws; the apsides of the power 2 4/243 |
| `SHELL_ATTRACTS_AS_POINT_42`, `_162` | 10 | Props. 70 and 71 on a shell of points; written by `tools/book_figures/part1_gravity_shell.py` |

Run one with `python tools/world.py run FILE`; open it in the sandbox with `python tools/world.py open FILE`. The
answers read `(EXPR) max`, `(EXPR).time min` and `value_at_max(KEY, EXPR)` are the scan of
`docs/language/specification.md`, rule 6.6.6.
