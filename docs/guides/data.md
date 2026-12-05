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
- A least count is the resolution of a reading: the smallest division of the instrument, cited, or the rounding of a
  figure computed exactly from stated inputs (the GAO's clock lag, the tick count times a known chop). Rounded to it,
  the true value lies within half of it either side, a rectangular distribution: σ = LC/(2√3) (JCGM 100:2008,
  F.2.2.1), `kind="least count"`, its basis "least count". It is the σ of the reading alone. It is not the σ of a
  figure derived from estimated inputs (Newton's moon fall, from his 60 semi-diameters), of a mean whose
  variation the digits do not show, or of a table whose scatter is larger: those take their σ from the list above,
  or stay undecided. The last printed digit is not a least count unless the source or its instrument makes it one.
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
  `docs/project/sources/TO_READ.md`.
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
  traced until the table is read (Sprint 20 of `docs/notes/rigor/archive/tier13a_audit.md`). The tests
  `tests/test_tier13a_cavity.py` and `tests/test_tier13a_flow_presets.py` read them from the record.
- The comparison's own uncertainty is the grid's: the walled code at N = 16, 24 and 32 gives minima of -0.1754,
  -0.1868 and -0.1927 (A13a.2.2, measured), the relative differences from Ghia 16.9 %, 11.4 % and 8.6 %.
  Richardson's extrapolation of the three gives the observed order 0.872 and the limit -0.2137, with the labelled
  error estimate 0.0030 (the spread from the limit at order one, -0.2107); the gap to Ghia's -0.21090 is 0.0028.
  The value is u at the table's place y = 0.4531; the profile's minimum can lie a little below it (`docs/notes/tier_notes/tier13a.md`).

## Tier 0: timed falls (Riccioli 1651, 's Gravesande 1742)

- `TIMED_FALLS` (`simulation/datasets/timed_falls.py`). Riccioli, Almagestum Novum (Bologna, 1651), tome I, second
  part, book IX, section IV, chapter XXVI, pp. 384-387, read in the scan at archive.org (item bub_gb_KcKeqsUu7FwC,
  leaves n421 to n424) on 2026-12-01. The table on p. 387 is copied as printed: pendulum strokes, the time in seconds
  and thirds, the squares (19 1/2 squared printed 381), the heights in old Roman feet. The time's precision is
  Riccioli's own: the two observers' counts "never differed by one whole stroke" (p. 385), a maximum, σ = 1/√3
  stroke; a height's least count is the foot. The 280-foot drop of experiments II and III is one drop, counted once.
- The power of the time in h = c n^b over the 13 distinct drops, weighted in logarithms: b = 1.992 ± 0.059;
  χ² = 1.49 on 11 degrees of freedom, far below 11, since the heights were sought for chosen strokes. The air's
  share, a sourced estimate from Riccioli's class IV (p. 387: a 10-ounce clay ball 15 feet behind a 20-ounce ball
  of one size after 280 feet), scaled to 8 ounces as A/m, is 0.073 of the 280 feet and moves b by 0.062. Beside
  b = 2: 0.09σ, agrees. Given to BALL_DROP, THROWN_UP, LEDGE_THROW and DROPPED_AND_THROWN: a throw's height is the
  drop's with v0 t added, so the t² Riccioli tested is the throw's too.
- Not converted: the Roman foot in metres. Graney reads it as 0.296 m, 0.312 m (arXiv:1204.3267) and 0.301 m
  (Physics Today 65 (9), 36, 2012); these disagree, and the tower's modern height is quoted as 97.38 m and 98.37 m
  (Capra et al. 2010, unread). The stroke's 1/6 s rests on Riccioli's book II, chapter 21, unread. No g in SI is
  given; the power b needs neither unit.
- 's Gravesande, Physices elementa mathematica, third edition, tome I (Leiden, 1742), book II, chapter 3, sections
  833-835 and 855, pp. 243-244, read in the scan at archive.org (item BUSA077-240-_116, leaf n395); the English of
  1747 (Desaguliers, p. 204) prints the same figures. Brass balls of one size whose weights stand as 1 : 2 : 3,
  dropped into clay from 9 and 18 inches; the cavities' diameters in hundredths of the ball's: A 65, B 76,
  C 82 1/2, D 87, E 93 1/2 (least count 1/2, σ = 0.25/√3). The cap volumes worked from them stand within 0.9 per
  cent of his printed segments 80, 162, 243, 320, 489.
- The power n of the speed in the effect m v^n, with v as √h: n = 2.008 ± 0.025 (χ² = 4.8 on 3). Beside Leibniz's
  m v², 0.32σ, agrees; beside m v, 41σ, disagrees (LEIBNIZ_LIVING_FORCE). The weights 1 : 2 : 3 are taken as exact,
  for no precision of them is printed; the air over 18 inches is not carried.

## Tier 1: the Moon's orbit today and YBC 7289

- `LUNAR_ORBIT` (`simulation/datasets/lunar_orbit.py`), read 2026-12-01. The IERS Conventions (2010), chapter 1
  (online text of 2017-11-06), Table 1.1: g_E = 9.7803278 ± 1e-6 m/s², a_E = 6378136.6 ± 0.1 m, J2 = 1.0826359e-3
  ± 1e-10, μ = 0.0123000371 ± 4e-10 (all standard); Table 1.2: GRS80's nominal spin 7.292115e-5 rad/s, no
  uncertainty. Chapter 5, eq. (5.43): the rates of F and Ω, 1739527262.847800 and −6962890.543100 ″/cy; eq.
  (5.44): p_A = 0.02438175 rad/cy, L_E = 628.3075849991 rad/cy. Chapront, Chapront-Touzé, Francou and Shelus
  (13th International Laser Ranging Workshop, 2002): the LLR correction to the precession constant, −0.302 ±
  0.003 ″/cy. The sidereal mean motion is d(F + Ω)/dt − dp/dt, the month 2π/n = 2360591.5580 s = 27.32166155 d,
  σ 4.1e-6 s from the 0.003 ″/cy. JPL's Planetary Satellite Mean Elements: the Moon's a = 384400. km and e = 0.0554
  of the precessing ellipse fitted to DE405/LE405, each half its last printed digit as a maximum.
- The Moon's centripetal acceleration 4π²a/T² = 2.723337 ± 0.000002 mm/s² beside g_E (a_E/a)² = 2.692615 mm/s².
  The bare law's omitted shares, each derived in `inverse_square_terms`: the Moon's mass μ = +0.01230, the Earth's
  spin ω²a_E/g_E = +0.00347, its figure −(3/2)J2 = −0.00162, the Sun's tide −(1/2)(n_E/n)² = −0.00280, the
  eccentricity's choice of radius (3/2)e² = 0.00460; in quadrature 0.01396 of the prediction, 0.0376 mm/s²: 0.82σ,
  agrees. The first four put back: 2.723106 mm/s², model error the eccentricity's share and the Sun's next order
  (n_E/n)³ in quadrature, 0.0126 mm/s²: 0.018σ, agrees (MOON_CENTRIPETAL).
- Not read: Park et al. 2021 (AJ 161, 105; only JPL's astro_par page with its DE440 GMs was reached), the ELP/MPP02
  paper (A&A 404, 735, refused the fetch) and Chapront et al. 2002 in A&A 387, 700 (the workshop text was read).
  The precession of eq. (5.44) is Kinoshita and Souchay's, close to IAU 1976's, which the LLR correction amends.
- `YBC_7289` (`simulation/datasets/ybc_7289.py`). The tablet's numbers as CDLI's transliteration of P255048 (MCT
  042, YBC 07289) prints them, read 2026-12-01: obverse 30, 1.24.51.10 and 42.25.35. Neugebauer and Sachs 1945 and
  Fowler and Robson 1998 (Historia Mathematica 25, 366-378) were not read: ScienceDirect refused the fetch, and the
  one other copy found sat on a server whose certificate did not match. Least count one unit in the last place;
  σ = (u/2)/√3. 1;24,51,10 = 1.41421296 ± 1.3e-6 beside √2: 0.45σ, agrees; 42;25,35 = 42.4263889 ± 8.0e-5 beside
  30√2: 0.22σ, agrees (YBC_7289_DIAGONAL).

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

## Hydrogen's levels (16b)

- `HYDROGEN_LEVELS` (`simulation/datasets/hydrogen_lines.py`): NIST ASD 5.12's H I levels 2S1/2, 2P1/2 and 2P3/2 with
  their printed standard uncertainties (reference L15291, Kramida 2010), held in m⁻¹, the printed cm⁻¹ times 100; the
  3P levels from the lines query, printed with no uncertainty, as statements; Lundeen and Pipkin's Lamb shift
  1057.845(9) MHz (Phys. Rev. Lett. 46, 232, 1981) as CODATA 2018 quotes it, the paper unread. The 2P levels rest on the
  QED theory fitted to the measured intervals: a compiled value, set beside Dirac's as such.
- The electron's anomaly is Tier 0's record `G_FACTOR_ANOMALY` (Fan, Myers, Sukra and Gabrielse 2023), read by
  Tier 16b and Tier 17b alike.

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
  standard angles, `physics/quantum/spin`) and the local bound 2 (every local hidden-variable model, Bell's inequality,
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
  data, and their records are in `docs/notes/tier_notes/tier14d.md`.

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
## Tier 17b: the electron's anomaly and alpha

- The electron's anomaly a_e = (g - 2)/2 is one record, `records.G_FACTOR_ANOMALY` in
  `physics/kinematics/records.py`, read by Tiers 16b and 17b (`ELECTRON_ANOMALY["a_e"]` in
  `simulation/datasets/electron_anomaly.py` is the same object):
  0.00115965218059 with standard uncertainty 1.3e-13, from Fan, Myers, Sukra and Gabrielse, Phys. Rev. Lett. 130,
  071801 (2023), eq. (6), printed as g/2 = 1.001 159 652 180 59 (13) [0.13 ppt].
- alpha^-1 = 137.035 999 177 (21) is CODATA 2022 (Mohr, Newell, Taylor and Tiesinga, Rev. Mod. Phys. 97, 025002, 2025), as NIST
  prints it. The engine reads it from `physics/fields/qed/constants.py`, and `tests/test_tier17b_data.py` checks
  the engine against the record. CODATA 2018 (137.035 999 084 (21)) is superseded and not used.
- The QED coefficients A3, A4, A5 and the mass-dependent, hadronic and weak terms are records in
  `physics/fields/qed/constants.py` (`QED_TERMS`), each with its source and its printed least count or standard
  uncertainty; A5 is printed 6.675 (192) in eq. 16 and 6.678 in the abstract of Aoyama, Kinoshita and Nio (2018), and
  the record takes eq. 16's, with the abstract's figure in its note.
- The theory's sigma is not a measurement: it is the propagated alpha uncertainty; the notes
  (`docs/notes/tier_notes/tier17b.md`).

## Pulsar timing: PSR B1913+16 (Tier 15d)

The Hulse-Taylor binary pulsar is set against the quadrupole formula in Tier 15d. Its figures are in
`simulation/datasets/hulse_taylor.py`, each with its standard uncertainty as Weisberg and Huang print it
(arXiv:1606.02744, read 2026-10-12; doi:10.3847/0004-637X/829/1/55, Crossref-confirmed):

| Figure | Value | Standard uncertainty | Where in the paper |
| --- | --- | --- | --- |
| Pulsar mass | 1.438 M_⊙ | 0.001 | abstract, Section 5 |
| Companion mass | 1.390 M_⊙ | 0.001 | abstract, Section 5 |
| Orbital period P_b | 0.322997448918 d = 27 906.979586515 s | 3 × 10⁻¹² d = 2.6 × 10⁻⁷ s | Table 2 |
| Eccentricity e | 0.6171340 | 4 × 10⁻⁷ | Table 2 |
| Periastron advance ω̇ | 4.226585 deg/yr | 4 × 10⁻⁶ deg/yr | Table 2 |
| Einstein delay γ | 0.004307 s | 4 × 10⁻⁶ s | Table 2 (column headed ms, value in s) |
| Observed Ṗ_b | −2.423 × 10⁻¹² | 0.001 × 10⁻¹² | Table 2 |
| Galactic Ṗ_b | −0.025 × 10⁻¹² | 0.004 × 10⁻¹² | Section 4.1 |
| Intrinsic Ṗ_b | −2.398 × 10⁻¹² | 0.004 × 10⁻¹² | Section 4.1, eq. 15 |
| Observed over predicted | 0.9983 | 0.0016 | abstract, Section 5 |

The paper's printed prediction, −2.40263 × 10⁻¹² with 0.00005 × 10⁻¹², is not a row: it is a prediction, and
Tier 15d computes its own from ω̇, γ, P_b and e, which carries the masses' anticorrelation (A15d.2), and
reproduces it: −2.40263 × 10⁻¹² with 0.00006 × 10⁻¹².

## Gravitational waves: GW150914 (Tier 15d)

The binary black hole merger GW150914 is set against the leading-order chirp (`physics/relativity/general/chirp.py`).

- Source-frame masses 36 (+5, −4) and 29 (+4, −4) solar masses; redshift z = 0.09 (+0.03, −0.04). Medians with 90%
  credible intervals, including systematic errors (Abbott et al., PRL 116, 061102, 2016, Table I; Crossref
  doi:10.1103/PhysRevLett.116.061102; text read from arXiv:1602.03837 on 2026-10-12). A 90% half-width is taken as
  1.6449 standard uncertainties, a Gaussian assumption; the paper prints no covariance, so the inputs are independent.
- Detector-frame chirp mass: 𝓜 = (1 + z) 𝓜(36, 29) = 30.6 solar masses, with standard uncertainty about 1.8. The paper
  prints "M ≃ 30 M⊙" for it, with no interval.
- The signal rises from 35 to 150 Hz in about 0.2 s (the same paper, the paragraph after Fig. 1), with no interval.
  Leading order from 35 Hz gives τ = 0.165 s with a standard uncertainty of 0.016 s from the chirp mass alone. It is
  not the paper's calculation, and no σ verdict is drawn: at 35 Hz v/c is 0.34, outside A15d.3's controlled bound
  (3.8 Hz for this chirp mass), and the 1PN and 1.5PN terms are +0.44 and −0.77 of the leading term.
## Tier 17d: the electroweak figures

`simulation/datasets/electroweak.py` holds the figures the standard model's calculators are set beside, each with its
source and standard uncertainty. LEP Z-pole results (Physics Reports 427, 257 (2006), arXiv:hep-ex/0509008; the
journal reference is marked unverified in the arXiv text): Γ_Z = 2495.2 ± 2.3 MeV (abstract), Γ_inv = 499.0 ± 1.5 MeV
and Γ_ℓℓ = 83.985 ± 0.086 MeV (Table 7.1), R_inv = 5.943 ± 0.016 (eq. 7.7), N_ν = 2.9840 ± 0.0082 (eq. 7.8),
sin²θ_eff = 0.23153 ± 0.00016 (eq. 7.11), and the Standard Model's Γ_inv of 501.7 MeV as a statement with no
uncertainty printed (Table 7.1). Particle Data Group, Review of Particle Physics (rev. May 2026): the Standard
Model's Γ_Z = 2494.56 ± 0.73 MeV (Table 10.4), m_W = 80.3625 ± 0.0077 GeV without CDF (eq. 10.33), α_s(m_Z) =
0.1180 ± 0.0009 (PDG 2024 QCD review, section 9.4.8, read; the 2026 eq. 10.41 value 0.1177 cited by the earlier record could not be read, so it is not used). PDG 2024, section 10.2: α(m_Z)⁻¹ = 127.930 ± 0.008. CDF Collaboration, Science 376, 170
(2022): m_W = 80.4335 ± 0.0094 GeV. The ratio method's N_ν = 2.9877 ± 0.0080 is derived in code from R_inv over the
tree ratio (preset COUNTING_NEUTRINOS) and is not printed by LEP.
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
    1.11e20 Pa; the mean pressure gravity demands is 1.30e22 Pa (3 G M² / (20 π R⁴), the virial theorem). The classical
    gas is short by a factor of 116. It would need T = 1.2e9 K. The conclusion holds for any core temperature below that.
  - The degenerate pressure at the mean density, 1.64e22 Pa, is 1.26 times the demanded mean pressure. The electrons
    are relativistic there: p_F / (m_e c) = 1.11.

## Tier 19: stars

- The Sun's nominal constants (`simulation/datasets/sun.py`, key SUN): GM_sun = 1.3271244 × 10^20 m^3 s^-2, R_sun =
  6.957 × 10^8 m, L_sun = 3.828 × 10^26 W, each exact by definition (IAU 2015 Resolution B3). Prša et al. (2016),
  The Astronomical Journal 152, 41, arXiv:1605.09788, Table 1, read on 2026-10-12 (the arXiv v1 text; the journal
  reference is unverified). No uncertainty attaches to them. The mass is M_sun = GM_sun / G with G = 6.67430 × 10^-11
  m^3 kg^-1 s^-2 (CODATA 2018, Tier 5's A5.2): M_sun = 1.98841 × 10^30 kg, with G's relative range.
- The standard solar model (key SUN): Bahcall, Pinsonneault and Basu (2001), The Astrophysical Journal 555, 990,
  arXiv:astro-ph/0010346, Table 5, row "Standard", read on 2026-10-12 from the arXiv v2 source. Centre: T_c = 15.696 ×
  10^6 K, rho_c = 152.7 g cm^-3 = 1.527 × 10^5 kg m^-3, P_c = 2.342 × 10^17 erg cm^-3 = 2.342 × 10^16 Pa. Composition:
  Y_init = 0.2735, Z_init = 0.0188 (zero-age model, X_init = 0.7077); Y_c = 0.6405, Z_c = 0.0198 (present centre,
  X_c = 0.3397; the paper's text gives X_c = 0.340). Model outputs printed to their last digit with no uncertainty, so
  each is a statement with no verdict. The table's caption prints T_c in 10^7 K and rho_c in 10^2 g cm^-3; the ideal
  gas at the centre's mu_c = 0.8549 gives 2.331 × 10^16 Pa from 10^6 K and g cm^-3, 0.5 per cent from the printed
  P_c, and 1000 times more with the caption's units, so the caption's powers of ten are misprints
  (`tests/test_tier19_stars.py`). Bahcall and Serenelli (2005), astro-ph/0412440, prints Y_c and Z_c but no T_c or
  rho_c, so it is not the source.
- One composition for mu and kappa: the zero-age X, Y, Z above. A polytrope is chemically uniform, so its single mu
  is the zero-age Sun's, mu = 0.6135 (1/mu = 2X + 3Y/4 + Z/2); the present centre's mu_c = 0.8549 is given beside it.
- Predictions beside the standard model (no measured stellar centre exists; each is a model's value, computed in
  `physics/stars/structure.py` for M_sun, R_sun and mu = 0.6135, with the ranges of G):
  - uniform ball (n = 0): rho_c = rho_bar = 1.410 × 10^3 kg m^-3; P_c = 3 G M^2 / (8 pi R^4) = 1.345 × 10^14 Pa;
    T_c = 7.038 × 10^6 K, 0.448 of the standard model's, more than a factor 2 below it (the trigger).
  - polytrope n = 3, Eddington's standard model: xi_1 = 6.896849, omega_3 = 2.018236 (Tier 14d's Lane-Emden, Richardson
    error below 1e-12), rho_c / rho_bar = xi_1^3 / (3 omega_3) = 54.18; rho_c = 7.64 × 10^4 kg m^-3 (0.50 of the
    standard model's); P_c = 1.245 × 10^16 Pa (0.53 of it); T_c = 1.2026 × 10^7 K ± 811 K (G), 0.766 of the standard
    model's. At mu_c = 0.8549 the same ball has T_c = 1.676 × 10^7 K, 1.068 of it: the two ends of mu bracket it.
  - polytrope n = 1.5, for comparison: T_c = 7.580 × 10^6 K.
  - radiation share of the gas pressure at the centre, a T_c^4 / 3 over P_c: 4.6 × 10^-3 (n = 0), 9.6 × 10^-4 (n = 1.5),
    4.2 × 10^-4 (n = 3), all below the A19.1 bound of 1e-2.
- Eddington's luminosity (`physics/stars/eddington.py`, A19.2): L_Edd = 4 pi G M c / kappa with the electron-
  scattering opacity kappa = sigma_T / (mu_e m_u) = sigma_T (1 + X) / (2 m_u) = 0.020031 (1 + X) m^2/kg (sigma_T =
  6.6524587321 × 10^-29 m^2, m_u = 1.66053906660 × 10^-27 kg, CODATA 2018), rounded to 0.02 (1 + X) m^2/kg = 0.2 (1 + X)
  cm^2/g. The form is within 0.7 per cent of the full electron count for any X with Z <= 0.05; the code carries a 1 per
  cent bound in L_Edd's range. At X_init = 0.7077: L_Edd = 1.464 × 10^31 W = 3.82 × 10^4 L_sun; with X = 1,
  3.27 × 10^4 L_sun. The Sun's L / L_Edd = 2.61 × 10^-5. No measured bound is compared here: the limit is a prediction.

## Tier 19: Saha's ionisation and the Balmer lines

- The Balmer maximum (Payne 1925, Stellar Atmospheres, Harvard Observatory Monographs 1; read in the scan at
  archive.org/details/in.ernet.dli.2015.212833, p. 86 from the text layer, whose page marks are OCR): "The intensity of the
  hydrogen lines is at a maximum in the neighborhood of Class A0." Menzel placed it at A3 (as Payne reports it); Payne
  thought "no significant maximum can in fact be derived", the intensity falling off rapidly beyond A5. The class's
  temperature is not in Payne's pages read; the calculator's 9870 K is the model's peak.
- The temperature of class A0: T_eff = 9700 K for A0V (Pecaut and Mamajek 2013, ApJS 208, 9, arXiv:1307.2657, Table 5;
  read in the updated table, www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt, version 2022.04.16),
  with B9.5V 10 400 K and A1V 9300 K beside it; the uncertainty is taken as one subtype, about ±350 K (the table's own
  convention for its earlier uncertainties, half the difference of the neighbouring subtypes). The model's peak at
  20 N/m², 9870 K, is 170 K above it, within 0.5 of that uncertainty.
- Payne's relative abundances, Table XXVIII at p. 184 (read from the page image), the logarithm of a_r as printed:
  H 11, He 8.3, Si 4.8, Ca 4.8, Fe 4.8 (the scale is hers, normalised at marginal appearance). The comment on hydrogen
  and helium, p. 188: "The enormous abundance derived for these elements in the stellar atmosphere is almost certainly
  not real."
- Saha (1921), "On a physical theory of stellar spectra", Proc. R. Soc. A 99, 135–153, doi:10.1098/rspa.1921.0029, read
  in the scan at archive.org/details/philtrans09879780, pp. 139–140 as printed: the reaction isochore for the fraction
  ionised x and the total pressure P; the ionisation potential of hydrogen as 13.6 volts (Lindemann's, from Bohr's
  theory, the value the paper cites). The equation's image was not transcribed; the form in the code is the modern one.
  Saha (1920), Phil. Mag. 40, 472–488, doi:10.1080/14786441008636148, confirmed in Crossref, text not read.
- The electron pressure P_e = 20 N/m² in BALMER_PEAK: illustrative. Its range comes from a model atmosphere: the
  ATLAS9 model of Castelli and Kurucz (2003, IAU Symp. 210, A20, arXiv:astro-ph/0405087), file ap00t9750g40k2odfnew.dat
  (T_eff = 9750 K, log g = 4.0, solar composition) from wwwuser.oats.inaf.it/fiorella.castelli/grids/gridp00k2odfnew/,
  gives P_e = n_e kT = 8 N/m² at Rosseland depth 0.1, about 38 N/m² at 2/3 and 51 N/m² at 1 (the depth integrated here
  from the file's opacity column). The peak moves with P_e: 8790 K at 2 N/m², 9190 K at 5, 9410 K at 8, 9520 K at 10,
  9870 K at 20, 10 220 K at 38, 10 370 K at 50, 10 390 K at 51, and near 11 230 K at 200 (beyond A19.3's range).
- Constants (`physics/quantum/statistics/saha.py`, CODATA 2018, Tiesinga et al. 2021, Rev. Mod. Phys. 93, 025010): R_inf h c =
  13.605693122994 eV, m_p = 1.67262192369 × 10^-27 kg, m_e as Tier 11a's; the ionisation energy chi = 13.598287 eV with
  the reduced mass, E_2 = 10.198715 eV. Their relative uncertainties are below 10^-9 and are not carried.
- Model predictions beside them (no measurement of the N_2 share is compared here): the peak N_2/N_total = 8.74 × 10^-6 at
  9870 K with f = 0.35 and Boltzmann's share 2.48 × 10^-5; the cut's effect at the peak 3.0 × 10^-4 (A19.3).

## Poiseuille flow (Tier 13a.3)

- `POISEUILLE_HAGEN` (`simulation/datasets/poiseuille.py`): Hagen (1839) and Poiseuille (1846), the flow of water
  through fine tubes against pressure and radius. No figure is held. Both primary tables were not read on 2026-10-19
  (Wikisource returned a 404; no primary text reached the sandbox), so the record is empty and no figure is estimated.
  The gap is in `docs/project/sources/TO_READ.md`. Until they are read, the channel's steady profile is compared only with its own closed form.

## Hydrogen's series (Tier 14b.2)

- `HYDROGEN_SERIES` (`simulation/datasets/hydrogen_series.py`): the Lyman-alpha observed wavelength, 121.56699 nm
  (vacuum) with its printed standard uncertainty 0.00020 nm, and the ASD's Ritz values of its two components and of the
  1s - 2s M1 line. NIST ASD version 5.12, Kramida and colleagues (2024), the lines query of H I, retrieved 2026-10-19;
  the raw table is saved as `simulation/datasets/files/nist_asd_h_lyman_2026-10-19.tsv`. The Ritz values are not
  measurements and are not compared.
- `HALPHA_COMPONENTS`: the eight classified components of H-alpha (air), with printed standard uncertainties, four observed (rows 27, 30, 34,
  37) and four printed only as the ASD's Ritz values from its fitted levels (rows 31, 32, 40, 41, labelled Ritz), from the
  table saved as `nist_asd_h_lines_2026-10-12.tsv`, rows 27 to 41 (the same retrieval as `BALMER_AIR`). The M1 line is
  among them and is forbidden by the dipole rule (A14b.6).
- Predictions: the Schrodinger lines of `physics/quantum/atom/series.py` (reduced mass, R_M), and the first omitted term
  of the Lyman-alpha centre, 1.247 cm^-1, a labelled estimate by Dirac's formula (A14b.7), and no measurement.
