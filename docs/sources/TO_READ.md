# Figures still to read

Figures a plan's register names whose source could not be read when the tier was built. Each stays out of
`simulation/datasets/` until it is read in the printed source (`docs/DATA.md`: a number that cannot be traced is
left out). The owner may place scans or PDFs beside this file, and agents read them here.

## Tier 10 (`docs/plans/tier10.md`, the register D10.1 to D10.26)

Traced on 2026-10-06 by web search and download. Read and entered: D10.4 (Scatena and Cammarosano 2026, four runs,
`PENDULUMS`), D10.8 (Shinbrot et al. 1992, the full text, `CHAOS`), D10.11 (Akoglu et al. 2017, Table I,
`DESCENTS`), D10.22 (Cross and Wheatland 2012, Tables I to III, `PENDULUMS`). Read and used in the lesson as history:
D10.14 (Newton's Principia, Book I, Prop. 45, the Motte translation as printed in 1846: an apse advancing three
degrees a revolution gives a force as A^(-2 4/243) "very nearly"; the Sun's force, 1/357.45 of the Earth's, moves the
apse 1 deg 31 min 28 sec a revolution, and "the apsis of the moon is about twice as swift"; the register's "3 deg 3
min" is corrected to three degrees).

| Id | What is missing | Why it is unread | Where it is needed |
|---|---|---|---|
| D10.1 | Foucault's memoir, *C. R. Acad. Sci.* 32, 135-138 (1851): the Panthéon pendulum's wire, bob and rate as he printed them | publishers' and Gallica scans unreachable from this environment | FOUCAULT_PANTHEON's evidence; until then a historical statement in the lesson |
| D10.3 | Kamerlingh Onnes's thesis (Groningen, 1879): the measured rates | no scan reached | FOUCAULT_BY_LATITUDE |
| D10.5 | Salva, Benavides, Perez and Cuscueta, *Rev. Sci. Instrum.* 81, 115102 (2010), doi 10.1063/1.3494611: the abstract (PubMed 21133496) gives 9.89 deg/h as the turning expected at Bariloche and the precision, 0.5 and 0.2 deg/h, with no measured rate | the full text is behind the publisher | FOUCAULT_BY_LATITUDE |
| D10.6 | Salva and Salva, *Am. J. Phys.* 93(4) (2025), arXiv 2502.12230: the 480.3 cm pendulum's measured rates | arXiv's main site blocked; the export mirror not yet tried for this paper | AIRYS_OVAL |
| D10.8 | Shinbrot's apparatus: the moments of inertia of the arms, "calculated after measuring the appropriate masses and lengths" (section IV), are not printed; Appendix A gives the plans (two 1/4 x 1 1/4 x 11 in aluminium bars for the inner arm, one 1/2 x 1 1/4 x 8 1/2 in bar for the outer, steel axles and bearings) | not in the paper | SHINBROTS_PENDULUM, which models the arms from the plans and labels the model |
| D10.10 | Phelps, Phelps, Zorn and Gormley, *Eur. J. Phys.* 3, 1-4 (1982): each path's time and the track's geometry | publisher | BRACHISTOCHRONE_RACE |
| D10.15 | Hall, *Astron. J.* 14, 49-51 (1894): the exponent's text, Le Verrier's figure as Hall quotes it, the lunar test that ruled it out | ADS's pages answered with a verification page | HALLS_EXPONENT |
| D10.20 | Wisdom, Peale and Mignard, *Icarus* 58, 137-152 (1984), doi 10.1016/0019-1035(84)90032-0: omega_0 and e as used; Klavetter, *Astron. J.* (1989), the lightcurves | publisher; ADS | HYPERION_TUMBLES, which runs on the classic omega_0 = 0.89 and e = 0.1, labelled |
| D10.23 | Fulcher and Davis, *Am. J. Phys.* 44, 51-55 (1976): measured periods at large amplitudes | publisher | PENDULUM_LAGRANGE_AND_JOINT |
| D10.24 | Reich (Freiberg, 1831) and Hall (*Phys. Rev.*, 1903): the eastward fall | untraced | EASTWARD_FALL |
| D10.25 | D. Bernoulli (1733): the double pendulum's and the hanging chain's modes | untraced | the lesson's story |
| D10.26 | Hénon and Heiles, *Astron. J.* 69, 73 (1964): the energies of their sections | ADS | HENON_HEILES, which runs at the classic 1/12, 1/8 and 1/6, labelled |
| Crane | H. R. Crane, *Am. J. Phys.* 63, 33 (1995): 10.2 +- 0.2 deg/h at 42.28 deg N, as Scatena and Cammarosano quote it | the primary text unread; the kind of uncertainty unknown | FOUCAULT_BY_LATITUDE |

## The book, Part I (Chapters 1 to 3, Interlude A)

Works the book cites that have not yet been read in full at the place cited, with what each is cited for. Each
entry leaves this list when the passage is read and recorded in the chapter's research dossier (`docs/book/dossiers/`).

- IEEE Std 754-2019, *IEEE Standard for Floating-Point Arithmetic*: binary64's format, rounding to nearest ties to
  even, the default (Chapter 1, §1.2; Interlude A). Behind a paywall at standards.ieee.org.
- N. J. Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed. (SIAM, 2002), chap. 2 (the standard model)
  and chap. 4 (summation, compensated summation) (Chapter 1, §1.2; Interlude A).
- R. E. Moore, *Interval Analysis* (Prentice-Hall, 1966): the dependency problem and the inclusion property
  (Chapter 1, §1.7; Interlude A).
- E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, "CODATA recommended values of the fundamental physical
  constants: 2018", *Reviews of Modern Physics* 93, 025010 (2021): G = 6.674 30(15) × 10⁻¹¹ (Chapter 1, §1.5); the
  value is the one the engine's dataset holds.
- MIT 8.01, Fall 1999, Walter Lewin, Lecture 1: the apple dropped from 3.000 m and 1.500 m (Chapter 1, §1.4); taken
  from the Tier 0 notes; the recording (archive.org/details/MIT8.01F99) not yet watched.
- Stillman Drake, "The Role of Music in Galileo's Experiments", *Scientific American* 232, no. 6 (1975), 98–104,
  and *Galileo at Work* (University of Chicago Press, 1978), pp. 86–91: the reading of folio 107v, including the
  first distance, which Drake reads as 33 and the electronic edition transcribes as 32 (Chapter 2).
- Stillman Drake and James MacLachlan, "Galileo's Discovery of the Parabolic Trajectory", *Scientific American* 232,
  no. 3 (1975), 102–110: the reconstruction of folio 116v's apparatus (Chapter 3).
- David K. Hill, "Dissecting Trajectories: Galileo's Early Experiments on Projectile Motion and the Law of Fall",
  *Isis* 79 (1988), 646–668: folio 116v (Chapter 3).
- Ronald H. Naylor, "Galileo's Theory of Projectile Motion", *Isis* 71 (1980), 550–570: folios 107v and 116v
  (Chapters 2 and 3).
- Thomas B. Settle, "An Experiment in the History of Science", *Science* 133 (1961), 19–23: the inclined plane
  reproduced (Chapter 2).
- Vincenzo Viviani, *Racconto istorico della vita di Galileo Galilei* (written 1654, published 1717): the tower of
  Pisa story (Chapter 2).
- Lane Cooper, *Aristotle, Galileo, and the Tower of Pisa* (Cornell University Press, 1935) (Chapter 2).
- Simon Stevin, *De Beghinselen der Weeghconst* (Leiden, 1586): the drop at Delft with Jan Cornets de Groot
  (Chapter 2).
- Marshall Clagett, *The Science of Mechanics in the Middle Ages* (University of Wisconsin Press, 1959): the Merton
  mean speed theorem and Oresme's figure (Chapter 2).
- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), tr. Stillman Drake (University of
  California Press, 1953), Second Day: the ship's cabin and the stone from the mast, with page numbers (Chapter 3).
