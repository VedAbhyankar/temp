# Huygens, Horologium Oscillatorium (1673): the pendulum, the cycloid, the centrifugal force (Tiers 1, 2 and 5)

Status: read in part; the second pass (2026-11-29) read the seconds-pendulum passage and all thirteen theorems of Part V in the Latin (the Latin as OCR of the Bibliotheque nationale de France scan; the OCR is rough, with the long s
read as "f" and many dropped digits, so every number below is marked where it needed a guess). No translation was opened;
Blackwell's translation (1986) is on archive.org as `christiaanhuygen0000huyg`, but it is a lending-library scan and its text file answers 401 to a program, so it is not read; the Latin is read directly.

Source read: C. Huygens, *Horologium Oscillatorium, sive de motu pendulorum ad horologia aptato demonstrationes
geometricae* (Paris, 1673). Full text of the scan at https://archive.org/details/horologium-oscillatorium (file
`Horologium Oscillatorium_djvu.txt`, OCR read 2026-11-29); other copies by title search: `gpl_3536690`,
`bub_gb_e_VXcl87u6AC`, `bub_gb_On3nGwI2HJkC`, `bub_gb_SOjZR1P1eE8C`.

## Structure as read (the part headings in the OCR)

Part I, the description of the clock; Part II, "De descensu gravium et motu eorum in cycloide", opening with the three
hypotheses; Part III, the evolutes of curves; Part IV, the centre of oscillation; Part V, "the construction of another
clock, derived from the circular motion of pendulums, with 13 theorems on centrifugal force" (OCR "8 Theoremata de Vi"
and "13" are both garbled; the number is to confirm).

## What it states that the presets use

- Part II, the hypotheses. (1) Without gravity and the resistance of air a body once moving continues "with an equable
  velocity along a straight line"; (2) gravity moves it so that it falls; (3) "both can be considered separately, neither
  being impeded by the other". Huygens's statement of the composition of motions, the base of the parabola and the cycloid
  runs (Part II opening).
- Part IV, the seconds pendulum. The simple pendulum marking seconds is divided into 1,440 parts (the number is read
  from the OCR at one place); with the "horary foot" of three feet to the pendulum, he gives its length as 35 inches
  and a fraction (OCR "35, & y unciarum", the fraction is to confirm) in the units he defines, and the correction of the
  composite pendulum is made with a table of the divisions of the rod, each shift of one part in the length changing the
  clock by a stated number of seconds a day (Part IV, around the table "Partes ... accelerandae"). The preset needs the
  exact figure from the scan before it uses it against Newton's "3 Paris feet 8 lines and a half" (Newton, Book III Prop. 4,
  `NEWTON_PRINCIPIA.md`).
