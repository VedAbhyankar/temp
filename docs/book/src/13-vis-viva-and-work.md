# Vis viva and work

In 1722, Willem Jacob 's Gravesande{{index:'s Gravesande, Willem}} (1688–1742), professor of mathematics and astronomy at Leiden, dropped brass spheres into level trays of soft potter's clay and measured the mouths of the cavities they carved.[@gravesande1747elements, §§833–835]{{chronology:gravesande1722-clay}} His drop frame stood a little over three feet high, with cross-rulers holding the lowest point of a ball at 9, 18, 27, or 36 inches above the scraped surface. Three spheres of identical diameter—one inch and a half—carried weights in the exact proportion 1 : 2 : 3, the two lighter ones being hollow hemispheres screwed tight so that air resistance and contact geometry remained identical across all trials.

The lightest ball dropped from 18 inches carved the same cavity as the ball of double weight dropped from 9 inches; dropped from 27 inches, it matched the solid ball of triple weight dropped from 9 inches. By Galileo's law of free fall ({{ref:ch:5}}), impact speed scales as the square root of release height, so the lightest sphere reached the clay √2 times faster in the first pair and √3 times faster in the second. The product of mass and speed stood as 1 × √2 ≈ 1.414 against 2 in the first pair, and 1.732 against 3 in the second—unequal despite identical cavities. Only the product of mass and squared speed matched: 1 × 2 = 2 × 1 and 1 × 3 = 3 × 1.

With those clay trays 's Gravesande publicly retracted his own paper of the preceding year defending René Descartes's measure of motion, mass times speed.[@jenkins2013, sec. III; see @gravesande1722] The rival measure, mass times squared speed, had been advanced by Gottfried Wilhelm Leibniz in 1686 under the name *vis viva*, living force, igniting a half-century European dispute over what quantity mechanics truly conserves. Jean le Rond d'Alembert{{index:Alembert, Jean le Rond d'}} dissolved the verbal quarrel in 1743 by recognizing two distinct integrals of the same equation of motion—one over time, yielding impulse and momentum, and one over displacement, yielding work and kinetic energy. Carried from one-dimensional drops to curves in an arbitrary configuration space, the displacement integral turns into the pairing of a force field as a differential 1-form with tangent vectors along a path. Asking when that integral vanishes around every closed loop leads directly to exactness, the Poincaré lemma, topological obstructions on non-simply-connected domains, Lagrange's potential function, Clausius's virial theorem, and the Lyapunov stability of mechanical equilibria.

::: figure clay
{{svg:ch13.clay_drop}}
's Gravesande's apparatus to scale (left): rulers *e*, *f*, *g*, and *h* at 9, 18, 27, and 36 inches above the clay, with spheres of diameter 1.5 inches and relative masses 1 (blue), 2 (pink), and 3 (green). Right, enlarged: the spherical-cap hollows formed in constant-yield-pressure clay under equation {{num:eq:clay-push}}, showing mouth diameter and cap volume; the dashed circle marks the resting sphere. Weight 1 from 18 inches matches weight 2 from 9 inches, and weight 1 from 27 inches matches weight 3 from 9 inches.
:::

## The vis viva dispute {#sec:vis-viva}

Descartes had proposed in the *Principia philosophiae* (1644) that the total quantity of motion in the universe—counted as the sum of size times speed—is conserved by divine constancy.[@descartes1644, II.36] Two decades later, Christiaan Huygens derived the laws of elastic impact ({{ref:ch:7}}) and noted without deeper comment that hard colliding bodies preserve not only directional momentum but also the sum of each mass times the square of its speed.[@huygens1669, rule 6]

Leibniz{{index:Leibniz, Gottfried Wilhelm}} converted Huygens's observation into an attack on Cartesian mechanics in a three-page paper in the *Acta Eruditorum* of March 1686, titled a brief demonstration of a memorable error of Descartes and others.{{chronology:leibniz1686-force}} Rather than disputing Cartesian axioms, he deduced a contradiction directly from two premises both sides accepted.

::: forms Brevis demonstratio, Acta Eruditorum, March 1686, pages 161–162
Leibniz posits that a body falling from a given height acquires precisely the force needed to ascend again to that height, and that "tanta vi opus esse ad elevandum corpus A unius librae usque ad altitudinem CD quatuor ulnarum, quanta opus est ad elevandum corpus B quatuor librarum, usque ad altitudinem EF unius ulnae." Since "demonstratum est a Galilaeo, celeritatem acquisitam lapsu CD, esse duplum celeritatis acquisitae lapsu EF," multiplying mass by speed gives 1 × 2 for A against 4 × 1 for B: "Ergo quantitas motus quae est corporis (A) existentis in D, est dimidia quantitatis motus quae est corporis (B) existentis in F, & tamen paulo ante vires utrobique inventae sunt aequales. Itaque magnum est discrimen inter vim motricem & quantitatem motus." Motive force must therefore be estimated "a quantitate effectus"—by the elevation it can achieve—"non vero a celeritate."[@leibniz1686a, 161–162]
::: modern
1. A body falling freely from height h acquires the dynamical capacity to return to height h.
2. Raising mass m_A = 1 lb through h_A = 4 ells requires the same motive effort as raising m_B = 4 lb through h_B = 1 ell, since m_A g h_A = m_B g h_B = 4 units.
3. By Galileo's quadratic fall law v = √(2 g h), the impact speeds satisfy v_A : v_B = √4 : √1 = 2 : 1.
4. At the bottom, the Cartesian momenta stand in ratio m_A v_A : m_B v_B = 2 : 4 = 1 : 2, whereas the products m v² stand as 1 × 4 : 4 × 1 = 1 : 1.
5. Equal motive capacities correspond to equal m v², never to equal m v.

Leibniz used the ell (*ulna*) in the *Acta* and feet in §17 of the *Discourse on Metaphysics* written the same year.[@leibniz1686, §17] Because the proof is homogeneous in mass, length, and g, every unit system yields the same proportion.
:::

The identity behind Leibniz's proportion is elementary yet decisive. For any mass m descending height h under uniform gravity g, integrating v dv = g dy from rest gives

m v² = 2 m g h.

Thus the ratio of Cartesian momenta for two bodies carrying equal lifting capacity m₁ h₁ = m₂ h₂ is

m₁ v₁ : m₂ v₂ = √(m₁/m₂) : 1,

while their living forces m₁ v₁² and m₂ v₂² are identically equal.

::: figure leibniz
{{svg:ch13.leibniz_bodies}}
Leibniz's two bodies released from 4 ft (1 lb, blue) and 1 ft (4 lb, pink) onto a lossless elastic floor. Left: elevation versus time, showing complete recovery of initial height. Right: at impact, the linear momenta m v stand as 1 : 2 while the vis viva products m v² stand as 1 : 1.
:::

::: sim
`worlds/book/LEIBNIZ_POUND_AND_FOOT.scene` models the 1 lb and 4 lb bodies in the radial gravitational potential −G M m/r above a conservative floor potential ½ k (larger(0, −y))² with k = 10⁵ N/m under the 1 lb mass and 4 × 10⁵ N/m under the 4 lb mass (compressing ~3.3 cm). Integrated symplectically (A10.9) at Δt = 5 × 10⁻⁵ s and reduced by `tools/book_figures/part2_energy_runs.py`, the impact speeds are 4.8934 m/s and 2.4467 m/s (ratio 1.99999 : 1), matching √(2 G M (1/R − 1/(R + h))). Momenta are 2.2196 and 4.4392 kg m/s, vis viva values are 10.861 and 10.861 kg m²/s², and rebound apexes recover 1.2192 m and 0.3048 m within 0.09 mm and 0.04 mm (the finite-step symplectic oscillation across the stiff floor).
:::

