# Research dossier: Interlude F, Curvature

The first half (Sections F.1 to F.6: the metric, geodesics and the Christoffel symbols, a geodesic in steps, the
Riemann tensor by transport round a loop, a curvature from differences, Gauss's measure and his triangle), written
2026-10-23. The mathematics is derived in the text; every number is computed as the book is built by
`tools/book_figures/intf.py`, which checks each differenced quantity against the closed form the text derives, and
by `tools/book_figures/ch26.py` for the preset's run. The engine's code read on main: `engine/tier15b_geodesics/`
(`orbit.py`, `perihelion.py`) and `simulation/presets/tier15b.py`.

## Sources read

| Claim | Source | Locus | How read |
|---|---|---|---|
| "the greatest of the triangles which we have measured in recent years"; Hohehagen, Brocken, Inselberg; the excess 14″.85348; the reductions −4″.95113, −4″.95104, −4″.95131; "the difference can always be regarded as insensible" | `gauss1902general` | Art. 28, p. 43 | Project Gutenberg ebook 36856, its TeX transcription (the printed pages from its page markers), 2026-10-23 |
| The sides "about 107, 85, 69 kilometers … according to Wangerin" | `gauss1902general` | translators' note to Art. 28, p. 77 | As above |
| Legendre's theorem: the angles reduced by a third of the excess | `gauss1902general` | Art. 27, p. 42, and the translators' note to it, p. 77 | As above (Legendre's own text unread) |
| "the general expression for the linear element"; E, F, G; the theorem "If a curved surface is developed upon any other surface whatever, the measure of curvature in each point remains unchanged" | `gauss1902general` | Art. 12, p. 20 | As above |
| "a total or integral curvature …"; "the ratio of the infinitely small areas …" | `gauss1902general` | Art. 6, pp. 9–10 | As above |
| The angle-excess theorem, "if the whole surface of the sphere is set equal to 720 degrees" | `gauss1902general` | Art. 20, p. 30 | As above |
| "a fraction whose numerator is unity and whose denominator is the product of the extreme radii of curvature" | `gauss1902general` | Gauss's abstract (Göttingische gelehrte Anzeigen No. 177, 1827), p. 47 | As above |
| The ellipsoid's a and 1/f | `petit2010iers` | Table 1.1 | Through the record `EARTH_SHAPE` (`simulation/datasets/earth_shape.py`) |

## Derived or computed in the text

| Claim | How |
|---|---|
| Polarisation, the transformation of g, polar coordinates, the sphere's metric | Derived |
| The geodesic equation and the Christoffel symbols from Λ = ½ g ẋ ẋ; Λ conserved; the length's and Λ's stationary curves the same | Derived |
| The sphere's symbols, R^θ_φθφ = sin²θ, K = 1/R²; the Schwarzschild Γ^t_tr and the conserved (1 − r_s/r) ṫ | Derived; checked by `intf.sphere_symbols_check`, `sphere_curvature`, `schwarzschild_symbol_check` |
| Parallel transport keeps g(V, W); the change round a small parallelogram, −ε² R V a b | Derived to second order in ε |
| The turn 2π(1 − cos θ₀) round a circle of latitude | Derived; checked by `intf.transport_round_latitude` |
| The great circle's closing arc against the number of RK4 steps; K − 1 against the difference step | `intf.closure_table`, `intf.curvature_table` |
| The triangle's excess from its sides: Heron's area within ± 0.5 km a side (an estimate: half the last printed digit), K between the ellipsoid's extremes, a relative allowance K(a² + b² + c²) for the plane-to-geodesic area (an estimate of the omitted term's order) | `intf.triangle_excess_range` |
| The Mercury run: the advance and its step-doubling estimate plus the twin's floor | `ch26.century_run`, the preset MERCURY_PERIHELION's `_advances` |

## Untraced, for the second half

- Christoffel's paper (1869) and Riemann's lecture (1854): unread; the text names them and gives neither date nor
  content.
- Gauss's survey of Hanover, its dates and instruments: no source read; the text says only what Art. 28 says.
- The Latin original of the *Disquisitiones* (Werke vol. 4): unread; the name *theorema egregium* is given as the
  customary name; Gauss's Latin wording is unread.
- The proof that Gauss's extrinsic measure equals the intrinsic K of the Riemann tensor on every surface (Gauss's
  Arts. 7 to 11): owed to the second half.
- The antisymmetry of R in its first two indices and the count of its independent components on a surface: stated
  in passing for the surface; the proof owed to the second half.
- Wangerin's edition, whose side lengths the translators quote: unread.
- For the second half: the weak-field limit as the Newtonian potential, the tidal tensor as R^i_tjt, the horizon's
  curvature (Kretschmann invariant) against its coordinate singularity, Interlude F's problems.
