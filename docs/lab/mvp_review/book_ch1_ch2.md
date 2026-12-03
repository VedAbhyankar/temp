# Milestone review: the book, Chapters 1 and 2

Slice `book_ch1_ch2` of the milestone review (owner note 169). Sources read in full: `docs/book/src/01-numbers.md` and
`docs/book/src/02-falling.md`; pages looked at in screenshots of the built `docs/book/01-numbers.html` and
`02-falling.html` (headless Chrome, 1300 px wide, every piece read); every static number recomputed in Python; the
computed ones read from `tools/book_figures/ch01.py` and `ch02.py` and checked against the claim the prose makes of them;
historical claims checked against the chapter dossiers (`docs/book/dossiers/01.md`, `02.md`) and the sources they record.
Reviewed 2026-12-03.

## Chapter 1, Numbers that know their own error

| Item | What I opened and saw | Verdict | The defect and the fix |
|---|---|---|---|
| Opening (St Paul's, 1710) | Newton's record, Book II Prop. 40 Exper. 13; the four questions; the "In the simulation" session | good | Quotes and the 3″ 42‴ match the Motte–Chittenden text the dossier records |
| §1.1 Two hundred and twenty feet | Apparatus, the six globes' table (908…784 grains, 0.8/0.75 in, 4/4−/4+), air globes 483–642 grains | fixed | "The globes of air, of about the same weight as those of quicksilver" was wrong: 483–642 against 747–983 grains. Now "a little lighter … (483 to 642 grains against 747 to 983)" |
| Figure 1.1 apparatus | Table, hinges, pin, wire, pendulum, 220 ft = 67.056 m bar | good | Labels clear, no overlap |
| §1.2 A number and a unit | VIM 1.1, 1.9, 2.1 quotes; foot = 0.3048 m; SI 2019 definitions | fixed | Equations 1.1 and 1.2 set "ft" as the italic product f·t. `tools/book_math.py` now knows ft as a unit (upright) |
| Figure 1.2 unit comparison | Rod, three feet laid off, quarter-foot ticks, the end between 3¼ and 3½ | good | |
| §1.3 The least count | |x|, closed interval, the theorem |x − v| ≤ r ⇔ v − r ≤ x ≤ v + r, the reading lemma | good | Proofs complete and correct |
| Example 1.1 readings as ranges | [3.875, 4.125], [3.875, 4], [4, 4.125]; 3.7 lies 0.175 below | good | 3.875 − 3.7 = 0.175 checked |
| Figure 1.3 readings | Three bars, Galileo's line at 3.695 s, the least-count bracket | good | |
| §1.4 Dimensions | L, T, M, I, Θ; λ, τ scaling; the proof that a length plus a time is no quantity; λᵏ rises | good | Each step checked; 73⅓ yd |
| Example 1.2 length plus a time | 22, 2002, 202; 100ᵃ = 91, 10ᵃ = 9.18, 9.18² = 84.3 | good | All recomputed |
| Mars Climate Orbiter passage | 23 Sep 1999, lbf s vs N s, factor 4.45, 57 km vs 80 km, 1 lbf = 4.4482216152605 N exact | good | Altitudes as the dossier records from the Phase I report, pp. 13–14 |
| Figure 1.4 MCO altitudes | Five bars, dashed 80 km line | fixed | The dashed 80 km line ran through the bottom bar's label "57 km". The line now stops above the bottom bar (`ch01.mco_periapsis`) |
| §1.5 What the dimensions say about a fall | t = C √(h/g) by choosing λ = h, μ = m, τ = √(h/g); the air: ρₐ/ρ for air globes 19.3/502.3 = 1/26, quicksilver 1/11 500 | fixed | "the ratio is about 1/1.15 × 10⁴" read as (1/1.15) × 10⁴; now "about 1 in 11 500". Newton's 502 3/10 = 483 + 19 3/10 checked |
| Footnote 13 (MICROSCOPE) | 2022, a part in 10¹⁵ | good | |
| Example 1.3 predicting a fall | 2640 × 3/580 = 13.6552, √ = 3.6953 s = 3″ 41.7‴; 4² × 193⅓ in = 257.78 ft | good | |
| Figure 1.5 square-root curve | Curve through 193⅓ in at 1 s, quicksilver bar and ring, lead at 272 ft, air bar | good | |
| §1.6 Ranges through arithmetic | Sum, difference, triangle inequality, corner rule, reciprocal, monotone functions | good | Every proof step checked |
| Figure 1.6 sum and difference | a = [1.5, 2.5], b = [3.75, 4.25], a + b = [5.25, 6.75], b − a = [1.25, 2.75] | good | |
| Figure 1.7 product rectangle | Rectangle, strips 0.9, 0.8, corner 0.12 | fixed | Labels were written "r_a", "r_b" in code notation, and the third line under it ran past the drawing's view box (about 680 px in a 560 px box) and said "the corner strip comes back" where the caption says square. Radii now set with real subscripts; the lines shortened to "greatest corner: 3.4 × 2.3 = 6 + 0.9 + 0.8 + 0.12 = 7.82" and its mate |
| Figure 1.8 monotone map | h/t² against t, the reading carried to [3.941, 4.466] m/s² | good | |
| Example 1.4 record against the law | Quotient [1.0486, 1.1163]; corrected [3.575, 3.825] s, quotient holds 1 | good | |
| §1.7 Measured numbers | Defined, computed, measured; mean, variance with n − 1 (footnote proof checked), s/√n | fixed | Equations 1.17 and 1.18 set q̄ as q followed by a loose macron with a gap ("q¯ ="). `tools/book_math.py` now sets a letter with a combining macron as `<mover>`; the same fixes v̄, n̄ in Chapter 2 and ū, v̄ in Appendix C |
| Example 1.5 six globes | 4, 3.9375, 4, 4.0625, 4, 4.0625; sum 24.0625, mean 385/96, s = 0.047, s/√6 = 0.019 | good | Every figure recomputed |
| Rectangular distribution and its derivation | a²/3 from N cells; Σk² by telescoping; (N² − 1)/(3N²) | fixed | "The right side has the factor N + 1, since 1 + N = N + 1" gave no reason; now "since −1 − N = −(N + 1)" |
| Figure 1.9 cells | N = 2, 4, 8, 16, bars 0.500, 0.559, 0.573, 0.576 a, a/√3 line | good | |
| Systematic error paragraph | | fixed | "That figure leaves out the errors the six falls share. An error the six falls share, such as …" repeated itself; rewritten as one statement of the table's shared delay |
| Kater passage, Example 1.6 | Twelve lengths; mean 39.138286 (prints 39.13829); s = 0.000155, s/√12 = 4.5 × 10⁻⁵; scales 39.13860/39.13717/39.13842, 3.7 parts in 10⁵, 32 times the mean's σ | good | All recomputed |
| Figure 1.10 Kater runs | Dots A–M (no J), mean line, bands | good | |
| G (CODATA 2022) and the fourth kind of number | 6.674 30(15) × 10⁻¹¹ | fixed | Units of equation 1.22 were italic (m³ kg⁻¹ s⁻² after a power of ten); `book_math` now sets a unit upright after "10⁻¹¹" as after a plain number (same for equation 1.30's s). The claim "Boyle's table … disagrees with Boyle's own law at 7 to 8σ, as Chapter 21 works out" is not worked out in Chapter 21, which only states it and points back to Chapter 1; my own computation (σ = 1/32 in) gives separations up to 26σ. Rewritten as "departs … by many times that half unit; Chapter 21 finds the table's σ from its own scatter" |
| §1.8 The computer as an instrument: place value | 67 = 1000011₂; 0.056 doubled; 24 places 000011100101011000000100 | good | Recomputed |
| Rulers and the Bézout proof, binary endings | 67.056 = 8382/125 | good | |
| Figure 1.11 fraction rulers | 1/10 on rulers of 2, 3, 4, 5, 8, 10 | good | |
| Example 1.7 a tenth in binary | 0.0001100110011…₂ | good | |
| Figure 1.12 binary ruler | Cuts after 4, 5, 8, 23 places: 0.0625, 0.09375, 0.09765625, 0.0999999046 | good | |
| The float, Figure 1.13 log scale | log₁₀ G = −10.18, g at 0.9915 | good | |
| Figure 1.14 binades | Toy 3-bit format, spacings 1/16, ⅛, ¼, ½, subnormals | good | The "gap 1/16" label sits over 0–½; readable |
| Example 1.8 eight bits by hand, Figure 1.15 | Spacing ½ in [64, 128), fl = 67, error 8.4 × 10⁻⁴ < 2⁻⁸ | good | |
| ulp and unit roundoff | ulp(x) = 2^(e−52), u = 2⁻⁵³ | fixed | "ulp" was set as spaced text and "fl" as italic f·l; both added to the operator names in `book_math` |
| One number in four forms, Figures 1.16 and 1.17 | 196133/20000; fl(9.80665) = 5520653160719109 × 2⁻⁴⁹ (checked); 0.32 ulp; bits figure; four-ways figure | fixed | "the pull of the Earth at a real place differs from it by up to half a percent" overstated the spread (sea-level g runs 9.780 to 9.832 m/s², under 0.3 %); now "by a few parts in a thousand" |
| Writing a range, proof | Two-digit radius rounded up, proof in rationals | good | |
| Why IEEE 754 binary64 | Widths, ties-to-even at 2⁵³, subnormals, reproducibility, history (Palmer, Coonen, Stone, 1985, Turing 1989, 2008, 2019) | fixed | The subnormal difference was printed as Python's "5.000000000000004e-309"; now "5.000000000000004 × 10⁻³⁰⁹" |
| Figure 1.18 near one tenth | −8.33, +5.55, +19.43 (units of 10⁻¹⁸), spacing 13.88 | good | |
| §1.9 A clock that ran slow | 25 Feb 1991, 28 killed; 0.1 × 2⁻²⁰ = 9.54 × 10⁻⁸ s; 3.43 ms/h, 0.3433 s at 100 h; 6 of 6 GAO figures | good | |
| Figure 1.19 Patriot clock | Dots, gate shifts 55 m to 687 m, shaded from 20 h | good | |
| Summation bound | (1 + u)ⁿ ≤ 1/(1 − nu); 7.2 × 10⁻⁵ s bound, loop 1.2 × 10⁻⁵ s (rerun) | good | |
| Figure 1.20 three clocks | Log–log, register line, float sum, product band | fixed | The register's line crossed the key's third entry. The axis now runs to 10³ s and the key sits above every line; "x" in the key replaced by "×" |
| Example 1.9 clock as a range | [359999.656677, 360000.085831] s, width 0.43 s | good | |
| Figure 1.21 clock applet | dt = 0.1 s, n = 10⁶: sum off by 1.33 × 10⁻⁶ s, product 100000 ± 2.9 × 10⁻¹¹ s, "holds" | good | Readout and chart work; the y axis labels every decade, dense but legible |
| §1.10 Knowing a number by its bounds | √2 irrational; Eudoxus, Euclid V Def. 5 (Heath); Archimedes Prop. 3 | good | |
| Example 1.10 Archimedes's table | Every bound against cot(180°/n); 1/497 = 0.002012 | good | cot values recomputed |
| Figure 1.22 Archimedes | Hexagons, range bars, π dashed | good | |
| Dedekind, Cantor, Méray, Heine; equation 1.34 | y − x and the identity D(3x² + D)² − x²(x² + 3D)² = (D − x²)³ checked symbolically; 1393/985 short by 1.03 × 10⁻⁶ | good | |
| Figure 1.23 nested intervals, nested-interval proof | | good | |
| Sunaga, Moore; Figure 1.24 | | good | |
| Outward rounding, Example 1.11, Figure 1.25 | 13.625, 13.6875; 236/64, 237/64; width ratio ≈ 10¹³ | good | |
| Scalar times vector paragraph | 0.30000000000000004 ± 1.1 × 10⁻¹⁶ m, 0.40000000000000002 ± 5.8 × 10⁻¹⁷ m | good | |
| §1.11 True, false or undecided | Definition, equation 1.35 | fixed | Equation 1.35 printed literal dollar signs ("$ u_x $ < $ l_y $") and ran past the column. Rewritten as a display: "x < y" true ⇔ u_x < l_y, "x < y" false ⇔ l_x ≥ u_y |
| Figure 1.26 decision cases | | good | |
| Agreement, 0.1 + 0.2; Figure 1.27 agree applet | 0.1 + 0.2 == 0.3 False, quantities agree, exact sum held | good | |
| σ verdicts, Figure 1.28 | 0.27 %, 3 in 10⁷ | good | |
| Example 1.12 Exper. 13 judged | 10.7σ, 4.4σ shared, 0.51σ corrected | fixed | "the separation that remains is the mean's excess over 4 s less the gap between 3.7 s and the exact 3.695 s" had the sign wrong: (mean − 0.3) − P = (mean − 4) + (3.7 − P). Now "plus the gap" |
| Figure 1.29 verdict 1710 | | good | |
| What a range cannot know | Dependency problem, cancellation 1.000000000000001 − 1 | fixed | The written range "|x| ≤ 0.21 m" used x, the quantity just defined, for the difference; now "|y − x| ≤ 0.21 m" |
| Closing paragraph | Points to folio 107v | good | |
| Problems 1.1–1.12 | Each answer recomputed: 82.9056 m, 0.99412044 m, 0.0722 s, 1.0–1.129 holds 1.1119, 8a²/25, 2⁻⁴⁶ and 2⁻⁸⁶, 0.1648 s, 170/512 and 171/512, K/C = 2.2225 against π/√2 = 2.2214 | good | |
| Further reading, notes | Every note resolves to a bibliography entry | good | |
| Preset PATRIOT_CLOCK (§1.9) | Ran `worlds/tier0/PATRIOT_CLOCK.scene` to 360 000 s; explainer gives 0.3433 s and 575.5 m at 3750 mi/h, as the book's "In the simulation" does | good | |
| Preset MARS_CLIMATE_ORBITER (§1.4) | Ran `worlds/tier2/MARS_CLIMATE_ORBITER.scene`: the factor 4.4482216152605 against the board's 4.45, 0.62σ | good | |
| Preset NEWTONS_DROPS_FROM_ST_PAULS | Linked from §1.3's "In the simulation" | defect open | The key exists only in `simulation/presets/tier9_drag.py`; there is no `worlds/` program for it yet (it is a Tier 9 preset, outside this milestone's cutover). The link still names a key the sandbox loads |

## Chapter 2, Falling

| Item | What I opened and saw | Verdict | The defect and the fix |
|---|---|---|---|
| Opening | C left open by Chapter 1; folio 107v; the chapter's order | good | |
| §2.1 Eight distances on folio 107v | The table 33/32, 130 … 2104; signs − at 130 and 1192, + at 298 and 526 (dossier: the MPIWG transcription, C01) | fixed | The text said "the signs stand where a distance falls short of, or exceeds, the first distance times the square". Two of the four contradict it: 526 (+) is below 16 × 33 = 528 and 1192 (−) is above 36 × 33 = 1188. Rewritten: the page does not say what the signs mean; two fit that comparison and two do not, each shown |
| Drake's reading, the margins, the 60-punti rule | 298 = 4 × 60 + 58, 526, 824, 1189 = 19 × 60 + 49; 2100 punti, 60 rise, 1.64° (Drake 1.7°) | good | |
| Margin note on the punto | 174 mm/180 = 29/30 mm; 169/180 = 0.94 mm; 2.29 mm = braccio/240 | fixed | In the page the note ran down beside Figure 2.1 and the figure's top rule crossed its last lines. Moved after the paragraph on the least count, where nothing beside it is a figure |
| Two New Sciences passage, Figure 2.1 apparatus | Crew–de Salvio quotes; 12 cubits; 4.8° and 9.6° (asin 1/12, 2/12) | good | The length's dimension line runs parallel to the board, as an aligned dimension; labels clear |
| Example 2.1 ranges and ratios | 2103.5/33.5 = 62.79, 2104.5/32.5 = 64.75; the table; read as 32 the ratios at 3–8 exclude the square ([9.154, 9.476] at 3) | good | |
| §2.2 average speed, Figure 2.2 chords | Slopes 33 … 484, whole run 263 | good | v̄ in equation 2.1 now set with its bar over the v (the shared fix of Chapter 1) |
| Example 2.2 speeds and gains | Speeds 33, 97, 168, 228, 298, 368, 428, 484; gains 64, 71, 60, 70, 70, 60, 56; 451/7 = 64.43; ranges ±1 and ±2 | good | |
| §2.3 Zeno, equations 2.2–2.4 | Aristotle 239b14 quote; geometric sum; (100/9)(1 − 10⁻ⁿ) | good | |
| Example 2.3 Achilles's stages | 10, 11, 11.1, 11.11 s; n = 5, 0.111 ms | good | |
| Figure 2.3 Zeno race | Two panels, leaders to stages 2, 3 and the meeting | good | |
| Preset ACHILLES_AND_THE_TORTOISE | Ran the program (`tools/world.py run`): w1–w4 at 10, 11, 11.1, 11.11 s in 2 ms windows, w5 between 11.111 and 11.112 s; sandbox screenshot at the stop, t = 11.112 s | good | The book's "In the simulation" figures match the run |
| Limits, Example 2.4 fall speed at 1 s, Figure 2.4 secants | c = g_R/2 = 4.91; quotients 4.910112/14.73034 … 9.815313/9.825133; chord slopes 14.73, 12.28, 11.05 | fixed | Equations 2.5 and 2.6 carried square brackets round their numerators, which the fraction bar already groups; equation 2.5 ran past the column. Brackets dropped |
| §2.4 the derivative, linearity, Figure 2.5 | ε/2 proof; t² → 2t; slopes −3, −1, 1, 3 | good | |
| Galileo's definition and the mapping table | Third Day p. 169 quote | good | |
| Example 2.5 rates of c t² | c(n + 1)² − 2c n² + c(n − 1)² = 2c | good | |
| §2.5 mean value inequality, chord-mean identity, bisection proof | Each step checked | fixed | Equation 2.11 overflowed the column by 90 px (number set at the page's edge). λ moved into the sentence before it and the brackets dropped |
| Figure 2.6 bisection | Chord 1.102, tangent 1.010 at c = 1 | good | |
| Example 2.6 speedometer, Figure 2.7 | [45, 55] m; pink car 50 + (1 − cos 7.5)/1.5 = 50.44 m | good | |
| §2.6 distance as an area, Figure 2.8 rectangles | Left and right sums 14.73/24.55, 17.19/22.10, 18.41/20.87; ½ g t² = 19.64 | fixed | The display for L_n (2.16) ran 165 px past the column; its last step moved into the sentence after it |
| Example 2.7 sums | widths 9.82, 4.91, 2.455 m | good | |
| Definite integral, fundamental theorem | Nested sums, monotone rates | good | |
| §2.7 mean speed theorem, Oresme, Galileo Theorem I | MacTutor and Clagett as the dossier records; p. 173 | good | |
| Figure 2.9 mean speed | Trapezium, cut-off and filled-in triangles | fixed | The dashed line at the middle time cut the label "area 29.64 m" in two; the label now stands between that line and the grid line at 1.5 s |
| Example 2.8 thrown down | 24.64, 14.82, 29.64 m both ways | good | |
| Law of squares, C = √2, Newton's g | 2 × 193⅓ in/s² = 9.8213 m/s²; "4" gives [7.882, 8.931] m/s² | good | |
| §2.8 odd numbers, Figure 2.10, Figure 2.11 | ½ a τ²(2n − 1); Galileo Theorem II Corollary I; 4.91, 14.73, 24.55, 34.37 m | good | |
| Converse paragraph | | good | |
| Example 2.9 folio against the odd numbers | Eighth unit [14.42, 14.92] misses 15 | good | |
| v² = v₀² + 2a(x − x₀) (2.24, 2.25) | | fixed | Equation 2.24 overflowed by 80 px; the multiplied-out numerator moved into the sentence before it. The clause "the form in which Galileo states that the speeds acquired are as the square roots of the distances" has no citation and no source in the dossier; removed |
| Figure 2.12 speed against place | Dots on v² = 25 + 19.64 x | good | |
| Rival rule, Simplicio and Salviati, the proof that x = 0 | p. 167–168; the proof of y = 0 on [0, T] with 2κT < 1 checked | good | |
| Figure 2.13 rival | | good | |
| §2.9 three models | m = 36 placements, σ = √3 = 1.73; beat model 1.92 and 15.3 punti; scatter 0.61 % | fixed | σ_qₙ, σ_s and σ_t were printed in prose with a literal underscore; now σ(qₙ), σₛ and σₜ |
| Footnote 20, variances add | | good | |
| Weighted least squares, drift (2.28, 2.29) | Completing the square; σₛ = 1/√Σwₙ(n − n̄)² | good | |
| Example 2.10 folio judged | Recomputed: least count zmax 3.82, three in tension, uniform ≥ 31.9σ; beat 0.50σ and 8.52σ; scatter 9.39σ (33), 5.17σ (32); drifts −0.69, −0.03, 0.75; −0.07, 0.09, 2.31 | fixed | "brings the least separation to about 5.0σ, the edge between tension and disagreement": 8.52/√3 = 4.92, inside tension. Now computed in the text, "4.9σ, just inside tension" |
| Figures 2.14 folio, 2.15 three models | Residual bars per model; "three residuals beyond 3σ" matches | good | |
| §2.10 rolling ball, Figure 2.16 forces | g sin θ by similar triangles; 25° drawn; 15/23 = 0.652; Drake's unit 0.556 and 0.564 s | good | |
| Settle, Pisa, Stevin | Viviani 1654; Stevin 1605, Anhang; not 1586 | good | |
| §2.11 the pull at the ground | R = (2a + b)/3 = 6 371 008.77 m; (1 + x)²(1 − 2x) = 1 − 3x² − 2x³; 2 g h/R = 6.2 × 10⁻⁵ m/s² over 20 m | good | |
| Figure 2.17 pull with height | | fixed | The dashed lower bound ran through the key's second line. The key moved to the clear space under the uniform field, right of both curves |
| Pendulum, Kater, Figure 2.18 | 39.13860/39.13842/39.13717 marks at 60, 42, −83 | good | |
| Example 2.11 g at London | L = 0.99412044 m, g = 9.811575 m/s², σ ≈ 0.0004 m/s², 0.0086 below g_R, 9 parts in 10⁴ | good | |
| §2.12 closed form, quadratic, stable roots | Completing the square; product r/p | good | |
| Example 2.12 thrown up, 1 μm | School 5.00000003762 × 10⁻⁸ s against 5.00000006138 × 10⁻⁸ s (wrong in the ninth figure, checked); stable 5.0000000613763969 × 10⁻⁸ ± 3.4 × 10⁻²³ s | fixed | The sixty-digit value was printed in Python's form "5.00000006138e-8"; now "5.00000006138 × 10⁻⁸" |
| Figure 2.19 roots | | good | |
| §2.13 forward Euler, equations 2.36–2.39 | Lag ½ a t dt derived | fixed | The display for xₙ (2.37) ran past the column; its last step moved into the sentence after it |
| Example 2.13 Euler by hand | 20, 19.3862, 18.1587 m; differences 0.3069, 0.6138, 0.9206 | good | |
| Figure 2.20 Euler's steps | At 2 s: 2.815 ± 2.455 m against 0.36 m, at the range's lower edge | good | |
| §2.14 halving, Richardson, Example 2.14 car | Errors 1, 0.1, 0.01 m; extrapolation 99.99999999999982 m | fixed | The miss was printed "1.8e-13 m"; now in the book's form |
| Figure 2.21 first order | | good | |
| Late landing, equation 2.41 | t* = (dt + √(dt² + 8h/g))/2 | fixed | The equation printed "t· =": `book_math` read the star as a product dot. A star straight after a letter is now a superscript star (the same fixes R*, E*, m* in Chapter 11's Hertz equation and l* in Chapter 24) |
| Landing windows text, Figure 2.22 | 0.25: 2.25 in [2, 2.5]; 0.1: 2.1 in [2, 2.2]; 0.001: 2.019 in [2.018, 2.02]; calculator 2.01823 | good | |
| Figure 2.23 landing applet | At h = 20 m, dt = 0.1 s the readout gave the calculator's moment 2.02031 s and t* = 2.07092 s | fixed | The applet fell at 9.8 m/s² while the chapter, its figures and the text beside it use g_R = 9.820223 m/s² (moment 2.01823 s). `docs/book/applets/ch02.js` now uses g_R to seven figures, in the fall and in t* |
| Presets BALL_DROP, CAR_FROM_REST, EULER_ERROR_GROWS, HALVING_THE_STEP | Ran each program: BALL_DROP lands at 2.019 s in [2.018, 2.020] s (the book's 0.001 s row), its turning bound 0.034 m/s² in the explainer; CAR_FROM_REST and EULER_ERROR_GROWS run to 10 s; HALVING_THE_STEP notices the landing at 2.1 s in [2.0, 2.2] s (the book's 0.1 s row) | good | |
| Closing paragraph | Points to Chapter 3 | good | |
| Problems 2.1–2.13 | 44.19 m; 491.0 m; staircase ½ against ¼; plane 0.2004 m/s² over 1.974 m; 15/23; beat σ; 300 m drop 9.2477 × 10⁻⁴ under 9.2484 × 10⁻⁴; L = 0.9936 m and 0.0099 m/s²; Euler car 0, 2, 6 against 9, lag 3; backward Euler | fixed | Problem 2.7's answer printed two numbers with a raw format; now in the book's form |
| Further reading, notes | | good | |

## Shared code: fixed, and open

Fixed in `tools/book_math.py` (small, and right for every page that uses it; the pages it changes were rebuilt): a unit
after a power of ten is set upright ("10⁻¹¹ m³ kg⁻¹ s⁻²"); "ft" is a unit; a letter with a combining macron (q̄, v̄, n̄,
ū) is set as a mean with its bar over the letter; "fl" and "ulp" are set as operator names; a star straight after a
letter (t*, R*, E*, m*, l*) is a superscript star, where it used to become a product dot.

Open, shared:

- `tools/book_math.py`: a pair of bars |E_k|, |Q₁ − L₁| sets the opening bar flush against an italic capital, which
  overhangs it (equations 1.15, 1.31, 1.32, 2.7). The fence needs a small space inside it; the change touches every
  page with an absolute value, so it is left for one pass over the whole book.
- `tools/book_math.py`: a minus after "=" is spaced as a binary operator ("|x| = − x", equation 1.3). An `<mo
  form="prefix">` for a sign that opens a term would fix it; same reach as above.
- `tools/screenshot.py book`: the window is 24 000 px tall, so a chapter longer than that (Chapters 1 and 2 both) is
  cut off and the rest comes out black. I took the second half with Chrome at 60 000 px and cut it in Python; the
  tool could take the page in several scrolled shots.
- Chapter 21 (`docs/book/src/21-temperature-and-pressure.md`, line 33) states that Boyle's table read to half a sixteenth
  "departs from Boyle's law at 7 to 8σ (see Chapter 1)", and Chapter 1 had sent the reader to Chapter 21 for it: neither
  works it out. With σ = 1/32 inch and the fitted K, the separations run to 26σ. Chapter 1 no longer cites the figure;
  Chapter 21's sentence is outside this slice.
- Preset NEWTONS_DROPS_FROM_ST_PAULS, linked from §1.3, has no `worlds/` program yet (it is a Tier 9 preset in
  `simulation/presets/tier9_drag.py`); the sandbox still loads it by its key.
