# Review of `book/ch02-world` at 02e1c3a1 (Opus, 2026-11-29)

Verdict: fail on the figures alone; the text, proofs and numbers pass after the fixes below, committed on the branch.
The next sprint is the same rung (the Opus book lane) with these notes; nothing here asks for a higher one.

## Fixed in review (text)

- 2.3: c = g_R/2 was called "the value 2.11 finds for a body falling freely near the ground"; it is the pull at the
  mean radius of a sphere that does not turn, measured nowhere.
- 2.8: the converse's "fractions p and p′" were times, and the text now calls them times.
- 2.9: the scatter model's σ now stated (errors independent, each the same fraction of its distance; the root mean
  square of the eight relative separations, 8 − 1 in the divisor). The drift's "agreement under the narrowest σ
  survives every wider σ" held only for a σ of the same shape (the models change the weights); now said, with the
  table showing agreement under all three. The beat model's "widest σ the record allows" was too strong: the 8.5σ rests
  on two assumptions, now stated with their effect: the unit taken as one pulse-beat (the separation stays beyond 5σ
  while the unit exceeds about 0.6 beat) and the rectangular σ w/√12 (the largest σ an error confined to w can have is
  w/2, which brings 8.5σ to 5.0σ). Uniform speed is also rejected under the scatter (9.4σ) and the least count (32σ).
- 2.10: the symmetry argument for a constant acceleration on the plane assumed the acceleration independent of the
  speed; now said. g sin θ was asserted and cos θ undefined: sine and cosine defined as ratios of the plane's
  triangle, the split of g proved by similar triangles, the split itself named as an assumption Chapter 3 takes up.
  Caption 2.13: Drake's 1.7° beside 60/2100 = 1.6°.
- 2.11: R's nature and G M's source stated in a footnote (GRS80 mean radius (2a + b)/3, a model's figure with no σ;
  G M from IERS 2010 Table 1.1). Kater: "a few parts in 10⁴" was wrong (3.6 × 10⁻⁴ m/s² is 4 parts in 10⁵); the
  Roy–Shuckburgh difference now labelled an estimate of the scale's σ. Added which g the chapter's falls and
  problems use (g_R) and what London's g changes (8.8 parts in 10⁴ in distance, half that in time).
- 2.12: the school formula is wrong in its ninth figure (5.0000000376e-8 against 5.0000000614e-8); the text said eighth.
- 2.14: Richardson's dt² remainder under a changing acceleration marked as stated without proof and unused.

Numbers checked by run: `ch02.answers()` all thirteen; 44.191 m and 491.01 m are under g_R = G M/R² = 9.82022 m/s²
(stated in 2.11 and in the problems); Kater 9.81158 m/s², Roy's scale 3.6 × 10⁻⁴ m/s² (32 times the runs' σ);
Drake's unit 0.556 s (punto 0.94 mm) against his 0.55 s; the folio's least-count z (three between 3σ and 5σ), the beat
model's largest 0.50σ, the drifts (−0.69σ, −0.03σ, 0.75σ; with 32: −0.07σ, 0.09σ, 2.31σ). Proofs read and sound:
derivatives of 1, t, t²; limit of a sum and multiple; the chord as a weighted mean and the mean value inequality; the
sums and their gap; the integral as nested ranges; the mean speed theorem both ways; the odd numbers both ways;
v² = v₀² + 2aΔx; weighted least squares by completing the square; the variance of a sum; the stable roots; Euler's
lag; Richardson. Not checked: the quotations of Galileo 1914, pp. 167–179, and Drake 1990, p. 10 (no copy reached:
OLL 403, Gutenberg 503, archive.org text 401); they match the reviewer's recollection of the Crew translation.

## Left for the next sprint (figures, `tools/book_figures/ch02.py`)

1. Figure 2.3 (`zeno_race`, line 509–510): the label "stage 3, 11.1 s; meeting, 100/9 s" overprints "stage 3"'s own
   label, and "stage 2 ends" runs past the right edge of the inset.
2. Figure 2.5 (`slopes_of_squares`, lines 556, 564): each panel title collides with its vertical axis label
   ("y", "slope").
3. Figure 2.7 (`rectangles`, line 654–666): "speed, m/s" overprints the first panel's title, and the axis label
   "time, s" overprints "left sum …" under every panel.
4. Figure 2.11 (`folio_107v`, line 137): the key "first read 33, ± σ of the scatter" is cut at the right edge.
5. Small: Figure 2.2's label "all eight units: 263 per unit" is crossed by its own chord, and "33" by the dashed
   chord at the origin; Figure 2.1's "bronze ball" sits on the dimension line of "1 cubit"; Figure 2.9's first strip's
   label "4.91 m / 1 × 4.91" spills over the speed line; Figure 2.13's "g cos θ, into the plane" crosses the plane's
   upright edge.
6. Passages about space and time with no figure (STYLE, Voice): Example 2.6, the speedometer (the x-t curve between
   the lines 9t and 11t); v² = v₀² + 2a(x − x₀) (v against x, a parabola on its side); the rival rule dx/dt = κx
   (the trap at x = 0 beside x = ½ a t²); Kater's reversible pendulum (two knife edges, the movable weight).
7. The applet (Figure 2.19) not checked in a browser by the reviewer.
