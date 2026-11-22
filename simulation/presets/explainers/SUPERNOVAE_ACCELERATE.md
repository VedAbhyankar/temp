### The question

Type Ia supernovae at high redshift are fainter than a universe of matter alone predicts (Riess et al. 1998; Perlmutter et al. 1999). Which model fits the Pantheon+SH0ES distances (Scolnic et al. 2022; Brout et al. 2022), and how far from the data do the other two lie? The matter-only universe is Einstein–de Sitter (Ω_m = 1). Milne's universe is empty and open (Ω_m = Ω_Λ = 0). The third is flat ΛCDM, with a cosmological constant and its Ω_m fitted.

### The calculator's answer

The calculator works in four steps, in this order.

1. Each model's distance modulus at each supernova's redshift: μ = 5 log₁₀(d_L/Mpc) + 25, with d_L = (1 + z) (c/H₀) ∫₀^z dz′/E(z′), the integral by Gauss–Legendre quadrature, and E(z)² = Ω_m (1 + z)³ + Ω_k (1 + z)² + Ω_Λ (physics/cosmology/expansion/friedmann.py).
2. The residuals r_i = μ_i − μ_model,i. The absolute magnitude and H₀ enter the observed moduli as one common offset Δ. Assumption A18.2 takes the errors as diagonal. Marginalising Δ gives χ² = Σ w r² − (Σ w r)²/Σ w, with w = 1/σ², so H₀ does not enter the fit (physics/cosmology/expansion/fit.py).
3. The scan of flat ΛCDM over Ω_m, in steps of 0.05, then of 0.005 about the minimum, and a parabola through the fine minimum and its two neighbours. Its curvature gives the one-sigma half-width, where Δχ² = 1.
4. The same χ² for Einstein–de Sitter and for Milne's universe, each set against the fitted minimum.

The table holds 1 590 supernovae with z above 0.01. The fitted Ω_m is 0.3493, with a one-sigma interval from 0.3303 to 0.3683, so σ = 0.0190. The minimum is χ² = 684.60. Einstein–de Sitter has Δχ² = 652.3 and Milne's universe has Δχ² = 36.5, each against the flat minimum.

Each Δχ² means something different:

- The interval: one free parameter, Ω_m, with the offset marginalised. Δχ² = 1 about the minimum holds 68.3 % of the probability, so σ = 0.019.
- Einstein–de Sitter is Ω_m = 1, a point of the flat family. Nested models differing by one parameter have Δχ² distributed as χ² with one degree of freedom, so Δχ² = 652.3 is √652.3 = 25.5 σ.
- Milne's universe (Ω_m = Ω_Λ = 0, Ω_k = 1) is not in the flat family, so its 36.5 against the flat minimum has no fixed number of degrees of freedom. It is a point of the family with free Ω_m and Ω_Λ, whose minimum is χ² = 684.14 near Ω_m = 0.30, Ω_Λ = 0.59. Against that minimum Milne's Δχ² is 36.9 with two degrees of freedom: a probability of exp(−36.9/2) = 1 × 10⁻⁸, or 5.7 σ. Both are excluded.

These figures carry A18.2: 1 590 rows hold 1 473 distinct supernovae, the other 117 rows being the same supernova seen by a second survey, and diagonal errors count each row as independent.

### In the scene

Three galaxies lie on one line, at 50, 500 and 2 000 Mpc from us. Each moves away at H₀ times its distance, with H₀ = 67.36 km/s/Mpc (Planck 2018), and no force acts on any of them. The run lasts one Hubble time, 1/H₀ = 14.5 Gyr, in 400 steps. A free galaxy moves in a straight line, so the run is exact at any step. The far host goes from 2 000 Mpc to 4 000 Mpc: a doubling, which is the empty universe's x(t) = x₀ (1 + H₀ t). The scene has no term that changes with distance, so it does not show the acceleration of flat ΛCDM. The calculator's three models carry that difference.

### What it shows

