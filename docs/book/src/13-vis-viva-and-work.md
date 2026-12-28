# Vis viva and work

Willem Jacob 's Gravesande{{index:'s Gravesande, Willem}} (1688–1742), professor of mathematics and astronomy at Leiden, let brass balls fall into clay and measured the hollows they left. His machine was a board a foot long, ten inches wide and two inches thick, hollowed out on top, with the hollow filled with clay and scraped level with the wood. Four wooden pillars a little over three feet high stood at its corners, joined in pairs by small rulers at four heights. A longer ruler laid across one pair of them held a ball with its lowest point 9 inches above the clay; across the other pairs, 18, 27 or 36 inches. There were three balls, each an inch and a half across. One was solid, and the other two were hollow, made of two hemispheres screwed together, so that their weights stood as 1, 2 and 3. A ball let go from the ruler sank part of its way into the clay, and 's Gravesande measured the width of the hollow's mouth.[@gravesande1747elements, §§833–835]{{chronology:gravesande1722-clay}}

The lightest ball let fall from 18 inches left the same hollow as the ball of twice its weight let fall from 9 inches, and from 27 inches the same hollow as the ball of three times its weight. By Galileo's law of fall ({{ref:ch:5}}) the speed gained in a fall goes as the square root of the height, so the light ball reached the clay √2 times as fast in the first pair and √3 times as fast in the second. Weight times speed for the first pair is 1 × √2 = 1.41 against 2 × 1 = 2, and for the second pair 1.73 against 3. Weight times the square of the speed is 2 against 2, and 3 against 3, as the hollows were.

