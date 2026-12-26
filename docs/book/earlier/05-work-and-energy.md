# Work and energy

In 1686 Gottfried Wilhelm Leibniz{{index:Leibniz, Gottfried Wilhelm}} posed a problem to the followers of Descartes{{index:Descartes, René}} that they could not answer on their own terms. Lifting a body of one pound to a height of four feet, he supposed, takes as much force as lifting a body of four pounds to a height of one foot, and a body falling from a height acquires a force that would carry it back to the same height. The two bodies, falling from their two heights, must then arrive with equal force. Descartes had measured force by the quantity of motion, the product of a body's mass and its speed. But Galileo{{index:Galilei, Galileo}} had shown that a body falling four feet acquires only twice the speed of one falling one foot, so the quantity of motion of the light body at the bottom is 1 × 2 = 2, and that of the heavy one 4 × 1 = 4. "Hence the quantity of the motion of the body A at the point D is half the quantity of motion of the body B at the point F, yet their forces are equal, and there is therefore a great difference between the quantity of motion and the force."{{chronology:leibniz1686-force}}[@leibniz1686, §17; see also @leibniz1686a, 162]

Both bodies can do the same thing: raise a pound four feet, or four pounds one foot. Yet they carry different quantities of motion. Something other than the quantity of motion measures what a moving body can accomplish, and it is the subject of this chapter. The quantity is {{define:energy}}, and the chapter derives it from Newton's second law, shows that it is kept whenever the laws of force do not change with time, breaks it by changing a law in the middle of a run, and measures how far the engine's own integrator fails to keep it. It closes on the experiments by which James Joule{{index:Joule, James Prescott}} showed that the energy a motion loses to friction is not lost but turned to heat, at a fixed rate of exchange.

The chapter follows the logic of the derivation, and the history at its two ends: the dispute that the derivation settles, and the measurement that carried the idea past mechanics.

## Two measures of a motion {#sec:vis-viva}

Leibniz's{{index:Leibniz, Gottfried Wilhelm}} argument is short enough to check on numbers. Let body A be one pound, 0.4536 kg, fallen four feet, 1.2192 m, and body B four pounds fallen one foot. A body falling from rest through a height h reaches the speed √(2gh), the result of {{ref:ch:2}}; in the Earth's pull at its mean radius, g = 9.820 22 m/s², A arrives at 4.893 m/s and B at 2.447 m/s. Their quantities of motion, m v, are 2.220 and 4.439 kg m/s, in the ratio 1 : 2, as Leibniz said. The products of mass and the square of the speed are 10.86 and 10.86 kg m²/s², equal to the last digit the engine's arithmetic carries ({{ref:fig:leibniz}}).

::: figure leibniz
{{svg:ch05.leibniz}}
Leibniz's two bodies, worked in the engine's arithmetic: one pound fallen four feet (A) and four pounds fallen one foot (B), in the Earth's pull at its mean radius. Their quantities of motion, m v, stand as 1 : 2 (left); their kinetic energies, ½ m v², are both 5.431 J (right), equal to the last digit. The ranges, from the uncertainty of the Earth's G M, are parts in 10⁸, too small to see.
:::

The product m v² had appeared in print before Leibniz's{{index:Leibniz, Gottfried Wilhelm}} paper, in a context that makes its importance plain. Christiaan Huygens's{{index:Huygens, Christiaan}} rules for the collision of hard bodies, published by the Royal Society in 1669, include a sixth: "the sum of the products made by the mass of each hard body multiplied into the square of its speed is the same before and after their meeting"{{chronology:huygens1669-rules}}.[@huygens1669, 928] His fifth said that the quantity of motion of the two bodies can be increased or diminished by their meeting, but that the same quantity always remains toward the same side, the quantity of contrary motion being subtracted. Huygens therefore had both measures, each kept in its own sense: the quantity of motion with its direction counted, and the sum of the m v² for hard bodies. Descartes's{{index:Descartes, René}} error, in this light, was to count the quantity of motion without its direction.

Leibniz{{index:Leibniz, Gottfried Wilhelm}} called m v² the {{define:vis viva}}, the living force, and the dispute between his followers and the Cartesians over which measure was the true force ran for half a century. The resolution is a pair of identities that follow from the second law, and they make the dispute one about words. A force acting for a time changes the quantity of motion; a force acting through a distance changes the vis viva. Neither is the force. {{ref:ch:6}} takes up the first identity; this chapter derives the second.[^dalembert]