The Cartesians countered with a subtle objection grounded in time. Because free-fall time scales as √h, the 1 lb body requires twice as long to climb 4 ells as the 4 lb body requires to climb 1 ell. A force acting against gravity over twice the interval naturally traverses a greater distance, they argued, so equal final elevations do not prove equal initial forces. Half a century later, Émilie du Châtelet still noted that "the difficulty with time (if it is one) always remains" in vertical-ascent thought experiments.[@chatelet2009, §579]

### Clay cavities, spherical-cap geometry, and yield mechanics

's Gravesande's clay drop—alongside parallel trials conducted independently by Giovanni Poleni at Padua[@jenkins2013, sec. III and n. 21]—was engineered to eliminate the time objection by replacing gravitational ascent with plastic indentation. Once the brass sphere comes to rest, the permanent depression records the total plastic work done regardless of how many milliseconds the deceleration took.[@gravesande1747elements, §836]

::: forms Mathematical Elements of Natural Philosophy, Book II, chapter 3, sections 835 and 855 (Desaguliers's translation, 1747)
"We call the lightest Ball the first; we call that the second, whose Weight is double; lastly, we call'd the solid Ball the third." Released from 9 inches, the heavier spheres sink proportionally deeper; the first ball from 18 inches duplicates the cavity of the second from 9 inches, and from 27 inches duplicates the third from 9 inches: "in general the Cavities don't differ when the Heights are inversely as the Masses, in which Case the Forces are equal."[@gravesande1747elements, §835]

In §855, releasing the three balls from 9 inches produces cavities A, B, C (forces 1, 2, 3), and releasing balls 2 and 3 from 18 inches produces cavities D and E (forces 4 and 6). Dividing the 1.5-inch diameter into 100 parts, 's Gravesande reports mouth diameters A = 65, B = 76, D = 87, and E = 93 plus a fraction, and reduces them to spherical-cap volumes (in thousandths of the sphere's hemisphere) of 80, 162, 243, 320, and 489—standing "nearly as 1. 2. 3. 4. 6."[@gravesande1747elements, §855]
::: modern
Measuring the mouth radius a of a spherical indentation of ball radius R determines its depth z and cap volume V uniquely. From the right triangle formed by ball centre, mouth centre, and rim,

z = R − √(R² − a²).

Integrating horizontal circular discs of area π(R² − y²) from y = R − z to y = R yields the exact spherical-cap volume

