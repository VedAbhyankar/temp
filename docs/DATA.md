# Measured data

Every tier's trigger, and every law a lesson earns, is set against what nature was measured to do wherever a
measurement exists: Galileo's inclined planes, Newton's pendulum collisions, Kepler's planets, Le Verrier's Mercury,
Lummer and Pringsheim's black body, Millikan's photoelectric stopping voltages. A preset shows each theory's
prediction beside the measurement, and the tier that fails it is the next tier's reason to exist.

## The convention (A0.40)

- A measured figure keeps its source and its uncertainty. `simulation.data.measured(label, value, uncertainty,
  dimension, source)` takes the figures as the source prints them, as decimal text. The uncertainty is a standard
  uncertainty, one standard deviation. A probable error, which nineteenth-century sources give, is converted:
  σ = PE / 0.6745. A stated maximum, a bound a the source says its error stays within (Wong's 200 ppm on the
  speed of sound in air), is read as a rectangular distribution: σ = a/√3 (JCGM 100:2008, §4.3.7),
  `kind="maximum"`.
- Its range spans 3σ either side (`Measurement.range`), for use where a figure enters a scene.
- A comparison is statistical. `simulation.data.compare(theory, prediction, measurement)` sets a theory's
  prediction, a proven range, beside a measurement. It gives the separation in σ at the nominal values, and the
  least separation the prediction's range allows. The verdict:
  - agrees: some value the prediction allows lies within 3σ;
  - disagrees: every value it allows lies beyond 5σ, the threshold physics asks before it calls a discovery;
  - in tension: between.

  A measurement proves no range, so each verdict is labelled statistical; the engine's own ranges stay proven.
- A figure with no uncertainty is a definition (the speed of light, the standard g) and enters through
  `decimal()`.
- A measured figure printed without an uncertainty has an unknown σ. The digits a source prints are no
  measure of its precision: under `quoted()`, half a unit of the last digit, Boyle's own 1662 table disagrees with
  Boyle's law at 7 to 8σ (found by the Tier 12 plan). In order of preference, its σ comes from:
  1. the source's own statement of its precision, elsewhere in the text, or its instrument's resolution, cited;
  2. the scatter of repeated readings of the same quantity, their standard deviation;
  3. the scatter of a table's readings about a model, the residuals' standard deviation with n − p degrees of
     freedom, labelled *estimated from scatter*. A σ found this way cannot test the model it was fitted to, which
     is circular: such a table is judged by the pattern of its residuals (a trend, against random scatter), and
     compared only with a different model. `simulation.data.scatter_estimated(labels, values, dimension, model,
     predictions, fitted, source)` makes the table's measurements: the residuals are logarithmic,
     r = ln(value/prediction), so σ is a share of each value, and each measurement's `basis` reads
     "scatter about <model>".

  Without any of these, a comparison with the figure is undecided: `simulation.data.stated(label,
  value, dimension, source)` holds it, its σ None, its basis "unknown", and `compare` gives the verdict "undecided".
  `quoted()` stays for a figure whose source states that its digits are its precision.
- An upper limit is a measured bound on a size: Cavendish's exponent within 1/50 of 2, a photon's mass below
  10⁻¹⁸ eV. `simulation.data.upper_limit(label, value, confidence, dimension, source)` holds it, with the
  confidence its source states ("" where it states none). A prediction beside it is allowed when some value the
  prediction allows lies at or below the bound, and excluded when every value lies above it; the separation
  reads |prediction| over the bound.

## A model's own error (2026-10-12, owner item 72)

A theory truncated at some order (leading order, tree level, a series cut after k terms, a fitted model with its
scatter) carries its model error beside its numerical range, as a labelled standard uncertainty:

- where the next term is computed, the model error is the size of the first omitted term;
- where it is not, a labelled estimate of its size taken from a cited source; the residual being judged is excluded as a source;
- for a fitted model, the residual standard deviation of its fit (Tier 14e).

A comparison with data combines the model error and the measured σ in quadrature, under the convention above. A
truncated theory is refused only where its expansion breaks down: where successive terms stop decreasing in size, the
check citing the assumption that states the expansion. A fixed percentage threshold is never the refusal rule.

## Provenance: no figure without its source

- Each dataset is a module in `simulation/datasets/`, registered in `simulation/datasets/__init__.py`.
- Each figure's `Source` gives the full citation (authors, title, journal or book, year) and the table, page or
  file within it; a URL where the data can be downloaded. Data downloaded whole (an ephemeris, a spectrum) is
  saved under `simulation/datasets/files/` beside a note of where and when it was retrieved.
