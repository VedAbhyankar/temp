# Sources that could not be verified

This list names the sources that the project could not verify, in two parts. Part 1 helps the owner find the documents. It gives one row for each work, with the claim that the work would settle and the files that cite it. Part 2 gives the claims. It quotes each sentence that calls a claim unverified, with its file and line. The counts table gives the works and the claims of each area, and counts a work once, in its first area.

A script writes this page, and the next build removes changes that you make here. To build it again, run `python3 tools/unverified_sources.py build` from the root of the repository.

When you find a scan or a PDF of a work, put it in `docs/project/sources/`. Give it the Entry id of the work in Part 1 and its extension (for example, `the-aryabhatiya-of-aryabhata-clark-1930.pdf`). The agents read the files there.

## Counts

| Area | Works | Claims left open |
| --- | ---: | ---: |
| History road-tree nodes, by lane folder | 30 | 275 |
| Tier plans and registers | 135 | 104 |
| Tier notes | 0 | 3 |
| Book dossiers | 0 | 2 |
| Figures still to read from TO_READ.md | 64 | 2 |
| Other documents | 0 | 0 |
| Total | 229 | 386 |

## Part 1: Documents to find

| Entry id | Work (author, title, year as written) | Why it is needed | Link tried | Cited in | Found |
| --- | --- | --- | --- | --- | --- |
| paul-a-m-dirac-the-principles-of-quantum-mechanics-a-later-e | Paul A. M. Dirac, The Principles of Quantum Mechanics, a later edition in the archive, text not reached: archive.org | unverified content | https://archive.org/details/principlesofquan0000pamd | docs/book/history/nodes/13-mathematics/distributions-from-delta-to-schwartz.md (origin/wip/history-skeleton) |  |
| laurent-schwartz-theorie-des-distributions-1950-and-1951-no | Laurent Schwartz, Théorie des distributions (1950 and 1951), no copy was reached in this session | unverified content |  | docs/book/history/nodes/13-mathematics/distributions-from-delta-to-schwartz.md (origin/wip/history-skeleton) |  |
| hermann-weyl-gruppentheorie-und-quantenmechanik-1928-archive | Hermann Weyl, Gruppentheorie und Quantenmechanik (1928), archive copy not reached: archive.org | unverified content | https://archive.org/details/gruppentheorieun0000weyl | docs/book/history/nodes/13-mathematics/groups-and-lie-theory.md (origin/wip/history-skeleton) |  |
| david-hilbert-grundzuge-einer-allgemeinen-theorie-der-linear | David Hilbert, Grundzüge einer allgemeinen Theorie der linearen Integralgleichungen (1912), chapter record through Springer's 1989 reprint, bibliographic only: doi.org | unverified content | https://doi.org/10.1007/978-3-322-84410-1_1 | docs/book/history/nodes/13-mathematics/hilbert-spaces-and-functional-analysis.md (origin/wip/history-skeleton) |  |
| john-von-neumann-mathematische-grundlagen-der-quantenmechani | John von Neumann, Mathematische Grundlagen der Quantenmechanik (1932), archive copy not reached: archive.org | unverified content | https://archive.org/details/mathematischegru0000vonn | docs/book/history/nodes/13-mathematics/hilbert-spaces-and-functional-analysis.md (origin/wip/history-skeleton) |  |
| andrey-kolmogorov-foundations-of-the-theory-of-probability-e | Andrey Kolmogorov, Foundations of the Theory of Probability, English translation, archive copy not reached: archive.org | unverified content | https://archive.org/details/foundationsofthe0000unse_r5v8 | docs/book/history/nodes/13-mathematics/probability-and-statistics.md (origin/wip/history-skeleton) |  |
| p-c-mahalanobis-on-the-generalised-distance-in-statistics-19 | P. C. Mahalanobis, On the Generalised Distance in Statistics (1936), reprint record only: doi.org | unverified content | https://doi.org/10.1007/s13171-019-00164-5 | docs/book/history/nodes/13-mathematics/probability-and-statistics.md (origin/wip/history-skeleton) |  |
| tullio-levi-civita-the-absolute-differential-calculus-1926-a | Tullio Levi-Civita, The Absolute Differential Calculus (1926), archive copy not reached: archive.org | unverified content | https://archive.org/details/absolutedifferen0000unse | docs/book/history/nodes/13-mathematics/tensor-calculus.md (origin/wip/history-skeleton) |  |
| albert-einstein-and-marcel-grossmann-entwurf-einer-verallgem | Albert Einstein and Marcel Grossmann, Entwurf einer verallgemeinerten Relativitätstheorie und einer Theorie der Gravitation (1913), Teubner record, bibliographic only: doi.org | unverified content | https://doi.org/10.1007/bf01999515 | docs/book/history/nodes/13-mathematics/tensor-calculus.md (origin/wip/history-skeleton) |  |
| albert-einstein-and-marcel-grossmann-outline-of-a-generalize | Albert Einstein and Marcel Grossmann, Outline of a Generalized Theory of Relativity and of a Theory of Gravitation, an English transcript on archive.org, details page only: archive.org | unverified content | https://archive.org/details/einstein.-grossmann.-outline-of-a-generalized-theory-of-relativity-and-of-a-theory-of-gravitation | docs/book/history/nodes/13-mathematics/tensor-calculus.md (origin/wip/history-skeleton) |  |
| josiah-willard-gibbs-quaternions-and-vector-analysis-nature | Josiah Willard Gibbs, Quaternions and Vector Analysis, Nature (1893), bibliographic record only: doi.org | unverified content | https://doi.org/10.1038/048364b0 | docs/book/history/nodes/13-mathematics/vectors-and-quaternions.md (origin/wip/history-skeleton) |  |
| smith-s-1996-translation | Smith's 1996 translation | The steps of his angles and the media he measured are (unverified). |  | docs/book/history/nodes/4-light/euclid-ptolemy-optics.md (origin/wip/history-skeleton) |  |
| the-graham-text | the Graham text | The dates of the texts (unverified) and the reading of A.C. Graham's edition (unverified) are not confirmed here in full. |  | docs/book/history/nodes/4-light/mohist-optics.md (origin/wip/history-skeleton) |  |
| the-1859-paper-in-which-kirchhoff-gave-the-explanation | the 1859 paper in which Kirchhoff gave the explanation | The coincidence with the D line and Kirchhoff's explanation of it as absorption by a cooler vapour in front of a hotter source are (unverified) in detail. |  | docs/book/history/nodes/4-light/spectral-analysis.md (origin/wip/history-skeleton) |  |
| ludwig-boltzmann-lectures-on-gas-theory-translated-by-stephe | Ludwig Boltzmann, Lectures on gas theory, translated by Stephen G. Brush (Berkeley, 1964); the Internet Archive identifier is fbte-00-lectures-on-gas-theory-ludwig-boltzmann; its text did not return through the stream or download address, so it was not read for this survey: https://archive.org/details/fbte-00-lectures-on-gas-theory-ludwig-boltzmann | unverified: not read | https://archive.org/details/fbte-00-lectures-on-gas-theory-ludwig-boltzmann | docs/book/history/nodes/5-heat/boltzmann-statistical-mechanics.md (origin/wip/history-skeleton) |  |
| loschmidt-1876-and-zermelo-1896-are-the-papers-were-not-open | Loschmidt (1876) and Zermelo (1896) are: the papers were not opened | unverified |  | docs/book/history/nodes/5-heat/boltzmann-statistical-mechanics.md (origin/wip/history-skeleton) |  |
| antoine-lavoisier-and-pierre-simon-laplace-memoire-sur-la-ch | Antoine Lavoisier and Pierre-Simon Laplace, Mémoire sur la chaleur (Paris, 1783; printed in the Mémoires de l'Académie royale des sciences, 1780, published 1784). Secondary study: https://doi.org/10.1179/174582307x237038 (Ambix, 2007; the article was not opened, its content is) | unverified: the full text was not opened | https://doi.org/10.1179/174582307x237038 | docs/book/history/nodes/5-heat/caloric-theory.md (origin/wip/history-skeleton) |  |
| b-p-e-clapeyron-memoire-sur-la-puissance-motrice-de-la-chale | B. P. É. Clapeyron, Mémoire sur la puissance motrice de la chaleur, Journal de l'École polytechnique, 1834 | unverified: not opened |  | docs/book/history/nodes/5-heat/carnot-and-the-motive-power-of-heat.md (origin/wip/history-skeleton) |  |
| secondary-study-of-the-carnot-memoir-and-its-mathematics-his | Secondary study of the Carnot memoir and its mathematics, Historia Mathematica (1991): https://doi.org/10.1016/0315-0860(91)90464-9 | unverified: the article was not opened | https://doi.org/10.1016/0315-0860(91)90464-9 | docs/book/history/nodes/5-heat/carnot-and-the-motive-power-of-heat.md (origin/wip/history-skeleton) |  |
| secondary-study-on-the-reflexions-cahiers-de-fontenay-1980-h | Secondary study on the Réflexions, Cahiers de Fontenay (1980): https://doi.org/10.3406/cafon.1980.1184 | unverified: the article was not opened | https://doi.org/10.3406/cafon.1980.1184 | docs/book/history/nodes/5-heat/carnot-and-the-motive-power-of-heat.md (origin/wip/history-skeleton) |  |
| secondary-study-of-mayer-s-1842-paper-and-the-mathematics-of | Secondary study of Mayer's 1842 paper and the mathematics of the first law, Results in Mathematics (1995): https://doi.org/10.1007/bf03322236 | unverified: the article was not opened | https://doi.org/10.1007/bf03322236 | docs/book/history/nodes/5-heat/energy-conservation-and-the-first-law.md (origin/wip/history-skeleton) |  |
| william-thomson-on-the-dynamical-theory-of-heat-1851-and-rud | William Thomson, On the dynamical theory of heat (1851), and Rudolf Clausius, Über die bewegende Kraft der Wärme (1850) | unverified: neither was opened for this survey |  | docs/book/history/nodes/5-heat/energy-conservation-and-the-first-law.md (origin/wip/history-skeleton) |  |
| clausius-s-paper-of-1857-uber-die-art-der-bewegung-welche-wi | Clausius's paper of 1857, Über die Art der Bewegung, welche wir Wärme nennen, in the Annalen der Physik (Crossref DOI below), is the paper that the later literature takes to have introduced the mean free path, the mean distance a particle travels between collisions; the paper was not opened, so that attribution is | (unverified). |  | docs/book/history/nodes/5-heat/kinetic-theory-of-gases.md (origin/wip/history-skeleton) |  |
| rudolf-clausius-uber-die-bewegende-kraft-der-warme-und-die-g | Rudolf Clausius, Über die bewegende Kraft der Wärme und die Gesetze, welche sich daraus für die Wärmelehre selbst ableiten lassen, Annalen der Physik 155 (1850), 368 to 397, DOI: https://doi.org/10.1002/andp.18501550306 | the Crossref record was checked; the text was not opened, so the content above is unverified | https://doi.org/10.1002/andp.18501550306 | docs/book/history/nodes/5-heat/second-law-and-entropy.md (origin/wip/history-skeleton) |  |
| william-thomson-lord-kelvin-on-the-dynamical-theory-of-heat | William Thomson (Lord Kelvin), On the dynamical theory of heat (Transactions of the Royal Society of Edinburgh, 1851) | unverified: not opened; no link was found through the archive search |  | docs/book/history/nodes/5-heat/second-law-and-entropy.md (origin/wip/history-skeleton) |  |
| daniel-t-emerson-the-work-of-jagadis-chandra-bose-100-years | Daniel T. Emerson, The work of Jagadis Chandra Bose: 100 years of millimeter-wave research, IEEE Transactions on Microwave Theory and Techniques (1997): https://doi.org/10.1109/22.643830 | unverified: the publisher page did not resolve here | https://doi.org/10.1109/22.643830 | docs/book/history/nodes/6-electromagnetism/bose-millimetre-waves.md (origin/wip/history-skeleton) |  |
| john-l-heilbron-electricity-in-the-17th-and-18th-centuries-1 | John L. Heilbron, Electricity in the 17th and 18th Centuries (1979): https://archive.org/details/electricityin17t0000heil | unverified: the archive copy has no text in the stream | https://archive.org/details/electricityin17t0000heil | docs/book/history/nodes/6-electromagnetism/eighteenth-century-electrostatics.md (origin/wip/history-skeleton) |  |
| faraday-later-argued-in-the-philosophical-magazine-1852-that | Faraday later argued in the Philosophical Magazine (1852) that the lines have a physical character of their own; that paper is not opened for this skeleton | (unverified), and its treatment belongs to the Maxwell node. |  | docs/book/history/nodes/6-electromagnetism/faraday-induction-and-lines.md (origin/wip/history-skeleton) |  |
| h-g-alexander-ed-the-leibniz-clarke-correspondence-together | H. G. Alexander (ed.), The Leibniz-Clarke Correspondence, together with extracts from Newton's Principia and Opticks (Manchester, 1956). The archive.org item was located; its full text was not opened, so every account of the letters is. Details | unverified | https://archive.org/details/leibnizclarkcorr0000hgal | docs/book/history/nodes/8-spacetime/absolute-space-and-relational-motion.md (origin/wip/history-skeleton) |  |
| henri-poincare-sur-la-dynamique-de-l-electron-rendiconti-del | Henri Poincaré, "Sur la dynamique de l'électron", Rendiconti del Circolo Matematico di Palermo 21 (1906). The DOI was confirmed in Crossref; the text was not opened, so its contents are. DOI | unverified | https://doi.org/10.1007/BF03013466 | docs/book/history/nodes/8-spacetime/special-relativity.md (origin/wip/history-skel-lane08) |  |
| l-foucault-demonstration-physique-du-mouvement-de-rotation-d | L. Foucault, "Démonstration physique du mouvement de rotation de la terre au moyen du pendule", *C. R. Acad. Sci. Paris* 32, 135–138 (1851), presented by Arago on 3 February 1851, after the demonstration in the meridian room of the Paris Observatory that day; the Panthéon pendulum hung a few weeks later | The Panthéon pendulum: a 28 kg brass-coated lead bob on a 67 m wire, a swing of about 16 s; the plane of swing turning clockwise about 11.3° an hour, a full turn in about 32 hours |  | docs/project/plans/archive/tier10.md (D10.1) |  |
| foucault-1851-as-above | Foucault (1851), as above | The sine law: the plane turns at the Earth's rate times the sine of the latitude; none at the equator, a full turn a sidereal day at a pole |  | docs/project/plans/archive/tier10.md (D10.2) |  |
| h-kamerlingh-onnes-nieuwe-bewijzen-voor-de-aswenteling-der-a | H. Kamerlingh Onnes, *Nieuwe bewijzen voor de aswenteling der aarde*, doctoral thesis, Groningen (1879), suggested by Kirchhoff | A short Foucault pendulum, about 1.5 m, its turning measured to about 1% |  | docs/project/plans/archive/tier10.md (D10.3) |  |
| a-short-driven-foucault-pendulum-at-26-9-s-latitude-revista | "A short driven Foucault pendulum at 26.9° S latitude", *Revista Brasileira de Ensino de Física* (2023), SciELO | A driven 26.9° S pendulum turns at 6.8 ± 0.3 ° an hour, against 6.810° an hour expected |  | docs/project/plans/archive/tier10.md (D10.4) |  |
| a-foucault-s-pendulum-design-rev-sci-instrum-2010-pubmed-211 | "A Foucault's pendulum design", *Rev. Sci. Instrum.* (2010), PubMed 21133496 | 9.89° an hour measured, within 0.5 and within 0.2 ° an hour in two settings |  | docs/project/plans/archive/tier10.md (D10.5) |  |
| n-n-salva-and-h-r-salva-interplay-between-airy-and-coriolis | N. N. Salva and H. R. Salva, "Interplay between Airy and Coriolis precessions in a real Foucault pendulum", *Am. J. Phys.* 93(4) (2025), arXiv 2502.12230 | A 480.3 cm pendulum's turning, and Foucault's 67 m Panthéon parameters, modelled as Airy's precession, the Coriolis turning and the support's anisotropy together; Airy's precession can cancel the... |  | docs/project/plans/archive/tier10.md (D10.6) |  |
| g-b-airy-on-the-vibration-of-a-free-pendulum-in-an-oval-diff | G. B. Airy, "On the vibration of a free pendulum in an oval differing little from a straight line", read 9 May 1851, *Mem. R. Astron. Soc.* 20 (1851) | An oval swing's apses advance: the time from one apse to the next is half a revolution's divided by 1 − (3/8) sin² α |  | docs/project/plans/archive/tier10.md (D10.7) |  |
| t-shinbrot-c-grebogi-j-wisdom-and-j-a-yorke-chaos-in-a-doubl | T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", *Am. J. Phys.* 60, 491–499 (1992) | Two double pendulums released alike part as e^(λt): measured λ = 7.5 ± 1.5 s⁻¹ for typical starting states; the authors' simulation of an idealized model, 7.9 ± 0.4 s⁻¹ |  | docs/project/plans/archive/tier10.md (D10.8) |  |
| johann-bernoulli-problema-novum-ad-cujus-solutionem-mathemat | Johann Bernoulli, "Problema novum ad cujus solutionem Mathematici invitantur", *Acta Eruditorum*, June 1696 | The challenge: the curve of quickest descent between two points; five solutions (the two Bernoullis, Newton, Leibniz, L'Hôpital), printed in *Acta Eruditorum*, May 1697 (Leibniz p. 205, Johann pp.... |  | docs/project/plans/archive/tier10.md (D10.9) |  |
| f-m-phelps-iii-f-m-phelps-iv-b-zorn-and-j-gormley-an-experim | F. M. Phelps III, F. M. Phelps IV, B. Zorn and J. Gormley, "An experimental study of the brachistochrone", *Eur. J. Phys.* 3, 1–4 (1982), doi 10.1088/0143-0807/3/1/001 | Transit times of a toy car over several paths between two points, timed to 0.001 s by an electromagnetic release and a purpose-built clock; standard deviations of about 0.001 s; the paths differing... | https://doi.org/10.1088/0143-0807/3/1/001 | docs/project/plans/archive/tier10.md (D10.10) |  |
| cycloid-experiment-for-freshmen-physics-labs-turkish-j-phys | "Cycloid experiment for freshmen physics labs", *Turkish J. Phys.* 42 (2018), arXiv 1702.06597 | A billiard ball rolling in grooved cycloidal and straight tracks; the cycloid fastest; released from several points, it reaches the bottom at one time |  | docs/project/plans/archive/tier10.md (D10.11) |  |
| c-huygens-horologium-oscillatorium-sive-de-motu-pendulorum-1 | C. Huygens, *Horologium Oscillatorium sive de motu pendulorum* (1673) | The cycloid is the tautochrone: found by Huygens in 1659, proved in *Horologium Oscillatorium* (Paris, 1673); cycloidal cheeks to make a clock's pendulum keep time at any swing; clocks tried at sea... |  | docs/project/plans/archive/tier10.md (D10.12) |  |
| g-galileo-discorsi-e-dimostrazioni-matematiche-intorno-a-due | G. Galileo, *Discorsi e dimostrazioni matematiche intorno a due nuove scienze* (Leiden, 1638), First Day | A pendulum's swing takes the same time whatever its width |  | docs/project/plans/archive/tier10.md (D10.13) |  |
| i-newton-philosophiae-naturalis-principia-mathematica-london | I. Newton, *Philosophiae Naturalis Principia Mathematica* (London, 1687) | An apse that advances 3°3′ in a revolution goes with a force inversely as the 2 4/243 power of the distance (Book I, Prop. 45, Cor. 2); the Sun's pull, computed, gives about half the Moon's apsidal... |  | docs/project/plans/archive/tier10.md (D10.14) |  |
| a-hall-a-suggestion-in-the-theory-of-mercury-astron-j-14-495 | A. Hall, "A suggestion in the theory of Mercury", *Astron. J.* 14, 49–51 (1894), dated Boston, 2 June 1894; S. Newcomb (1895) used 2.0000001612 for the four inner planets | Gravitation as the 2.00000016 power of the distance would move Mercury's perihelion as observed; the excess Newcomb found, 43″ a century, as Hall quotes it |  | docs/project/plans/archive/tier10.md (D10.15) |  |
| j-bertrand-theoreme-relatif-au-mouvement-d-un-point-attire-v | J. Bertrand, "Théorème relatif au mouvement d'un point attiré vers un centre fixe", *C. R. Acad. Sci.* 77, 849–853 (1873), session of 20 October 1873 | Of all central forces, only the inverse square and Hooke's law close every bounded orbit |  | docs/project/plans/archive/tier10.md (D10.16) |  |
| h-goldstein-prehistory-of-the-rungelenz-vector-am-j-phys-43 | H. Goldstein, "Prehistory of the 'Runge–Lenz' vector", *Am. J. Phys.* 43, 737–738 (1975); "More on the prehistory of the Laplace or Runge–Lenz vector", 44, 1123 (1976) | The vector kept by the Kepler problem, pointing at the perihelion: known to Hermann and Johann Bernoulli (1710), Laplace (1799), Hamilton; Runge (1919); Lenz, *Z. Phys.* 24, 197–207 (1924); used by... |  | docs/project/plans/archive/tier10.md (D10.17) |  |
| e-noether-invariante-variationsprobleme-nachr-ges-wiss-gotti | E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen, Math.-Phys. Kl.* 1918, 235–257, presented by F. Klein on 26 July 1918 | Each continuous symmetry of an action gives a conserved quantity (the first theorem); symmetries that depend on arbitrary functions give identities (the second) |  | docs/project/plans/archive/tier10.md (D10.18) |  |
| a-stephenson-on-a-new-type-of-dynamical-stability-mem-proc-m | A. Stephenson, "On a new type of dynamical stability", *Mem. Proc. Manchester Lit. Phil. Soc.* 52 (1908); P. L. Kapitza, "Dynamic stability of a pendulum when its point of suspension vibrates", *Zh. Eksp. Teor. Fiz.* 21, 588–597 (1951); N. N. Bogolyubov's proof (1942) | A pendulum whose pivot is shaken fast enough stands upside down: for a ≪ l, stable when a Ω > √(2 g l) |  | docs/project/plans/archive/tier10.md (D10.19) |  |
| j-wisdom-s-j-peale-and-f-mignard-the-chaotic-rotation-of-hyp | J. Wisdom, S. J. Peale and F. Mignard, "The chaotic rotation of Hyperion", *Icarus* 58, 137 (1984); J. J. Klavetter, *Astron. J.* (1989, two papers) | Saturn's moon Hyperion tumbles chaotically: predicted from its shape and orbit (e ≈ 0.1); lightcurves taken from the ground found its rotation not periodic. A later study's model parameters: ω₀ =... |  | docs/project/plans/archive/tier10.md (D10.20) |  |
| j-laskar-a-numerical-experiment-on-the-chaotic-behaviour-of | J. Laskar, "A numerical experiment on the chaotic behaviour of the Solar System", *Nature* 338, 237–238 (1989) | The planets' motion is chaotic with a Lyapunov time of about 5 million years (computed) |  | docs/project/plans/archive/tier10.md (D10.21) |  |
| r-c-cross-and-m-s-wheatland-modeling-a-falling-slinky-am-j-p | R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", *Am. J. Phys.* 80, 1051 (2012), arXiv 1208.4629; M. G. Calkin, *Am. J. Phys.* 61, 261–264 (1993) | A slinky hung from its top and let go: its bottom stays at rest until the collapse front from the top reaches it, about 0.3 s for real slinkies, read from high-speed films |  | docs/project/plans/archive/tier10.md (D10.22) |  |
| l-p-fulcher-and-b-f-davis-theoretical-and-experimental-study | L. P. Fulcher and B. F. Davis, "Theoretical and experimental study of the motion of the simple pendulum", *Am. J. Phys.* 44, 51–55 (1976) | Measured periods of a pendulum at large amplitudes |  | docs/project/plans/archive/tier10.md (D10.23) |  |
| f-reich-freiberg-1831-e-h-hall-phys-rev-1903 | F. Reich, Freiberg (1831); E. H. Hall, *Phys. Rev.* (1903) | A body dropped down a mine shaft lands east of the plumb line |  | docs/project/plans/archive/tier10.md (D10.24) |  |
| d-bernoulli-comment-acad-sci-imp-petrop-6-1733-printed-1738 | D. Bernoulli, *Comment. Acad. Sci. Imp. Petrop.* 6 (1733, printed 1738) | The double pendulum's and the hanging chain's normal modes |  | docs/project/plans/archive/tier10.md (D10.25) |  |
| m-henon-and-c-heiles-astron-j-69-73-1964 | M. Hénon and C. Heiles, *Astron. J.* 69, 73 (1964) | The phase space of a star in a galaxy's potential, regular at low energy and chaotic above about 1/8 |  | docs/project/plans/archive/tier10.md (D10.26) |  |
| c-a-coulomb-premier-memoire-sur-l-electricite-et-le-magnetis | C.-A. Coulomb, "Premier mémoire sur l'électricité et le magnétisme", *Histoire de l'Académie Royale des Sciences, année 1785* (printed 1788), pp. 569–577; the inverse square stated on p. 574 | Three trials with like charges on the torsion balance: at a separation of 36° the torsion 36°; turning the micrometer 126° brings the balls to 18°, a torsion of 144°; turning it 567° brings them to... |  | docs/project/plans/archive/tier11a.md (D11a.1) |  |
| s-j-plimpton-and-w-e-lawton-phys-rev-50-1066-1936 | S. J. Plimpton and W. E. Lawton, *Phys. Rev.* 50, 1066 (1936) | \|δ\| < 2 × 10⁻⁹ in 1/r^(2+δ), two concentric shells, the outer driven at 3 kV and 2 Hz |  | docs/project/plans/archive/tier11a.md (D11a.4) |  |
| e-r-williams-j-e-faller-and-h-a-hill-phys-rev-lett-26-721-19 | E. R. Williams, J. E. Faller and H. A. Hill, *Phys. Rev. Lett.* 26, 721 (1971) | δ = (2.7 ± 3.1) × 10⁻¹⁶ |  | docs/project/plans/archive/tier11a.md (D11a.5) |  |
| h-c-rsted-experimenta-circa-effectum-conflictus-electrici-in | H. C. Ørsted, *Experimenta circa effectum conflictus electrici in acum magneticam* (Copenhagen, 21 July 1820), in its English translation | With the wire within three-quarters of an inch of the needle, the needle's declination is about 45°; farther away the angle diminishes |  | docs/project/plans/archive/tier11a.md (D11a.7) |  |
| j-b-biot-and-f-savart-read-to-the-academie-on-30-october-182 | J.-B. Biot and F. Savart, read to the Académie on 30 October 1820, *Annales de chimie et de physique* 15, 222 (1820) | The force of a long straight current on a magnetic pole falls as the reciprocal of the distance, at right angles to the wire and to the perpendicular from it |  | docs/project/plans/archive/tier11a.md (D11a.8) |  |
| a-m-ampere-memoire-sur-la-theorie-mathematique-des-phenomene | A.-M. Ampère, *Mémoire sur la théorie mathématique des phénomènes électrodynamiques, uniquement déduite de l'expérience* (1826, printed 1827) | Parallel currents attract, opposed currents repel; equilibrium (null) experiments fix the force between current elements |  | docs/project/plans/archive/tier11a.md (D11a.9) |  |
| r-a-millikan-on-the-elementary-electrical-charge-and-the-avo | R. A. Millikan, "On the elementary electrical charge and the Avogadro constant", *Phys. Rev.* 2, 109–143 (1913) | e = (4.774 ± 0.009) × 10⁻¹⁰ esu |  | docs/project/plans/archive/tier11a.md (D11a.11) |  |
| h-geiger-and-e-marsden-the-laws-of-deflexion-of-particles-th | H. Geiger and E. Marsden, "The laws of deflexion of α particles through large angles", *Phil. Mag.* (6) 25, 604–623 (1913), Table II | Scintillations N against the angle φ, gold and silver foils, 5° to 150°: gold at 150°, N = 33.1, N sin⁴(φ/2) = 28.8; at 37.5°, N = 3300; at 15°, N sin⁴(φ/2) = 38.4 |  | docs/project/plans/archive/tier11a.md (D11a.12) |  |
| codata-2018-e-tiesinga-p-j-mohr-d-b-newell-and-b-n-taylor-re | CODATA 2018: E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, *Rev. Mod. Phys.* 93, 025010 (2021) | μ₀ = 1.25663706212(19) × 10⁻⁶ N A⁻²; m_e = 9.1093837015(28) × 10⁻³¹ kg; m_p = 1.67262192369(51) × 10⁻²⁷ kg; m_α = 6.6446573357(20) × 10⁻²⁷ kg; e/m_e = 1.75882001076(53) × 10¹¹ C/kg |  | docs/project/plans/archive/tier11a.md (D11a.13), docs/project/plans/archive/tier13b.md (D13.14) |  |
| the-historical-field-model-gufm1-a-jackson-a-r-t-jonkers-and | the historical field model gufm1: A. Jackson, A. R. T. Jonkers and M. R. Walker, *Phil. Trans. R. Soc. A* 358, 957 (2000) | The geomagnetic field at Copenhagen in 1820, horizontal intensity and declination |  | docs/project/plans/archive/tier11a.md (D11a.14) |  |
| m-faraday-laboratory-diary-29-august-1831-experimental-resea | M. Faraday, laboratory diary, 29 August 1831; "Experimental Researches in Electricity", First Series, *Phil. Trans. R. Soc.* 122, 125–162 (1832), read 24 November 1831 | An iron ring about 6 inches across, wound with coils of copper wire on its two halves; one coil joined to a battery, the other to a galvanometer: at the moment the battery's circuit was made, a... |  | docs/project/plans/archive/tier11b.md (D11b.1) |  |
| m-faraday-the-same-series-autumn-1831 | M. Faraday, the same series, autumn 1831 | A copper disc turned between the poles of a magnet gives a steady current between its axle and its rim |  | docs/project/plans/archive/tier11b.md (D11b.2) |  |
| h-f-e-lenz-ann-phys-chem-31-483-1834 | H. F. E. Lenz, *Ann. Phys. Chem.* 31, 483 (1834) | The current induced flows in the direction whose electrodynamic action opposes the motion that induced it |  | docs/project/plans/archive/tier11b.md (D11b.3) |  |
| j-henry-am-j-sci-22-403-1832 | J. Henry, *Am. J. Sci.* 22, 403 (1832) | A coil's own current, broken, makes a spark larger than a short wire's: self-induction |  | docs/project/plans/archive/tier11b.md (D11b.4) |  |
| r-kohlrausch-and-w-weber-experiment-of-185556-printed-as-ele | R. Kohlrausch and W. Weber, experiment of 1855–56, printed as "Elektrodynamische Maassbestimmungen insbesondere Zurückführung der Stromintensitäts-Messungen auf mechanisches Maass", *Abh. Königl. Sächs. Ges. Wiss.* (1857) | The ratio of the electromagnetic to the electrostatic unit of charge, a speed: 3.107 × 10⁸ m/s, quoted by Maxwell (1865) as 310 740 000 metres per second |  | docs/project/plans/archive/tier11b.md (D11b.5) |  |
| the-iacs-adopted-1913-us-bureau-of-standards-circular-31 | the IACS, adopted 1913 (US Bureau of Standards Circular 31) | The International Annealed Copper Standard: resistivity 1/58 Ω mm²/m at 20 °C |  | docs/project/plans/archive/tier11b.md (D11b.6) |  |
| c-s-maclatchy-p-backman-and-l-bogan-a-quantitative-magnetic | C. S. MacLatchy, P. Backman and L. Bogan, "A quantitative magnetic braking experiment", *Am. J. Phys.* 61, 1096 (1993) | A magnet dropped through a vertical copper tube falls at a steady speed far below free fall; the speed measured against the tube's wall thickness |  | docs/project/plans/archive/tier11b.md (D11b.7) |  |
| e-thomson-1887 | E. Thomson, 1887 | A ring of aluminium over a coil carrying alternating current leaps off |  | docs/project/plans/archive/tier11b.md (D11b.8) |  |
| d-w-kerst-phys-rev-58-841-1940 | D. W. Kerst, *Phys. Rev.* 58, 841 (1940) | Electrons accelerated to 2.3 MeV by the induced field of a rising magnetic flux |  | docs/project/plans/archive/tier11b.md (D11b.9) |  |
| o-rmer-announced-to-the-academie-in-september-and-21-novembe | O. Rømer, announced to the Académie in September and 21 November 1676; "Démonstration touchant le mouvement de la lumière", *Journal des sçavans*, December 1676 | The eclipse of Io expected on 9 November 1676 would come ten minutes late, and did; light takes about 22 minutes to cross the diameter of the Earth's orbit |  | docs/project/plans/archive/tier11c.md (D11c.1) |  |
| h-fizeau-sur-une-experience-relative-a-la-vitesse-de-propaga | H. Fizeau, "Sur une expérience relative à la vitesse de propagation de la lumière", *C. R. Acad. Sci.* 29, 90–92 (1849) | A toothed wheel of 720 teeth chopping a beam sent 8633 m from Suresnes to Montmartre and back: 315 300 km/s, as summaries convert it |  | docs/project/plans/archive/tier11c.md (D11c.2) |  |
| l-foucault-c-r-acad-sci-55-501503-and-792796-1862 | L. Foucault, *C. R. Acad. Sci.* 55, 501–503 and 792–796 (1862) | 298 000 km/s, accurate to about 500 km/s, by a rotating mirror |  | docs/project/plans/archive/tier11c.md (D11c.3) |  |
| j-c-maxwell-a-dynamical-theory-of-the-electromagnetic-field | J. C. Maxwell, "A dynamical theory of the electromagnetic field", *Phil. Trans. R. Soc.* 155, 459–512 (1865), Part VI | Maxwell set the velocity of transverse undulations from Weber and Kohlrausch, 310 740 000 m/s, beside Fizeau's 314 858 000 and Foucault's 298 000 000 m/s, and wrote that they agree so exactly that... |  | docs/project/plans/archive/tier11c.md (D11c.5) |  |
| h-hertz-uber-die-ausbreitungsgeschwindigkeit-der-electrodyna | H. Hertz, "Über die Ausbreitungsgeschwindigkeit der electrodynamischen Wirkungen", *Sitzungsber. Preuss. Akad. Wiss.*, 10 February 1888, pp. 197–210; J. Z. Buchwald, C.-P. Yeang, N. Stemeroff, J. Barton and Q. Harrington, "What Heinrich Hertz discovered about electric waves in 1887–1888", *Arch. Hist. Exact Sci.* 75, 125–171 (2021) | Electric waves in air, their length measured from the sparks of a detector moved through a hall and their frequency calculated from the oscillator's capacitance and inductance: a speed comparable to... |  | docs/project/plans/archive/tier11c.md (D11c.6) |  |
| the-17th-cgpm-1983-k-m-evenson-et-al-phys-rev-lett-29-1346-1 | the 17th CGPM (1983); K. M. Evenson et al., *Phys. Rev. Lett.* 29, 1346 (1972) | c = 299 792 458 m/s exactly, by the definition of the metre of 1983; the last measurement before it, 299 792 456.2 ± 1.1 m/s |  | docs/project/plans/archive/tier11c.md (D11c.7) |  |
| p-s-laplace-traite-de-mecanique-celeste-vol-iv-1805-book-x-c | P.-S. Laplace, *Traité de mécanique céleste*, Vol. IV (1805), Book X, ch. VII | The speed of gravity at least 7 × 10⁶ times light's, from the Moon's motion, if gravity were carried by a stream of finite speed |  | docs/project/plans/archive/tier11c.md (D11c.8) |  |
| b-p-abbott-et-al-ligo-virgo-fermi-gbm-integral-gravitational | B. P. Abbott et al. (LIGO, Virgo, Fermi GBM, INTEGRAL), "Gravitational waves and gamma-rays from a binary neutron star merger: GW170817 and GRB 170817A", *Astrophys. J. Lett.* 848, L13 (2017) | GW170817 and GRB 170817A arrived 1.74 ± 0.05 s apart; the speed of gravitational waves equals c within −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ of it |  | docs/project/plans/archive/tier11c.md (D11c.9) |  |
| engineering-tables-compiled-from-the-american-institute-of-p | engineering tables compiled from the *American Institute of Physics Handbook* and others | The speed of sound in mild steel: shear waves 3235 m/s; compression waves 5890 to 5960 m/s, depending on the table |  | docs/project/plans/archive/tier11c.md (D11c.10) |  |
| j-bradley-phil-trans-r-soc-35-637-1729 | J. Bradley, *Phil. Trans. R. Soc.* 35, 637 (1729) | The aberration of starlight, about 20″, explained by the Earth's speed over light's |  | docs/project/plans/archive/tier11c.md (D11c.11) |  |
| p-lebedew-ann-phys-6-433-1901-e-f-nichols-and-g-f-hull-phys | P. Lebedew, *Ann. Phys.* 6, 433 (1901); E. F. Nichols and G. F. Hull, *Phys. Rev.* 13, 307 (1901) | The pressure of light on a mirror, measured |  | docs/project/plans/archive/tier11c.md (D11c.12) |  |
| l-foucault-c-r-30-551-6-may-1850 | L. Foucault, *C. R.* 30, 551 (6 May 1850) | Light slower in water: the deviation after 3 m of water larger than after air, nearly in proportion to the indices; deviations observable to 1/30 |  | docs/project/plans/archive/tier11d.md (D11d.10) |  |
| m-j-dodge-appl-opt-23-1980-1984-table-i | M. J. Dodge, *Appl. Opt.* 23, 1980 (1984), Table I | The index of magnesium fluoride for a quarter-wave coating: 1.37771 at 589.3 nm, from Dodge's three-term equation |  | docs/project/plans/archive/tier11d.md (D11d.11) |  |
| r-boyle-a-defence-of-the-doctrine-touching-the-spring-and-we | R. Boyle, *A Defence of the Doctrine Touching the Spring and Weight of the Air* (London, 1662), the condensation table; transcribed by C. Giunta, Le Moyne College, *Classic Chemistry*, "Boyle's Law: Formulation"; discussed by J. B. West, "The original presentation of Boyle's law", *J. Appl. Physiol.* 87, 1543 (1999) | The Table of the Condensation of the Air, columns A (equal spaces of the shorter leg holding the air), B (the mercury added in the longer leg, inches), C (the atmosphere's column, 29 2/16 inches), D... |  | docs/project/plans/archive/tier12.md (D12.1) |  |
| boyle-1662-the-second-table-an-image-held-by-the-wellcome-co | Boyle (1662), the second table; an image held by the Wellcome Collection, "Boyle's Law: table showing the rarefaction of the air" | The Table of the Rarefaction of the Air |  | docs/project/plans/archive/tier12.md (D12.2) |  |
| j-l-gay-lussac-recherches-sur-la-dilatation-des-gaz-et-des-v | J. L. Gay-Lussac, "Recherches sur la dilatation des gaz et des vapeurs", *Annales de chimie* 43, 137–175 (1802) | Air at the melting point of ice, 100 volumes; heated to the boiling point of water, 137.50; the same expansion for oxygen, nitrogen and hydrogen |  | docs/project/plans/archive/tier12.md (D12.3) |  |
| h-v-regnault-annales-de-chimie-et-de-physique-1841-and-1842 | H. V. Regnault, *Annales de chimie et de physique* (1841 and 1842), preceded by a note to the Académie, December 1841 | Air's coefficient of expansion 0.003665 per degree, the mean of 50 measurements by four procedures; no two gases expand alike |  | docs/project/plans/archive/tier12.md (D12.4) |  |
| j-p-joule-letter-on-the-existence-of-an-equivalent-relation | J. P. Joule, letter "On the existence of an equivalent relation between heat and the ordinary forms of mechanical power", *Phil. Mag.* (3) 27, 205 (1845); read to the British Association, Cambridge, June 1845 | Water agitated by a paddle wheel: raising a pound of water one degree Fahrenheit takes the vis viva of 890 pounds fallen one foot |  | docs/project/plans/archive/tier12.md (D12.5) |  |
| j-p-joule-on-the-mechanical-equivalent-of-heat-phil-trans-r | J. P. Joule, "On the mechanical equivalent of heat", *Phil. Trans. R. Soc. Lond.* 140, 61–82 (1850), received 6 June 1849 | 772.692 foot-pounds for the friction of water (40 experiments); 50 experiments on mercury and 20 on cast iron (776.045 with the heavy driving weights, 774.93 with the small); the summary, 772.69 lb... |  | docs/project/plans/archive/tier12.md (D12.6) |  |
| joule-s-repetition-of-1878-citation-phil-trans-169-365-1878 | Joule's repetition of 1878 (citation, *Phil. Trans.* 169, 365 (1878), from memory) | 772.55 foot-pounds at sea level in the latitude of Greenwich, water weighed in vacuo, from 60° to 61° F |  | docs/project/plans/archive/tier12.md (D12.7) |  |
| j-p-joule-on-the-changes-of-temperature-produced-by-the-rare | J. P. Joule, "On the changes of temperature produced by the rarefaction and condensation of air", *Phil. Mag.* (3) 26, 369 (1845) (citation from memory) | Air let from a copper vessel at pressure into a second, evacuated one, both in water: no change of temperature detected |  | docs/project/plans/archive/tier12.md (D12.8) |  |
| w-derham-experimenta-observationes-de-soni-motu-phil-trans-2 | W. Derham, "Experimenta & observationes de soni motu", *Phil. Trans.* 26 (1708), read 18 February 1707/8 | Sound covers 1142 English feet in a second (Flamsteed's and Halley's figure, 9¼ half-seconds to a mile, which Derham's timings support); guns at Blackheath timed from Upminster church tower, 12.5... |  | docs/project/plans/archive/tier12.md (D12.9) |  |
| the-bureau-des-longitudes-commission-f-arago-g-de-prony-and | the Bureau des Longitudes' commission: F. Arago, G. de Prony and C. Mathieu at Villejuif; J. L. Gay-Lussac, A. von Humboldt and A. Bouvard at Montlhéry; printed in F. Arago, *Œuvres complètes* 11 (a copy on archive.org) | Sound covers 340.8 m in a second at 15.9 °C, by cannon fired in turn from Villejuif and Montlhéry so that the wind cancels, on the nights of 21 and 22 June 1822 |  | docs/project/plans/archive/tier12.md (D12.10) |  |
| a-kundt-and-e-warburg-uber-die-specifische-warme-des-quecksi | A. Kundt and E. Warburg, "Über die specifische Wärme des Quecksilbergases", *Ann. Phys. Chem.* 157, 353 (1876) (volume and page from memory) | The ratio of the specific heats of mercury vapour, 1.666, from the spacing of dust figures in a tube of mercury vapour beside a tube of air |  | docs/project/plans/archive/tier12.md (D12.11) |  |
| lord-rayleigh-and-w-ramsay-argon-a-new-constituent-of-the-at | Lord Rayleigh and W. Ramsay, "Argon, a new constituent of the atmosphere", *Phil. Trans. A* 186, 187 (1895) (citation from memory), presented to the Royal Society in January 1895 | Argon's ratio of specific heats about 1.66, from the speed of sound: the gas is monatomic |  | docs/project/plans/archive/tier12.md (D12.12) |  |
| r-c-miller-and-p-kusch-velocity-distributions-in-potassium-a | R. C. Miller and P. Kusch, "Velocity distributions in potassium and thallium atomic beams", *Phys. Rev.* 99, 1314–1321 (1955) | Velocity distributions of potassium and thallium atomic beams through a helical-slot velocity selector: "the agreement between the observed distribution and that deduced, on the basis of the... |  | docs/project/plans/archive/tier12.md (D12.14) |  |
| i-estermann-o-c-simpson-and-o-stern-the-free-fall-of-atoms-a | I. Estermann, O. C. Simpson and O. Stern, "The free fall of atoms and the measurement of the velocity distribution in a molecular beam of cesium atoms", *Phys. Rev.* 71, 238 (1947) | The velocity distribution of a caesium beam measured by its fall in the Earth's gravity |  | docs/project/plans/archive/tier12.md (D12.15) |  |
| j-perrin-mouvement-brownien-et-realite-moleculaire-annales-d | J. Perrin, "Mouvement brownien et réalité moléculaire", *Annales de chimie et de physique* (8) 18, 1–114 (1909), as set in the 41st International Chemistry Olympiad (Cambridge, 2009), theory problems | Gamboge grains of radius 2.12 × 10⁻⁷ m and density 1.206 × 10³ kg m⁻³ in water at 15 °C: mean counts 4.00, 1.88, 0.90 and 0.48 per unit volume at heights 5, 35, 65 and 95 μm (100: 47: 22.5: 12) |  | docs/project/plans/archive/tier12.md (D12.16) |  |
| perrin-1909-as-d12-16-via-a-secondary-summary | Perrin (1909), as D12.16, via a secondary summary | Avogadro's number 7.15 × 10²³ from the displacements of about 200 grains |  | docs/project/plans/archive/tier12.md (D12.17) |  |
| a-einstein-uber-die-von-der-molekularkinetischen-theorie-der | A. Einstein, "Über die von der molekularkinetischen Theorie der Wärme geforderte Bewegung von in ruhenden Flüssigkeiten suspendierten Teilchen", *Ann. Phys.* 17, 549–560 (1905); the editors of the Collected Papers note that the viscosity used belongs to water at 9.5 °C | A particle 0.001 mm across in water moves, along one axis, 0.8 μm in 1 s on average, and about 6 μm in a minute (a prediction) |  | docs/project/plans/archive/tier12.md (D12.18) |  |
| a-t-petit-and-p-l-dulong-recherches-sur-quelques-points-impo | A.-T. Petit and P.-L. Dulong, "Recherches sur quelques points importans de la théorie de la chaleur", *Annales de chimie et de physique* 10, 395–413 (1819) | Specific heats (water = 1) and atomic weights (oxygen = 1) of thirteen elements, the products nearly constant: Bi 0.0288 and 13.30; Pb 0.0293 and 12.95; Au 0.0298 and 12.43; Pt 0.0314 and 11.16; Sn... |  | docs/project/plans/archive/tier12.md (D12.19) |  |
| h-f-weber-die-specifischen-warmen-der-elemente-kohlenstoff-b | H. F. Weber, "Die specifischen Wärmen der Elemente Kohlenstoff, Bor und Silicium", *Ann. Phys. Chem.* 154, 367–423 and 553–582 (1875); A. Einstein, "Die Plancksche Theorie der Strahlung und die Theorie der spezifischen Wärme", *Ann. Phys.* 22, 180–190 (1907) | Diamond's heat capacity per gram-atom, from H. F. Weber's measurements as Einstein tabulated them from Landolt and Börnstein: 0.762 cal at 222.4 K, 1.838 at 331.3 K, 2.118 at 358.5 K, 5.507 at 1258.0... |  | docs/project/plans/archive/tier12.md (D12.20) |  |
| e-fermi-j-pasta-and-s-ulam-with-m-tsingou-studies-of-nonline | E. Fermi, J. Pasta and S. Ulam, with M. Tsingou, "Studies of nonlinear problems. I", Los Alamos report LA-1940 (7 November 1955) | A chain of 32 particles with fixed ends and a quadratic term in the force, started in its lowest mode: after 157 periods of that mode all but 3% of the energy was back in it (a computation on MANIAC... |  | docs/project/plans/archive/tier12.md (D12.21) |  |
| a-berut-a-arakelyan-a-petrosyan-s-ciliberto-r-dillenschneide | A. Bérut, A. Arakelyan, A. Petrosyan, S. Ciliberto, R. Dillenschneider and E. Lutz, "Experimental verification of Landauer's principle linking information and thermodynamics", *Nature* 483, 187–189 (2012) | One colloidal particle in a modulated double-well trap: the mean heat dissipated in erasing one bit saturates at the Landauer bound, k T ln 2, for long erasure cycles |  | docs/project/plans/archive/tier12.md (D12.22) |  |
| j-gough-a-description-of-a-property-of-caoutchouc-or-indian | J. Gough, "A description of a property of caoutchouc, or Indian rubber", *Memoirs of the Literary and Philosophical Society of Manchester* (2nd series) 1 (1805) (series and volume from memory) | Indian rubber stretched quickly warms, felt on the lips; stretched rubber contracts when heated |  | docs/project/plans/archive/tier12.md (D12.23) |  |
| j-p-joule-on-some-thermo-dynamic-properties-of-solids-phil-t | J. P. Joule, "On some thermo-dynamic properties of solids", *Phil. Trans.* 149, 91–131 (1859) | Heat developed and absorbed when india-rubber and metals are stretched and compressed |  | docs/project/plans/archive/tier12.md (D12.24) |  |
| w-bertozzi-speed-and-kinetic-energy-of-relativistic-electron | W. Bertozzi, "Speed and kinetic energy of relativistic electrons", *Am. J. Phys.* 32, 551–555 (1964) | Electrons of 0.5 to 15 MeV: speeds by their time of flight over 8.4 m at MIT's linear accelerator, kinetic energies by calorimetry; every speed stays below c, approaching it as the energy grows |  | docs/project/plans/archive/tier12.md (D12.25) |  |
| e-kappler-ann-phys-1931 | E. Kappler, *Ann. Phys.* (1931) | A mirror on a quartz fibre in air of controlled pressure: its Brownian twisting gives Boltzmann's constant |  | docs/project/plans/archive/tier12.md (D12.26) |  |
| j-loschmidt-sitzungsber-akad-wiss-wien-73-128-1876-l-boltzma | J. Loschmidt, *Sitzungsber. Akad. Wiss. Wien* 73, 128 (1876); L. Boltzmann, *Sitzungsber. Akad. Wiss. Wien* 75, 62 (1877) (volumes and pages from memory) | The reversibility objection (1876), and Boltzmann's reply, "Bemerkungen über einige Probleme der mechanischen Wärmetheorie" (1877) |  | docs/project/plans/archive/tier12.md (D12.27) |  |
| to-be-sourced-o-cramer-j-acoust-soc-am-93-2510-1993-for-air | to be sourced: O. Cramer, *J. Acoust. Soc. Am.* 93, 2510 (1993) for air; IAPWS-95 for water; J. D. Cox, D. D. Wagman and V. A. Medvedev, *CODATA Key Values for Thermodynamics* (1989) for the solids | Air's ratio of specific heats 1.400 and molar mass 28.9647 g mol⁻¹; water's specific heat near 15 °C, 4.1855 J g⁻¹ K⁻¹ (the 15-degree calorie); diamond's and copper's molar heat capacities at 298.15... |  | docs/project/plans/archive/tier12.md (D12.29) |  |
| w-bertozzi-speed-and-kinetic-energy-of-relativistic-electron-2 | W. Bertozzi, "Speed and kinetic energy of relativistic electrons", *Am. J. Phys.* 32(7), 551–555 (1964), doi 10.1119/1.1970770; the film *The Ultimate Speed* (Educational Services Inc., 1962) | Electrons of kinetic energy 0.5, 1.0 and 1.5 MeV (a Van de Graaff generator) and 4.5 and 15 MeV (a linear accelerator), timed over a flight path of 8.4 m; v²/c² = 0.752, 0.828, 0.922, 0.974 and 1.0... | https://doi.org/10.1119/1.1970770 | docs/project/plans/archive/tier13b.md (D13.1) |  |
| a-a-michelson-and-e-w-morley-on-the-relative-motion-of-the-e | A. A. Michelson and E. W. Morley, "On the relative motion of the Earth and the luminiferous ether", *Am. J. Sci.* (3rd series) 34(203), 333–345 (November 1887) | A light path of about 11 m, "2 × 10⁷ wave-lengths of yellow light", so "the displacement to be expected was 0.4 fringe"; "the actual displacement was certainly less than the twentieth part of this... |  | docs/project/plans/archive/tier13b.md (D13.2) |  |
| r-j-kennedy-and-e-m-thorndike-experimental-establishment-of | R. J. Kennedy and E. M. Thorndike, "Experimental establishment of the relativity of time", *Phys. Rev.* 42, 400–418 (1932), doi 10.1103/PhysRev.42.400 | An interferometer with arms of unequal length, watched for months while the Earth's velocity changed: no significant shift | https://doi.org/10.1103/PhysRev.42.400 | docs/project/plans/archive/tier13b.md (D13.3) |  |
| h-e-ives-and-g-r-stilwell-an-experimental-study-of-the-rate | H. E. Ives and G. R. Stilwell, "An experimental study of the rate of a moving atomic clock", *J. Opt. Soc. Am.* 28(7), 215–226 (1938) | The Hβ line (486.1 nm) of hydrogen canal rays from H₂⁺ and H₃⁺ ions accelerated through about 6700 to 20 755 V, seen forward and backward at once: the centre of gravity of the two Doppler-shifted... |  | docs/project/plans/archive/tier13b.md (D13.4) |  |
| b-rossi-and-d-b-hall-variation-of-the-rate-of-decay-of-mesot | B. Rossi and D. B. Hall, "Variation of the rate of decay of mesotrons with momentum", *Phys. Rev.* 59, 223–228 (1941) | Mesotrons (muons) counted at Denver and at Echo Lake, about thirty miles west and higher; the softer group decays about three times faster than the more penetrating one; proper lifetime (2.4 ± 0.3) ×... |  | docs/project/plans/archive/tier13b.md (D13.5) |  |
| d-h-frisch-and-j-h-smith-measurement-of-the-relativistic-tim | D. H. Frisch and J. H. Smith, "Measurement of the relativistic time dilation using μ-mesons", *Am. J. Phys.* 31, 342–355 (1963) | Muons of 0.9950 to 0.9954 c counted on Mount Washington, 563 an hour over six runs, and at sea level in Cambridge, Massachusetts; about 27 an hour expected at sea level without time dilation... |  | docs/project/plans/archive/tier13b.md (D13.6) |  |
| j-c-hafele-and-r-e-keating-around-the-world-atomic-clocks-pr | J. C. Hafele and R. E. Keating, "Around-the-world atomic clocks: predicted relativistic time gains" and "…: observed relativistic time gains", *Science* 177, 166–168 and 168–170 (1972) | Caesium clocks flown round the world on airliners in October 1971. Predicted gain over the ground clocks at the Naval Observatory: eastward −40 ± 23 ns, westward +275 ± 21 ns, of which the... |  | docs/project/plans/archive/tier13b.md (D13.7) |  |
| j-bailey-k-borer-f-combley-h-drumm-f-krienen-f-lange-e-picas | J. Bailey, K. Borer, F. Combley, H. Drumm, F. Krienen, F. Lange, E. Picasso, W. von Ruden, F. J. M. Farley, J. H. Field, W. Flegel and P. M. Hattersley, "Measurements of relativistic time dilatation for positive and negative muons in a circular orbit", *Nature* 268, 301–305 (1977) | Muons stored in a ring at γ = 29.33: mean lives τ⁺ = 64.419(58) μs and τ⁻ = 64.368(29) μs; the time dilation factor agrees with experiment to a fractional 2 × 10⁻³ at 95% confidence; assuming special... |  | docs/project/plans/archive/tier13b.md (D13.8) |  |
| mulan-collaboration-d-m-webber-et-al-detailed-report-of-the | MuLan collaboration (D. M. Webber et al.), "Detailed report of the MuLan measurement of the positive muon lifetime and determination of the Fermi constant", *Phys. Rev. D* 87, 052003 (2013) | Positive muon's mean life at rest 2 196 980.3(2.2) ps |  | docs/project/plans/archive/tier13b.md (D13.9) |  |
| n-ashby-relativity-in-the-global-positioning-system-living-r | N. Ashby, "Relativity in the Global Positioning System", *Living Rev. Relativity* 6, 1 (2003); the frequency also from *GPS World*, "Inside the box: GPS and relativity" | A GPS satellite's clock loses about 7 μs a day by its speed and gains about 45 μs a day by its height in the Earth's potential, about 38 μs a day in all; before launch its frequency is set to... |  | docs/project/plans/archive/tier13b.md (D13.10) |  |
| h-fizeau-comptes-rendus-33-349355-1851-a-a-michelson-and-e-w | H. Fizeau, *Comptes Rendus* 33, 349–355 (1851); A. A. Michelson and E. W. Morley, "Influence of motion of the medium on the velocity of light", *Am. J. Sci.* 31, 377–386 (1886) | Water at 7.059 m/s in two tubes of 1.487 m, light of 526 nm: the fringes moved 0.23 when the flow reversed; repeated in 1886 with the drag coefficient found 0.434 ± 0.02 |  | docs/project/plans/archive/tier13b.md (D13.11) |  |
| t-alvager-f-j-m-farley-j-kjellman-and-i-wallin-test-of-the-s | T. Alväger, F. J. M. Farley, J. Kjellman and I. Wallin, "Test of the second postulate of special relativity in the GeV region", *Phys. Lett.* 12, 260 (1964) | γ-rays from neutral pions moving at 0.99975 c, timed over a known path: their speed is c whatever the source's; in c′ = c + k v, k = (−3 ± 13) × 10⁻⁵ |  | docs/project/plans/archive/tier13b.md (D13.12) |  |
| m-m-rogers-a-w-mcreynolds-and-f-t-rogers-jr-a-determination | M. M. Rogers, A. W. McReynolds and F. T. Rogers Jr., "A determination of the masses and velocities of three radium B beta-particles: the relativistic mass of the electron", *Phys. Rev.* 57, 379 (1940) | Momentum and speed of three groups of β-particles from radium B, each measured, against γ m v |  | docs/project/plans/archive/tier13b.md (D13.13) |  |
| b-p-abbott-et-al-ligo-virgo-fermi-gbm-and-integral-astrophys | B. P. Abbott et al. (LIGO, Virgo, Fermi GBM and INTEGRAL), *Astrophys. J. Lett.* 848, L13 (2017) | GRB 170817A arrived 1.74 ± 0.05 s after the gravitational wave GW170817; the speed of gravity differs from c by between −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ of c |  | docs/project/plans/archive/tier13b.md (D13.15) |  |
| s-carlip-aberration-and-the-speed-of-gravity-phys-lett-a-267 | S. Carlip, "Aberration and the speed of gravity", *Phys. Lett. A* 267, 81–87 (2000) | Without aberration, Newton's gravity would need to travel faster than 2 × 10¹⁰ c; in general relativity aberration is cancelled by velocity-dependent terms |  | docs/project/plans/archive/tier13b.md (D13.16) |  |
| d-cubero-j-casado-pascual-j-dunkel-p-talkner-and-p-hanggi-th | D. Cubero, J. Casado-Pascual, J. Dunkel, P. Talkner and P. Hänggi, "Thermal equilibrium and statistical thermometers in special relativity", *Phys. Rev. Lett.* 99, 170601 (2007) | One-dimensional molecular dynamics of a relativistic gas settles to Jüttner's distribution |  | docs/project/plans/archive/tier13b.md (D13.17) |  |
| j-d-cockcroft-and-e-t-s-walton-proc-r-soc-a-137-229-1932-s-r | J. D. Cockcroft and E. T. S. Walton, *Proc. R. Soc. A* 137, 229 (1932); S. Rainville et al., "A direct test of E = mc²", *Nature* 438, 1096 (2005) | Lithium-7 struck by protons splits into two α-particles carrying about 17 MeV, the mass lost times c²; a direct test of E = m c² from γ-ray wavelengths and ion masses to about 4 × 10⁻⁷ |  | docs/project/plans/archive/tier13b.md (D13.18) |  |
| leonardo-da-vinci-s-notebooks-read-by-i-m-hutchings-leonardo | Leonardo da Vinci's notebooks, read by I. M. Hutchings, "Leonardo da Vinci's studies of friction", *Wear* (2016) | Friction a quarter of the weight |  | docs/project/plans/archive/tier8.md (D8.2) |  |
| l-euler-sur-le-frottement-des-corps-solides-memoires-de-l-ac | L. Euler, "Sur le frottement des corps solides", *Mémoires de l'Académie des Sciences de Berlin* 4 (1748, printed 1750), Eneström E143 | The angle at which a body on a plane begins to slide gives the ratio of friction to load as its tangent; friction in motion is less than friction at rest; an experiment proposed to measure friction... |  | docs/project/plans/archive/tier8.md (D8.3) |  |
| c-a-coulomb-theorie-des-machines-simples-en-ayant-egard-au-f | C. A. Coulomb, *Théorie des machines simples, en ayant égard au frottement de leurs parties et à la roideur des cordages*, the Académie's double prize of 1781, from experiments at the arsenal of Rochefort; printed in *Mémoires de mathématique et de physique présentés à l'Académie royale des sciences par divers savans* 10 (1785) | Friction nearly proportional to the load, over woods, iron and copper, dry and with water, olive oil, tallow, axle grease and soot; static friction of wood rising with the time of repose, over... |  | docs/project/plans/archive/tier8.md (D8.4) |  |
| attributed-to-coulomb-1785-by-a-secondary-summary | attributed to Coulomb (1785) by a secondary summary | Static coefficients after long repose: pine on pine 0.56, oak on pine 0.66, elm on elm 0.46, oak on oak 0.43 |  | docs/project/plans/archive/tier8.md (D8.5) |  |
| s-vince-on-the-motion-of-bodies-affected-by-friction-phil-tr | S. Vince, "On the motion of bodies affected by friction", *Phil. Trans. R. Soc.* 75, 165–189 (1785), read 25 November 1784, doi 10.1098/rstl.1785.0010 | A body drawn along a plane by a falling weight: the friction of hard bodies in motion is a uniformly retarding force | https://doi.org/10.1098/rstl.1785.0010 | docs/project/plans/archive/tier8.md (D8.6) |  |
| a-morin-nouvelles-experiences-sur-le-frottement-faites-a-met | A. Morin, "Nouvelles expériences sur le frottement, faites à Metz en 1831, 1832 et 1833", *Mémoires présentés par divers savants à l'Académie des Sciences* (1833 and 1835) | Oak on oak, dry: fibres parallel μ_s 0.62, μ_k 0.48; fibres crossed μ_s 0.54, μ_k 0.32 |  | docs/project/plans/archive/tier8.md (D8.7) |  |
| tables-in-r-l-weber-k-v-manning-and-m-w-white-college-physic | tables in R. L. Weber, K. V. Manning and M. W. White, *College Physics*, 4th ed. (McGraw-Hill), as compiled by G. Elert's *Physics Factbook*; the CRC *Handbook of Chemistry and Physics* prints a table of coefficients taken from D. D. Fuller in the *American Institute of Physics Handbook*, 3rd ed. (1972) | Mild steel on mild steel, dry: static 0.74, sliding 0.57 |  | docs/project/plans/archive/tier8.md (D8.8) |  |
| j-j-de-koning-g-de-groot-and-g-j-van-ingen-schenau-ice-frict | J. J. de Koning, G. de Groot and G. J. van Ingen Schenau, "Ice friction during speed skating", *J. Biomechanics* 25(6), 565–571 (1992) | A steel speed skate on ice: mean coefficient 0.0046 on the straights, 0.0059 in the curves, measured with instrumented skates during skating |  | docs/project/plans/archive/tier8.md (D8.9) |  |
| a-fall-b-weber-m-pakpour-n-lenoir-n-shahidzadeh-j-fiscina-c | A. Fall, B. Weber, M. Pakpour, N. Lenoir, N. Shahidzadeh, J. Fiscina, C. Wagner and D. Bonn, "Sliding friction on wet and dry sand", *Phys. Rev. Lett.* 112, 175502 (2014) | Sliding friction of a sledge on sand falls as water is added, to about half the dry pulling force at the right water content, and rises again with more water |  | docs/project/plans/archive/tier8.md (D8.10) |  |
| g-j-forkenbrock-m-flick-and-w-r-garrott-a-comprehensive-ligh | G. J. Forkenbrock, M. Flick and W. R. Garrott, "A comprehensive light vehicle antilock brake system test track performance evaluation", SAE Technical Paper 1999-01-1287 (NHTSA's Light Vehicle ABS Research Program) | Stops with ABS shorter than with the wheels locked on most surfaces; on loose gravel, 27.2% longer on average |  | docs/project/plans/archive/tier8.md (D8.11) |  |
| w-lewin-mit-8-01-fall-1999-lecture-8-frictional-forces-recor | W. Lewin, MIT 8.01 Fall 1999, Lecture 8, "Frictional Forces", recorded 24 September 1999 | A block on a tilted plane slides at an angle read on camera; μ_s = tan θ |  | docs/project/plans/archive/tier8.md (D8.13) |  |
| m-g-calkin-and-r-h-march-the-dynamics-of-a-falling-chain-i-a | M. G. Calkin and R. H. March, "The dynamics of a falling chain: I", *Am. J. Phys.* 57, 154–157 (1989) | The free end of a falling folded chain accelerates faster than g |  | docs/project/plans/archive/tier8.md (D8.14) |  |
| g-galileo-to-guidobaldo-del-monte-padua-29-november-1602 | G. Galileo to Guidobaldo del Monte, Padua, 29 November 1602 | Pendulums of one length swing in equal times whatever their arcs, the "admirable property" |  | docs/project/plans/archive/tier9.md (D9.1) |  |
| g-galileo-discorsi-e-dimostrazioni-matematiche-intorno-a-due-2 | G. Galileo, *Discorsi e dimostrazioni matematiche intorno a due nuove scienze* (Leiden, 1638), First Day; S. Drake, "New light on a Galilean claim about pendulums", *Isis* 66, 92–95 (1975), who sets an 80° swing beside a 2° one; R. Ariotti, "Galileo on the isochrony of the pendulum", *Isis* 59 (1968) | Two pendulums of one length, one swinging through arcs of more than 80°, the other through a few degrees, keep the same count, differing by no whole swing and no part of one |  | docs/project/plans/archive/tier9.md (D9.2) |  |
| p-palmieri-a-phenomenology-of-galileo-s-experiments-with-pen | P. Palmieri, "A phenomenology of Galileo's experiments with pendulums", *Brit. J. Hist. Sci.* 42(4), 479–513 (2009) | Galileo's pendulum experiments repeated in 2006 with an apparatus close to the one he describes, with computer models and the texts |  | docs/project/plans/archive/tier9.md (D9.4) |  |
| c-huygens-to-his-father-constantijn-26-february-1665-to-r-mo | C. Huygens to his father Constantijn, 26 February 1665; to R. Moray for the Royal Society, 27 February 1665 (*Œuvres complètes*, vol. V, *Correspondance 1664–1665*) | Two pendulum clocks hung from one beam fall into opposite step; disturbed, they return to it, within about half an hour; "an odd kind of sympathy" |  | docs/project/plans/archive/tier9.md (D9.5) |  |
| m-bennett-m-f-schatz-h-rockwood-and-k-wiesenfeld-huygens-s-c | M. Bennett, M. F. Schatz, H. Rockwood and K. Wiesenfeld, "Huygens's clocks", *Proc. R. Soc. Lond. A* 458, 563–579 (2002) | A replica of the pair, the clocks on a platform on wheels free to roll along a track, the swings recorded by lasers: the opposite step, for the most part, and the same step not |  | docs/project/plans/archive/tier9.md (D9.6) |  |
| h-kater-an-account-of-experiments-for-determining-the-length | H. Kater, "An account of experiments for determining the length of the pendulum vibrating seconds in the latitude of London", *Phil. Trans. R. Soc.* 108, 33–102 (1818), read 29 January 1818 | The pendulum beating seconds at London: 39.13929 inches of Sir George Shuckburgh Evelyn's standard scale |  | docs/project/plans/archive/tier9.md (D9.7) |  |
| kater-1818-as-quoted-in-gravitational-conundrum-confusing-cl | Kater (1818), as quoted in "Gravitational conundrum: confusing clock-rate measurements on the 'First Fleet' from England to Australia", arXiv 2211.11441 (2022) | The same pendulum in a vacuum, at sea level, at 62 °F: 39.13858 inches from knife edge to knife edge |  | docs/project/plans/archive/tier9.md (D9.8) |  |
| f-b-farquharson-published-1949-as-cited-by-d-w-olson-s-f-wol | F. B. Farquharson (published 1949), as cited by D. W. Olson, S. F. Wolf and J. M. Hook, "The Tacoma Narrows Bridge collapse", *Physics Today* 68(11), 64 (2015) | Tacoma Narrows, 7 November 1940: the last oscillations twisted at 12 cycles a minute, a period of 5 s (0.2 Hz), timed by stopwatch |  | docs/project/plans/archive/tier9.md (D9.9), docs/project/plans/archive/tier9.md (D9.10) |  |
| olson-et-al-2015-as-summarised | Olson et al. (2015), as summarised | Vertical waves before the twist at 36 to 38 cycles a minute (0.60 to 0.63 Hz) |  | docs/project/plans/archive/tier9.md (D9.11) |  |
| k-y-billah-and-r-h-scanlan-resonance-tacoma-narrows-bridge-f | K. Y. Billah and R. H. Scanlan, "Resonance, Tacoma Narrows bridge failure, and undergraduate physics textbooks", *Am. J. Phys.* 59(2), 118–124 (1991) | Vortices shed by a 42 mph wind at about 1 Hz, far from the 0.2 Hz twist; the twist was a self-excited oscillation whose growth rose with the wind, and no resonance |  | docs/project/plans/archive/tier9.md (D9.12) |  |
| p-dallard-a-j-fitzpatrick-a-flint-s-le-bourva-a-low-r-m-rids | P. Dallard, A. J. Fitzpatrick, A. Flint, S. Le Bourva, A. Low, R. M. Ridsdill Smith and M. Willford, "The London Millennium Footbridge", *The Structural Engineer* 79(22) (2001); S. H. Strogatz, D. M. Abrams, A. McRobie, B. Eckhardt and E. Ott, "Crowd synchrony on the Millennium Bridge", *Nature* 438, 43–44 (2005) | London's Millennium Bridge, opened 10 June 2000, swayed sideways under its crowds. First lateral modes: 0.49 Hz (central span), 0.77 Hz (south span), 1.05 Hz (north span). Any bridge with a lateral... |  | docs/project/plans/archive/tier9.md (D9.13) |  |
| a-later-paper-s-summary-of-the-millennium-bridge-s-tests | a later paper's summary of the Millennium Bridge's tests | A critical crowd of 160 to 180 walkers, above which they fall into step with the deck |  | docs/project/plans/archive/tier9.md (D9.14) |  |
| the-crc-handbook-of-chemistry-and-physics-table-speed-of-sou | the *CRC Handbook of Chemistry and Physics*, table "Speed of sound in various media" (51st edition, as reprinted by reference sites) | Speeds of sound at room temperature, in m/s, as plane longitudinal (bulk), plane shear, and extensional in thin rods: rolled aluminium 6420, 3040, 5000; mild steel 5960, 3235, 5200; Armco iron 5960... |  | docs/project/plans/archive/tier9.md (D9.15) |  |
| as-summarised-from-an-encyclopaedia-s-history-the-figure-in | as summarised from an encyclopaedia's history; the figure in toises and the observers unverified | The Paris Academy's measurement of 1738: 332 m/s |  | docs/project/plans/archive/tier9.md (D9.17) |  |
| r-c-cross-and-m-s-wheatland-modeling-a-falling-slinky-am-j-p-2 | R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", *Am. J. Phys.* 80(12), 1051–1060 (2012), arXiv 1208.4629; after M. G. Calkin, "Motion of a falling spring", *Am. J. Phys.* 61(3), 261–264 (1993) | A slinky hung from its top and released: its bottom stays at rest until the collapsing top reaches it; the collapse time is typically about 0.3 s |  | docs/project/plans/archive/tier9.md (D9.18) |  |
| i-newton-principia-book-ii-props-4850-and-the-scholium-3rd-e | I. Newton, *Principia*, Book II, Props. 48–50 and the scholium (3rd ed., 1726) | Newton's prediction of the speed of sound in air, 979 ft/s, from the air's springiness under Boyle's law; the third edition raises it to 1142 ft/s by a correction for the "crassitude" of the air's... |  | docs/project/plans/archive/tier9.md (D9.19) |  |
| s-hutzler-g-delaney-d-weaire-and-f-macleod-rocking-newton-s | S. Hutzler, G. Delaney, D. Weaire and F. MacLeod, "Rocking Newton's cradle", *Am. J. Phys.* 72(12), 1508–1516 (2004); F. Herrmann and P. Schmälzle, "Simple explanation of a well-known collision experiment", *Am. J. Phys.* 49(8), 761–764 (1981); E. J. Hinch and S. Saint-Jean, "The fragmentation of a line of balls by an impact", *Proc. R. Soc. Lond. A* 455 (1999) | Newton's cradle: the line of balls breaks up at the first collision, small gaps opening between them, and over many swings all the balls come to move in phase; a simulation with a finite elastic... |  | docs/project/plans/archive/tier9.md (D9.20) |  |
| r-e-berg-pendulum-waves-a-demonstration-of-wave-motion-using | R. E. Berg, "Pendulum waves: a demonstration of wave motion using pendula", *Am. J. Phys.* 59(2), 186–187 (1991) | Pendulum waves: 15 pendulums, a 60 s cycle, the longest swinging 51 times in it and each shorter one once more, the shortest 65 times |  | docs/project/plans/archive/tier9.md (D9.21) |  |
| r-hooke-lectures-de-potentia-restitutiva-or-of-spring-london | R. Hooke, *Lectures de Potentia Restitutiva, or of Spring* (London, 1678) | "Ut tensio sic vis": the power of a spring is in proportion to its stretch; published as an anagram in 1676, solved in 1678 |  | docs/project/plans/archive/tier9.md (D9.22) |  |
| lord-rayleigh-the-theory-of-sound-vol-1-1877-section-to-veri | Lord Rayleigh, *The Theory of Sound*, vol. 1 (1877) (section to verify); "Influence of the mass of the spring on its static and dynamic effects", *Am. J. Phys.* 47, 1076–1078 (1979) (authors Galloni and Kohen; initials unverified); "Effective mass of an oscillating spring", *The Physics Teacher* 45(2), 100 (2007) (authors and year read from a catalogue record) | A spring's own mass adds about a third of itself to the load it carries, measured on partial springs of n of N coils |  | docs/project/plans/archive/tier9.md (D9.23) |  |
| w-lewin-mit-8-03-fall-2004-lecture-10-exam-1-review-breaking | W. Lewin, MIT 8.03 Fall 2004, Lecture 10, "Exam 1 Review, Breaking Wine Glass with Sound" | A wine glass broken by sound, on camera |  | docs/project/plans/archive/tier9.md (D9.24) |  |
| g-galileo-discorsi-1638-first-day-the-page-and-the-wording-s | G. Galileo, *Discorsi* (1638), First Day, the page and the wording; S. Drake, *Isis* 66, 92–95 (1975) | D9.2: Galileo's pendulums at 80° and at a few degrees, keeping the same count |  | docs/project/sources/TO_READ.md |  |
| unidentified | unidentified | D9.3: A replication at 80° and 10°, 30 swings in 1¾ minutes |  | docs/project/sources/TO_READ.md |  |
| p-palmieri-brit-j-hist-sci-42-4-479513-2009 | P. Palmieri, *Brit. J. Hist. Sci.* 42(4), 479–513 (2009) | D9.4: Palmieri's repetitions of Galileo's pendulums, their counts and amplitudes |  | docs/project/sources/TO_READ.md |  |
| c-huygens-uvres-completes-v-m-bennett-et-al-proc-r-soc-lond | C. Huygens, *Œuvres complètes* V; M. Bennett et al., *Proc. R. Soc. Lond. A* 458, 563–579 (2002) | D9.5, D9.6: Huygens's clocks, the half hour to regain the opposite step; the replica's rates |  | docs/project/sources/TO_READ.md |  |
| h-kater-phil-trans-r-soc-108-33102-1818 | H. Kater, *Phil. Trans. R. Soc.* 108, 33–102 (1818) | D9.7, D9.8: Kater's seconds pendulum, 39.13929 in and 39.13858 in, and the inch of Shuckburgh's scale |  | docs/project/sources/TO_READ.md |  |
| olson-et-al-2015 | Olson et al. (2015) | D9.11: The vertical waves before the twist, 36 to 38 cycles a minute |  | docs/project/sources/TO_READ.md |  |
| k-y-billah-and-r-h-scanlan-am-j-phys-59-2-118124-1991 | K. Y. Billah and R. H. Scanlan, *Am. J. Phys.* 59(2), 118–124 (1991) | D9.12: Vortices at about 1 Hz in a 42 mph wind |  | docs/project/sources/TO_READ.md |  |
| an-encyclopaedia-s-history | an encyclopaedia's history | D9.17: The Paris Academy's 332 m/s of 1738, in toises, and its observers |  | docs/project/sources/TO_READ.md |  |
| i-newton-principia-book-ii-prop-50-and-its-scholium-3rd-ed-1 | I. Newton, *Principia*, Book II, Prop. 50 and its scholium (3rd ed., 1726) | D9.19: The measurement Newton set beside his 979 ft/s and 1142 ft/s, and who made it |  | docs/project/sources/TO_READ.md |  |
| s-hutzler-et-al-am-j-phys-72-12-15081516-2004 | S. Hutzler et al., *Am. J. Phys.* 72(12), 1508–1516 (2004) | D9.20: The measured velocities of a cradle's balls |  | docs/project/sources/TO_READ.md |  |
| r-e-berg-am-j-phys-59-2-186187-1991 | R. E. Berg, *Am. J. Phys.* 59(2), 186–187 (1991) | D9.21: Berg's fifteen pendulums, 51 to 65 swings in 60 s |  | docs/project/sources/TO_READ.md |  |
| r-hooke-de-potentia-restitutiva-1678 | R. Hooke, *De Potentia Restitutiva* (1678) | D9.22: Hooke's weights and extensions |  | docs/project/sources/TO_READ.md |  |
| lord-rayleigh-the-theory-of-sound-i-1877-the-section-am-j-ph | Lord Rayleigh, *The Theory of Sound* I (1877), the section; *Am. J. Phys.* 47, 1076 (1979) | D9.23: A spring's own mass adding a third: the measured periods |  | docs/project/sources/TO_READ.md |  |
| w-lewin-mit-8-03-fall-2004-lecture-10 | W. Lewin, MIT 8.03 Fall 2004, Lecture 10 | D9.24: The wine glass's frequency and the sound's level |  | docs/project/sources/TO_READ.md |  |
| d-d-ryutov-plasma-phys-control-fusion-49-b429-2007-the-pdg-l | D. D. Ryutov, *Plasma Phys. Control. Fusion* 49, B429 (2007); the PDG listing | D11a.6: The photon mass below 10⁻¹⁸ eV |  | docs/project/sources/TO_READ.md |  |
| j-j-thomson-cathode-rays-phil-mag-5-44-293316-1897 | J. J. Thomson, "Cathode Rays", *Phil. Mag.* (5) 44, 293–316 (1897) | D11a.10: Thomson's tables of m/e and v, tube by tube and gas by gas, by both methods |  | docs/project/sources/TO_READ.md, docs/project/plans/archive/tier11a.md (D11a.10) |  |
| gufm1-a-jackson-et-al-phil-trans-r-soc-a-358-957-2000 | gufm1, A. Jackson et al., *Phil. Trans. R. Soc. A* 358, 957 (2000) | D11a.14: The horizontal field at Copenhagen in 1820 |  | docs/project/sources/TO_READ.md |  |
| j-j-thomson-bakerian-lecture-rays-of-positive-electricity-pr | J. J. Thomson, "Bakerian Lecture: Rays of positive electricity", *Proc. R. Soc. A* 89, 1–20 (1913) (the publisher's PDF answered 403) | D11a.16: Thomson's positive-ray parabolas of neon (1912, 1913): the fields, the plate's distance, the parabolas' places and the faint line at 22 |  | docs/project/sources/TO_READ.md |  |
| j-c-maxwell-ed-electrical-researches-1879-art-218-to-235-the | J. C. Maxwell (ed.), *Electrical Researches* (1879), Art. 218 to 235; the OCR of Internet Archive `electricalresear00caveuoft` was fetched and not yet read for the figures | D11a.18: Cavendish's globe and hemispheres: their diameters and his electrometer's least reading |  | docs/project/sources/TO_READ.md |  |
| ann-phys-68-11-1922-the-tables | *Ann. Phys.* 68, 11 (1922), the tables | Eötvös, Pekár and Fekete's limits, about 5 × 10⁻⁹ |  | docs/project/sources/TO_READ.md |  |
| phil-trans-108-1818-the-later-pages-and-kater-s-1819-paper-t | *Phil. Trans.* 108 (1818), the later pages and Kater's 1819 paper; the Imperial Standard Yard's relation to Bird's yard | Kater's 39.13929 in (Tier 9's D9.7) and the inch of Shuckburgh's scale in terms of today's |  | docs/project/sources/TO_READ.md |  |
| phil-trans-3-no-43-1669-pp-864-to-868-and-no-46-huygens-a-su | *Phil. Trans.* 3, no. 43 (1669), pp. 864 to 868, and no. 46 (Huygens, "A Summary Account of the Laws of Motion") | Wren's pendulum trials (Rooke's, 1660s) and the rules of Wallis, Wren and Huygens on collision |  | docs/project/sources/TO_READ.md |  |
| g-atwood-a-treatise-on-the-rectilinear-motion-and-rotation-o | G. Atwood, *A Treatise on the Rectilinear Motion and Rotation of Bodies* (1784) | Atwood's machine: the weights, the distances and the times of his trials |  | docs/project/sources/TO_READ.md |  |
| s-drake-galileo-at-work-1978-t-b-settle-science-133-19-1961 | S. Drake, *Galileo at Work* (1978); T. B. Settle, *Science* 133, 19 (1961) | Galileo's inclined plane with the water clock: the measured weights of water |  | docs/project/sources/TO_READ.md |  |
| the-printed-table | the printed table | Kepler's own periods and mean distances, Harmonices Mundi (1619), Book V, Chapter 3 |  | docs/project/sources/TO_READ.md |  |
| the-printed-table-the-same | the printed table (the same) | Newton's guess of the Earth's density, "five or six times" water, Book III, Prop. X |  | docs/project/sources/TO_READ.md |  |
| phil-trans-88-1798-p-520-the-table-the-scan-s-ocr-is-unreada | Phil. Trans. 88 (1798), p. 520, the table (the scan's OCR is unreadable there); Baily, Mem. R. Astron. Soc. 14 (1843) | Cavendish's 29 densities as a table, to estimate σ from their scatter; Baily's 5.448 |  | docs/project/sources/TO_READ.md |  |
| phys-rev-17-26-50-1903-the-tables-m-bell-and-s-e-green-proc | *Phys. Rev.* 17, 26-50 (1903), the tables; M. Bell and S. E. Green, *Proc. Phys. Soc.* 45, 320 (1933), the text | Nichols and Hull's measured pressures, energies and their stated agreement (Tier 4 lesson) |  | docs/project/sources/TO_READ.md |  |
| ptolemy-almagest-vii-2-tr-g-j-toomer-1998-the-page | Ptolemy, *Almagest* VII.2, tr. G. J. Toomer (1998), the page | Hipparchus's Spica, 6° from the autumn equinox, and Timocharis's 8° (Tier 6 lesson) |  | docs/project/sources/TO_READ.md |  |
| m-allen-and-b-allen-arxiv-2202-03034v2-section-vii-names-non | M. Allen and B. Allen, arXiv:2202.03034v2, section VII names none; the first author's IB Internal Assessment (their reference [1]) | The mass, size and make of Allen and Allen's basketball and tennis ball, and the room's air (temperature, pressure) |  | docs/project/sources/TO_READ.md |  |
| a-wind-tunnel-or-free-fall-study-of-the-balls-morrison-2013 | a wind-tunnel or free-fall study of the balls; Morrison (2013) states no scatter in the page read | A measured drag coefficient of a basketball and of a tennis ball over Reynolds numbers 10⁴ to 10⁵, seams and felt included, and the scatter of Schlichting's data about Morrison's correlation |  | docs/project/sources/TO_READ.md |  |
| i-newton-principia-motte-1729-the-scholium-after-corollary-v | I. Newton, *Principia* (Motte, 1729), the Scholium after Corollary VI: the wording | Newton's pendulums: Steel "nearly the same" ratio as wool; cork "something less" |  | docs/project/sources/TO_READ.md |  |
| i-newton-principia-motte-1729-the-scholium-after-corollary-v-2 | I. Newton, *Principia* (Motte, 1729), the Scholium after Corollary VI: the wording (the same Scholium) | Newton's pendulums: How Newton corrected his arcs for the air's resistance, the precision of his chords |  | docs/project/sources/TO_READ.md |  |
| phil-trans-r-soc-3-1668-and-4-1669-the-pages-c-huygens-de-mo | *Phil. Trans. R. Soc.* 3 (1668) and 4 (1669), the pages; C. Huygens, *De motu corporum ex percussione* (1703), Propositions VIII and XI | Huygens and Wren: The pages of Wren's "Lex naturae de collisione corporum" and Huygens's rules in *Phil. Trans.* 3 and 4 (1669); Wallis's paper; whether Wren showed his rules to the Society with... |  | docs/project/sources/TO_READ.md |  |
| s-hutzler-g-delaney-d-weaire-and-f-macleod-am-j-phys-72-1508 | S. Hutzler, G. Delaney, D. Weaire and F. MacLeod, *Am. J. Phys.* 72, 1508–1516 (2004), the figures; F. Herrmann and M. Seitz, *Am. J. Phys.* 50, 977–981 (1982) | Newton's cradle: The balls' measured velocities after the first blow, and the spread over later swings |  | docs/project/sources/TO_READ.md |  |
| r-cross-am-j-phys-75-10091016-2007-w-g-harter-am-j-phys-39-6 | R. Cross, *Am. J. Phys.* 75, 1009–1016 (2007); W. G. Harter, *Am. J. Phys.* 39, 656 (1971) | The ball stack: Measured rebound heights and contact times of two balls dropped together |  | docs/project/sources/TO_READ.md |  |
| nhtsa-ncap-and-euro-ncap-frontal-test-protocols-and-publishe | NHTSA NCAP and Euro NCAP frontal test protocols and published test reports | The crumple zone: Measured barrier-test decelerations and crush distances; the test protocols' speeds |  | docs/project/sources/TO_READ.md |  |
| b-robins-new-principles-of-gunnery-london-1742-the-propositi | B. Robins, *New Principles of Gunnery* (London, 1742), the propositions on the pendulum | Robins's ballistic pendulum: His balls' and pendulum's masses, the chords, and the speeds he found (about 1700 ft/s in a search summary) |  | docs/project/sources/TO_READ.md |  |
| p-l-m-de-maupertuis-la-figure-de-la-terre-1738-and-his-memoi | P.-L. M. de Maupertuis, *La figure de la terre* (1738), and his memoir in the *Mémoires de l'Académie royale des sciences* for 1737; the latitudes of Picard's arc, J. Picard, *Mesure de la terre* (1671) | Maupertuis's flattening, about 1/178, from the Lapland degree and Picard's |  | docs/project/sources/TO_READ.md |  |
| l-iess-et-al-nature-555-220222-2018-the-table-of-zonal-harmo | L. Iess et al., *Nature* 555, 220–222 (2018), the table of zonal harmonics | Jupiter's J2 from Juno, about 14 696 × 10⁻⁶ |  | docs/project/sources/TO_READ.md |  |
| s-marius-mundus-iovialis-nuremberg-1614-the-table-of-periods | S. Marius, *Mundus Iovialis* (Nuremberg, 1614), the table of periods; A. O. Prickard's translation, *The Observatory* 39 (1916), 367–381, 403–412, 443–452, 498–503 | Marius's periods and distances of the four moons (1614) |  | docs/project/sources/TO_READ.md |  |
| his-notes-of-the-satellites-le-opere-di-galileo-galilei-ediz | his notes of the satellites, *Le opere di Galileo Galilei*, Edizione Nazionale, vol. III part 2 | Galileo's own distances of the moons, in semi-diameters of Jupiter (1611–1612) |  | docs/project/sources/TO_READ.md |  |
| j-kepler-epitome-astronomiae-copernicanae-book-iv-part-2-162 | J. Kepler, *Epitome astronomiae Copernicanae*, Book IV, part 2 (1621) | Kepler's check of the 3/2 power on the Jovian moons, with Marius's figures |  | docs/project/sources/TO_READ.md |  |
| d-k-yeomans-and-t-kiang-mnras-197-633-to-646-1981 | D. K. Yeomans and T. Kiang, *MNRAS* 197, 633 to 646 (1981) | Halley's comet's non-gravitational delay, a few days a revolution |  | docs/project/sources/TO_READ.md |  |
| u-j-le-verrier-recherches-sur-les-mouvements-de-la-planete-h | U. J. Le Verrier, *Recherches sur les mouvements de la planète Herschel (dite Uranus)* (Paris, 1846; Connaissance des temps for 1849, additions) | Le Verrier's full memoir, its equations of condition and the 33 grouped residuals before the fit |  | docs/project/sources/TO_READ.md |  |
| comptes-rendus-22-1846 | *Comptes rendus* 22 (1846) | Le Verrier's memoir of 1 June 1846, the place 325° in his own words |  | docs/project/sources/TO_READ.md |  |
| j-g-galle-astronomische-nachrichten-25-1847-and-encke-s-lett | J. G. Galle, *Astronomische Nachrichten* 25 (1847), and Encke's letter in the same volume | Galle's discovery report and his observed right ascension and declination |  | docs/project/sources/TO_READ.md |  |
| a-bouvard-tables-astronomiques-de-jupiter-de-saturne-et-d-ur | A. Bouvard, *Tables astronomiques... de Jupiter, de Saturne et d'Uranus* (Paris, 1821), introduction | Bouvard's own words on the ancient observations |  | docs/project/sources/TO_READ.md |  |
| unpublished-described-by-challis-mnras-7-145-1846 | unpublished; described by Challis, MNRAS 7, 145 (1846) | Adams's paper of September 1845 left with Challis, and its geocentric place for the end of September |  | docs/project/sources/TO_READ.md |  |
| u-j-le-verrier-comptes-rendus-49-379-1859-s-newcomb-astronom | U. J. Le Verrier, *Comptes rendus* 49, 379 (1859); S. Newcomb, *Astronomical Papers* 1 (1882) | Le Verrier's excess of 38 arcseconds a century (1859) and Newcomb's 43 (1882) |  | docs/project/sources/TO_READ.md |  |
| the-canadian-hydrographic-service-s-record-c-t-o-reilly-r-so | the Canadian Hydrographic Service's record; C. T. O'Reilly, R. Solvason and C. Solomon, "Where are the world's largest tides?", Bedford Institute of Oceanography (2005), cited by name only | Burntcoat Head, Minas Basin: a mean spring range near 14.5 m, an extreme of 16.3 m |  | docs/project/sources/TO_READ.md |  |
| the-1726-latin-and-a-clean-print-of-motte-the-internet-archi | the 1726 Latin and a clean print of Motte; the Internet Archive's OCR garbles both fractions | The Sun's tide in Newton's Prop. 36, Cor., "one Paris foot and 11 1/30 inches", and the Moon's in Prop. 37, Cor. 1, "8 feet and 7 5/22 inches" |  | docs/project/sources/TO_READ.md |  |
| s1-figure-5-3-a-plot-owner-s-question-qm1 | S1 Figure 5-3 (a plot; owner's question QM1) | DM.18, DM.19: The S-IC's thrust, flow and specific impulse against time |  | docs/project/sources/TO_READ.md |  |
| s1-figures-10-2-10-3 | S1 Figures 10-2, 10-3 | DM.5: The pitch program, attitude against time |  | docs/project/sources/TO_READ.md |  |
| msfc-s-saturn-v-aerodynamic-data-for-as-506-to-identify | MSFC's Saturn V aerodynamic data for AS-506 (to identify) | DM.7: The Saturn V's axial force coefficient against Mach number, and its reference area |  | docs/project/sources/TO_READ.md |  |
| s1-figure-10-1 | S1 Figure 10-1 | DM.9 to DM.12: The record's σ on the ascent's speeds: trajectory minus platform velocity |  | docs/project/sources/TO_READ.md |  |
| s2-section-8-8 | S2 section 8.8 | DM.25, DM.31: The SPS thrust and flow on each burn |  | docs/project/sources/TO_READ.md |  |
| rocketdyne-f-1-and-j-2-engine-data-to-identify | Rocketdyne F-1 and J-2 engine data (to identify) | —: The F-1's sea-level and vacuum thrust and nozzle exit area; the J-2's exit area |  | docs/project/sources/TO_READ.md |  |
| iers-eop-c04-series | IERS EOP C04 series | —: UT1 − UTC for 16 to 24 July 1969 |  | docs/project/sources/TO_READ.md |  |
| s1-and-s2-s-trajectory-definitions | S1 and S2's trajectory definitions | —: The reference ellipsoid of the Apollo records (Fischer 1960) and its constants |  | docs/project/sources/TO_READ.md |  |
| f-g-lemoine-et-al-geophys-res-lett-41-3382-2014-iers-2010-or | F. G. Lemoine et al., *Geophys. Res. Lett.* 41, 3382 (2014); IERS 2010 or EGM2008 | —: The Moon's J₂, C₂₂ and their σ; the Earth's J₃ |  | docs/project/sources/TO_READ.md |  |
| chandler-and-smith-j-spacecraft-rockets-4-898-1967-graves-an | Chandler and Smith, *J. Spacecraft Rockets* 4, 898 (1967); Graves and Harpold, NASA TN D-6725 (1972) | —: The Saturn V's iterative guidance mode and its cycle time; the Apollo entry guidance |  | docs/project/sources/TO_READ.md |  |
| s3-earth-parking-orbit-table-s2-section-5 | S3, Earth Parking Orbit table; S2 section 5 | —: Apollo 11's parking orbit as recorded (a = 6 562.8 km and i = 32.52° are the plan's, item 9), and any tracked rate of its node |  | docs/project/sources/TO_READ.md |  |
| e-achenbach-j-fluid-mech-54-565-1972-h-schlichting-boundary | E. Achenbach, *J. Fluid Mech.* 54, 565 (1972); H. Schlichting, *Boundary-Layer Theory*, the sphere's curve | The scatter of measured C_d of smooth spheres between Re = 10⁴ and 2 × 10⁵ (about 0.4 to 0.5 across experiments, from memory) |  | docs/project/sources/TO_READ.md |  |

## Part 2: Claims left open

### History road-tree nodes, by lane folder

#### docs/book/history/nodes/13-mathematics/archimedes-method-and-exhaustion.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The polygon procedure by which these bounds are reached, and the relation of exhaustion to Euclid's Book XII, are not yet drawn from a read text (unverified). |

#### docs/book/history/nodes/13-mathematics/babylonian-sexagesimal-computation.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | The Babylonian number system was sexagesimal, base 60, with a positional notation in which a digit's value depends on its place (unverified). |
| 18 | Tables of reciprocals give, for each number whose only prime factors are 2, 3 and 5, a finite sexagesimal reciprocal, while the reciprocals of numbers such as 7 and 11 do not terminate (unverified). |
| 18 | The tablet YBC 7289, of the Old Babylonian period, gives the square root of 2 in four sexagesimal figures, 1;24,51,10, a value that is accurate to about six decimal places and is the closest three-place sexagesimal approximation to the root (unverified). |
| 18 | The tablet's date and its diagonal computation are argued from the context of the other Old Babylonian texts (unverified). |

#### docs/book/history/nodes/13-mathematics/calculus-newton-leibniz.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | Newton's Philosophiae naturalis principia mathematica of 1687 opens its first section with lemmas under the Latin heading De methodo rationum primarum et ultimarum, the method of first and last ratios, and the section then uses that method in its propositions (unverified: the propositions were not read). |
| 18 | The lemmas' content, and the claim that the method replaces the infinitesimal calculus in the Principia (unverified), are not yet drawn from the text. |
| 18 | Leibniz's Nova methodus of 1684, with its differential notation dx and dy, and Newton's method of fluxions, are the two forms that the node takes as its parallel calculi (unverified: neither was read). |
| 18 | The priority dispute between the two men is argued in the historical literature and is not settled by the sources read here (unverified). |

#### docs/book/history/nodes/13-mathematics/calculus-of-variations.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The Bernoullis' public statement of the brachistochrone in 1696, which the front matter dates, is not located in the text read (unverified). |
| 19 | Lagrange's δ, the notation for the variation of a function, appears in the 1811 edition of the Mécanique analytique that was opened, but the notation is not located in the text read (unverified). |

#### docs/book/history/nodes/13-mathematics/complex-and-fourier-analysis.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | Cauchy's integral theorem, which states that the integral of a function of a complex variable around a closed path vanishes when the function is analytic inside that path, belongs to his memoirs from 1825 onward and is not yet drawn from a read text (unverified). |
| 18 | The claim that Fourier's trigonometric expansions represent every integrable function is a later question, and the convergence results on it are not yet drawn from a read text (unverified). |
| 18 | The link between the two analyses, through the later theory of the Fourier transform, is not argued in the sources read here (unverified). |

#### docs/book/history/nodes/13-mathematics/distributions-from-delta-to-schwartz.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The scan's contents confirm the chapters, and the method's rigour is not drawn further here (unverified). |
| 21 | The archive copy that was reached is a later edition, and its text did not open, so the form of the delta in the 1930 book, and the physicist's use of it as a function, are unverified here (unverified). |
| 21 | The node takes the delta as a quantity that physicists used before mathematicians gave it a definition, and that is a claim of the historical literature which the texts read here do not settle (unverified). |
| 23 | Neither text was read in this session, so the definitions, the theorem that the derivatives of a distribution are distributions, and the dates of the two works are bibliographic or unverified here (unverified). |
| 25 | The node takes the history as a case of the choice that item 59 of the owner's notes describes: a mathematical quantity was given physical standing on heuristic grounds first, and the later evidence and the mathematical definition followed (unverified). |
| 30 | Paul A. M. Dirac, The Principles of Quantum Mechanics, a later edition in the archive, text not reached (unverified content): archive.org |
| 31 | Laurent Schwartz, Théorie des distributions (1950 and 1951), no copy was reached in this session (unverified content) |

#### docs/book/history/nodes/13-mathematics/egyptian-mathematics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | Spalinger's study of the papyrus as a historical document (read in its text layer) places the copy in year 33 of the Hyksos ruler Apophis, and the date of about 1550 BCE used here follows that reading together with the standard chronology of the Hyksos period, which is not drawn from the texts (unverified). |
| 18 | The throne-name of the king of the exemplar is written in the line that names it, and Chace's commentary identifies it with the praenomen of Amenemhat III; the scan's text layer is partly garbled at that point, so the identification is read with that caution, and the Middle Kingdom date of the exemplar is unverified here. |
| 20 | The full table, and the rule by which each entry is built, were not counted through here (unverified). |
| 20 | The problems on the division of loaves are read in the transcription, in the form 'the making of loaves... for 10 men', with the total of loaves stated after each; the problems on the division of measures are not read here (unverified). |
| 22 | Spalinger's note cites its edition by Struve (Berlin, 1930) and Peet's review in the Journal of Egyptian Archaeology of 1931, from which the papyrus's description is taken (unverified: the edition was not reached). |
| 22 | Its problem for the volume of a truncated pyramid, the frustum, and the rule the node takes as its case of that volume are not read here, and the agreement of the rule with the general formula for the frustum is unverified. |
| 24 | The node takes Egyptian arithmetic as a method of calculation by unit fractions and tables, and the claim that the method was a practical tradition with no general statement is the historians' reading and is not settled by the texts reached here (unverified). |
| 24 | The start date of about 1900 BCE, from the exemplar, is a lead to verify (unverified). |

#### docs/book/history/nodes/13-mathematics/euler-analysis.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | The book is given the date 1748 in the usual account (unverified: the date is not read in the opened text). |
| 18 | The Introductio's later chapters treat infinite expressions for arcs and sines, a subject which the Kerala series of the earlier node treated in a different tradition (unverified). |
| 18 | The point at which this definition became the basis of the theory of functions is argued in the literature and is not settled by the text read here (unverified). |

#### docs/book/history/nodes/13-mathematics/fibre-bundles-and-gauge-geometry.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The gauge idea, in which the scale of length may change from point to point and the change is a freedom of the theory, is not located in the scan's text under the terms searched (Eichung and the gauge sense of Maßstab), so the passage that states it is unverified here. |
| 21 | The 1929 paper in which Weyl recast the idea in terms of the electromagnetic potential as a connection is a bibliographic claim that the node takes without reading the paper (unverified). |
| 23 | Yang and Mills's Conservation of Isotopic Spin and Isotopic Gauge Invariance is the paper in which a gauge theory of the isotopic spin group is written with a non-abelian connection (the content is unverified). |
| 25 | Wu and Yang's Concept of Nonintegrable Phase Factors and Global Formulation of Gauge Fields is the paper in which the gauge field is set in the language of fibre bundles, with the fields as connections and the phase factors as holonomies (the content is unverified). |
| 25 | The node's use of the bundle dictionary, in which the gauge potential is the connection, is the authors' own statement as the literature reports it (unverified). |
| 27 | The node takes Riemannian geometry as the setting from which the connection is built, and the claim that the bundle language grew out of that setting is not drawn from a read text (unverified). |

#### docs/book/history/nodes/13-mathematics/groups-and-lie-theory.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | Galois's memoir on the conditions for the solubility of equations by radicals is the usual starting point for the group concept, and its date is given as 1831, with a 2023 study of the memoir by Ehrhardt as a bibliographic record (the memoir and the study were not read; the content of the group concept in the memoir is unverified). |
| 20 | The thesis's classification of the simple groups and its use of the Lie algebra are not drawn from the text in this node (unverified). |
| 22 | The archive copy did not open, so the content of the book is unverified here. |
| 22 | Wigner's Gruppentheorie und ihre Anwendung auf die Quantenmechanik der Atomspektren, of 1931, is a bibliographic record only (unverified content). |
| 22 | Harish-Chandra's Infinite irreducible representations of the Lorentz group, in the Proceedings of the Royal Society in 1947, is a bibliographic record, and its content, the representations of the Lorentz group, is not drawn from a read text (unverified). |
| 24 | The programme continues beyond that year, and that part is not surveyed here (unverified). |
| 30 | Hermann Weyl, Gruppentheorie und Quantenmechanik (1928), archive copy not reached (unverified content): archive.org |

#### docs/book/history/nodes/13-mathematics/hilbert-spaces-and-functional-analysis.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | Hilbert's work on integral equations began in the Göttingen papers of 1904 to 1910, which were gathered in the 1912 book Grundzüge einer allgemeinen Theorie der linearen Integralgleichungen (the book's date and its contents are a bibliographic record only, and the papers were not read here; unverified). |
| 20 | The central idea that the node takes from that work is the expansion of a kernel in eigenfunctions of a symmetric operator, and the proof that the spectrum of such an operator is real (unverified). |
| 22 | Hilbert's space, the infinite-dimensional space of square-summable sequences or of square-integrable functions with an inner product and completeness, is named in the historical literature for the Göttingen work and for the axiomatisation that followed it (unverified). |
| 22 | The node does not claim that Hilbert wrote the modern definition; the naming and the attribution are a point of the literature that is not settled here (unverified). |
| 24 | The archive copy did not yield its text, so the book's statements, including its treatment of the spectral theorem and of unbounded operators, are unverified here. |
| 26 | The node's statement that the Hilbert space is the mathematical object the physicist needed is itself the historical claim that the sources argue about, and it is not settled by the texts read here (unverified). |
| 26 | Each theorem named above is treated in the Mathematische Grundlagen only through the reading of the book, which is not yet done (unverified). |
| 30 | David Hilbert, Grundzüge einer allgemeinen Theorie der linearen Integralgleichungen (1912), chapter record through Springer's 1989 reprint, bibliographic only (unverified content): doi.org |
| 31 | John von Neumann, Mathematische Grundlagen der Quantenmechanik (1932), archive copy not reached (unverified content): archive.org |

#### docs/book/history/nodes/13-mathematics/indian-sine-tables.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | Bhāskara I's commentary on the Āryabhaṭīya and his rational approximation to the sine are not yet drawn from a read text (unverified), and the date of 629 in the front matter is unverified. |

#### docs/book/history/nodes/13-mathematics/islamic-algebra.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | Daoud S. Kasir's 1931 English translation, The Algebra of Omar Khayyam, presents the algebra of Khayyam, who came later in the tradition (unverified: the translation's text was not read, and the title is the only part seen). |

#### docs/book/history/nodes/13-mathematics/kerala-series.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | The Yuktibhāṣā of Jyeṣṭhadeva, which Bag names as quoting Mādhava, is where the proofs are given (unverified: the Yuktibhāṣā's text was not readable in the opened source). |
| 18 | That the tan series is the arctangent series (unverified). |
| 18 | Whether Europe received these series from Kerala or found similar series on its own is argued in the literature, and this skeleton has not read either side (unverified). |

#### docs/book/history/nodes/13-mathematics/nine-chapters-and-liu-hui.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | Lam Lay-Yong and Ang Tian Se's Fleeting Footsteps treats the conception of arithmetic and algebra in ancient China (unverified: the title is the only part read). |

#### docs/book/history/nodes/13-mathematics/non-euclidean-and-riemannian-geometry.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | The lecture's date of 1854 and the later development of non-Euclidean spaces are not yet drawn from a read text (unverified). |

#### docs/book/history/nodes/13-mathematics/numerical-analysis.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | The difference formulae that Newton used in the Principia's time, and the interpolation formulae in Gauss's unpublished notes, are the subject of the historical literature and are not drawn from a read text in this node (unverified). |
| 20 | The start date of 1676 is a lead to verify and is not drawn from a read text here (unverified). |
| 22 | The Crossref record gives the journal, Mathematische Annalen, the volume 46, the pages 167 to 178, and the date of 1895; the paper was not read, so its statements are unverified. |
| 22 | Its record was not reached through Crossref in this session, and the attribution is unverified here. |
| 24 | The Crossref record gives the Bulletin of the American Mathematical Society, the volume 53, the pages 1021 to 1099, and the date of 1947 (bibliographic record only; the paper was not read, so its treatment of the rounding of intermediate results is unverified). |
| 26 | The book's content, including the backward error analysis, is therefore unverified here. |
| 26 | The node's statement that Wilkinson's method is the backward error analysis is the literature's account and is not drawn from a read passage (unverified). |
| 28 | That reading is the historians' and is not settled here (unverified). |

#### docs/book/history/nodes/13-mathematics/probability-and-statistics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The definition of equally possible cases is a matter the text treats at length, and it is not drawn further here (unverified). |
| 21 | The derivation of the normal law of errors from the principle is the subject the node takes from the Theoria motus and does not draw from the read passages (unverified). |
| 23 | The English translation, Foundations of the Theory of Probability, was reached as an archive copy, but its text did not open in this session, so the axioms and their statement are unverified here (unverified). |
| 25 | The reprint of the paper in 2018 is a bibliographic record (unverified content), and the paper's definition is not drawn from a read text (unverified). |
| 27 | The claim that the four form one line of development is the historians' claim and is not settled here (unverified). |
| 33 | Andrey Kolmogorov, Foundations of the Theory of Probability, English translation, archive copy not reached (unverified content): archive.org |
| 34 | P. C. Mahalanobis, On the Generalised Distance in Statistics (1936), reprint record only (unverified content): doi.org |

#### docs/book/history/nodes/13-mathematics/tensor-calculus.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | Ricci and Levi-Civita's Méthodes de calcul différentiel absolu et leurs applications appeared in 1900, by the date of the journal's Crossref record (bibliographic record only; the paper was not read, so its statements and its notation are unverified). |
| 20 | Its treatment of the invariant derivative is not drawn from a read text (unverified). |
| 22 | The archive copies reached in this session did not open as a text, so the book's content is unverified here. |
| 24 | Grossmann and Einstein's Entwurf einer verallgemeinerten Relativitätstheorie und einer Theorie der Gravitation, of 1913, has a physical part by Einstein and a mathematical part by Grossmann, and it takes its tensor calculus from the Ricci and Levi-Civita paper (unverified). |
| 24 | The archive item for an English transcript of the article was reached, but only its details page opened, so the article's content is not drawn from a read text (unverified). |
| 24 | The Crossref record for the Teubner DOI gives a date later than 1913, which is not reconciled in this node (unverified). |
| 26 | Both links are structural, and the historical claim that Ricci built on Riemann is not drawn from a read text (unverified). |
| 28 | The publication of 1916 and its later history are not drawn from a read text (unverified). |
| 33 | Tullio Levi-Civita, The Absolute Differential Calculus (1926), archive copy not reached (unverified content): archive.org |
| 34 | Albert Einstein and Marcel Grossmann, Entwurf einer verallgemeinerten Relativitätstheorie und einer Theorie der Gravitation (1913), Teubner record, bibliographic only (unverified content): doi.org |
| 35 | Albert Einstein and Marcel Grossmann, Outline of a Generalized Theory of Relativity and of a Theory of Gravitation, an English transcript on archive.org, details page only (unverified content): archive.org |

#### docs/book/history/nodes/13-mathematics/vectors-and-quaternions.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | A quaternion is a scalar with a vector, and its product is not commutative; the rules of that product are the subject of the Elements and are not drawn further in this node (unverified). |
| 22 | The calculus of extension of 1844 is not drawn further in this node (unverified). |
| 26 | The date of the volume is not settled by the scan (unverified). |
| 26 | The Nature review of 1893, Quaternions and Vector Analysis, is a bibliographic record only, and its content is not drawn (unverified). |
| 34 | Josiah Willard Gibbs, Quaternions and Vector Analysis, Nature (1893), bibliographic record only (unverified content): doi.org |

#### docs/book/history/nodes/3-matter/greek-atomism.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 24 | The text gives no measure of any atom's size, mass or speed, so every quantitative reading of these atoms is (unverified) here. |
| 26 | How the lane 4 node draws that link is (unverified) here. |
| 28 | The fragments of Democritus's own books are collected in the editions of Diels and Kranz, and the Epicurean and Latin versions of atomism, by Epicurus and Lucretius, are (unverified) here: no text of either was opened for this survey. |
| 28 | Furley's study of the Greek atomists argues on the division of doctrine between Leucippus and Democritus; that argument is (unverified), since only the publisher record of the book was opened. |

#### docs/book/history/nodes/3-matter/vaisesika-atomism.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 23 | The sūtra's account of how atoms combine into pairs and triads is (unverified) here, since the chapter that treats the atom theory was read only in the editor's summary. |
| 25 | The comparison is drawn from the two texts as they stand; any line of influence between them is (unverified). |
| 27 | The dating of the sūtra is argued and wide, and the commentaries of Praśastapāda and later writers, and the school's transmission to the early modern period, are (unverified) here. |

#### docs/book/history/nodes/4-light/euclid-ptolemy-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | Its date of about 300 BCE is (unverified). |
| 19 | The steps of his angles and the media he measured are (unverified), since Smith's 1996 translation could not be opened. |

#### docs/book/history/nodes/4-light/fermat-least-time.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The date of the tract (1662) and of the printing (1679) are (unverified) here. |
| 19 | The modern form of the principle is least time, and the word time in Fermat's own passage is (unverified). |
| 19 | The result that the minimum gives Snell's sine law, and that the minimum is taken over the path's time or length, is (unverified) in the text read here. |

#### docs/book/history/nodes/4-light/huygens-wave-theory.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The date of the reading of the Traité before the Académie (1678) is (unverified). |
| 19 | The numbers of his measurements are (unverified) here. |

#### docs/book/history/nodes/4-light/ibn-al-haytham-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 131 | law of sines (the article was not opened for this survey; the claim is marked unverified). |

#### docs/book/history/nodes/4-light/ibn-sahl-and-al-kindi.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | Al-Kindi, in the ninth century, wrote a treatise on optics, De aspectibus, known through its Latin translation; its content is (unverified) here, since no text of it was read. |
| 19 | Ibn Sahl, a mathematician of the late tenth century (unverified), wrote on burning mirrors and lenses, and Rashed reconstructed from that work a law in which the ratio of the sines of the angles of incidence and refraction is constant (unverified). |
| 19 | The dates and the attribution of the law to Ibn Sahl by Rashed are (unverified) here. |

#### docs/book/history/nodes/4-light/kepler-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The Latin wording is read from OCR and is (unverified) in its detail. |
| 19 | Kepler's treatment of the lens, of the humours and of the retina in the modern sense is (unverified) here. |
| 19 | The paralipomena is the work that the lens equation and the account of the astronomical optics both rest on in Kepler's later work (unverified). |

#### docs/book/history/nodes/4-light/laser-physics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | Its circuit, the gain, the number of molecules and the measured linewidth are (unverified), since the text was not read. |
| 20 | A fuller paper of 1955, "The Maser—New Type of Microwave Amplifier, Frequency Standard, and Spectrometer", appeared in Physical Review 99; its record was opened and its content is (unverified). |
| 22 | Basov and Prokhorov in the Soviet Union are named as working on the same principle at about the same time (unverified). |
| 22 | No record of their paper was opened for this survey, so the journal, the date, the form of the device and the priority between the groups are (unverified). |
| 24 | The proposals as made in the 1958 paper itself are (unverified). |
| 26 | The pumping and the cavity of the device are (unverified) beyond this abstract. |
| 28 | The stimulated emission on which all these devices rely is the process that Einstein's treatment of radiative transitions named, as an emission proportional to the density of radiation (unverified: the treatment was not opened). |
| 28 | The quantum of light, as set out in the light-quanta node, is the link from that node to this one, and the spectroscopy of the spectral-analysis node is the link through the molecular spectrum that the 1954 oscillator used (unverified in its detail). |

#### docs/book/history/nodes/4-light/light-quanta.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The paper was opened only as a bibliographic record, so its wording, its derivation and the terms of the law are (unverified). |
| 21 | The record names the paper and its volume, but the text is (unverified) here: the apparatus, the metals, the stopping potentials and the value Millikan found for h are not read, and no number from the paper is given in this survey. |
| 21 | A companion note of the same year, "Einstein's Photoelectric Equation and Contact Electromotive Force", is listed in the sources; its argument is (unverified). |
| 23 | The formula, the constants and the measured shifts are (unverified) here, since the text was not opened. |
| 23 | A corpuscular reply to the same problem by Jauncey, printed in Physical Review in the same year, is listed in the sources and its content is (unverified). |
| 25 | That the wave account explained interference, polarisation and diffraction, and that the quantum account was not used for those phenomena in these papers, is (unverified) here, since the wave-theory texts of the period were not reread for this survey. |

#### docs/book/history/nodes/4-light/luminiferous-aether.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | Its partial carrying along by moving matter, which Fresnel named the entrainment (entraînement), is a passage in the same volume that the text states at length (the coefficient itself is (unverified) here). |
| 19 | Fizeau's note of 1851, in the Comptes rendus of that year, is titled as a discussion of the hypotheses about the luminous aether and of an experiment that appears to show that the motion of bodies changes the speed at which light travels within them; the experiment itself is (unverified) in detail, since only the index entry was read. |
| 19 | The Michelson and Morley test of 1887, which sought an effect of the Earth's motion through the aether, and its null result, are (unverified) here, since the text of the paper was not available. |

#### docs/book/history/nodes/4-light/mohist-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The dates of the texts (unverified) and the reading of A.C. Graham's edition (unverified) are not confirmed here, since the Graham text could not be opened in full. |

#### docs/book/history/nodes/4-light/newton-opticks.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The date of the first paper of 1672 and the reading of the fits as periodic are (unverified) here, since the 1672 paper was not read. |

#### docs/book/history/nodes/4-light/nonlinear-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | The experiment's crystal, its orientation, the wavelength of the ruby beam and the measured intensity of the second harmonic are (unverified), since the letter's text was not opened. |
| 22 | Their contents are (unverified). |
| 24 | The paper's treatment of the polarisation of a medium with a nonlinear response, and the relations it derives between the waves that interact in the crystal, are (unverified), since its text was not read. |
| 26 | The intense beam of a laser is the condition of the effect, since the second harmonic is weak at ordinary intensities (unverified), and the laser node gives the history of that source. |
| 28 | The end date of the node, 1965, is the date of the book, and the book's date and content are (unverified). |

#### docs/book/history/nodes/4-light/nyaya-vaisesika-light.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The scholarly sources on the school give tejas as one of the five gross elements, with the warmth and the visible form that belong to it (unverified: no secondary source on the school was read in full for this survey). |
| 19 | The aphorisms of Kaṇāda, the Vaiśeṣika-sūtra, are the source of the classification; the date of the aphorisms is disputed, and the range given in the start and end fields is (unverified) as a range. |
| 19 | The records of both translations were opened, and the translation of Gough was located in the Internet Archive; the text of its djvu copy could not be retrieved for this survey, so the passages on tejas, light and vision in it are (unverified). |
| 21 | Its text was not retrieved for this survey, so the account of light and vision it gives is (unverified). |
| 21 | The account generally given in the secondary literature is, as reported here, that the eye is made of tejas and perceives by contact between the sense and its object (unverified); the claim that Nyāya and Vaiśeṣika used visual rays in the manner of the Greek extramission theory is (unverified), and the parallel edge to the greek-visual-theories node is drawn for comparison only. |
| 23 | The Nyāya school's theory of perception, with its sense contacts and its four sources of knowledge, is (unverified) in every particular stated here. |
| 23 | The record of the 2024 article on number and its perception in the Nyāya-Vaiśeṣika school was opened as a bibliographic record; its argument is (unverified). |

#### docs/book/history/nodes/4-light/perspectivist-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | Cardona Suárez sets three explanations of refraction, those of Bacon, Pecham and Witelo, side by side; their content is (unverified) here, since the article was read at the level of its abstract and contents. |
| 19 | Witelo's Perspectiva, printed with Alhazen's text in the Opticae thesaurus of 1572, is the work Kepler later took as his starting point (unverified). |
| 19 | The dates in the front matter are (unverified) beyond Needham's. |

#### docs/book/history/nodes/4-light/polarisation-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | Huygens had studied the two rays of double refraction in the crystal of Iceland in the Traité of 1690, and his account of their sides is (unverified) as a statement of polarisation. |
| 19 | The Bartholin observation of 1669 and Malus's law of 1808 are (unverified) here, since no text of either was read. |

#### docs/book/history/nodes/4-light/quantum-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | The summary is not the letter's text, and the apparatus, the detectors and the numbers of the 1956 letter are (unverified). |
| 20 | Their contents are (unverified) here. |
| 22 | Their definitions of the correlation functions, their coherent states and the account of the Hanbury Brown and Twiss effect in them are (unverified), since the texts were not opened. |
| 24 | The equivalence theorem, the representation of the density operator it uses, and the claim of priority over Glauber's account are (unverified) here. |
| 26 | Glauber's February letter and Sudarshan's April letter both appeared in the same year, and both are (unverified) as the source of the representation of the radiation field by a weight over coherent states. |
| 26 | The records do not settle which author first stated which result, and the authors' own statements on the matter are (unverified), since no text of such a statement was opened. |
| 28 | The link to the wave theory of the young-fresnel node is through the interference of the two beams, which the correlation measurement does not require, a point whose treatment in the 1956 letter is (unverified). |

#### docs/book/history/nodes/4-light/raman-scattering.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | The apparatus, the liquids and crystals used, the filters, the shifted lines and their numbers are (unverified), since the letter's text beyond the opening paragraph was not opened. |
| 22 | The part played by Krishnan in the work and in the award is (unverified) here. |
| 24 | The dates of the two observations, which of them came first, and what Landsberg and Mandelstam reported, are (unverified). |
| 24 | The name by which the Soviet literature refers to the effect in crystals is (unverified), and so is the claim that it was observed in the same year as Raman's. |
| 26 | Smekal's theoretical prediction of an inelastic line in the scattered light, made before 1928, is (unverified) here, since no text of it was read. |

#### docs/book/history/nodes/4-light/refraction-snell-descartes.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The date of the manuscript is (unverified). |
| 19 | The modern name, the sine, is (unverified) in this text. |

#### docs/book/history/nodes/4-light/spectral-analysis.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The coincidence with the D line and Kirchhoff's explanation of it as absorption by a cooler vapour in front of a hotter source are (unverified) in detail, since the 1859 paper in which Kirchhoff gave the explanation was not read. |
| 19 | The date of Fraunhofer's first observations, 1814, and the lines he measured are (unverified). |

#### docs/book/history/nodes/4-light/young-fresnel-wave-optics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The observation by Poisson that the wave theory predicts a bright point at the centre of the shadow of a circular disc is in this volume, and the spot's confirmation by Arago is (unverified) here. |
| 19 | The memoir's date of 1818 and the content of its later notes are (unverified) in detail. |

#### docs/book/history/nodes/5-heat/boltzmann-statistical-mechanics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | In a series of papers from 1872 he tried to show that a gas of colliding particles, started out of equilibrium, approaches the velocity distribution that Maxwell had found in 1860, and that a function of the distribution, which the later literature calls H (its name in the 1872 paper is (unverified)), can only decrease. |
| 20 | The texts of Boltzmann's papers were not read for this survey, and the account of their content is therefore (unverified) except where it rests on Maxwell's paper. |
| 22 | The 1872 paper is reprinted in the second volume of the Kinetische Theorie (1970), pages 115 to 225 in the Crossref record (DOI below); the content of the H-theorem there, its statement and its assumptions, is (unverified) here. |
| 24 | Whether the 1877 paper states it, and in what form, is (unverified) here. |
| 26 | The reversibility objection was raised by Loschmidt (1876, unverified). |
| 26 | This answer is (unverified) in the form given here. |
| 28 | The recurrence objection, by Zermelo (1896, unverified), uses Poincaré's theorem that a bounded mechanical system returns arbitrarily near its initial state, so that a closed system must return to a low-entropy state, which contradicts the monotonic growth of entropy. |
| 28 | Boltzmann's reply is that the recurrence times are of an order that the universe cannot match, and that a fluctuation can explain a state of low entropy in a large system (unverified). |
| 30 | Its limit, which Boltzmann himself stated in the 1890s, is that the H-theorem is a theorem about a model, the molecular chaos of a dilute gas, and not about all of nature (unverified). |
| 32 | The programme's own question, why the direction of time is what it is, was not settled in Boltzmann's lifetime and remains a topic of the literature (unverified). |
| 37 | Ludwig Boltzmann, Lectures on gas theory, translated by Stephen G. Brush (Berkeley, 1964); the Internet Archive identifier is fbte-00-lectures-on-gas-theory-ludwig-boltzmann; its text did not return through the stream or download address, so it was not read for this survey: https://archive.org/details/fbte-00-lectures-on-gas-theory-ludwig-boltzmann (unverified: not read). |
| 39 | Loschmidt (1876) and Zermelo (1896) are (unverified): the papers were not opened. |

#### docs/book/history/nodes/5-heat/caloric-theory.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | At Glasgow (unverified) and then at Edinburgh he separated the heat that changes the temperature of a body from the heat that changes its state. |
| 20 | The specific heats that Black compared, as the heat taken up by equal masses of different substances for one degree, are (unverified) here: the passages in the 1803 text were not checked figure by figure. |
| 22 | Lavoisier and Laplace carried the measurement further in their Mémoire sur la chaleur, read to the Académie des sciences in 1783 (unverified). |
| 22 | Their ice calorimeter measured the heat given off by a body as the mass of ice it melted, so that the heat could be read from a weight of water (unverified). |
| 22 | The memoir is not opened for this survey, and its details (the apparatus, the numbers of the experiments, the list of imponderable fluids that accompanied caloric) are (unverified). |
| 22 | A 2007 article on the memoir in Ambix is listed below as a route to it; its content is (unverified). |
| 24 | It did not explain the heat that friction produced, which the caloric theory had to account for by the release of caloric from the metal (unverified: the treatment of Rumford's boring of cannon in the 1790s is not read here). |
| 26 | Its caloric is a material whose quantity can be measured and whose particles repel one another; the repulsion accounts for thermal expansion (unverified: the theory's explanation of expansion as stated by Laplace). |
| 33 | Antoine Lavoisier and Pierre-Simon Laplace, Mémoire sur la chaleur (Paris, 1783; printed in the Mémoires de l'Académie royale des sciences, 1780, published 1784) (unverified: the full text was not opened). Secondary study: https://doi.org/10.1179/174582307x237038 (Ambix, 2007; the article was not opened, its content is (unverified)). |

#### docs/book/history/nodes/5-heat/carnot-and-the-motive-power-of-heat.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | Carnot's training and the book's readership are (unverified) here. |
| 24 | That a reversed cycle returns the caloric to the hot body is (unverified) here. |
| 26 | Clapeyron's Mémoire sur la puissance motrice de la chaleur of 1834 (unverified: the memoir is not opened for this survey) gives the cycle a graphical form in the plane of pressure and volume, which the Thurston text refers to as Clapeyron's graphical construction. |
| 28 | These statements are Thurston's reading of the manuscripts, and the manuscripts themselves are (unverified) here. |
| 30 | The rewriting is told in the node on energy conservation, and it is the point at which the second law of thermodynamics is first stated (unverified). |
| 35 | B. P. É. Clapeyron, Mémoire sur la puissance motrice de la chaleur, Journal de l'École polytechnique, 1834 (unverified: not opened). |
| 36 | Secondary study of the Carnot memoir and its mathematics, Historia Mathematica (1991): https://doi.org/10.1016/0315-0860(91)90464-9 (unverified: the article was not opened). |
| 37 | Secondary study on the Réflexions, Cahiers de Fontenay (1980): https://doi.org/10.3406/cafon.1980.1184 (unverified: the article was not opened). |

#### docs/book/history/nodes/5-heat/energy-conservation-and-the-first-law.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 28 | Thomson's 1851 paper On the dynamical theory of heat, and Clausius's 1850 paper on the moving force of heat, both (unverified) in content and date, are the first theoretical accounts that brought the principle and Carnot's cycle together. |
| 28 | The limit of the principle is the limit of its premise: the first law says nothing of the direction in which energy is transferred, and that is the business of the second law, which the Carnot node introduced and which the same period rewrote (unverified). |
| 30 | The displacement was gradual (unverified: its pace in the chemical community). |
| 37 | Secondary study of Mayer's 1842 paper and the mathematics of the first law, Results in Mathematics (1995): https://doi.org/10.1007/bf03322236 (unverified: the article was not opened). |
| 38 | William Thomson, On the dynamical theory of heat (1851), and Rudolf Clausius, Über die bewegende Kraft der Wärme (1850) (unverified: neither was opened for this survey). |

#### docs/book/history/nodes/5-heat/fourier-analytic-theory-of-heat.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 21 | Articles 140 and 141 express, for the interior of any solid, the quantity of heat that crosses an infinitely small area perpendicular to an axis during an instant, as a function of the temperature and its derivative along that axis, with a conductivity coefficient K. The scan garbles the expression, so its exact form and sign are (unverified) here. |
| 21 | Articles 142 to 145 derive from it the general equation of the movement of heat, whose coefficients are (unverified) here. |
| 23 | The prism is the case the theory reduces to a boundary-value problem, and the later literature solves such problems by series of trigonometric functions, the series that bear Fourier's name (the chapters that treat the series were not read for this survey, so their form is (unverified) here). |
| 25 | The theory's achievements, as the later literature gives them (unverified), were its agreement with the measured cooling of bodies and its method, which carried the analysis of partial differential equations into physics. |
| 25 | The 1822 text was preceded by memoirs that the Académie des sciences did not accept in the form Fourier gave them; the dates and the judgement of the Academy are (unverified) here. |

#### docs/book/history/nodes/5-heat/kinetic-theory-of-gases.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | His Hydrodynamica of 1738 has a tenth section, "De affectionibus atque motibus fluidorum elasticorum, praecipue aeris" (on the affections and motions of elastic fluids, especially air), numbered from §200 in the table of contents (the table of contents numbers the section 200; its body was not read for this survey, so the body is (unverified) here). |
| 19 | Herapath (1820 to 1821) and Waterston (1845 to 1846) are the other early names in the later literature, and their papers are (unverified) here. |
| 21 | Clausius's paper of 1857, Über die Art der Bewegung, welche wir Wärme nennen, in the Annalen der Physik (Crossref DOI below), is the paper that the later literature takes to have introduced the mean free path, the mean distance a particle travels between collisions; the paper was not opened, so that attribution is (unverified). |
| 29 | The kinetic theory is the mechanical basis on which Boltzmann built statistical mechanics, and the distribution of Proposition IV is the state into which, by Boltzmann's argument of 1872 (not opened here), a gas relaxes (unverified in that respect). |

#### docs/book/history/nodes/5-heat/second-law-and-entropy.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 22 | Its content is (unverified) here: the paper was not opened for this survey. |
| 22 | Clausius's 1865 paper introduced the word entropy for the quantity whose change in a reversible process is the heat divided by the temperature, and that naming is (unverified) here. |
| 24 | Kelvin's paper of 1851, On the dynamical theory of heat, put the two laws side by side and drew the consequence that heat, in the cycle, is partly degraded (unverified: the paper was not opened). |
| 24 | Kelvin's statement of the second law, in terms of a cycle that converts heat from one reservoir wholly into work, is the form most textbooks give; its wording and date are (unverified) here. |
| 26 | The heat passing in a reversible cycle, divided by the temperature at which it passes, sums to zero over the cycle, so that the sum defines a state function (unverified: the derivation as Clausius gave it was not read). |
| 26 | That step is the one at which the Carnot cycle became a theorem about a property of the substance; the caloric theory did not supply a temperature scale of this kind (unverified). |
| 28 | The reading of entropy as a measure of disorder is later and is (unverified) here. |
| 32 | Rudolf Clausius, Über die bewegende Kraft der Wärme und die Gesetze, welche sich daraus für die Wärmelehre selbst ableiten lassen, Annalen der Physik 155 (1850), 368 to 397, DOI: https://doi.org/10.1002/andp.18501550306 (the Crossref record was checked; the text was not opened, so the content above is unverified). |
| 33 | William Thomson (Lord Kelvin), On the dynamical theory of heat (Transactions of the Royal Society of Edinburgh, 1851) (unverified: not opened; no link was found through the archive search). |

#### docs/book/history/nodes/6-electromagnetism/bose-millimetre-waves.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The detector described in these papers is a coherer; no galena detector appears in the text opened, and the 25 mm range given in the brief is not found there (unverified). |
| 19 | The 1997 review by Emerson, which treats the work as millimetre-wave research, is not openable here and is cited from Crossref only (unverified). |
| 25 | Daniel T. Emerson, The work of Jagadis Chandra Bose: 100 years of millimeter-wave research, IEEE Transactions on Microwave Theory and Techniques (1997): https://doi.org/10.1109/22.643830 (unverified: the publisher page did not resolve here) |

#### docs/book/history/nodes/6-electromagnetism/coulomb-force-laws.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The dates of the electrical memoirs of the series are not checked here beyond the 1785 volume (unverified). |

#### docs/book/history/nodes/6-electromagnetism/eighteenth-century-electrostatics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 20 | Stephen Gray's experiments on the conduction of electricity along some bodies and not others (unverified: Gray's own papers were not opened for this skeleton) prepared the field. |
| 20 | Heilbron's study of the period is not opened here (unverified). |
| 25 | John L. Heilbron, Electricity in the 17th and 18th Centuries (1979) (unverified: the archive copy has no text in the stream): https://archive.org/details/electricityin17t0000heil |

#### docs/book/history/nodes/6-electromagnetism/faraday-induction-and-lines.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | Faraday later argued in the Philosophical Magazine (1852) that the lines have a physical character of their own; that paper is not opened for this skeleton (unverified), and its treatment belongs to the Maxwell node. |

#### docs/book/history/nodes/6-electromagnetism/galvani-and-volta.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The date of his De viribus electricitatis in motu musculari, given as 1791, is not checked against an opened copy here (unverified). |

#### docs/book/history/nodes/6-electromagnetism/lorentz-electron-theory.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 18 | The papers of 1892 and 1904 on which this rests are not opened here (unverified); the book is the text used. |

#### docs/book/history/nodes/6-electromagnetism/maxwell-electrodynamics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 24 | them (Faraday 1852, pp. 401–428) [unverified: the paper's text was not re-opened; its title, venue and pages were |
| 145 | taught (Hunt 1991). In Germany Hermann von Helmholtz set the question of a test of the displacement current [unverified: no source on the Berlin prize question was opened]; Hertz's |
| 148 | 1890s presented Maxwell's theory with reservations about its mechanical basis [unverified: no source on the French |

#### docs/book/history/nodes/6-electromagnetism/oersted-ampere-electrodynamics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | The force law between two elements is not reproduced here (unverified). |

#### docs/book/history/nodes/6-electromagnetism/weber-electrodynamics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 19 | His 1846 paper on a general fundamental law of electric action (date as in the brief; the title page is not checked here, unverified) gives the force with a constant c, which is the same in every case. |
| 19 | Ampère's force between current elements, which has no velocity terms, is the case against which Weber's added terms are set (unverified here). |
| 19 | The 1856 measurement by Weber and Kohlrausch, which fixed the ratio of electrostatic to electromagnetic units, is not in the 1871 volume opened here and is not checked (unverified). |

#### docs/book/history/nodes/7-continua/archimedes-floating-bodies.md (on origin/wip/history-skel-lane07)

| Line | The claim, quoted |
| ---: | --- |
| 24 | The start date of about 250 BCE in the front matter is a conventional approximation and is not verified here (unverified). |
| 40 | The treatise does not state that reduction, and the error it introduces is not computed in this survey (unverified). |
| 44 | No transmission of On Floating Bodies to the Islamic world is claimed in this survey (unverified). |
| 48 | Later editions and the specialist debates were not read for this survey, so any claim that depends on them is marked unverified. |

#### docs/book/history/nodes/8-spacetime/absolute-space-and-relational-motion.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 21 | The Scholium's account of true and relative motion, and its rotating-vessel experiment, are not read here (unverified). |
| 23 | Leibniz's view, set out in his correspondence with Samuel Clarke of 1715 and 1716, held that space is an order of the coexistence of bodies and time an order of their succession, with no existence apart from the things so ordered (unverified: the letters were not read). |
| 23 | Clarke answered for Newton (unverified). |
| 25 | The 1729 text carries this passage after the Scholium; its wording was located by search and its numbering and full sense are (unverified). |
| 27 | The relational view was not decided by an experiment in the period covered here (unverified). |
| 32 | H. G. Alexander (ed.), The Leibniz-Clarke Correspondence, together with extracts from Newton's Principia and Opticks (Manchester, 1956). The archive.org item was located; its full text was not opened, so every account of the letters is (unverified). Details |

#### docs/book/history/nodes/8-spacetime/michelson-morley-and-lorentz-fitzgerald.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 21 | The apparatus and the earlier experiment of 1881 are (unverified) here. |
| 23 | The formula of that ratio is garbled in the scan, so its exact form is (unverified). |
| 25 | The date and title were confirmed from Crossref; the letter's text was not opened, so its argument is (unverified). |
| 25 | Lorentz's own paper of 1892 on the relative motion of the Earth and the ether, in the Proceedings of the Amsterdam Academy, is not read here (unverified), and so is the Lorentz paper of 1904 that gives the local time (the node lorentz-electron-theory carries that account). |
| 27 | Whether Lorentz's ether was a real medium at rest, and how the contraction was connected to the local time of the 1904 paper, are (unverified) here. |

#### docs/book/history/nodes/8-spacetime/minkowski-spacetime.md (on origin/wip/history-skel-lane08)

| Line | The claim, quoted |
| ---: | --- |
| 24 | The mathematics of the indefinite form in which he expressed that union is (unverified) here. |
| 24 | The German printing of the lecture, in the Physikalische Zeitschrift of 1909 under the title "Raum und Zeit", was not opened (unverified). |

#### docs/book/history/nodes/8-spacetime/special-relativity.md (on origin/wip/history-skel-lane08)

| Line | The claim, quoted |
| ---: | --- |
| 27 | Poincaré's note keeps the electron and the aether of Lorentz's theory and treats the contraction as a consequence of the electron's dynamics (the dynamical derivation is (unverified) in detail, since only the opening of the note was read). |
| 33 | Henri Poincaré, "Sur la dynamique de l'électron", Rendiconti del Circolo Matematico di Palermo 21 (1906). The DOI was confirmed in Crossref; the text was not opened, so its contents are (unverified). DOI |

#### docs/book/history/nodes/9-quanta/bose-einstein-statistics.md (on origin/wip/history-skeleton)

| Line | The claim, quoted |
| ---: | --- |
| 22 | Satyendra Nath Bose taught physics at the University of Dacca in 1924 [unverified: no biography was opened]. |
| 24 | and Einstein translated it into German [unverified: the printed byline was not opened] and placed it in the *Zeitschrift für Physik*, where it appeared in December |
| 27 | derivation as an important advance are reported in the secondary literature [unverified: neither the letter nor the |
| 36 | Planck's law of 1900 [unverified: Planck's paper was not opened; the formula is the standard one] gives the energy density of radiation per unit frequency, |
| 56 | and counted the arrangements as the numbers p₀, p₁, p₂, … of cells holding 0, 1, 2, … quanta [unverified: Bose's text was not opened (Springer and archive.org gave no full text); the notation is as reported, and the counting below is derived here]. In modern language, |
| 69 | With N fixed a chemical potential μ enters [unverified: the 1924 and 1925 texts were not opened; the formulas below are derived here in modern notation], and the mean |
| 85 | [unverified: the phrase in the 1925 paper was not re-opened]. |
| 98 | In 1926 Enrico Fermi, at Florence [unverified], quantised the ideal monatomic gas with Pauli's exclusion principle: no more than |
| 99 | one particle per state [unverified: only the title and pages were opened] (Fermi 1926, *Zeitschrift für Physik* 36, pp. 902–912). |
| 99 | Paul Dirac, at Cambridge [unverified], derived the |
| 107 | Liquid helium below 2.17 K, helium II, flows without measurable viscosity through narrow channels [unverified: no source on helium II's λ point or flow was opened]. In 1938 Fritz |
| 112 | [unverified: the 0.145 g/cm³ density and the figure London himself printed were not re-opened]. The agreement in |
| 118 | At JILA in Boulder [unverified: affiliation not opened], Mike Anderson, Jason Ensher, Michael Matthews, Carl Wieman and Eric Cornell cooled rubidium-87 |
| 124 | Ketterle's group at MIT [unverified: affiliation not opened] reported condensation in sodium in November 1995 (Davis et al. 1995, *Physical Review |
| 125 | Letters* 75, pp. 3969–3973), and Randall Hulet's group at Rice [unverified: affiliation not opened] reported evidence for lithium-7 [unverified: the element is not in the title opened], whose interactions |
| 137 | paper's body, which would say, was not opened [unverified: the meaning and uncertainty of the 2.5 × 10¹² cm⁻³ |
| 140 | Nobel Prize in Physics [unverified: the Nobel announcement was not opened]. |
| 145 | before he sent it to Einstein [unverified]; the statistics carries both names, and the particles that obey it are |
| 146 | called bosons, a name Dirac proposed [unverified]; Bose received no Nobel Prize. |
| 152 | university, its library and Bose's correspondence in Bengali, is thinly covered [unverified: no secondary work on |

### Tier plans and registers

#### docs/project/plans/archive/tier11.md

| Line | The claim, quoted |
| ---: | --- |
| 251 | Q11.5 Who reads the unverified sources an agent with access to Gallica, the Biodiversity Heritage Library, the Royal Society's archive and the APS archive, given the registers' "to read" rows as its brief |

#### docs/project/plans/archive/historical_presets.md

| Line | The claim, quoted |
| ---: | --- |
| 195 | The mine-shaft deflection (Reich, Freiberg 1831; E. H. Hall 1903) plans/tier10.md:94 (D10.24, unverified) none missing a body dropped down a shaft deflecting east of the plumb line by the Coriolis force (the planet may turn, A5.27 re-opening 13); depth and deflection of both experiments to trace |

#### docs/project/plans/history_roadtree.md

| Line | The claim, quoted |
| ---: | --- |
| 190 | claim without a source the verifier could open is marked unverified on the page. |

#### docs/project/plans/archive/tier10.md

| Line | The claim, quoted |
| ---: | --- |
| 73 | could be checked. A figure marked unverified stays out of `simulation/datasets/` until it is checked against the |
| 86 | D10.8 Two double pendulums released alike part as e^(λt): measured λ = 7.5 ± 1.5 s⁻¹ for typical starting states; the authors' simulation of an idealized model, 7.9 ± 0.4 s⁻¹ T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", *Am. J. Phys.* 60, 491–499 (1992) ± 1.5 s⁻¹ and ± 0.4 s⁻¹, their kind to read both figures, from the abstract as search summaries quote it; the apparatus (two physical pendulums: arm lengths, masses, moments of inertia), the starting states and the measuring method to read; a description of aluminium arms about 10.75 inches long found on a demonstration page is unverified as theirs SHINBROTS_PENDULUM; DOUBLE_PENDULUM_TWINS's explainer |
| 91 | D10.13 A pendulum's swing takes the same time whatever its width G. Galileo, *Discorsi e dimostrazioni matematiche intorno a due nuove scienze* (Leiden, 1638), First Day (a claim) the claim, in general terms, from search summaries (Museo Galileo); his words and the widths he named unverified GALILEO_AND_HUYGENS |
| 102 | D10.24 A body dropped down a mine shaft lands east of the plumb line F. Reich, Freiberg (1831); E. H. Hall, *Phys. Rev.* (1903) to read unverified, from memory: shaft depth, deflection and Hall's figures all untraced EASTWARD_FALL once traced |
| 103 | D10.25 The double pendulum's and the hanging chain's normal modes D. Bernoulli, *Comment. Acad. Sci. Imp. Petrop.* 6 (1733, printed 1738) (a theory) unverified, from memory the lesson's story, once traced |
| 104 | D10.26 The phase space of a star in a galaxy's potential, regular at low energy and chaotic above about 1/8 M. Hénon and C. Heiles, *Astron. J.* 69, 73 (1964) (a computation) unverified, from memory HENON_HEILES |
| 998 | Unverified data. Shinbrot's apparatus, Phelps's times, Fulcher and Davis's periods, Kamerlingh Onnes's rates, |

#### docs/project/plans/archive/tier11a.md

| Line | The claim, quoted |
| ---: | --- |
| 52 | A figure marked unverified stays out of `simulation/datasets/` |
| 65 | D11a.9 Parallel currents attract, opposed currents repel; equilibrium (null) experiments fix the force between current elements A.-M. Ampère, *Mémoire sur la théorie mathématique des phénomènes électrodynamiques, uniquement déduite de l'expérience* (1826, printed 1827) (null experiments: no figure) unverified (from memory) PARALLEL_CURRENTS_ATTRACT; the lesson |
| 69 | Phys.* 93, 025010 (2021) as given unverified here (from memory); checked against NIST's table when `simulation/datasets/codata.py` is written. |
| 70 | Trans. R. Soc. A* 358, 957 (2000) the model's unverified (from memory); no figure read OERSTEDS_NEEDLE |
| 681 | Unverified data. Fetches were blocked and the search budget ran out; D11a.9, D11a.10, D11a.12's full table, |

#### docs/project/plans/archive/tier11b.md

| Line | The claim, quoted |
| ---: | --- |
| 44 | search budget ran out before the items marked unverified were reached (the index, *The data*). |
| 49 | D11b.2 A copper disc turned between the poles of a magnet gives a steady current between its axle and its rim M. Faraday, the same series, autumn 1831 none unverified (from memory; the paragraph to locate) FARADAY_DISC |
| 50 | D11b.3 The current induced flows in the direction whose electrodynamic action opposes the motion that induced it H. F. E. Lenz, *Ann. Phys. Chem.* 31, 483 (1834) none unverified (from memory) the lesson; LENZ_REVERSED |
| 51 | D11b.4 A coil's own current, broken, makes a spark larger than a short wire's: self-induction J. Henry, *Am. J. Sci.* 22, 403 (1832) none unverified (from memory) the lesson |
| 52 | Trans. R. Soc. A* 373, 20140473 (2015)); their paper's title and printing from memory, and the factor √2 between Weber's constant and this ratio unverified TWO_BENCH_CONSTANTS_MAKE_A_SPEED; 11c's lesson |
| 53 | D11b.6 The International Annealed Copper Standard: resistivity 1/58 Ω mm²/m at 20 °C the IACS, adopted 1913 (US Bureau of Standards Circular 31) a definition unverified (from memory) every copper ring |
| 54 | D11b.7 A magnet dropped through a vertical copper tube falls at a steady speed far below free fall; the speed measured against the tube's wall thickness C. S. MacLatchy, P. Backman and L. Bogan, "A quantitative magnetic braking experiment", *Am. J. Phys.* 61, 1096 (1993) to read unverified (from memory) MAGNET_THROUGH_A_COPPER_TUBE |
| 55 | D11b.8 A ring of aluminium over a coil carrying alternating current leaps off E. Thomson, 1887 none unverified (from memory) JUMPING_RING |
| 56 | D11b.9 Electrons accelerated to 2.3 MeV by the induced field of a rising magnetic flux D. W. Kerst, *Phys. Rev.* 58, 841 (1940) to read unverified (from memory) BETATRON |
| 470 | Unverified data. D11b.2 to D11b.9 wait for a reader; Weber and Kohlrausch's own uncertainty decides how their |

#### docs/project/plans/archive/tier11c.md

| Line | The claim, quoted |
| ---: | --- |
| 42 | ran out before the items marked unverified (the index, *The data*). |
| 51 | Hist. Exact Sci.* 75, 125–171 (2021) to read the papers and the story, from search summaries; the figures 2.8 × 10⁸ m/s and 1.6 unverified in a primary source HERTZS_STANDING_WAVES |
| 52 | D11c.7 c = 299 792 458 m/s exactly, by the definition of the metre of 1983; the last measurement before it, 299 792 456.2 ± 1.1 m/s the 17th CGPM (1983); K. M. Evenson et al., *Phys. Rev. Lett.* 29, 1346 (1972) ± 1.1 m/s unverified (from memory) the lesson's table |
| 55 | D11c.10 The speed of sound in mild steel: shear waves 3235 m/s; compression waves 5890 to 5960 m/s, depending on the table engineering tables compiled from the *American Institute of Physics Handbook* and others none printed the shear figure, and the disagreement between tables, from a search summary; unverified in a primary table (Kaye and Laby to read) PUSH_A_LONG_ROD's real-material note |
| 56 | Trans. R. Soc.* 35, 637 (1729) to read unverified (from memory) the look-back: the analogy Laplace used |
| 57 | D11c.12 The pressure of light on a mirror, measured P. Lebedew, *Ann. Phys.* 6, 433 (1901); E. F. Nichols and G. F. Hull, *Phys. Rev.* 13, 307 (1901) to read unverified (from memory) the lesson: the field's momentum measured |
| 676 | Unverified data. Fizeau's own figure, Hertz's figures, Evenson's, Bradley's, Lebedew's and the steel's sound |

#### docs/project/plans/archive/tier11d.md

| Line | The claim, quoted |
| ---: | --- |
| 497 | Unverified indices. Water's and air's formulas wait for a reader; the rainbow and the mirage run on labelled |

#### docs/project/plans/archive/tier12.md

| Line | The claim, quoted |
| ---: | --- |
| 75 | A figure marked unverified stays out of |
| 85 | D12.4 Air's coefficient of expansion 0.003665 per degree, the mean of 50 measurements by four procedures; no two gases expand alike H. V. Regnault, *Annales de chimie et de physique* (1841 and 1842), preceded by a note to the Académie, December 1841 to read the figure, the count and the conclusion, from a search summary of a history of Regnault's work ("Regnault, the patient physicist", *Science in the net*); the volumes, pages and the coefficients of other gases unverified GAY_LUSSACS_FLASK |
| 88 | Trans.* 169, 365 (1878), from memory) to read the figure from a search summary; the citation unverified the lesson |
| 89 | Mag.* (3) 26, 369 (1845) (citation from memory) the thermometer's reading, to read the experiment and its null result, from search summaries; the citation unverified JOULES_FREE_EXPANSION |
| 90 | Trans.* 26 (1708), read 18 February 1707/8 the spread of the delays the figure, the method, the distance and the delays, from search summaries (G. Finn's history, 1964; *Acoustics Today*, January 2009); the pages unverified NEWTON_AGAINST_LAPLACE |
| 91 | D12.10 Sound covers 340.8 m in a second at 15.9 °C, by cannon fired in turn from Villejuif and Montlhéry so that the wind cancels, on the nights of 21 and 22 June 1822 the Bureau des Longitudes' commission: F. Arago, G. de Prony and C. Mathieu at Villejuif; J. L. Gay-Lussac, A. von Humboldt and A. Bouvard at Montlhéry; printed in F. Arago, *Œuvres complètes* 11 (a copy on archive.org) to read the observers, stations, nights, temperature and speed, from search summaries; the printed page unverified NEWTON_AGAINST_LAPLACE |
| 92 | D12.11 The ratio of the specific heats of mercury vapour, 1.666, from the spacing of dust figures in a tube of mercury vapour beside a tube of air A. Kundt and E. Warburg, "Über die specifische Wärme des Quecksilbergases", *Ann. Phys. Chem.* 157, 353 (1876) (volume and page from memory) to read the figure and the method, from search summaries; the citation's volume unverified MONATOMIC_GAMMA |
| 93 | Trans. A* 186, 187 (1895) (citation from memory), presented to the Royal Society in January 1895 to read the figure and the conclusion, from search summaries; the citation unverified MONATOMIC_GAMMA |
| 95 | D12.14 Velocity distributions of potassium and thallium atomic beams through a helical-slot velocity selector: "the agreement between the observed distribution and that deduced, on the basis of the assumptions that the distribution in the oven is Maxwellian and that the aperture is ideal, is very good"; a small excess of atoms above the maximum R. C. Miller and P. Kusch, "Velocity distributions in potassium and thallium atomic beams", *Phys. Rev.* 99, 1314–1321 (1955) digitised (2026-10-07): 51 points of runs 97 and 99, from a scan of the figure in arXiv:1312.0166, Figure 6, each sigma the scatter about a smooth curve with a reading error of 0.010 in V and 0.10 in intensity added (`simulation/datasets/miller_kusch.py`) the paper itself unread; the oven temperatures (870 K and 944 K for thallium in secondary sources), the slit and rotor dimensions and the paper's error bars unverified and out (`docs/project/sources/TO_READ.md`) MILLER_KUSCH_BEAM; MILLER_KUSCH_1955 |
| 96 | D12.15 The velocity distribution of a caesium beam measured by its fall in the Earth's gravity I. Estermann, O. C. Simpson and O. Stern, "The free fall of atoms and the measurement of the velocity distribution in a molecular beam of cesium atoms", *Phys. Rev.* 71, 238 (1947) to read the title and citation; the findings unverified ATOMS_FALL_BY_THEIR_SPEED |
| 97 | D12.16 Gamboge grains of radius 2.12 × 10⁻⁷ m and density 1.206 × 10³ kg m⁻³ in water at 15 °C: mean counts 4.00, 1.88, 0.90 and 0.48 per unit volume at heights 5, 35, 65 and 95 μm (100: 47: 22.5: 12) J. Perrin, "Mouvement brownien et réalité moléculaire", *Annales de chimie et de physique* (8) 18, 1–114 (1909), as set in the 41st International Chemistry Olympiad (Cambridge, 2009), theory problems none in the problem; Perrin's counts give a Poisson error the figures from the olympiad's problem, by search summary; Perrin's own page unread, and the series and volume number unverified PERRINS_ATMOSPHERE |
| 102 | I", Los Alamos report LA-1940 (7 November 1955) (a computation) the chain, the date and the recurrence, from search summaries of reviews; the coefficient α = 1/4 is unverified FERMI_PASTA_ULAM_TSINGOU |
| 107 | D12.26 A mirror on a quartz fibre in air of controlled pressure: its Brownian twisting gives Boltzmann's constant E. Kappler, *Ann. Phys.* (1931) to read the experiment, from search summaries; the figure (6.059 × 10²³ for Avogadro's number) and the citation unverified KAPPLERS_MIRROR |
| 110 | Soc. Am.* 93, 2510 (1993) for air; IAPWS-95 for water; J. D. Cox, D. D. Wagman and V. A. Medvedev, *CODATA Key Values for Thermodynamics* (1989) for the solids to read unverified: recalled values, used in this plan's arithmetic only and marked so the lesson's comparisons |
| 127 | Water stirred by a falling weight no warming: stirring creates no caloric warms by the work done, W/(m c) 890 ft lb per lb °F (1845, D12.5) is 4.788 J g⁻¹ K⁻¹; 772.692 (1850, D12.6) is 4.1573 J g⁻¹ K⁻¹ in foot-pounds of standard gravity beside 4.1855 (D12.29, unverified): +14.4%; −0.67% |
| 132 | Speeds in a thallium beam at 870 K (temperature unverified) flux through a pinhole ∝ v³ e^(−mv²/2kT): peak 325.9 m/s; through a helical selector ∝ v⁴ e^(−mv²/2kT): peak 376.3 m/s "very good" agreement, a small excess above the peak (D12.14) to read |
| 142 | 0.03%, where real air's own attraction begins to matter (the second virial coefficient, D12.29, unverified). Joule's |
| 892 | KAPPLERS_MIRROR Stretch: a heavy disc on a Tier 9 spring among argon-like discs holds ⟨½ k_s x²⟩ = ½ k T along each axis, whatever the spring's stiffness (Kappler's mirror, D12.26, unverified). |
| 1084 | Unverified data. Fetches were blocked and the session's search budget ran out while the register was being |
| 1110 | Q13 Who traces the unverified data an agent with access to Gallica, archive.org and the publishers, first Boyle's rows, Joule's 1850 series, Miller and Kusch, Perrin's pages and Regnault's coefficients |

#### docs/project/plans/archive/tier13b.md

| Line | The claim, quoted |
| ---: | --- |
| 80 | figure marked unverified stays out of `simulation/datasets/` until it is checked against the printed source (DATA.md: |
| 85 | Flight times 3.23, 3.08, 2.92, 2.84 and 2.80 × 10⁻⁸ s W. Bertozzi, "Speed and kinetic energy of relativistic electrons", *Am. J. Phys.* 32(7), 551–555 (1964), doi 10.1119/1.1970770; the film *The Ultimate Speed* (Educational Services Inc., 1962) error bars in the paper's figure, to read the paper, its pages, the energies, the 8.4 m, the method and the five v²/c², from search summaries; the flight times are unverified (from memory; they agree with the v²/c² to the printed digits); the calorimetric figure is to read ELECTRONS_AT_THE_ULTIMATE_SPEED; trigger 1 |
| 87 | D13.3 An interferometer with arms of unequal length, watched for months while the Earth's velocity changed: no significant shift R. J. Kennedy and E. M. Thorndike, "Experimental establishment of the relativity of time", *Phys. Rev.* 42, 400–418 (1932), doi 10.1103/PhysRev.42.400 to read the paper and its null result, from search summaries; the arms' difference (16 cm is quoted by some summaries, a path difference of 31.8 cm by another) and the velocity bound the authors draw are unverified THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| 89 | D13.5 Mesotrons (muons) counted at Denver and at Echo Lake, about thirty miles west and higher; the softer group decays about three times faster than the more penetrating one; proper lifetime (2.4 ± 0.3) × 10⁻⁶ s B. Rossi and D. B. Hall, "Variation of the rate of decay of mesotrons with momentum", *Phys. Rev.* 59, 223–228 (1941) ± 0.3 μs the paper, the two sites, the factor of three and the lifetime, from search summaries; the sites' altitudes (1616 m and 3240 m) are unverified the lesson's history |
| 90 | The sea-level count is given as 408 an hour by one summary and 412 by another; the height of the summit above the lower station as 1907 m by one and 1917 m above sea level by another: unverified until read MOUNT_WASHINGTON_MUONS |
| 92 | D13.8 Muons stored in a ring at γ = 29.33: mean lives τ⁺ = 64.419(58) μs and τ⁻ = 64.368(29) μs; the time dilation factor agrees with experiment to a fractional 2 × 10⁻³ at 95% confidence; assuming special relativity, τ₀⁻ = 2.1948(10) μs J. Bailey, K. Borer, F. Combley, H. Drumm, F. Krienen, F. Lange, E. Picasso, W. von Ruden, F. J. M. Farley, J. H. Field, W. Flegel and P. M. Hattersley, "Measurements of relativistic time dilatation for positive and negative muons in a circular orbit", *Nature* 268, 301–305 (1977) as printed the figures, from search summaries; the author list from memory, to check; the ring's size and momentum (14 m, 3.094 GeV/c) are unverified MUONS_IN_A_STORAGE_RING |
| 94 | D13.10 A GPS satellite's clock loses about 7 μs a day by its speed and gains about 45 μs a day by its height in the Earth's potential, about 38 μs a day in all; before launch its frequency is set to 10.22999999543 MHz, below the nominal 10.23 MHz N. Ashby, "Relativity in the Global Positioning System", *Living Rev. Relativity* 6, 1 (2003); the frequency also from *GPS World*, "Inside the box: GPS and relativity" none printed in the summaries the three rates and the frequency, from search summaries; the orbit's semi-major axis 26 561.75 km, used below, is unverified GPS_CLOCK; the trigger to leave |
| 96 | D13.12 γ-rays from neutral pions moving at 0.99975 c, timed over a known path: their speed is c whatever the source's; in c′ = c + k v, k = (−3 ± 13) × 10⁻⁵ T. Alväger, F. J. M. Farley, J. Kjellman and I. Wallin, "Test of the second postulate of special relativity in the GeV region", *Phys. Lett.* 12, 260 (1964) ± 13 × 10⁻⁵ the paper, the pions' speed and the method, from search summaries; the value of k is unverified the lesson: the second postulate |
| 98 | Phys.* 93, 025010 (2021) as printed unverified in this session (from memory); CODATA 2018 is the source DATA.md already uses for G every preset with a particle |
| 102 | D13.18 Lithium-7 struck by protons splits into two α-particles carrying about 17 MeV, the mass lost times c²; a direct test of E = m c² from γ-ray wavelengths and ion masses to about 4 × 10⁻⁷ J. D. Cockcroft and E. T. S. Walton, *Proc. R. Soc. A* 137, 229 (1932); S. Rainville et al., "A direct test of E = mc²", *Nature* 438, 1096 (2005) to read unverified (from memory; the search budget ran out) the lesson on A9, once read |
| 124 | GPS clock, the speed's part (orbit of 26 561.75 km, unverified) 0 0 −v²/2c² × 1 day = −7.2131 μs a day about −7 μs a day (D13.10) |
| 276 | acceleration near 10¹⁸ g (1.1 × 10¹⁸ g for a ring of 7 m radius, the radius unverified) and still decay on the schedule |
| 864 | MUONS_IN_A_STORAGE_RING muons at γ = 29.33 (D13.8) circling in a uniform B of 1.476 T on a radius of 7 m (chosen: the ring's own radius unverified), each with MuLan's mean life at rest the spec's scenario: a proper-time watch at τ₀ = 2.1969803 μs fires at the lab moment γ τ₀ = 64.4374 μs; the survivors fall as e^(−t/64.4374 μs). |
| 900 | GPS_CLOCK A clock on a GPS orbit (3873.83 m/s, from the unverified 26 561.75 km) loses 7.2131 μs a day to its speed; Ashby's 7 μs (D13.10). |
| 1052 | Unverified data. D13.1's flight times, D13.3, D13.6's sea-level count and heights, D13.12 to D13.14 and D13.18. |

#### docs/project/plans/archive/tier8.md

| Line | The claim, quoted |
| ---: | --- |
| 70 | box2d.org were blocked); box2d-lite's source was read whole from its public repository. A figure marked unverified |
| 77 | D8.2 Friction a quarter of the weight Leonardo da Vinci's notebooks, read by I. M. Hutchings, "Leonardo da Vinci's studies of friction", *Wear* (2016) none the paper exists and dates the sketches 1506–08 (Codex Atlanticus); the "quarter" is unverified the lesson's story, if verified |
| 80 | D8.5 Static coefficients after long repose: pine on pine 0.56, oak on pine 0.66, elm on elm 0.46, oak on oak 0.43 attributed to Coulomb (1785) by a secondary summary none seen unverified: not traced to a page of the memoir none until traced |
| 81 | Trans. R. Soc.* 75, 165–189 (1785), read 25 November 1784, doi 10.1098/rstl.1785.0010 to read the paper, its date and its question; the conclusion's wording is unverified the lesson: kinetic friction independent of speed |
| 82 | D8.7 Oak on oak, dry: fibres parallel μ_s 0.62, μ_k 0.48; fibres crossed μ_s 0.54, μ_k 0.32 A. Morin, "Nouvelles expériences sur le frottement, faites à Metz en 1831, 1832 et 1833", *Mémoires présentés par divers savants à l'Académie des Sciences* (1833 and 1835) none seen Morin's memoirs and their years verified; the four figures appear in engineering tables, their attribution to Morin unverified OAK_ON_OAK, once traced |
| 83 | D8.8 Mild steel on mild steel, dry: static 0.74, sliding 0.57 tables in R. L. Weber, K. V. Manning and M. W. White, *College Physics*, 4th ed. (McGraw-Hill), as compiled by G. Elert's *Physics Factbook*; the CRC *Handbook of Chemistry and Physics* prints a table of coefficients taken from D. D. Fuller in the *American Institute of Physics Handbook*, 3rd ed. (1972) none printed the pair of figures, widely tabulated; the handbook's page and its own source unverified the slope's trigger; BLOCK_HOLDS_ON_A_SLOPE, BLOCK_SLIDES_DOWN_A_SLOPE |
| 85 | D8.10 Sliding friction of a sledge on sand falls as water is added, to about half the dry pulling force at the right water content, and rises again with more water A. Fall, B. Weber, M. Pakpour, N. Lenoir, N. Shahidzadeh, J. Fiscina, C. Wagner and D. Bonn, "Sliding friction on wet and dry sand", *Phys. Rev. Lett.* 112, 175502 (2014) to read from the paper's figure the finding and the halving, from the abstract and APS's summary; the coefficients per water content unverified EGYPTIAN_SLEDGE |
| 88 | D8.13 A block on a tilted plane slides at an angle read on camera; μ_s = tan θ W. Lewin, MIT 8.01 Fall 1999, Lecture 8, "Frictional Forces", recorded 24 September 1999 none the lecture and its demonstration, from the course listing; the angle he reads is unverified the lesson |
| 89 | D8.14 The free end of a falling folded chain accelerates faster than g M. G. Calkin and R. H. March, "The dynamics of a falling chain: I", *Am. J. Phys.* 57, 154–157 (1989) to read unverified (cited from memory) CHAIN_FALLS_FASTER_THAN_G |
| 99 | \| What is observed \| No friction (Tier 7) \| Coulomb with Amontons's μ = 1/3 \| Coulomb, oak on oak, 0.62 and 0.48 (D8.7, unverified) \| Coulomb, mild steel, 0.74 and 0.57 (D8.8) \| Measured \| |
| 112 | 23.268°, and an oak block on a 30° oak slope would slide, where D8.7's 0.62 holds it. Both are unverified, and |
| 614 | CHAIN_FALLS_FASTER_THAN_G A chain of 40 links on revolute joints, both ends held at one height, one end let go: the free end accelerates faster than g (D8.14, unverified), a rigid chain keeping its energy. |
| 760 | Unverified data. This environment blocked fetches of the primary sources. |

#### docs/project/plans/archive/tier9.md

| Line | The claim, quoted |
| ---: | --- |
| 69 | A figure marked unverified stays out of |
| 76 | D9.2 Two pendulums of one length, one swinging through arcs of more than 80°, the other through a few degrees, keep the same count, differing by no whole swing and no part of one G. Galileo, *Discorsi e dimostrazioni matematiche intorno a due nuove scienze* (Leiden, 1638), First Day; S. Drake, "New light on a Galilean claim about pendulums", *Isis* 66, 92–95 (1975), who sets an 80° swing beside a 2° one; R. Ariotti, "Galileo on the isochrony of the pendulum", *Isis* 59 (1968) none the claim, its angles and the two papers, from search summaries; the page and the wording of the *Discorsi* unverified GALILEO_AT_EIGHTY_DEGREES |
| 77 | D9.3 A replication: pendulums started at 80° and 10° kept the same count through 30 swings, which took 1¾ minutes a search summary whose source was not identified none unverified none until traced |
| 78 | D9.4 Galileo's pendulum experiments repeated in 2006 with an apparatus close to the one he describes, with computer models and the texts P. Palmieri, "A phenomenology of Galileo's experiments with pendulums", *Brit. J. Hist. Sci.* 42(4), 479–513 (2009) to read the paper and its method, from search summaries; its counts and amplitudes unverified the lesson |
| 80 | A* 458, 563–579 (2002) to read the paper and its apparatus, from search summaries and a Georgia Tech release; its rates and times unverified HUYGENS_CLOCKS |
| 82 | D9.8 The same pendulum in a vacuum, at sea level, at 62 °F: 39.13858 inches from knife edge to knife edge Kater (1818), as quoted in "Gravitational conundrum: confusing clock-rate measurements on the 'First Fleet' from England to Australia", arXiv 2211.11441 (2022) none seen the figure from a search summary of that paper; which of D9.7 and D9.8 is Kater's final reduced figure unverified; E. Sabine (1829) and F. Baily (1832) later corrected the reduction to a vacuum the lesson, once traced |
| 85 | D9.11 Vertical waves before the twist at 36 to 38 cycles a minute (0.60 to 0.63 Hz) Olson et al. (2015), as summarised none unverified: one summary printed "cycles per second" beside "0.60–0.63 Hz" none until traced |
| 87 | 37 viscous dampers and 52 inertial dampers were fitted from May 2001 to January 2002; the bridge reopened on 22 February 2002 P. Dallard, A. J. Fitzpatrick, A. Flint, S. Le Bourva, A. Low, R. M. Ridsdill Smith and M. Willford, "The London Millennium Footbridge", *The Structural Engineer* 79(22) (2001); S. H. Strogatz, D. M. Abrams, A. McRobie, B. Eckhardt and E. Ott, "Crowd synchrony on the Millennium Bridge", *Nature* 438, 43–44 (2005) none seen the frequencies, dates and dampers from a search summary of an encyclopaedia citing Dallard et al.; the 1.3 Hz from the paper's abstract; Dallard's pages, modal masses, damping ratios and force per walker unverified MILLENNIUM_BRIDGE_CROWD |
| 88 | D9.14 A critical crowd of 160 to 180 walkers, above which they fall into step with the deck a later paper's summary of the Millennium Bridge's tests none unverified at the source the lesson, once traced |
| 89 | D9.15 Speeds of sound at room temperature, in m/s, as plane longitudinal (bulk), plane shear, and extensional in thin rods: rolled aluminium 6420, 3040, 5000; mild steel 5960, 3235, 5200; Armco iron 5960, 3240, 5200; stainless steel 347 5790, 3100, 5000 the *CRC Handbook of Chemistry and Physics*, table "Speed of sound in various media" (51st edition, as reprinted by reference sites) none printed each row from search summaries of two reprints of the table; the edition and page unverified STEEL_ROD_PUSHED, RIGID_LIMIT, the materials (A9.20) |
| 91 | D9.17 The Paris Academy's measurement of 1738: 332 m/s as summarised from an encyclopaedia's history; the figure in toises and the observers unverified none from a search summary the lesson, once traced |
| 92 | D9.18 A slinky hung from its top and released: its bottom stays at rest until the collapsing top reaches it; the collapse time is typically about 0.3 s R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", *Am. J. Phys.* 80(12), 1051–1060 (2012), arXiv 1208.4629; after M. G. Calkin, "Motion of a falling spring", *Am. J. Phys.* 61(3), 261–264 (1993) to read from the paper's tables the finding and the 0.3 s, from the abstract as summarised; the two slinkies' masses, stiffnesses and measured collapse times unverified FALLING_SLINKY; the second trigger |
| 93 | 48–50 and the scholium (3rd ed., 1726) none the two figures and the correction from search summaries (MathPages; *Acoustics Today*, January 2009); the measurement Newton set beside them, and who made it, unverified NEWTONS_SOUND_IN_AIR (Newton's prediction alone) |
| 94 | A* 455 (1999) to read the findings from abstracts as summarised; the measured velocities unverified SPRINGY_NEWTONS_CRADLE |
| 96 | D9.22 "Ut tensio sic vis": the power of a spring is in proportion to its stretch; published as an anagram in 1676, solved in 1678 R. Hooke, *Lectures de Potentia Restitutiva, or of Spring* (London, 1678) none the statement and the dates from search summaries; Hooke's weights and extensions unverified the lesson |
| 97 | D9.23 A spring's own mass adds about a third of itself to the load it carries, measured on partial springs of n of N coils Lord Rayleigh, *The Theory of Sound*, vol. 1 (1877) (section to verify); "Influence of the mass of the spring on its static and dynamic effects", *Am. J. Phys.* 47, 1076–1078 (1979) (authors Galloni and Kohen; initials unverified); "Effective mass of an oscillating spring", *The Physics Teacher* 45(2), 100 (2007) (authors and year read from a catalogue record) to read the third from search summaries; the measured periods unverified MASSIVE_SPRING |
| 98 | D9.24 A wine glass broken by sound, on camera W. Lewin, MIT 8.03 Fall 2004, Lecture 10, "Exam 1 Review, Breaking Wine Glass with Sound" none the lecture's title, from a course listing; the glass's frequency and the sound's level unverified WINE_GLASS_BREAKS |
| 112 | Tier 8's exact period gives 2.28070 s and 2.00518 s, a ratio of 1.13741: the wide one falls a whole swing behind after 7.28 swings while its amplitude holds no difference of one swing over many (Galileo); D9.3 unverified the claim fails as stated. |
| 116 | The Millennium Bridge's sway (D9.13, D9.14) walkers who ignore the deck: sideways forces in random phases add as √N, and the sway grows smoothly with the crowd walkers whose sideways push follows the deck's velocity: a damping −N c_w that cancels the deck's own at N_c = 2 ζ ω M/c_w; no sway below N_c, growth above sway above a critical crowd, 160 to 180 (unverified) the threshold's form agrees. |
| 116 | Its number needs the span's modal mass M, damping ratio ζ and the force per walker c_w (Dallard et al., unverified): chosen until traced |
| 947 | Unverified data. Every fetch of a primary source was blocked and the search budget ran out. Until D9.3, D9.8, |
| 957 | shows the figure and names the conversion as unverified. |
| 983 | Q15 Who traces the unverified data, and where a measured mass on a spring comes from an agent with library access for the papers and the handbook; for the spring, the papers of D9.23, or the owner's own measurement (a phone's accelerometer, twenty trials, the protocol written down as its source) |

### Tier notes

#### docs/notes/tier_notes/tier11c.md

| Line | The claim, quoted |
| ---: | --- |
| 429 | 1 m/s, with c_s about 5900 m/s (D11c.10, unverified in a primary table), it is 4.24 μm. Tier 9's readings already |

#### docs/notes/tier_notes/tier12.md

| Line | The claim, quoted |
| ---: | --- |
| 89 | The oven temperatures, the slit and rotor dimensions and the paper's own error bars are unread and left out (docs/project/sources/TO_READ.md); the figures of 870 K and 944 K the plan carried are unverified. |

#### docs/notes/tier_notes/tier7.md

| Line | The claim, quoted |
| ---: | --- |
| 345 | The constant 2.87 and the steel's E, ν and ρ are typical values, unverified against the printed text from this session; the 0.08 ms they give is an estimate of the order of the time. |

### Book dossiers

#### docs/book/dossiers/02.md

| Line | The claim, quoted |
| ---: | --- |
| 30 | Whether Settle reported agreement with the law of squares "at this precision" is not confirmed by anything read; the chapter's sentence stands unverified. |

#### docs/book/dossiers/19.md

| Line | The claim, quoted |
| ---: | --- |
| 207 | `docs/notes/tier_notes/tier11c.md:314` still gives steel's 5900 m/s (D11c.10) as unverified; `simulation/datasets/sound.py` |

### Figures still to read from TO_READ.md

#### docs/project/sources/TO_READ.md

| Line | The claim, quoted |
| ---: | --- |
| 116 | precision, is unconfirmed, and the chapter's sentence on it stands unverified. |
| 399 | The plan's 870 K and 944 K for thallium came from secondary summaries and are unverified; the arXiv paper says only "an oven to 900 Celsius" for the potassium and thallium experiments, which no primary reading confirms. |
