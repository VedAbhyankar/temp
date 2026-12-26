# Research dossier: Chapter 6, Momentum and collisions

Every quotation, date, figure of data and attribution in `docs/book/src/06-momentum.md`, with the source it rests
on, the place within it, and how the source was read. "Read" means the passage was read in the file named, retrieved
on 2026-10-06; sources cited but not read are listed in `docs/project/sources/TO_READ.md` and marked here. Citation keys are
those of `docs/book/references.json`.

## Newton's pendulum collisions (opening; Section 6.6, Figure 6.4)

| Claim | Source | Locus | How read |
|---|---|---|---|
| "Thus trying the thing with pendulums of ten feet ... without an error of 3 inches ... equal changes towards the contrary parts were produced in their motions" | `newton1729` | Axioms, Scholium | Read: Wikisource, "Axioms, or Laws of Motion" |
| The three cases: 9 → 2 and 7; 12 and 6 → 2 back and 8 back, 14 parts each; 14 and 5 → 5 and 14, 9 transferred; introduced by "As if" | `newton1729` | Axioms, Scholium | Read; copied into `ch06.NEWTON_CASES` |
| The chord rule, "a proposition well known to geometers"; the air correction, ST a fourth part of RV in the middle, RS to ST as 3 to 2; "and thus everything may be subjected to experiment" | `newton1729` | Axioms, Scholium | Read |
| Wool "as about 5 to 9"; steel "almost the same velocity"; cork "something less"; glass "as about 15 to 16"; the ratio "certain and determined" unless bruised | `newton1729` | Axioms, Scholium | Read. The two readings of "almost the same velocity" are the book's own observation, stated as undecided in a note |
| The implied ratios 5/9, 5/9 and 1 for equal bodies | Arithmetic | `ch06.implied_ratio` | Computed exactly; the book's own reading, said to be so in the text |
| "the quantity of motion ... was never changed" | `newton1729` | Axioms, Scholium | Read |
| 3 inches is about 3 % of an 8-foot arc and 1.6 % of a 16-foot arc | Arithmetic | | Computed |

## The Latin of the Scholium (checked 2026-10-07)

| Claim | Source | Locus | How read |
|---|---|---|---|
| "Redibant semper pila ab invicem cum velocitate relativa, quae esset ad velocitatem relativam concursus ut 5 ad 9 circiter. Eadem fere cum velocitate redibant pila ex chalybe: alia ex subere cum paulo minore: in vitreis autem proportio erat 15 ad 16 circiter" (wool 5 to 9, steel "almost the same", cork "a little less", glass 15 to 16); "Tentavi hoc in magnete & ferro" (the lodestone and iron) | `newton1726principia` | Scholium to the Laws of Motion, p. 25 (running head "Leges Motus. 25") | Read: Internet Archive scan `philosophinatur00unkngoog` (third edition, London: Innys, 1726), OCR text. Agrees with the Motte quotations in this dossier's first table: "5 to 9", "almost the same velocity", "something less", "15 to 16". Of the two readings the chapter's note leaves open for "almost the same velocity", the Latin "eadem fere cum velocitate" gives no further help |

## The third law (Section 6.1)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Law III, quoted; the finger and the stone, the horse and the rope | `newton1729` | Axioms, Law III | Read |
| The obstacle between attracting bodies, "in infinitum with a motion perpetually accelerated; which is absurd and contrary to the first Law"; the lodestone and iron floating | `newton1729` | Axioms, Scholium | Read |
| Skaters' pair sums to zero at each of 2000 steps | `docs/notes/tier_notes/tier2.md` | Newton's laws, made explicit | The tier's log, checked by its tests |

## Momentum (Sections 6.2 and 6.3)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Definition II, quoted | `newton1729` | Def. II | Read |
| Sled 400 N s, 20 m/s; puck 1.7 N s, 45° | `SLED_PUSH`, `PUCK_STRUCK_SIDEWAYS` | `docs/notes/tier_notes/tier4.md`, Impulse | The tier's log |
| Air table (0.2, 0.25) kg m/s, range 1.3 × 10⁻¹⁰, four collisions in 2 s | `AIR_TABLE` | `docs/notes/tier_notes/tier4.md`, Measured and logged | The tier's log |
| 7.84 N s each second taken by the field | `THROWN_AT_EACH_OTHER` | as above | The tier's log |
| Momentum from homogeneity; the third law between moving charges failing | Derivation; `docs/project/plans/archive/tier11a.md` via `docs/notes/tier_notes/tier2.md` | | The book's derivation; the plan's finding for Chapter 19 |

