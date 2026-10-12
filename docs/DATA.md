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

## Tier 14d: the photon gas

- COBE FIRAS (`simulation/datasets/firas.py`, key FIRAS): T = 2.72548 ± 0.00057 K, Fixsen (2009), ApJ 707, 916–920,
  doi:10.1088/0004-637X/707/2/916; the figure read in the abstract of arXiv:0911.1955 on 2026-10-12. The "±" is read
  as one standard deviation; Fixsen's definition of it was not read; the record states this. The 43 spectral points
  are not in the record, and no fit of the photon gas to them was made.
- Predictions beside the figure, at T with its 3σ range: the peak of u(ν) at ν = 2.821439 k T/h = 160.229 GHz, range
  160.128 to 160.329 GHz (σ = 0.034 GHz); the total energy density a T⁴ = 4.1747 × 10⁻¹⁴ J/m³, range 4.1642 to
  4.1852 × 10⁻¹⁴ J/m³. No measured total energy density or peak frequency is in the record, so no verdict is given:
  the check of a T⁴ is numerical (the quadrature of Planck's u, its error stated in the engine).
- Planck (1901) and Bose (1924) are cited for their derivations, with Crossref's bibliographic records; they are not
  data, and their records are in `docs/tier_notes/tier14d.md`.
