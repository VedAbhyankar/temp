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

## The second half (Sections F.7 to F.11), written 2026-10-23

### Sources read

| Claim | Source | Locus | How read |
|---|---|---|---|
| "so kann man sich die Frage vorlegen, welche Bedingungen erforderlich sind, damit der eine in den andern transformirt werden könne"; the byline "in Zürich" | `christoffel1869transformation` | § 1, p. 46 | Internet Archive scan of Crelle vol. 70 (sim_journal-fuer-die-reine-und-angewandte-mathematik_1869_70), its text layer, 2026-10-23 |
| "Diesen Ausdruck bezeichne ich von hier ab durch (gkhi)" | as above | p. 54 | As above; the text layer prints "(gkki)", the symbol read as (gkhi) from the formulae (16.) that follow |
| The four formulae (16.): (gkih) = −(gkhi), (kghi) = −(gkhi), (higk) = (gkhi), (gkhi) + (ghik) + (gikh) = 0 | as above | pp. 54–55 | As above; the third is garbled in the text layer, read from its first form "(ihkg) = (gkhi)" |
| The count: pairs m = n(n − 1)/2, m(m + 1)/2 symbols, less one per group of four different numbers | as above | p. 55 | As above; the final formula illegible, derived in the text |
| "the expression contains ½ n (n + 1) coefficients …"; "the square root of an always positive integral homogeneous function of the second order" | `riemann1873hypotheses` | Part II, § 1 | D. R. Wilkins's transcription of Clifford's translation (maths.tcd.ie), 2026-10-23 |
| "Multiplied by −¾ it becomes equal to the quantity which Privy Councillor Gauss has called the total curvature of a surface"; "provided there be no identical relations among these values" | `riemann1873hypotheses` | Part II, § 2 | As above |
| "das Krümmungsmass einer Fläche" | `riemann1867hypothesen` | Part II, § 2 | Wilkins's transcription of the German (its "ganannt" a transcription slip, left outside the quotation) |
| "Now it seems that the empirical notions … cease to be valid for the infinitely small" | `riemann1873hypotheses` | Part III, § 3 | As above |
| The Earth's G M and mean radius | `EARTH_GM`, `EARTH_RADIUS` | `engine/tier5_gravitation/units.py` | Through the engine's constants |

### Derived or computed in the text

| Claim | How |
|---|---|
| Gauss's formula, the tangential coefficients as the Christoffel symbols, Weingarten's equation, the normal map's area ratio det(h)/det(g), the extreme radii's product, Gauss's equation R_likj = h_ij h_kl − h_ik h_jl, K = R_1212/det g | Derived; checked by `intf.egregium_table` on z = sin x sin y (three routes, worst gap 3.5 × 10⁻⁸) and `intf.egregium_figure` |
| The antisymmetry in the first pair (from transport keeping g), the cyclic identity, the pair exchange (C(a;bcd) − C(b;cda) − C(c;dab) + C(d;abc) = 2(R_abcd − R_cdab), checked by a symbolic enumeration), the count n²(n² − 1)/12 | Derived; `intf.riemann_symmetries` |
| Ricci tensor and scalar, symmetric; on a surface R_jl = K g_jl, R = 2K | Derived; `intf.sphere_ricci_scalar` |
| The covariant derivative, the change of the symbols, normal coordinates (by polarisation), the second Bianchi identity, its contraction ∇_k G^k_n = 0 | Derived; `intf.bianchi_table`, `intf.bianchi_figure` (δ² to 2 × 10⁻⁷, then rounding) |
| Geodesic deviation from the commutator of covariant derivatives; the weak-field limit with its errors Φ/c² and (v/c)²; R^i_tjt = ∂_i∂_jΦ; Chapter 7's tide; the Schwarzschild R^r_trt = −f r_s/r³, R^θ_tθt = f r_s/(2r³), Ricci zero; the finite tide at r_s | Derived; `intf.schwarzschild_tide`, `intf.earth_tide` |
| The linear tide's model error (1 + ξ/2r)/(1 + ξ/r)² − 1 and the binary64 subtraction's floor | `intf.pair_table`, `intf.tide_figure` |
| Riemann's −¾ from the Jacobi field √G = r − Kr³/6 | Derived; `intf.riemann_quotient` on the sphere (1 − (2/15)r²) |

No passage of the second half is implemented in the simulation: the engine has no curvature tensor, so the second
half carries no "In the simulation" block.

### To read

- Riemann's lecture: the date it was given, and the Abhandlungen's pages; the text gives neither.
- Christoffel 1869: the defining formula (14.) of (gkhi) and so its sign; the paper's last page (the reference gives
  only the first). A clean scan (GDZ Göttingen) would settle both.
- Bianchi's paper on the identity: unread; the text names the identity only.
- Gauss's lemma: set as a problem; the text uses it with the proof left to the reader.

## Untraced, for the second half (as left by the first)

- Christoffel's paper (1869) and Riemann's lecture (1854): read for the second half; see above.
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
