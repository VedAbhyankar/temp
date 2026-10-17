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

## Reference flows: the lid-driven cavity (13a.2.2)

- Source: Ghia, U., Ghia, K. N. and Shin, C. T. (1982), "High-Re solutions for incompressible flow using the
  Navier-Stokes equations and a multigrid method", Journal of Computational Physics 48, 387-411, DOI
  10.1016/0021-9991(82)90058-4 (Crossref record confirmed on 2026-10-12, title, journal, volume and pages).
- Table I, Re = 100: u along the vertical centreline x = 1/2 at 17 points of y. The minimum u = -0.21090 at
  y = 0.4531 is recorded from memory of that table. The paper was not opened, so the value is UNVERIFIED and has
  no uncertainty stated by the source. The record `GHIA_1982` (`simulation/datasets/cavity_ghia.py`) holds the two
  figures as statements, least count 1e-5 in u and 1e-4 in y, labelled UNVERIFIED; no comparison may cite them as
  traced until the table is read (Sprint 20 of `docs/rigor/tier13a_audit.md`). The tests
  `tests/test_tier13a_cavity.py` and `tests/test_tier13a_flow_presets.py` read them from the record.
- The comparison's own uncertainty is the grid's: the walled code at N = 16, 24 and 32 gives minima of -0.1754,
  -0.1868 and -0.1927 (A13a.2.2, measured), the relative differences from Ghia 16.9 %, 11.4 % and 8.6 %.
  Richardson's extrapolation of the three gives the observed order 0.872 and the limit -0.2137, with the labelled
  error estimate 0.0030 (the spread from the limit at order one, -0.2107); the gap to Ghia's -0.21090 is 0.0028.
  The value is u at the table's place y = 0.4531; the profile's minimum can lie a little below it (`docs/tier_notes/tier13a.md`).

## Electrons as waves (14a)

- `DAVISSON_GERMER_1927` (`simulation/datasets/electron_waves.py`): Davisson and Germer, Phys. Rev. 30, 705 (1927).
  The colatitudes 50° (54 V) and 44° (65 V) of Table I, each with the paper's bound of 0 to 4° on a beam's offset
  from the grating line (p. 730), a maximum, so σ = 4°/√3; the grating constant 2.15 Å (p. 724), least count 0.01 Å,
  half of it a maximum; the voltages 54 V and 65 V as statements, printed to the volt with no uncertainty.
- `TONOMURA_1989`: Tonomura and colleagues, Am. J. Phys. 57, 117 (1989). The accelerating voltage 50 kV, a statement,
  UNVERIFIED (the Crossref record confirmed, the text not read). The run's slit separation and screen distance are an
  illustrative geometry, labelled so in the run, and are not the paper's.

## Nuclei (14e)

- `NUCLEI` (`simulation/datasets/nuclei.py`): the atomic mass excesses, in keV, of the trigger's eight nuclei and of
  H-1 and the neutron, from AME 2020 (Wang and colleagues, Chinese Physics C 45, 030003, 2021), each uncertainty one
  standard deviation as the AME states; the whole table is saved under `simulation/datasets/files/` (retrieved
  2026-10-12) and the semi-empirical mass formula is fitted to it. A figure printed with '#' is extrapolated and is
  used nowhere.
- `ALPHA_DECAY` (`simulation/datasets/alpha_decay.py`): the ground-state half-lives of fifteen even-even emitters with
  a printed alpha branch of 100 per cent, from NUBASE 2020 (Kondev and colleagues, Chinese Physics C 45, 030001,
  2021), each in its printed unit with its printed uncertainty; the year is taken as the Julian year, UNVERIFIED until
  Kondev and colleagues' text is read (audit D10). The table is saved under `simulation/datasets/files/`.

## In a preset

A preset's `evidence` is a function of its scene giving `(theory, prediction, measurement)` rows;
`readings.evidence(scene, preset)` reads them as plain rows for the sandbox, each with its verdict. Several theories
may be set beside one measurement: Newton's and Einstein's predictions of Mercury's perihelion, each with its range.

## Bell's inequality (Tier 14c)

- `simulation/datasets/bell_tests.py`, key `BELL_TESTS`: the CHSH figure S of Hensen, Bernien et al., Nature 526,
  682 (2015), DOI 10.1038/nature15759 (preprint arXiv:1508.05949, read in full for the record). Section "Loophole-free
  Bell test results": S = 2.42 ± 0.20 from 245 trials. The 0.20 is the standard deviation of the conventional
  analysis (p = 0.019 against a Gaussian local-realist model); the complete analysis rejects every local-realist model
  with p = 0.039. The ± is read as one standard uncertainty, as every measured figure here is (A0.40).
