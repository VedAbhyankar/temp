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

## In a preset

A preset's `evidence` is a function of its scene giving `(theory, prediction, measurement)` rows;
`readings.evidence(scene, preset)` reads them as plain rows for the sandbox, each with its verdict. Several theories
may be set beside one measurement: Newton's and Einstein's predictions of Mercury's perihelion, each with its range.

## Cosmology (Tier 18a)

The figures the expansion's history is fitted to, as their sources print them, with their standard uncertainties.
They enter the presets SUPERNOVAE_ACCELERATE, AGE_OF_THE_UNIVERSE and HUBBLE_TENSION.

- Planck 2018, base ΛCDM, the abstract: H0 = (67.4 ± 0.5) km s⁻¹ Mpc⁻¹, Ωm = 0.315 ± 0.007. Aghanim et al., A&A
  641, A6 (2020), DOI 10.1051/0004-6361/201833910, arXiv:1807.06209. Confirmed by Crossref (title, journal, volume,
  article number, 2020) and read in the arXiv text on 2026-10-12. Table 2 (TT,TE,EE+lowE+lensing): H0 = 67.36 ± 0.54,
  Ωm = 0.3153 ± 0.0073, and age 13.787 ± 0.020 Gyr. The column of the age row was not checked against the table header.
- SH0ES, Riess et al., ApJL 934, L7 (2022), DOI 10.3847/2041-8213/ac5c5b: H0 = 73.04 ± 1.04 km s⁻¹ Mpc⁻¹. The
  journal entry is confirmed by Crossref; the value was read in the arXiv text, arXiv:2112.04510, on 2026-10-12.
- The Hubble tension, with the abstract's Planck value and the SH0ES value: (73.04 − 67.4)/√(1.04² + 0.5²) = 4.89σ,
  taken as 4.9σ. With Planck's Table 2 value, 67.36 ± 0.54: 4.85σ.
- The age t0 for Planck's abstract parameters, with Ωr = 9.1e-5 (photons and three massless neutrinos): 13.79 Gyr.
  The corners of the ±0.5 km s⁻¹ Mpc⁻¹ and ±0.007 box give 13.60 to 13.98 Gyr; this is the range of the box's
  corners, which bound the age and state no probability.
- The distance moduli of the two comparison models, with equal H0 (the difference does not depend on it): μ(ΛCDM,
  Ωm = 0.315) − μ(Einstein–de Sitter) = +0.388 mag at z = 0.5 and +0.579 mag at z = 1.0; the quadrature error is
  about 1e-15 mag, checked by the two-rule difference.
- Pantheon+SH0ES distance table, the release's Pantheon+SH0ES.dat (Scolnic et al., ApJ 938, 113 (2022), DOI
  10.3847/1538-4357/ac8b7a), saved in simulation/datasets/files/ with its provenance note: 1 701 rows, 1 590 with zHD
  above 0.01, of 1 473 distinct supernovae. MU_SH0ES with its diagonal error; the covariance is not used (A18.2).
- Brout et al., ApJ 938, 110 (2022), arXiv:2202.04077, the abstract: Ω_m = 0.334 ± 0.018, flat ΛCDM, SNe Ia alone.
- The age of the universe from the oldest globular clusters, without a cosmological model: t_U = 13.5 (+0.16 −0.14
  stat., ± 0.5 sys.) Gyr, 68 % (Valcin et al., JCAP 12 (2020) 002, DOI 10.1088/1475-7516/2020/12/002, arXiv:2007.06594,
  the abstract read 2026-10-12). Taken as 13.5 ± 0.522 Gyr, the statistical error symmetrised to 0.15 and added in
  quadrature to the systematic.