's Gravesande published the clay in 1722, and with it withdrew an argument of his own of the year before, which had measured the force of a moving body by its weight times its speed.[@jenkins2013, sec. III; see @gravesande1722] That measure was the one Descartes had made the conserved quantity of the world ({{ref:ch:7}}). The other had been proposed by Leibniz in 1686, and had divided the learned of Europe since: the weight times the square of the speed, which Leibniz called *vis viva*, living force. Twenty years after the clay, Jean le Rond d'Alembert{{index:Alembert, Jean le Rond d'}} wrote that the whole quarrel had been a dispute about words. Both sides held a true theorem of mechanics. The theorem on Leibniz's side, carried from a fall to any force along any path, is the theorem of work, and it leads to the potential energy with which the chapter ends.

::: figure clay
{{svg:ch13.clay_drop}}
's Gravesande's machine, to scale (left): the rulers *e*, *f*, *g* and *h* at 9, 18, 27 and 36 inches above the clay, and eight balls an inch and a half across, of weights 1 (blue), 2 (pink) and 3 (green), let go from them. Right, enlarged: the hollow each ball leaves in the computed clay of equation {{num:eq:clay-push}}, with the width of its mouth and its volume; the dashed circle is the ball where it stopped. The weight 1 from 18 inches and the weight 2 from 9 inches leave the same hollow, and so do the weight 1 from 27 inches and the weight 3 from 9.
:::

## The vis viva dispute {#sec:vis-viva}

Descartes had written in 1644 that God keeps in the world the same quantity of motion, and that a body twice as large as another, moving half as fast, has as much motion as the other.[@descartes1644, II.36] The quantity of motion of a body is its size times its speed, and in his rules of impact the sum of these quantities over the bodies that meet is the same after the impact as before. Huygens's rules of 1669, which {{ref:ch:7}} derived, keep a different sum for hard bodies: the size of each body times the square of its speed.[@huygens1669, rule 6] Huygens stated the rule and gave no reason for it.

Gottfried Wilhelm Leibniz{{index:Leibniz, Gottfried Wilhelm}} gave a reason, in a paper of three pages in the *Acta Eruditorum* of March 1686, titled a brief demonstration of a memorable error of Descartes and others.{{chronology:leibniz1686-force}} He argued from two suppositions that the Cartesians themselves granted.

::: forms Brevis demonstratio, Acta Eruditorum, March 1686, pages 161–162
He supposes that a body falling from a given height acquires the force to rise again as high, and that "tanta vi opus esse ad elevandum corpus A unius librae usque ad altitudinem CD quatuor ulnarum, quanta opus est ad elevandum corpus B quatuor librarum, usque ad altitudinem EF unius ulnae". "Demonstratum est a Galilaeo, celeritatem acquisitam lapsu CD, esse duplum celeritatis acquisitae lapsu EF". Multiplying the body by its speed gives 1 × 2 for A and 4 × 1 for B: "Ergo quantitas motus quae est corporis (A) existentis in D, est dimidia quantitatis motus quae est corporis (B) existentis in F, & tamen paulo ante vires utrobique inventae sunt aequales. Itaque magnum est discrimen inter vim motricem & quantitatem motus". The force is to be estimated "a quantitate effectus", by the height to which it can raise a body, "non vero a celeritate".[@leibniz1686a, 161–162]
::: modern
1. A body that falls from a height h gains a force that would carry it back up to h.
2. The force needed to raise 1 lb through 4 ells equals the force needed to raise 4 lb through 1 ell: the weight times the height, m g h, is the same, 4 units for each.
3. A fall through h gives the speed √(2 g h). Four ells give twice the speed of one ell.
4. At the bottom A, of mass 1, has the speed 2, and m v = 2; B, of mass 4, has the speed 1, and m v = 4. The quantities of motion stand as 1 : 2.
5. Their forces are equal, by 1 and 2. So the force is not the quantity of motion.
6. Their m v² are 1 × 4 = 4 and 4 × 1 = 4: equal, as the forces are.

The ell (ulna) is Leibniz's unit of length; in the *Discourse on Metaphysics* of the same year he puts the case in feet.[@leibniz1686, §17] Any unit serves, since the argument is a comparison.
:::

The argument is a proportion, and it never needs the size of g or of the unit. By Galileo's law the speed gained in a fall goes as the square root of the height, so

v_A : v_B = √4 : √1 = 2 : 1.

The quantities of motion are

m_A v_A : m_B v_B = (1 × 2) : (4 × 1) = 1 : 2,

and the products of each body by the square of its speed are

m_A v_A² : m_B v_B² = (1 × 4) : (4 × 1) = 1 : 1.

Only the second pair stands as the weights times the heights to which the bodies can climb back, 1 × 4 and 4 × 1. The equality of m v² is no accident of the numbers chosen. A body of mass m that falls through h reaches v² = 2 g h, so $m v² = 2 m g h$: the product of the body and the square of its speed is twice the weight times the height, whatever the mass and the height. The force that "raises the body back", in Leibniz's sense, is measured by m v².

Let the two bodies fall, in today's pounds and feet, onto a floor that springs back, and step their motion from the law. Body A, of one pound, reaches the floor at 4.8934 m/s, and body B, of four pounds, at 2.4467 m/s; the speeds stand as 1.99999 to 1. Their quantities of motion are 2.2196 and 4.4392 kg m/s, and their m v² are 10.861 and 10.861 kg m²/s², equal to the figures shown. Each comes back up the height it fell from: A to within 0.09 mm of its 1.2192 m and B to within 0.04 mm of its 0.3048 m ({{ref:fig:leibniz}}).

::: figure leibniz
{{svg:ch13.leibniz_bodies}}
Leibniz's two bodies, their fall stepped from the law. Left: the height of each against the time, one pound let go from 4 ft (blue) and four pounds from 1 ft (pink); each strikes the springing floor and climbs back to the height it fell from. Right: at the floor, the quantities of motion m v stand as 1 : 2, the products m v² as 1 : 1.
:::

::: sim
`worlds/book/LEIBNIZ_POUND_AND_FOOT.scene` holds the two bodies in the Earth's pull, −G M m/r from the planet's centre, and a floor written as the potential ½ k (larger(0, −y))², 10⁵ N/m under the pound and 4 × 10⁵ N/m under the four pounds, so that each presses about 3.3 cm into it. The world has no dissipation, and the solver steps it by its symplectic rule (A10.9) at 5 × 10⁻⁵ s. The speeds at the floor are read from the run by `tools/book_figures/part2_energy_runs.py`; the closed form √(2 G M (1/R − 1/(R + h))) gives 4.8934 and 2.4467 m/s. The heights regained differ from the heights let go by the energy error of the stepping rule through the stiff floor, a few parts in 10⁵.
:::

The Cartesian answer turned on time. The body of one pound takes twice as long to rise its four ells as the body of four pounds takes to rise its one ell, since a rise is a fall run backward and the time of a fall goes as the square root of the height. A weight that presses for twice the time, the Cartesians said, may well do more, so the light body's greater effect shows nothing against its quantity of motion. Leibniz answered that the force of a body is judged by the effect it can produce in spending itself, whatever the time it takes. Du Châtelet, setting out the dispute half a century later, still found that "the difficulty with time (if it is one) always remains" in the experiments of rising and falling bodies.[@chatelet2009, §579]

The clay was meant to take time out of the question. A ball pushing into clay does not rise against its weight. It digs a hollow, and the hollow stays after the ball has stopped. 's Gravesande wrote that "we must not regard the Time in which the Cavity is made; because the Effect is determin'd".[@gravesande1747elements, §836] Giovanni Poleni at Padua had made similar trials, which 's Gravesande learned of only after his own.[@jenkins2013, sec. III and n. 21]

::: forms Mathematical Elements of Natural Philosophy, Book II, chapter 3, sections 835 and 855 (Desaguliers's translation, 1747)
"We call the lightest Ball the first; we call that the second, whose Weight is double; lastly, we call'd the solid Ball the third". From 9 inches the second and third balls "in part sink into the Clay and make Cavities, so much the greater as the Balls are heavier"; the first ball from 18 inches makes the cavity of the second, and from 27 inches that of the third. "And in general the Cavities don't differ when the Heights are inversely as the Masses, in which Case the Forces are equal."[@gravesande1747elements, §835]

In section 855 the three balls fall from 9 inches and leave the cavities A, B and C, and the second and third fall from 18 inches and leave D and E, so that "the Forces, by which these three were impressed, are as one, two, and three", and the last two as four and six. "The Diameter of the Ball, which is equal to an Inch and an half, being divided into an hundred equal Parts, the Diameters of the Cavities will be denoted by these Parts, A, 65; B, 76", D, 87, and E, 93 and a fraction. "Therefore the Segments are 80, 162, 243, 320, 489 nearly as 1. 2. 3. 4. 6. that is, as the Forces by which the Cavities were impressed."[@gravesande1747elements, §855]
::: modern
A ball's force, in 's Gravesande's sense, is measured by its weight times the height it fell, which by Galileo's law is proportional to its weight times the square of its speed at the clay. For the five cavities the products of weight and height are 1 × 9, 2 × 9, 3 × 9, 2 × 18 and 3 × 18, which stand as 1 : 2 : 3 : 4 : 6. A cavity is a segment of a sphere with the ball's radius, and the "magnitude" his table gives for it is its volume in thousandths of the volume of the ball's hemisphere. The copy read prints the widths of C and E unclearly; the segments 243 and 489 correspond to widths of 82.5 and 93.5 parts.
:::

The table turned the width of a mouth into a volume, and the reduction can be done again. Let R be the ball's radius, a the radius of the mouth and z the depth of the hollow. The ball's centre, the centre of the mouth and a point on its rim make a right triangle with the sides R − z and a and the hypotenuse R, so

z = R − √(R² − a²).

The hollow is the part of the ball below the level of the clay. Cut it into thin slices parallel to the surface: the slice at the distance y from the centre is a disc of radius √(R² − y²), and the volume is the integral of the areas of the discs from y = R − z to y = R,

V = ∫_{R−z}^{R} π (R² − y²) dy = π (R² z − (R³ − (R − z)³)/3) = π z² (R − z/3).  {#eq:cap}

For the cavity A, with the ball's diameter taken as 100 parts, R = 50 and a = 32.5. Then z = 50 − √(2500 − 1056.25) = 12.003 parts, and V = π × 12.003² × (50 − 4.001) = 20 820 cubic parts. The hemisphere holds (2/3)π × 50³ = 261 799, so A is 79.5 thousandths of it, and 's Gravesande's table gives 80. The same steps give 162.4 for B's width of 76 and 320.4 for D's width of 87, where the table has 162 and 320.

How closely could the widths be read? A part is a hundredth of an inch and a half, 0.38 mm. A width of 64 or 66 parts for A, one part either way, gives 74.3 or 85.1 thousandths; the volume of a shallow segment goes nearly as the fourth power of its width, since z ≈ a²/2R and V ≈ π R z², so an error of one part in 65 becomes an error of six parts in a hundred. The forces 1 : 2 : 3 : 4 : 6 predict 80, 160, 240, 320 and 480 from A's 80. 's Gravesande's 162, 243 and 489 differ from these by less than a third of a part in the width. His experiment could tell weight times the square of the speed from weight times the speed with a wide margin, since the second measure predicts the five cavities as 1 : 2 : 3 : 2.83 : 4.24.

The drops of sections 835 and 855 can be made again in a clay written from its law: the three balls from 9 inches, the second and third from 18 inches, and the first from 18, 27 and 36 inches. While a ball is in it, the clay pushes against the ball's motion with a pressure of fixed size, the clay's yield pressure p, spread over the area where the ball's surface crosses the clay's. At the depth z of the ball's lowest point that area is a circle of radius √(2 R z − z²), and the push is

F(z) = p π (2 R z − z²).  {#eq:clay-push}

The work the clay takes from a ball that sinks to the depth z is the integral of the push over the depth,

W_{clay} = ∫_0^{z} p π (2 R ζ − ζ²) dζ = p π (R z² − z³/3) = p π z² (R − z/3),

which is p times the volume of the hollow, equation {{num:eq:cap}}. The volume of the hollow measures the work for a ball of any size, and it was the volume that 's Gravesande's table gave.

The ball's weight still pulls while it sinks. A ball let go from rest at the height h above the clay has fallen h + z when it stops, and all its weight's work has gone into the clay:

m g (h + z) = p π z² (R − z/3).  {#eq:clay-balance}

The run gives the following, the five drops of section 855 first:

| cavity | weight | height | speed at the clay | ½ m v² | depth | width of the mouth | volume | against A | 's Gravesande, against A |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 9 in | 2.1189 m/s | 184.20 mJ | 1.790 mm | 42.3 parts | 12.8 | 1 | 1 |
| B | 2 | 9 in | 2.1189 m/s | 368.39 mJ | 2.553 mm | 50.0 parts | 25.7 | 2.007 | 2.03 |
| C | 3 | 9 in | 2.1189 m/s | 552.59 mJ | 3.148 mm | 55.1 parts | 38.7 | 3.018 | 3.04 |
| D | 2 | 18 in | 2.9966 m/s | 736.79 mJ | 3.641 mm | 58.8 parts | 51.3 | 4.000 | 4.00 |
| E | 3 | 18 in | 2.9966 m/s | 1105.18 mJ | 4.500 mm | 64.5 parts | 77.1 | 6.011 | 6.11 |
| | 1 | 18 in | 2.9966 m/s | 368.39 mJ | 2.546 mm | 49.9 parts | 25.6 | 1.995 | |
| | 1 | 27 in | 3.6701 m/s | 552.59 mJ | 3.133 mm | 54.9 parts | 38.3 | 2.989 | |
| | 1 | 36 in | 4.2379 m/s | 736.78 mJ | 3.633 mm | 58.7 parts | 51.1 | 3.983 | |

The widths are in hundredths of the ball's diameter and the volumes in thousandths of its hemisphere, 's Gravesande's units.

The volumes stand as the weights times the heights, 1 : 2 : 3 : 4 : 6, to within six parts in a thousand. They are not exactly in that ratio because each ball falls a little farther in the clay, by its depth z, and equation {{num:eq:clay-balance}} says the volumes go as m (h + z), which the run matches to the figures shown. 's Gravesande's screw removed that excess: he measured the depth of a first hollow, advanced the ball by it and dropped again, so that the ball's fall ended at the bottom of its hollow and the volumes went as m h exactly. The light ball from 18 inches and the second ball from 9 inches dig 0.3705 and 0.3727 cm³, and the light ball from 27 inches and the third from 9 inches 0.5552 and 0.5605 cm³, equal but for the same small excess.

The computed clay is stiffer than 's Gravesande's. His cavity A held 80 thousandths of the hemisphere, 1.16 cm³, against 0.186 cm³ here. The light ball brought about 0.188 J to it, so his clay yielded at about 0.188 J/1.16 cm³ = 0.16 MPa, a sixth of the pressure chosen for the run. The ratios of the volumes do not depend on the pressure, since by equation {{num:eq:clay-balance}} the volume is the work divided by p.

The balls do not take the same time to stop. The light balls stop in 1.35 to 1.39 ms whatever their height, the second ball in 1.93 ms and the third in 2.38 to 2.40 ms. For a shallow hollow the push of equation {{num:eq:clay-push}} is nearly 2π p R z, the push of a spring of stiffness 2π p R, and the time a spring takes to stop a body goes as the square root of the body's mass and does not depend on its speed: 1 : √2 : √3, as the run gives. The time of stopping tells the balls apart by their weights alone. The light ball from 18 inches and the second ball from 9 inches leave the same hollow, one in 1.36 ms and the other in 1.93 ms, as section 836 says.

::: figure clay-dents
{{svg:ch13.clay_dents}}
The eight balls of 's Gravesande's drops in the computed clay. Left: the depth of each ball's lowest point against the time from its entry; the balls of weight 2 and 3 are dashed. Right: the volume of each hollow against the ball's kinetic energy at the clay; the line is p V = ½ m v², the volume a ball would dig with no weight pulling it in the clay. The rings of the heavier balls sit on the dots of the light ball let fall from two and three times the height.
:::

::: sim
`worlds/book/GRAVESANDE_CLAY.scene` holds eight brass balls of radius 0.019 05 m, the solid one of 0.246 15 kg (brass of 8500 kg/m³) and the hollow ones of a third and two thirds of that, let go from rest with their lowest points 9, 18, 27 and 36 inches above the clay. It writes the clay as a Rayleigh function R = p π larger(0, z)(2R − z) √(𝐯·𝐯 + ε²), whose gradient with respect to the velocity is the push of equation {{num:eq:clay-push}} along −𝐯/|𝐯| (A10.1), with z the depth of the ball's lowest point, p = 1 MPa and ε = 0.02 m/s. The ε rounds the push off below about 0.02 m/s, so that the function has a derivative where the ball comes to rest. It lets a ball resting in the clay creep down at $m g ε/(p A)$, under 0.1 mm/s, so the run reads each depth at the first instant the ball's speed falls below 2 mm/s. The solver steps the world by the fourth-order Runge–Kutta rule at 10⁻⁵ s for 0.45 s. The depths agree with equation {{num:eq:clay-balance}}, with the planet's potential in place of $m g (h + z)$, to within 0.9 μm, the rounding by ε. The balls' size, their weights and the heights are 's Gravesande's; the brass's density and the clay's yield pressure are chosen, since he gives neither, and a real clay resists more at a faster impact and springs back a little, which this clay does not.
:::

Émilie du Châtelet{{index:Châtelet, Émilie du}} put the clay at the centre of the last chapter of her *Institutions de physique*, published in Paris in 1740, set out as a course in physics for her son and built on Leibniz's principles.[@detlefsen2022]{{chronology:chatelet1740-institutions}} She gives 's Gravesande's own test of the Cartesian objection, made with the swinging balls of Mariotte's machine, which strike horizontally so that no weight is raised and no time of rising enters.

::: forms Institutions de physique (1740), chapter XXI, section 584
"M. de s'Gravesande a imaginé une expérience qui confirme merveilleusement cette théorie; il affermit dans la Machine de M. Mariotte une boule de terre glaise, & la fit choquer successivement par une boule de cuivre, dont la masse étoit trois & la vîtesse un, & par une autre boule de même métal dont la vîtesse étoit 3. & la masse un". The impression made by the ball of speed 3 was "toujours beaucoup plus grand que celui que faisoit la boule 3. avec la vîtesse un". When the two struck together a clay ball hung freely from a thread, "la boule de terre glaise n'étoit point ébranlée, les deux boules de cuivre restoient en repos & également enfoncées dans la terre glaise"; each hollow was larger than the heavy ball's alone and smaller than the light ball's alone, "car la boule 3. avoit employé sa force à enfoncer la terre glaise, & son enfoncement avoit été augmenté par l'effort de la boule 1. qui a pressé la boule de terre glaise contre la boule 3. ce qui a diminué l'enfoncement de cette boule un".[@chatelet1740institutions, §584, 441–442]
::: modern
"M. 's Gravesande devised an experiment that confirms this theory wonderfully. He fixed a ball of clay in Mariotte's machine and had it struck in turn by a copper ball of mass three and speed one, and by another of the same metal of speed 3 and mass one." The ball of speed 3 always left the much larger impression. Struck by both at once, the free clay ball "was not moved at all, the two copper balls stayed at rest and equally sunk in the clay", because "ball 3 had used its force to sink into the clay, and its impression had been increased by the push of ball 1, which pressed the clay ball against ball 3, and this diminished the impression of ball one". The translation is ours; Bour and Zinsser's is in the edition of 2009.[@chatelet2009, §584]

The two balls carry equal quantities of motion, 3 × 1 = 1 × 3, and unequal m v², 3 × 1² = 3 against 1 × 3² = 9.
:::

The test can be made in the same computed clay. A copper ball of 0.6 kg moving at 1 m/s and one of 0.2 kg moving at 3 m/s each carry 0.6 kg m/s. Struck into a clay that does not move, the light fast ball leaves a hollow of 0.9002 cm³ and the heavy slow one 0.3006 cm³, in the ratio 2.9949, the ratio of their m v², 9 to 3. A second pair, alike, strikes a free ball of clay of 0.94 kg from opposite sides at the same instant. The three bodies end at rest together, to within 10⁻¹⁵ m/s; the clay ball moves at most 0.226 m/s while the hollows form and ends 0.30 mm from where it started. The hollows are 0.376 cm³ from the heavy ball and 0.826 cm³ from the light one. Both lie between the hollows that the two balls leave alone, as du Châtelet reports, but they are not equal. The clay ball is pushed harder from the side of the light ball, whose hollow deepens faster, so it moves toward the heavy ball while the hollows form, and the heavy ball's hollow takes part of the light ball's energy: the transfer du Châtelet describes, which in this clay falls well short of making the hollows equal.

The equal and opposite quantities of motion decide that the three bodies end at rest together, since their sum is zero before the impact and stays zero. The balls' ½ m v², 1.2 J between them, decides how much clay is moved, and all of it goes into the two hollows.

## D'Alembert's resolution {#sec:alembert}

D'Alembert's *Traité de dynamique* appeared in Paris in 1743.{{chronology:alembert1743-traite}} Its subject is the motion of systems of bodies joined to one another, which d'Alembert reduced to equilibrium by a principle that bears his name ({{ref:ch:15}}). The preface explains why the book says nothing of living forces.

::: forms Traité de dynamique (1743), preface, pages xvi–xxi
"la fameuse question des forces vives. Cette question qui depuis vingt ans partage les Géomètres, consiste à savoir, si la force des Corps en Mouvement est proportionnelle au produit de la masse par la vitesse, ou au produit de la masse par le quarré de la vitesse." "Malgré les disputes que cette question a causées, l'inutilité parfaite dont elle est pour la Méchanique, m'a engagé à n'en faire aucune mention dans l'Ouvrage que je donne aujourd'hui." A body's force may be measured by the obstacles it overcomes, and in a retarded motion "le nombre des obstacles vaincus est comme le quarré de la vitesse"; or by the sum of the resistances, and then it is as the quantity of motion, since "la quantité de Mouvement que le Corps perd à chaque instant, est proportionnelle au produit de la résistance par la durée infiniment petite de l'instant, & que la somme de ces produits, est évidemment la résistance totale". So "toute la question ne peut plus consister, que dans une discussion Métaphysique très-futile, ou dans une dispute de mots plus indigne encore d'occuper des Philosophes".[@alembert1743, xvi–xxi]
::: modern
"The famous question of living forces. This question, which has divided the geometers for twenty years, is whether the force of bodies in motion is proportional to the product of the mass by the speed, or to the product of the mass by the square of the speed." Its "perfect uselessness for mechanics" kept it out of the book. Counted by the resistance over each instant of time, a body's force is its quantity of motion; counted by the obstacles overcome, it is the square of the speed; the question is "a dispute of words".

In modern form the two counts are two integrals of one force: over the time, $∫ F dt = Δ(m v)$; over the distance, $∫ F dx = Δ(½ m v²)$. In the second edition of 1758 d'Alembert added that the effect counted as the distance travelled until the motion is spent goes as the square of the speed.[@alembert1758, xxii–xxiii]
:::

The two counts follow from the equation of motion for a body moving along a line, in the two forms Euler had given it in the *Mechanica* of 1736 ({{ref:ch:12}}). Let a resistance of size F(t) act against the motion of a body of mass m. The first form,

m dv = −F dt,

says that in each instant the body loses a quantity of motion equal to the resistance times the duration of the instant. Summing over the instants from the start, where the speed is v₀, to the moment the body stops,

m v₀ = ∫ F dt.  {#eq:impulse-measure}

The quantity of motion is the resistance summed over the time. The sum ∫ F dt is the *{{define:impulse}}* of the force over that time, and the statement for any force and any change of speed, ∫ F dt = m v₁ − m v₀, is the theorem of impulse and momentum.

The second form multiplies the first by the speed. Since v dt = dx, the distance covered in the instant,

m v dv = −F dx.

The left side is the differential of ½ m v². Summing over the distances from the start to the stop,

½ m v₀² = ∫ F dx.  {#eq:work-measure}

Half the vis viva is the resistance summed over the distance. A clay, a spring or a set of obstacles that each take a fixed amount from the body as it passes counts the distance, and so counts m v².

The equal-momentum run shows both sums on one ball each. The clay's push on the heavy ball and on the light ball, read from the run, have equal areas under them against the time, 0.5988 and 0.5997 N s, each the ball's 0.6 kg m/s. Against the depth their areas are 0.3000 and 0.9000 J, each ½ m v₀² ({{ref:fig:two-measures}}). The light ball is stopped in 2.26 ms and the heavy one in 3.19 ms: the clay's push on the light ball is the larger at each depth because the push grows with the depth, and the light ball goes deeper. Over the time the larger push acts the shorter while, and the sums over the time come out equal.

::: figure two-measures
{{svg:ch13.two_measures}}
The clay's push on the two balls of equal quantity of motion, 0.6 kg moving at 1 m/s (blue) and 0.2 kg moving at 3 m/s (pink), from the run. Left: the push against the time from entry; the shaded areas are equal, 0.5988 N s each, the ball's quantity of motion. Right: the same push against the depth; the areas are 0.3000 J and 0.9000 J, each half the ball's m v².
:::

::: sim
`worlds/book/EQUAL_MOMENTUM_CLAY.scene` holds four copper balls, of 0.6 kg and radius 0.0252 m and of 0.2 kg and radius 0.0175 m (copper at 8960 kg/m³), and a free clay ball of 0.94 kg and radius 0.05 m, with no planet: the balls hang from threads in the apparatus, which hold their weight, and strike horizontally. Each clay is the Rayleigh function of `GRAVESANDE_CLAY` with ε = 0.02 m/s, written in the ball's velocity relative to the clay, so that the push on a ball and on the clay ball are equal and opposite. The dent in the free clay ball is taken as a dent in a flat surface, a fair model while the depth, under 4 mm, is small against the clay ball's 50 mm. RK4 at 10⁻⁵ s for 0.03 s. The push is read as the change of each ball's momentum over two steps; the sums ∫ F dt and ∫ F dx are the run's changes of m v and ½ m v², and the hollows' volumes against ½ m v₀²/p, 0.3000 and 0.9000 cm³, agree to 0.20 per cent.
:::

The dispute did not end with the preface. The conservation of vis viva went on being used as a principle of mechanics, and Daniel Bernoulli's *Hydrodynamica* of 1738 had already founded the flow of water on it ({{ref:ch:16}}). How long a resistance takes to stop a body is given by equation {{num:eq:impulse-measure}}, and how far the body goes against it by equation {{num:eq:work-measure}}.

## Work and the work–energy theorem {#sec:work}

Equation {{num:eq:work-measure}} holds for a body moving along a straight line, with the force along that line. A force at an angle to the motion, or a body moving along a curve, needs the force resolved at each place along the path, and the sum taken over the curve. The quantity that results is the work.

Let a body move along a path C from the place 𝐫_A to the place 𝐫_B, and let the force on it at the place 𝐫 be 𝐅(𝐫). Cut the path into short pieces Δ𝐫. Over one piece the force is nearly constant, and only its part along the piece pushes the body along it; that part times the length of the piece is the scalar product 𝐅·Δ𝐫 = |𝐅| |Δ𝐫| cos θ, θ the angle between them. The {{define:work}} of the force along the path is the limit of the sum of these products as the pieces shrink, the line integral

W_{AB} = ∫_C 𝐅·d𝐫.  {#eq:work}

{{index:line integral}}A line integral is computed by writing the path as a function of one number. Let the place on C be 𝐫(u) as u runs from u_A to u_B, with 𝐫(u_A) = 𝐫_A and 𝐫(u_B) = 𝐫_B. The piece of path for the step du is d𝐫 = (d𝐫/du) du, and

∫_C 𝐅·d𝐫 = ∫_{u_A}^{u_B} 𝐅(𝐫(u))·(d𝐫/du) du.  {#eq:line-integral}

The right side is an ordinary integral in u. A different choice of the number u along the same path gives the same integral, by the rule for a change of variable, so long as u runs from A to B.

The unit of work is the newton metre, called the *joule*{{index:joule}}: 1 J = 1 N m = 1 kg m²/s². The name *travail* for this quantity, and *force vive* for half the vis viva, ½ m v², were given by Gaspard-Gustave Coriolis{{index:Coriolis, Gaspard-Gustave}} (1792–1843) in his *Du calcul de l'effet des machines* of 1829, a book for engineers on the work machines take in and give out.[@costabel1971]{{chronology:coriolis1829-travail}}

::: forms Du calcul de l'effet des machines (1829), preface and articles 16–17
"J'ai employé dans cet Ouvrage quelques dénominations nouvelles: je désigne par le nom de travail la quantité qu'on appelle assez communément puissance mécanique, quantité d'action ou effet dynamique". "Je me suis permis encore une légère innovation en appelant force vive le produit du poids par la hauteur due à la vitesse. Cette force vive n'est que la moitié du produit de ce qu'on a désigné jusqu'à présent par ce nom, c'est-à-dire de la masse par le carré de la vitesse." "Il est très gênant d'avoir un nom pour le double d'une quantité qu'on retrouve à chaque instant." In article 16 the quantity ∫P ds is named "travail dynamique, ou simplement travail".[@coriolis1829calcul, preface, arts. 16–17]
::: modern
"I have used some new names in this work: I call work the quantity commonly called mechanical power, quantity of action or dynamical effect." "I have also allowed myself a slight innovation in calling living force the product of the weight by the height due to the speed. This living force is only half of what has so far been given that name, the mass times the square of the speed." "It is very awkward to have a name for the double of a quantity one meets at every moment." The height due to the speed v is the height h from which a body must fall to gain it, v²/2g, so the weight times that height is m g × v²/2g = ½ m v². Coriolis's P ds is our 𝐅·d𝐫 for a force P along the path element ds.
:::

::: example quarter-circle The work of the weight along the quarter circle
A ball slides from A at (0, 2 m) to B at (1 m, 1 m), once along the quarter circle of the brachistochrone race ({{ref:ch:11}}), of radius R = 1 m and centred at (1 m, 2 m), and once along the straight line. Take the pull of the same size and direction everywhere, and find its work along each path with equation {{num:eq:line-integral}}. With θ the angle of the radius below the horizontal through the centre, the place on the circle and its rate are

𝐫(θ) = (R − R cos θ, 2 m − R sin θ),

d𝐫/dθ = (R sin θ, −R cos θ),

from θ = 0 at A to θ = π/2 at B. The weight of a body of mass m is 𝐅 = (0, −m g). Its scalar product with d𝐫/dθ is

𝐅·(d𝐫/dθ) = 0 × R sin θ + (−m g)(−R cos θ) = m g R cos θ.

The work is

W = ∫_0^{π/2} m g R cos θ dθ = m g R (sin(π/2) − sin 0) = m g R.

On the straight line take u the distance from A, 0 to √2 m:

𝐫(u) = (u/√2, 2 m − u/√2),  d𝐫/du = (1/√2, −1/√2),

𝐅·(d𝐫/du) = m g/√2,

W = ∫_0^{√2 m} (m g/√2) du = m g × 1 m.

For a table-tennis ball, m = 0.0027 kg, with g = 9.8202 m/s², the Earth's pull halfway down:

W = 0.0027 kg × 9.8202 m/s² × 1 m = 0.026 515 J

on either path. A pull of fixed size and direction does the same work along any path between the same points, the pull times the drop, since only the downward part of each step of the path enters the scalar product.
:::

The work of the force and the change of the body's motion are tied by the second law. Let 𝐅 be the whole force on a body of mass m, and let the body move by the equation of motion m d𝐯/dt = 𝐅 of {{ref:ch:12}} from A at the time t_A, with the velocity 𝐯_A, to B at t_B, with 𝐯_B. Along the path that it takes, d𝐫 = 𝐯 dt, the line integral becomes an integral over the time, and its integrand turns out to be the rate of change of ½ m 𝐯·𝐯.

::: proof The work–energy theorem
1. Along the motion, 𝐫 = 𝐫(t), so by equation {{num:eq:line-integral}} with u = t, $W_{AB} = ∫_{t_A}^{t_B} 𝐅·𝐯 dt$.
2. By the equation of motion, $𝐅 = m d𝐯/dt$, so $𝐅·𝐯 = m (d𝐯/dt)·𝐯$.
3. The derivative of 𝐯·𝐯 is $(d𝐯/dt)·𝐯 + 𝐯·(d𝐯/dt) = 2 𝐯·(d𝐯/dt)$, by the product rule for the scalar product.
4. So $𝐅·𝐯 = d(½ m 𝐯·𝐯)/dt$.
5. The integral of a derivative is the difference of the function's values at the ends: $W_{AB} = ½ m 𝐯_B·𝐯_B − ½ m 𝐯_A·𝐯_A$.
:::

The quantity ½ m |𝐯|² is the {{define:kinetic energy}} K of the body, half its vis viva, and the result is the *work–energy theorem*{{index:work–energy theorem}}:

W_{AB} = K_B − K_A,  K = ½ m |𝐯|².  {#eq:work-energy}

The theorem holds for every force and every path, because it is the equation of motion summed along the path. The factor ½ is the one that makes it hold with no other number in it, and it is Coriolis's: Leibniz's m v² is twice the work that stops the body. A force at right angles to the velocity at every instant, like the pull of a string on a whirled stone or the push of a smooth wire on a bead, does no work and leaves the speed unchanged; the wire bends the bead's path and gives it no energy.

The rate at which a force does work is its {{define:power}}, the work per unit of time, measured in watts (1 W = 1 J/s). From step 1 of the proof,

P = dW/dt = 𝐅·𝐯.

The theorem can be put to a run. Four hollow balls of 40 mm and 2.7 g, the size and mass of a table-tennis ball, slide from rest at A to B on smooth wires, two on the straight line and two on the quarter circle of {{ref:ex:quarter-circle}}, in the Earth's pull computed from its mass at each ball's place. One ball on each wire moves in a vacuum and the other in still air, which pushes back on it with the force −k |𝐯| 𝐯 of {{ref:ch:12}}. The run gives:

| wire | air | time to B | speed at B | kinetic energy at B | weight's work along the run's path | air's work along the run's path |
|---|---|---|---|---|---|---|
| line | none | 0.6382 s | 4.4318 m/s | 26.5146 mJ | 26.5146 mJ | 0 |
| circle | none | 0.5917 s | 4.4318 m/s | 26.5146 mJ | 26.5146 mJ | 0 |
| line | still air | 0.6582 s | 4.0494 m/s | 22.1367 mJ | 26.5146 mJ | −4.3779 mJ |
| circle | still air | 0.6160 s | 3.8946 m/s | 20.4769 mJ | 26.5146 mJ | −6.0377 mJ |

The weight's work and the air's work are line integrals computed along each ball's recorded path, the first of 𝐅 = −G M m 𝐫/r³ against the steps of the place, the second of the air's push, whose work over each step is −k |𝐯|³ dt. In each row the two add to the kinetic energy at B, to 0.0000 mJ, which is the work–energy theorem read from the run. In a vacuum the two balls arrive with the same speed, though at different times. In air the ball on the circle, whose path is longer by 11.1 per cent and which goes faster on most of it, loses more ({{ref:fig:wires}}).

::: figure wires
{{svg:ch13.two_wires}}
The four balls on the two wires from A to B, from the run. Left: the wires, with each ball's place every 0.05 s (rings in air, dots in a vacuum). Right: the kinetic energy of each ball against the height it has fallen; in a vacuum both wires give the line K = m g × drop (the two curves lie on it), and in air each falls below it by the air's work so far, more on the circle than on the line. Near B the circle runs almost level, so the drop hardly grows while the air goes on taking energy, and the dashed curve of the circle turns down.
:::

::: sim
`worlds/book/TWO_WIRES_WORK.scene` writes each ball's place from one coordinate, the distance along the line or the angle on the circle, as `BRACHISTOCHRONE` does, and the air as the Rayleigh function $k (𝐯·𝐯 + ε²)^{3/2}/3$ with ε = 10⁻³ m/s, smooth at the start from rest; k = ½ ρ C_d A = 3.5555 × 10⁻⁴ kg/m. RK4 at 2 × 10⁻⁴ s. The reduction integrates the weight's work by the trapezoid rule over the recorded places and checks it against the closed form G M m (1/r_B − 1/r_A) = 26.51459 mJ; the line integrals along the line and the circle agree with it to 2.3 × 10⁻⁸ mJ, the trapezoid rule's error over steps of 2 × 10⁻⁴ s. The kinetic energy in a vacuum agrees with it to 2.0 × 10⁻⁶ mJ.
:::

## When a force has a potential {#sec:potential}

The weight's work from A to B came out the same along both wires, and the air's did not. A force whose work between two places is the same along every path that joins them is a *{{define:conservative force}}*. Its work round a closed path, out along one path and back along another, is zero, since the way back undoes the way out. The air is not conservative: its push always opposes the motion, so its work along any path is negative, and round a closed path it cannot cancel.

For a conservative force a function of place can be defined whose fall is the work. Fix a place O and let

U(𝐫) = −∫_O^{𝐫} 𝐅·d𝐫  {#eq:potential}

along any path from O to 𝐫; the definition does not depend on the path, because the force is conservative. U is the {{define:potential energy}} of the body at 𝐫. The work from A to B is then the fall of U,

W_{AB} = U(𝐫_A) − U(𝐫_B),

since a path from O to B may go through A. The choice of O changes U by a constant and changes no work.

For the weight in a pull of fixed size and direction, with y the height, U = m g y. For the pull of a planet of mass M on a body of mass m at the distance r from its centre, with O taken infinitely far away,

U(r) = −G M m/r.

The pull points to the planet's centre, so only the part of a step along the radius does work, and the work comes out as an integral in r alone.

::: proof The potential energy of the planet's pull
1. The pull is $𝐅 = −G M m 𝐫/r³$. On a piece d𝐫 of any path, $𝐫·d𝐫 = ½ d(𝐫·𝐫) = ½ d(r²) = r dr$.
2. So $𝐅·d𝐫 = −G M m r dr/r³ = −G M m dr/r²$.
3. Along any path from the distance r_A to the distance r_B, $W = ∫_{r_A}^{r_B} −G M m dr/r² = G M m (1/r_B − 1/r_A)$, which depends on the ends alone.
4. With O at r = ∞, $U(r) = −W_{O→r} = −G M m/r$.
:::

The work–energy theorem and the potential together give the energy integral. If the only forces that do work on a body are conservative, the work from A to B is both K_B − K_A and U_A − U_B, so

K_A + U_A = K_B + U_B.  {#eq:energy-integral}

The sum E = K + U, the {{define:mechanical energy}}, keeps its value along every motion. This is the integral of motion that {{ref:ch:12}} found for a body moving along a line, $½ m v² − ∫ F dx$, now for any path in space. It turns the problem of the bead on any wire into a single relation between its speed and its height, $½ m v² = U_A − U(𝐫)$, with no need to know how long the bead took. The two balls in a vacuum, on the line and on the circle, came to B with one speed for that reason.

How can one tell whether a force given at each place is conservative, without trying every path? In the plane, write 𝐅 = (F_x, F_y). If F is conservative with potential U, then over a short step in x alone the work is F_x dx and the fall of U is −(∂U/∂x) dx, so F_x = −∂U/∂x, and in the same way F_y = −∂U/∂y. The expression F_x dx + F_y dy is then the differential of the function −U, an *exact differential*{{index:exact differential}}. Since the order of two partial derivatives can be exchanged for a function with continuous second derivatives,

∂F_x/∂y = −∂²U/∂y∂x = −∂²U/∂x∂y = ∂F_y/∂x.  {#eq:exactness}

The condition is necessary. On a region with no holes it is also sufficient, by the theorem in the plane that carries George Green's name: the work round a closed curve equals the integral of $∂F_y/∂x − ∂F_x/∂y$ over the area it encloses, and that integral vanishes for every curve when the integrand does.

::: example whirl Two forces tested
Test the planet's pull, and a force that turns about a point, by equation {{num:eq:exactness}}, and find the work of the second round a circle.

In a plane through the planet's centre the pull has the components F_x = −G M m x/r³ and F_y = −G M m y/r³, with $r = √(x² + y²)$. Since $∂r/∂y = y/r$,

∂F_x/∂y = −G M m x × (−3) r⁻⁴ (y/r) = 3 G M m x y/r⁵,

and by the same steps with x and y exchanged, $∂F_y/∂x = 3 G M m x y/r⁵$. The two are equal, and the pull is conservative, as the proof above showed.

The turning force is $𝐅 = c (−y, x)$, with the constant c in newtons per metre: at each place it points round the origin, at right angles to the radius, with a size proportional to the distance. Then

∂F_x/∂y = −c,  ∂F_y/∂x = c,

and these differ. Round the circle of radius a, $𝐫(φ) = (a cos φ, a sin φ)$ and $d𝐫/dφ = (−a sin φ, a cos φ)$, so

𝐅·(d𝐫/dφ) = c (−a sin φ)(−a sin φ) + c (a cos φ)(a cos φ) = c a²,

W = ∫_0^{2π} c a² dφ = 2π c a².

With c = 1 N/m and a = 1 m the force does 6.283 J on a body carried once round, and on a body carried round the other way it does −6.283 J. No function U can give this force, since a body carried round the circle comes back to its starting place with its U unchanged and 6.283 J of work done on it. Twice the area enclosed, 2π a², times c is the integral of $∂F_y/∂x − ∂F_x/∂y = 2c$ over the disc, as Green's theorem says.
:::

::: figure fields
{{svg:ch13.fields}}
Two forces of the plane, drawn as arrows at a grid of places, with two paths between the same points A and B. Left: the planet's pull near a planet at the centre (drawn not to scale), which is conservative; its work along the two paths is equal. Right: the turning force c(−y, x), which is not; its work along the two paths differs by 2c times the area between them, the shaded region.
:::

The forces of the solar system are conservative in this sense. For any number of bodies that attract one another as the inverse square of their distances, the forces on every body are the partial derivatives of one function of all the places,

U = −Σ_{i<j} G m_i m_j / r_{ij},

with $r_{ij}$ the distance between bodies i and j: the force on body i is −∂U/∂𝐫_i, each component the partial derivative of U with respect to one of that body's coordinates. Joseph-Louis Lagrange{{index:Lagrange, Joseph-Louis}} wrote the attractions of many bodies in this way in a memoir on bodies that attract one another as the inverse squares of their distances, printed by the Berlin academy for 1777.

::: forms Remarques générales sur le mouvement de plusieurs corps qui s'attirent mutuellement en raison inverse des carrés des distances (1777), articles 1, 2, 8 and 9
For bodies M, M′, M″, … at the coordinates x, y, z; x′, y′, z′; …, "qu'on fasse, pour abréger", Ω = MM′/√((x − x′)² + (y − y′)² + (z − z′)²) + MM″/√((x − x″)² + …) + M′M″/√((x′ − x″)² + …) + …; then (1/M) dΩ/dx, (1/M) dΩ/dy and (1/M) dΩ/dz are "les forces avec lesquelles le corps M est attiré par les autres corps", and with dt constant the motion of M obeys d²x/dt² = (1/M) dΩ/dx and its fellows. "Cette manière de représenter les forces est, comme l'on voit, extrêmement commode par sa simplicité et par sa généralité." From the equations he derives the integral Ω + h = M (dx² + dy² + dz²)/2dt² + M′ (dx′² + dy′² + dz′²)/2dt² + …, which "contient le principe de la conservation des forces vives". The integrals "sont connues depuis longtemps; mais la manière dont nous y sommes parvenus, par la considération de la fonction Ω, est nouvelle et peut être utile dans d'autres occasions".[@lagrange1777remarques, arts. 1–2, 8–9]
::: modern
Lagrange takes the attraction as the mass divided by the square of the distance, with no constant, so that G Ω = −U. His "forces" (1/M) dΩ/dx are accelerations, the force on a body divided by its mass. With the constant restored, his integral reads Σ ½ m_i |𝐯_i|² = G Ω + h, that is, K + U = h: the energy integral of equation {{num:eq:energy-integral}} for the whole system, Lagrange's constant h being its energy. The conservation of living forces is this integral with the factor ½ put in.
:::

Laplace and Green made the function a theory of its own, the theory of the potential.

The air on the wires and the clay are the cases where the energy integral fails. Neither has a potential: each takes work from the bodies that pass through it and does not give it back. The work the clay takes from a ball is not lost, though mechanics alone cannot follow it further: the clay is a little warmer after the ball has stopped. How much work warms a pound of water by a degree, Joule measured with a paddle wheel in the 1840s.

## Problems

::: problem leibniz-general derivation
★ Leibniz chose 1 lb and 4 ells against 4 lb and 1 ell. Show that for any two bodies of masses m₁ and m₂ let fall from heights h₁ and h₂ with m₁ h₁ = m₂ h₂, the quantities of motion at the bottom stand as $√(m₁/m₂)$ to 1 and the products m v² are equal.
::: shows
The speeds are $v_i = √(2 g h_i)$, so $m₁v₁/(m₂v₂) = (m₁/m₂)√(h₁/h₂) = (m₁/m₂)√(m₂/m₁) = √(m₁/m₂)$, and $m_i v_i² = 2 g m_i h_i$, which are equal.
:::

::: problem clay-depth computational
★ 's Gravesande's solid ball, of radius R = 0.019 05 m and mass 0.246 15 kg, falls 9 inches into a clay of yield pressure 1 MPa. Neglecting the weight's work in the clay and taking the cap's volume as π R z², estimate the depth of the hollow, and then correct the estimate for the term −π z³/3 and for the fall m g z.
::: shows
The energy at the clay is m g × 0.2286 m = 0.5526 J with g = 9.8202 m/s², and $z ≈ √(0.5526 J/(10⁶ Pa × π × 0.019 05 m))$ = 3.04 mm. Solving $m g (0.2286 m + z) = p π z² (R − z/3)$ gives 3.147 mm, the depth of cavity C in the table.
:::

::: problem time-objection conceptual
★★ The Cartesians said that the one-pound body of Leibniz's case acts for twice the time of the four-pound body as each rises, and so does twice the work with half the quantity of motion. Show from equation {{num:eq:impulse-measure}} that the impulse of the weight over each rise equals the body's quantity of motion at the bottom, and from equation {{num:eq:work-measure}} that the weight's work over each rise equals half its m v². Which statement is the Cartesians', and which Leibniz's?
::: shows
The rise times are t = v/g, so the impulses m g t are m v, 2.22 and 4.44 kg m/s, as 1 : 2; the works m g h are equal. Both statements hold: the Cartesians counted $∫ F dt$, Leibniz $∫ F dx$.
:::

::: problem parabola-work computational
★★ A ball of 0.1 kg is thrown at 10 m/s and 45 degrees in a uniform pull g = 9.8 m/s². Write its path as 𝐫(t) and compute the weight's work from the throw to the top as a line integral, then check it against the change of kinetic energy.
::: shows
With $𝐫 = (7.071 t, 7.071 t − 4.9 t²)$ in metres and seconds, the top is at t = 0.7215 s, and $W = ∫ (0, −0.98)·(7.071, 7.071 − 9.8 t) dt$ = −2.5 J; K falls from 5 J to $½ × 0.1 × 7.071²$ = 2.5 J.
:::

::: problem exactness derivation
★★ Test the forces (2xy, x²) and (y, 2x) for exactness, find a potential for the one that has it, and compute the work of the other from (0, 0) to (1, 1) along the line y = x and along the path through (1, 0).
::: shows
For (2xy, x²), $∂F_x/∂y = 2x = ∂F_y/∂x$, and $U = −x² y$. For (y, 2x) the derivatives are 1 and 2; the work along y = x is $∫ (x + 2x) dx$ = 1.5, and through (1, 0) it is $0 + ∫ 2 dy$ = 2.
:::

::: problem pair-of-balls derivation
★★★ In du Châtelet's test, two soft balls of masses m₁ and m₂ meet head on with speeds v₁ and v₂, m₁v₁ = m₂v₂, and a free soft body of mass M between them. Show that if all three end at rest, the work taken by the clay is ½ m₁v₁² + ½ m₂v₂², whatever M; and that the two hollows can be equal only if the clay ball moves during the impact.
::: shows
The total momentum is zero, so all three can end at rest, and then all the kinetic energy has gone into the hollows. If the clay ball stayed at rest, each hollow would hold its own ball's ½ m v², unequal unless m₁ = m₂; equal hollows need the clay ball to move and pass work from one side to the other.
:::

::: problem clay-time estimate
★★★ For a hollow shallow against the ball, z ≪ R, the clay's push of equation {{num:eq:clay-push}} is nearly 2π p R z, the push of a spring. Treat the clay as that spring and neglect the weight, and estimate the time from entry to rest for 's Gravesande's light ball, 0.082 05 kg, and his solid ball, 0.246 15 kg, both of radius 0.019 05 m, in a clay of 1 MPa. The run gives 1.35 to 1.39 ms and 2.38 to 2.40 ms. Name the two terms the estimate left out, and say which way each moves the time.
::: shows
The stiffness is 2π × 10⁶ Pa × 0.019 05 m = 1.197 × 10⁵ N/m, so ω = √(1.197 × 10⁵/0.082 05) = 1208 rad/s and √(1.197 × 10⁵/0.246 15) = 697 rad/s, and the balls stop after a quarter period, π/(2ω) = 1.30 ms and 2.25 ms, whatever their speed. The push is less than the spring's by π p z², which lengthens the stop, more for the deeper hollows; the weight goes on pushing the ball in, which lengthens it too. The run's times also include the last crawl down to 2 mm/s.
:::

## Further reading

- Gottfried Wilhelm Leibniz, "Brevis demonstratio erroris memorabilis Cartesii" (1686), the paper of three pages that began the dispute [@leibniz1686a]; Leroy Loemker's English translation is in his *Philosophical Papers and Letters*.
- Émilie du Châtelet, Chapter 21 of the *Institutions de physique*, on the force of bodies, in the translation of Bour and Zinsser, for the dispute as one of its parties set it out in 1740, with the clay experiments [@chatelet2009, §§573–584].
- Jean le Rond d'Alembert, *Traité de dynamique* (1743), the preface, for the two measures in his own words [@alembert1743, xvi–xxiv].
- Carolyn Iltis, "Leibniz and the Vis Viva Controversy", for the dispute from 1686 to d'Alembert [@iltis1971].
- Jip van Besouw, "'s Gravesande on the Application of Mathematics in Physics and Philosophy", for the clay experiments and their place in 's Gravesande's mechanics [@vanbesouw2017].
