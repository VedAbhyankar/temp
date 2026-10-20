# Starlight at the Sun's limb

A ray of light that passes the Sun at its radius, R_sun = 6.957 × 10^8 m, is bent. Two
calculations give two values, and the 1919 eclipse and VLBI measure which one the sky shows.

- Soldner's Newtonian value, 2GM/(c² b), 0.8756 arcseconds. Newton's law applied to a particle
  moving at c; the ray is treated as a massive body.
- The null orbit of the Schwarzschild metric, 4GM/(c² b) to first order, 1.7512 arcseconds. The
  ray's path obeys d²u/dφ² + u = 3GM u²/c², with u = 1/r. The engine integrates it by the Runge–Kutta
  step of Tier 15b, in v = b u, which keeps the numbers of order one.

The second-order term, (15π/4)(GM/c²b)², is 1.1 × 10⁻⁵ arcseconds: far below the others, and not
what the 1919 plates could see. The integrator's error, by step doubling, is 2 × 10⁻⁸ arcseconds,
an estimate labelled as such.

## The measurements, in standard uncertainties

- Sobral, 1919: 1.98 arcseconds with a probable error of 0.12, a standard uncertainty of 0.12/0.6745 = 0.178 (Dyson, Eddington and Davidson, p. 331). The run is 1.3σ below it; Soldner is 6.2σ below.
- Príncipe, 1919: 1.61 arcseconds with a probable error of 0.30, a standard uncertainty of 0.445. The run is 0.3σ above it; Soldner is 1.7σ below. This
  plate alone does not exclude Soldner at 3σ.
- VLBI, γ = 0.99983 ± 0.00045 (Shapiro, Davis, Lebach and Gregory 2004, Phys. Rev. Lett. 92, 121101, the
  abstract's "estimated standard error"; the paper's text was not read). VLBI measures γ, the factor in (1 + γ)/2 × 4GM/(c² b), so the run goes beside it
  through its own γ: 2(δ − δ₂)/δ₁ − 1 = 1 − 2.9 × 10⁻¹⁰ (an estimate computed in floats), with δ₁ and δ₂ the first- and second-order terms
  at the same radius. The run is 0.4σ above; Soldner's γ is 0, 2222σ below. The same comparison as
  a deflection at R_sun: (1 + γ)/2 × 1.751190 + 0.000011 = 1.75105 ± 0.00039 arcseconds, and the
  run's 1.75120 is 0.4σ above it.

The 1919 figures are as the brief quotes them, unverified in the paper's text (the DOI, volume and
pages are checked).

Both theories' values sit beside each measurement in the preset's evidence. Agreement is within
3σ, disagreement beyond 5σ (A0.40).
