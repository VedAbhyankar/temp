# Research dossier: Chapter 5, Work and energy

Every quotation, date, figure of data and attribution in `docs/book/src/05-work-and-energy.md`, with the source it
rests on, the place within it, and how the source was read. "Read" means the passage was read in the file named,
retrieved on 2026-10-06; sources cited but not read are listed in `docs/project/sources/TO_READ.md` and marked here.
Citation keys are those of `docs/book/references.json`.

## Leibniz and the two measures (opening; Section 5.1, Figure 5.1)

| Claim | Source | Locus | How read |
|---|---|---|---|
| One pound to four feet and four pounds to one foot; a falling body acquires the force to remount; Galileo's double velocity for four times the height; "Hence the quantity of the motion of the body A ... a great difference between the quantity of motion and the force" | `leibniz1686` | §XVII | Read: Wikisource, Montgomery's translation (Open Court, 1908) |
| 1686 | `leibniz1686` | | The *Discourse* was written in 1686 |
| The printed form of the argument: "G. G. L. Brevis demonstratio erroris memorabilis Cartesii & aliorum circa legem naturae, secundum quam volunt a Deo eandem semper quantitatem motus conservari; qua & in re mechanica abutuntur. Communicata in litteris d. 6. Jan. 1686 datis." The suppositions: a falling body acquires the force to rise again to its height; "tanta vi opus esse ad elevandum corpus A unius librae usque ad altitudinem CD quatuor ulnarum, quanta opus est ad elevandum corpus B quatuor librarum, usque ad altitudinem EF unius ulnae"; "Demonstratum est a Galilaeo, celeritatem acquisitam lapsu CD, esse duplum celeritatis acquisitae lapsu EF"; the products 1 × 2 = 2 and 4 × 1 = 4; "Ergo quantitas motus quae est corporis (A) existentis in D, est dimidia quantitatis motus quae est corporis (B) existentis in F, & tamen paulo ante vires utrobique inventae sunt aequales. Itaque magnum est discrimen inter vim motricem & quantitatem motus"; force is to be estimated "a quantitate effectus", for instance the height to which a body can be raised, "non vero a celeritate"; the unit of length is the ulna (ell), where the *Discourse* in Montgomery's English has feet, and of weight the libra | `leibniz1686a` | *Acta Eruditorum*, March 1686, pp. 161–163 (title and first paragraph p. 161; the argument p. 162; the end p. 163), figures 6 and 7 on plate VI | Read: Internet Archive scan of the volume for 1686 (`s1id13206520`), OCR text and the page images of pp. 161 and 162, retrieved 2026-10-07. The chapter's numbers (1 and 4 pounds, 4 and 1 of height, speeds 2 and 1, quantities of motion 2 and 4) are the printed ones; the chapter quotes the *Discourse* (§17), which the scan agrees with in substance, and the footnote's citation is now to both |
| The paper names Fabri, Dechales and Borelli as repeating the error, and Huygens's rule of the centre of oscillation as doubted for this reason (p. 163) | `leibniz1686a` | p. 163 | Read; not used |
| Speeds 4.893 and 2.447 m/s; m v 2.220 and 4.439 kg m/s; ½ m v² 5.431 J each | The engine's arithmetic | `ch05.leibniz_bodies` | Computed with the Earth's G M/R²; 1 ft = 0.3048 m and 1 lb = 0.453 592 37 kg exactly (`nist2008sp811`, as in dossier 01) |
| Huygens's rules 5 and 6: the quantity of motion toward one side kept, the quantity of contrary motion subtracted; the sum of mass times the square of speed of hard bodies the same before and after | `huygens1669` | p. 928, rules 5, 6 | Read: JSTOR Early Journal Content scan, OCR of the Latin; the translation is the book's own |
| The vis viva dispute resolved by d'Alembert, 1743: "la fameuse question des forces vives. Cette question qui depuis vingt ans partage les Géomètres, consiste à savoir, si la force des Corps en Mouvement est proportionnelle au produit de la masse par la vitesse, ou au produit de la masse par le quarré de la vitesse" (pp. xvi–xvii); "Malgré les disputes que cette question a causées, l'inutilité parfaite dont elle est pour la Méchanique, m'a engagé à n'en faire aucune mention dans l'Ouvrage que je donne aujourd'hui" (p. xvii); force may be sought in equilibrium, where the product of mass and virtual velocity gives it, or in retarded motion, where "le nombre des obstacles vaincus est comme le quarré de la vitesse" (pp. xix–xx); measured instead by the sum of the resistances, it is proportional to the quantity of motion, "puisque ... la quantité de Mouvement que le Corps perd à chaque instant, est proportionnelle au produit de la résistance par la durée infiniment petite de l'instant, & que la somme de ces produits, est évidemment la résistance totale" (pp. xx–xxi); "toute la question ne peut plus consister, que dans une discussion Métaphysique très-futile, ou dans une dispute de mots plus indigne encore d'occuper des Philosophes" (p. xxi) | `alembert1743` | preface, pp. xvi–xxii | Read: Internet Archive scan `b30530593` (Paris: David l'aîné, 1743), OCR text, retrieved 2026-10-07. The chapter's "half a century" runs from Leibniz's paper of 1686 to this preface; d'Alembert dates the question's dividing the geometers "depuis vingt ans" |
| The distance form of the resolution: "dans le troisième [cas], l'effet est l'espace parcouru jusqu'à l'extinction totale du Mouvement, & cet effet est comme le quarré de la vitesse"; "elle n'est qu'une dispute de mots" | `alembert1758` | "Discours préliminaire", pp. xxii–xxiii | Read: Internet Archive scan `bub_gb_oT3qt2WrXosC` (second edition, Paris: David, 1758), OCR text. The 1743 preface has no such paragraph (the text passes from the sum of resistances to "quelques lignes pour décider la question" at p. xxii). The chapter's footnote gave the whole resolution to the preface of 1743; it now says which half is in which edition |
| C. Iltis, "Leibniz and the Vis Viva Controversy" | `Isis` 62 (1), April 1971, pp. 21–35, DOI 10.1086/350705 (author Carolyn Iltis, by Crossref) | | UNTRACED: the record is confirmed; the University of Chicago Press page returned 403 and no open copy was found. Remains in `docs/project/sources/TO_READ.md` |

