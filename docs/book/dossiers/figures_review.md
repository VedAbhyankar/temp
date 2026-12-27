# Figures review

One line per figure: key, verdict, screenshot. Each figure was rendered alone at desktop width (1300 px window) and at
phone width (390 px, shot at 2x), and checked against the text and its mathematics. Screenshots are kept outside the
repository in `~/Desktop/renderings/book-figures-review/KEY/` (`ID.png` pairs the desktop and phone pictures;
`ID-desktop.png` and `ID-phone.png` are the two alone). Other lanes may append faults below; each is handled and
answered on its line.

## The stylesheet (all figures)

- Every label was set at 12 px whatever its figure asked (`svg text { font-size: 12px }` overrode each `font-size`
  attribute), so the figure code, the label check and the page disagreed. Labels now keep their own size.
- On a phone every drawing wider than about 510 units (nearly all of them) was held at 0.7 of its width and cut off
  at the column's edge, to be scrolled sideways without a visible scrollbar. A drawing now fits the column, and its
  labels grow by up to 1.5 times (`--g`, from the drawing's width), so a 560-unit drawing keeps its 11-unit labels
  near 10 px.

## Prologue 1

| Key | Verdict | Screenshot |
|---|---|---|
| P1 fig-tablet | fixed: 560 units wide with a wide gap; on a phone cut off and the column ran into the tablet. Drawn 500 wide, column spaced for phone labels | P1/fig-tablet.png |
| P1 fig-side-diagonal | fixed: the code said three squares and drew two; the third (side 3s − 2d, diagonal along CG) added in blue, named in the caption. Geometry rechecked: EC = EF = FB = 82.8 = 200(√2 − 1), FC = 117.2 = 2s − d | P1/fig-side-diagonal.png |
| P1 fig-cut | fixed: the horizontal axis had no label (n/m added); fraction labels 9 → 10. Every dot checked against n² ≶ 2m² | P1/fig-cut.png |
| P1 fig-polygons | redrawn: the circle, hexagons and dodecagons were in two colours that could not be told apart, and the triangle the text works with (O, A, C, angle AOC = 30°) was not drawn. Circle in ink, hexagons blue, dodecagons red with a key; O, A, C and the 30° arc drawn; the table's "inside, >" headers replaced by "inner polygon … below π". Archimedes' bounds rechecked (6·153/265 = 3.464151, 14688/4673½ = 3.142827) | P1/fig-polygons.png |
| P1 fig-narrowing | fixed: the exact polygons' dots covered Archimedes' dots for n = 6 to 24; exact drawn as open rings under his. Widths rechecked (0.464 at 6, 0.00192 and 0.00168 at 96) | P1/fig-narrowing.png |
| P1 fig-lever | fixed: the lower beam had no letters, the top letters had no ticks, the two legends ran together on a phone. DC : CE = 3 : 2, KH = 4 about D, HL = 6 about E, KL = 10 about C, all rechecked | P1/fig-lever.png |

## Prologue 2

| Key | Verdict | Screenshot |
|---|---|---|
| P2 fig-eratosthenes | redrawn: the left circle had no Sun's rays, so the parallel lines of the argument were missing; the right panel's rays were loose ticks unconnected to the gnomons, with no shadow and no angle mark. Now left, the Earth to scale with both rays and both radii and the 7.2° at the centre; right, the ground magnified on a circle of radius 1350 units, gnomons along the radii, the ray past Alexandria's tip ending its shadow (100 tan 7.2° = 12.6 units), the 7.2° arc at the tip, 5000 stadia between the feet | P2/fig-eratosthenes.png |
| P2 fig-half-moon | redrawn: drawn to scale the triangle is a sliver (BC = 25 units against BA = 480) and its "90°" sat nearer B than C, reading as the angle at the Earth. Now above, to scale; below, the corner at B and C magnified six times with the 87° arc at B and the right-angle mark at C. 1/cos 87° = 19.107, arccos(384 400/149 597 870.7) = 89.853°, ratio 389.2 rechecked | P2/fig-half-moon.png |
| P2 fig-ratio-curve | fixed: the 87° label lay across the curve; moved below it and shortened for the phone | P2/fig-ratio-curve.png |
| P2 fig-kater | fixed: the mean's label sat on the dot of run M; moved to the left. Mean 39.138 285 8, s = 0.000 154 7, s/√12 = 0.000 044 7 recomputed from the twelve runs | P2/fig-kater.png |
| P2 fig-verdict | correct: halves z = 0.232 (39.138 275 ± 0.000 089 against 39.138 297 ± 0.000 030) and the scales' 0.001 43 inch = 32.0 u recomputed | P2/fig-verdict.png |