- Pierre Gassendi, *De motu impresso a motore translato* (Paris, 1642): the stone dropped from a moving galley's mast
  (Chapter 3).
- Eugene F. Krause, *Taxicab Geometry: An Adventure in Non-Euclidean Geometry* (Addison-Wesley, 1975; Dover, 1986)
  (Chapter 3).
- D. E. Knuth, *The Art of Computer Programming*, vol. 2, *Seminumerical Algorithms*, 3rd ed. (Addison-Wesley, 1997),
  §4.2.2: TwoSum and its proof (Interlude A).
- O. Møller, "Quasi double-precision in floating point addition", *BIT* 5 (1965), 37–50 (Interlude A).
- T. J. Dekker, "A floating-point technique for extending the available precision", *Numerische Mathematik* 18
  (1971), 224–242 (Interlude A).
- P. H. Sterbenz, *Floating-Point Computation* (Prentice-Hall, 1974): Sterbenz's lemma (Interlude A).
- W. Kahan, "Further remarks on reducing truncation errors", *Communications of the ACM* 8, no. 1 (1965), 40:
  compensated summation (Interlude A).
- A. Neumaier, "Rundungsfehleranalyse einiger Verfahren zur Summation endlicher Summen", *ZAMM* 54 (1974), 39–51
  (Interlude A).
- T. Sunaga, "Theory of an interval algebra and its application to numerical analysis", *RAAG Memoirs* 2 (1958),
  29–46 (Interlude A).
- S. M. Rump, "Fast and parallel interval arithmetic", *BIT* 39 (1999), 534–554: midpoint-radius intervals
  (Interlude A).
- W. D. Clinger, "How to read floating point numbers accurately", *ACM SIGPLAN Notices* 25, no. 6 (1990), 92–101
  (Interlude A).