## Work, kinetic energy and power (Section 5.2)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Block: 50 J ± 5 × 10⁻¹² J kinetic; work 49.975 ± 0.025 J | `BLOCK_WORK` | `readings.work_done` at the stop | Run on 2026-10-06 |
| Probe: 49.99 ± 0.01 J against 50 J; 55.9 m travelled while pushed, 25 m along the push | `SIDEWAYS_WORK` | at the stop; `docs/notes/tier_notes/tier3.md` | Run on 2026-10-06 |
| Brakes: −200 kJ over 40 m (engine −200 050 ± 50 J) | `BRAKING_WORK` | at the stop | Run on 2026-10-06 |
| Car: 40 kW at 20 m/s, 200 kJ in 10 s | `CAR_POWER` | its description and the stop | Run on 2026-10-06 |

## Potential energy (Section 5.3)

| Claim | Source | Locus | How read |
|---|---|---|---|
| 392 J on the dropped and on the thrown ball | `WORK_BY_WEIGHT` | at the stop | Run on 2026-10-06 (engine 392.08 ± 0.19 J, the stop a step past the ground) |
| 392 J apart, each loses 392 J | `ZERO_OF_POTENTIAL` | its description | Run on 2026-10-06 |
| 108.045 J at 14.7 m/s; top 11.025 m at 1.5 s | `THROWN_UP_ENERGY` | its description | Run on 2026-10-06 |
| h/R = 3.1 × 10⁻⁶ at 20 m, 7.7 × 10⁻⁵ at 490 m | Arithmetic | R = 6 371 008.8 m | Computed |

## Energy and time (Section 5.4, Figure 5.2)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Noether's theorem, 1918: Satz I, "Ist das Integral I invariant gegenüber einer 𝔊ϱ, so werden ϱ linear-unabhängige Verbindungen der Lagrangeschen Ausdrücke zu Divergenzen — umgekehrt folgt daraus die Invarianz von I gegenüber einer 𝔊ϱ"; for one independent variable, where the divergence is a total differential, "die Existenz von ϱ ersten Integralen"; "Mit diesen Zusatz-Bemerkungen enthält Satz I alle in Mechanik u. s. w. bekannten Sätze über erste Integrale"; for the translation group y = x + ε, invariance means "daß in I ... die x nicht explizit in f auftreten", and its divergence relations "seien als 'Energierelationen' bezeichnet, da die dem Variationsproblem entsprechenden 'Erhaltungssätze' Div B = 0 den 'Energiesätzen' ... entsprechen" | `noether1918` | § 1, pp. 238–40; § 6 ("Eine Hilbertsche Behauptung"), p. 255 (the scan's own running numbers are 218 lower, 17 on the first page) | Read: Wikisource's proofread transcription (quality level 4) of the scan `InvarianteVariationsprobleme.djvu` at Commons (HathiTrust `mdp.39015012962851`), the first page checked against the image: "Vorgelegt von F. Klein in der Sitzung vom 26. Juli 1918", footnote "Die endgiltige Fassung des Manuskriptes wurde erst Ende September eingereicht", running foot "Kgl. Ges. d. Wiss. Nachrichten. Math.-phys. Klasse. 1918. Heft 2.". Correction: the journal's name is given with "Königlichen", as the foot abbreviates it, in `references.json`; the pages 235–257 are those Wikisource and the literature give, the offprint's own numbering being different. The chapter's gloss, that a symmetry under a shift of time carries the energy, is the translation group's case with time among the independent variables |
| 48.02 J; 3.675 m and 4.9 m/s at 0.5 s; 72.05 J after; ± 0.096 J at 2.5 s | A scene built by the Scene's public calls | `ch05.switched_field_run` | Run as the figure is drawn |
| The field turned off at 0.5 s and left off | `FIELD_TURNED_OFF` | its description | Read in `simulation/presets/tier5.py` |

