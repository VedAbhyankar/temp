# Temperature and pressure

Robert Boyle{{index:Boyle, Robert}} and an assistant poured mercury, a little at a time, into the open leg of a glass tube bent like a J and sealed at the short end, and read how far the air shut in the short leg gave way. The tube was too tall for a room, so they hung it in a stairwell; one of them poured at the top while the other watched the mercury rise at the bottom.[Boyle (1662), as quoted in @chemteamboyle] Boyle printed twenty-five readings in "A Table of the Condensation of the Air": the air shut in 48 equal spaces of the short leg bore 29 2/16 inches of mercury, the weight of the atmosphere alone; squeezed into 24 spaces it bore 58 13/16 inches; into 12, 117 9/16.[@giunta2003boyle; @boyle1662defence, pt. II, chap. V] {{chronology:boyle1662}} {{experiment:boyle1662-table}} Halve the air, and it pushes twice as hard; quarter it, and four times. Twice 29 2/16 is 58 4/16 and four times is 116 8/16, so the table runs ahead of the rule by 0.9 per cent at its last row, and wanders around it by a few tenths of a per cent in between.

The table poses the chapter's three questions. What is the push of a gas, which Boyle called the spring of the air, made of, so that halving the room doubles it? What does warming a gas do to the things it is made of, so that the push also grows with the temperature? And how closely, with what scatter and with what departures, does nature follow the law that answers both, P V = N k T? The answers come from Newton's mechanics applied to very many bodies at once. Pressure is the momentum the molecules deliver to a wall per unit time and area. Temperature is the mean kinetic energy of a molecule's motion, ½ k T for each axis it moves along. The law follows when the molecules are small and far apart, and departs from it when they are crowded. The speeds themselves are spread by a law that Maxwell found in 1860, and a beam of thallium atoms measured in 1955 shows that spread, weighted by the way a beam is made.

The chapter follows the history where the history carries the argument, from Boyle's table to Daniel Bernoulli's piston of 1738, Clausius's pressure of 1857 and Maxwell's distribution of 1860; and the logic in the derivations, each of which is general first (any distribution of velocities, any number of axes) and then particular. Five threads of the book meet here. Thread 1, what can be known: every verdict in the chapter is statistical, a measured distribution set against a predicted one in standard uncertainties. Thread 2: the third law and the momentum it conserves are the whole of pressure. Thread 4: a gas of hard bodies is followed exactly by stepping from one collision to the next. Thread 5 runs from Boyle's stairwell through Bernoulli, Herapath{{index:Herapath, John}}, Waterston{{index:Waterston, John James}}, Clausius, Maxwell and Boltzmann to Miller and Kusch's beam. {{ref:fig:chronology}} sets them out.

::: figure chronology
{{svg:ch21.chronology}}
The chapter's chronology, from Boyle's table of 1662 to Miller and Kusch's measured speeds of 1955. Herapath's date is the one Waterston gave in 1858; Waterston's memoir was received by the Royal Society in 1845 and printed in 1892.
:::

## Boyle's table and its scatter {#sec:boyle}

Boyle's table has five columns, each headed in his words.[Boyle (1662), as quoted in @chemteamboyle] Column A is "the number of equal spaces in the shorter leg, that contained the same parcal [sic] of air diversely extended". Column B is "the height of the mercurial cylinder in the longer leg, that compressed the air into those dimensions", and column C "the height of the mercurial cylinder that counter-balanced the pressure of the atmosphere", 29 2/16 inches throughout. Column D is "the aggregate of the last columns B and C, exhibiting the pressure sustained by the included air". Column E is "what that pressure should be according to the hypothesis, that supposes the pressures and expansions to be in reciprocal proportions".

Mapped term by term to the modern statement, Boyle's "expansion" of the air is its volume V, measured by A in units of one space of a tube of even bore. His "pressure sustained by the included air" is the gas's absolute pressure P, measured as the height of a column of mercury it holds up: the column above the air's level in the long leg, B, plus the column the atmosphere holds up in a barometer, C. Boyle added the atmosphere's column because the open leg is pressed by the air outside; this is the step that makes D an absolute pressure and the law a proportion. "Reciprocal proportion" is P ∝ 1/V, so the hypothesis is

