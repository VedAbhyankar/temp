# Milestone review: the book's front matter, Chapter 3 and Interlude A

Slice `book_ch3_interA_front` of the review of owner note 169. Every number below was recomputed in Python;
every figure was rendered on its own page (Chrome, the book's CSS) and looked at.

## Front matter (docs/book/index.html, from docs/book/src/book.md)

| ITEM | what I opened and saw | verdict | the defect and the fix |
|---|---|---|---|
| Title and subtitle | "Motion, Measured", "From a stone let fall to the quanta, every number with its range." | good | |
| Preface, para. 1 (St Paul's, June 1710) | Newton's trial of two globes, 220 ft, 4 s, a seconds pendulum; 220 ft = 67.06 m, free fall 3.70 s, a reading of 4 s is consistent | good | |
| Preface, para. 2 (folio 107v in punti, English feet) | the claims match Chapters 1 and 2 | good | |
| Preface, para. 3 (ranges, 3σ/5σ) | matches docs/guides/data.md | good | |
| Preface, para. 4 (mathematics built where needed; problems ★ to ★★★) | derivative and integral in Ch. 2, vectors in Ch. 3; Chapter 3's problems are graded ★ to ★★★ | good | |
| Preface, para. 5 (how to open a preset) | `python tools/world.py open worlds/tier0/BALL_DROP.scene`; `--run`, `--screenshot` | defect fixed | in the page, `hyphens: auto` on paragraphs broke code: `--screen-shot` printed with a hyphen inside the flag. book.css: `code, kbd, samp { hyphens: manual }` |
| Preface, para. 6 ("In the simulation" blocks) | | good | |
| Contents, Part I | Chapters 1 to 3 and Interlude A, every section listed in two columns | good | |

## Chapter 3, Space (docs/book/src/03-space.md, tools/book_figures/ch03.py)

| ITEM | what I opened and saw | verdict | the defect and the fix |
|---|---|---|---|
| Opening | the order (logical, history inside) stated | good | |
| 3.1 Two motions at once | Dialogue quotes (Drake pp. 167-169, 1632 p. 148, as the dossier records); braccio 0.5506-0.5836 m; table: beats 1-2 s, 11.012-11.672 m, 5.506-11.672 m/s, 4.9-19.6 m; fall from 50 m 3.19109 s under g_R = 9.820223 | good | |
| Fig. 3.1 sagredo-gun | five paths, dots at 1, 2, 3 s, heights ×41 | fixed | the "let fall" label sat across the stone's red path and the y axis; moved left of the tower |
| Sim block 3.1 | landings 567.1, 2268.4, 3402.6, 5671.0 m; ±2.9 %; model errors 1.5e-4 and 9.0e-3 m/s²; mast 2.01822 s | good | |
| 3.2 Displacement, Example walk-orders, Fig. walk | 3-4-5, Euclid I.33 parallelogram argument | good | |
| 3.2 scaled velocity box | 4.5425 to 5.0625 m, 1.7775 to 2.2275 m, 0.52 m = 0.40 + 0.12 | fixed | "its own range, The east side": comma for a full stop |
| Example origins, Fig. origin | A (−5, 2.5), B (−2, 3.5) from O′; B − A = (3, 1) | good | |
| Galileo Fig. 114 and the table | Crew and de Salvio pp. 244, 257, 266-267 per dossier | good | |
| 3.3 Pythagoras, Figs. pythagoras and box | the rearrangement proof complete; 3-4-12-13 | good | the box's "5 m" was struck through by a dashed edge: fixed by the halo below |
| Example walk-length, Fig. length-range | 4.9930001 to 5.0070001 m; first order 7 mm | fixed | "enlarged at right" ran into the right panel's tick "4.005"; moved left of the box |
| Chalk marks | upper end 0.00707107 m | good | |
| Example galileo-rule-angles, Fig. galileo-rule | √37 = 6.083 | good | |
| Triangle inequality | proof by Lagrange's identity, equality condition, reverse inequality | good | |
| 3.4 path and clock, Fig. path-clock | Fig. 108 quote; dots labelled by time | fixed | time labels (0.48 s ... 2.41 s) were crossed by the path: halo below |
| Velocity as a limit, component bounds | proof complete | good | |
| Example chord-quotients, Fig. chords | −3.92 ... −0.049 m/s; v = (14.142, 9.242) | fixed | "v: 9.242" printed over "8.262"; "h = 0.2 s" crossed the y axis. Both labels moved |
| Example four-states, Fig. states | top at 1.443 s, v_y 9.242 to −0.558 | good | |
| LAUNCH_45 block | (7.07107, 5.84599 ± 0.0025) m = exact 5.84354 + Euler lag ½ g t dt; v_y 9.23202 | good | |
| 3.5 independence, Example rolled-twin, Fig. rolled | 0.49948 s, 1.49845 m | good | |
| 14.7 m/s pair | 2.99382 s, 14.969 and 74.846 m | good | |
| ROLLED_OFF_A_TABLE, SAME_UPWARD_SPEED block | 0.918241 ± 0.00013 holds 0.918118; 11.0096 ± 0.0074 holds 11.00225 | good | |
| Three objections; turning of the pull, Example turning-miles | φ = 1e-3 rad, miss 9.8202226e-3 vs bound 9.820223e-3, difference 4e-10; mile 1592.75 m; R/10 = 637.1 km | good | |
| Fig. turning | | fixed | caption called the radii "green"; they are drawn red, as the key says. Caption now "(red)" |
| The air, Fig. air-tests | 110.12-116.72 m, 1.10-1.17 m, 4.736-4.876 s, 46.51-47.88 m/s; period ratios 1.13749, 1.07318, 1.00030; 0.07 a swing above 60° | good | |
| AIR_PREVIEW, LONG_SHOT block | 14.2711, 45.129, 142.71 s; turning 0.00154, 0.0154, 0.154 m/s² | good | |
| Axes talk, eq. axes-talk, Fig. axes-talk | 40.732, 38.777, 36.822 m; loss per unit k = g T³/12 = 19.5529 m | fixed | text and caption said 19.555 m; now 19.553 m |
| A_WORLD_WHERE_THE_AXES_TALK block | 39.0365 ± 0.031 holds the cubic's 39.0572 m | good | |
| 3.6 semi-parabola, eqs. parabola, range, range-double | sin 2θ by areas; H, T, R | good | |
| Example forty-five, Fig. angles | 1.4430751 s, 20.408, 10.204 m, 2.8861501 s, 40.816 m; 15°/75° 20.408 m; 30°/60° 35.348 m | fixed | range labels were crossed by the curves: halo below |
| Gunners' rule, sublimity, Example galileo-fifty, Fig. sublimity | 11917.536, 5958.768, 4195.498, 10154.266, 9848.078; diffs +0.46, +0.23, −0.50, −0.27, −0.08; 5000²/5959 = 4195.33 | good | |
| 3.7 table of ranges, Taylor proof, Example table-rows | 8660.25 (−1.25), 6946.58 (−2.58), 348.99, 301.54, 1654.35 (+30.65), 4825.50 (+1.50), 9698.46; ½ tan 88° = 14.32; 46° 9993.91 | good | |
| Fig. range-table | | good | |
| Folio 116v, Fig. folio116 | √(1600×800) = 1131; excesses 41, 22, 11, 40 (0.8 % to 3.6 %); k = 46.994, scatter 1.41 %; fitted curve 13.96 punti above the first throw | fixed | the excess labels "+22" and "+11" printed on top of each other; 828's moved above its dot |
| 3.8 Galileo's ship, Fig. cabin | 0.55271 s, 1.6581 m | good | |
| Example mast-two-frames, Fig. mast | 2.01822 s, 10.0911 m | good | |
| Example lob-two-frames, Fig. frames | T 0.999977 s; 3.99991 m; 34 m; x′ (2.4, 1.178) m at 0.6 s | fixed | the "x = (20.4, 1.178) m" label crossed the y axis; moved below its arrow |
| Sim block 3.8 (STONE_FROM_THE_MAST, CATCH_ON_A_TRAIN, GALILEOS_SHIP_CABIN, ...) | opened STONE_FROM_THE_MAST and ran it: it stops on the landing at 2.019 s, stone and foot at x = 10.095 m; 1.22995 = 1.2275 + Euler lag at dt 1 ms | fixed | the block said the run stops at 2.5 s with the stone at 12.5 m; the program stops on the landing (`stop when w1`). Now "the run stops on that landing, at 2.019 s, with the stone and the mast's foot both at x = 10.095 m" |
| Fig. 3.25 mast-applet (run in Chrome with its scripts) | readouts work; the fall lasted 2.01825 s | fixed | the applet used a round 9.82 m/s², the chapter g_R = 9.820223 (2.01822 s in Fig. 3.23 and the text); docs/book/applets/tier1.js now uses g_R, and the caption names the 20 m mast and g_R |
| Fig. 3.19 projectile-applet (run in Chrome) | sliders, both panels, the readout's windows and verdicts (T 2.88615 s, R 40.8163 m under 9.8) | good | |
| Where the sum of velocities fails | uv/c² 1.3352e-15; 4.54e-14 m/s; ulp(34) = 2⁻⁴⁷ = 7.1e-15 | good | |
| SPEEDS_THAT_DO_NOT_ADD | 88.2353 and 11.9570 m/s | good | |
| 3.9 accelerating frame (Lizza Fusina barge) | | fixed | "{{ref:part:III}} takes up the tides" was false: Part III treats no tides (Ch. 7 has only the Sun's tidal term on the Moon). The forward reference removed |
| Braking drop, eq. braking-drop, Fig. braking | b h/g_R = 0.0763730 m | fixed | the figure and caption wrote the braking as A, the text as b; now b throughout; the "vessel" label sat on the tick "0.0"; moved left |
| Example two-trains, Fig. trains | 10 T = 9.99977, 10.99973, −0.999955, +1.49993 m; tilt 11.5° | fixed | the footer ran past the drawing's right edge ("throwers ma" cut); split in two lines; the panel title now prints (−2, −g_R) |
| ONE_BALL_TWO_TRAINS block | 1.22995, 5.2495 vs 5.25 | good | |
| 3.10 YBC 7289, Example ybc-numbers, Fig. ybc | 30547/21600; square short by 791/466 560 000; 42;25,35 exactly; 0.448σ, 0.224σ; √2 = 1;24,51,10,7,46,6 | fixed | "could not have read it to one part in four hundred thousand; the six places": the last place of 1;24,51,10 is one part in 305 000 of the diagonal and there are three places after the units. Now "to its last place, one part in three hundred thousand of the diagonal; the places come from arithmetic" |
| Heron steps | 17/12, 577/408 = 1;24,51,10,35, 665857/470832 | good | |
| Norms, Example turned, Fig. metrics | 6.830, 4.330; 7.071, 3.536 | fixed | right panel's unit "m" printed into its title; frames lowered |
| Dot product, Fig. dot, parallelogram law | 7 m², 57.53°, 1.698 m; 41 + 13 = 54; 8 vs 4; 2 vs 4 | good | |
| Best throws by norm | 40.816, 20.408, 81.633 m | good | |
| 3.11 handedness, D, Fig. handed | rotation invariance proof complete | good | |
| Sine bounds, Fig. sine-bounds | squeeze proof; rates of sin and cos | good | |
| Example helix, Fig. mirror-helix | D = c R² ω⁵ = 4.8 m³/s⁶; MIRROR_HELIX (0.480085, −0.139708) m, ρ 0.68 m | fixed | the two panels' words ran together in one line under the drawing; each now in two lines under its own panel |
| 3.12 curve, Example stone, Fig. circle-velocity | 16.21, 17.54, ... → 18 m/s² | fixed | both panel titles printed over the axes' unit labels and the key over "x, m"; frames and key moved |
| Product rule, chain rule (Fig. product-rule) | proofs complete | good | |
| Intrinsic split, Example apex, Fig. tangent-normal | ρ 57.72 m at launch, 20.41 m at top; g_R 57.6041 | good | |
| Polar components, Fig. polar | | good | |
| Cusp, Fig. cusp | | fixed | the label under the cusp sat on the x tick labels 5, 6, 7, 8; moved into the plot beside the cusp |
| Sim block 3.12 | ACCELERATION_OFF_CENTRE a_r −18, a_θ 2, 6.3° | good | |
| 3.13 Huygens, recession eq., Fig. recession | 2d/t² 9.568 and 9.7945 vs 9.7969 | fixed | the left circle was drawn as an ellipse (unequal scales); the right panel's scale ended at 0.15, so two of the four dots fell outside and the dashed curve ran over the panel's title. One scale on the left; 0 to 0.5 radii on the right; the footer moved off the axis label |
| Theorems I-V, XIII, Fig. huygens-theorems, Example theorem-v, Fig. theorem-v | v = √g_R = 3.13372 m/s | fixed | the four panel titles printed over the axes' unit labels; moved up |
| Evolute, Example cycloid-evolute, Fig. evolute | ρ = 4R|sin(φ/2)|, c = R(φ + sin φ, cos φ − 1) checked by hand | fixed | the key printed over "x, m"; moved down |
| HUYGENS_* and CYCLOID_EVOLUTE block | 9, 4.5, 2.25; 0.5, 2, 4.5, 8; 1, 2, 4 m/s² | good | |
| 3.14 Moon's fall, the table, the replay | R 19 615 783 ft, θ 1.5970e-4, 15.009 ft; ×178 29/40 ÷ 177 29/40 = 15 ft 1 in 1.457 lines; ½π²L = 15 ft 1 in 1.778 lines; ⅓ line = 0.75 mm; (60.5/59)³ − 1 = 7.8 % | good | |
| Example moon, Fig. moon-fall | 0.0027233 m/s², bare 1.1 % low, n = 1.99723 | fixed | "along the tangent" ran into the right panel's tick "10⁻¹"; set in two short lines |
| Problems (22) | every answer recomputed (12.806, 335 m/s and 8.4 mm, 0.0648 of the last place, (Y−1)³ = 27X²/8, 0.0833 %) | fixed | p-altitudes said Galileo's altitudes are for "the semi-parabola of amplitude 10 000"; they are for one speed, sublimity plus altitude 10 000 (amplitude 10 000 is the table of Prop. XIV). Restated |
| Further reading | | good | |
| Every figure's words (shared fix in ch03.py and book.css) | 20 of 43 figures had a label crossed by a curve or grid line | fixed | ch03.py now lays every word after the lines, and book.css gives figure words a halo in the paper's colour (`paint-order: stroke`) |

## Interlude A, How a computer adds (docs/book/src/interlude-a-how-a-computer-adds.md, tools/book_figures/inta.py)

| ITEM | what I opened and saw | verdict | the defect and the fix |
|---|---|---|---|
| Opening, the crawling ball | 10⁵ steps of 10 μm from the corner end at 0.9999999999980838 m (1.9e-12 short); from 1 au nothing moves | good | |
| IA.1 A step that vanishes, Example lost-step, Fig. vanish | ulp(1 au) = 2⁻¹⁵ m = 30.52 μm, the step 0.328 of it, midpoint 15.26 μm; IAU 2012 B2 | fixed | "near the corner ... the same step is kept to sixteen figures": the rounding there is up to 1.1e-16 m on a step of 1e-5 m, one part in 10¹¹. The sentence now gives that error |
| IA.2 A number and its quantum, Figs. fields, spacing | 0x3FB999999999999A, exponent 1019, E = −4; 1 au 0x42416A5D2D360000, field 1060, 38 bits; hidden bit (Goldberg fn. 12, Rojas) per dossier | good | |
| IA.3 Addition, Examples toy-sum, tenths-sum, Figs. toy-add, b64-add | 3.9375 → 4, error 2⁻⁴; exact 0.1 + 0.2 = 0.3000000000000000166533453693773481063544750213623046875, rounded up by 2⁻⁵⁵ | good | |
| IA.4 Multiplication, Example toy-product, Fig. toy-mul | m = 7205759403792794, m² of 106 bits; 0.1 × 0.1 error 8.33e-19, 0.48 ulp | good | |
| IA.5 One rounding | δ = 9.25e-17; 6.7e-17 at 1 au; subnormal sums exact | good | |
| IA.6 Three lemmas, Example sterbenz-ruler, Fig. sterbenz | Sterbenz proof by quanta; sum-error and product-error lemmas, every inequality checked | good | |
| IA.7 Fast2Sum, Example fast-two-sum-worked, Fig. two-sum-bits | z = 0.10000000000000003 exact, e = −2⁻⁵⁵; 10¹⁶ + 1 ties to even (5e15 even); reversed order z = 10¹⁶ (tie), e = 0 | good | |
| IA.8 TwoSum, proof by cases, Example two-sum-order, Fig. two-sum-flow | every sub-case's inequality checked | good | |
| Fig. IA.10 two-sum applet (run in Chrome with its scripts) | 1e16 and 1: s, e = 1, exactly ✓, naive −1, product rows | good | |
| IA.9 TwoProduct, FMA bound 2⁻⁹⁶⁹, the split proof, Example split-tenth | a_hi 0.09999999962747097, a_lo 13421773 × 2⁻⁵⁵ (24 bits); partial sums −7.45e-11, −3.73e-11, −9.71e-19, −8.327e-19; 17 operations; 2⁹⁹⁶ | fixed | the sentence "He showed that the obvious constant 2^{t₁} fails ..." is in no source the dossier records, and its claim is doubtful (2²⁷ a − fl((2²⁷ − 1) a) does split some significands); removed |
| IA.10 Long sums, Example crawler-carried, Figs. crawler, summation | Kahan: 20 μm past the midpoint, c = 10.52 μm, then −0.52 μm; end exactly 1 au + 1 m; range [0, 3.052] m; 0.1 × 10⁵ drift 1.9e-8 | good | |
| IA.11 Dot product, Fig. turned, Example approach-sign, Fig. approach | 2⁻⁵⁰ = 8.9e-16; 10 of 91 angles off by one spacing; r · v exact 2⁻⁵³ − 2⁻¹⁰⁵; Dot2 bound | good | |
| IA.12 Intervals, Examples tenths-enclosed, chain-of-four, Figs. directed, chain | [1,1] + 2⁻⁶⁰; ulp(22) = 3.55e-15; (3 ± 0.4)(2 ± 0.3): 6 ± 1.82 vs [4.42, 7.82]; (1 − u)⁻⁷ = 1 + 7u + 28u²; 7 × 2⁻¹⁰⁷⁵ < 2⁻¹⁰⁷² | good | |
| Closing paragraph | ½ |a| dt² per Euler step; refs to Interlude B and Part II resolve | good | |
| Problems (13) | tie; k = 37 and 30.52 μm, 15.3 μm at 2³⁶; toy sum; Sterbenz failure; Fast2Sum both orders; dot-sign 2⁻¹⁰⁴; (1 − u)⁻⁸ fails; n ≈ 4 × 10⁵, 11.7 h | fixed | toy-sum-again said "the cut bits 011 lie past the place 2⁻³"; 1.10011₂ cut after 2⁻³ leaves 11 |
| Further reading | | good | |

## Decisions

- The book build cannot finish inside the brief's three minutes a call (Chapter 3 alone renders in 130 s, and a change to
  any source empties the cache), so it ran detached with a log, the one long run of this slice.
- Figure words: Chapter 3's drawings now lay their words last and book.css
  gives every figure word a halo; this changes no page's HTML outside Chapter 3.

## Seen in passing (other slices)

- GALILEOS_CANNON_ON_THE_TOWER at its stop: the ground label "ground, y = 0: nothing stops a body here" lies under the
  v_y readout of the 1000-braccia shot.
- BALL_DROP at its stop: the "weight" tag is crossed by its own arrow; the description says 19.8 m/s where the Guide says
  19.83 m/s.
