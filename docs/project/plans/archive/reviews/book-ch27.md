# Review: book/ch27 (head da252128), 2026-10-20

Verdict: fail. Not merged. One defect is left, the mapping of Soldner's figures to the modern form in section
27.1. The same rung (the book's Opus lane) with these notes will do.

## What holds

The sources below were read for this review: Soldner on de.wikisource; Einstein 1911 in the Internet Archive's OCR of
*Annalen der Physik* 35, no. 10; Dyson, Eddington and Davidson in the OCR of philtrans06337895; Lambert and Le
Poncin-Lafitte in the LaTeX source of arXiv:0903.1615v1; Bertotti, Iess and Tortora's abstract in Europe PMC; and
Shapiro's letter in Crossref.

- Soldner's printed figures are quoted as printed: g = 0,000000575231, v = 15,562085, ω = 0″,0009798, ω = 0″,84
  for the Sun, "zwey Arme der Hyperbel", and "wenigstens bey dem jetzigen Zustande der praktischen Astronomie".
  2g/v² with his g and v gives 0.00097986″.
- Einstein 1911, §4, p. 908: α = 2kM/(c²Δ) with k, M and Δ defined, "4 · 10⁻⁶ = 0,83 Bogensekunden", "mit der
  Erfahrung vergleichbar" and "abenteuerlich" are quoted correctly. The page is 908, after the page header that
  follows 907.
- The 1919 figures are right: 0″.625 at 50′, 15′.8, 1″.98, about 6 per cent, 1″.94 and 2″.06 at double weight, and
  ± 0″.12. The astrographic figures 0″.86 and 0″.93 and the focus quotations are right. Príncipe's four values,
  ± 0″.25, ± 0″.14, −0″.04 and 1″.61 ± 0″.30 are right. So are the seven stars of §39, pp. 331–332, and "all the most
  essential stars" (§38).
- The lane's least-squares slope is right: Σco/Σc² = 3.0319/2.7116 = 1.118, giving 1.957″. The text labels it as a
  reduction made for the book. The probable errors are converted to σ by PE/0.6745, and the z values are right.
- The VLBI section rests on Lambert's Table 1, transcribed correctly (8 rows; sessions, delays and γ ± σ), along with
  §1 eq. 1, the ~10 ps, 3 August 1979 to 28 August 2008, the 8 GHz delays and the plasma correction, 0.27 mas giving
  1.5 × 10⁻⁴, and "γ is unity within 2 × 10⁻⁴". The record's VLBI row (0.99983 ± 0.00045) is said in the text to be
  unsourced; it stays on the sweep's backlog.
- Bertotti and colleagues' quotation and γ = 1 + (2.1 ± 2.3) × 10⁻⁵ are right, and so is Shapiro's title.
- The derivations of the hyperbola, the 1911 integral, the γ form, the delay's logarithm, the frequency shift, the thin
  lens (half the bending within b/√3), the images and the magnifications are right. The lens figures come from
  `physics/relativity/general/lens.py` (θ_E = 2.018 mas at 1 and 2 kpc).

## Fixed in review (on the branch)

1. The first paragraph gave Dyson's alternative (2) as "half a second of arc and some more", and quoted it as "if
   light is subject to gravitation in precisely the same way as ordinary matter". The paper (§1, p. 291) gives
   0″.87. It says "The energy or mass of light is subject to gravitation in the same way as ordinary matter", and it
   says "precisely the same way" of (2) and (3) together. The text now reads 0″.87 and quotes alternative (2)
   itself.
2. Príncipe: "which the paper rounds to 0.30" was an inference, and 0.287 rounds to 0.29. The text now says the paper
   does not say how it combined the two parts, and that it writes 0.30 in §37 and "about ± 0″·305" in §39.
3. "About ten times more precise than VLBI's" now reads six to nine times (2.3 × 10⁻⁵ against 1.5 to 2 × 10⁻⁴).

## The defect: Soldner's g, his ω and the comparison of 0″.84 with today's value (section 27.1)

The text says "Soldner's g and v are the attraction at the surface and the speed of light", and it sets "his 0″.84
for the Sun against 0.8754″" as if only the constants differed. Soldner's own text contradicts both claims.

1. His g is half the surface acceleration, GM/(2R²). Three proofs from his printed text:
   - He says the orbit is a parabola when 4g = v² and a circle when 2g = v². Escape is v² = 2GM/R and a circular
     orbit is v² = GM/R, so both conditions give GM = 2gR².
   - His formula, tang ω = 2g/(v√(v² − 4g)), with v the speed at the vertex, is exactly the modern
     tan(δ/2) = GM/(b v∞²), with GM = 2g (R = 1), v∞² = v² − 4g and b = v/v∞.
   - His figure, Laplace's 3,66394 m in a decimal second at the latitude whose sine squared is 1/3, is the fall in the
     first decimal second: ½ × 9.7976 m/s² × (0.864 s)² = 3.657 m. The full acceleration would be 7.31 m per decimal
     second squared.
2. His ω is one arm. Soldner calls ω the angle ADB between the asymptote and the ray's direction at the vertex,
   which is δ/2. This is why he doubles it for the Moon. So ω = 2g/v² is GM/(R v²), half of δ_N = 2GM/(c²b), and the
   text's own "each arm contributes half of δ_N" then contradicts the comparison 0″.84 against 0.8754″.
3. His numbers do not reduce to today's by the constants alone. Computed for this review, labelled as such:
   - His v with his own light time of 564.6 decimal seconds puts the astronomical unit at 564.6 × 15.562085 =
     8786 Earth radii, against about 23 480 today. His Earth ω, 0″.0009798, is 6.8 times the modern one-arm
     GM/(R c²) = 0″.000144.
   - With today's GM, c and solar radius his one-arm formula gives 0″.4377 for the Sun, so his 0″.84 is close to
     twice that, the full δ_N.
   - How he reached 0″.84 (which solar g and v, one arm or two) is not in the transcription.

Fix:
- State what Soldner's g is, with the parabola and circle conditions, as his own definition.
- State that his ω is one arm, δ/2, and that his formula is the modern tan(δ/2) exactly.
- Show his Earth figure against today's one-arm value, and name the source of the difference: his v, that is, the
  astronomical unit his light time implies.
- For 0″.84: read the scan of the *Jahrbuch* (pp. 161–172; the transcription's formula is garbled) and a secondary
  analysis of his numbers. Then either show how 0″.84 follows from his inputs, or say that it does not follow from his
  formula and his Earth constants, and set it beside today's one-arm and two-arm values with the factor named.
- Strike "What the modern form adds is the constants". Put the figures through `{{eval}}` in `ch27.py`, and update
  the dossier's Soldner rows, whose "the convention of his g is unverified" this resolves.

After the fix: `python tools/build_book.py`, `pytest -q tests/test_book.py tests/test_style.py
tests/test_architecture.py`, and `python tools/style.py scan` (0 hits).
