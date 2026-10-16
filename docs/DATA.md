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
  `engine/tier19_stars/structure.py` for M_sun, R_sun and mu = 0.6135, with the ranges of G):
  - uniform ball (n = 0): rho_c = rho_bar = 1.410 × 10^3 kg m^-3; P_c = 3 G M^2 / (8 pi R^4) = 1.345 × 10^14 Pa;
    T_c = 7.038 × 10^6 K, 0.448 of the standard model's, more than a factor 2 below it (the trigger).
  - polytrope n = 3, Eddington's standard model: xi_1 = 6.896849, omega_3 = 2.018236 (Tier 14d's Lane-Emden, Richardson
    error below 1e-12), rho_c / rho_bar = xi_1^3 / (3 omega_3) = 54.18; rho_c = 7.64 × 10^4 kg m^-3 (0.50 of the
    standard model's); P_c = 1.245 × 10^16 Pa (0.53 of it); T_c = 1.2026 × 10^7 K ± 811 K (G), 0.766 of the standard
    model's. At mu_c = 0.8549 the same ball has T_c = 1.676 × 10^7 K, 1.068 of it: the two ends of mu bracket it.
  - polytrope n = 1.5, for comparison: T_c = 7.580 × 10^6 K.
  - radiation share of the gas pressure at the centre, a T_c^4 / 3 over P_c: 4.6 × 10^-3 (n = 0), 9.6 × 10^-4 (n = 1.5),
    4.2 × 10^-4 (n = 3), all below the A19.1 bound of 1e-2.
- Eddington's luminosity (`engine/tier19_stars/eddington.py`, A19.2): L_Edd = 4 pi G M c / kappa with the electron-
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
- Constants (`engine/tier19_stars/saha.py`, CODATA 2018, Tiesinga et al. 2021, Rev. Mod. Phys. 93, 025010): R_inf h c =
  13.605693122994 eV, m_p = 1.67262192369 × 10^-27 kg, m_e as Tier 11a's; the ionisation energy chi = 13.598287 eV with
  the reduced mass, E_2 = 10.198715 eV. Their relative uncertainties are below 10^-9 and are not carried.
- Model predictions beside them (no measurement of the N_2 share is compared here): the peak N_2/N_total = 8.74 × 10^-6 at
  9870 K with f = 0.35 and Boltzmann's share 2.48 × 10^-5; the cut's effect at the peak 3.0 × 10^-4 (A19.3).