V(z) = ∫_{R−z}^{R} π (R² − y²) dy = π z² (R − z/3).  {#eq:cap}

In 's Gravesande's hundredths of the diameter (R = 50), a = 32.5 for cavity A gives z = 12.003 parts and V = 20 820 cubic parts, which is 79.5 thousandths of the hemisphere volume (2/3)π × 50³ = 261 799 (recorded as 80). Repeating the reduction for B (2a = 76) and D (2a = 87) yields 162.4 and 320.4 against the printed 162 and 320; the printed volumes 243 and 489 correspond to mouth diameters 82.5 and 93.5 parts.
:::

A rigorous uncertainty propagation reveals why 's Gravesande's measurement was demanding yet decisive. In the shallow-cap regime a ≪ R, expanding z = R(1 − √(1 − a²/R²)) = a²/(2R) + O(a⁴/R³) gives V ≈ π a⁴/(4R), so the logarithmic sensitivity is

δV/V ≈ 4 δa/a.

One part in 100 of a 1.5-inch sphere equals 0.38 mm; a ±1 part reading uncertainty at 2a = 65 parts propagates to a ±6.2 per cent uncertainty in cavity volume. Against cavity A = 80, the vis viva ratios 1 : 2 : 3 : 4 : 6 predict 80, 160, 240, 320, and 480; 's Gravesande's measured values deviate by less than one third of a part in diameter, whereas the Cartesian momentum ratios 1 : 2 : 3 : 2√2 : 3√2 predict 80, 160, 240, 226, and 339—excluded by more than twenty times the reading resolution.

Why does cavity volume scale linearly with impact energy? Model the potter's clay as an ideal rigid-plastic medium opposing downward indentation with a constant normal yield pressure p across the instantaneous horizontal projection of the wetted spherical cap. At penetration depth z, that cross-section is a disc of radius √(2 R z − z²), producing the resistive force

F(z) = p π (2 R z − z²).  {#eq:clay-push}

Integrating F(z) from entry to arrest depth z yields the exact plastic work dissipated in the clay:

W_{clay} = ∫_0^{z} p π (2 R ζ − ζ²) dζ = p π z² (R − z/3) = p V(z).

The plastic work is literally the constant yield pressure times the displaced volume of equation {{num:eq:cap}}, independent of sphere radius. Accounting for the additional gravitational work done as the sphere sinks through distance z inside the tray gives the exact energy balance

m g (h + z) = p π z² (R − z/3).  {#eq:clay-balance}

Notice two physical consequences of equation {{num:eq:clay-balance}}. First, the extra sinkage term m g z introduces a small systematic excess above strict m h proportionality, which 's Gravesande eliminated experimentally with a micrometer screw that lowered the release height by the measured depth z on a repeat drop so that arrest occurred at a fixed net fall. Second, in the shallow-cavity limit z ≪ R, equation {{num:eq:clay-push}} linearizes to F(z) ≈ (2π p R) z—a harmonic spring of effective stiffness k_eff = 2π p R. A ball of mass m striking such a restoring resistance stops in one quarter-period

t_{stop} ≈ (π/2) √(m / (2π p R)),

independent of impact speed and proportional solely to √m. Consequently, two spheres carving identical cavities—weight 1 from 18 inches and weight 2 from 9 inches—do so in different stopping times in ratio 1 : √2, vindicating 's Gravesande's contention that cavity volume isolates the spatial integral from the duration of contact.

::: figure clay-dents
{{svg:ch13.clay_dents}}
Indentation dynamics for the eight drops of 's Gravesande's §§835 and 855 in ideal constant-yield clay. Left: penetration depth versus time from entry, showing that stopping duration depends on mass (solid: weight 1; dashed: weights 2 and 3) rather than drop height. Right: displaced cavity volume versus impact kinetic energy ½ m v²; the reference line p V = ½ m v² omits the small additional gravitational work m g z inside the clay.
:::

::: sim
`worlds/book/GRAVESANDE_CLAY.scene` simulates all eight drops of 1.5-inch brass spheres (R = 0.019 05 m; masses m = 0.082 05, 0.164 10, 0.246 15 kg for brass density 8500 kg/m³) into rigid-plastic clay of yield pressure p = 1 MPa. The clay enters as a smooth Rayleigh dissipation potential R = p π larger(0, z)(2R − z) √(𝐯·𝐯 + ε²) with smoothing scale ε = 0.02 m/s (A10.1), stepped by RK4 at Δt = 10⁻⁵ s for 0.45 s. Readings at v < 2 mm/s agree with equation {{num:eq:clay-balance}} to 0.9 μm:

| cavity | rel. mass | height | v_impact | ½ m v² | depth z | mouth (parts) | V (‰ hemi.) | V/V_A (run) | 's Gravesande |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 9 in | 2.1189 m/s | 184.20 mJ | 1.790 mm | 42.3 | 12.8 | 1.000 | 1.00 |
| B | 2 | 9 in | 2.1189 m/s | 368.39 mJ | 2.553 mm | 50.0 | 25.7 | 2.007 | 2.03 |
| C | 3 | 9 in | 2.1189 m/s | 552.59 mJ | 3.148 mm | 55.1 | 38.7 | 3.018 | 3.04 |
| D | 2 | 18 in | 2.9966 m/s | 736.79 mJ | 3.641 mm | 58.8 | 51.3 | 4.000 | 4.00 |
| E | 3 | 18 in | 2.9966 m/s | 1105.18 mJ | 4.500 mm | 64.5 | 77.1 | 6.011 | 6.11 |
| — | 1 | 18 in | 2.9966 m/s | 368.39 mJ | 2.546 mm | 49.9 | 25.6 | 1.995 | — |
| — | 1 | 27 in | 3.6701 m/s | 552.59 mJ | 3.133 mm | 54.9 | 38.3 | 2.989 | — |
| — | 1 | 36 in | 4.2379 m/s | 736.78 mJ | 3.633 mm | 58.7 | 51.1 | 3.983 | — |

Stopping times are 1.35–1.39 ms (weight 1), 1.93 ms (weight 2), and 2.38–2.40 ms (weight 3), matching 1 : √2 : √3. 's Gravesande's softer potter's clay (V_A = 1.16 cm³ at 0.188 J) corresponds to p ≈ 0.16 MPa; since V = W/p, volume ratios are independent of p.
:::

Émilie du Châtelet{{index:Châtelet, Émilie du}} placed the clay experiments at the culmination of her *Institutions de physique* (1740), adding 's Gravesande's horizontal impact experiment in Mariotte's double-pendulum frame, where gravity performs no work during impact.[@detlefsen2022]{{chronology:chatelet1740-institutions}}

::: forms Institutions de physique (1740), chapter XXI, section 584
"M. de s'Gravesande a imaginé une expérience qui confirme merveilleusement cette théorie; il affermit dans la Machine de M. Mariotte une boule de terre glaise, & la fit choquer successivement par une boule de cuivre, dont la masse étoit trois & la vîtesse un, & par une autre boule de même métal dont la vîtesse étoit 3. & la masse un." Against a fixed clay target, the light fast sphere carved a far larger cavity. When both struck a freely suspended clay sphere simultaneously from opposite sides, "la boule de terre glaise n'étoit point ébranlée, les deux boules de cuivre restoient en repos & également enfoncées dans la terre glaise," because the light ball drove the clay sphere against the heavy ball, transferring work across it.[@chatelet1740institutions, §584, 441–442]
::: modern
Two copper spheres carrying equal and opposite momenta—(m₁ = 3, v₁ = 1) and (m₂ = 1, v₂ = 3)—carry unequal kinetic energies in the ratio 3 : 9 = 1 : 3. Against an immovable target, their cavities stand in the 1 : 3 ratio of their kinetic energies. When both strike a free clay sphere of mass M simultaneously from opposite directions, conservation of total linear momentum forces the composite system to end at rest (p_total = 0), so the sum of the two cavity works must equal the full initial kinetic energy ½ m₁ v₁² + ½ m₂ v₂².

Equality of the two final cavities is not guaranteed by momentum conservation alone; it requires a net transfer of energy across the suspended clay target during the finite indentation interval. Because the light fast sphere initially deepens its indentation faster, the instantaneous force on its side exceeds that on the slow sphere's side, accelerating the clay target transiently toward the heavy sphere and performing positive work on the heavy sphere's cavity. In an ideal constant-yield-pressure clay, that transient recoil shifts work from the fast side to the slow side—making the heavy ball's cavity larger and the light ball's smaller than in their isolated fixed-target impacts—though without reaching exact equality unless the target mass M is small enough for rapid load equalization.
:::

## D'Alembert's resolution and dissipation potentials {#sec:alembert}

Jean le Rond d'Alembert published his *Traité de dynamique* in 1743, opening its preface by dismissing the twenty-year vis viva controversy as a dispute over definitions rather than physical law.{{chronology:alembert1743-traite}}

::: forms Traité de dynamique (1743), preface, pages xvi–xxi
"Malgré les disputes que cette question a causées, l'inutilité parfaite dont elle est pour la Méchanique, m'a engagé à n'en faire aucune mention dans l'Ouvrage que je donne aujourd'hui." Measured by the sum of resistances over the successive instants of time, the stopping capacity of a moving body is proportional to m v; measured by the number of uniform spatial obstacles overcome, it is proportional to m v². Hence "toute la question ne peut plus consister, que dans une discussion Métaphysique très-futile, ou dans une dispute de mots plus indigne encore d'occuper des Philosophes."[@alembert1743, xvi–xxi]
::: modern
Both measures are exact first integrals of Euler's equation of motion m dv/dt = −F(t) along a line: integrating against dt produces impulse, while integrating against dx = v dt produces work. In the second edition (1758), d'Alembert added explicitly that stopping distance against a uniform resistance scales as v².[@alembert1758, xxii–xxiii]
:::

Integrating m dv = −F dt from initial speed v₀ to rest gives the {{define:impulse}}–momentum identity:

m v₀ = ∫ F dt.  {#eq:impulse-measure}

Multiplying instead by the integrating factor v = dx/dt yields m v dv = −F dx, whose integral from v₀ to rest is the work–vis viva identity:

½ m v₀² = ∫ F dx.  {#eq:work-measure}

The two integrals measure complementary projections of the same force history F(t). When two spheres carry equal momentum m₁ v₁ = m₂ v₂ into identical resistive media, the areas under their force–time curves F(t) are strictly identical, while the areas under their force–displacement curves F(z) stand in the exact ratio v₁ : v₂ = m₂ : m₁ ({{ref:fig:two-measures}}). The lighter, faster body penetrates deeper against a stiffer instantaneous resistance over a shorter stopping interval; multiplying a larger force by a shorter duration yields the same impulse while multiplying it by a greater distance yields a larger work.

::: figure two-measures
{{svg:ch13.two_measures}}
Resistive force history for two copper spheres of equal linear momentum—0.6 kg at 1 m/s (blue) and 0.2 kg at 3 m/s (pink)—entering identical clay targets. Left: force against elapsed time; both shaded impulse areas equal 0.60 N s. Right: force against penetration depth; the shaded work areas are 0.30 J and 0.90 J, matching ½ m v₀².
:::

::: sim
`worlds/book/EQUAL_MOMENTUM_CLAY.scene` runs both fixed-target and free-target (M = 0.94 kg) horizontal impacts of 0.6 kg (R = 0.0252 m, v = 1 m/s) and 0.2 kg (R = 0.0175 m, v = 3 m/s) copper spheres in p = 1 MPa Rayleigh clay (ε = 0.02 m/s, RK4, Δt = 10⁻⁵ s). Against fixed clay, the cavities are 0.3006 cm³ and 0.9002 cm³ (ratio 2.9949 against 3), impulse areas are 0.5988 and 0.5997 N s, work areas are 0.3000 and 0.9000 J, and stopping times are 3.19 ms and 2.26 ms. Against the free 0.94 kg clay sphere, all three bodies arrest to 10⁻¹⁵ m/s after a peak target recoil of 0.226 m/s (net shift 0.30 mm), yielding cavities of 0.376 cm³ (heavy) and 0.826 cm³ (light) whose sum 1.202 cm³ matches the full 1.200 J/p to 0.2%.
:::

## Work as a differential 1-form and the work–energy theorem {#sec:work}

Extending equation {{num:eq:work-measure}} from a straight line to an arbitrary smooth trajectory in ℝⁿ (or on a smooth configuration manifold M) elevates work from an elementary integral to a coordinate-independent pairing between covectors and tangent vectors.

Let a smooth force field 𝐅 : Ω → ℝⁿ act on an open domain Ω ⊂ ℝⁿ. At each point 𝐫 ∈ Ω, the force defines a linear functional on infinitesimal displacements d𝐫 ∈ T_𝐫 Ω—a *differential 1-form*

ω = 𝐅(𝐫) · d𝐫 = Σ_{i=1}^n F_i(𝐫) dx^i.

Along any piecewise C¹ oriented curve C ⊂ Ω joining 𝐫_A to 𝐫_B, the {{define:work}} of 𝐅 is the line integral of this 1-form:

W_{AB} = ∫_C 𝐅 · d𝐫.  {#eq:work}

Choosing any regular parametrization γ : [u_A, u_B] → Ω of C with γ(u_A) = 𝐫_A and γ(u_B) = 𝐫_B pulls ω back to an ordinary one-dimensional integral on [u_A, u_B]:

∫_C 𝐅 · d𝐫 = ∫_{u_A}^{u_B} 𝐅(𝐫(u)) · (d𝐫/du) du.  {#eq:line-integral}

{{index:line integral}}The integral is intrinsically geometric: if u = φ(s) is any orientation-preserving diffeomorphism mapping [s_A, s_B] onto [u_A, u_B] with φ′(s) > 0, the chain rule d𝐫/ds = (d𝐫/du) φ′(s) and change of variables give

∫_{s_A}^{s_B} 𝐅(𝐫(φ(s))) · (d𝐫/du) φ′(s) ds = ∫_{u_A}^{u_B} 𝐅(𝐫(u)) · (d𝐫/du) du.

Reversing orientation (φ′ < 0) reverses the sign of W_{AB}.

The SI unit of work is the *joule*{{index:joule}}, 1 J = 1 N m = 1 kg m²/s². Gaspard-Gustave Coriolis{{index:Coriolis, Gaspard-Gustave}} (1792–1843) established both the modern name *travail* (work) and the factor ½ in *force vive* in his treatise *Du calcul de l'effet des machines* (1829), removing the perpetual factor of 2 that had burdened eighteenth-century texts.[@costabel1971]{{chronology:coriolis1829-travail}}

::: forms Du calcul de l'effet des machines (1829), preface and articles 16–17
"Je désigne par le nom de travail la quantité qu'on appelle assez communément puissance mécanique, quantité d'action ou effet dynamique… Je me suis permis encore une légère innovation en appelant force vive le produit du poids par la hauteur due à la vitesse. Cette force vive n'est que la moitié du produit de ce qu'on a désigné jusqu'à présent par ce nom, c'est-à-dire de la masse par le carré de la vitesse. Il est très gênant d'avoir un nom pour le double d'une quantité qu'on retrouve à chaque instant." In article 16 he names ∫ P ds "travail dynamique, ou simplement travail."[@coriolis1829calcul, preface, arts. 16–17]
::: modern
Since the free-fall height due to speed v is h = v²/(2g), the product of weight m g and height h is m g (v²/(2g)) = ½ m v². Coriolis's normalization makes the increment of kinetic energy equal to the work done without an extraneous factor of 2.
:::

::: example quarter-circle Work of a uniform gravitational field along two curves
Compare the work done by uniform gravity 𝐅 = (0, −m g) on a bead of mass m moving from A = (0, 2 m) to B = (1 m, 1 m) along a quarter-circle arc of radius R = 1 m centred at (1 m, 2 m) versus the straight chord joining A to B.

Along the quarter-circle arc parametrized by angle θ ∈ [0, π/2],

𝐫(θ) = (R − R cos θ, 2 m − R sin θ),   d𝐫/dθ = (R sin θ, −R cos θ),

𝐅 · (d𝐫/dθ) = m g R cos θ,

W_{arc} = ∫₀^{π/2} m g R cos θ dθ = m g R [sin θ]₀^{π/2} = m g R.

Along the straight chord parametrized by arclength u ∈ [0, L] with L = √2 m,

𝐫(u) = (u/√2, 2 m − u/√2),   d𝐫/du = (1/√2, −1/√2),

𝐅 · (d𝐫/du) = m g/√2,

W_{chord} = ∫₀^{L} (m g/√2) du = m g (1 m).

For m = 0.0027 kg and g = 9.8202 m/s², both curves give W = 0.026 515 J. Because the 1-form ω = −m g dy is already the exact differential d(−m g y), only the vertical drop y_A − y_B enters.
:::

Evaluating the line integral along an actual dynamical trajectory 𝐫(t) governed by Euler's equation m d𝐯/dt = 𝐅 yields the fundamental energy-balance theorem of mechanics.

::: proof The work–energy theorem
Let 𝐫 : [t_A, t_B] → ℝ³ be a C² solution of m d𝐯/dt = 𝐅(t, 𝐫, 𝐯), where 𝐅 is the total net force (applied plus constraint). Parametrizing the trajectory by time t gives d𝐫 = 𝐯 dt, so

W_{AB} = ∫_{t_A}^{t_B} 𝐅 · 𝐯 dt = ∫_{t_A}^{t_B} m (d𝐯/dt) · 𝐯 dt = ∫_{t_A}^{t_B} (d/dt)(½ m 𝐯 · 𝐯) dt = ½ m |𝐯_B|² − ½ m |𝐯_A|².

The identity holds for arbitrary time-dependent, velocity-dependent, or non-conservative forces, and generalizes immediately to a system of N particles with kinetic energy K = Σ_{i=1}^N ½ m_i |𝐯_i|² by summing the inner products over i.
:::

Defining the {{define:kinetic energy}} K = ½ m |𝐯|² and instantaneous {{define:power}} P = dW/dt = 𝐅 · 𝐯 (measured in watts, 1 W = 1 J/s), the *work–energy theorem*{{index:work–energy theorem}} reads

W_{AB} = K_B − K_A,  K = ½ m |𝐯|².  {#eq:work-energy}

Forces perpetually orthogonal to the instantaneous velocity—ideal normal reactions on stationary smooth wires, Lorentz magnetic forces q 𝐯 × 𝐁, or pure gyroscopic couplings A(𝐪) 𝐪̇ with Aᵀ = −A—satisfy 𝐅 · 𝐯 ≡ 0 identically. They alter the direction of 𝐯 and bend trajectories without ever changing K.

### Rayleigh dissipation potentials and homogeneous damping

Velocity-dependent resistances—quadratic aerodynamic drag, viscous Stokes damping, or regularized dry friction—enter analytical mechanics cleanly through a scalar *Rayleigh dissipation function* R(𝐫, 𝐯) satisfying 𝐅_{diss} = −∇_𝐯 R. By the work–energy theorem, the rate at which dissipative forces remove mechanical energy is

dE/dt = 𝐅_{diss} · 𝐯 = −𝐯 · ∇_𝐯 R(𝐫, 𝐯).

Suppose R is positively homogeneous of degree α > 0 in the velocity, meaning R(𝐫, λ 𝐯) = λ^α R(𝐫, 𝐯) for all λ > 0. Differentiating with respect to λ at λ = 1 gives Euler's homogeneous function theorem, 𝐯 · ∇_𝐯 R = α R, whence

dE/dt = −α R(𝐫, 𝐯).

Every standard mechanical dissipation law falls into this hierarchy:

- α = 1: dry Coulomb sliding friction R = μ N |𝐯| dissipates at rate −R = −μ N |𝐯|;
- α = 2: linear Stokes viscous drag R = ½ γ |𝐯|² dissipates at rate −2R = −γ |𝐯|²;
- α = 3: high-Reynolds quadratic aerodynamic drag R = (1/3) k |𝐯|³ dissipates at rate −3R = −k |𝐯|³.

Whenever R(𝐫, 𝐯) ≥ 0 is convex in 𝐯 with R(𝐫, 0) = 0, convexity guarantees 𝐯 · ∇_𝐯 R(𝐫, 𝐯) ≥ R(𝐫, 𝐯) − R(𝐫, 0) ≥ 0, ensuring strictly non-positive dissipative power along every motion. On a smooth wire in air, gravitational work depends solely on the endpoints A and B, whereas quadratic aerodynamic drag extracts −k ∫ |𝐯|³ dt along the path; because the quarter-circle brachistochrone curve is longer by 11.1 per cent and carries the bead faster over most of the descent than the straight chord, it reaches B sooner yet arrives with strictly less kinetic energy ({{ref:fig:wires}}).

::: figure wires
{{svg:ch13.two_wires}}
Descent of a hollow sphere (diameter 40 mm, mass 2.7 g) from A = (0, 2 m) to B = (1 m, 1 m) along a straight chord and a quarter-circle wire, in vacuum (filled dots) and in still air with quadratic drag −k |𝐯| 𝐯 (rings, markers every 0.05 s). Right: kinetic energy versus vertical drop. In vacuum both wires collapse onto the conservative line K = m g Δy; in air the quarter circle loses more mechanical energy to drag, and near B its kinetic energy actually decreases because the wire runs nearly horizontal while air drag persists.
:::

::: sim
`worlds/book/TWO_WIRES_WORK.scene` constrains four 2.7 g spheres to the straight chord and quarter-circle arcs using one generalized coordinate per wire, with quadratic air drag entered via the smooth Rayleigh potential R = (k/3)(𝐯·𝐯 + ε²)^{3/2} (k = ½ ρ C_d A = 3.5555 × 10⁻⁴ kg/m, ε = 10⁻³ m/s, RK4 at Δt = 2 × 10⁻⁴ s). Integrating gravitational and aerodynamic work along each trajectory reproduces K_B identically:

| wire | medium | arrival time | speed at B | K_B | gravity work | air work |
|---|---|---|---|---|---|---|
| chord | vacuum | 0.6382 s | 4.4318 m/s | 26.5146 mJ | 26.5146 mJ | 0 |
| arc | vacuum | 0.5917 s | 4.4318 m/s | 26.5146 mJ | 26.5146 mJ | 0 |
| chord | air | 0.6582 s | 4.0494 m/s | 22.1367 mJ | 26.5146 mJ | −4.3779 mJ |
| arc | air | 0.6160 s | 3.8946 m/s | 20.4769 mJ | 26.5146 mJ | −6.0377 mJ |

The trapezoid line integral of the radial planetary pull agrees with G M m(1/r_B − 1/r_A) = 26.51459 mJ to 2.3 × 10⁻⁸ mJ.
:::

## Conservative fields, exact 1-forms, and topological obstructions {#sec:potential}

A smooth positional force field 𝐅 : Ω → ℝⁿ on a connected open domain Ω ⊂ ℝⁿ is a *{{define:conservative force}}* if its work ∫_C 𝐅 · d𝐫 between any two points A, B ∈ Ω depends only on A and B, or equivalently if the circulation vanishes around every piecewise C¹ closed loop Γ ⊂ Ω:

∮_Γ 𝐅 · d𝐫 = 0.

When 𝐅 is conservative, fixing an arbitrary reference point O ∈ Ω defines a single-valued scalar function—the {{define:potential energy}}—by

U(𝐫) = −∫_O^{𝐫} 𝐅 · d𝐫  {#eq:potential}

along any path in Ω from O to 𝐫. Differentiating along the i-th coordinate axis shows that U ∈ C¹(Ω) satisfies 𝐅 = −∇U, i.e., the 1-form ω = 𝐅 · d𝐫 = −dU is an *exact differential*{{index:exact differential}}. Changing the reference origin O shifts U by an additive constant and leaves both 𝐅 = −∇U and every work difference W_{AB} = U(𝐫_A) − U(𝐫_B) invariant.

Combining equation {{num:eq:potential}} with the work–energy theorem {{num:eq:work-energy}} yields conservation of {{define:mechanical energy}} E = K + U whenever all work-performing forces are conservative and time-independent:

K_A + U_A = K_B + U_B.  {#eq:energy-integral}

For any central force 𝐅(𝐫) = f(r) 𝐫/r depending solely on radial distance r = |𝐫|, the inner product 𝐫 · d𝐫 = ½ d(r²) = r dr collapses the 1-form to f(r) dr, which is always exact on ℝⁿ \ {0} with potential U(r) = −∫ f(r) dr. In particular, for Newtonian gravitation 𝐅 = −G M m 𝐫/r³ referenced to r → ∞,

::: proof Potential energy of the inverse-square field
1. Since r² = 𝐫 · 𝐫, taking differentials gives 2 r dr = 2 𝐫 · d𝐫, so 𝐫 · d𝐫 = r dr.
2. Along any smooth curve γ from distance r_A to r_B in ℝ³ \ {0},
   W_{AB} = ∫_γ (−G M m 𝐫/r³) · d𝐫 = −G M m ∫_{r_A}^{r_B} dr/r² = G M m (1/r_B − 1/r_A).
3. Fixing the reference point at infinity gives U(r) = −W_{∞→r} = −G M m/r.
:::

### Closedness, the Poincaré lemma, and the punctured-plane obstruction

Checking path independence directly over all curves is impossible. Instead, one asks for a local differential criterion. If 𝐅 = −∇U for a C² potential U, symmetry of mixed second partial derivatives (Schwarz's theorem) forces every pair of components to satisfy the integrability condition

∂F_j/∂x_i − ∂F_i/∂x_j = 0   (1 ≤ i, j ≤ n),

which in two dimensions reads

∂F_x/∂y = ∂F_y/∂x,  {#eq:exactness}

and in three dimensions reads ∇ × 𝐅 = 0. In the language of exterior calculus, a 1-form ω = Σ F_i dx^i obeying this condition is *closed* (dω = 0).

Every exact 1-form is closed (d² = 0). Is every closed 1-form exact? Locally—and globally on any domain that can be continuously contracted to a point along straight segments—the answer is yes. A domain Ω ⊂ ℝⁿ is *star-shaped* with respect to a point 𝐫₀ ∈ Ω if for every 𝐫 ∈ Ω the entire segment (1 − s)𝐫₀ + s 𝐫 (0 ≤ s ≤ 1) lies in Ω.

::: proof The Poincaré lemma for 1-forms on star-shaped domains
Let Ω ⊂ ℝⁿ be open and star-shaped with respect to 𝐫₀ = 0, and let 𝐅 ∈ C¹(Ω, ℝⁿ) satisfy ∂F_j/∂x_i = ∂F_i/∂x_j throughout Ω. Define U : Ω → ℝ by integrating along the radial segment from 0 to 𝐱:

U(𝐱) = −∫_0^1 𝐅(s 𝐱) · 𝐱 ds = −∫_0^1 Σ_{j=1}^n F_j(s 𝐱) x_j ds.

Differentiating under the integral sign with respect to x_i (justified because 𝐅 is C¹ on the compact segment s ∈ [0, 1]) yields

−∂U/∂x_i = ∫_0^1 [F_i(s 𝐱) + Σ_{j=1}^n s x_j (∂F_j/∂x_i)(s 𝐱)] ds.

By the closedness hypothesis ∂F_j/∂x_i = ∂F_i/∂x_j, the sum inside the brackets is exactly the radial derivative s (d/ds)[F_i(s 𝐱)]. Thus the integrand collapses to a total derivative:

−∂U/∂x_i = ∫_0^1 [F_i(s 𝐱) + s (d/ds) F_i(s 𝐱)] ds = ∫_0^1 (d/ds)[s F_i(s 𝐱)] ds = [s F_i(s 𝐱)]_0^1 = F_i(𝐱).

Therefore 𝐅 = −∇U globally on Ω, and ω = 𝐅 · d𝐫 is exact.
:::

When Ω is *not* simply connected, closedness fails to guarantee exactness. Consider the punctured plane Ω = ℝ² \ {(0, 0)} and the vortex force field (with constant circulation parameter Γ > 0)

𝐅_{vortex}(x, y) = (Γ/(2π)) (−y/(x² + y²), x/(x² + y²)).

A direct computation on Ω gives

∂F_x/∂y = (Γ/(2π)) (y² − x²)/(x² + y²)² = ∂F_y/∂x,

so ω = 𝐅_{vortex} · d𝐫 is strictly closed everywhere on Ω (its curl vanishes identically at every point of the domain). Yet integrating around the unit circle r(φ) = (cos φ, sin φ) yields

∮_{S¹} 𝐅_{vortex} · d𝐫 = (Γ/(2π)) ∫_0^{2π} (−sin φ(−sin φ) + cos φ(cos φ)) dφ = Γ ≠ 0.

No single-valued potential U can exist on ℝ² \ {0}: locally U = −(Γ/(2π)) θ, which jumps by −Γ upon each circuit around the missing origin. The obstruction is purely topological—the non-trivial first de Rham cohomology class [dθ] ∈ H¹_{dR}(ℝ² \ {0}) ≅ ℝ—and reappears later in physics as the Aharonov–Bohm vector potential outside a shielded solenoid ({{ref:ch:19}}) and quantized circulation around superfluid vortices.

::: example whirl Testing conservative and non-conservative fields
Contrast the planar inverse-square pull 𝐅_G = −G M m (x, y)/r³ with the rigid rotational shear field 𝐅_R = c (−y, x).

1. For 𝐅_G on ℝ² \ {0}, differentiating r = √(x² + y²) gives ∂r/∂y = y/r and hence
   ∂F_x/∂y = 3 G M m x y/r⁵ = ∂F_y/∂x.
   Although ℝ² \ {0} is not simply connected, the circulation around any circle centred at the origin vanishes identically (𝐅_G ⊥ d𝐫 on circles), and the explicit global potential U(r) = −G M m/r proves exactness on the whole punctured plane.

2. For 𝐅_R = c (−y, x) on ℝ², ∂F_x/∂y = −c while ∂F_y/∂x = +c, so the curl ∂F_y/∂x − ∂F_x/∂y = 2c never vanishes. Around a circle of radius a, 𝐫(φ) = (a cos φ, a sin φ),
   W = ∫_0^{2π} c a² dφ = 2π c a² = ∬_{D_a} (2c) dA,
   matching Green's theorem: the circulation equals twice the constant c times the enclosed area. For c = 1 N/m and a = 1 m, one counterclockwise circuit delivers 6.283 J of net work.
:::

::: figure fields
{{svg:ch13.fields}}
Planar vector fields and two paths connecting A to B. Left: radial inverse-square field, which is exact on ℝ² \ {0}; work is path-independent. Right: rotational field c (−y, x) with constant non-zero curl 2c; the work along the two paths differs by 2c times the shaded area between them.
:::

### Lagrange's many-body potential function

In 1777, Joseph-Louis Lagrange{{index:Lagrange, Joseph-Louis}} extended the potential concept to N mutually gravitating bodies in ℝ^{3N}, replacing 3N separate vector force sums with the gradient of a single scalar function of all 3N coordinates:

U(𝐫₁, …, 𝐫_N) = −Σ_{1 ≤ i < j ≤ N} G m_i m_j / |𝐫_i − 𝐫_j|,   𝐅_i = −∇_{𝐫_i} U.

::: forms Remarques générales sur le mouvement de plusieurs corps qui s'attirent mutuellement en raison inverse des carrés des distances (1777), articles 1, 2, 8, and 9
Introducing Ω = Σ_{i<j} M_i M_j / r_{ij}, Lagrange notes that (1/M_i) ∂Ω/∂x_i gives the acceleration of body M_i along x, adding "Cette manière de représenter les forces est, comme l'on voit, extrêmement commode par sa simplicité et par sa généralité." Contracting the equations of motion with the velocities yields the global integral Ω + h = Σ ½ M_i |𝐯_i|², which "contient le principe de la conservation des forces vives."[@lagrange1777remarques, arts. 1–2, 8–9]
::: modern
With gravitational constant G restored, U = −G Ω and Lagrange's constant h is −E, yielding the N-body mechanical energy integral Σ ½ m_i |𝐯_i|² + U(𝐫₁, …, 𝐫_N) = E. Laplace and George Green subsequently turned U into potential theory (Laplace's and Poisson's equations).
:::

## The virial theorem and Lagrange–Dirichlet stability {#sec:virial-stability}

Energy conservation alone constrains trajectories to codimension-one hypersurfaces E = K + U in phase space. Two classical theorems extract global dynamical information directly from the structure of U without solving the equations of motion.

### Clausius's virial theorem

For an N-body conservative system with positions 𝐫_i and momenta 𝐩_i = m_i 𝐯_i, define the scalar *virial*

G(t) = Σ_{i=1}^N 𝐩_i · 𝐫_i.

Differentiating along a trajectory gives

dG/dt = Σ_{i=1}^N (𝐩̇_i · 𝐫_i + 𝐩_i · 𝐫̇_i) = 2 K − Σ_{i=1}^N 𝐫_i · ∇_{𝐫_i} U.

Define the long-time average of any function f(t) by ⟨f⟩ = lim_{T→∞} (1/T) ∫_0^T f(t) dt. Suppose the motion remains bounded in phase space for all t ≥ 0 (|𝐫_i(t)| ≤ R_max and |𝐩_i(t)| ≤ P_max), so that |G(t)| ≤ M_G < ∞ uniformly. Averaging dG/dt over [0, T] gives

(1/T) ∫_0^T (dG/dt) dt = (G(T) − G(0))/T → 0   as T → ∞.

Consequently,

2 ⟨K⟩ = ⟨Σ_{i=1}^N 𝐫_i · ∇_{𝐫_i} U⟩.

When U is homogeneous of degree k in the coordinates—U(λ 𝐫₁, …, λ 𝐫_N) = λ^k U(𝐫₁, …, 𝐫_N)—Euler's homogeneous function theorem reduces the right-hand side identically to k U:

2 ⟨K⟩ = k ⟨U⟩.

Two consequences dominate physics. For a harmonic crystal or oscillator (k = 2), ⟨K⟩ = ⟨U⟩: kinetic and potential energies share the total energy equally on average. For self-gravitating clusters, stars, and Keplerian systems (k = −1), 2 ⟨K⟩ = −⟨U⟩, so the total energy is

E = ⟨K⟩ + ⟨U⟩ = −⟨K⟩ = ½ ⟨U⟩ < 0.

Bound gravitating systems therefore possess a *negative heat capacity*: removing energy E by radiation or dissipation makes ⟨K⟩ increase, causing a star or tight binary to contract and heat up as it loses energy.

### The Lagrange–Dirichlet stability theorem

An equilibrium point 𝐪_* of a conservative system with kinetic energy K(𝐪, 𝐪̇) = ½ 𝐪̇ᵀ M(𝐪) 𝐪̇ (where the mass matrix M(𝐪) is smooth and symmetric positive definite) is a critical point of the potential, ∇U(𝐪_*) = 0. When is such an equilibrium *Lyapunov stable*—meaning that for every ε > 0 there exists δ > 0 such that any trajectory starting within distance δ of (𝐪_*, 0) in phase space stays within distance ε for all t ≥ 0?

::: proof Lagrange–Dirichlet stability of a strict local minimum
Suppose 𝐪_* is a strict local minimum of U: there exists r₀ > 0 such that U(𝐪) > U(𝐪_*) for all 0 < |𝐪 − 𝐪_*| ≤ r₀. Shift U by a constant so that U(𝐪_*) = 0, and consider the total mechanical energy E(𝐪, 𝐪̇) = K(𝐪, 𝐪̇) + U(𝐪) as a Lyapunov function.

1. Fix any tolerance ε ∈ (0, r₀) on configuration distance and let S_ε = {𝐪 : |𝐪 − 𝐪_*| = ε} be the compact sphere of radius ε. Since U is continuous and strictly positive on S_ε, it attains a strictly positive minimum m_ε = min_{𝐪 ∈ S_ε} U(𝐪) > 0.
2. Since M(𝐪) is continuous and positive definite on the compact ball B̄_{r₀}(𝐪_*), its smallest eigenvalue has a strictly positive lower bound λ_min > 0 there, so K(𝐪, 𝐪̇) ≥ ½ λ_min |𝐪̇|².
3. By continuity of E at (𝐪_*, 0) where E(𝐪_*, 0) = 0, choose δ ∈ (0, ε) so small that whenever |𝐪(0) − 𝐪_*| < δ and |𝐪̇(0)| < δ, the initial energy satisfies E₀ = E(𝐪(0), 𝐪̇(0)) < min(m_ε, ½ λ_min ε²).
4. Because E(𝐪(t), 𝐪̇(t)) = E₀ is conserved along the motion (or non-increasing if passive dissipation is present) and K ≥ 0, we have U(𝐪(t)) ≤ E₀ < m_ε for all t ≥ 0. Hence 𝐪(t) can never reach the boundary sphere S_ε and stays strictly inside |𝐪(t) − 𝐪_*| < ε for all t ≥ 0.
5. Since U(𝐪(t)) ≥ 0 inside B_ε(𝐪_*), we simultaneously have ½ λ_min |𝐪̇(t)|² ≤ K(𝐪(t), 𝐪̇(t)) ≤ E₀ < ½ λ_min ε², so |𝐪̇(t)| < ε for all t ≥ 0. Thus (𝐪_*, 0) is Lyapunov stable.
:::

The converse is famously subtle. If 𝐪_* is a non-degenerate saddle or maximum (where the Hessian D²U(𝐪_*) has a strictly negative eigenvalue), instability follows cleanly by Chetaev's theorem or linearization. For degenerate C^∞ potentials, however, Painlevé and Wintner constructed smooth functions—such as U(x) = −e^{−1/x²} cos(1/x) with U(0) = 0—that have infinitely many concentric potential wells accumulating at x = 0 so that x = 0 is *not* a local minimum yet remains Lyapunov stable because arbitrarily small wells trap nearby motions! Only for real-analytic potentials is the necessity of a local minimum expected (still a celebrated open problem in dimension n ≥ 3).

### Small oscillations and normal-mode orthogonalization {#sec:normal-modes}

Lagrange–Dirichlet guarantees that trajectories remain near a strict local minimum 𝐪_* of U; expanding the kinetic and potential energies to quadratic order around 𝐪_* reveals the exact geometry of those nearby motions. Shift coordinates to displacements η = 𝐪 − 𝐪_* (so ∇U(𝐪_*) = 0 and U(𝐪_*) = 0). Retaining leading non-zero terms yields two symmetric positive-definite n × n matrices—the constant mass matrix M_{ij} = M_{ij}(𝐪_*) and the stiffness (Hessian) matrix K_{ij} = ∂²U / (∂q_i ∂q_j) evaluated at 𝐪_*:

K_kin ≈ ½ η̇ᵀ M η̇,   U ≈ ½ ηᵀ K η.

Balancing kinetic and potential rates of change gives the linearized coupled equation of motion

M η̈ + K η = 0.  {#eq:coupled-osc}

Seeking synchronous harmonic solutions η(t) = 𝐚 cos(ω t + φ) turns {{num:eq:coupled-osc}} into the generalized symmetric eigenvalue problem

(K − ω² M) 𝐚 = 0   ⟹   det(K − ω² M) = 0,  {#eq:secular}

whose n real positive roots ω₁², …, ω_n² are the squared *normal-mode frequencies*.

::: proof Real frequencies and M-orthogonality of normal modes
Let (ω_α², 𝐚_α) and (ω_β², 𝐚_β) solve K 𝐚_α = ω_α² M 𝐚_α and K 𝐚_β = ω_β² M 𝐚_β.
1. *Reality and positivity:* Take the Hermitian inner product of K 𝐚_α = ω_α² M 𝐚_α with 𝐚_α†: since M and K are real symmetric and positive definite, both 𝐚_α† K 𝐚_α > 0 and 𝐚_α† M 𝐚_α > 0 are strictly positive reals, forcing ω_α² = (𝐚_α† K 𝐚_α)/(𝐚_α† M 𝐚_α) > 0. Every eigenvector 𝐚_α may therefore be chosen purely real.
2. *M-orthogonality:* Take the dot product of K 𝐚_α = ω_α² M 𝐚_α with 𝐚_βᵀ, and subtract the transpose of 𝐚_αᵀ (K 𝐚_β = ω_β² M 𝐚_β). Symmetry (Kᵀ = K, Mᵀ = M) makes 𝐚_βᵀ K 𝐚_α − 𝐚_αᵀ K 𝐚_β = 0 identically, leaving

(ω_α² − ω_β²) (𝐚_βᵀ M 𝐚_α) = 0.

Whenever ω_α² ≠ ω_β² (and by Gram–Schmidt inside degenerate subspaces), 𝐚_βᵀ M 𝐚_α = 0 and 𝐚_βᵀ K 𝐚_α = 0. Normalizing each eigenvector so 𝐚_αᵀ M 𝐚_β = δ_{αβ} and expanding η(t) = ∑_α Q_α(t) 𝐚_α diagonalizes kinetic and potential energy simultaneously:

K_kin = ½ ∑_{α=1}^n Q̇_α²,   U = ½ ∑_{α=1}^n ω_α² Q_α².

Every coupled conservative system near equilibrium therefore decomposes into n completely independent harmonic oscillators Q̈_α + ω_α² Q_α = 0—the algebraic backbone behind double pendulums (Chapter 17), crystal phonon branches (Chapters 31 and 40), and molecular infrared spectra.
:::

Where mechanical energy is not conserved—as in the clay trays and viscous air drag—the missing work is not destroyed. Mechanics stops at the boundary of the macroscopic coordinates; the missing joules reappear as thermal agitation of the clay and air, quantified by Joule's paddle-wheel experiments in the 1840s ({{ref:ch:22}}).

## Problems

::: problem leibniz-general derivation
★ For arbitrary masses m₁, m₂ released from heights h₁, h₂ satisfying m₁ h₁ = m₂ h₂ under uniform gravity g, show that the impact momenta stand as √(m₁/m₂) : 1 while the vis viva products m v² are equal, and that the fall times stand as √(m₂/m₁) : 1.
::: shows
Since v_i = √(2 g h_i) and t_i = √(2 h_i/g), we have m₁ v₁/(m₂ v₂) = (m₁/m₂)√(h₁/h₂) = √(m₁/m₂), m_i v_i² = 2 m_i g h_i, and t₁/t₂ = √(h₁/h₂) = √(m₂/m₁).
:::

::: problem clay-depth computational
★ 's Gravesande's solid brass ball (R = 0.019 05 m, m = 0.246 15 kg) falls h = 9 inches (0.2286 m) into rigid-plastic clay of yield pressure p = 1 MPa. Compute the shallow-cap approximation z₀ = √(m g h/(π p R)), then solve the exact balance {{num:eq:clay-balance}} iteratively for z to four significant digits.
::: shows
With g = 9.8202 m/s², m g h = 0.5526 J gives z₀ = 3.039 mm; solving m g (h + z) = p π z² (R − z/3) yields z = 3.147 mm (a 3.5% correction from cap curvature −z/3 and sinkage work m g z).
:::

::: problem rayleigh-power derivation
★★ A particle of mass m moves in a conservative potential U(𝐫) together with a general velocity-dependent drag derived from a smooth convex Rayleigh function R(𝐯) = c |𝐯|^α / α (α ≥ 1, c > 0). Compute the force −∇_𝐯 R, prove that d(K + U)/dt = −α R(𝐯) ≤ 0, and determine for which exponents α a free particle (U = 0) launched with speed v₀ > 0 arrests in finite time versus only as t → ∞.
::: shows
𝐅_{diss} = −c |𝐯|^{α−2} 𝐯, giving dE/dt = −c |𝐯|^α = −α R. For U = 0, dv/dt = −(c/m) v^{α−1} integrates to v^{2−α} = v₀^{2−α} − (2 − α)(c/m) t when α ≠ 2: finite-time arrest occurs if and only if 1 ≤ α < 2 (including dry friction α = 1), whereas α = 2 (exponential decay) and α > 2 (algebraic decay t^{−1/(α−2)}) approach rest only asymptotically.
:::

::: problem vortex-cohomology derivation
★★ Consider the planar force field 𝐅(x, y) = (Γ/(2π)) (−y/(x² + y²), x/(x² + y²)) on the punctured plane Ω = ℝ² \ {0}. Verify explicitly that ∂F_x/∂y = ∂F_y/∂x throughout Ω. Compute the work along any simple closed curve C encircling the origin once counterclockwise by applying Green's theorem to the annular region bounded by C and a small circle of radius ε inside C. Show that if a slit domain Ω' = ℝ² \ {(x, 0) : x ≤ 0} is formed by removing the negative x-axis, 𝐅 becomes exact on Ω' and construct U(x, y) explicitly via the Poincaré homotopy formula.
::: shows
Green's theorem on the annulus between C and S_ε gives ∮_C 𝐅·d𝐫 − ∮_{S_ε} 𝐅·d𝐫 = ∬ (∂F_y/∂x − ∂F_x/∂y) dA = 0, so every curve of winding number +1 yields ∮_C 𝐅·d𝐫 = Γ. On the slit plane (star-shaped about (1, 0)), U(x, y) = −(Γ/(2π)) atan2(y, x) satisfies −∇U = 𝐅 smoothly everywhere on Ω'.
:::

::: problem virial-log derivation
★★ Apply Clausius's virial theorem to a particle executing bounded orbits in (a) the central power-law potential U(r) = α r^k (k ≠ 0, α k > 0), and (b) the logarithmic potential U(r) = C ln(r/r₀) (C > 0, modeling flat galactic rotation curves). Show that in case (b) the time-averaged kinetic energy ⟨K⟩ = ½ C is strictly independent of orbital size and total energy!
::: shows
In (a), 𝐫·∇U = k U gives 2⟨K⟩ = k⟨U⟩. In (b), 𝐫·∇U = r (C/r) = C is constant, so 2⟨K⟩ = C ⇒ ⟨K⟩ = ½ C regardless of the orbit's radius or energy—corresponding to a flat circular speed v_c = √(C/m).
:::

::: problem pair-of-balls derivation
★★★ In du Châtelet's horizontal Mariotte-machine impact, two copper balls of masses m₁, m₂ and opposite momenta m₁ v₁ = m₂ v₂ = p₀ strike a free clay sphere of mass M simultaneously from opposite sides. Assuming all three bodies come to rest together without rebound, show that the total plastic work dissipated is W_tot = ½ p₀² (1/m₁ + 1/m₂), independent of M. Show further that if the clay sphere remains stationary throughout (M → ∞), the two cavity works stand strictly as m₂ : m₁, and derive the exact impulse transferred across the clay target needed to equalize the two cavities when M is finite.
::: shows
Zero total momentum allows complete arrest, converting all initial kinetic energy ½ p₀²(1/m₁ + 1/m₂) into plastic work. If the target never moves (v_M ≡ 0), each ball's force acts only against a fixed wall, dissipating ½ p₀²/m_i in its own cavity. Equal cavities require ½ p₀² (1/m₁ − 1/m₂)/2 of work to pass through the target via transient displacement x_M(t) driven by F₂(t) − F₁(t) = M ẍ_M.
:::

::: problem lagrange-dirichlet-failure conceptual
★★★ Consider a particle of unit mass moving in one dimension in the C^∞ potential U(x) = −e^{−1/x²} cos(1/x) for x ≠ 0, U(0) = 0. Prove that U is infinitely differentiable at x = 0 with U^{(n)}(0) = 0 for every n ≥ 1, show that x = 0 is *not* a local minimum of U, and prove nonetheless that the equilibrium (x, v) = (0, 0) is Lyapunov stable!
::: shows
Because e^{−1/x²} decays faster than any power x^k as x → 0, every derivative vanishes at 0. At x_k = 1/(2π k), U(x_k) = −e^{−4π² k²} < 0, so x = 0 is not a local minimum. However, at x̃_k = 1/((2k + 1)π), U(x̃_k) = +e^{−(2k+1)² π²} > 0 forms an infinite sequence of strictly positive potential barriers accumulating at 0. For any ε > 0, pick k large enough that x̃_k < ε; choosing initial (x₀, v₀) inside (−x̃_k, x̃_k) with total energy E₀ < U(x̃_k) traps x(t) strictly inside (−x̃_k, x̃_k) for all t ≥ 0, proving Lyapunov stability.
:::

## Notes and references

- Gottfried Wilhelm Leibniz, "Brevis demonstratio erroris memorabilis Cartesii" (1686), the three-page founding paper of the dispute [@leibniz1686a]; English translation in Loemker, *Philosophical Papers and Letters*.
- Willem Jacob 's Gravesande, *Mathematical Elements of Natural Philosophy* (trans. Desaguliers, 1747), Book II, §§833–855 [@gravesande1747elements], and Jip van Besouw on its experimental methodology [@vanbesouw2017].
- Émilie du Châtelet, *Institutions de physique* (1740), Chapter XXI [@chatelet1740institutions; @chatelet2009], for the Mariotte-machine impact test and Leibnizian synthesis.
- Jean le Rond d'Alembert, *Traité de dynamique* (1743; 2nd ed. 1758), preface [@alembert1743; @alembert1758], and Carolyn Iltis's historical reconstruction [@iltis1971].
- Gaspard-Gustave Coriolis, *Du calcul de l'effet des machines* (1829) [@coriolis1829calcul], and Joseph-Louis Lagrange's 1777 memoir on the N-body potential function [@lagrange1777remarques].
- V. I. Arnold, *Mathematical Methods of Classical Mechanics*, 2nd ed. (Springer, 1989), Chapters 1–2, for exactness of 1-forms, Lyapunov stability, and variational structure.