The residuals, binned in redshift after the common offset is removed, in magnitudes with their standard errors (1/√Σw in each bin). Positive means the supernovae are fainter than the model says.

| redshift bin | count | Einstein–de Sitter | Milne | flat ΛCDM, fitted Ω_m |
|---|---|---|---|---|
| 0.01 to 0.1 | 630 | −0.136 ± 0.009 | −0.034 ± 0.009 | +0.002 ± 0.009 |
| 0.1 to 0.2 | 207 | −0.033 ± 0.012 | +0.002 ± 0.012 | −0.005 ± 0.012 |
| 0.2 to 0.4 | 445 | +0.069 ± 0.009 | +0.032 ± 0.009 | +0.002 ± 0.009 |
| 0.4 to 0.8 | 278 | +0.196 ± 0.013 | +0.019 ± 0.013 | −0.009 ± 0.013 |
| 0.8 to 1.5 | 23 | +0.487 ± 0.062 | +0.011 ± 0.062 | +0.100 ± 0.062 |
| 1.5 to 2.3 | 7 | +0.509 ± 0.116 | −0.261 ± 0.116 | +0.019 ± 0.116 |

Einstein–de Sitter's residuals run smoothly from −0.14 to +0.51 mag, a curve: it is the decelerating universe's shortfall in brightness at each redshift. The flat ΛCDM residuals lie within 1.6 σ in every bin. Milne's residuals stay within 0.04 mag up to z = 1.5, but lie 0.26 mag off above z = 1.5, where seven supernovae are too few to decide.

The evidence rows compare the flat family's members with the fit's Ω_m = 0.349 ± 0.019. Einstein–de Sitter's Ω_m = 1 lies 34 σ away on the parabola's width and disagrees; its Δχ² of 652.3 gives 25.5 σ, the right figure so far from the minimum, where χ² is no longer a parabola. Flat ΛCDM at Planck's Ω_m = 0.3153 lies 1.79 σ away and agrees, or 1.67 σ with Planck's own ± 0.0073 added in quadrature. Milne's universe has no row: Ω_m = 0 in the flat family is de Sitter's universe (Ω_Λ = 1), not Milne's.

The fit is the diagonal-error fit. The published Pantheon+ value from SNe Ia alone is Ω_m = 0.334 ± 0.018 (Brout et al. 2022). The two fits use the same supernovae, so their difference, +0.015, is no test of either and has no σ of its own: it is the effect of what the published fit has and this one does not, the release's covariance with its correlated systematic errors and the correlation of the 117 repeated supernovae (A18.2). It is 0.8 of either fit's σ. This sprint does not compute the covariance's share.

### Try

The fit does not depend on H₀: the common offset absorbs it, so the χ² and the fitted Ω_m are the same at H₀ = 67.36 or 73.04. The scale of the interval, σ = 0.019, depends on the errors used, and changing the errors is the one change that moves it.

### Build it yourself

    scene.set_axes(2)
    scene.set_step_size(Quantity(1 / (400 * H0), SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(False)
    scene.add_body("Far host", x=Vector2(Quantity(2000 * MEGAPARSEC_M, METRE), Quantity(0.0, METRE)),
                   v=Vector2(Quantity(H0 * 2000 * MEGAPARSEC_M, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
                   mass=Quantity(1.0, KILOGRAM))
    scene.stop_at_time(Quantity(1 / H0, SECOND))

### Sources

- Riess et al., AJ 116, 1009 (1998), DOI 10.1086/300499; Perlmutter et al., ApJ 517, 565 (1999), DOI 10.1086/307221.
- Scolnic et al., ApJ 938, 113 (2022), DOI 10.3847/1538-4357/ac8b7a; Brout et al., ApJ 938, 110 (2022), DOI 10.3847/1538-4357/ac8e04 (the release); Brout et al., arXiv:2202.04077 (the published Ω_m).
- Planck 2018: Aghanim et al., A&A 641, A6 (2020), DOI 10.1051/0004-6361/201833910.
