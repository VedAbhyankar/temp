# Maxwell's equations and light

In 1856 Rudolf Kohlrausch and Wilhelm Weber reported an experiment with a Leyden jar. They charged the jar, measured the charge in it by the push it gave another charge, and let it out through the coil of a galvanometer, where it measured itself a second time by the swing it gave a magnetized needle. The first measure counts a charge by the force between charges at rest; the second by the force a moving charge exerts on a magnet. Five discharges gave five values of the ratio of the two measures, 151 000, 161 300, 158 500, 149 800 and 156 250 million, in millimetres per second, and their mean, 155 370 million.[@kohlrausch1857, 260] {{experiment:weber-kohlrausch-1856}}{{chronology:weber-kohlrausch-1856}} The ratio of two measures of one charge carried the dimensions of a speed. Weber entered it into his own law of force between moving charges, where it fixed a constant c, the relative speed at which two charges would stop acting on each other: "439 million metres, or 59 320 miles a second, which considerably exceeds the speed of light".[@kohlrausch1857, 264][^weber-translation]

[^fizeau-leagues]: Fizeau's note of 1849 prints the mean of twenty-eight observations as 70 948 leagues of 25 to the degree, "peu différente de celle qui est admise par les astronomes" (little different from the one the astronomers accept) [@fizeau1849, 92]. Maxwell's 70 843 lies 0.15 per cent below it, and his conversion to millimetres rests on a league the note does not define.

[^laplace-french]: "la gravité considérée comme produite par l'impulsion d'un fluide gravifique mu avec une extrême rapidité vers le corps attirant" [@laplace1805traite, xxvi]; "on trouve la vitesse du fluide gravifique environ sept millions de fois plus grande que celle de la lumière; et comme il est certain que l'équation séculaire de la lune est due presque en entier à la cause que nous lui avons assignée dans le sixième livre; on doit supposer au fluide gravifique, une vitesse au moins cent millions de fois plus grande que celle de la lumière … Les géomètres peuvent donc, comme ils l'ont fait jusqu'ici, supposer cette vitesse infinie" [@laplace1805traite, 326]. The cause of the sixth book is named in the contents: "la diminution de l'excentricité de l'orbe terrestre" [@laplace1805traite, xxxix]. The translations are the book's. Carlip reports the first figure as Laplace's bound [@carlip2000, 1]; Laplace's own conclusion is the second.

[^weber-translation]: "mit einer Geschwindigkeit von 439 Millionen Meter oder 59320 Meilen in der Secunde, welche die Geschwindigkeit des Lichts bedeutend übertrifft" [@kohlrausch1857, 264]; the translation is the book's. The printed equation reads c = 4 · 155378 · 10⁶ · √½ = 439450 · 10⁶; the product with the mean of p. 260, 155370, is 439 452 · 10⁶, which the printed 439450 rounds, so 155378 is a slip of the press.

Six years later James Clerk Maxwell read the same number another way. In the third part of "On Physical Lines of Force", printed in the Philosophical Magazine in 1862, he worked out the speed of a transverse wave in the elastic medium his theory of the field required, and found it equal to the ratio of the electrostatic to the electrodynamic measure of a charge. He took Kohlrausch and Weber's half ratio, 155 370 000 000 millimetres per second, doubled it to 310 740 000 000, and set beside it Fizeau's speed of light in air, 70 843 leagues a second or 314 858 000 000 millimetres.[@maxwell1862, 21–22][^fizeau-leagues] {{chronology:maxwell1862-light}} Then he wrote: "The velocity of transverse undulations in our hypothetical medium, calculated from the electro-magnetic experiments of MM. Kohlrausch and Weber, agrees so exactly with the velocity of light calculated from the optical experiments of M. Fizeau, that we can scarcely avoid the inference that light consists in the transverse undulations of the same medium which is the cause of electric and magnetic phenomena."[@maxwell1862, 22]

The two readings of one number are the subject of this chapter. Weber's constant is the ratio times √2, and his law of force acts at once across any distance; Maxwell's speed is the ratio itself, and in his theory it is the speed at which a change in the field travels. The chapter asks what the bench measured and how well; what Maxwell added to the laws of the field, and why charge conservation demands it; how the laws then make a wave at 1/√(μ₀ ε₀); what the field of a charge looks like when its news arrives late, and what part of that field leaves for good as radiation; and what happens to Newton's third law between two charges whose forces travel. It ends where the book's third thread turns: every force of the earlier chapters, contact, gravitation and the electric push, looked back on as the limit of an influence of finite speed.

The argument runs from Kohlrausch and Weber's Leyden-jar discharges of 1856 through Maxwell's field papers of 1862 and 1865 to Hertz's radio waves of 1887–88. Instantaneous action at a distance ends here: every electric and magnetic field is determined by where its sources were when their influence left them, the same finite-speed principle that governs waves in elastic solids and gravitation in {{ref:part:VII}}. Momentum conservation meets its sharpest classical test along the way: two moving charges exert forces on each other that do not cancel, and total momentum survives only because the electromagnetic field carries momentum of its own.

## Two measures of one charge {#sec:ratio}

A charge can be counted in two ways. Counted by the force between charges at rest, Coulomb's law of {{ref:ch:18}}, two equal charges q at the distance r push each other with