- Figures are copied as the source prints them, units and all, and converted in code, where the conversion can be
  read and checked.
- A number that cannot be traced to a source is left out, and the gap is said in the notes. A figure is never
  estimated, rounded to taste or filled in.
- A removed row says why it went. The Millennium Bridge's critical crowd of about 165 walkers (D9.14) is in no
  traced source: it is absent from the text and tables of Dallard et al. (2001), from Strogatz et al. (2005) with its
  Supplementary Information, and from Belykh et al. (2021), as read on 2026-10-08 (Dallard's figures were not read).
  It is out of `simulation/datasets/oscillators.py`, and no comparison used it; the gap is in
  `docs/sources/TO_READ.md`.
- Where sources disagree (Le Verrier's 1859 figure for Mercury beside Newcomb's of 1882 and Clemence's of 1947),
  each is its own measurement, and the lesson tells the story of the disagreement.

## Reference flows without a dataset module: the lid-driven cavity (13a.2.2)

- Source: Ghia, U., Ghia, K. N. and Shin, C. T. (1982), "High-Re solutions for incompressible flow using the
  Navier-Stokes equations and a multigrid method", Journal of Computational Physics 48, 387-411, DOI
  10.1016/0021-9991(82)90058-4 (Crossref record confirmed on 2026-10-12, title, journal, volume and pages).
- Table I, Re = 100: u along the vertical centreline x = 1/2 at 17 points of y. The minimum u = -0.21090 at
  y = 0.4531 is recorded from memory of that table. The paper was not opened, so the value is UNVERIFIED and has
  no uncertainty stated by the source; it is not a dataset module, and no comparison may cite it as traced until
  the table is read. The test `tests/test_tier13a_cavity.py` uses it with the tolerance stated in that test.
- The comparison's own uncertainty is the grid's: the walled code at N = 16, 24 and 32 gives minima of -0.1754,
  -0.1868 and -0.1927 (A13a.2.2, measured), the relative differences from Ghia 16.9 %, 11.4 % and 8.6 %.
  Richardson's extrapolation of the three gives the observed order 0.872 and the limit -0.2137, with the labelled
  error estimate 0.0030 (the spread from the limit at order one, -0.2107); the gap to Ghia's -0.21090 is 0.0028.
  The value is u at the table's place y = 0.4531; the profile's minimum can lie a little below it (`docs/tier_notes/tier13a.md`).

## In a preset

A preset's `evidence` is a function of its scene giving `(theory, prediction, measurement)` rows;
`readings.evidence(scene, preset)` reads them as plain rows for the sandbox, each with its verdict. Several theories
may be set beside one measurement: Newton's and Einstein's predictions of Mercury's perihelion, each with its range.

## Tier 17d: the electroweak figures

`simulation/datasets/electroweak.py` holds the figures the standard model's calculators are set beside, each with its
source and standard uncertainty. LEP Z-pole results (Physics Reports 427, 257 (2006), arXiv:hep-ex/0509008; the
journal reference is marked unverified in the arXiv text): Γ_Z = 2495.2 ± 2.3 MeV (abstract), Γ_inv = 499.0 ± 1.5 MeV
and Γ_ℓℓ = 83.985 ± 0.086 MeV (Table 7.1), R_inv = 5.943 ± 0.016 (eq. 7.7), N_ν = 2.9840 ± 0.0082 (eq. 7.8),
sin²θ_eff = 0.23153 ± 0.00016 (eq. 7.11), and the Standard Model's Γ_inv of 501.7 MeV as a statement with no
uncertainty printed (Table 7.1). Particle Data Group, Review of Particle Physics (rev. May 2026): the Standard
Model's Γ_Z = 2494.56 ± 0.73 MeV (Table 10.4), m_W = 80.3625 ± 0.0077 GeV without CDF (eq. 10.33), α_s(m_Z) =
0.1177 ± 0.0009 (eq. 10.41). PDG 2024, section 10.2: α(m_Z)⁻¹ = 127.930 ± 0.008. CDF Collaboration, Science 376, 170
(2022): m_W = 80.4335 ± 0.0094 GeV. The ratio method's N_ν = 2.9877 ± 0.0080 is derived in code from R_inv over the
tree ratio (preset COUNTING_NEUTRINOS) and is not printed by LEP.
