# Research dossier: Appendix C, Data and its uncertainty

Every quotation, date, figure of data and attribution in
`docs/book/src/appendix-c-data-and-its-uncertainty.md`, with the source it rests on, the place within it, and how
the source was read. Retrieved on 2026-10-07. Citation keys are those of `docs/book/references.json`. "Read" means
the text was downloaded and read at the locus given; "Crossref" means bibliographic data read in Crossref's record of
the DOI, the work itself unread; "secondary" means the claim is read in a later work that reports it.

## The GUM and the VIM (Sections C.1 to C.7)

JCGM 100:2008 read in full text from https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf (the
"GUM 1995 with minor corrections"). JCGM 200:2012 read from
https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf (3rd edition, "2008 version with minor
corrections"). Clause numbers are the documents' own.

| Claim | Source | Locus | How read |
|---|---|---|---|
| Measurand, "quantity intended to be measured"; its specification needs the kind of quantity and the state of the body | `jcgm2012vim` | 2.3 and Note 1 | Read |
| The objective of a measurement; the result "only an approximation or estimate", complete "only when accompanied by a statement of the uncertainty" | `jcgm2008gum` | 3.1.1, 3.1.2 | Read |
| Uncertainty, "parameter, associated with the result of a measurement, that characterizes the dispersion of the values that could reasonably be attributed to the measurand"; a standard deviation, a multiple, or a half-width | `jcgm2008gum` | 2.2.3 and Note 1 | Read |
| Error Approach and Uncertainty Approach; "only an upper limit of the absolute value of the total error"; "only permits assignment of an interval of reasonable values to the measurand" | `jcgm2012vim` | Introduction, p. viii | Read |
| True value unknowable; measurement error, measured value minus reference value | `jcgm2012vim` | 2.11 Note 1, 2.16 | Read |
| Standard uncertainty; Type A; Type B; combined standard uncertainty; expanded uncertainty; coverage factor | `jcgm2008gum` | 2.3.1 to 2.3.6 | Read |
| INC-1: categories A and B; "not always a simple correspondence" with random and systematic; combined by "the usual method for the combination of variances"; the multiplying factor "must always be stated" | `jcgm2008gum` | 0.7 | Read |
| Mean, experimental variance with n − 1, variance of the mean s²/n | `jcgm2008gum` | 4.2.1 to 4.2.3, equations (3) to (5) | Read |
| Degrees of freedom n − 1 for a mean; n − m for a least-squares fit of m parameters | `jcgm2008gum` | 4.2.6, G.3.3 | Read |
| 240 µg at three standard deviations gives 80 µg | `jcgm2008gum` | 4.3.3, Example | Read |
| Factors 1.64, 1.96, 2.58 for 90, 95, 99 percent | `jcgm2008gum` | 4.3.4 | Read |
| u = 1.48 a for a 50 percent interval; the machinist's (10.11 ± 0.04) mm | `jcgm2008gum` | 4.3.5 and Example | Read |
| Rectangular distribution, u² = a²/3; copper's α₂₀ = 16.52 × 10⁻⁶ °C⁻¹, error "should not exceed 0.40 × 10⁻⁶ °C⁻¹", u = 0.23 × 10⁻⁶ °C⁻¹ | `jcgm2008gum` | 4.3.7, equations (6), (7), Example 1 | Read |
| Triangular distribution, u² = a²/6 (Problem C.3) | `jcgm2008gum` | 4.3.9, equation (9b) | Read |
| Least squares for an input estimate | `jcgm2008gum` | 4.2.5 | Read |
| The law of propagation, equation (10); first-order Taylor series; sensitivity coefficients | `jcgm2008gum` | 5.1.2, 5.1.3 | Read |
| U = k u_c(y); Y = y ± U | `jcgm2008gum` | 6.2.1, equation (18) | Read |
| A level of confidence near 1 "rather uncertain", the "extreme portions"; multiplying "provides no new information" | `jcgm2008gum` | 6.2.3 | Read |
| k "in the range 2 to 3"; k = 3 gives "approximately 99 percent" | `jcgm2008gum` | 6.3.1, 6.3.3 | Read |
| 68.27, 95.45, 99.73 percent for k = 1, 2, 3 | `jcgm2008gum` | Table G.1 | Read |
| Rectangular: 57.74 percent for k = 1, 100 percent at √3 | `jcgm2008gum` | Table G.1, Note | Read |
| Metrological compatibility, "smaller than some chosen multiple of the standard measurement uncertainty of that difference"; incompatibility when the uncertainty "was assessed as being too small"; root-sum-square for uncorrelated results | `jcgm2012vim` | 2.47 and Notes 1, 2 | Read |
| 5σ the traditional criterion for discovery in particle physics | `lyons2013discovering` | abstract | Read: the arXiv abstract page |

## The book's data (worked examples and Figure C.2)

| Claim | Where |
|---|---|
| Cavendish's 29 values, mean 5.448, s = 0.221, u = 0.041, 28 degrees of freedom; 5.482 with 4.88 read as 5.88 | `tools/book_figures/ch07.py`, `CAVENDISH_VALUES`, `cavendish_numbers`; values from Stigler via HistData, as Chapter 7's dossier records |
| 5.48 as published; the paper's pages | `cavendish1798`, as Chapter 7 cites it (469) |
| Density from Newton's law 5.5134 ± 0.0004 (proven); 1.6σ, least 1.59σ, agrees | `cavendish_numbers()`, engine `EARTH_GM`, `EARTH_RADIUS`, `G` (engine/tier5_gravitation/units.py) |
| G from Cavendish 6.754 × 10⁻¹¹, u = 0.051 × 10⁻¹¹, 1.6σ from CODATA 2018 6.674 30(15) × 10⁻¹¹ | Computed in this session from the same numbers by equation C.9; CODATA value as `simulation/datasets/constants.py` and Chapter 1 cite it (`tiesinga2021codata`) |
| IERS G M 3.986004418 × 10¹⁴ m³/s², σ 8 × 10⁵ | `simulation/datasets/constants.py`, IERS Conventions (2010), Table 1.1 |
| Earth's mean radius 6 371 008.8 m, held exact | `engine/tier5_gravitation/units.py` |
| Folio 107v distances; S_uu = 3.4633; b = 2.01414 ± 0.0036 (32), 2.0024 ± 0.0034 (33); residuals −0.0087 to +0.0124; scatter 0.0068 | `simulation/datasets/galileo.py` (`power_law`, `DISTANCES_107V`), recomputed in this session; the reading 33 is Drake's as Chapter 2 records (`drake1978galileo`, 86–91) |
| Folio 116v: b = 0.515 ± 0.015; 1.0σ from ½, 32.7σ from 1 | `GALILEO["Folio 116v, the power of the height"]`; distances from `dickey1995galileo`, Table 1b |
| 107v: 3.9σ from 2 (read 32), 0.7σ (read 33), 278σ from 1 | `tools/book_figures/appc.py`, `verdict_rows` |
| Newton: "without an error of 3 inches", descents of 8, 12, 16 feet; 1/32; "about 5 to 9", "about 15 to 16" | `simulation/datasets/collisions.py`, `newton1729`, Axioms, Scholium (Chapter 6's dossier) |
| QUARTILE 0.6744897501960817; 1/0.6745 = 1.4826; erf values; tails 0.27 % (3σ, two-sided) and 2.87 × 10⁻⁷ (5σ, one-sided) | `simulation/data.py`; `math.erf`, `math.erfc` in this session |
| A0.40, SIGMAS = 3, DISCOVERY = 5, `kind="probable"`, `kind="maximum"`, `stated`, `upper_limit`, `compare` | `simulation/assumptions.py`, `simulation/data.py` |
| Tier 5's constants at 3σ, A5.2 | `engine/tier5_gravitation/units.py` |

## The history (Section C.9)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Legendre's appendix "Sur la méthode des moindres quarrés", Paris 1805, pp. 72–75; "none more general, more exact, and more easy of application"; "rendering the sum of squares of the errors a minimum"; "a sort of equilibrium"; "which we will call the method of least squares" | `legendre1805nouvelles` | 72–75 | Read: the Ruger and Walker translation (Smith, Source Book, 2:576–579) as transcribed at www.york.ac.uk/depts/maths/histstat/legendre.htm; the French original unread |
| Gauss takes the arithmetic mean "made under the same circumstances and with equal care" as an axiom; h "the measure of precision of the observations"; Laplace's integral | `gauss1857theory` | art. 177, pp. 257–259 | Read: Davis's translation (Boston, 1857), scan of the Toronto copy; the formula's OCR is garbled, so the book gives the law in modern notation and attributes only the words quoted |
| "Our principle, which we have made use of since the year 1795, has lately been published by Legendre", dated 1806 | `gauss1857theory` | art. 186, p. 270 | Read, as above |
| Theoria motus, 1809 | `gauss1857theory` | title page | Read: the translation's title page gives the Latin title; the year 1809 is the York page's ("Theory of Motions of the Heavenly Bodies (1809)") |
| Bessel coins "probable error" in 1815 | `verduin-stathist` | | Secondary: Verduin's chronology citing Stigler, History of Statistics (1986), 242; Stigler unread, TO_READ |
| Birge 1929, Reviews of Modern Physics 1, 1–73, the first article of the volume | `birge1929probable` | | Crossref; content unread |
| Birge 1932, Physical Review 40, 207–227, published 15 April 1932 | `birge1932calculation` | | Crossref; the APS page refused this session (403); content unread |
| The Birge ratio introduced by Birge (1932) | `bodnar2021bayesian` | p. 3 | Read: arXiv 2104.01977 |
| R_B = √(χ²/ν); 2010 adjustment N = 160, ν = 77, χ² = 59.1, R_B = 0.88 | `mohr2012codata` | §I.B; glossary of symbols | Read: arXiv 1203.5425 |
| 1977 CIPM request, "recognizing the lack of international consensus"; questionnaire to 32 laboratories, 21 replies by early 1979; meeting of experts from 11 laboratories; INC-1 (1980); CIPM approval 1981, reaffirmation 1986; the guide referred to ISO, TAG 4, WG 3 | `jcgm2008gum` | Foreword | Read |
| The Working Group convened in October 1980 | `jcgm2008gum` | A.1 | Read |
| GUM "1993, corrected and reprinted in 1995" | `jcgm2012vim` | Introduction, p. viii | Read |
| The 2008 version corrects ten subclauses of the 1995 text | `jcgm2008gum` | Foreword, footnote to the 2008 version | Read: 4.2.2, 4.2.4, 5.1.2, B.2.17, C.3.2, C.3.4, E.4.3, H.4.3, H.5.2.5, H.6.2 |

## Untraced, and left out

- The date of folios 107v and 116v: no source read in this session gives it, so the appendix gives none and adds no
  entry for them to `experiments.json`.
- Birge's own definition of his ratio and its wording in the 1932 paper: unread; the book names the ratio by its
  CODATA definition and the attribution by Bodnar and Eriksson.
- Bessel's paper that first uses "wahrscheinliche Fehler": not identified from a source read here.