P V = K,  at a fixed temperature and a fixed amount of air.  {#eq:boyle}

What carries over unchanged is the proportion. What the modern form adds is the conditions: the same parcel of air, which Boyle's column A names, and the same temperature, which his table does not mention; {{ref:sec:temperature}} adds the dependence of K on both. What was reinterpreted is the "spring": for Boyle, the air behaves as though made of springs, its push growing as it is pressed into less room;[@ou2026boyle] for the kinetic theory of this chapter, the momentum of moving molecules. The book's title for the second edition of 1662, *New Experiments Physico-Mechanicall, Touching the Spring of the Air*, names it.[@boyle1662defence]

The table has no uncertainties, and its digits are no guide to its precision: Boyle wrote heights to a sixteenth of an inch because his scale was so divided. Read as though each figure were good to half a sixteenth, the table departs from {{ref:eq:boyle}} at 7 to 8σ (see {{ref:ch:1}}). An honest σ comes from the table itself. Fit the one constant K to all twenty-five rows, as the geometric mean of D A, and take the residuals as shares of each reading,

r_A = ln(D_A A / K).  {#eq:boyle-residual}

The fit gives K = 1408.08 inch·spaces, and the residuals have a standard deviation of 0.357 per cent with 24 degrees of freedom: a few sixteenths of an inch on readings of 30 to 118 inches. That σ is *estimated from scatter*. It measures how far the rows wander about {{ref:eq:boyle}}, and so it cannot test {{ref:eq:boyle}} itself; it can set a different model beside the rows, and the pattern of the residuals can be read for a trend.

::: figure boyle
{{svg:ch21.boyle_table}}
Boyle's twenty-five rows. Left: the inches of mercury the air bore, D, against the spaces it filled, A, with the hyperbola D = K/A for K = 1408.1 inch·spaces fitted to all the rows. Right: each row's departure, ln(DA/K), in per cent, with the band of one σ = 0.357 per cent estimated from the scatter. The residuals run in blocks: below the hyperbola at the widest spaces, above it from 36 to 19 spaces, below it again from 18 to 13.
:::

The pattern is there to read in {{ref:fig:boyle}}. Of the twenty-five residuals 14 are positive and 11 negative, and they fall in 6 runs of one sign. If the signs were scattered at random, every order of the 14 plus signs and 11 minus signs would be equally likely. The number of runs is one more than the number of changes of sign between neighbours, and each of the n − 1 = 24 neighbouring pairs differs in sign with the chance 2 n₊ n₋/(n (n − 1)), the share of ordered pairs of distinct rows that hold one sign of each. The mean number of runs is then 1 + 2 n₊ n₋/n = 13.3, with n₊ = 14, n₋ = 11 and n = 25. The same count carried to pairs of changes, which are dependent when they share a row, gives the variance 2 n₊ n₋ (2 n₊ n₋ − n)/(n² (n − 1)), a standard deviation of 2.41. Six runs lie 3.0 standard deviations below the mean. The residuals are a trend: Boyle's readings depart from the reciprocal proportion by a smooth wander of up to 0.9 per cent, larger than his sixteenths. The table alone cannot say whether the wander is the air's, the tube's bore, the room's temperature over the pouring, or the reading of the mercury's curved surface; the sources read here say nothing of it.

::: example boyle-twelve The last row read three ways
At 12 spaces Boyle printed D = 117 9/16 inches and, in column E, 116 4/8. The question is how far the row departs from the reciprocal proportion, and why the answer depends on how the proportion is anchored.

The strategy is to compute the proportion's prediction at A = 12 from two anchors, the first row and the fit to all rows, and to express each departure in the table's own σ.

Anchored on the first row, as Boyle anchored column E, the prediction is 29.125 × 48/12 = 116.5 inches, and D exceeds it by 1.0625 inches, 0.91 per cent: 2.5σ at σ = 0.357 per cent. Anchored on the fit, the prediction is K/12 = 1408.08/12 = 117.34 inches, and D exceeds it by 0.22 inches, 0.19 per cent: 0.53σ.

The result signifies that the first row carries its own error into every prediction it anchors. The first row lies 0.72 per cent below the fitted hyperbola; Boyle's column E, scaled from it, inherits that shortfall at every row. The fit spreads the weight of the anchor over all twenty-five readings.
:::

::: sim
The table is the dataset THERMAL, `simulation/datasets/thermal.py`: column D as Boyle printed it in sixteenths, each row's σ estimated from the scatter about D A constant by `simulation.data.scatter_estimated` (A0.40, rule 3 of `docs/DATA.md`). [Boyle's air halved and quartered](preset:BOYLES_J_TUBE) runs 200 hard discs at 288.15 K in tubes of 48, 36, 24, 16 and 12 spaces and sets Boyle's rows beside the discs' own law with its one constant fitted: 0.77, 2.28, 0.79, 1.44 and 1.63σ, every row agreeing. The discs there cover 0.0020 to 0.0081 of their tubes, so their law rises 1.2 per cent faster than 1/A across the table; the comparison is of a model other than {{ref:eq:boyle}}, which the σ allows.
:::

Clausius in 1857 called {{ref:eq:boyle}} Mariotte's law{{index:Mariotte}}.[@clausius1857, 123] Mariotte's own statement is untraced here.

## Pressure as momentum delivered to a wall {#sec:pressure}

Daniel Bernoulli{{index:Bernoulli, Daniel}} gave the first mechanical account of Boyle's law in the tenth section of his *Hydrodynamica* of 1738. He imagined a vertical cylinder closed by a movable lid EF loaded with a weight P, and in the cavity below

> the smallest particles [corpuscles] thence moving with the most rapid motion: thus the corpuscles, while they impinge on the opening EF and support the same by their continually repeated impacts, compose an elastic fluid which expands with the weight P moved back or diminished.[@bernoulli1738hydrodynamica, sect. X, §2, in Bruce's translation, p. 390] {{chronology:bernoulli1738}}

To find the weight π that holds the air in a smaller volume, he argued that the pressure grows "in two ways: firstly, because the number of particles in relation to the volume, to which they are enclosed, is now greater, and secondly because any particle makes repeated impulses more often".[@bernoulli1738hydrodynamica, sect. X, §4, p. 391] For particles of negligible size the two causes together give π = P/s, the volume shrunk to the share s; "the pressing weights shall be nearly in the inverse ratio of the volumes", Boyle's law.[@bernoulli1738hydrodynamica, sect. X, §5, p. 392] And warming the air raises the particles' speed v, so that the weight needed "is going to follow the square ratio of this velocity, thus because from the increase of it velocity, both the number of impacts as well as the strength of the same may increase equally".[@bernoulli1738hydrodynamica, sect. X, §6, p. 393]

Mapped to the modern form, Bernoulli's lid is a wall; his weight P on the lid is the pressure times the lid's area; his "number of particles near the lid" is the number density n; his "impulses more often" is the rate of strikes, which grows as v and as 1/(the distance between strikes); his "strength" of an impact is the momentum it delivers, which grows as v. What carries over unchanged is the structure of the argument: pressure is a number of strikes per unit time times the momentum each delivers, and both grow with the speed, so pressure grows as v². What the modern form adds is the momentum of a strike written as 2 m v_x and the average over the spread of speeds and directions, which Bernoulli took as one speed. We now derive it in that general form.

Let a wall of area A lie in the plane x = 0, with the gas at x < 0, and let x be the axis along the wall's outward normal, with x̂ the unit vector along it. A molecule's velocity v is a vector with the components (v_x, v_y, v_z) in this fixed basis, and its magnitude, the speed, is |v|; where only the speed appears, in a distribution of speeds, it is written v. A molecule of mass m and velocity v that strikes the wall leaves with velocity v′, its normal component reversed and its other components unchanged, as {{ref:fig:wall}} draws: the wall is specular, and smooth.

::: figure wall
{{svg:ch21.wall}}
A molecule of velocity v strikes a smooth wall and leaves with v′: the component along the wall's normal, v_x, is reversed and the components along the wall are kept, so the wall receives the impulse 2 m v_x. Every molecule of velocity v within the slab v_x Δt deep in front of an area A of wall strikes it within a time Δt.
:::

The molecule's momentum changes by m(v′ − v) = −2 m v_x x̂, with x̂ the unit vector along the normal. By the third law the wall receives the opposite, 2 m v_x x̂, at each strike. Let the gas hold n molecules per unit volume, and let the share of them with velocity in a small cell d³v about v be f(v) d³v, with ∫ f d³v = 1. A molecule of velocity v with v_x > 0 reaches the wall within a time Δt if it is within the distance v_x Δt of it, so the number that strike the area A in Δt is the number in a slab of volume A v_x Δt:

dN = n f(v) d³v A v_x Δt.  {#eq:strikes}

Each delivers 2 m v_x. The {{define:pressure}} is the momentum delivered to a wall per unit time per unit area; summed over every velocity that approaches the wall,

P = (1/(A Δt)) ∫_{v_x>0} 2 m v_x dN = 2 n m ∫_{v_x>0} v_x² f(v) d³v.  {#eq:pressure-integral}

The integral is over half of velocity space, the half that approaches the wall. In equilibrium the gas has no preferred direction, so f(v) depends on |v| alone and in particular f(v_x, v_y, v_z) = f(−v_x, v_y, v_z). The integral over the approaching half is then half the integral over all velocities, ∫_{v_x>0} v_x² f d³v = ½ ⟨v_x²⟩, and

P = n m ⟨v_x²⟩,  {#eq:pressure-normal}

with ⟨v_x²⟩ the mean of v_x² over every molecule. No direction is special, so ⟨v_x²⟩ = ⟨v_y²⟩ = ⟨v_z²⟩ = ⟨v²⟩/3, where v² = v · v = v_x² + v_y² + v_z². Hence

P = ⅓ n m ⟨v²⟩ = ⅔ n ⟨½ m v²⟩.  {#eq:pressure}

The pressure is two thirds of the kinetic energy of the molecules' motion per unit volume. Nothing in the derivation used a particular distribution: {{ref:eq:pressure}} holds for any f that depends on the speed alone. Nor does it need the molecules to fly straight from wall to wall. Maxwell noted in 1860 that "the effect in producing pressure will be the same if the particles strike against each other; so that the straight line described may be very short",[@maxwell1890papers, 1:377] since a collision between two molecules keeps their total momentum, and the flow of momentum toward the wall is carried on by the molecule struck.

In a plane, the representation of most of this chapter's runs, a wall is a line, and the pressure is a force per unit length, in newtons per metre. The derivation runs as before with d²v for d³v, n the number per unit area, and ⟨v_x²⟩ = ⟨v²⟩/2:

P = ½ n m ⟨v²⟩ = n ⟨½ m v²⟩  (a plane, d = 2).  {#eq:pressure-plane}

For d axes, P = (2/d) n ⟨½ m v²⟩.

Rudolf Clausius{{index:Clausius, Rudolf}} gave {{ref:eq:pressure}} in 1857, deriving it, as above, from strikes at every angle. He wrote it, for a vessel of volume v holding n molecules of mass m, each with a speed u chosen so that the whole gives the same vis viva as the actual speeds:[@clausius1857, 122–123] {{chronology:clausius1857}}

> p v = m n u² / 3.

Term by term, his v is the volume V, his n is the number of molecules N, and his u² is the mean square speed ⟨v²⟩; his equation is {{ref:eq:pressure}} multiplied by V. He added that the same formula follows if, with August Krönig{{index:Krönig, August}}, one supposes a third of the molecules to move along each axis, "nevertheless I preferred deducing the formula for the pressure without using this simplifying hypothesis".[@clausius1857, 123]

::: example clausius-speed Clausius's speed of the molecules of air
Clausius used {{ref:eq:pressure}} to find how fast the molecules of air move at the temperature of melting ice. He took the pressure of one atmosphere as 10 333 kilograms-weight on the square metre, the acceleration of gravity as 9.80896 m/s², and Regnault's volume of one kilogram of air at 0 °C and that pressure, 0.7733 m³. The question is the speed u.

The strategy is to write {{ref:eq:pressure}} with the mass of the gas, M = N m, in place of N m: P V = ⅓ M u², so u = √(3 P V/M), and V/M is the volume of a kilogram.

The pressure in newtons on the square metre is 10 333 × 9.80896 = 101 356 N/m². Then u² = 3 × 101 356 × 0.7733 = 235 136 m²/s², and u = 484.9 m/s. Clausius printed 485 m/s for air, and 461 m/s for oxygen and 492 m/s for nitrogen, scaling by the square root of each gas's density relative to air's.[@clausius1857, 123–124]

The result signifies that the molecules of the air move a little faster than sound, which crosses air at 0 °C at about 332 m/s. The two speeds are related, since a disturbance in a gas is carried by the molecules themselves; {{ref:ch:14}} gives Newton's and Laplace's accounts of the speed of sound, and the ratio of the two, √(γ/3), with γ = 1.4 for air, is 0.68, so a speed of sound of 332 m/s implies u = 485 m/s.
:::

::: sim
A wall of the gas returns each disc with its normal component reversed and books 2 m v_n to its impulse (A12.2); `HardDiscGas.pressure` in `engine/tier12_thermodynamics/gas.py` gives the impulse per unit time and length over a window, and `gas_readings.pressure` the mean over the walls with its standard error. The discs' centres stay a radius from each wall, so the area the centres reach, (L − σ)², is the V of the law (A12.33). [The ideal gas law as a dilute limit](preset:IDEAL_GAS_LAW), run to 3 ns, reads for 100 argon-like discs at 273.15 K in a square 42.6 nm across P = (2.1369 ± 0.0389) × 10⁻⁴ N/m, beside N k T/V = 2.1117 × 10⁻⁴ N/m.
:::

## Temperature as mean kinetic energy {#sec:temperature}

The experiments of the eighteenth and nineteenth centuries found that the product P V of a dilute gas grows in proportion to its temperature measured on a gas thermometer from absolute zero, and in proportion to the amount of gas. Clausius wrote it "according to Mariotte's and Gay-Lussac's laws, p v = T . const., where T is the absolute temperature".[@clausius1857, 123] With the amount counted in molecules, the constant is N k:

P V = N k T,  {#eq:ideal}

the {{define:ideal gas law}}, with k = 1.380649 × 10⁻²³ J/K, Boltzmann's constant, exact in the SI since 2019.[@bipm2019si] Set beside {{ref:eq:pressure}} multiplied by V, P V = ⅔ N ⟨½ m v²⟩, it gives

⟨½ m v²⟩ = (3/2) k T.  {#eq:temperature}

The mean kinetic energy of a molecule's motion is proportional to the absolute temperature, and the constant of proportion is the same for every gas. Clausius drew this conclusion from his p v = m n u²/3: "the vis viva of the translatory motion is proportional to the absolute temperature".[@clausius1857, 123] Each axis holds a third of it, ⟨½ m v_x²⟩ = ½ k T, and in a plane each of the two axes holds the same, so that ⟨½ m v²⟩ = k T there. The {{define:temperature}} of a gas in equilibrium is thus measured by the mean kinetic energy of its molecules, ½ k T for each quadratic term in a molecule's energy.

The identification is a definition and a discovery at once. It defines a kinetic temperature by {{ref:eq:temperature}}, and it discovers that this temperature is the one the gas thermometer reads, because the gas thermometer reads P V. Bernoulli proposed that thermometer in 1738: heat "does not seem to be incongruous, if generally a proportional of its density be set up to be a proportional of its elasticity", and he sealed a barometer to make an air thermometer whose mercury column measures the heat.[@bernoulli1738hydrodynamica, sect. X, §§8–9, pp. 394–395] In modern terms, at a fixed density the pressure of a dilute gas is proportional to T, and the zero of T is the temperature at which the pressure would vanish.

The square in {{ref:eq:temperature}} was once missed. John Herapath, in the account John James Waterston gave of him in 1858, "unfortunately assumed heat or temperature to be represented by the simple ratio of the velocity", where Waterston put its square, and so "was baffled in his attempts to reconcile his theory with observation".[Waterston (1858), as quoted by Rayleigh in @waterston1892, 1–2] {{chronology:herapath1821}} Waterston's own memoir, received by the Royal Society in December 1845, made temperature proportional to the vis viva, and his short account in the British Association's Report for 1851 stated the law of the equality of the kinetic energies of different molecules at the same temperature; the Society printed only an abstract of the memoir, and Lord Rayleigh{{index:Rayleigh, Lord}} found it in the archives and published it in 1892, judging that its omission "probably retarded the development of the subject by ten or fifteen years".[@waterston1892, 1–2] {{chronology:waterston1845}}

::: example argon-speeds The speeds of argon at the melting point of ice
An argon atom has the mass m = 6.6335 × 10⁻²⁶ kg. The question is the root-mean-square speed of argon atoms at 273.15 K, in space and in a plane, and what that speed is.

The strategy is {{ref:eq:temperature}}: ⟨v²⟩ = 3 k T/m in space, and from ⟨½ m v²⟩ = k T, ⟨v²⟩ = 2 k T/m in a plane.

The thermal energy k T at 273.15 K is 1.380649 × 10⁻²³ × 273.15 = 3.7712 × 10⁻²¹ J. In space, √⟨v²⟩ = √(3 × 3.7712 × 10⁻²¹/6.6335 × 10⁻²⁶) = 412.98 m/s. In a plane, √⟨v²⟩ = √(2 × 3.7712 × 10⁻²¹/6.6335 × 10⁻²⁶) = 337.20 m/s.

The result signifies two things. The root-mean-square speed is the speed whose kinetic energy is the mean, and no single atom need move at it; the speeds are spread, and {{ref:sec:maxwell}} finds by what law. And the number of axes changes the speed at a given temperature, since each axis holds ½ k T: argon discs in a plane at 273.15 K move more slowly, by √(2/3), than argon atoms in space.
:::

::: sim
`gas_readings.temperature` reads T = 2E/(d N k) from the gas's kinetic energy E, d the number of axes (A12.1), with k the SI's exact constant (A12.11); in an isolated gas the energy is kept by every collision, so the temperature stays proven when every place is lost. The kelvin is a fifth base dimension of the arithmetic. [One speed becomes a spread of speeds](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED) starts 400 argon discs at 337.198 m/s, the speed whose energy in a plane is k T at 273.15 K, and reads T = 273.15 K proven, the energy drifting by 4.7 × 10⁻¹⁵ of itself over 0.3 ns.
:::

## The ideal gas law emerging from a gas of hard discs {#sec:emerging}

{{ref:eq:ideal}} is a law of gases whose molecules are small and far apart. To see it emerge, and to see where it fails, we can follow a model gas exactly: N hard discs, each of diameter σ and mass m, in a square box with smooth walls. Between meetings a disc flies straight, x(t) = x₀ + (t − t₀) v; two discs meet when their centres are σ apart; at a meeting they exchange momentum along their line of centres as an elastic collision does ({{ref:ch:6}}).

Such a gas has no forces between meetings, and its meetings are instantaneous. A method that advanced every disc by a fixed step dt would let two discs pass through each other within a step, or overlap at its end, by up to |Δv| dt; with argon's speeds of 400 m/s and a step of 1 ps, that is 0.4 nm, more than the diameter of 0.34 nm. The gas is therefore advanced from one event to the next: from each meeting or strike on a wall to the next one, computed exactly. Write Δx and Δv for the second disc's place and velocity less the first's at one moment. The discs meet when |Δx + t Δv|² = σ², a quadratic in t,

|Δv|² t² + 2 b t + c = 0,  b = Δx · Δv,  c = |Δx|² − σ²,  {#eq:meeting}

and they meet only if they are closing, b < 0, and the discriminant D = b² − |Δv|² c is positive. The earlier root, (−b − √D)/|Δv|², subtracts two nearly equal numbers when the discs are a hair's breadth apart, and loses its digits. Multiplying above and below by (−b + √D) gives the same root as

t = c/(−b + √D),  {#eq:meeting-time}

a quotient of a positive c by a sum of two positive numbers, which keeps them. Two argon discs 10 nm apart, closing head on at 600 m/s, meet when 10 − 0.34 = 9.66 nm has closed, at t = 9.66 × 10⁻⁹/600 = 16.1 ps. Each event is exact in this sense: its time is the root of {{ref:eq:meeting}}, computed to the precision of the arithmetic, and nothing is truncated.

Three representations of the gas must be told apart. A single trajectory is one disc's path, a sequence of straight segments joined at its meetings, determined by the starting state; it is chaotic: two discs that meet at an angle changed by δ leave in directions changed by about 2δ divided by the cosine of the angle of impact, and the change grows over the free flight to the next meeting, so a small change in the start is multiplied at each meeting. A distribution is a function such as f(v), the share of discs per unit cell of velocity, which a theory predicts. A histogram of a run is a count of the discs whose velocities fall into bins at chosen moments, a finite sample of that distribution, each count carrying its counting error √n. The laws of this chapter are laws of distributions; a run tests them through histograms and the means taken over them; and the pressure, which sums momentum over many strikes, is a mean of the second kind.

Hard discs that meet push each other apart, and the walls receive the extra. The pressure then exceeds N k T/V. Its ratio to the ideal law is the {{define:compressibility factor}},

Z = P V/(N k T),  {#eq:z}

1 for the ideal gas. For hard discs the excess is first order in the share of the box the discs cover, the {{define:packing fraction}} η = N π (σ/2)²/V. Two discs exclude each other's centres from a disc of radius σ, an area π σ²; shared between the pair, each disc removes π σ²/2 = 2 × π (σ/2)² from the room the others have, twice its own area. A gas whose free room is V − 2 N π (σ/2)² = V (1 − 2η) has, to first order, the pressure N k T/(V (1 − 2η)), so

Z = 1 + 2η + O(η²)  (hard discs);  Z = 1 + 4η + O(η²)  (hard spheres).  {#eq:z-virial}

In space a sphere excludes a ball of radius σ, (4/3) π σ³, and half of it is four times the sphere's own volume. Beyond the first order, Henderson's closed form for discs, Z = (1 + η²/8)/(1 − η)², is an estimate of the series' sum whose error is below 0.2 per cent up to η = 0.43.

::: figure z
{{svg:ch21.z_against_packing}}
The compressibility factor Z = PV/NkT read from the walls of three gases of 100 argon-like discs at 273.15 K over 2.8 ns, each with its standard error, beside the ideal gas's Z = 1, the first correction 1 + 2η and Henderson's estimate. At η = 0.0051 the run is 1.012 ± 0.018, where the ideal law and the discs' law both agree; at η = 0.0524 it is 1.109 ± 0.006, 19σ above the ideal law and within 1σ of Henderson's.
:::

{{ref:fig:z}} shows the law emerging. At the lowest packing, 0.0051, the walls read Z = 1.0120 ± 0.0184, which agrees with the ideal 1 and with Henderson's 1.0102 alike: at this density and over this run, {{ref:eq:ideal}} holds within 1.8 per cent at one standard error. At η = 0.0207 the run reads 1.0410 ± 0.0085, 4.8 standard errors above 1, in tension with the ideal law, and in agreement with Henderson's 1.0427. At η = 0.0524 it reads 1.1091 ± 0.0056, which disagrees with the ideal law at 19σ and agrees with Henderson's 1.1141 within 0.9σ. The ideal gas law is the limit of the hard discs' law as η → 0, and the run gives its range: within the counting error of a run of 100 discs over 3 ns, the ideal law holds below a packing near 0.01, and fails, statistically, above 0.03.

The momentum the discs pass to one another at their meetings can be counted directly, and gives the same Z. Over a time τ, each meeting along a line of centres of length σ with impulse J adds σ |J| to a sum, and the virial theorem gives

P V = N k T + Σ σ |J|/(d τ),  {#eq:virial}

d the number of axes. The run's three virial Z are 1.0101, 1.0412 and 1.0079 at η = 0.0051, 0.0207 and 0.0524, each within the walls' standard error of the walls' Z. The two counts are separate, one from the strikes on the walls and one from the meetings in the gas, and their agreement run by run is the check that each is right.

::: sim
`HardDiscGas` in `engine/tier12_thermodynamics/gas.py` keeps every disc's next event in a heap, earliest first, and finds neighbours in a grid of cells at least a diameter wide (A12.14); `meeting.py` solves {{ref:eq:meeting-time}} with ranges and decides "meets" or "misses" only where the ranges decide it (A12.3, A12.4). The ranges grow about 28-fold a meeting at η = 0.02, so a place stays proven for some ten meetings; from its first undecided event a disc runs on in binary64, counted as lost (A12.5, A12.27), while the energy, kept by every event, keeps the temperature proven. `equations_of_state.hard_disc_z` is Henderson's estimate (A12.19), and `diagnostics.virial_pressure` the virial sum. `python tools/run_preset.py IDEAL_GAS_LAW` prints the three gases: 35 486, 15 457 and 5095 events in 3 ns.
:::

### Discs crowd the walls

At η = 0.40 the walls' Z falls short of Henderson's by far more than its error: [Discs crowd the walls of a dense gas](preset:CROWDED_WALLS) reads Z = 2.904 ± 0.016 for 100 discs on N/V, where Henderson gives 3.585 at that packing. The walls are the cause. A disc beside a wall has no neighbours on the wall's side, so its neighbours strike it from the other side more often, and the density next to the wall rises above the middle's. To first order in the density, the wall holds an excess of (2/3) ρ² σ³ discs per unit length, ρ the number per unit area, and the middle of a square box whose centres reach a side L′ is thinner than N/V by the share

s = (32/3π) η σ/L′,  {#eq:wall-share}

of order the walls' length against the box's area, 1/√N. With 100 discs at η = 0.40 the first order gives s = 0.12 and a count of the middle gives 0.089; the middle's packing is 0.4303 ± 0.0036, and the pressure over the middle's density, P/(ρ k T) = 3.137 ± 0.070, agrees with Henderson's 3.152 there. With 400 discs the middle holds 0.4126 ± 0.0015 and P/(ρ k T) = 2.986 ± 0.032 beside Henderson's 2.960. A gas in a box has walls, and the law of the bulk is read in the bulk.

::: sim
`equations_of_state.wall_excess_share` is {{ref:eq:wall-share}} and `reach_z` the Z it predicts on N/V, its whole effect joined to the standard error as the comparison's range (A12.35); with snapshots, `gas_readings.pressure` counts the centres more than four diameters from every wall and block-averages the count (A12.6). `python tools/run_preset.py CROWDED_WALLS` gives the numbers above in 71 s.
:::

## Boyle's law against his own table {#sec:boyle-test}

The hard discs make {{ref:eq:boyle}} a limit with a range, and Boyle's table can now be set beside it in standard uncertainties. The comparison has three parts, and each is labelled statistical.

The scatter. The table's σ of 0.357 per cent a row was estimated from the residuals about {{ref:eq:boyle}}. By construction, then, the rows agree with {{ref:eq:boyle}} on average, and the size of the residuals tests nothing about it.

The pattern. The residuals are a trend: 6 runs of one sign where independent errors give 13.3 ± 2.4, a departure of 3.0 standard deviations. Read as a test of the hypothesis that Boyle's readings scatter randomly about a reciprocal proportion, the table puts it in tension, between 3σ and 5σ. The systematic part peaks at 0.9 per cent. Whether it is the air or the apparatus, the table cannot say: a gas whose law departed from Boyle's as hard spheres do, by Z = 1 + 4η, would depart monotonically, the pressure rising faster than 1/V as V shrinks, while Boyle's residuals rise and then fall.

A different model. The discs of [Boyle's air halved and quartered](preset:BOYLES_J_TUBE) follow Z(η_A)/A, with the packing η_A of each row; set beside the five rows the preset runs, with the one constant fitted to the whole table, they lie 0.77, 2.28, 0.79, 1.44 and 1.63σ from Boyle's readings. Every row agrees. A model whose departures from {{ref:eq:boyle}} are 1.2 per cent across the table is also allowed by the table at 3σ: Boyle's readings could not have told a gas of hard discs at those packings from an ideal gas.

## The Maxwell–Boltzmann distribution {#sec:maxwell}

The pressure and the temperature need only the mean square of the speed. James Clerk Maxwell{{index:Maxwell, James Clerk}} asked in 1860 for the whole spread. His fourth proposition reads:

> Prop. IV. To find the average number of particles whose velocities lie between given limits, after a great number of collisions among a great number of equal particles.[@maxwell1890papers, 1:380; first printed in @maxwell1860] {{chronology:maxwell1860}}

His argument has two premises. First, the three components of a velocity are independent: "the existence of the velocity x does not in any way affect that of the velocities y or z, since these are all at right angles to each other and independent", so the share of particles with components in dx dy dz is f(x) f(y) f(z) dx dy dz, with one function f for each axis. Second, "the directions of the coordinates are perfectly arbitrary, and therefore this number must depend on the distance from the origin alone".[@maxwell1890papers, 1:380–381] Maxwell's x, y, z are the components of a particle's velocity, the modern v_x, v_y, v_z, and his "distance from the origin" is the speed.

We now derive the distribution from the two premises. They say

f(v_x) f(v_y) f(v_z) = φ(v_x² + v_y² + v_z²)  {#eq:maxwell-functional}

for some function φ. Set v_y = v_z = 0: f(v_x) f(0)² = φ(v_x²), so φ(u) = f(0)² f(√u). Take logarithms, and write g(u) = ln(f(√u)/f(0)). The equation becomes g(v_x²) + g(v_y²) + g(v_z²) = g(v_x² + v_y² + v_z²), Cauchy's equation for g on the non-negative numbers: g(u + w) = g(u) + g(w). Its continuous solutions are g(u) = A u. Repeated addition gives g(k u) = k g(u) for every whole k, so g(u/k) = g(u)/k and g(r u) = r g(u) for every positive rational r; with A = g(1), g(r) = A r on the rationals, and continuity carries it to every real u ≥ 0. Hence

f(v_x) = C e^{A v_x²}.  {#eq:maxwell-f}

If A were positive the number of particles would grow without bound with the speed; Maxwell made A negative, A = −1/α², and found the whole number finite.[@maxwell1890papers, 1:381] The integral ∫_{−∞}^{∞} e^{−x²/α²} dx = α√π fixes C = 1/(α√π). Maxwell's first two conclusions follow. The share of particles whose velocity along one axis lies between v_x and v_x + dv_x is

f(v_x) dv_x = (1/(α√π)) e^{−v_x²/α²} dv_x,  {#eq:maxwell-component}

and the share whose speed lies between v and v + dv is the product f(v_x) f(v_y) f(v_z) integrated over the spherical shell of radius v and thickness dv, whose volume is 4π v² dv:

F(v) dv = (4/(α³√π)) v² e^{−v²/α²} dv.  {#eq:maxwell-speed}

Maxwell's third and fourth conclusions are the mean speed and the mean square, ⟨v⟩ = 2α/√π and ⟨v²⟩ = (3/2) α².[@maxwell1890papers, 1:381] The second, set beside {{ref:eq:temperature}}, (3/2) α² = 3 k T/m, identifies Maxwell's α as α = √(2 k T/m), the most probable speed, where F has its peak. Written in the modern form, the {{define:Maxwell–Boltzmann distribution}} of speeds in space is

F(v) = 4π (m/(2π k T))^{3/2} v² e^{−m v²/(2 k T)},  {#eq:mb}

and in a plane, where the shell is a ring of circumference 2π v,

F(v) = (m v/(k T)) e^{−m v²/(2 k T)}.  {#eq:mb-plane}

Maxwell noticed that "the velocities are distributed among the particles according to the same law as the errors are distributed among the observations in the theory of the 'method of least squares'".[@maxwell1890papers, 1:382] Each component is distributed normally, with mean zero and standard deviation √(k T/m).

What the modern form changes is the ground of the premises. Maxwell's first premise, the independence of the components, is an assumption about the spread itself; the collisions that make the spread tie the components of two molecules' velocities together, since each keeps the pair's energy. The modern ground is the collisions themselves. In equilibrium, the rate at which collisions take pairs of velocities (v₁, v₂) to (v₁′, v₂′) must equal the rate of the reverse, which requires f(v₁) f(v₂) = f(v₁′) f(v₂′) for every collision. Then ln f is a quantity that every collision keeps in sum, and the quantities a collision of two equal bodies keeps are the number, the momentum and the energy, so ln f = a + b · v + c |v|²: a Maxwellian, moving with the gas's velocity −b/(2c). Ludwig Boltzmann{{index:Boltzmann, Ludwig}} showed in 1872 that the collisions carry a gas "whatever the initial state" toward this distribution.[@uffink2024boltzmann, §3.1] {{chronology:boltzmann1872}}

::: example argon-mb Maxwell's four conclusions for argon at 273.15 K
The question is what Maxwell's α, mean speed and root-mean-square speed are for argon at 273.15 K in space, and what share of the atoms move faster than twice the most probable speed.

The strategy is to use α = √(2 k T/m) and Maxwell's conclusions (3) and (4), and for the share to integrate {{ref:eq:maxwell-speed}} above 2α.

With k T = 3.7712 × 10⁻²¹ J and m = 6.6335 × 10⁻²⁶ kg, α = √(2 × 3.7712 × 10⁻²¹/6.6335 × 10⁻²⁶) = 337.20 m/s; the mean speed is 2α/√π = 380.49 m/s; the root-mean-square speed is α √(3/2) = 412.98 m/s. Substituting u = v/α, the share above 2α is (4/√π) ∫₂^∞ u² e^{−u²} du. Integrating by parts, with u e^{−u²} = −½ d(e^{−u²})/du, ∫_a^∞ u² e^{−u²} du = ½ a e^{−a²} + ½ ∫_a^∞ e^{−u²} du, and the last integral is (√π/2) erfc(a), erfc(a) = (2/√π) ∫_a^∞ e^{−u²} du being the complementary error function, tabulated and computed by series. The share is (2a/√π) e^{−a²} + erfc(a) at a = 2: 0.04133 + 0.00468 = 0.0460.

The result signifies that the three speeds stand in fixed ratios, 1 : 1.128 : 1.225, for every gas at every temperature, and that the tail is thin: 4.6 per cent of the atoms move faster than 674 m/s, and the share above 3α is 0.04 per cent.
:::

### One speed becomes a spread

A gas of hard discs can be started far from {{ref:eq:mb-plane}}, every disc at the same speed in a random direction, and run. Each meeting keeps the momentum and the energy of the pair and shares the energy anew between them. If every arrangement of N discs with the same total kinetic energy E is equally likely, the share of one disc's speeds below V is that of a slice of a sphere in the space of all 2N velocity components, which in a plane is

P(v < V) = 1 − (1 − m V²/(2E))^{N−1}.  {#eq:shell}

As N grows with E/N = k T fixed, (1 − m V²/(2 N k T))^{N−1} → e^{−m V²/(2 k T)}, and {{ref:eq:shell}} tends to the cumulative of {{ref:eq:mb-plane}}, 1 − e^{−m V²/(2 k T)}.

::: figure one-speed
{{svg:ch21.one_speed}}
400 argon discs at 273.15 K, every one started at 337.198 m/s, after 0.3 ns, some 20 meetings each: the speeds of five snapshots 48 ps apart, 2000 in all, in bins of 50 m/s with √n bars, beside Maxwell and Boltzmann's distribution in a plane. The χ² test over 21 bins of equal expected share gives 22.72 at 20 degrees of freedom against Maxwell and Boltzmann and 22.98 against the shell of fixed energy, both agreeing.
:::

The test is the χ² test. The speeds are sorted into 21 bins, each of which the predicted distribution expects to hold the same share, so that each expects e = 2000/21 = 95.2 speeds. If the prediction is right and the speeds independent, the count n_i in a bin scatters about e with the variance e (1 − 1/21) ≈ e, as a count of rare successes in many trials does, and for e near 95 its scatter is close to normal. Each term z_i² = (n_i − e)²/e is then the square of a variable with mean 0 and variance near 1, so its mean is near 1; and since a normal z has ⟨z⁴⟩ = 3, the variance of z_i² is 3 − 1 = 2. The counts are tied by Σ n_i = 2000, which removes one independent term: the sum χ² = Σ (n_i − e)²/e over the bins has 21 − 1 = 20 degrees of freedom, the mean 20 and the standard deviation √(2 × 20) = 6.3, and its distribution, the χ² distribution, gives the chance of any larger value. The run gives 22.72 against {{ref:eq:mb-plane}} and 22.98 against {{ref:eq:shell}}: the chance of a χ² so large or larger is 0.30 and 0.29, and both agree. With N = 400 the two predictions differ by less than the run can see. The start, a spike at 337.198 m/s, would give a χ² of thousands.

::: sim
`distributions.maxwell_boltzmann` and `shell_marginal` in `engine/tier12_thermodynamics/distributions.py` are the cumulatives of {{ref:eq:mb-plane}} and {{ref:eq:shell}} (A12.9); `speed_test` sorts the speeds into bins of equal expected share and returns χ² and its tail, with an odd number of bins so the tail has a closed form (A12.8); the verdict is statistical (A12.7). The snapshots are 48 ps apart, about three meetings a disc, so that successive speeds of one disc are nearly independent. [One speed becomes a spread of speeds](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED) runs to 1 ns and reads, from 10 000 speeds, χ² = 30.54 at 20 degrees against Maxwell and Boltzmann (tail 0.062) and 31.68 against the shell (tail 0.047): both agree; the figure stops it at 0.3 ns.
:::

## Maxwell and Boltzmann against Miller and Kusch {#sec:beam}

A direct test lets atoms out of an oven through a slit into a vacuum and sorts them by speed. R. C. Miller{{index:Miller, R. C.}} and P. Kusch{{index:Kusch, P.}} published in 1955 the velocity distributions of potassium and thallium beams measured behind a selector of helical slots cut in a rotating cylinder, which lets through only the atoms that cross it in the time the slots turn by their pitch.[@millerkusch1955; @llanos2013, fig. 6] {{chronology:millerkusch1955}} {{experiment:millerkusch1955-thallium}} The paper itself could not be read for this chapter; its thallium figure is read from a scan reproduced in a later paper, and the points below are digitised from it.

A beam weights the speeds twice. The first weight is the slit's. By {{ref:eq:strikes}}, the number of atoms of velocity v that cross an area a of the oven's wall in a time Δt is n f(v) d³v a v_x Δt: an atom crosses in proportion to the component of its velocity toward the slit, so the fast ones leave more often than their share inside. The atoms that reach the detector fly within a small solid angle about the slit's normal, so v_x ≈ v and d³v = v² dv dΩ, and the rate of atoms in the beam with speed in dv is proportional to

v × v² e^{−m v²/(2 k T)} dv = v³ e^{−m v²/(2 k T)} dv.  {#eq:flux}

This holds for an oven whose slit is narrower than the mean free path, so that an atom crosses it without meeting another on its way out; a wider opening lets the atoms collide as they leave, and makes a jet. The second weight is the selector's. A helical slot of fixed width passes atoms whose speed lies within a window about the speed v it is set for, and that window is a fixed share of v, Δv ∝ v. The count behind the selector at a setting v is the beam's density times the window, so it carries a further factor of v:

I(v) ∝ v⁴ e^{−m v²/(2 k T)}.  {#eq:beam}

The peak of {{ref:eq:beam}} is at v_m = √(4 k T/m), where d/dv (4 ln v − m v²/(2 k T)) = 0. In units of v_m, V = v/v_m, the temperature leaves the formula: m v²/(2 k T) = 2V², and the curve scaled to 20 at its peak is

I(V) = 20 V⁴ e^{2(1 − V²)};  {#eq:beam-reduced}

without the selector's factor the peak of {{ref:eq:flux}} is at √(3 k T/m), and the curve is 20 V³ e^{(3/2)(1 − V²)}.

::: figure beam
{{svg:ch21.miller_kusch}}
Miller and Kusch's thallium beam, runs 99 (filled) and 97 (rings), intensity against the reduced velocity V, read from a scan of their figure, each point with its σ: the scatter of the 51 points about a smooth curve with the reading error added, 0.21 to 0.32. The curve of a slit and a selector, 20 V⁴ e^(2(1 − V²)), passes within 3σ of every point (rms difference 0.30, 1.5 per cent of the peak); the curve of a slit alone, 20 V³ e^(3(1 − V²)/2), lies beyond 3σ of 35 of them (rms 1.52).
:::

{{ref:fig:beam}} sets the measured beam beside the two curves. The figure gives the intensity against a reduced velocity whose maximum sits at V = 1, scaled to 20 there; here V is read as the speed in units of the speed at the maximum, so each curve is placed with its own peak at V = 1 and the comparison tests the shape alone. The oven's temperature, which sets v_m in metres per second, is left untested. The figure carries no error bars in the copy read, so each point's σ is the scatter of all 51 about a smooth curve, a polynomial of degree 6 in V − 1 with 44 degrees of freedom, s = 0.198, with the reading error of the scan added in quadrature: the error of digitising, at most 0.010 in V and 0.10 in intensity, three pixels of the scan, read as a rectangular distribution with σ = a/√3. A σ found from scatter tests no model fitted to the same points, and the smooth curve is no theory of the beam, so the beam's two curves can be tested against it.

The verdict is statistical. Of the 51 points, none lies beyond 3σ of the v⁴ curve, and the root-mean-square difference is 0.30, 1.5 per cent of the peak. Of the same points, 35 lie beyond 3σ of the v³ curve, the worst at V = 0.484 of run 99 at 8.38σ: a slit alone, without the selector's window, disagrees with the beam. Seven points of run 99 spanning the curve, at V = 0.484, 0.619, 0.823, 1.226, 1.411, 1.613 and 1.781, lie 0.79, 0.37, 0.06, 2.03, 1.00, 0.59 and 0.78σ from the v⁴ curve.

The agreement is close and not exact. The 20 points below V = 0.9 lie on average 0.26 under the v⁴ curve, and the 21 above V = 1.2 lie 0.27 over it. Miller and Kusch said so of their own figure: "the largest discrepancies occur on the high velocity side of the maximum, where there is a small excess of atoms in the experimental distribution"; the points could be matched to the curve on the fast side instead, and "the experimental distribution would then appear to be deficient of atoms on the low velocity side".[Miller and Kusch (1955), as quoted in @llanos2013] Their own account of the cause is in the paper unread here.

::: figure speeds
{{applet:ch21.speeds}}
Interactive. The densities of speeds in a gas (pink), in the flux through a slit (blue, one more power of v) and behind a selector whose window grows as v (amber, two more), each normalised, for argon or thallium at a chosen temperature, on three axes or two. Moving the temperature stretches all three curves along the speed axis by √T and leaves their shapes; changing the number of axes moves each peak by one power of v. The curves are closed forms drawn on plain numbers, with no ranges; no number here is a run's.
:::

::: sim
`distributions.effusion_density` gives the beam's density, with the selector's factor as an option (A12.40), and `distributions.knudsen` refuses an opening as wide as the free path (A12.39). The dataset MILLER_KUSCH, `simulation/datasets/miller_kusch.py`, holds the 51 digitised points with their σ. [Thallium atoms through a slit, beside Miller and Kusch](preset:MILLER_KUSCH_1955) runs 400 thallium atoms at 870 K, a temperature chosen, in an oven 20.2 nm across with a slit 4 nm wide in a free path of 38.1 nm: by 2 ns the 271 atoms that left agree with the flux {{ref:eq:flux}} (χ² = 21.29 at 10 degrees, tail 0.019) and disagree with the spread inside (χ² = 76.09, tail 3 × 10⁻¹²), the flux's peak at 325.9 m/s; its evidence rows are the seven points above.
:::

## Departures: the size of the molecules {#sec:departures}

Bernoulli did not leave his molecules points. In the same §4 he gave them a diameter d, with a mean distance D between their centres in the uncompressed air. His second cause, the strikes coming more often, goes as the inverse of the mean distance between the surfaces, D − d, which in the air compressed to the share s becomes D ∛s − d. Writing m for the share of the volume at which the lid, loaded with an immense weight, packs the particles until they touch, so that D : d = 1 : ∛m, he found the weight that holds the air at the share s:[@bernoulli1738hydrodynamica, sect. X, §4, p. 392]

π = (1 − ∛m)/(s − ∛(m s²)) × P.  {#eq:bernoulli}

For m = 0, π = P/s, Boyle's law. Bernoulli judged m "an exceedingly small number" in air, and wrote that he had tested the rule in rarefied air but had "not examined the rule well enough in air of greater density", where the size of the particles would show.[@bernoulli1738hydrodynamica, sect. X, §§5–6, pp. 392–393]

Mapped term by term, Bernoulli's π/P is the ratio of pressures at the shares s and 1 of the volume; his m is the packed volume over the starting volume, so that the packing fraction at the start is proportional to m; and his correction factor, s π/P = (1 − ∛m)/(1 − ∛(m/s)), is a compressibility factor relative to the start. What carries over is the cause: the molecules' size removes room and shortens the flight between strikes, so the pressure rises faster than 1/V. What was reinterpreted is the order of the correction. Bernoulli's factor departs from 1 at first order in ∛m, the ratio of a diameter to a spacing, because he shortened the free flight along one line; {{ref:eq:z-virial}} departs at first order in η itself, the ratio of the molecules' volume to the room, because a sphere excludes a ball from the centres of the others in every direction. At m = 0.001 and s = 1/4, Bernoulli's factor is 1.070, while hard spheres packed from the start at η₀ = 0.74 m, the densest packing of equal spheres times m, give 1 + 4 × 0.74 × 0.001 × (4 − 1) = 1.009.

The {{define:mean free path}}, the mean distance a molecule flies between meetings, measures the same crowding from the side of the motion. A molecule of diameter σ moving through others sweeps a cylinder of cross-section π σ² in which any centre would be struck; with every other molecule at rest the mean flight would be 1/(n π σ²), and with them moving with the same Maxwellian spread the relative speed is √2 times larger on average, so

λ = 1/(√2 n π σ²)  (space);  λ = 1/(√2 n σ)  (a plane).  {#eq:free-path}

The ideal gas law needs σ ≪ λ, and the beam of {{ref:sec:beam}} needs a slit narrower than λ; in the oven of the thallium run λ = 38.1 nm, and the slit is 4 nm.

The hard discs add excluded room and nothing else: they have no attraction. A real molecule attracts its neighbours at distances of a few diameters, and the attraction pulls a molecule near the wall back into the gas, lowering the pressure. Johannes Diderik van der Waals{{index:van der Waals, Johannes Diderik}} joined both corrections in his thesis of 1873, unread here, in the equation of state that bears his name, written in modern form

(P + a N²/V²)(V − N b) = N k T,  {#eq:vdw}

with b the excluded volume per molecule, b = (2/3) π σ³ for spheres, four times a sphere's volume as in {{ref:eq:z-virial}}, and a measuring the attraction. To first order in the density, Z = 1 + (b − a/(k T)) N/V: at high temperature the excluded volume wins and Z > 1, as for the hard discs; at low temperature the attraction wins and Z < 1. Below a critical temperature {{ref:eq:vdw}} has a stretch where the pressure falls as the volume shrinks, and the gas divides into liquid and vapour. The hard discs of this chapter are its high-temperature limit, a = 0, the limit that the runs above measure.

::: example bernoulli-correction Bernoulli's correction and the hard spheres' at the same compression
The question is how much a gas of hard spheres departs from Boyle's law when squeezed to a quarter of its volume from a start at which the spheres fill a thousandth of the room, by Bernoulli's {{ref:eq:bernoulli}} and by the first order of {{ref:eq:z-virial}}.

The strategy is to fix one physical gas for both. Take η₀ = 0.001, so η = 0.004 at the quarter. In Bernoulli's terms, the packed volume is the volume at which η reaches the densest packing of equal spheres, η_max = 0.7405, so m = η₀/η_max = 0.00135.

By {{ref:eq:bernoulli}}, ∛m = 0.1105, and s π/P = (1 − 0.1105)/(1 − 0.1105 × 4^{1/3}) = 0.8895/0.8246 = 1.0787: Bernoulli's air at a quarter of its volume pushes 7.9 per cent harder than Boyle's law says. By {{ref:eq:z-virial}}, Z(0.004)/Z(0.001) = 1.016/1.004 = 1.0120: 1.2 per cent.

The result signifies that Bernoulli's correction, first order in the ratio of diameter to spacing, overstates the effect by a factor of six or seven at this density: the flight between strikes is shortened along a line, while the room available to a centre is reduced in volume. Boyle's 0.36 per cent would have shown either, and the table shows a wander of up to 0.9 per cent that neither has the shape of.
:::

::: sim
`kinetic.mean_free_path` is {{ref:eq:free-path}} in a plane or in space; `equations_of_state.second_virial_z` the first correction alone and `hard_sphere_z` Carnahan and Starling's estimate for spheres (A12.19). `van_der_waals.pressure` is {{ref:eq:vdw}} in reduced units, and [A van der Waals isotherm](preset:VAN_DER_WAALS_ISOTHERM) draws it below the critical temperature with Maxwell's equal areas.
:::

## What temperature and pressure establish {#sec:conclusion}

Boyle's table, read with the σ its own scatter gives, follows the reciprocal proportion to 0.36 per cent a row, with a wander of up to 0.9 per cent that is a trend at 3σ and whose cause the table does not show. Bernoulli explained the proportion by the strikes of moving particles on a lid, and Clausius made the account exact: the pressure is the momentum delivered to a wall per unit time and area, ⅓ n m ⟨v²⟩, for any distribution of velocities with no preferred direction. Set beside the gas laws, it makes the mean kinetic energy of a molecule (3/2) k T, so that temperature measures the motion of the molecules, ½ k T for each axis. A gas of hard discs followed from collision to collision reads Z = 1.012 ± 0.018 at a packing of 0.005, where P V = N k T holds, and 1.109 ± 0.006 at 0.052, where the discs' size shows as Henderson's law predicts; at 0.40 the walls hold extra discs, and the bulk follows Henderson's law at the bulk's density. Maxwell's distribution of speeds follows from the independence of the components and the equivalence of directions, and on firmer ground from the balance of collisions; a gas started at one speed reaches it within twenty meetings a disc, at χ² = 22.7 for 20 degrees of freedom; and Miller and Kusch's thallium beam follows it, weighted once by the slit and once by the selector, within 3σ at every one of 51 points, while the beam without the selector's weight fails at 35 of them.

The chapter has used one direction of time throughout without asking for it: collisions carry a single speed to Maxwell's spread, and no run gathers the spread back to a single speed, though each collision obeys laws that run as well backwards. What kind of law that tendency is, and why it points the way it does, is the question of {{ref:ch:22}}.

## Problems

::: problem pressure-direction conceptual
A wall of a box of gas is sometimes rough, returning each molecule in a random direction with the same speed. Explain why the pressure on a rough wall in equilibrium is the same as on a smooth one, though no single strike delivers 2 m v_x.
::: shows
In equilibrium the outgoing molecules have the same distribution as the incoming ones reversed, f(v) depending on |v| only; the momentum delivered is the incoming flux of momentum plus the outgoing, each n m ⟨v_x²⟩/2, whatever happens at a single strike.
:::

::: problem herapath conceptual
Herapath took temperature proportional to the speed of a molecule. Using {{ref:eq:pressure}}, explain what law of P, V and T his assumption gives for a dilute gas, and which observation it contradicts.
::: shows
With T ∝ v, P V ∝ ⟨v²⟩ ∝ T²; doubling the absolute temperature at fixed volume would quadruple the pressure, while the gas thermometer finds P ∝ T.
:::

::: problem boyle-runs conceptual
Boyle's residuals fall in 6 runs of one sign. Explain why a count of runs tests the hypothesis of random scatter about {{ref:eq:boyle}} while the size of the residuals does not, given that the σ was estimated from them.
::: shows
The σ is fitted to the residuals' size, so their size agrees by construction; the order of their signs is untouched by the fit, and a smooth departure makes long runs, fewer than random signs make.
:::

::: problem pressure-plane derivation
Derive {{ref:eq:pressure-plane}} for a gas in a plane, and from it and P A = N k T show that ⟨½ m v²⟩ = k T. Then show that for d axes P V = (2/d) N ⟨½ m v²⟩.
::: shows
The strikes on a length ℓ of wall in Δt: n f(v) d²v ℓ v_x Δt; the force per length 2 n m ∫_{v_x>0} v_x² f d²v = n m ⟨v_x²⟩; ⟨v_x²⟩ = ⟨v²⟩/2 by isotropy; for d axes ⟨v_x²⟩ = ⟨v²⟩/d.
:::

::: problem maxwell-moments derivation
From {{ref:eq:maxwell-speed}}, derive Maxwell's mean speed 2α/√π and mean square (3/2) α², and the most probable speed α.
::: shows
⟨v⟩ = (4/(α³√π)) ∫₀^∞ v³ e^{−v²/α²} dv = (4/(α³√π)) × α⁴/2; ⟨v²⟩ = (4/(α³√π)) × (3√π/8) α⁵; d/dv (v² e^{−v²/α²}) = 0 at v = α.
:::

::: problem flux-rate derivation
Show that the number of molecules striking unit area of a wall per unit time in a gas with the distribution {{ref:eq:mb}} is n ⟨v⟩/4, and evaluate it for argon at 273.15 K and 1 atm (101 325 Pa).
::: shows
∫_{v_x>0} v_x n f d³v = n ∫₀^∞ v F(v) dv ∫ cos θ dΩ/(4π) over the hemisphere, the angular factor 1/4; n = P/(kT) = 2.687 × 10²⁵ m⁻³, ⟨v⟩ = 380.5 m/s, rate 2.56 × 10²⁷ m⁻² s⁻¹.
:::

::: problem beam-peaks derivation
Find the most probable speed of the atoms inside an oven, in the flux through a slit, and behind a selector whose window grows as v, for d axes, and evaluate the three for thallium (m = 3.3938 × 10⁻²⁵ kg) at 870 K in space.
::: shows
The densities go as v^{d−1}, v^d and v^{d+1} times e^{−mv²/2kT}, with peaks √((d − 1)kT/m), √(d kT/m), √((d + 1)kT/m); 266.1, 325.9 and 376.3 m/s.
:::

::: problem air-free-path estimate
Estimate the mean free path of the molecules of air at 273 K and 1 atm, taking a molecular diameter of 0.37 nm, and the number of meetings a molecule has in a second. Compare the free path with the diameter, and say what that ratio implies for the ideal gas law.
::: shows
n = 2.69 × 10²⁵ m⁻³; λ = 1/(√2 n π σ²) ≈ 61 nm, about 165 diameters; at ⟨v⟩ ≈ 450 m/s some 7 × 10⁹ meetings a second; σ ≪ λ, η ≈ 7 × 10⁻⁴, and Z − 1 from size alone near 3 × 10⁻³.
:::

::: problem boyle-hard-spheres estimate
Suppose Boyle's air were a gas of hard spheres filling a share η₀ of its room at the start of his table. How large would η₀ have to be for the departure from {{ref:eq:boyle}} between 48 and 12 spaces, by the first order of {{ref:eq:z-virial}}, to equal three of the table's σ of 0.357 per cent?
::: shows
Z(4η₀)/Z(η₀) − 1 ≈ 12 η₀ = 0.0107, so η₀ ≈ 9 × 10⁻⁴; about the packing of air itself at one atmosphere, so a perfect table at Boyle's σ would sit at the edge of seeing the molecules' size.
:::

::: problem ideal-run computational
Run [The ideal gas law as a dilute limit](preset:IDEAL_GAS_LAW) with the discs halved in diameter, 0.17 nm, keeping the boxes. Predict each gas's Z from {{ref:eq:z-virial}} before the run, then compare in standard errors, and say whether the ideal law now holds in the middle box.
::: shows
η falls by 4 to 0.0013, 0.0052, 0.0131; Z − 1 ≈ 0.003, 0.010, 0.026; the meetings, and so the counting error of the virial part, change; a reading of Z with its error and a verdict against 1 and against Henderson for each box.
:::

::: problem speeds-chi computational
From the snapshots of [One speed becomes a spread of speeds](preset:MAXWELL_BOLTZMANN_FROM_ONE_SPEED), test the speeds at 20 ps, 50 ps and 100 ps against {{ref:eq:mb-plane}} by χ² with 21 bins, and find the time after which the test first agrees. Express that time in meetings per disc.
::: shows
χ² at each time with its tail; the first agreeing time and the meetings per disc it corresponds to, a few; the point that agreement at one moment is a statistical verdict, which a later fluctuation can reverse.
:::

## Further reading

- R. Boyle, *New Experiments Physico-Mechanicall, Touching the Spring of the Air*, 2nd ed. (1662), with "A Defence of the Doctrine Touching the Spring and Weight of the Air": the J-tube and the table.
- D. Bernoulli, *Hydrodynamica* (Strasbourg, 1738), section X, in Ian Bruce's translation (2014): the first kinetic theory of a gas, with its correction for the particles' size.
- R. Clausius, "On the Nature of the Motion Which We Call Heat", *Philosophical Magazine*, 4th ser., 14 (1857): 108–127: pressure from strikes at every angle, and the speeds of the molecules of air.
- J. C. Maxwell, "Illustrations of the Dynamical Theory of Gases", *Philosophical Magazine*, 4th ser., 19 (1860): 19–32, reprinted in *The Scientific Papers of James Clerk Maxwell*, vol. 1 (Cambridge, 1890), 377–409: the distribution of velocities, Proposition IV.
- J. J. Waterston, "On the Physics of Media That Are Composed of Free and Perfectly Elastic Molecules in a State of Motion", *Philosophical Transactions A* 183 (1892): 1–79, with Lord Rayleigh's introduction.
- J. Uffink, "Boltzmann's Work in Statistical Physics", *The Stanford Encyclopedia of Philosophy* (revised 2024): the equation and the H-theorem of 1872.
- R. C. Miller and P. Kusch, "Velocity Distributions in Potassium and Thallium Atomic Beams", *Physical Review* 99 (1955): 1314–1321.
- F. Reif, *Fundamentals of Statistical and Thermal Physics* (1965), chapters 7 and 12: the Maxwell distribution, effusion and molecular beams.
- MIT 8.333 Statistical Mechanics I, Mehran Kardar, the lectures on kinetic theory: the pressure integral, the Boltzmann equation and its stationary solutions.
