# Research dossier: Interlude A, Numbers in a machine

Every quotation, date, datum and attribution in `docs/book/src/interlude-a-numbers-in-a-machine.md`, with its source,
the place in it, and how it was read. Citation keys are those of `docs/book/references.json`. Rows marked "as in
earlier/IA" rest on the reading recorded in `docs/book/earlier/dossiers/IA.md`, the dossier of the old interlude
("How a computer adds"), and were not read again this session; they are "Not read" in the sense of the book lane's
rule. Figures: `tools/book_figures/inta.py` (`spacing`, `vanishing_step`, `toy_addition`, `directed_rounding`, reused
from the old interlude; `stepped_fall_rounding`, new). World: `worlds/book/STEPPED_FALL.scene`, run by
`tools/book_figures/inta_runs.py` into `tools/book_figures/inta_runs.json`.

## Sources read this session (2026-12-26)

| Claim | Source | Locus | How read |
|---|---|---|---|
| "The IEEE standard requires that the result of addition, subtraction, multiplication and division be exactly rounded. That is, the result must be computed exactly and then rounded to the nearest floating-point number (using round to even)." Square root also correctly rounded. Published in *Computing Surveys*, March 1991 | `goldberg1991` | section "Operations"; the reprint note | Read 2026-12-26 at docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html (the first 100 000 characters; the part holding Theorem 8 was not reached). Quoted. |
| Intel began a floating-point coprocessor for the 8086/8 in 1976; John Palmer persuaded Intel it needed a standard "to prevent different boxes with "Intel" on the outside from computing disparate results inside"; the p754 group's second meeting in November 1977; Kahan, his student Jerome Coonen and the visiting Harold Stone prepared a draft specification; "a year before it was canonized, IEEE 754-1985 had become a *de facto* standard" | `severance1998kahan` | the interview, passim | Read 2026-12-26 at people.eecs.berkeley.edu/~wkahan/ieee754status/754story.html, through a summarizing fetch that quoted these sentences; the text's "which met from 1977" rests on the second meeting's date, the first meeting's date was not read. |
| Dekker: formula (4.4) `z:=x+y; zz:=y−(z−x)`; Theorem (4.7), "If R has the form (2.2), where β = 2 or 3 and M is a multiple of β, floating-point addition is optimal and subtraction faithful"; the main incentive, "the calculation of the doublelength scalar product of two vectors of singlelength floating-point numbers"; "Received July 26, 1971"; the split's constant c = 2^{t₁} + 1 (6.2) | `dekker1971` | 224, 225, 228, 234 | Read 2026-12-26 at csclub.uwaterloo.ca/~pbarfuss/dekker1971.pdf (an OCR scan; the fetch quoted the passages, with OCR damage to β and to the exponent of the constant, restored here from the old dossier's full reading). The condition on the exponents of x and y and the page numbers are as in earlier/IA. |

## Rows resting on the old interlude's dossier (not read this session)

| Claim | Source | Locus | How read |
|---|---|---|---|
| The astronomical unit, 149 597 870 700 m exactly, IAU 2012 Resolution B2 | `iau2012b2` | recommends 1 | As in earlier/IA (read in full 2026-12-02). |
| Sterbenz's Theorem 4.3.1 (a − b exact for b/2 ≤ a ≤ 2b), *Floating-Point Computation*, 1974 | `sterbenz1974floating`; `goldberg1991` | 138; Theorem 11 | As in earlier/IA (read 2026-10-07). |
| Dekker's (4.16) a double application of his correction, equal to Møller's process A and Knuth's formula, the "Theorem of Møller-Knuth" | `dekker1971` | 230–231 | As in earlier/IA. |
| TwoSum: Knuth 1969 (six operations without a branch), after Møller 1965; error-free transformation as a term | `ogita2005accurate`; `knuth1997`; `moller1965` | Ogita et al. §1; Knuth §4.2.2 | Ogita et al. as in earlier/IA (read 2026-10-07 and 2026-12-02). Knuth's §4.2.2 and Møller's paper: Not read (cited at second hand, through Dekker and Ogita et al.). |
| TwoProduct with a fused multiply-add, e = FMA(a, b, −p); the FMA "as in the Intel Itanium and many other processors" | `ogita2005accurate` | §3, Algorithm 3.5 | As in earlier/IA. The text says "many processors". |
| Sunaga 1958, an algebra of intervals; Moore 1966, *Interval Analysis* | `sunaga1958theory`; `moore1966interval` | | Sunaga: read in part 2026-10-07 (as in earlier/IA). Moore 1966: Not read; cited for the title and date only. |
| Moore, Kearfott and Cloud, *Introduction to Interval Analysis* (2009) | `moore2009introduction` | | Further reading only; not read this session. |
| Kahan's lecture notes on the status of IEEE 754 | `kahan1997status` | | Further reading only; not read this session. |
| Kahan 1965 proposed carrying each addition's error into the next term; the loop y = x − c, t = s + y, c = (t − s) − y, s = t | `kahan1965remarks`; `goldberg1991` | Goldberg, Theorem 8 | Goldberg's Theorem 8 as in earlier/IA (read 2026-12-02); this session's fetch of the page did not reach it. Kahan 1965: Not read (dl.acm.org answers with a bot check, as in earlier/IA). |
| IEEE 754-2019 keeps the binary64 format | `ieee754-2019` | | Not read (paywalled; as in earlier/IA). The format's continuity is common knowledge of the standard's revisions; flagged for checking. |
| g = 9.80665 m/s² as the standard acceleration of free fall | | | Not read this session: the value is the CGPM's of 1901 (3rd CGPM), defined, used in the text as a number only. |