F = q²/(4π ε₀ r²).  {#eq:static-measure}

Counted by the force between currents, two long parallel wires carrying the current I at the distance r pull each other, per length ℓ of wire, with

F/ℓ = μ₀ I²/(2π r),  {#eq:dynamic-measure}

and a current is a charge per time, I = q/t. In the units of the nineteenth century each law defined its own unit of charge, with no constant: the *electrostatic measure* q_s makes equation {{num:eq:static-measure}} read F = q_s²/r², and the electrodynamic or electromagnetic measure q_m makes the law of currents read F/ℓ = 2 I_m²/r, with no constant of the field. We can see what the two measures of one charge must stand to each other by writing both in SI's terms, q_s = q/√(4π ε₀) and q_m = q √(μ₀/4π). Their {{define:ratio of units|ratio}} is

q_s/q_m = 1/√(μ₀ ε₀).  {#eq:ratio-of-units}

The ratio is a speed. Equation {{num:eq:static-measure}} makes q_s² a force times a length squared, and the law of currents makes q_m² a force times a time squared, so q_s/q_m is a length over a time, whatever the units. The number of electrostatic units in one electromagnetic unit of charge is a speed set by the two constants of the field, and the bench could measure it with a Leyden jar, a galvanometer and a clock.

Kohlrausch and Weber measured it so. They charged the jar and measured its charge E by the push it gave an equal charge, in their mechanical measure: the unit charge was the one that, concentrated at a point, pushes an equal charge 1 millimetre away with a force that gives a milligram the speed of 1 millimetre a second in a second.[@kohlrausch1857, 260] Then they let the jar out through a galvanometer of many turns, whose needle swung through a first angle φ. A steady current of the magnetic unit, flowing for a time τ much shorter than the needle's period, gives the needle the same swing if τ = φ A, with A = 0.020915 s worked out from the coil, the needle and its period.[@weber1856, 19] The table copies their five discharges, as the memoir prints them.[@kohlrausch1857, 260]

| Discharge | E, mechanical measure | τ, s | E/(2τ), 10⁶ mm/s |
|---|---|---|---|
| 1 | 36 060 000 | 0.0001194 | 151 000 |
| 2 | 41 940 000 | 0.0001300 | 161 300 |
| 3 | 49 700 000 | 0.0001568 | 158 500 |
| 4 | 44 350 000 | 0.0001480 | 149 800 |
| 5 | 49 660 000 | 0.0001589 | 156 250 |

The half in E/(2τ) is their picture of a current, equal amounts of positive and negative electricity moving opposite ways, so that a current carries half its charge each way; Maxwell's E in "Physical Lines" is twice their mean, 310 740 million millimetres a second, or 310 740 km/s.[@maxwell1862, 21] The memoir prints no uncertainty. Its five readings are repeated measurements of one quantity, and their scatter gives one: the standard deviation of the five values of E/(2τ) is 4895 × 10⁶ mm/s, and the standard uncertainty of their mean is that over √5, 2189 × 10⁶ mm/s (`docs/guides/data.md`, rule 2). Doubled, Maxwell's E is (310 740 ± 4379) km/s, a standard uncertainty of 1.4 per cent.

::: example bench-verdict The bench's speed and its verdict
The question is how far Kohlrausch and Weber's ratio lies from the speed of light, in standard uncertainties, and what the verdict covers.

The strategy is to set the engine's 1/√(μ₀ ε₀), equation {{num:eq:ratio-of-units}}, beside the mean of the five readings with the uncertainty their scatter gives. The engine holds μ₀ = 1.25663706212(19) × 10⁻⁶ N/A² as measured and derives ε₀ = 1/(μ₀ c²) from it (A11.33), so its 1/√(μ₀ ε₀) is c, 299 792 458 m/s, with a range of 0.27 m/s. That range is the price of interval arithmetic: μ₀'s range enters ε₀ and then the product μ₀ ε₀ twice, and the arithmetic cannot know that the two cancel exactly. It is 6 × 10⁻⁸ of the σ of this comparison.

The ratio lies 10 948 km/s above c, 3.65 per cent. With σ = 4379 km/s that is 2.50σ, and simulation.epistemic.data.compare gives the verdict "agrees": a value the prediction allows lies within 3σ.

The verdict covers the scatter of the five discharges and nothing else. A systematic error common to all five, in the measure of the charge E or in the galvanometer's constant A, moves the mean without widening the scatter, and the memoir states no bound on one. The sandbox's evidence rows for [the sheet's preset](preset:SHEETS_IN_ONE_DIMENSION) hold the ratio as a statement with no uncertainty and draw no verdict from it; the five readings, read from the memoir for this chapter, give the uncertainty those rows lack.
:::

Weber had the number and read it as a speed at which two charges cease to act; it was his law's constant, larger than light's by √2, and the memoir gives the √2 difference with a figure. Maxwell had a theory in which the field is a medium with elasticity and inertia, and in it the ratio is the speed of a wave. In 1865, in "A Dynamical Theory of the Electromagnetic Field", he set it beside three speeds of light: Fizeau's 314 858 000 m/s, Foucault's "more accurate" 298 000 000 m/s, and 308 000 000 m/s from the aberration of starlight and the size of the Earth's orbit.[@maxwell1865, 499] {{chronology:maxwell1865-dynamical}} "The agreement of the results seems to show that light and magnetism are affections of the same substance, and that light is an electromagnetic disturbance propagated through the field according to electromagnetic laws."[@maxwell1865, 499] He noted that the value of the ratio came from "the only set of experiments we as yet possess", in which "the only use made of light in the experiment was to see the instruments".[@maxwell1865, 499]

{{ref:fig:ratio}} sets the five discharges beside c, and the speeds measured beside one another. Foucault's 298 000 000 m/s is, by his own notes as the dataset LIGHT_SPEED holds them, the speed in space, and he bounded the corrections it might undergo at 500 000 m/s; read as a maximum, σ = 500 000/√3 m/s, and the engine's comparison puts the figure 6.21σ below c, a disagreement: his bound was too small. [Foucault's turning mirror](preset:FOUCAULT_SPEED_OF_LIGHT_1862) sets it out in the sandbox. {{ref:fig:chronology}} gives the people and papers of the chapter in order.

::: figure ratio
{{svg:ch19.ratio_and_light}}
Kohlrausch and Weber's five discharges scatter about a mean 3.65 per cent above the speed of light, 2.50 standard uncertainties of the mean away. Left: the five readings of E/(2τ) from the memoir of 1857, p. 260, doubled to Maxwell's E, in thousands of km/s; the band is the mean, 310 740 km/s, with one standard uncertainty of the mean (4379 km/s, darker) and three (lighter), worked from the five readings' scatter; the pink line is the engine's 1/√(μ₀ ε₀), 299 792.458 km/s. Right: the departure of each measured speed from c, in per cent: Fizeau's 1849 figure as Maxwell quoted it (hollow, no uncertainty printed), the ratio with its σ, Foucault's 1862 figure with σ = 500/√3 km/s from the dataset LIGHT_SPEED, and Evenson's of 1972, 299 792 456.2 ± 1.1 m/s; Hertz's estimate of 1888 lies off the scale, 6.7 per cent above c.
:::

::: figure chronology
{{svg:ch19.chronology}}
From Fizeau's wheel to Wiechert's field, the chapter's papers in the order of their dates. The dates are those of publication as the dossier records them: Weber and Kohlrausch's report in the Annalen of 1856 and their memoir of 1857, Maxwell's Part III of 1862, Hertz's notes to the Berlin Academy of 1887–88, Larmor's paper of 1897.
:::

## The current that charge conservation demands {#sec:displacement}

{{ref:ch:18}} ended with two laws of the steady field and {{ref:ch:19}} adds a third. The electric field obeys Gauss's law, div E = ρ/ε₀, with ρ the charge per volume. The magnetic field has no sources, div B = 0, and circulates round currents by Ampère's law,

curl B = μ₀ J,  {#eq:ampere}

with J the current per area. A changing magnetic field makes an electric field by Faraday's law, the subject of {{ref:ch:19}}:

curl E = −∂B/∂t.  {#eq:faraday}

Ampère's law cannot hold while charges pile up. The divergence of a curl is zero for any field, div curl B = 0, so equation {{num:eq:ampere}} demands div J = 0 at every place and moment. Charge is conserved: the charge in a volume changes only by what flows through its surface, which written at a point is

∂ρ/∂t + div J = 0.  {#eq:continuity}

Where charge accumulates, on a capacitor's plate, ∂ρ/∂t is not zero and neither is div J, and Ampère's law contradicts the conservation of charge. Gauss's law gives the repair. Since ρ = ε₀ div E, equation {{num:eq:continuity}} reads div (J + ε₀ ∂E/∂t) = 0: the combination J + ε₀ ∂E/∂t has no divergence at any place and moment, whatever the charges do. Putting it in place of J,

curl B = μ₀ J + μ₀ ε₀ ∂E/∂t,  {#eq:ampere-maxwell}

is the form of Ampère's law consistent with both Gauss's law and the conservation of charge (A11.33). The added term, ε₀ ∂E/∂t, is Maxwell's {{define:displacement current}}.

Maxwell reached it by another road. In "Physical Lines" the field is a medium of cells, and in an insulator an electromotive force displaces the electricity in each molecule without carrying it from one to the next; the displacement is proportional to the force, and "its variations constitute currents in the positive or negative direction, according as the displacement is increasing or diminishing".[@maxwell1862, 14] He then corrected his earlier equations of the current for it: "a variation of displacement is equivalent to a current, and this current must be taken into account".[@maxwell1862, 19] The road through charge conservation is shorter, and it shows that the term is forced on any theory in which charge is kept and Gauss's law holds while the charges move.

A capacitor charged through a wire shows the term at work ({{ref:fig:capacitor}}). Take a loop round the wire. Ampère's law integrated over a surface S that the loop bounds says that the circulation of B round the loop is μ₀ times the current through S. A flat surface S₁ is cut by the wire, and the current through it is I. A surface S₂ bulging between the plates is cut by no wire, and without Maxwell's term the circulation round the same loop would be zero. With it, the electric flux Φ_E between plates of area A carrying the charge Q is Q/ε₀, so ε₀ dΦ_E/dt = dQ/dt = I, and both surfaces give μ₀ I. Between circular plates of radius a the same argument, round a loop of radius r < a, gives

B(r) = μ₀ I r/(2π a²),  r < a;  B(r) = μ₀ I/(2π r),  r > a,  {#eq:capacitor-field}

the field of the wire outside the plates, as if the current ran on through the gap.

::: figure capacitor
{{svg:ch19.capacitor}}
One loop round the wire bounds a surface cut by the wire and a surface through the gap, and Maxwell's current gives both the same circulation. Left: the loop, the flat surface S₁ (green) and the bulging S₂ (amber), and the growing E between the plates. Right: B against the distance from the axis for 1 A into plates of radius 5 cm, from equation {{num:eq:capacitor-field}} with the engine's μ₀; it rises linearly in the gap to 4.0000 μT at the rim and joins the wire's μ₀ I/(2π r) beyond it.
:::

The term is small at the slow changes of a laboratory's steady circuits. Its consequence is large. Without it, equation {{num:eq:ampere}} fixes B by the currents at each instant: an equation with no time in it, which makes B follow every change of J at once across all space. [What if Maxwell had not added his current](preset:WITHOUT_DISPLACEMENT_CURRENT) bends the law (A11.33, A0.43): a charge of 1 nC 1 m from a watcher starts to move along y at t = 0, reaching 0.1 c within 1 ns. At 1 ns the watcher of 1 nC is pushed −134.675 pN along y, 2.33564 ns before light could have told it that anything had moved. In our universe the engine's retarded field gives the watcher no push along y at 1 ns or at 3.3 ns, only Coulomb's 8.98755 nN along x from the charge at rest; at 3.4 ns, after the news has arrived at 1 m/c = 3.33564 ns, the push along y is −3.05632 nN.

## Two curls make a wave {#sec:wave}

In empty space, with no charge and no current, the four laws are

div E = 0,  div B = 0,  curl E = −∂B/∂t,  curl B = μ₀ ε₀ ∂E/∂t.  {#eq:vacuum}

We can now take the curl of Faraday's law. For any field, curl curl E = grad div E − ∇²E, with ∇² the Laplacian of {{ref:ch:18}} applied to each component, and div E = 0 in empty space. The curl of ∂B/∂t is the time derivative of curl B, which Maxwell's law gives:

−∇²E = −∂(curl B)/∂t = −μ₀ ε₀ ∂²E/∂t²,

so that

∂²E/∂t² = (1/(μ₀ ε₀)) ∇²E,  {#eq:wave-equation}

and B obeys the same equation by the same steps begun from Maxwell's law. Equation {{num:eq:wave-equation}} is the {{define:wave equation}} of a stretched string or an elastic bar, whose solutions are disturbances of any shape travelling at the speed

c = 1/√(μ₀ ε₀).  {#eq:speed-of-light}

It is the ratio of units of equation {{num:eq:ratio-of-units}}. The displacement current made the wave: drop the last term of equation {{num:eq:vacuum}} and the curl of Faraday's law gives ∇²E = 0, a static equation with no wave in it.

A plane wave travelling along x, E = (0, E_y, 0) with E_y = f(x − ct), shows the wave's shape. Faraday's law gives ∂B_z/∂t = −∂E_y/∂x = −f′, so B_z = f/c: the magnetic field is at right angles to both E and the direction of travel, and c B = E. Gauss's law, div E = ∂E_x/∂x = 0, forbids a part of E along the direction of travel that varies with x. The wave is transverse, and Maxwell noted that such waves "may have all the properties of polarized light".[@maxwell1865, 499]

The SI has fixed c at exactly 299 792 458 m/s since 1983, and since 2019 μ₀ is measured; ε₀ = 1/(μ₀ c²) then follows, and equation {{num:eq:speed-of-light}} holds by construction. In 1856 both constants were measured on a bench, and their speed came out within 4 per cent of light's. A constant promoted to a definition carries zero measurement uncertainty of its own, shifting the experimental burden onto the derived constants μ₀ and ε₀ that depend on it.

### A sheet's field, and the grid

The engine computes these waves on the grid that Kane Yee proposed in 1966, which {{ref:ch:IE}} treats at length: E on the edges of each cell, B on its faces, B half a step apart from E in time, each half-step one of the two curl laws (A11.35).[@yee1966numerical] Its simplest test is a sheet of current. A flat sheet carrying K amperes for each metre of its width, switched on at t = 0, makes on either side the field

E_y = −K(t − |x|/c)/(2 ε₀ c),  c B_z = ∓E_y,  {#eq:sheet}

the sheet's own current delayed by the light's travel. We can see its size from equation {{num:eq:ampere-maxwell}} round a thin rectangular loop that straddles the sheet, its two long sides of length ℓ parallel to the sheet and at right angles to the current: the circulation 2 B_z ℓ equals μ₀ K ℓ, the displacement current through the thin loop vanishing with its width, so B_z = μ₀ K/2 on each side, and a wave moving away from the sheet has |E_y| = c B_z = μ₀ c K/2 = K/(2 ε₀ c). At K = 1 A/m that is 188.365 V/m, pointing against the current. On a line, with the Courant number S = c dt/ds equal to 1, the grid's step is the exact discrete solution of the wave equation: every wave moves one cell a step, and each node holds equation {{num:eq:sheet}} to rounding (A11.37).

[A sheet's field reaches 1 m away at 3.33564 ns](preset:SHEETS_IN_ONE_DIMENSION) places a second sheet 1 m from the first, on a line of 1024 cells of 1/128 m, so that 128 steps of 26.0597 ps make 1 m/c exactly. At 126 steps, 3.28352 ns, the far sheet reads 0 V/m, within the grid's rounding radius of 5.2 × 10⁻⁸ V/m. At 130 steps, 3.38776 ns, it reads −188.365 ± 1.4 × 10⁻⁷ V/m. {{ref:fig:sheet}} draws the line at both moments. The scene's Poynting account, the energy theorem of {{ref:sec:radiation}} kept on the grid, holds at every reading: at 130 steps the field holds 6.35682 × 10⁻⁷ J for each square metre of the sheets' plane, the current has given that much, and the remainder lies within its proven bound.

::: figure sheet
{{svg:ch19.sheet_front}}
A sheet's field arrives 1 m away when light can bring it, and the grid gives the formula's value exactly. E_y along the line from SHEETS_IN_ONE_DIMENSION, the sheet at x = 0 switched on at t = 0 with K = 1 A/m: after 126 steps (dashed) the front stands just short of the far sheet, which reads 0; after 130 steps (blue) it has passed, and the far sheet reads −188.365 V/m, the value of equation {{num:eq:sheet}}, on every node behind the front.
:::

[What if light crawled at 10 m/s](preset:SLOW_LIGHT_UNIVERSE) keeps μ₀ as measured and sets ε₀ = 1/(μ₀ c²) with c = 10 m/s (A11.51). A sheet switched on at t = 0 reaches a charge 5 m away at 0.5 s, and equation {{num:eq:sheet}} gives −μ₀ c K/2 = −6.2832 × 10⁻⁶ V/m there; the run, at S = 0.5, reads −6.22774 × 10⁻⁶ V/m at 1 s, settling behind a front the grid smears over a few cells. In our universe a metre takes light 3.3 ns, far below any time a hand measures, and that is why Coulomb's and Ampère's laws passed for instantaneous for a century.

### Hertz's waves

Maxwell's equations predicted waves of any length, and Heinrich Hertz made them with a spark gap and a wire. In 1887 he described oscillations in an open wire circuit whose period, "estimated, it is true, only by the aid of theory", was "of the order of a hundred-millionth of a second";[@hertz1893, 29] in a note to the Berlin Academy of 2 February 1888 he set the waves along a wire beside the action through the air of the same oscillator, and from the places where the two interfered worked out a half wavelength in air of 4.5 m and a speed in air of 320 000 km/s.[@hertz1893, 121] {{experiment:hertz1888-speed}}{{chronology:hertz1888-waves}} He bounded it himself: "This result only holds good as far as the order of magnitude is concerned; still the actual value can scarcely be greater than half as much again, and can scarcely be less than two-thirds of the value stated."[@hertz1893, 121] In a note to the collected edition he recomputed his oscillator's period and found 280 000 km/s, "approximately the velocity of light".[@hertz1893, 273] Hertz's bound, from 213 000 to 480 000 km/s, holds c; it is an order of magnitude with stated limits, and it establishes that the electric action itself travels, at a speed near light's, a speed no earlier measurement had touched.

## The field is the source's past {#sec:retarded}

If a change in the field travels at c, the field here and now depends on each source where it was when the news left it. For a point charge q on the path r(t), the news that reaches the place x at the time t left at the {{define:retarded time}} t_r, the root of

g(t_r) = c (t − t_r) − |x − r(t_r)| = 0.  {#eq:retarded-time}

The root is unique for a charge slower than light. The derivative of g is −c plus the rate at which the distance |x − r(t_r)| shrinks, which is at most the charge's speed |v| < c, so g falls strictly; it is positive far enough in the past and −|x − r(t)| ≤ 0 at t_r = t, so it crosses zero once. The engine brackets the root by bisection and proves the bracket's two signs with ranges (A11.43), in retarded.retarded_time.

The potentials of the moving charge follow from the retarded potentials of a distribution, φ(x, t) = k ∫ ρ(x′, t − |x − x′|/c)/|x − x′| d³x′ and A the same with μ₀/4π and J, which solve Maxwell's equations as Coulomb's integral solves Gauss's law. For a point charge the integral over the moving point brings in a factor: the charge, seen through the retarded time, sweeps through the light cone at the rate 1 − n · β, with n the unit vector from the retarded place to x and β = v/c. The *Liénard–Wiechert potentials*{{index:Liénard–Wiechert field}} are

φ = k q/(κ R),  A = v φ/c²,  κ = 1 − n · β,  {#eq:lw-potentials}

with R = |x − r(t_r)| and every quantity of the charge taken at t_r. To differentiate them we need the derivatives of t_r. Differentiating c(t − t_r) = R with respect to t, and dR/dt_r = −n · v,

c(1 − ∂t_r/∂t) = −n · v ∂t_r/∂t,  so  ∂t_r/∂t = 1/κ,  {#eq:retarded-rate}

and in the same way ∇t_r = −n/(c κ). With these, E = −∇φ − ∂A/∂t and B = curl A give, after a page of vector algebra, the {{define:Liénard–Wiechert field}}

E = k q [(n − β)(1 − β²)/(κ³ R²) + n × ((n − β) × a)/(κ³ R c²)],  B = n × E/c,  {#eq:lienard-wiechert}

with a the acceleration at t_r. Alfred-Marie Liénard published it in 1898 and Emil Wiechert in 1900.[@lienard1898; @wiechert1900] {{chronology:lienard1898}} The first term falls as 1/R² and holds no acceleration: it is Coulomb's field, squashed by the motion. The second falls as 1/R and is proportional to the acceleration, at right angles to n: radiation.

For a charge in uniform motion the first term can be rewritten from the place where the charge is now, since its present place is fixed by its retarded place and its velocity. The result, Heaviside's field of 1889,[@heaviside1889] is

E = k q (1 − β²) R_p/(R_p³ (1 − β² sin² ψ)^{3/2}),  {#eq:heaviside}

with R_p the offset from the present place and ψ its angle to the velocity. The field points away from where the charge is now, though it left the charge earlier: the delay and the velocity's terms cancel each other's aberration exactly. At 0.9 c the field at the side is γ = 2.294 times Coulomb's, and along the line of motion 1 − β² = 0.19 times it.

Equation {{num:eq:heaviside}} bounds the error of the instantaneous model. The factor multiplying Coulomb's field lies between (1 − β²), along the motion, and γ = 1/√(1 − β²), across it. Its departure from 1 is at most β² below and γ − 1 above, and γ − 1 = β²γ²/(γ + 1) ≤ β²γ² = β²/(1 − β²). So

|E_C − E_H| ≤ (β²/(1 − β²)) |E_C|,  {#eq:instantaneous-bound}

with E_C Coulomb's field from the present place and E_H Heaviside's: a hundredth at 0.1 c and a third at 0.5 c (A11.48, propagation.instantaneous_field_bound). For accelerated charges the bound fails beyond about c/ω from the source, where the radiation term outgrows the first.

A charge that stops shows the two terms apart. Let a charge of 1 nC move at c/2 along x and slow uniformly to rest between t = 0 and t = 1 ns, from the origin, so that it stops at x = c/2 × 0.5 ns = 7.49 cm. News of the start of the stop leaves the origin at t = 0; news of its end leaves the stopping place at 1 ns. At the time t a sphere of radius c t round the origin bounds the news of the start, and a sphere of radius c(t − 1 ns) round the stopping place bounds the news of the end. Outside the first, the field is Heaviside's from where the charge would be had it kept moving; inside the second, Coulomb's from where it stopped; between them lies the kink, joining the two, and the kink is the radiation term. {{ref:fig:kink}} draws the field from the engine's equation {{num:eq:lienard-wiechert}}.

::: figure kink
{{svg:ch19.kink}}
A charge that stopped has a field that does not yet know it far away and has settled near by, and between them the kink runs outward at c. Unit arrows of E at 4 ns for a charge of 1 nC that moved at c/2 along x and slowed to rest in 1 ns from the origin, from the engine's Liénard–Wiechert field at each place (A11.43). Outside the outer circle, c t = 1.199 m, the field points from where the charge would be (hollow dot, 0.600 m); inside the inner circle, of radius 0.899 m round the stopping place (filled dot, 0.0749 m), from where it is; between, the field turns across the line of sight.
:::

::: example kink-probe The field 1 m across the path
The question is the field at (0, 1) m, a metre across the charge's starting place, at 2, 4 and 5 ns, and which model each value agrees with.

The strategy is to compute equation {{num:eq:lienard-wiechert}} with the engine and set beside it Heaviside's field from the place the charge would have reached at c/2 and Coulomb's from the place it stopped. News of the start of the stop reaches (0, 1) m at 1 m/c = 3.336 ns; news of its end leaves (0.0749, 0) m at 1 ns and arrives after √(1 + 0.0749²) m/c = 3.345 ns more, at 4.345 ns.

At 2 ns the retarded time is −1.409 ns, before the stop, and the engine gives E = (−2.62543, 8.75750) V/m, each ± 4 × 10⁻⁹ V/m: Heaviside's field from the moving place, to the last figure. At 5 ns the retarded time is 1.655 ns, after the stop, and E = (−0.667964, 8.91235) V/m, Coulomb's field from the stopping place. At 4 ns the retarded time, 0.657 ns, falls inside the stop, and E = (12.4036, 9.33093) V/m: a part of 12.4 V/m along +x, which neither static field holds, larger than the Coulomb field itself at this distance.

The result signifies what radiation is. The near term at 1 m is about 9 V/m and falls as 1/R²; the kink's term is k q a/(c² R) at the side, about 15 V/m at 1 m for a = (c/2)/(1 ns), and falls as 1/R. At 10 m the first is a hundredth of itself and the second a tenth: far away, only the news of the acceleration is left.
:::

{{ref:fig:kink-applet}} computes the same field in the browser on a port of the engine's arithmetic.

::: figure kink-applet
{{applet:ch19.kink}}
The kink of a stopped charge widens as the stop lasts longer and grows as the speed rises; choose the speed β the charge had, the time the stop takes and the moment of reading. The arrows give the direction of E on a grid round the charge, coloured by which news has arrived; the readout gives, at the probe 1 m across the start, the retarded time, E from the port of the engine's Liénard–Wiechert field with its range, and Heaviside's and Coulomb's fields beside it. Try β = 0.9 with a stop of 0.5 ns and read at 3.5 ns: the shell is thin and the field in it is several times Coulomb's; read at 2 ns, and the field 1 m away still points from a place the charge never reached.
:::

## Radiation, and the energy it carries {#sec:radiation}

A field carries energy. Take Maxwell's law, equation {{num:eq:ampere-maxwell}}, dotted with E, less Faraday's law dotted with B/μ₀. With the identity div (E × B) = B · curl E − E · curl B,

∂u/∂t + div S = −J · E,  u = (ε₀/2)(E² + c² B²),  S = E × B/μ₀,  {#eq:poynting}

which is Poynting's theorem of 1884:[@poynting1884] the energy u in a volume falls by what flows out through its surface, carried by the {{define:Poynting vector}} S, and by the work J · E the field does on the currents. The theorem holds on the Yee grid exactly, for the grid's own staggered energy, and the engine keeps the account with a proven bound from the grid's rounding (A11.44). [A line antenna radiates at 100 MHz](preset:RADIO_ANTENNA_RADIATES) drives 1 A at 100 MHz along a line across a plane of 140 × 140 cells with an absorbing edge. At 40 ns its driver has given 5.04031 μJ for each metre of the line, the plane holds 2.76541 μJ/m, and the account assigns the rest, 2.27491 μJ/m, to the edge; the check the engine makes there is one-sided: the edge's share may not fall below zero by more than the bound on the grid's rounding, since an absorbing layer only drinks energy and the grid makes none of its own (A11.41, A11.44).

The 1/R term of equation {{num:eq:lienard-wiechert}} carries energy away for good. For a slow charge, β ≪ 1 and κ ≈ 1, the far field is E = k q n × (n × a)/(c² R), of size k q a sin θ/(c² R) with θ the angle between a and n, and B = E/c at right angles to it. Its flux is S = E²/(μ₀ c) along n. Through a sphere of radius R the flux is the same at every R, since E² falls as 1/R² and the area grows as R²:

P = ∫ (k q a sin θ)²/(μ₀ c⁵ R²) R² dΩ = (k² q² a²/(μ₀ c⁵)) 2π ∫₀^π sin³ θ dθ = (8π/3) k² q² a²/(μ₀ c⁵).

With k = 1/(4π ε₀) and μ₀ = 1/(ε₀ c²), this is the {{define:Larmor formula}},

P = q² a²/(6π ε₀ c³).  {#eq:larmor}

Joseph Larmor gave it in a paper dated 8 November 1897, in the electromagnetic units of his day, as "⅔ e² c⁻¹ × (acceleration)²", and drew the consequence at once: "In motion with uniform velocity there is no loss; during uniformly accelerated motion the rate of loss is constant."[@larmor1897, 512] {{chronology:larmor1897}}

A dipole p₀ cos ωt, two charges swinging opposite ways, radiates by equation {{num:eq:larmor}} with q a replaced by the second derivative of its moment, −ω² p₀ cos ωt; averaged over a period, cos² ωt gives ½, and

⟨P⟩ = p₀² ω⁴/(12π ε₀ c³),  ⟨S⟩ = μ₀ p₀² ω⁴ sin² θ/(32 π² c R²),  {#eq:dipole}

strongest across the dipole and zero along it ({{ref:fig:dipole}}). A dipole of 1 nC m at 100 MHz radiates 17.329 W, and broadside at 10 m its flux is 20.685 mW/m², by the engine's radiation module. The fourth power of the frequency is why the sky is blue: air's molecules, driven by sunlight, radiate (700/450)⁴ = 5.855 times more at 450 nm than at 700 nm.

::: figure dipole
{{svg:ch19.dipole_pattern}}
An oscillating dipole radiates across its axis and nothing along it. The mean flux in the far zone against the direction, drawn as a polar curve proportional to sin² θ, for a dipole of 1 nC m at 100 MHz, from equation {{num:eq:dipole}}: 17.329 W in all, 20.685 mW/m² at 10 m broadside, beyond the far zone's c/ω = 0.4771 m.
:::

::: example cyclotron-radiates The proton and the electron of Chapter 18, radiating
{{ref:ch:18}} turned a proton at 10⁶ m/s round a field of 1 T and kept its energy to its range, since the engine leaves the radiation reaction out (A11.46). The question is how much it should lose, and how much an electron would.

The strategy is to put the circle's acceleration, a = Ω v with Ω = q B/m, into Larmor's formula and compare the power with the kinetic energy. For the proton Ω = 9.57883 × 10⁷ rad/s and a = 9.57883 × 10¹³ m/s², and equation {{num:eq:larmor}} gives P = 5.23762 × 10⁻²⁶ W against the kinetic energy 8.36311 × 10⁻¹⁶ J, by the engine's larmor_power. The ratio, 1.59674 × 10¹⁰ s, is about 506 years. For an electron at the same speed in the same field Ω = 1.75882 × 10¹¹ rad/s, P = 1.76584 × 10⁻¹⁹ W and the kinetic energy 4.55469 × 10⁻¹⁹ J: their ratio is 2.57933 s.

The ratio is the same at every speed. With K = ½ m v² and P = q⁴ B² v²/(6π ε₀ c³ m²),

K/P = 3π ε₀ m³ c³/(q⁴ B²),

so dK/dt = −K/(K/P) and the energy falls as e^(−t/τ_K), τ_K = 2.579 s for the electron in 1 T: it spirals in, losing a factor e of its energy every 2.6 seconds. The proton, 1836 times heavier, has τ_K larger by 1836³.

The result signifies when the engine's omission is safe. The share of its energy a charge radiates per radian of its motion is τ₀ Ω with τ₀ = q²/(6π ε₀ m c³) (A11.46): 3.26907 × 10⁻¹⁹ for the proton and 1.10215 × 10⁻¹² for the electron. A turn is 2π radians, so the proton's share left out a turn is 2.05 × 10⁻¹⁸, and the electron's 6.93 × 10⁻¹²; Boris's step of {{ref:ch:18}} at Ω dt = 0.01 lags by 5.2 × 10⁻⁵ rad a turn, and the reaction left out lies far below the integrator's own error.
:::

Larmor's paper closes on the atom. If the accelerations of the ions in a molecule summed to zero, he wrote, "there will be no radiation, or very little, from it, and therefore this steady motion will be permanent".[@larmor1897, 512] An electron circling a nucleus alone has no partner to cancel its acceleration, and by equation {{num:eq:larmor}} it should radiate its energy away and spiral in. That failure belongs to the Epilogue.

## The field's momentum, and the third law {#sec:momentum}

The steps that gave Poynting's theorem, applied to the force density ρ E + J × B in place of the power density J · E, give a law of the same shape for momentum: the force on the charges in a volume equals the rate at which the field's momentum in it falls plus the flow of momentum through its surface, with the field's {{define:field momentum|momentum density}}

g = ε₀ E × B = S/c².  {#eq:field-momentum}

A field of light carries momentum along its direction of travel, its energy over c, and pushes what absorbs it.

::: proof The Maxwell stress tensor and electromagnetic radiation pressure
Begin with the Lorentz force density acting on charges and currents inside a volume: 𝐟 = ρ 𝐄 + 𝐉 × 𝐁. Eliminate the sources ρ and 𝐉 completely in favor of the fields using Gauss's law ρ = ε₀ (∇ · 𝐄) and the Ampère–Maxwell law 𝐉 = (1/μ₀) (∇ × 𝐁) − ε₀ ∂_t 𝐄:

𝐟 = ε₀ (∇ · 𝐄) 𝐄 + (1 / μ₀) (∇ × 𝐁) × 𝐁 − ε₀ (∂_t 𝐄) × 𝐁.

Apply the product rule to the field momentum density 𝐠 = ε₀ 𝐄 × 𝐁: ∂_t 𝐠 = ε₀ (∂_t 𝐄) × 𝐁 + ε₀ 𝐄 × (∂_t 𝐁). Substituting Faraday's law ∂_t 𝐁 = −∇ × 𝐄 turns −ε₀ (∂_t 𝐄) × 𝐁 into −∂_t 𝐠 − ε₀ 𝐄 × (∇ × 𝐄) = −∂_t 𝐠 + ε₀ (∇ × 𝐄) × 𝐄. Adding the vanishing term (1/μ₀) (∇ · 𝐁) 𝐁 = 0 renders the identity perfectly symmetric between 𝐄 and 𝐁:

𝐟 + ∂_t 𝐠 = ε₀ [(∇ · 𝐄) 𝐄 + (∇ × 𝐄) × 𝐄] + (1 / μ₀) [(∇ · 𝐁) 𝐁 + (∇ × 𝐁) × 𝐁].

Verify component by component using (∇ × 𝐕) × 𝐕 = (𝐕 · ∇) 𝐕 − ½ ∇(V²) that for any smooth vector field 𝐕,

[(∇ · 𝐕) 𝐕 + (∇ × 𝐕) × 𝐕]_i = ∂_j (V_i V_j − ½ δ_{ij} V²).

Therefore local momentum conservation takes the exact divergence form f_i + ∂g_i/∂t = ∂_j T_{ij}, where the symmetric *Maxwell stress tensor* is

T_{ij} = ε₀ [E_i E_j + c² B_i B_j − ½ δ_{ij} (E² + c² B²)].  {#eq:maxwell-stress}

Evaluate T_{xx} for a linearly polarized plane wave travelling along +x (E_y = c B_z, E_x = B_x = 0):

T_{xx} = −½ ε₀ (E_y² + c² B_z²) = −u = −S / c.

Integrating over a black absorbing surface at x = 0 (where fields vanish behind the wall) gives a steady inward *radiation pressure* P_rad = −⟨T_{xx}⟩ = ⟨S⟩ / c = I / c; for a perfect mirror reversing the wave's momentum completely, P_rad = 2 I / c. At Earth's orbit (solar irradiance I ≈ 1361 W/m²), sunlight exerts 4.54 μPa on a black plate and 9.08 μPa on a mirror—tiny on a desktop, yet measured directly with delicate torsion vanes in vacuum by Pyotr Lebedev (1901) and Ernest Nichols and Gordon Hull (1903), and strong enough to deflect comet dust tails away from the Sun and drive solar sails across interplanetary space.
:::

{{ref:ch:18}} found two slow charges whose magnetic forces were neither equal nor opposite, and promised the missing momentum to this chapter. [The third law fails and the field pays](preset:THIRD_LAW_FAILS_AND_THE_FIELD_PAYS) drives two charges of 1 μC at c/2 at right angles: q₂ at the origin moving along y, q₁ at (−1, 0) m moving along x, toward q₂. With F₀ = k q²/(1 m)² = 8.98755 mN, Heaviside's field, equation {{num:eq:heaviside}}, and B = v × E/c² give the forces. At q₁, which lies across q₂'s motion (ψ = 90°), q₂ pushes with γ F₀ = 10.3779 mN along −x, and q₂'s magnetic field there, crossed with q₁'s velocity, adds β² γ F₀ = 2.5945 mN along −y. At q₂, which lies ahead on q₁'s line of motion (ψ = 0), q₁ pushes with (1 − β²) F₀ = 6.7407 mN along +x, and q₁'s magnetic field is zero on that line. The scene reads the forces from the full retarded fields:

| | On q₁, mN | On q₂, mN |
|---|---|---|
| The force | (−10.37793, −2.59448) | (6.74066, 0) |
| The pair's sum | (−3.63727, −2.59448) | |
| The field's momentum, its rate | (3.63729, 2.59450) | |

The sum is surely not zero: the third law in its strong form, equal and opposite forces along the line between the bodies, fails. The drivers hold the velocities, so the charges' momentum is fixed and the drivers supply the sum from outside (A11.53). The field's interaction momentum, ε₀ ∫ (E₁ × B₂ + E₂ × B₁) dV over all space, changes at (3.63729, 2.59450) mN, and the total of the charges' and the field's momentum is kept (A11.45). {{ref:fig:third-law}} draws the pair.

::: figure third-law
{{svg:ch19.third_law}}
Two charges at c/2 push each other with forces that do not cancel, and the field's momentum changes at minus their sum. THIRD_LAW_FAILS_AND_THE_FIELD_PAYS at t = 0: the velocities (grey) and the forces (pink, drawn to scale) on two charges of 1 μC 1 m apart; the forces, their sum and the field's rate are the scene's, the rate estimated by refinement of its quadrature to 0.0001 mN, with no proven range.
:::

The integral is the hardest number of the chapter, and its range is estimated. The product E₁ × B₂ is singular as 1/r² at each charge. The engine splits space between the two charges by weights w₁ = r₂²/(r₁² + r₂²) and w₂ = 1 − w₁, integrates about each in spherical coordinates with the pole toward the other, maps all of space onto a finite interval by r = d s/(1 − s), and applies Gauss and Legendre's rule with 16 radial nodes a panel and 24 by 24 on the sphere; the rate is a centred difference in time (field_momentum.interaction_momentum_rate). A coarser rule, 12, 16 and 16, differs by 0.0001 mN, which the scene reports as the estimate, and the account holds when the field's rate and the forces' sum cancel within three times it. At 1 ns, the charges closer, the sum is (−4.10402, −4.17158) mN and the field's rate (4.10404, 4.17160) mN, within 0.00014 mN. Here the forces carry proven interval bounds while the field-momentum rate carries a quadrature convergence estimate, labelled explicitly as such. In the instantaneous formulation the two pushes are Coulomb's from each present place, equal and opposite, and there is no field momentum to pay: the strong third law belongs to action at a distance, and its failure is the price of a field that travels. Momentum, the conserved quantity of the chapter on momentum and of space the same everywhere, survives it.

## Every earlier force, looked back on {#sec:look-back}

Every interaction of the earlier chapters acts at once, and each is the limit of a law whose influence travels. The limit has a test, one ratio: the time a signal takes to cross the scene over the time in which the sources change,

X = (ℓ/c_signal)/T,  {#eq:crossing-ratio}

the {{define:crossing ratio}}, with ℓ the scene's size and T the least time in which a pair's separation changes appreciably, |r_ij|/|v_i − v_j|. For a single pair X is v_rel/c_signal. The engine reads it beside every scene that computes an interaction at once, gravitation (A5.1) and Coulomb's push between charged bodies (A11.8), and flags it past 10⁻³ (A11.52). The two suns 1 au apart of [Binary stars](preset:BINARY_STARS), each moving at 21 064 m/s, read X = 1.41 × 10⁻⁴, with the post-Newtonian sizes (v/c)² = 4.94 × 10⁻⁹ and G M/(r c²) = 1.97 × 10⁻⁸ beside it, estimates of relative size.

Contact travels at the speed of sound. A rigid body moves every point at once when it is struck; a real body carries the push as a compression wave. The falling slinky shows the news of a release crossing a body slowly enough to watch: let go at its top, a slinky's bottom hangs where it was, each turn below the collapse front still held between the tension above it and its weight, until the front arrives; for a slinky of mass M = 0.25 kg and stiffness k = 1 N/m, end to end, the front takes √(M/(3k)) = 0.2887 s, in which a rigid body's bottom would have fallen 0.409 m. Pushed at one end, a body's far end waits L/c_s in the same way. Give the body a momentum that moves a rigid body of its mass at Δv: while the news is on its way the rigid body has gone Δv t and the far end of the real one nothing, so that until the push arrives the two models' places differ by at most

Δx ≤ Δv L/c_s,  {#eq:rigid-bound}

the distance the rigid body moves while the news crosses it (propagation.rigid_push_bound). For a chain of masses and springs 5 m long with c_s = 5 m/s, given 0.1 m/s, that is 0.1 m.

::: sim
[The falling slinky](preset:FALLING_SLINKY) is the slinky of the paragraph: twenty bodies of 12.5 g, 0.25 kg in all, joined by springs of 20 N/m, which makes a stiffness of 1 N/m end to end, stepped by velocity Verlet at 1 ms under the Earth's pull (`scene.set_planet("earth")`). Its top is let go at t = 0 and its bottom, the twentieth body, stays at 0.711096 m at 0 and at 0.1 s, as the paragraph says. The watch "bottom moved 1 mm" fires at 0.2885 ± 0.0005 s, against the continuum's √(M/(3k)) = 0.2887 s (`python tools/run_preset.py FALLING_SLINKY --at 0.1`). The bound of equation {{num:eq:rigid-bound}} is `rigid_push_bound` in `physics/electromagnetism/fields_that_move/propagation.py`; the rigid body it is measured against is the assumption A7.21.
:::

A soft rod shows the bound at a scale one can watch. Take a rod of 5 kg and 5 m in which sound travels at 5 m/s, modelled as fifty masses of 0.1 kg joined by springs, a spacing a = 5/49 m and a stiffness k = m c_s²/a², so that the chain's long waves travel at a √(k/m) = c_s and the news crosses the rod in L/c_s = 1 s. Strike the first mass to 0.05 m/s, a momentum of 0.005 kg m/s. A rigid rod of the same 5 kg would take that momentum at once and move at Δv = 0.001 m/s, so the bound is 0.001 m/s × 1 s = 1 mm. The crossing ratio of the first two masses, sound's 1 s over the 0.1020 m/(0.05 m/s) = 2.041 s in which their separation changes, is 0.49: for this blow the rod is far from rigid. {{ref:fig:long-rod}} follows both far ends. The rigid rod's goes on at 1 mm/s. The chain's far mass waits until the front arrives near 1 s, the gap to the rigid end growing to 0.9 mm at 0.9 s, inside the bound. Each spring of the model acts at once on its two neighbours, so the far mass stirs from the first instant, by an amount that falls steeply with its distance ahead of the front: a few micrometres at 0.9 s, nanometres at 0.8 s. When the front reaches the free end it is reflected there with the end's velocity doubled, and by 1.1 s the far mass has passed the rigid rod's far end by 1.4 mm. The bound governs the wait and says nothing of the ringing after; through it all the chain's centre of mass moves with the rigid rod at 1 mm/s, as the internal forces of the springs leave the total momentum, 0.005 kg m/s for the chain, unchanged.

::: sim
[A push down a long rod takes time](preset:PUSH_A_LONG_ROD) builds the rod with `add_chain`, fifty masses of 0.1 kg with free ends and a stiffness set so that c_s = 5 m/s, beside a rigid rod of 5 kg at 0.001 m/s, stepped by velocity Verlet at 2 ms. The reading `readings.propagation` (`_chain_rows` in `simulation/mechanics/propagation.py`) gives c_s = 5 m/s, the centre of mass at 0.001 m/s and the bound 0.001 m, and flags the chain at the start: the crossing ratio 0.49 is past the tolerance 10⁻³ (A7.21, A11.52). The run reads:

| t (s) | Far mass, beyond 5 m | Rigid rod's far end, beyond 5 m |
|---|---|---|
| 0.5 | 0 ± 3 × 10⁻¹⁴ m | 0.0005 m |
| 0.6 | 0 ± 4 × 10⁻¹⁴ m | 0.0006 m |
| 0.75 | 7.0 × 10⁻¹¹ ± 1.2 × 10⁻¹¹ m | 0.00075 m |
| 0.8 | 5.1 × 10⁻⁹ ± 5.6 × 10⁻¹⁰ m | 0.0008 m |
| 0.85 | 2.0 × 10⁻⁷ ± 1.4 × 10⁻⁸ m | 0.00085 m |
| 0.9 | 4.49 × 10⁻⁶ ± 1.8 × 10⁻⁷ m | 0.0009 m |
| 1.0 | 0.000387 ± 1.3 × 10⁻⁶ m, at 0.0126 m/s | 0.001 m |
| 1.1 | 0.00248 ± 3.2 × 10⁻⁶ m | 0.0011 m |

The gap at 0.9 s is 0.000896 m, inside the bound. At 0.5 s the 25th mass moves at 0.0123 m/s, and the system's momentum, 0.01 kg m/s for the two rods with no push from outside, agrees with its start throughout: the run reads 0.01 kg m/s at each time it is read, in a range that the outward rounding widens to ± 5.4 × 10⁻⁴ kg m/s at 0.5 s and ± 0.0018 kg m/s at 1.1 s. The figure is `long_rod` in `tools/book_figures/ch19.py`, the same preset at 10 ms.
:::

::: figure long-rod
{{svg:ch19.long_rod}}
The far end of a struck rod waits for the push; a rigid rod's far end moves at once. The far mass of the chain of fifty (blue) and the far end of a rigid rod of the same 5 kg and momentum (dashed), less 5 m, stepped by velocity Verlet at 10 ms; the shaded box is the bound Δv L/c_s = 1 mm over the 1 s the news takes. The chain's far end stays within 2.3 μm of 5 m to 0.9 s, reaches 0.37 mm at 1 s and 2.51 mm at 1.1 s; at a step of 2 ms the same figures read 4.5 μm, 0.39 mm and 2.48 mm, the step's whole effect on the lines.
:::

In steel the same news is fast. The CRC Handbook's table of sound speeds gives mild steel an extensional speed of 5200 m/s in a thin rod and a plane longitudinal speed of 5960 m/s in the bulk; the table prints no uncertainty, and each figure is read here to half a unit of its last printed nonzero digit, a maximum of 50 m/s and of 5 m/s, which says nothing of how one steel differs from another.[@crc-sound] A steel rod of 5 m given the same blow lets its far end stray by at most 0.001 m/s × 5 m/(5200 m/s) = 9.6 × 10⁻⁷ m, between 9.52 × 10⁻⁷ and 9.71 × 10⁻⁷ m for the figure's bound, and the news crosses it in 0.96 ms. A 25 mm ball of the same steel given 1 m/s, taking the bulk's 5960 m/s as an estimate for a body as wide as it is long, strays by 4.19 μm, between 4.191 and 4.198 μm. Far below a ruler's reading and a hand's time, these are why the rigid body passed for rigid in every chapter before this.

::: sim
The figures are rows of `simulation/datasets/sound.py`, each read as a maximum of half the last nonzero digit (`kind="maximum"`, `docs/guides/data.md`). [A steel bar pushed at one end](preset:STEEL_ROD_PUSHED) sets the same blow against steel: a bar of 1 kg and 1 m as twenty cells of 5 cm, a mass at the centre of each, a stiffness set to c_s = 5200 m/s, pushed with 1000 N beside a rigid bar of the same mass, stepped by velocity Verlet at a fifth of the time sound takes to cross one spacing. At 0.6 ms the crossing ratio reads 0.000202, below the tolerance 10⁻³ and unflagged: in steel the bar is rigid for this push (A7.21, A11.52). The watch on the far mass reaching 1 μm fires at 0.000188462 ± 0.0000019 s.
:::

The electric push travels at c. For charges in uniform motion, equation {{num:eq:instantaneous-bound}} bounds Coulomb's instantaneous field by β²/(1 − β²) of itself, proven: a pair at a relative speed of 0.1 c has X = 0.1, a hundred times the tolerance, and the bound 0.0101. Once a charge accelerates no such bound holds, and the field must be read from the retarded time. Take the two charges of {{ref:sec:displacement}} in our universe: a mover of 1 nC that speeds up uniformly from rest to 0.1 c within 1 ns, and a watcher of 1 nC at rest 1 m away along x. Their crossing ratio is 0.1 once the mover is under way, a hundred times the tolerance, and an instantaneous law would push the watcher sideways from the first nanosecond. Liénard and Wiechert's field pushes it with (8.98755, 0) nN at 1 ns and still at 3.3 ns, 36 ps before the news is due: Coulomb's push from the place the mover left. At 3.4 ns, 64 ps after the news arrived, the push is (8.98698, −3.05632) nN, and at 5 ns, the pulse gone by, (8.78935, −1.18574) nN, the field of a charge moving on at 0.1 c read from its retarded place. {{ref:ex:watcher}} accounts for the push at 3.4 ns term by term.

::: sim
[The far charge hears late](preset:RETARDED_NEWS) is the scene: both charges driven (A11.53), the field formulation "retarded" (A11.49), stepped every 0.1 ns to 5 ns. The look-back row (`_driven_rows` in `simulation/mechanics/propagation.py`) reads the crossing ratio 0.1 and is unflagged, since the field travels at c. Set the formulation to "instantaneous" (`scene.set_field_formulation`) and the row is flagged at 1 ns: "light crosses 1 m in 3.336e-09 s, 0.1 of the 3.336e-08 s in which the charges move: past the tolerance 0.001, acting at once fails (A11.52)". The forces on the watcher are `python tools/run_preset.py RETARDED_NEWS --at 1e-9 3.3e-9 3.4e-9`: (8.98755, 0) nN at 1 ns and at 3.3 ns, (8.98698, −3.05632) nN at 3.4 ns, as the text gives them. At 3.3 ns the mover feels 0.7465 nN along y while the watcher feels nothing along y, the third law's failure that {{ref:sec:momentum}} pays with the field's momentum.
:::

::: example watcher The watcher's push when the news arrives
The question is the force on the watcher at t = 3.4 ns, and how much of it is the news of the acceleration.

The strategy is to solve equation {{num:eq:retarded-time}} for the retarded time, then evaluate the two terms of equation {{num:eq:lienard-wiechert}} there. The mover starts at the origin at t = 0 and moves along y with acceleration a = 0.1 c/(1 ns) = 2.99792 × 10¹⁶ m/s², so that until 1 ns its place is (0, ½ a t_r²). The retarded time satisfies c (t − t_r) = √(1 m² + (½ a t_r²)²). A first guess t_r = t − 1 m/c = 64.36 ps gives ½ a t_r² = 6.21 × 10⁻⁵ m, which changes the distance by 2 × 10⁻⁹ m, a shift in t_r of 6 × 10⁻¹⁸ s; the iteration settles at t_r = 64.3590 ps, R = 1.000000002 m, β = a t_r/c = 0.00643590.

The solution takes the terms in turn, with k q² = 8.98755 × 10⁻⁹ N m² for two charges of 1 nC. The unit vector n from the retarded place to the watcher is (1, −6.21 × 10⁻⁵), and n · β = −4.0 × 10⁻⁷, so κ = 1 + 4.0 × 10⁻⁷. The velocity term, k q² (n − β)(1 − β²)/(κ³ R²), gives (8.98717, −0.05784 − 0.00056) nN: Coulomb's 8.98755 nN reduced by 1 − β² = 1 − 4.14 × 10⁻⁵ and by κ³, and a y part from β and from the tilt of n. The radiation term, k q² n × ((n − β) × a)/(κ³ R c²), has (n − β) × a = a ẑ, since β is parallel to a, and n × (a ẑ) = a (n_y, −n_x); it gives k q² a/(c² R) = 2.99792 nN along −y and 0.00019 nN along −x. The sum is (8.98698, −3.05632) nN.

The result signifies how small the news is beside the field's static part, and how cleanly it arrives. Of the 3.05632 nN along y, 2.99792 nN, 98.1 per cent, is the acceleration's term, k q² a/(c² R), with no correction of order β, because n is across the motion and κ = 1; the velocity term's 0.058 nN is the first sign of the mover's motion. Before 3.33564 ns neither term exists at the watcher: the retarded time is negative, the mover at rest at the origin, and the push is Coulomb's.
:::

::: sim
`retarded.lienard_wiechert` in `physics/electromagnetism/fields_that_move/retarded.py` computes the push by equation {{num:eq:lienard-wiechert}}, and `readings.retarded_distances` reports the solved retarded time and distance, so that the run of [The far charge hears late](preset:RETARDED_NEWS) gives the example's inputs: the news on the watcher left the mover at t_r = 64.359 ps, at R = 1.000000002 m (`python tools/run_preset.py RETARDED_NEWS --at 3.4e-9`). The hand's sum splits as the far-field term k q² a/(c² R) = 2.99792 nN along −y, plus the velocity term's 0.0584 nN, which makes 3.05632 nN, the run's force on the watcher to its last printed figure; along x the run reads 8.98698 nN, the example's.
:::

Gravitation, in this book's engine, acts at once (A5.1). Pierre-Simon Laplace{{index:Laplace, Pierre-Simon}} asked in 1805 what a pull of finite speed would do to the Moon's motion. His model was gravity "produced by the impulse of a gravific fluid moving with extreme speed toward the attracting body".[@laplace1805traite, xxvi][^laplace-french] Seen from a body moving through it at v, the stream is aberrated as starlight is, and its impulse gains a part against the motion of relative size v/c_g; on the Moon it would show as a secular equation, a slow drift of the mean motion. Laplace found that the Moon's whole observed secular equation would follow from a fluid "about seven million times" faster than light; since he had traced that equation almost wholly to the slow decrease of the eccentricity of the Earth's orbit, he concluded that the fluid's speed must be "at least a hundred million times greater than that of light", and that geometers may take it to be infinite.[@laplace1805traite, 325–326, xxxix] {{chronology:laplace1805}} His fluid brakes a body; a pull toward the source's retarded place, the model of the table below, drives it, by a part of the same size. A pull toward where the other body was pulls each star of a binary a little behind the line between them, so the pull gains a part along the motion and the orbit spreads by about 4π v/c_g of itself each turn. propagation.delayed_binary runs two equal masses on a circular orbit, pulled at c_g = 100 v, a what if (A11.51):

| Pull | Separation after one orbit, from 1, 4000 steps | With 8000 steps |
|---|---|---|
| toward the present place (Newton) | 1.000000000000 | 1.000000000000 |
| toward the retarded place | 1.130197 | 1.130197 |
| toward the retarded place carried on by the retarded velocity | 1.0000168 | 1.0000167 |

The retarded pull spreads the binary by 13.0 per cent in one orbit, the first order's 4π/100 = 12.6 per cent compounding as the orbit widens ({{ref:fig:look-back}}). The pull carried forward by the source's velocity, gravity's analogue of Heaviside's field, keeps the orbit circular: its drift of 1.7 × 10⁻⁵ falls by about eight each time c_g doubles (1.34 × 10⁻⁴ at 50 v, 2.19 × 10⁻⁶ at 200 v, with 2000 steps an orbit), as the cube of v/c_g. Laplace's bound rests on a pull that lags as the first kind does, with the opposite sign. The electromagnetic field shows the second: a field that travels at c and yet points, for uniform motion, from the present place. In general relativity, outside the engine's scope, the cancellation is almost exact, as Carlip shows.[@carlip2000, 1] In 2017 the gravitational waves of a pair of merging neutron stars, GW170817, and the gamma rays of the burst GRB 170817A arrived (1.74 ± 0.05) s apart, the gamma rays later; the letter states that all its derived gamma-ray results use 68 per cent confidence levels, so the 0.05 s is a 68 per cent interval, read here as one standard uncertainty.[@abbott2017gw170817, 4] {{experiment:gw170817-delay}}{{chronology:gw170817}} From the delay they bound the difference Δv between the speed of gravitational waves and the speed of light, over D = 26 Mpc, the lower end of the 90 per cent credible interval of the distance, to lie between −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ of c, their equation (1) ({{ref:ex:gw-bound}}).[@abbott2017gw170817, 6]

::: sim
`propagation.delayed_binary` in `physics/electromagnetism/fields_that_move/propagation.py` runs the three binaries of the table, the retarded ones as what ifs (A11.51). [Gravitation as news at light's speed](preset:GRAVITY_AT_LIGHT_SPEED) sets the real pair beside them: two suns of 1.989 × 10³⁰ kg at ± 7.48 × 10¹⁰ m moving at ± 21 064 m/s, stepped by velocity Verlet at one day for 259 steps, with gravitation acting at once (A5.1). The reading beside the scene gives the crossing ratio X = 1.41 × 10⁻⁴, with the estimates (v/c)² = 4.94 × 10⁻⁹ and G M/(r c²) = 1.97 × 10⁻⁸, and the retarded pull as a what if that would widen the orbit by 8.83 × 10⁻⁴ of its separation an orbit. At 22 377 600 s Star A stands at (−7.4789 × 10¹⁰ ± 2.8 × 10⁶, −1.28085 × 10⁹ ± 1.6 × 10⁸) m, at its starting distance of 7.480 × 10¹⁰ m from the centre: the orbit has closed, where a pull toward the retarded place would have left it 1.3 × 10⁸ m wider (`python tools/run_preset.py GRAVITY_AT_LIGHT_SPEED --at 22377600`).
:::

The two limits are of a different kind from a measured value with its standard uncertainty. Each is a bound on a size, with no σ: Laplace's on c/c_g, below 1/(7 × 10⁶) = 1.43 × 10⁻⁷ by his first figure, and stated without a confidence; GW170817's on |Δv|/c, below 3 × 10⁻¹⁵ on its larger side, with no confidence level stated for the bound: the letter takes the distance at the lower end of its 90 per cent credible interval and assumes the two signals were emitted between 0 and 10 s apart. A prediction set beside such a bound is allowed when some value it admits lies at or below the bound, and excluded when every value lies above it. Newton's pull at once, c/c_g = 0, is allowed by Laplace's bound. A pull toward the retarded place at the speed of light, c/c_g = 1, lies 7 × 10⁶ times above it and is excluded, by analogy, since Laplace's model was the aberrated fluid, whose part along the motion has the same size. Gravitational waves at c, as general relativity has them, Δv = 0, are allowed by GW170817's. The two bounds do not contradict each other: Laplace's limits a pull whose direction lags, the other the speed of waves of changing gravitation, and in general relativity a steady pull points, to first order, from the source's present place.[@carlip2000, 1]

::: sim
The two limits are the two `upper_limit` rows of `GRAVITY_SPEED` in `simulation/datasets/gravity_speed.py`: Laplace's, 1/(7 × 10⁶) = 1.42857 × 10⁻⁷ on c/c_g with no confidence stated (Traité de mécanique céleste IV, pp. 325–326), and GW170817's, 3 × 10⁻¹⁵ on |c_g − c|/c, from equation (1), section 4.1, p. 6 of the letter, which states no confidence level for the bound. The row carries the letter's conditions as its note: D at the lower end of its 90 per cent credible interval, emission 0 to 10 s apart assumed. [Gravitation as news at light's speed](preset:GRAVITY_AT_LIGHT_SPEED) lists three evidence rows, which `python tools/run_preset.py GRAVITY_AT_LIGHT_SPEED` prints as separations of a prediction from a bound, a ratio with no σ:

- Newton's pull, at once: 0 of Laplace's limit, allowed.
- A pull to the retarded place, at c (a what if): 1 against Laplace's limit, 7 × 10⁶ of the limit, excluded.
- General relativity's waves, at c: 0 of GW170817's limit, allowed.
:::

::: example gw-bound Two signals from 26 Mpc
The question is how a delay of 1.74 s after a journey of 85 million years bounds the speed of gravitational waves, and why the bound is lopsided.

The strategy is to write the delay as the difference of two travel times over one distance D. Light and the waves, leaving at times differing by Δt_e, arrive differing by Δt = Δt_e + D/v_EM − D/v_GW; for Δv = v_GW − v_EM small, D/v_EM − D/v_GW = D Δv/v_EM², so that Δv/v_EM = v_EM (Δt − Δt_e)/D. A short distance makes the bound weakest, so the collaborations take D at the lower end of its 90 per cent credible interval, 26 Mpc.[@abbott2017gw170817, 6] The parsec is (648 000/π) astronomical units exactly, and with the astronomical unit's 149 597 870 700 m, D = 26 × 10⁶ × 3.085678 × 10¹⁶ m = 8.0228 × 10²³ m.[@iau2015b2, 4 n. 4]

The solution takes the two ends of the emission window. If the two left together, Δt_e = 0, the whole delay is the waves' head start: Δv/c = c × 1.74 s/D = 5.2164 × 10⁸ m/8.0228 × 10²³ m = 6.50 × 10⁻¹⁶, which the letter rounds to +7 × 10⁻¹⁶. If the gamma rays left 10 s after the waves, the window the letter assumes, the light made up 8.26 s: Δv/c = c × (1.74 − 10) s/D = −3.09 × 10⁻¹⁵, the letter's −3 × 10⁻¹⁵. The delay's 0.05 s, read as one standard uncertainty, moves the upper end by 3 per cent of itself, to 6.69 × 10⁻¹⁶, and leaves the printed figure unchanged.

The result signifies where the limit's strength and its weakness lie. Its size comes from the ratio of a second to the travel time, D/c = 2.68 × 10¹⁵ s, or 85 million years; its width comes from an assumption about the source, the 10 s window, and the statistics of the delay hardly enter it. The letter states no confidence level for the bound itself.
:::

::: figure look-back
{{svg:ch19.look_back}}
A binary pulled toward where its partner was spreads by an eighth in one orbit; pulled toward that place carried on by its velocity, it holds. The separation of two equal masses on a circular orbit, G m = 1, separation 1, pulled at c_g = 100 v, against the orbits run, from propagation.delayed_binary at 1000 steps an orbit: toward the present place (dashed), the retarded place (pink) and the retarded place carried forward (blue); after one orbit 1.0000000, 1.1301919 and 1.0000175.
:::

## What Maxwell's equations establish {#sec:conclusion}

Two measures of one charge, one by the push between charges at rest and one by the push of a current on a magnet, stand in the ratio 1/√(μ₀ ε₀), a speed. Kohlrausch and Weber's five discharges of 1856–57, doubled as Maxwell doubled their mean, give it as 310 740 km/s, 2.50 standard uncertainties of their scatter above c. Weber read it as the speed at which moving charges cease to act; Maxwell read it as the speed of a wave, and with Fizeau's speed beside it inferred that light is that wave. Charge conservation and Gauss's law force the displacement current into Ampère's law, and with it the curl of Faraday's law is a wave equation at c. Each charge's field is its past: computed at the retarded time, it holds a part that falls as 1/R² and points, for uniform motion, from the present place, and a part that falls as 1/R, carries the acceleration and leaves with energy q² a²/(6π ε₀ c³) a second. The field carries momentum as it carries energy, and two moving charges that push each other unequally keep their total momentum only with the field's counted. Every force acting at once is the limit of one that travels, and its error is measured by one ratio.

The grid of this chapter holds a vacuum. A plane wave striking glass of refractive index 1.5 should send back (n − 1)²/(n + 1)² = 4 per cent of its energy; the grid has no permittivity to set, and predicts no reflection. Light in matter is the question of {{ref:ch:21}}. Another question waits further on. Carry a plane wave to a frame moving at c/2 by Galileo's rules: Faraday's law holds there, and Maxwell's law fails by 0.75 c² ∂B′/∂x′ (galilean.residuals). Either Maxwell's equations hold in one frame only, or Galileo's rules are wrong; {{ref:ch:24}} takes up which.

## Problems

::: problem ratio-dimensions conceptual
Show from Coulomb's law and the force between two parallel currents, each written with no constant, that the ratio of the electrostatic to the electromagnetic measure of one charge has the dimensions of a speed, whatever the units of length, time and mass.
::: shows
q_s² = F r², q_m² = F t² from F/ℓ = 2 I_m²/r with I_m = q_m/t, so q_s/q_m = r/t; in SI terms q_s/q_m = 1/√(μ₀ ε₀).
:::

::: problem capacitor-surfaces conceptual
A loop of radius 3 cm surrounds the gap between two circular plates of radius 5 cm while 1 A flows into them. Explain why Ampère's law alone gives two different circulations of B round the loop, and compute the circulation and the field on the loop with Maxwell's current.
::: shows
A flat surface through the gap is cut by no current, a surface round a plate by I; with ε₀ dΦ_E/dt the current through the loop's disc is I r²/a² = 0.36 A, the circulation μ₀ × 0.36 A and B = μ₀ I r/(2π a²) = 2.4 μT.
:::

::: problem retarded-unique conceptual
Explain why the retarded time of equation {{num:eq:retarded-time}} is unique for a charge slower than light, and construct a path faster than light whose field at a place has two retarded times.
::: shows
dg/dt_r = −c + n · v < 0 when |v| < c, so g falls strictly from positive to −|x − r(t)|; a charge passing a place at 2c is seen at two earlier places, one on its approach and one after, whose light arrives together.
:::

::: problem wave-derive derivation
Derive equation {{num:eq:wave-equation}} for B from Maxwell's law, and show that a plane wave E_y = f(x − ct) has c B_z = f and no part along x.
::: shows
curl of equation {{num:eq:ampere-maxwell}} in vacuum, curl curl B = −∇²B with div B = 0, and Faraday's law; ∂B_z/∂t = −∂E_y/∂x gives B_z = f/c; div E = 0 forbids an E_x varying with x.
:::

::: problem bound-derive derivation
Derive the bound {{ref:eq:instantaneous-bound}} from equation {{num:eq:heaviside}}, and find the speed at which Coulomb's instantaneous field may err by 1 per cent.
::: shows
The factor (1 − β²)/(1 − β² sin² ψ)^{3/2} runs from 1 − β² at ψ = 0 to γ at 90°; γ − 1 = β²γ²/(γ + 1) ≤ β²γ²; β²/(1 − β²) = 0.01 at β = 0.0995.
:::

::: problem larmor-derive derivation
Derive Larmor's formula {{ref:eq:larmor}} from the far field E = k q n × (n × a)/(c² R), and from it the dipole's mean power {{ref:eq:dipole}}. Check the engine's 17.329 W for 1 nC m at 100 MHz.
::: shows
|E| = k q a sin θ/(c² R), S = E²/(μ₀ c), ∫ sin³ θ dΩ = 8π/3 and k² /(μ₀ c⁵) = 1/(16π² ε₀ c³); the mean of cos² ωt is ½; p₀² ω⁴/(12π ε₀ c³) with ω = 2π × 10⁸ s⁻¹.
:::

::: problem weber-estimate estimate
From Kohlrausch and Weber's table, recompute E/(2τ) for each discharge, their mean and the standard uncertainty of the mean. If their measure of the charge E had been 3 per cent too large in all five discharges, how would the verdict against c change?
::: shows
36 060 000/(2 × 0.0001194) = 1.510 × 10¹¹ mm/s and so on; mean 155 370 × 10⁶, s = 4895 × 10⁶, σ = 2189 × 10⁶ mm/s; a common 3 per cent moves the mean to 301 690 km/s and σ to 4251 km/s, 0.45σ from c, and shows that the scatter cannot see a systematic error.
:::

::: problem hertz-estimate estimate
Read Hertz's stated limits on his 320 000 km/s, two-thirds of it to half as much again, as the bounds of a rectangular distribution. Find its mean and standard uncertainty and the verdict against c, and say what the verdict is worth.
::: shows
Bounds 213 333 and 480 000 km/s, mean 346 667 km/s, σ = (480 000 − 213 333)/√12 = 76 980 km/s, 0.61σ from c, agrees; a verdict of agreement from limits this wide establishes the order of magnitude and that the action travels, and tests no digit of c.
:::

::: problem kink-run computational
Compute with retarded.lienard_wiechert the field of the stopping charge of {{ref:ex:kink-probe}} at (0, 1) m every 0.1 ns from 3 to 5 ns, and plot E_x. Find the times at which the kink arrives and leaves, and compare them with 3.336 ns and 4.345 ns.
::: shows
E_x follows Heaviside's field, −3.26 to −3.36 V/m, until 3.336 ns, jumps to about +11.5 V/m and grows to about +13.9 V/m across the shell, and sits at Coulomb's −0.668 V/m after 4.345 ns; the jumps fall at the two light times to the step's resolution.
:::

::: problem binary-run computational
Run propagation.delayed_binary for the retarded pull at c_g = 50 v, 100 v and 200 v, one orbit each, and show that the spread after one orbit falls nearly as 1/c_g. Run the pull carried forward at the same speeds and find the power of c_g by which its drift falls.
::: shows
With 2000 steps an orbit the retarded separations are 1.2688, 1.1302 and 1.0639, the excess halving with each doubling of c_g as 4π v/c_g predicts, compounding most at 50 v; the carried-forward drifts, 1.34 × 10⁻⁴, 1.69 × 10⁻⁵ and 2.19 × 10⁻⁶, fall by about eight for each doubling, as (v/c_g)³.
:::

::: problem laplace-aberration derivation
A light body circles a heavy one at speed v under a pull F = G M m/r². Laplace's gravific fluid, streaming toward the heavy body at c_g, strikes the moving body aberrated, so that its impulse gains a part F v/c_g against the motion. Show that the orbit shrinks by 4π v/c_g of its radius each turn, and that a pull toward the retarded place of a partner of equal mass widens a binary by the same share. Why can the Moon bound c_g by either model?
::: shows
The power −F v²/c_g, the energy E = −G M m/(2r) with dE/dt = (G M m/(2r²)) dr/dt, so dr/dt = −2v²/c_g and Δr/r = −4π v/c_g over the period 2π r/v; for the retarded pull the part along the motion has the same size and the opposite sign. A secular drift of either sign shows in the Moon's mean motion, so the observed secular equation bounds |v/c_g| whichever way the pull is turned.
:::

::: problem long-rod-stiff computational
Run the struck rod of {{ref:fig:long-rod}} with springs a hundred times stiffer, c_s = 50 m/s, and the step a tenth as long. Predict the bound and the time of the far end's wait, and show that the whole motion is the first one with times and displacements divided by ten.
::: shows
The bound Δv L/c_s = 0.1 mm and the wait 0.1 s; the crossing ratio 0.049. At 0.09 s the gap is 8.955 × 10⁻⁵ m, a tenth of 8.955 × 10⁻⁴ m at 0.9 s; at 0.11 s the far mass is 0.2479 mm past 5 m, a tenth of 2.479 mm at 1.1 s. The equations of the chain, with k scaled by 100 and t by 1/10, are the same equations, and the struck velocity fixes the displacements' scale at Δv t.
:::

## Further reading

- J. C. Maxwell, "On Physical Lines of Force", Part III, *Philosophical Magazine*, 4th series, 23 (1862): the displacement in the medium, its current, and the ratio beside Fizeau's light, pp. 12–24; and "A Dynamical Theory of the Electromagnetic Field", *Philosophical Transactions* 155 (1865), Part VI.
- R. Kohlrausch and W. Weber, "Elektrodynamische Maassbestimmungen insbesondere Zurückführung der Stromintensitäts-Messungen auf mechanisches Maass", *Abhandlungen der mathematisch-physischen Classe der Königlich Sächsischen Gesellschaft der Wissenschaften* 3 (1857): the method, the five discharges (p. 260) and Weber's constant (p. 264); the short report in the *Annalen der Physik* 99 (1856), 10–25.
- H. Hertz, *Electric Waves*, trans. D. E. Jones (London: Macmillan, 1893): the papers of 1887–90, with Hertz's own introduction to how he came to them.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, vol. 2, chapters 18 (the sheet of current, §18-4), 21 (the retarded field), 26 and 27 (the forces between moving charges and the field's momentum).
- J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §6.6–6.7 (retarded potentials, Poynting's theorem and the field's momentum) and chapter 14 (the Liénard–Wiechert field and Larmor's formula).
- A. Taflove and S. C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), chapters 2 to 4: the Yee grid, its stability and its dispersion.
- S. Carlip, "Aberration and the Speed of Gravity", *Physics Letters A* 267 (2000): why a field of finite speed can point from the present place.
- MIT 8.02 *Electricity and Magnetism*, Spring 2002, Walter Lewin, Lecture 18 (the displacement current), Lecture 22 (Maxwell's equations) and Lecture 28 (the Poynting vector); MIT 8.03, Fall 2004, Lectures 13 and 14 (electromagnetic waves, radiation).
- The engine's own account: Tier 11c's notes, `docs/notes/tier_notes/tier11c.md`.