[^dalembert]: The resolution is usually credited to Jean le Rond d'Alembert{{index:Alembert, Jean le Rond d'}}, in the preface to his *Traité de dynamique* of 1743, which calls the question a "dispute de mots" of "l'inutilité parfaite" for mechanics [@alembert1743, xvii, xxi]. The preface of 1743 measures a moving body's force by the sum of the resistances over the instants, which goes as the quantity of motion, or by the number of obstacles overcome, which goes as the square of the speed [@alembert1743, xix–xxi]. The paragraph that takes the effect as the distance travelled until the motion is spent, which goes as the square of the speed, is added in the second edition of 1758 [@alembert1758, xxii–xxiii]. Carolyn Iltis's account of the controversy, *Isis* 62 (1971), 21–35, is listed as unread in `docs/project/sources/TO_READ.md`.

## Work, and the work–energy theorem {#sec:work-energy}

A constant force F acts on a body while the body moves through a displacement d. The {{define:work}} the force does is

W = F · d,  {#eq:work}

the dot product of the two vectors: the length of the force times the length of the displacement times the cosine of the angle between them, or, component by component, F_x d_x + F_y d_y + F_z d_z. Only the part of the force along the displacement does work. A force along the motion does positive work, a force against it negative work, and a force across it none. Work is a scalar, and its unit is the newton metre, the {{define:joule}}: 1 J = 1 N m = 1 kg m²/s².

The {{define:kinetic energy}} of a body of mass m moving at velocity v is

K = ½ m v · v,  {#eq:kinetic}

half Leibniz's{{index:Leibniz, Gottfried Wilhelm}} vis viva. The factor ½ is chosen so that the following theorem has no factor in it.

The work–energy theorem states that the total work done on a body equals the change in its kinetic energy. We derive it for a force that may vary along the path. Divide the path into pieces short enough that the force is constant over each, of displacement dx; the work done over one piece is F · dx. During that piece the body moves at velocity v for a time dt, so dx = v dt, and by the second law F = m dv/dt. Then

F · dx = m (dv/dt) · v dt = m v · dv = d(½ m v · v),  {#eq:work-step}

the last step because the differential of v · v is 2 v · dv. Summing over the pieces, the work done along the path from the place a body has kinetic energy K₀ to the place it has K₁ is

W = ∫ F · dx = K₁ − K₀.  {#eq:work-energy}

Nothing in the derivation used a straight path, a constant force or a particular direction. A force perpendicular to the velocity at every instant, as the pull of a string on a whirled stone, does no work and changes the speed not at all.

The theorem can be watched in the engine, and so can the error of the method that steps it. In [Work on a pushed block](preset:BLOCK_WORK) a push of 5 N acts on a block of 1 kg for 2 s from rest, on a frictionless floor. The block reaches 10 m/s, and its kinetic energy is 50 J with a range of 5 × 10⁻¹² J, since Euler's method gives the velocity under a constant force exactly. The work the engine reads from the block's recorded displacement is 49.975 ± 0.025 J. The displacement is short of the exact 10 m by Euler's lag, ½ a t dt = ½ × 5 × 2 × 0.001 = 0.005 m, the truncation it declares; the force times that lag is 0.025 J, exactly the range. The engine's work and its kinetic energy agree, as A3.10 requires, within their ranges.

Two further presets separate the parts of {{ref:eq:work}}. In [Work done by a sideways push](preset:SIDEWAYS_WORK) a probe glides at 10 m/s, and a push of 2 N across its path acts for 5 s. The probe travels 55.9 m while the push acts, but moves only 25 m along the push, and the push does 2 N × 25 m = 50 J: the engine reads 49.99 ± 0.01 J against a gain of 50 J in kinetic energy. In [Braking: work taken away](preset:BRAKING_WORK) brakes of 5000 N stop a car of 1000 kg from 20 m/s in 40 m: the work is −200 kJ, the whole of the car's kinetic energy.

The rate at which a force does work is its {{define:power}},

P = dW/dt = F · v,  {#eq:power}

from {{ref:eq:work-step}} divided by dt; its unit is the watt, 1 W = 1 J/s. A constant force on a body that speeds up does work ever faster. In [A car's power](preset:CAR_POWER) a drive of 2000 N on a car of 1000 kg delivers 40 kW at 20 m/s and has done 200 kJ of work in 10 s.

## Potential energy {#sec:potential}

The work done by a body's weight has a property that the work of a push lacks: it depends only on where the body starts and ends. In a uniform field g the weight m g is the same vector everywhere, so along any path from x_a to x_b

W = ∫ m g · dx = m g · (x_b − x_a),  {#eq:weight-work}

because a constant vector can be taken out of the integral, and the integral of dx along any path is the displacement. If g points down with magnitude g and the body descends a height h, the work is m g h, whether it falls straight, slides down a curve or is thrown level and lands. [The weight's work, by two paths](preset:WORK_BY_WEIGHT) drops one 2 kg ball and throws another level at 10 m/s, both from 20 m; the weight does 392 J on each, m g h with g = 9.8 m/s².

A force whose work depends only on the ends of the path is called {{define:conservative force|conservative}}, and for such a force a function of place can be defined, the {{define:potential energy}} U, whose loss is the work: W = U(x_a) − U(x_b). For the uniform field

U(x) = −m g · x + constant,  {#eq:potential}

which for g pointing down is m g h, h the height above whatever level the constant makes zero. Only differences of U appear in any prediction, and the zero is a choice; in [Where potential energy is zero](preset:ZERO_OF_POTENTIAL) two balls falling 20 m above and below the origin have potential energies 392 J apart all the way down and each loses the same 392 J. Equivalently, a force is conservative when its work around every closed path is zero, and then it is minus the gradient of its potential, F = −∇U, an equivalence {{ref:ch:9}} proves.

Wherever the weight alone does work, the work–energy theorem and {{ref:eq:weight-work}} combine into a conservation law. The work equals both the gain in K and the loss in U, so the sum

E = K + U  {#eq:mechanical}

is the same at the start and the end of every stretch: the {{define:mechanical energy}} is kept. In [Energy of a ball thrown up](preset:THROWN_UP_ENERGY) a 1 kg ball leaves the ground at 14.7 m/s with 108.045 J of kinetic energy, all of it potential energy 11.025 m up at 1.5 s, and all kinetic again at 3 s.

The uniform field is a limit, and so is its potential. The Earth's pull on a body of mass m at distance r from its centre has the potential energy U(r) = −G M m/r, as the chapter on universal gravitation derives. Raising the body from the surface, r = R, to a height h changes it by

U(R + h) − U(R) = G M m h/(R(R + h)) = m g₀ h · R/(R + h),  {#eq:potential-limit}

with g₀ = G M/R². The uniform field's m g₀ h exceeds the exact change by the factor (R + h)/R = 1 + h/R, so its relative error is h/R: 3.1 × 10⁻⁶ for a fall of 20 m, and 7.7 × 10⁻⁵ for the 490 m drop of {{ref:sec:drift}}. Within those bounds the energies of this chapter are those of the Earth's real pull.

## Energy is kept because the laws do not change {#sec:time}

The conservation of mechanical energy holds for any conservative force, and the reason can be stated in one line. Let a body move under a force F = −∇U(x), where the potential depends on the place alone. Differentiating E = ½ m v · v + U(x) along the motion,

dE/dt = m v · dv/dt + ∇U · dx/dt = v · (m a + ∇U) = v · (F − F) = 0.  {#eq:energy-kept}

Suppose instead that the potential depends on time as well, U(x, t), because the law of force itself changes as the run goes on. The same differentiation picks up the potential's change at a fixed place:

dE/dt = ∂U/∂t.  {#eq:energy-not-kept}

Energy is kept when the laws of force are the same at every moment, and changes at the rate the laws change when they do not. Emmy Noether{{index:Noether, Emmy}} proved in 1918 that this connection is general: each continuous symmetry of the laws carries a conserved quantity, and the symmetry under a shift of time carries the energy.[^noether] {{ref:ch:16}} states her theorem whole; here the converse is enough, and the engine can show it.

[^noether]: Noether's{{index:Noether, Emmy}} first theorem says that if the integral of the action is invariant under a continuous group of ϱ parameters, ϱ independent combinations of the Lagrange expressions become divergences, and for one independent variable these are first integrals [@noether1918, 238–39]. She writes that with the remarks that follow it "enthält Satz I alle in Mechanik u. s. w. bekannten Sätze über erste Integrale" [@noether1918, 240], and names the divergence relations of the translation group, under which the independent variables do not appear in the integrand, "Energierelationen", their conservation laws corresponding to the "Energiesätze" [@noether1918, 255].

A uniform field can be switched off and on during a run (A5.15), which makes the law of force depend on time. A ball of 1 kg is thrown straight up at 9.8 m/s in a field of 9.8 m/s². At 0.5 s it is 3.675 m up and rising at 4.9 m/s, with 12.005 J of kinetic energy and 36.04 J of potential energy: 48.02 J in all, what it started with. The field is now switched off. With no force on it the ball climbs at a steady 4.9 m/s, by 2.45 m in the half second until the field is switched on again at 1 s. It then rises another 1.225 m to its top at 7.35 m, and falls. At every moment after 1 s its energy is 72.05 J, more than its start by m g × 2.45 m = 24.01 J: the height it climbed while nothing pulled it back, priced at the field's rate once the field returned ({{ref:fig:switched}}). The rate of change {{ref:eq:energy-not-kept}} accounts for it: while the field was off the potential was zero, at the switching it changed at a fixed place, and the two switchings, at two different heights, did not cancel.

::: figure switched
{{svg:ch05.switched_field}}
A 1 kg ball thrown up at 9.8 m/s in a field of 9.8 m/s², the field switched off from 0.5 s to 1 s (shaded) and on again, stepped every millisecond. Pink is the kinetic energy, green the potential energy m g y at the field's strength, blue their sum with its range. Before the switching the sum holds the 48.02 J the ball started with; in the shaded stretch the kinetic energy stays at 12.005 J while the ball climbs 2.45 m unopposed; afterwards the sum holds 72.05 J, 24.01 J more. Its range grows from Euler's declared error on the height, to ± 0.096 J at 2.5 s.
:::

In our universe a field does not switch off by itself. A field that changes in time changes because its source moves or changes, and the energy the ball gains is paid by whatever moved the source; with the source counted in the system, the laws of the whole are again the same at every moment, and the whole system's energy is kept. The scene above has no source to pay, which makes it a universe with a law that changes in time; the engine runs it as readily as any other, and reads the energy from the run after the steps, as it reads every energy (A3.9). [The field turned off mid-flight](preset:FIELD_TURNED_OFF) runs the first half of the experiment: the field switched off at 0.5 s and left off, after which the ball goes straight on, and every law is kept again.

## Euler's energy drift {#sec:drift}

The engine keeps the laws unchanged through a run, and its forward Euler method still does not keep the energy. The cause is the method's truncation, and the amount can be derived exactly. A ball of mass m is dropped from rest at height h in a uniform field g and stepped by Euler's method, which advances the position by the velocity at the start of each step and then the velocity by the acceleration. After n steps of length dt, at t = n dt, its velocity is −g t exactly, and its height is the sum of n steps each taken at the step's opening velocity:

y_n = h − Σ_{k=0}^{n−1} g k dt² = h − ½ g t (t − dt).  {#eq:euler-height}

The exact height is h − ½ g t², so Euler's ball is higher by ½ g t dt. Its mechanical energy is therefore

E_n = ½ m g² t² + m g (h − ½ g t² + ½ g t dt) = m g h + ½ m g² t dt.  {#eq:drift}

The energy climbs in proportion to the time and to the step, and it only climbs. For a 1 kg ball dropped from 490 m and stepped for 10 s, the gain is 48.02 J at dt = 0.1 s, 24.01 J at 0.05 s, 12.005 J at 0.025 s and 0.4802 J at 1 ms, against a start of 4802 J ({{ref:fig:drift}}). The engine does not hide it. The position's declared range is ½ g t dt, the whole of the lag, so the potential energy's range is m g × ½ g t dt = ½ m g² t dt: the range of the energy is exactly as wide as the drift, and always holds the 4802 J the ball started with. The engine claims no more than it knows.

::: figure drift
{{svg:ch05.drift}}
The mechanical energy gained by a 1 kg ball dropped from 490 m and stepped by forward Euler, at three step sizes, read from runs of [Euler's energy drift](preset:EULER_ENERGY_DRIFT): +48.02 J at dt = 0.1 s, +24.01 J at 0.05 s and +12.005 J at 0.025 s after 10 s, each ½ m g² t dt. Each band is the energy's declared range, which grows with the drift and always holds the starting energy, drawn as the dashed zero.
:::

::: figure drift-applet
{{applet:ch05.drift}}
The same fall, stepped in the page by the port of the engine's Tier 0 particle. Choose the step and the length of the run, and compare the energy gained with ½ m g² t dt; the last line checks that the energy's range still holds the m g h the ball began with.
:::

A drift of this kind is harmless over ten seconds at a millisecond step, and fatal to an orbit followed for a thousand turns. An integrator that keeps the energy to rounding for a fall in a uniform field exists, and [Verlet keeps the ball's energy](preset:VERLET_ENERGY_KEPT) runs it on the same ball; the chapter on the long run derives it and explains why it keeps energy where Euler cannot.

## Where mechanical energy goes {#sec:joule}

Real motions lose mechanical energy. A sliding block stops, a pendulum dies down, two lumps of clay meet and stick. The mechanical energy is not kept in these cases, and the question is whether it is destroyed or turned into something else. James Prescott Joule{{index:Joule, James Prescott}} answered it with a series of experiments in the 1840s, of which the paper he sent to the Royal Society in 1849 gives the most careful{{experiment:joule1849-paddle}}{{chronology:joule1849-equivalent}}.

Joule's{{index:Joule, James Prescott}} apparatus turned a falling weight into the stirring of water. Two leaden weights, of about 29 pounds or about 10 pounds each, hung from strings wound on wooden rollers, and as they descended, slowly, at 2.42 inches per second, they turned a brass paddle-wheel with eight sets of arms revolving between fixed vanes in a copper vessel of water. The weights fell about 63 inches to the floor, were wound up again, and fell again, twenty times in each experiment.[@joule1850, 64–66] The vanes kept the water from turning with the paddles, so the work done by the falling weights went into churning the water, and the water warmed. Joule measured the fall, subtracted the energy the weights still had on reaching the floor and the work lost to the friction of the pulleys, and measured the rise in temperature, which in the experiments on water averaged 0.563 °F for 6067 foot-pounds of work; a trial of the same length with the weights at rest gave the heat the vessel exchanged with the room, which he corrected for.[@joule1850, 69–70] He repeated the experiment with mercury in place of water, and with two cast-iron rings rubbed against each other under mercury. His Table IX gives five values, each reduced to what it would have been in a vacuum, of the work in foot-pounds that raises the temperature of a pound of water by one degree Fahrenheit ({{ref:fig:joule}}).[@joule1850, 82]

He chose the value from water, 772.692, "the most correct, both on account of the number of experiments tried, and the great capacity of the apparatus for heat", and concluded:

> 1st. That the quantity of heat produced by the friction of bodies, whether solid or liquid, is always proportional to the quantity of force expended. And, 2nd. That the quantity of heat capable of increasing the temperature of a pound of water (weighed in vacuo, and taken at between 55° and 60°) by 1° Fahr., requires for its evolution the expenditure of a mechanical force represented by the fall of 772 lbs. through the space of one foot.[@joule1850, 82]

Joule's{{index:Joule, James Prescott}} "force" is the work of {{ref:sec:work-energy}}. His result, in the language of this chapter, is that mechanical energy lost to friction reappears as heat in a fixed ratio, the {{define:mechanical equivalent of heat}}.

::: figure joule
{{svg:ch05.joule}}
Joule's five series of 1849, from Table IX of his paper: the work in foot-pounds that warms a pound of water by 1 °F, reduced to a vacuum (filled dots) and as measured in air (open dots). The pink line is the modern figure for water at 59 °F, the British thermal unit at that temperature divided by the foot pound-force, both from NIST's tables: 777.98 ft lb; the band reaches the 777.89 of 60 °F. Joule's preferred value, from water, lies 5.3 ft lb, 0.68 %, below it.
:::

The modern figure follows from two of the conversion factors NIST tabulates. The British thermal unit at 59 °F, the heat that warms a pound of water by one degree Fahrenheit at that temperature, is 1054.80 J, and the foot pound-force is 1.355 818 J; their ratio is 777.98 ft lb, and at 60 °F it is 777.89.[@nist2008sp811, 45, 49] Joule's{{index:Joule, James Prescott}} 772.692 is low by 5.3 ft lb, or 0.68 %. He printed no uncertainty. The scatter of his five series about their mean, 774.17, has a standard deviation of 1.50 ft lb with four degrees of freedom, a σ estimated from scatter in the sense of `docs/guides/data.md`; by it, his water value lies 3.5σ below the modern figure, and the verdict, statistical, is that they are in tension. The scatter of different materials measures the reproducibility of his method and misses whatever error all five series shared, most likely in the calibration of temperature, so the tension says that Joule's systematic error was larger than his scatter; the equivalence itself stands, and later measurements found it at the modern figure. The figure he set beside his own is the more telling: from Count Rumford's report of the heat made by boring a cannon with a horse-driven drill, Joule worked out an equivalent of 1034 foot-pounds, and attributed the excess to heat that Rumford, by his own account, left out of his estimate: "no estimate was made of the heat accumulated in the wooden box, nor of that dispersed during the experiment".[@joule1850, 63]

The unit of energy carries Joule's{{index:Joule, James Prescott}} name, and the equivalence his experiments established is what lets one unit measure the energy of a motion and the heat of a body. Mechanical energy is the share of the energy that motion and position carry; when friction or a collision takes it away, the total, heat included, is kept. The engine has no heat. It keeps an account of mechanical energy alone, and where that account loses energy, in the sticking collisions of {{ref:ch:6}}, the loss is the heat Joule measured.

## What work and energy establish {#sec:conclusion}

The work a force does along a path is the change in the kinetic energy of the body it acts on, a consequence of the second law that holds for any path and any force. Where the work depends only on the ends of the path, a potential energy can be defined, and kinetic plus potential energy is kept; it is kept because the law of force is the same at every moment, and a law switched off and on in the middle of a run breaks it by exactly the amount the derivation predicts. Leibniz's{{index:Leibniz, Gottfried Wilhelm}} vis viva and Descartes's{{index:Descartes, René}} quantity of motion are two different integrals of one force, over distance and over time. The engine's forward Euler method gains energy at the rate ½ m g² dt per second of a fall and declares every joule of the gain in its ranges. And the mechanical energy that friction takes away reappears as heat, at the rate Joule{{index:Joule, James Prescott}} measured to within 0.7 % of the modern value.

The integral of force over time, the quantity of motion, remains. {{ref:ch:6}} shows that it is kept in every interaction between bodies whatever the forces are, because space is the same everywhere, and uses the two conservation laws together to predict what happens when two bodies collide.

## Problems

::: problem across conceptual
A stone on a string is whirled in a horizontal circle at a steady speed. How much work does the string do on it in one turn, and why? What changes if the speed is increasing?
::: shows
None at steady speed, since the string's pull is perpendicular to the velocity at every instant and F · v = 0; with the speed increasing, the pull has a component along the velocity, positive work is done, and the kinetic energy grows by exactly that work.
:::

::: problem two-measures conceptual
A force of 10 N acts for 2 s on a body of 1 kg and on a body of 4 kg, both from rest. Which quantity do the two bodies end with equally, and which unequally? Then let the force act over 2 m instead and answer again.
::: shows
Over a time, equal changes of quantity of motion, 20 kg m/s each, and kinetic energies of 200 J and 50 J; over a distance, equal kinetic energies of 20 J each, and quantities of motion of 6.3 and 12.6 kg m/s; Leibniz and the Cartesians each measured one of the two integrals of the force.
:::

::: problem varying-force derivation
A force F(x) = −k x acts along a line on a body of mass m. Using {{ref:eq:work-energy}}, show that ½ m v² + ½ k x² is constant, and identify the potential energy.
::: shows
The work from x₀ to x₁ is −½ k (x₁² − x₀²), which equals the change in ½ m v², so ½ m v² + ½ k x² is the same at both ends; U = ½ k x², the spring's potential energy of {{ref:ch:13}}.
:::

::: problem euler-drift derivation
Derive {{ref:eq:drift}} from {{ref:eq:euler-height}}, and show that symplectic Euler, which updates the velocity first and moves the body at the new velocity, gives E_n = m g h − ½ m g² t dt.
::: shows
The sum Σk from 0 to n − 1 is n(n − 1)/2; the energy m g h + ½ m g² t dt; with the velocity updated first the sum runs from 1 to n, the height is h − ½ g t (t + dt), and the energy falls short by the same amount.
:::

::: problem potential-bound derivation
Derive {{ref:eq:potential-limit}} and bound the relative error of m g₀ h for a climb of h. At what height does the uniform field's potential overstate the change by 1 %?
::: shows
The exact change G M m h/(R(R + h)); the uniform field's m g₀ h larger by the factor 1 + h/R, so the relative error is h/R; 1 % at h = R/100, about 64 km.
:::

::: problem joule-fall estimate
In Joule's experiments on water the work done in one experiment of twenty descents averaged 6067 foot-pounds, and the water, with the vessel and paddles counted as their equivalent in water, amounted to 97 470 grains, 13.92 lb. Convert the work to joules and the water to kilograms, and find the rise in temperature the modern equivalent predicts. Compare it with the 0.563 °F Joule measured.
::: shows
6067 ft lb = 8226 J; 13.92 lb = 6.316 kg; with the British thermal unit's 1054.80 J per pound per degree Fahrenheit, a rise of 0.311 K = 0.560 °F, against Joule's 0.563 °F: the measured rise 0.5 % larger, the same shortfall in Joule's equivalent seen from the other side.
:::

::: problem joule-verdict estimate
From Joule's five values in vacuo, compute their mean and standard deviation, and compare his preferred value and his mean with the modern 777.98 ft lb in standard uncertainties, stating which σ each comparison uses and what it can and cannot detect.
::: shows
Mean 774.17, s = 1.50 with four degrees of freedom; the water value 3.5 s below; the mean 5.7 standard errors below; the scatter of different series measures reproducibility, and an error common to all five, such as a thermometer's scale, passes through it unseen.
:::

::: problem switched-field computational
Build the scene of {{ref:sec:time}} with the Scene's public calls: a 1 kg ball thrown up at 9.8 m/s in a field of 9.8 m/s², the field switched off at 0.5 s and on at 1 s. Read the energy before and after, and then move the switching-off to 1 s and the switching-on to 1.5 s. Predict each gain from {{ref:eq:energy-not-kept}} before running.
::: shows
A gain of 24.01 J in the first case; in the second the ball is at its top at 1 s, at rest, climbs nothing while the field is off, and gains nothing; the gain is m g times the height climbed while the field was off.
:::

::: problem drift-range computational
Run [Euler's energy drift](preset:EULER_ENERGY_DRIFT) at dt = 0.1 s and read the ball's mechanical energy and its range at 10 s. Then run [Verlet keeps the ball's energy](preset:VERLET_ENERGY_KEPT) and compare. Explain why both ranges hold 4802 J and why one is far narrower.
::: shows
4850.02 ± 48.02 J under Euler, its range the declared truncation ½ m g² t dt; Verlet's energy at 4802 J to rounding, its range set by its own error bound; both hold the start because both declare their errors.
:::

## Further reading

- Gottfried Wilhelm Leibniz, *Discourse on Metaphysics* (1686), translated by George R. Montgomery (1908), §§17–18: the argument against the Cartesian measure of force.
- Christiaan Huygens, "A Summary Account of the Laws of Motion", *Philosophical Transactions* 4 (1669): the rules of collision, the fifth and sixth among them.
- James Prescott Joule, "On the Mechanical Equivalent of Heat", *Philosophical Transactions* 140 (1850): the apparatus, the corrections and Table IX.
- MIT 8.01, *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lecture 11: work, kinetic and potential energy, conservative forces.
- MIT 18.03, *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2: Euler's method and its first-order error, which the energy drift measures.
- The engine's account of this chapter's laws: Tier 3's notes, `docs/notes/tier_notes/tier3.md`, and the guide's energy account, `docs/lab/guide/tier3_energy_account.html`.
