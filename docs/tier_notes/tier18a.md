# Tier 18a: the expansion's history

## The trigger

Hubble's line, v = H0 d, holds for nearby galaxies (Hubble 1929). A galaxy's distance, read from a standard
candle, against its redshift z is the test of the history. A static Newtonian universe, Tier 5's gravity with
no expansion, has no redshift at all: its galaxies do not recede. A universe of matter alone decelerates, and
its distance-redshift relation is the Einstein–de Sitter curve. Distant type Ia supernovae lie fainter than
that curve predicts (Riess et al. 1998; Perlmutter et al. 1999), which a matter-only, decelerating universe
does not reproduce. Flat ΛCDM with Ω_m = 0.315 puts them farther away. At z = 0.5 the two distance moduli
differ by +0.388 mag, and at z = 1.0 by +0.579 mag (computed in binary64 in engine/tier18a_cosmology/friedmann.py: estimates, as are this lesson's other engine figures unless a range is stated). The
trigger test is tests/test_tier18a_cosmology.py.

## The Friedmann equation

Newton's shell first, for the intuition. Take a shell of radius R(t) around a mass M inside it, with the
matter's density ρ uniform: M = (4π/3) ρ R³. The shell's energy per unit mass is conserved, (1/2) Ṙ² − GM/R = E,
so (Ṙ/R)² = (8πG/3) ρ − 2E/R². Write E = −k c²/2 and the rate H = Ṙ/R: H² = (8πG/3) ρ − k c²/R². The shell's
pull decelerates it: R̈/R = −(4πG/3) ρ.

The general relativistic form, for a homogeneous, isotropic universe (Friedmann 1922; Lemaître 1927), keeps the
same structure. The scale factor a(t) with a(t₀) = 1 gives 1 + z = 1/a, and the rate is H = ȧ/a. Assumption
A18.1 (homogeneous, isotropic FLRW; flat unless stated) fixes the form of the space. Each density scales with
the expansion: matter as a⁻³, radiation as a⁻⁴, curvature as a⁻², and a cosmological constant stays constant.
Dividing by H₀² and writing Ω_i = 8πG ρ_i,₀ / (3H₀²), Ω_k = −k c²/(a₀² H₀²), and Ω_Λ = Λc²/(3H₀²):

  H(z)² = H₀² [Ω_r (1+z)⁴ + Ω_m (1+z)³ + Ω_k (1+z)² + Ω_Λ].

At z = 0 the bracket is one (the Friedmann equation there), so Ω_k = 1 − Ω_r − Ω_m − Ω_Λ. The code states this in
`densities()`: when a density is not given, the universe is flat, and the four densities are checked to sum to one.

The Λ term is not a Newtonian pull of the matter. It is the one piece of the equation the shell does not give, and
the trigger's data are what distinguish it.

## The comoving and luminosity distances

A photon emitted at time t_e travels along a radial null line, so c dt/a is its comoving distance. Since
dt = −dz/((1+z)H), the comoving distance to redshift z is

  D_C(z) = c ∫₀^z dz′ / H(z′).

For flat space (Ω_k = 0) the transverse comoving distance D_M equals D_C; otherwise D_M = (c/H₀) S_k(∫dz/E)
with S_k the sine, the identity or the sinh, per the sign of Ω_k. The luminosity distance is defined by flux:
a source's flux falls as L / (4π d_L²). The photon energies redshift by (1+z), and their arrival rate is
slowed by (1+z), so the flux is smaller by (1+z)² than in a static space: d_L = (1+z) D_M. For flat space,

  d_L(z) = (1+z) c ∫₀^z dz′ / H(z′).

The code evaluates the integral by Gauss–Legendre quadrature (engine/tier18a_cosmology/quadrature.py), five
points per panel and eight panels, with the error |I(16 panels) − I(8 panels)|. For the z values here that error
is below 10⁻¹² in the integral, and the moduli below 10⁻¹⁴ mag.

## The distance modulus

A standard candle with absolute magnitude M seen with apparent magnitude m has m − M = 5 log₁₀(d_L / 10 pc). In
megaparsecs:

  μ = 5 log₁₀(d_L / Mpc) + 25.

The difference μ_ΛCDM − μ_EdS is independent of H₀ (it cancels in the ratio of the luminosity distances), which is
why the trigger's +0.4 mag does not depend on the value of the Hubble constant.

## The age of the universe

With a(t) and dt = −da/(aH), the age is t₀ = ∫₀^∞ dz / ((1+z) H(z)). Substituting a = 1/(1+z), and then a = u²,
gives

  t₀ = (1/H₀) ∫₀¹ 2u³ / sqrt(Ω_r + Ω_m u² + Ω_k u⁴ + Ω_Λ u⁸) du.

The integrand is finite at u = 0, so the quadrature needs no endpoint treatment. The constant 1/H₀ in gigayears
is 977.79 / (H₀ / (km s⁻¹ Mpc⁻¹)), with one megaparsec in metres exact by the IAU definitions
(engine/tier18a_cosmology/units.py).

## The numbers

Planck 2018 (Aghanim et al. 2020, A&A 641, A6; DOI 10.1051/0004-6361/201833910, confirmed by Crossref). Table 2,
column TT,TE,EE+lowE+lensing: H₀ = 67.36 ± 0.54 km s⁻¹ Mpc⁻¹, Ω_m = 0.3153 ± 0.0073, age 13.797 ± 0.023 Gyr (the
same column, read against the header; the often-quoted 13.787 ± 0.020 is the +BAO column). The abstract gives H₀ = 67.4 ± 0.5 and Ω_m = 0.315 ± 0.007.

The engine's age for the abstract's parameters, with Ω_r = 9.1 × 10⁻⁵ (photons and three massless neutrinos at
h = 0.674): t₀ = 13.79 Gyr. The corners of the box H₀ ± 0.5 and Ω_m ± 0.007 give 13.60 to 13.98 Gyr. Planck's
printed age comes from the same parameters, so the match, (13.79 − 13.797)/0.023 ≈ −0.3σ, checks the calculator's
integral against Planck's and tests no physics.

SH0ES (Riess et al. 2022, ApJL 934, L7; DOI 10.3847/2041-8213/ac5c5b, confirmed by Crossref; arXiv:2112.04510,
its baseline: H₀ = 73.04 ± 1.04 km s⁻¹ Mpc⁻¹, confirmed in the text this session).

The Hubble tension, with the uncertainties added in quadrature:

  (73.04 − 67.4) / √(1.04² + 0.5²) = 4.89σ, with the abstract's value; with Table 2's 67.36 ± 0.54, 4.85σ.

Under the convention of docs/DATA.md (A0.40): a comparison agrees if some allowed value lies within 3σ, disagrees
if every allowed value lies beyond 5σ, and is in tension between. At 4.9σ the two figures are in tension, short of
disagreement: the value lies between the two thresholds. Five sigma is the threshold physics asks before it calls a
discovery, and the tension does not reach it. The tension is a statistical statement about two measurements, each
of which carries its own systematic errors.

## Sources

- E. Hubble, 'A relation between distance and radial velocity among extra-galactic nebulae', PNAS 15, 168–173
  (1929), DOI 10.1073/pnas.15.3.168 (checked by Crossref, 2026-10-12).
- A. Friedmann, 'Über die Krümmung des Raumes', Zeitschrift für Physik 10, 377–386 (1922), DOI
  10.1007/BF01332580 (checked by Crossref).
- G. Lemaître, 'Un univers homogène de masse constante et de rayon croissant', Annales de la Société scientifique de
  Bruxelles A47, 49–59 (1927). Not on Crossref. Its English translation, 'A homogeneous universe of constant mass and
  increasing radius accounting for the radial velocity of extra-galactic nebulae', MNRAS 91, 483–490 (1931), DOI
  10.1093/mnras/91.5.483, is checked by Crossref; the 1927 original is cited on that translation's authority.
- A. G. Riess et al., 'Observational evidence from supernovae for an accelerating universe and a cosmological
  constant', AJ 116, 1009–1038 (1998), DOI 10.1086/300499 (checked by Crossref).
- S. Perlmutter et al., 'Measurements of Ω and Λ from 42 high-redshift supernovae', ApJ 517, 565–586 (1999), DOI
  10.1086/307221 (checked by Crossref).
- Planck 2018: N. Aghanim et al., A&A 641, A6 (2020), DOI 10.1051/0004-6361/201833910; arXiv:1807.06209 (text read
  2026-10-12).
- SH0ES: A. G. Riess et al., ApJL 934, L7 (2022), DOI 10.3847/2041-8213/ac5c5b; arXiv:2112.04510 (text read
  2026-10-12).
- D. Valcin, J. L. Bernal, R. Jimenez, L. Verde and B. D. Wandelt, 'Inferring the Age of the Universe with Globular
  Clusters', JCAP 12 (2020) 002, DOI 10.1088/1475-7516/2020/12/002, arXiv:2007.06594 (abstract read 2026-10-12).
- D. Brout et al., 'The Pantheon+ Analysis: Cosmological Constraints', ApJ 938, 110 (2022), DOI
  10.3847/1538-4357/ac8e04, arXiv:2202.04077 (abstract read 2026-10-12).
- Distances: D. W. Hogg, 'Distance measures in cosmology', arXiv:astro-ph/9905116 (1999), the formulas for D_C, D_M
  and d_L. Not checked in this session (unverified).
- The IAU constants: IAU 2012 Resolution B2 and IAU 2015 Resolution B2, as restated in Prsa et al., AJ 152, 41 (2016),
  arXiv:1605.09788 (checked 2026-10-12); the iau.org PDFs returned 404 this session.

## The supernovae: the Pantheon+SH0ES fit

The release's distance table (Scolnic et al. 2022; Brout et al. 2022), retrieved 2026-10-12 from the public
repository, holds 1701 supernovae. The fit keeps the 1590 with zHD above 0.01, where peculiar velocities no longer
dominate the redshift. Each has the distance modulus MU_SH0ES and its diagonal error MU_SH0ES_ERR_DIAG. The
release's full covariance matrix is not read (A18.2), so its correlated systematic errors are absent from the fit.

The absolute magnitude and the Hubble constant enter the observed moduli as one common offset Δ. Marginalising Δ
analytically gives χ² = Σ w r² − (Σ w r)² / Σ w (derived in engine/tier18a_cosmology/fit.py), so the fit does not
depend on the value of H₀ or M.

Flat ΛCDM, Ω_m scanned in steps of 0.05, then 0.005 about the minimum, with a parabola through the three points
at the minimum:

- Ω_m = 0.349, with Δχ² = 1 at 0.330 and 0.368 (σ = 0.019).
- χ²_min = 684.6. The interval's Δχ² = 1 holds 68.3 % for one free parameter, Ω_m, with the offset marginalised.
- The Einstein–de Sitter universe (Ω_m = 1) has χ² = 1336.9, Δχ² = 652.3. It is a point of the flat family, one
  parameter fewer, so Δχ² follows χ² with one degree of freedom: √652.3 = 25.5σ, excluded. The parabola's σ would
  put it at 34σ; so far from the minimum χ² is no parabola, and the Δχ² figure stands.
- The empty universe (Ω_m = Ω_Λ = 0, Milne's open space) has χ² = 721.1, Δχ² = 36.5 against the flat minimum. It is
  outside the flat family, so that Δχ² has no fixed number of degrees of freedom. In the family with Ω_m and Ω_Λ
  both free, whose minimum is χ² = 684.14 near Ω_m = 0.30, Ω_Λ = 0.59 (a grid of steps 0.004 and 0.006), Milne is a
  point two parameters down: Δχ² = 36.9, probability exp(−36.9/2) = 1 × 10⁻⁸, 5.7σ, excluded.
- The 1 590 rows hold 1 473 distinct supernovae; 117 rows repeat a supernova seen by a second survey. The diagonal
  errors count each row as independent, which narrows σ (A18.2).
- The published value (Brout et al. 2022, arXiv:2202.04077, abstract, read 2026-10-12): Ω_m = 0.334 ± 0.018 from
  SNe Ia alone, flat ΛCDM. Both fits use the same supernovae, so the difference, +0.015, is no test and has no σ of
  its own: it is what the published fit's covariance and its treatment of repeated supernovae change, 0.8 of either
  fit's σ. This sprint does not compute the covariance's share.
- χ²/dof = 0.43 with the diagonal errors. It is not a goodness-of-fit claim: the release's covariance changes the
  error budget, and the fit does not use it.

## The calculator presets

Three presets set the calculator's figures beside a run. Each world is a Hubble flow: free galaxies, each moving at H₀
times its distance under no force, which the scene integrates exactly. The scene holds no term that changes with
distance, so the acceleration itself is in the calculator's models and not in the picture.

[The supernovae's Hubble diagram: the residuals against three models](preset:SUPERNOVAE_ACCELERATE) makes the trigger's
test quantitative. The reader sees the 1 590 Pantheon+SH0ES residuals binned in redshift, after the common offset is
removed. Einstein–de Sitter's residuals climb smoothly from −0.14 to +0.51 mag, a curve that flat ΛCDM removes: every
flat ΛCDM bin lies within 1.6 σ. Milne's empty universe is within 0.04 mag up to z = 1.5 and lies 0.26 mag off above it,
on seven supernovae. The fitted Ω_m is 0.349, with the interval 0.330 to 0.368, and the matter-only universe lies
Δχ² = 652 from the minimum. This matters because the decelerating universe is excluded by the data themselves: no value
Einstein–de Sitter has no free parameter of shape, and the offset, its one free number, cannot bend its curve.

[The age of the universe for Planck's parameters, Einstein–de Sitter and SH0ES's H₀](preset:AGE_OF_THE_UNIVERSE) sets the
age each H₀ implies, with σ propagated from the H₀ and Ω_m. Planck's parameters give 13.795 ± 0.142 Gyr (Planck prints
13.797 ± 0.023, narrower for its H₀–Ω_m correlation); SH0ES's H₀ with Planck's Ω_m gives 12.722 ± 0.199 Gyr; Einstein–de
Sitter gives 9.677 Gyr at Planck's H₀ and 8.925 Gyr at SH0ES's. Planck's age and the SH0ES-H₀ age are both outputs of
flat ΛCDM, so neither measures the other: their ratio is the ratio of the H₀, the tension restated. The measurement is
the oldest globular clusters' age of the universe, 13.5 (+0.16 −0.14 stat., ± 0.5 sys.) Gyr (Valcin et al. 2020), which
needs no cosmological model; with σ = 0.522 Gyr both ΛCDM ages agree (0.57σ and 1.49σ) and the matter-only ages fall
7.32σ and 8.76σ short. This matters because a matter-only universe at either measured H₀ is younger than its oldest
stars.

[The Hubble tension: Planck's H₀ and SH0ES's H₀ in σ](preset:HUBBLE_TENSION) takes the difference 73.04 − 67.36 = 5.68
km s⁻¹ Mpc⁻¹ and divides it by the two uncertainties in quadrature, 1.17. The result is 4.85 σ, in tension, short of
five. The two H₀ measure different things: Planck's is inferred from the acoustic scale of the microwave background under
flat ΛCDM, SH0ES's from nearby distances, Cepheids calibrating supernovae, with the model entering only through a low-redshift
series of the distance law. This matters because the
difference is a test of the flat ΛCDM model at the level of its Hubble constant, and the result does not yet decide it.

## An expanding scene

The three presets are calculators: their scenes hold free galaxies in the empty universe's flow, and every figure of
the expansion's history comes from the integrals. docs/plans/worlds.md, section 6, asks that a preset be
a world first. The world version is built: comoving galaxies in the Scene, placed by comoving coordinates and moved by a
scale factor a(t) that the scene integrates from the Friedmann equation, so that the run itself decelerates in
Einstein–de Sitter and accelerates in flat ΛCDM, and a light ray crossing the scene accumulates the redshift and the
luminosity distance that the calculator now gives as integrals.

The world version runs in the Scene: [the expanding universe, a grid of comoving galaxies seen from one corner, from z = 3 to today](preset:EXPANDING_UNIVERSE). The reader sees the grid grow from 62.5 Mpc between neighbours at z = 3 to 250 Mpc today, with the readings beside it: each galaxy's proper distance, its recession speed H d, and the travel time of the light it emits. The run marks the turn from deceleration to acceleration as an event, at z = 0.631 and 7.70 Gyr after the big bang, where the recession speed of the far galaxy is least (62 770 km/s). Each galaxy is a body on a prescribed path, a(t) times its comoving position, so the sandbox draws it.

The family of universes in the same grid, each a preset: [Einstein–de Sitter, the matter-only universe that decelerates for ever](preset:EXPANDING_EINSTEIN_DE_SITTER), [Omega_Lambda = 0.5, where the turn comes at z = 0.26](preset:EXPANDING_LAMBDA_HALF), and [Omega_Lambda = 0.9, where it comes at z = 1.62](preset:EXPANDING_LAMBDA_NINETY). Each runs from z = 3 to today on the same clock, and the figures are read from its run.