- The predictions beside it are not in the record: the quantum value 2√2 (the singlet's correlation −a·b at the
  standard angles, `engine/tier14c_spin`) and the local bound 2 (every local hidden-variable model, Bell's inequality,
  Clauser, Horne, Shimony and Holt's form). Separations at the nominal values: (2√2 − 2.42)/0.20 = 2.0σ, agrees;
  (2.42 − 2)/0.20 = 2.1σ above the local bound, inside 3σ, so the separation alone does not exclude the bound; the
  paper's exclusion is its p-value, 0.039.
- Not in the record: Aspect, Grangier and Roger, Phys. Rev. Lett. 49, 91 (1982). Its APS page is refused from the
  sandbox (HTTP 403) and no figure was read from it. Stern and Gerlach's experiment (Tier 14c's beam) has no source
  opened for this record, so no figure of it is recorded yet.
## Tier 14d: the photon gas

- COBE FIRAS (`simulation/datasets/firas.py`, key FIRAS): T = 2.72548 ± 0.00057 K, Fixsen (2009), ApJ 707, 916–920,
  doi:10.1088/0004-637X/707/2/916; the figure read in the abstract of arXiv:0911.1955 on 2026-10-12. The "±" is one
  standard deviation: Fixsen's figure 2 draws the ±1σ limits, and section 3.1 inflates the FIRAS uncertainty until
  χ² per degree of freedom is one (the text of arXiv:0911.1955v2, read 2026-10-12). The 43 spectral points
  are not in the record, and no fit of the photon gas to them was made.
- Predictions beside the figure, at T with its 3σ range: the peak of u(ν) at ν = 2.821439 k T/h = 160.229 GHz, range
  160.128 to 160.329 GHz (σ = 0.034 GHz); the total energy density a T⁴ = 4.1747 × 10⁻¹⁴ J/m³, range 4.1642 to
  4.1852 × 10⁻¹⁴ J/m³. No measured total energy density or peak frequency is in the record, so no verdict is given:
  the check of a T⁴ is numerical (the quadrature of Planck's u, its error stated in the engine).
- Planck (1901) and Bose (1924) are cited for their derivations, with Crossref's bibliographic records; they are not
  data, and their records are in `docs/tier_notes/tier14d.md`.

## Tier 14d: white dwarfs

- Sirius B (`simulation/datasets/sirius_b.py`, key SIRIUS B): mass 1.018 ± 0.011 M_sun, and radius 0.008098 ± 0.000046
  R_sun with Teff = 25,369 ± 46 K, both read in arXiv:1703.10625v1 (30 March 2017) of Bond et al. (2017), ApJ 840, 70,
  doi:10.3847/1538-4357/aa6af8 (Crossref, checked 2026-10-12). The published version was not read. The "± as one
  standard deviation" reading follows the paper's own "uncertainties" with no further definition. The brief's radius,
  0.00864 ± 0.00012 R_sun, is not in the arXiv v1 text (searched for "0.00864" and "0.0086"): it is unverified and not
  recorded.
- Predictions beside the figures, from the constants of Tier 5, 11a and 12, with ω₃ and ω_(3/2) integrated from Lane's
  equation (error below 1e-11):
  - Chandrasekhar's limit, μ_e = 2 with the mass per electron μ_e m_u (m_u the atomic mass unit; a carbon and oxygen
    core has 2 m_u per electron to 3e-4): M_Ch = 1.456298 M_sun. Sirius B's mass lies below it.
  - The n = 3/2 polytrope radius for 1.018 M_sun: R = 0.012687 R_sun, that is 1.567 times the measured radius. The
    estimate overstates the radius because relativistic electrons soften the equation of state, so at a given mass a
    real white dwarf is more compact. No verdict is given, since the estimate comes from a model.
  - The classical (Maxwell-Boltzmann) pressure at 1e7 K, a model value for a white dwarf's core and not a measurement, is
    1.12e20 Pa; the mean pressure gravity demands is 1.30e22 Pa (3 G M² / (20 π R⁴), the virial theorem). The classical
    gas is short by a factor of 115. It would need T = 1.2e9 K. The conclusion holds for any core temperature below that.
  - The degenerate pressure at the mean density: the electrons are relativistic there, p_F / (m_e c) = 1.12, beyond
    the non-relativistic expansion (1.66e22 Pa, refused as a comparison); the exact P(x) by Simpson's rule, an
    estimate, is 1.216e22 Pa, 0.938 of the demanded mean pressure.
## Cosmology (Tier 18a)

The figures the expansion's history is fitted to, as their sources print them, with their standard uncertainties.
They enter the presets SUPERNOVAE_ACCELERATE, AGE_OF_THE_UNIVERSE and HUBBLE_TENSION.

- Planck 2018, base ΛCDM, the abstract: H0 = (67.4 ± 0.5) km s⁻¹ Mpc⁻¹, Ωm = 0.315 ± 0.007. Aghanim et al., A&A
  641, A6 (2020), DOI 10.1051/0004-6361/201833910, arXiv:1807.06209. Confirmed by Crossref (title, journal, volume,
  article number, 2020) and read in the arXiv text on 2026-10-12. Table 2 (TT,TE,EE+lowE+lensing): H0 = 67.36 ± 0.54,
  Ωm = 0.3153 ± 0.0073, and age 13.797 ± 0.023 Gyr, read against the table header (2026-10-17); 13.787 ± 0.020 is the +BAO column.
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