- Part V, centrifugal force. The preface to the part says he had meant to publish the theorems on circular motion
  and "the centrifugal force, so I choose to call it" (OCR "Vim Centrifugam, ita enim eam vocare libet") with their proofs
  later, and prints the theorems "with the demonstration of them put off to another time" (OCR "demonstratione ipsorum in
  aliud tempus dilata"). The ones legible in the OCR: equal moving bodies on equal circumferences have equal centrifugal
  force; a body going round a circle in the time a heavy body would take to fall through half the radius ... has "a centrifugal
  force equal to its gravity", "that is the same by which it is held at the centre", for two bodies hung by unequal
  threads gyrating in horizontal circles the times of circulation are in the subduplicate ratio of the cone heights (the
  OCR "in fabduplicata", to confirm); the conical pendulum with a sine of the angle of the thread to the radius as the square
  of the inscribed to the circumscribed (the last line's meaning is lost in the OCR). These are Huygens's v^2/r results, stated
  without proof in the 1673 book; the proofs are not in this text.
- Part V, the second clock. A parabolic conoid whose evolute makes the circular pendulum isochronous, with a latus rectum
  of a given fraction of the horary foot ("4 unciarum pedis Horarii" in the OCR, read as one quarter) for a clock that marks
  half-seconds (the OCR is unreliable on the fraction).

## Second pass: what the Latin states (same OCR file `Horologium Oscillatorium_djvu.txt`, read 2026-11-29)

The OCR is rough (long s read as "f", digits and fractions dropped). Where a figure rests on a check against another
figure of the text, the check is shown.

- The horary foot (Part I, the passage on the "tripedal" pendulum, and Part IV, the closing determination of the measure). Huygens
  defines a foot from the pendulum itself: the simple pendulum whose swings each mark one second has the length of three
  "horary feet" ("Pedem Horarium", "a certain and eternal measure ... taken from the very length of this pendulum"), so
  that every other foot can be referred to it "if we want to hand them down incorrupt". The Paris foot is to the horary
  foot "as 864 to 881" (OCR "364 ad 881" in Part IV and "&e4 ad 88i" in Part I; the 864 is checked below). "Which is the
  same as if, taking the Paris foot first, we said that a simple pendulum whose oscillations answer to the horary
  seconds is made of three such feet with eight lines and a half" (Part IV). Check: 3 x 881/864 = 3.05903 Paris feet =
  3 feet 8.50 lines (a Paris foot is 144 lines), which agrees with the 8 1/2 lines in the text and with Newton's "3 Paris feet
  and 8 lines and a half" in Book III Prop. 4 (`NEWTON_PRINCIPIA.md`). The Rhenish foot of Huygens's own country is
  related to the Paris foot by a ratio the OCR loses (the digits are gone; the text says the Paris foot lacks "five lines" of it,
  the sense is not recoverable from the OCR).
- The practical determination (Part IV, last pages): a clock marking seconds or half seconds is set against the fixed stars to
  a mean day; a simple pendulum, a lead ball on a fine thread, is then hung beside it, started with a small motion (arcs
  of "5 or 6 parts", the OCR digits are doubtful, because large arcs are not isochronous) and lengthened or shortened until
  its returns agree with the clock's over a quarter or half hour; the distance from the suspension to the centre of the
  ball is then measured, and the centre of oscillation of the sphere is allowed for: from the suspension to the centre of the
  sphere is not the length, because the centre of oscillation of a sphere lies below its centre by two fifths of
  (radius squared over the distance to the centre), so the larger the ball the shorter the measured distance to its
  centre. Huygens names the Royal Society's early attempt at a universal measure and "Gabriel Mouton, the learned
  astronomer of Lyon" (OCR) as predecessors who did not allow for the sphere's size.
- The compound pendulum of the clock (Part IV, the table "partes ... accelerandae"): the rod's length is found from the equation
  of the isochronous simple pendulum; with the simple pendulum marking seconds divided into 1,440 parts, three horary feet,
  the OCR gives "35 and [a fraction] inches" and a later line "two inches, nine lines" removed from the whole length of three feet
  to place the weight that gains one minute in 24 hours (OCR "14 horarum" is the unit of the table; the digits are doubtful). The
  table of positions is not legible in the OCR and is not transcribed.
- Part II hypotheses (read in the first pass): inertia in a straight line at uniform speed, gravity, and their independence.
- Part V, the thirteen theorems on circular motion and the centrifugal force (the OCR heading is "De Vi Centrifuga ex motu
  circulari Theoremata"; the thirteen are numbered I to XIII and the list ends "FINIS"), stated without proof, which the preface
  says is put off to another time. In the translation of the Latin as read (the OCR is garbled in I, X and XI, marked):
  I. Two equal bodies going round unequal circles in equal times: the centrifugal forces are as the circumferences or the
  diameters (OCR garbled at the opening). II. Equal bodies at equal speed on unequal circles: the forces are inversely as the
  diameters. III. Equal bodies on equal circles at unequal speeds: the forces are in the duplicate ratio of the speeds.
  IV. Equal bodies on unequal circles with equal forces: the time of a circuit on the greater is to that on the lesser in the
  subduplicate ratio of the diameters. V. A body going round a circle at the speed it gains in falling through a quarter of the
  diameter has a centrifugal force equal to its weight, the same by which it is held by the cord as when hung from it.
  VI. On the concave surface of a paraboloid of revolution with a vertical axis a body going round on horizontal circles, small or great,
  takes the same time for each, and that time equals the time of one oscillation of a pendulum whose length is half the
  latus rectum. VII. Two bodies hung on unequal threads and turning in cones of equal height have equal times of revolution.
  VIII. Cones of unequal height: the times are in the subduplicate ratio of the heights. IX. A conical pendulum making very
  small circuits has each time of circuit to the time of fall from twice the pendulum's height as the circumference of a circle to its
  diameter, hence equal to the time of two smallest lateral oscillations of the same pendulum. X. A body going round a circle
  in the time a conical pendulum of that radius takes for a smallest circuit, or two smallest lateral oscillations, has a
  centrifugal force equal to its weight (the OCR is garbled; the sense is that of V). XI. The time of circuit of any conical
  pendulum equals the time of fall through the height of a pendulum equal to the thread, when the angle of the thread
  with the plane is a stated value (the OCR shows "2 [minutes] 54 [seconds]" and a last line that the sine of the angle is to the
  radius as the square of the inscribed to the square of the circumscribed circumference; the sense of the rest is lost). XII. Two
  pendulums of equal weight and unequal threads turning in cones of equal height: the tensions are as the threads. XIII. A
  simple pendulum released through the whole quadrant (the greatest lateral oscillation) pulls its thread at the lowest
  point with three times the force it has when hung at rest.
- The checks against the modern form: IX is T = 2 pi sqrt(h/g), since the fall from 2h takes 2 sqrt(h/g) (the ratio is the
  circumference to the diameter); V is v^2/r = g (the speed gained in a fall through r/2 is v = sqrt(g r)); II and III together
  give a force proportional to v^2/r; XIII is tension 3 mg at the bottom for a release from the horizontal.
  Theorem VI's period is that of a pendulum of half the latus rectum (the paraboloid's focal length is a quarter of it, so
  T = 2 pi sqrt(2f/g) and the half latus rectum is 2f, which agrees).

The hypothesis in Part III (the evolute) and the proofs of the cycloid's isochronism (Part II, Propositions XXV and following)
are in the Latin file but were not read in this pass.

## The uncertainty as the author states it

None is stated in the passages read. The book is a deduction from the hypotheses, and its numbers are in the unit
tables of the clock.

## What the preset needs

The three hypotheses as separate Scene switches (inertia, gravity, their independence); the cycloid pendulum's
isochronism as a run against the circular arc; the seconds pendulum length from the scan; the v^2/r theorems from the
printed statements, with no proof claimed from Huygens.

## Left unread

Parts I, II (the propositions on the cycloid), III and IV in full; the plates; Parts II (the cycloid propositions) and III in full; the plates; Blackwell's translation (lending-library only); the proofs of the centrifugal theorems, which the book does not give.