- S. Boldo, S. Graillat and J.-M. Muller, "On the robustness of the 2Sum and Fast2Sum algorithms", *ACM Transactions
  on Mathematical Software* 44, no. 1 (2017): the machine-checked proofs (Interlude A).
- R. Rojas, "Konrad Zuse's legacy: the architecture of the Z1 and Z3", *IEEE Annals of the History of Computing* 19,
  no. 2 (1997), 5–16 (Interlude A).

## Tier 13b, special relativity

| Figure | Source | What is missing |
|---|---|---|
| Bertozzi's error bars, and his flight times 3.23, 3.08, 2.92, 2.84 and 2.80 × 10⁻⁸ s | W. Bertozzi, *Am. J. Phys.* 32, 551 (1964), the figure of v²/c² against kinetic energy | the bars; the times are from memory and agree with the v²/c² to the printed digits |
| Frisch and Smith's sea-level count, 408 or 412 an hour, and the summit's height, 1907 m or 1917 m | D. H. Frisch and J. H. Smith, *Am. J. Phys.* 31, 342 (1963) | summaries disagree |
| Kennedy and Thorndike's arm difference and velocity bound | R. J. Kennedy and E. M. Thorndike, *Phys. Rev.* 42, 400 (1932) | the figures |
| Ives and Stilwell's measured shifts per voltage | H. E. Ives and G. R. Stilwell, *J. Opt. Soc. Am.* 28, 215 (1938), their table | the table |
| Fizeau's fringe shift of 1851, 0.23, water at 7.059 m/s in tubes of 1.487 m | H. Fizeau, *Comptes Rendus* 33, 349 (1851) | the paper |
| Rogers, McReynolds and Rogers's three β groups | *Phys. Rev.* 57, 379 (1940) | the figures |
| Cockcroft and Walton's 17 MeV; Rainville and colleagues' 4 × 10⁻⁷ | *Proc. R. Soc. A* 137, 229 (1932); *Nature* 438, 1096 (2005) | the figures |
| The kind of Michelson and Morley's 1886 "possible error" of ± .02 | *Am. J. Sci.* 31, 377 (1886) | whether it is a probable error, a maximum or another |

## Tier 11b (`docs/plans/tier11b.md`, the register D11b.1 to D11b.9, and D11b.10 added)

Traced on 2026-10-06 by web search; every fetch (arXiv, Project Gutenberg) was blocked. Entered in `INDUCTION`:
D11b.1 (Faraday's First Series, its DOI 10.1098/rstl.1832.0006 and the ring's six inches), D11b.5 (Weber and
Kohlrausch's ratio as Maxwell quoted it), D11b.9 (Kerst's 2.3 MeV), and D11b.10, added: Levin, da Silveira and
Rizzato, *Am. J. Phys.* 74, 815 (2006), a copper pipe 1.7 m long, 7.85 mm in radius, its wall 1.9 mm, and the times
of passage of one, two and three 6 g neodymium magnets, 22.9 s, 26.7 s and 23.7 s, each printed with no
uncertainty.

| Id | What is missing | Why it is unread | Where it is needed |
|---|---|---|---|
| D11b.1 | Faraday's paragraphs 27 to 30 as printed: the iron's thickness, the coils' wire lengths, the battery, the galvanometer's swing | Project Gutenberg's eBook 14986 holds the text; the site is blocked here | FARADAYS_RING's explainer |
| D11b.2 | Faraday's disc: the paragraph of the First Series where a revolving copper plate gives a steady current | the same | FARADAY_DISC |
| D11b.3 | Lenz, *Ann. Phys. Chem.* 31, 483 (1834): the rule's wording | untraced | the lesson; LENZ_REVERSED |
| D11b.4 | Henry, *Am. J. Sci.* 22, 403 (1832): the spark at the break | untraced | the lesson |
| D11b.5 | Kohlrausch and Weber (1857): their individual determinations, to estimate an uncertainty from their scatter | untraced | TWO_BENCH_CONSTANTS_MAKE_A_SPEED |
| D11b.6 | The IACS, US Bureau of Standards Circular 31 (1913): 1/58 Ω mm²/m at 20 °C, used as a definition | untraced | every copper ring |
| D11b.7 | MacLatchy, Backman and Bogan, *Am. J. Phys.* 61, 1096 (1993): the terminal speeds against the wall's thickness | publisher; found by search with no figure | MAGNET_THROUGH_A_COPPER_TUBE |
| D11b.8 | Thomson's jumping ring (1887): the account | untraced | JUMPING_RING |
| D11b.10 | Levin et al.: the magnets' moment or remanence, and any uncertainty on the times | arXiv blocked | MAGNET_THROUGH_A_COPPER_TUBE, which takes a remanence of 1.2 T to 1.4 T as a stated range |