## Euler's drift (Section 5.5, Figure 5.3)

| Claim | Source | Locus | How read |
|---|---|---|---|
| +48.02, +24.01, +12.005 J after 10 s at 0.1, 0.05, 0.025 s; the range as wide as the drift | `EULER_ENERGY_DRIFT` at three steps | `ch05.drift_runs` | Run as the figure is drawn |
| +0.4802 J at 1 ms | `docs/notes/tier_notes/tier3.md`, Measured and logged | | The tier's log, checked by its tests |
| Velocity Verlet keeps the 4802 J to rounding | `VERLET_ENERGY_KEPT` | its description | Read in `simulation/presets/tier5.py` |

## Joule (Section 5.6, Figure 5.4)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Leaden weights of about 29 lb or about 10 lb; a fall of about 63 inches, repeated twenty times; 2.42 inches per second; a brass paddle-wheel with eight sets of revolving arms between four sets of stationary vanes; radiation trials | `joule1850` | pp. 64–66 | Read: JSTOR scan (stable/108427), text extracted |
| Mean corrected work 6067.114 ft lb; 0.563 209 °F in 97 470.2 grains of water | `joule1850` | pp. 69–70 | Read |
| Paddle-wheel experiments of 1845 and 1847 | `joule1850` | p. 64 | Read |
| Table IX: water 773.640 / 772.692; mercury 773.762 / (772.814); mercury 776.303 / 775.352; cast iron 776.997 / 776.045; cast iron 774.880 / 773.930; series 2's in-vacuo figure torn in the scan and restored from the printed mean 774.083 | `joule1850` | p. 82, Table IX | Read; copied into `ch05.JOULE_TABLE_IX` |
| "the most correct ..." and the two conclusions, quoted; dated Oak Field, 4 June 1849 | `joule1850` | p. 82 | Read |
| Rumford: 1034 ft lb; "no estimate was made of the heat accumulated in the wooden box, nor of that dispersed during the experiment" | `joule1850` | p. 63 | Read; Rumford's own paper not read |
| Btu (59 °F) 1054.80 J, Btu (60 °F) 1054.68 J, ft lbf 1.355 818 J | `nist2008sp811` | Appendix B.8, pp. 45, 49 | Read: the 2008 PDF, text extracted |
| 777.98 and 777.89 ft lb; 0.68 % low; mean 774.17, s = 1.50 (4 d.o.f.); 3.5σ; 5.7 standard errors | Arithmetic | `ch05.joule_modern` | Computed; σ estimated from scatter (`docs/guides/data.md`) |

## Glossary entries

| Term | Definition | Symbol, unit | Engine's name | Chapters |
|---|---|---|---|---|
| work | F · d for a constant force; ∫ F · dx along a path | W, J | `readings.work_done` | 5, 12 |
| joule | The work of 1 N over 1 m | J = kg m²/s² | `JOULE` | 5 on |
| kinetic energy | ½ m v · v | K, J | `energies.kinetic` | 5, 6 |
| vis viva | Leibniz's m v², twice the kinetic energy | | | 5 |
| quantity of motion | Newton's and Descartes's measure, mass times velocity; momentum | p, kg m/s | `momentum.of` | 4, 5, 6 |
| power | The rate of doing work, F · v | P, W | `readings.power` | 5 |
| watt | One joule per second | W | | 5 |
| conservative force | A force whose work depends only on the ends of the path; F = −∇U | | | 5, 9 |
| potential energy | The function of place whose loss is a conservative force's work | U, J | `Scene.field_potential` | 5, 7, 9 |
| mechanical energy | K + U | E, J | `readings.energy` | 5, 8 |
| energy drift | The steady gain of energy under forward Euler, ½ m g² t dt in a uniform field | J | | 5, 8 |
| mechanical equivalent of heat | The work that warms a unit of water by one degree | ft lb per lb °F | | 5 |

## Chronology entries

| Date | Event | Source |
|---|---|---|
| 1669 | Huygens's rules of collision, with the sum of m v² kept | `huygens1669` |
| 1686 | Leibniz's argument against the Cartesian measure of force, printed in the *Acta Eruditorum* of March | `leibniz1686`; `leibniz1686a` |
| 1743 | d'Alembert's *Traité de dynamique* | `alembert1743` |
| 1845, 1847 | Joule's first paddle-wheel experiments | `joule1850` |
| 1849 | Joule's paper dated 4 June, published 1850 | `joule1850` |
| 1918 | Noether's theorem, presented 26 July | `noether1918` |