## Collisions (Sections 6.4 and 6.5, Figures 6.1 to 6.3)

| Claim | Source | Locus | How read |
|---|---|---|---|
| Wren's law: proper and most natural velocities reciprocally proportional to the bodies; the collision equivalent to a balance oscillating about the centre of gravity; imparted 17 December 1668; verified by experiments of Wren and "M. Rook" | `wren1668` | pp. 867–68 | Read: JSTOR Early Journal Content scan, OCR of the Latin; the translation is the book's own |
| Huygens's rules 1, 2 and 4 (equal bodies exchange speeds; the centre-of-gravity construction, CE equal to CD) | `huygens1669` | pp. 927–28 | Read, as above |
| Wallis first, then Wren, then Huygens; "exactly agreeing among themselves" | `newton1729` | Axioms, Scholium | Read; Wallis's paper (`wallis1668`) opened in the same scan, its content not used |
| Stop shot: touching found at 0.2215 s, the first touch, exact; velocities after (\|x\| ≤ 4.5 × 10⁻¹⁵, 0) and (2 ± 4.4 × 10⁻¹⁵, 0) m/s | `STOP_SHOT` | `docs/notes/tier_notes/tier4.md`, Measured and logged | The tier's log |
| Stop shot and bowling at 1 ms steps: collisions at 0.222 s and 0.166 s; 3 and 8 m/s | `STOP_SHOT`, `BOWLING` | `ch06.head_on` | Run as the figure is drawn |
| Cut shot (0.72, −0.96) and (1.28, 0.96) m/s; the line of centres at 36.9° | `CUT_SHOT`; the engine's `collisions.elastic` | `ch06.cut_shot_rows` | Computed from the preset's positions at first contact; agrees with the tier's log of the run |
| Glancing pucks (4.7978, 3.6006) against (4.8, 3.6) m/s | `GLANCING_PUCKS` | `docs/notes/tier_notes/tier4.md` | The tier's log |
| Gliders 9 J to 6 J at 2 m/s; tackle 1050 J; crossroads (8, 6) m/s, 275 kJ to 125 kJ | `GLIDERS_STICK`, `TACKLE`, `CROSSROADS` | `docs/notes/tier_notes/tier4.md` | The tier's log |
| e² for 5/9 and 15/16: 0.309, 0.879 | The engine's arithmetic | `ch06.restitution` | Computed |
| Restitution a plain number within 0 and 1, chosen before a run | `simulation/scene.py`, `set_restitution` | A7.14 | Read in the code |

## Glossary entries

| Term | Definition | Symbol, unit | Engine's name | Chapters |
|---|---|---|---|---|
| momentum | Mass times velocity, Newton's quantity of motion | p, kg m/s | `momentum.of` | 6 on |
| impulse | The integral of a force over time; the change of momentum | J, N s | `momentum.impulse` | 6, 11 |
| newton second | 1 N s = 1 kg m/s | N s | `NEWTON_SECOND` | 6 |
| centre of mass | Σ mᵢ xᵢ / Σ mᵢ | R, m | | 6, 10 |
| third law | Every interaction a pair, F₁₂ = −F₂₁ | | A2.18, `pairs.py` | 4, 6, 19 |
| collision | A brief interaction in which outside forces do nothing measurable | | `Scene._collide` | 6, 11 |
| elastic collision | One that keeps kinetic energy; the velocity of approach reversed | | `collisions.elastic` | 6, 11 |
| sticking collision | One in which the bodies share one velocity after | | `collisions.stuck` | 6 |
| coefficient of restitution | The ratio of the speed of parting to the speed of meeting; Newton's "given ratio" | e | `set_restitution` (A7.14) | 6, 11 |
| reduced mass | m₁m₂/(m₁ + m₂) | μ, kg | | 6, 7 |

## Chronology entries

| Date | Event | Source |
|---|---|---|
| November 1668 | Wallis's account of the laws of motion to the Royal Society | `wallis1668` |
| 17 December 1668 | Wren's law of the collision of bodies | `wren1668` |
| 1669 | Huygens's rules, in the *Journal des Sçavans* (18 March) and the *Philosophical Transactions* | `huygens1669` |
| 1687 | Newton's Scholium to the laws: the pendulum collisions | `newton1729` |
