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
| Preset NEWTONS_DROPS_FROM_ST_PAULS | Linked from §1.3's "In the simulation" | defect open | The key exists only in `simulation/presets/tier9_drag.py`; there is no `worlds/` program for it yet (it is a Tier 9 preset, outside this milestone's cutover). The link still names a key the sandbox loads |
