# Research dossier: Interlude B, Truncation, rounding and the declared error

The interlude is mathematics and the engine's own numbers; its sources are the standard texts it cites. Numbers
computed on 2026-10-06 by `tools/book_figures/ch08.py` and the applets in `docs/book/applets/ch08.js`.

| Claim | Source | How obtained |
|---|---|---|
| Quotient errors 0.0607 m/s² at 1 m, 6.67 × 10⁻⁶ at 10⁻⁴ m, 1.32 × 10⁻⁸ at 10⁻⁷ m (the least), 5.55 × 10⁻⁷ at 10⁻¹⁰ m, 0.0431 at 10⁻¹⁴ m, 0.66743 at 10⁻¹⁶ m | The engine | `ch08.quotient_rows`, `ch08.best_step`, in the engine's Quantity arithmetic |
| h* ≈ 1.5 × 10⁻⁷ m and E* ≈ 2 × 10⁻⁸ m/s² from equation IB.4 | Arithmetic | Worked by hand from u = 2⁻⁵³, \|φ\| = 6.6743 J/kg |
| The spacing of binary64 at 10, 1.8 × 10⁻¹⁵ | Python | `math.ulp(10.0)` |
| Local errors of the three methods; the global bound; the extrapolated value; the wrong-order ratio; the stability matrices and the limit ω h ≤ 2 | Derivation | In the text; the matrices checked against the methods' formulas in `engine/tier5_gravitation/integrators.py` |
| Global error and the variational equation | `hairer1993solving` | sec. I.14 and II.3, as Tier 5's notes cite them; not reread |
| Mean value form and interval methods for differential equations | `moore2009introduction` | sec. 6.4, as Tier 5's notes cite it; not reread |
| Higham's γ_n | `higham2002accuracy` | lemma 3.1, as Tier 5's notes cite it |
| Richardson's deferred approach | `richardson1927deferred`; `richardson1911approximate` | The 1911 paper read 2026-10-07 (§1.2, pp. 310–311: extrapolation to h = 0 on the supposition that the error has the form h²f₂ + h⁴f₄ + …; see dossier 08); the 1927 paper: only the abstract, so the pages on the extrapolation stay **untraced**, in TO_READ |
| The applet: symplectic Euler's estimate 1.51 times the miss; forward Euler at 400 steps for 10 periods, energy change 0.477, estimate 1.283 times the miss | The applet | Run headless under Node with the ported arithmetic |
| The satellite's ω h = 0.063 | Arithmetic | 2π × 60 s / 6000 s |