## Computed numbers

Every number below is computed as the page is built (`{{eval:…}}` and `{{session}}` in the source), or was computed
this session with Python 3.13's binary64 floats and `fractions.Fraction`, and checked again by the figure functions'
assertions.

| Claim | How computed |
|---|---|
| The recipe at a beat of 0.1 s: 4.903325, 19.6133, 44.129924999999986, 78.45319999999997 m; quotients 1, 3.0, 4.999999999999997, 6.9999999999999964; the enclosures of the table | `inta.recipe_rows("0.1")`, `inta.recipe_ratios("0.1")`; each enclosure asserted to hold the exact fraction |
| The stored tenth 7 205 759 403 792 794 × 2⁻⁵⁶ = 0.1000000000000000055511151231257827021181583404541015625, 0.4 spacing above 1/10; the stored 9.80665 is 5 520 653 160 719 109 × 2⁻⁴⁹, 0.3248 spacing (5.77 × 10⁻¹⁶) below | `Fraction(0.1) * 2**56`, `Fraction(9.80665) * 2**49`, `decimal.Decimal(x)` |
| 1 au: exponent 37, spacing 2⁻¹⁵ m = 30.52 μm, half 15.26 μm; 10 μm is 0.328 of a spacing; fl(1 au + 10 μm) = 1 au; TwoSum's error 1e-05 | `math.ulp`, `_two_sum` |
| 0.1 + 0.2: 21 617 278 211 378 382 × 2⁻⁵⁶; 5 404 319 552 844 595.5 spacings of 2⁻⁵⁴, a tie, to …596; error 2⁻⁵⁵; the stored 0.3 is …595 × 2⁻⁵⁴ | `Fraction` arithmetic |
| g dt: fl = 0.980665 (0.98066500000000000891731…), TwoProduct error −1.2175538355307939 × 10⁻¹⁷, 0.11 of the spacing | `_two_product(9.80665, 0.1)` |
| Fast2Sum on (0.2, 0.1): z = 0.10000000000000003, e = −2⁻⁵⁵; on (10¹⁶, 1): e = 1; on (1, 10¹⁶): e = 0 | Python |
| The recipe at 1 ms: 78.45320000000358 m, error 3.6 × 10⁻¹² m, sign change near beat 2400, enclosure half-width 1.7 × 10⁻¹¹ m; quotients 3.0000000000000075, 5.000000000000277, 7.0000000000006315; worst-case estimate 4000 × 2⁻⁴⁷ m = 2.8 × 10⁻¹¹ m | `inta.recipe_errors("0.001")`, `inta.recipe_ratios("0.001")` |
| Compensated recipe at 1 ms: distance alone compensated, still 3.6 × 10⁻¹² m long; speed and distance compensated, 78.4532 m, 4.6 × 10⁻¹⁵ m below the exact 78.4532 | `inta.recipe_compensated()` |
| The growing pull: k = g₀/(6 r₀) = 2.5689 × 10⁻⁷ s⁻², g₀ = 9.819915 m/s² at r₀ = R + 100 m with the engine's GM = 3.986004415 × 10¹⁴ m³/s² and mean radius R = 6 371 008.8 m; predicted quotients 3.000003083, 5.000015413, 7.000043157 | `inta.planet_check()`; the derivation (two integrations of ε″ = g₀² t²/r₀) is in the text |
| The run of `STEPPED_FALL`: fall_1 4.909958801540114 m in [4.909958761237732, 4.909958841842496]; fall_4 78.55964354010497 m in [78.5596428553875, 78.55964422482245]; quotients 3.000003082647058, 5.000015413287967, 7.000043157426111 with enclosures holding the predictions | `python3 tools/book_figures/inta_runs.py`, 2026-12-26, step 0.001 s, 12.7 s; the same answers as `python tools/world.py run worlds/book/STEPPED_FALL.scene` |

## Changes from the old interlude

The old interlude ("How a computer adds", `docs/book/earlier/interlude-a-how-a-computer-adds.md`) is the source of
the four reused figures, the toy addition, the proofs of the lemma on a sum's error, of Fast2Sum, of TwoSum and of
the directed roundings, and the tenths' example. Its faults quoted in STYLE.md sections 3.2, 3.3 and 3.5 are
rewritten: one term per concept ("spacing", "enclosure"); the addition's four steps as a list; every working in
numbered steps (the 1 au example in the form STYLE.md 3.5 gives). Its 21 raw ^{…}/_{…} in the prose are gone: powers
in the text are Unicode superscripts, and scripts written with braces stand only in display equations. Left out:
the multiplication bit by bit, the split's proof, the crawling ball's long sums, the dot product and the
length, the radius rounded up, and the four-operation chain (Appendix A keeps the radius rule).
