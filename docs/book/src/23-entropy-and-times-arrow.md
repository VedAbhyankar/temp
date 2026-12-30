# Entropy and time's arrow

Put a hundred argon atoms, drawn as hard discs 0.34 nm across, into a square 21.3 nm on a side at 273.15 K, and let them fly and collide for 50 picoseconds, about three collisions for each disc. Then turn every velocity round and let them fly another 50 ps. Newton's laws run backwards as well as forwards, so each disc should retrace its path and arrive where it started. Computed in IEEE binary64 arithmetic, the discs come back to within 1.1 × 10⁻⁵ of a diameter, root mean square. Let them fly for 80 ps instead, 4.8 collisions each, and turn them round: they come back an average of 4.9 diameters from their starts, scattered through the box as though they had never been anywhere in particular. Between three collisions and five, the reversal has stopped working.

::: sim
[Loschmidt's gas run backwards](preset:REVERSED_GAS) turns six copies of this gas round, in proven ranges, after 0.58 to 4.82 collisions per disc: after 0.58, 93 discs are proven back at their start; after 4.82, one, and the rms miss is 2.78 diameters. The binary64 figures quoted here come from `tools/book_figures/ch22.py`.
:::

In 1876 Josef Loschmidt{{index:Loschmidt, Josef}} raised the same reversal as an objection to Ludwig Boltzmann's{{index:Boltzmann, Ludwig}} account of the second law of thermodynamics. Take a gas that has gone from an orderly start to its "stationary state", he wrote, and "suddenly assumes that the velocities of all atoms are reversed": then the gas would run back, and "after passage of the time τ we would inevitably return to our original state".[Loschmidt (1876), 139, in Uffink's translation, as quoted in @uffink2024boltzmann, §3.3] {{chronology:loschmidt1876}} The laws of mechanics are the same with the time turned round; the growth of entropy is a one-way law. Both cannot hold for every motion of every gas.

This chapter asks what entropy is, so that its growth can be a law at all; what kind of law it is, given that the motions beneath it run equally well either way; and why the arrow it points is the arrow we see. The answers come in three parts. Entropy is a count: the logarithm of the number of molecular arrangements that look alike from outside, and a gas moves toward the macrostates with more arrangements because there are more of them. The second law is then a tendency with fluctuations whose size can be computed and measured. And the reversal that Loschmidt imagined can be carried out only to a precision that grows exponentially with the number of collisions to be undone, which is the computation above: the reversed gas returns while the arithmetic can hold its places, and is lost after. The chapter closes on the measurement that made the molecules themselves count: the wandering of a grain in water, by which Jean Perrin{{index:Perrin, Jean}} weighed the atom.

The argument moves from Carnot's heat engines to Clausius's state function, then to Boltzmann's microscopic state count and the reversibility objections it provoked, and finally to event-driven collision dynamics, Landauer's measurement of the heat of erasing a single bit, and Perrin's Brownian motion. Every physical verdict here becomes statistical—valid over ensembles of molecules, with an explicit Lyapunov horizon past which no finite-precision trajectory can reverse chaos—showing how time-reversal-invariant microscopic mechanics produces an overwhelmingly probable macroscopic arrow of time.

From {{ref:ch:22}} the chapter takes four results. Temperature is the mean kinetic energy per quadratic term of a molecule's energy, ½ k T, with Boltzmann's constant k = 1.380649 × 10⁻²³ J/K exact since 2019. Pressure is the momentum the molecules deliver to a wall per unit time and area, and for a dilute gas P V = N k T. A gas of hard discs can be followed exactly by stepping from one collision to the next. And collisions carry any starting distribution of speeds to Maxwell and Boltzmann's.

{{ref:fig:chronology}} sets out the people and results of the chapter.

::: figure chronology
{{svg:ch22.chronology}}
The chapter's chronology, from Carnot's bound on engines in 1824 to the measurement of the heat of erasing one bit in 2012. Each date is the one its source prints; Maxwell's is the printing of the Theory of Heat that was read, 1872.
:::

## Carnot's bound and the quantity Clausius named {#sec:clausius}

Sadi Carnot{{index:Carnot, Sadi}} asked in 1824 how much work a heat engine can give, and answered without naming steam, coal or any mechanism. His proposition reads, in the book's translation:

> The motive power of heat is independent of the agents employed to realize it; its quantity is fixed solely by the temperatures of the bodies between which, in the end, the transport of caloric takes place.[@carnot1824, 38] {{chronology:carnot1824}}

The French is "La puissance motrice de la chaleur est indépendante des agens mis en œuvre pour la réaliser; sa quantité est fixée uniquement par les températures des corps entre lesquels se fait en dernier résultat le transport du calorique." Mapped term by term to the modern statement: Carnot's *puissance motrice* is the work W done in a cycle; the *agens* are the working substance, steam or air or anything; the *transport du calorique* is the heat Q_h taken from the hot body and the heat Q_c given to the cold one, for Carnot a single conserved fluid passing from one to the other, for us energy of which W = Q_h − Q_c is turned into work. What carries over unchanged is the claim that the best efficiency depends on the two temperatures alone. What was reinterpreted is caloric: the first law of the chapter on work and energy makes heat and work two forms of one energy, so the heat given out is less than the heat taken in. What the modern form adds is the function of the temperatures itself:

η = W/Q_h ≤ 1 − T_c/T_h,  {#eq:carnot}

with the temperatures on the absolute scale. The argument is Carnot's, restated with the first law. Suppose an engine E between two baths had a higher efficiency than a reversible engine R between the same baths. Run R backwards as a refrigerator, taking work W from outside and delivering heat W/η_R to the hot bath, and let E take exactly that heat from the hot bath. E delivers η_E W/η_R > W of work; W pays for R and the rest is left over. The hot bath is unchanged, and the cold bath has lost exactly the heat that became the surplus work. A cycle has turned the heat of one bath wholly into work, which Kelvin's statement of the second law forbids. So no engine beats a reversible one, every reversible engine has the same efficiency, and that efficiency is a function of the two temperatures alone. An ideal gas taken round Carnot's two isotherms and two adiabats finds the function: the heats are N k T_h ln(V₂/V₁) and N k T_c ln(V₃/V₄), the adiabats make V₃/V₄ = V₂/V₁, and Q_c/Q_h = T_c/T_h.

The last ratio holds a quantity that the cycle brings back to its start. For the reversible cycle,

Q_h/T_h − Q_c/T_c = 0,  {#eq:clausius-zero}

so the heat taken in, divided by the temperature at which it is taken, sums to zero round the cycle. Any reversible cycle can be cut into thin Carnot cycles whose shared legs cancel, so ∮ dQ/T = 0 round every reversible cycle, and the integral of dQ/T from one state to another is the same along every reversible path between them. Rudolf Clausius{{index:Clausius, Rudolf}} drew the conclusion that it defines a function of the state, and named it in 1865:

> I propose to call the magnitude S the entropy of the body, from the Greek word τροπή, transformation. I have intentionally formed the word entropy so as to be as similar as possible to the word energy.[@clausius1867, 357] {{chronology:clausius1865-entropy}}

In the modern form, the {{define:entropy}} S is the function of the state whose change along a reversible path is

dS = dQ/T.  {#eq:entropy-heat}

Clausius's "transformational content" maps onto it term by term: his "transformation-value" of a heat Q at temperature T is Q/T, and his S sums those values from a reference state. For an irreversible cycle the efficiency falls below {{ref:eq:carnot}}, the heat given out is larger, and the sum becomes negative: ∮ dQ/T < 0, Clausius's inequality. A body left to itself, exchanging no heat, then can only gain entropy, and Clausius closed the memoir with two sentences: "1. The energy of the universe is constant. 2. The entropy of the universe tends to a maximum."[@clausius1867, 365] In modern symbols, for an isolated system,

ΔU = 0,  ΔS ≥ 0.  {#eq:clausius-laws}

The {{define:second law of thermodynamics}} in Kelvin's form forbids a cycle that turns the heat of one bath wholly into work; in Clausius's it says that heat passes by itself from hot to cold; in the form of {{ref:eq:clausius-laws}} it says that the entropy of an isolated system does not fall. Each implies the others. Nothing in the three statements says what entropy is.

::: example clausius-sum The Clausius sum of an engine that runs at a finite speed
An engine of 1000 argon atoms moving along one axis of a cylinder runs between baths at 600 K and 300 K, its piston moving at 1.75 m/s, about 0.7 per cent of the atoms' thermal speed. Its first turn takes Q_h = 5.21485 × 10⁻¹⁸ J from the hot bath and gives Q_c = 2.6185 × 10⁻¹⁸ J to the cold one. The question is whether the turn obeys Clausius's inequality.

The strategy is to form Q_h/T_h − Q_c/T_c and compare it with zero, and to read the efficiency against {{ref:eq:carnot}}. The efficiency is W/Q_h = (5.21485 − 2.6185)/5.21485 = 0.4979 by the first law; the turn as booked collision by collision gives W = 2.35777 × 10⁻¹⁸ J, 0.4521, the difference being the change in the gas's own energy over the first turn, which has not yet settled into a cycle.

The sum is 5.21485 × 10⁻¹⁸/600 − 2.6185 × 10⁻¹⁸/300 = 8.691 × 10⁻²¹ − 8.728 × 10⁻²¹ = −3.7 × 10⁻²³ J/K. The next three turns give −5.6, −3.3 and −5.2 × 10⁻²² J/K: every one negative.

The result signifies where the efficiency goes. On the hot isotherm each atom loses 2 m u v at every rebound from the receding piston, so the gas expands a little below 600 K; on the cold isotherm it is compressed a little above 300 K. The heat crosses a temperature difference, and that crossing is the entropy the sum shows. Averaged over four turns the efficiency is 0.477 ± 0.009, 2.55 standard errors from Carnot's 0.5, and it approaches 0.5 as the piston slows.
:::

::: sim
`PistonGas` in `physics/thermodynamics/piston.py` moves each atom as from a moving mirror, v′ = 2u − v, and books each rebound's energy as work or heat (A12.73); `Scene.add_heat_engine` in `simulation/engines.py` runs the cycle on the scene's clock (A12.75), and `cycles.carnot` gives the quasi-static efficiency 0.5 ± 6 × 10⁻¹⁵. [An engine made of molecules](preset:CARNOT_ENGINE), read with `python tools/run_preset.py CARNOT_ENGINE`, prints the four turns quoted in the example: Q_h, Q_c and W for each, the mean efficiency 0.47696 ± 0.009, and the first law kept to 1.1 × 10⁻²⁹ J over some 10⁶ rebounds.
:::

## Counting arrangements {#sec:counting}

Boltzmann's{{index:Boltzmann, Ludwig}} answer, in a paper of 1877, was that entropy counts. He set out, in Jos Uffink's{{index:Uffink, Jos}} translation, to show that "we can identify that quantity which is usually called entropy, with the probability of the state in question", so that the second law "states nothing else but that the probability of the total state of a composite system always increases".[Boltzmann (1877), as quoted in @uffink2024boltzmann, §4] {{chronology:boltzmann1877}} His "probability" of a state is the number of molecular arrangements that make it up, compared with the number for other states. The modern form, engraved on Boltzmann's tombstone though he never wrote it down,[@uffink2024boltzmann, preamble] is

S = k ln W.  {#eq:boltzmann}

The map is close. Boltzmann's "state" of the gas is a *macrostate*, the description a thermometer and a manometer give: how many molecules have velocities in each cell of a fine grid, with no record of which. Each way of assigning the labelled molecules to cells that produces the same macrostate is a *microstate*. The {{define:macrostate}} is what is seen; a {{define:microstate}} is one arrangement of every part. W is the number of microstates of the macrostate, Boltzmann's "probability" up to a constant factor, and k turns the count into joules per kelvin. What carries over is the identification of entropy with the size of a set of arrangements; what the modern form adds is the logarithm and the constant k.

The logarithm is forced. Two systems side by side, with W₁ and W₂ arrangements, have W₁W₂ arrangements together, while their entropies, like their energies, should add. The logarithm is the function that turns the product into a sum: ln(W₁W₂) = ln W₁ + ln W₂. And the constant k makes {{ref:eq:boltzmann}} agree with Clausius's {{ref:eq:entropy-heat}}, as the temperature below shows.

### Einstein's solid, counted exactly

A system small enough to count makes the idea concrete. Albert Einstein's model of a solid is N oscillators, each holding a whole number of quanta of energy ε. The number of ways N oscillators can hold q quanta is the number of ways to set q dots and N − 1 bars in a row, the bars dividing the dots among the oscillators:

Ω(N, q) = C(q + N − 1, q) = (q + N − 1)!/(q! (N − 1)!).  {#eq:einstein-count}

Take two solids of three oscillators each sharing six quanta. Each macrostate is the number q_A in the first solid, and its count is Ω(3, q_A) Ω(3, 6 − q_A):

| q_A | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Ω_A Ω_B | 28 | 63 | 90 | 100 | 90 | 63 | 28 |

The seven counts sum to 462 = C(11, 6), the ways six quanta can sit on all six oscillators together. If every one of the 462 microstates is equally likely, which is Boltzmann's assumption of equal a-priori probability, the first solid holds three quanta 100 times in 462 and all six 28 times in 462, one time in 16.5. With six quanta the second law is a weak tendency.

Scale the solids up to 300 and 200 oscillators sharing 100 quanta. The counts are now large, and exact: with every quantum in the first solid the pair has C(399, 100) ≈ e^221.568 arrangements, ln W = 221.568 ± 2.9 × 10⁻¹⁴, the range holding every rounding of the logarithm of the exact whole number. The macrostate with the most arrangements has 60 quanta in the first solid, in proportion to its share of the oscillators, with ln W = 264.421 ± 3.5 × 10⁻¹⁴. The peak holds e^(264.421 − 221.568) = 4.08 × 10¹⁸ times as many arrangements as the start, and 7.4 per cent of all C(599, 100) ≈ e^267.023 arrangements of the pair; the start holds 1.8 × 10⁻²⁰ of them. {{ref:fig:solids}} draws the logarithm of the count for every share and a run of random exchanges.

::: figure solids
{{svg:ch22.solids_counted}}
Two Einstein solids of 300 and 200 oscillators share 100 quanta, and the share drifts to where the arrangements are. Left: ln W for every number q_A of quanta in the first solid, from the exact counts {{ref:eq:einstein-count}}; the start, all 100 in the first solid, at 221.57, and the peak at q_A = 60, 264.42. Right: a run in which each tick offers 50 hops, an oscillator chosen at random giving one quantum, if it has one, to an oscillator chosen at random; q_A falls from 100 to near 60 within 50 ticks and wanders about it.
:::

Nothing in the run pushes quanta from the first solid to the second. Each hop and its reverse are offered with the same chance, so every arrangement of the pair is visited equally often in the long run. The macrostate wanders, and spends its time where the arrangements are: by tick 50 the first solid holds 63 quanta, ln W = 264.28, within 0.14 of the peak. Over the second half of a run of 2000 ticks q_A averages 60.96 ± 1.0, 0.96 standard errors from the exact mean of 60.

::: sim
`counting.einstein_multiplicity` and `counting.pair_table` in `physics/thermodynamics/counting.py` hold every count as an exact integer, and `counting.entropy` takes its logarithm with a proven range through `exponential.log_of_whole` (A12.61, A12.77). `EinsteinPair.hop` offers a hop and its reverse with the same chance (A12.77), on the scene's clock (A12.79). [Two solids share their energy](preset:TWO_EINSTEIN_SOLIDS) gives the run of {{ref:fig:solids}}: q_A = 63 and ln W = 264.28 at tick 50, and 60.961 ± 1.0 over ticks 1000 to 2000. [Every arrangement counted](preset:SMALL_SOLIDS_COUNTED) runs the solids of three and three: 2.987 ± 0.12 quanta on average over 20 000 ticks, beside the exact 3. The applet below runs on `docs/book/port/tier12.js`, which `tests/test_book.py` holds to the engine bit for bit.
:::

### Temperature from the count

Two solids exchanging energy settle where W_A W_B is greatest. With U_A + U_B fixed, the condition is d ln W_A/dU_A = d ln W_B/dU_B: the two solids agree on the slope of ln W against energy. That slope is the quantity thermometers compare, and to agree with {{ref:eq:entropy-heat}} it must be

1/T = dS/dU = k d ln W/dU.  {#eq:temperature-count}

For Einstein's solid one more quantum multiplies Ω by (q + N)/(q + 1), so k T/ε = 1/ln((q + N)/(q + 1)). At the start the full solid reads 0.727 and the empty one 0.189 in units of ε/k; at the peak both read 0.56 to 0.57. Heat flows from hot to cold because that direction raises W, and the temperature defined by {{ref:eq:temperature-count}} is the one that becomes equal: Clausius's entropy and Boltzmann's are the same quantity.

### Counting every state of a magnet

The same counting decides averages where a system sits at a fixed temperature. Sixteen spins on a 4 × 4 square lattice with periodic edges, each up or down, have 2¹⁶ = 65 536 states. Weighting each by e^(−E/kT), with E = −J Σ s_i s_j over neighbouring pairs, and summing over all of them gives the heat capacity at kT/J = 2.5 exactly: 0.812515 k a spin. A random walk among the states that visits each in proportion to its weight, Metropolis's method, gives 0.815 ± 0.010 k from the energy's fluctuations, ⟨E²⟩ − ⟨E⟩² = k T² C. Counting is the definition; sampling is how the count is estimated when the states are too many to list, as they are for any lattice larger than a few dozen spins.

::: sim
[Every state counted](preset:ISING_EVERY_STATE_COUNTED) sets Metropolis's walk on the 4 × 4 torus at kT/J = 2.5 beside the sum over all 65 536 states (`physics/thermodynamics/ising_exact.py`): heat capacity 0.814877 ± 0.01 against 0.8125152, 0.24 standard errors; energy −1.36968 ± 0.0089 against −1.379116 J a spin (A12.62, A12.64).
:::

{{ref:fig:solids-applet}} counts other pairs of solids in the browser.

::: figure solids-applet
{{applet:ch22.solids}}
The count of arrangements for every share of the quanta, and a run of random hops that starts with every quantum in the first solid; choose the two solids' sizes and the number of quanta, and press Hop. The logarithms are the exact counts' with their ranges. Try three and three oscillators with six quanta: the curve is shallow, the peak holds 100 of 462 arrangements, and the run returns to the start often. With 300 and 200 and 100 quanta the start lies 42.85 below the peak in ln W, and the run never comes back.
:::

## The second law as a tendency {#sec:tendency}

If entropy counts arrangements, it can fall: a system that wanders among its microstates sometimes wanders into a macrostate with fewer. The question is how often, and by how much.

Paul{{index:Ehrenfest, Paul}} and Tatiana Ehrenfest{{index:Ehrenfest, Tatiana}} made the question exact with two urns and N numbered balls. Each tick one ball, chosen at random, changes urn. Start with all N in the first urn. A ball is drawn from the fuller urn more often, so the mean count n in the first urn moves toward N/2: since n falls by one with chance n/N and rises by one with chance 1 − n/N, the mean obeys ⟨n⟩_(t+1) = ⟨n⟩_t + 1 − 2⟨n⟩_t/N, whose solution is

⟨n(t)⟩ = N/2 + (n₀ − N/2)(1 − 2/N)^t.  {#eq:urn-relaxation}

Once there, the count wanders. In the long run each ball is in either urn with chance ½ independently, so n is binomial, with spread √N/2 about N/2, and the share n/N wanders by

σ_(n/N) = 1/(2√N).  {#eq:urn-spread}

Runs of 20 000 ticks with 10, 100 and 1000 balls give spreads of the share of 15.6, 4.9 and 1.7 per cent over their second halves, beside 15.8, 5.0 and 1.6 from {{ref:eq:urn-spread}}. For a mole of molecules, N = 6 × 10²³, the spread is 6 × 10⁻¹³. Thermodynamics is the limit in which fluctuations are too small to see, and the second law, ΔS ≥ 0, is the statement that in that limit the macrostate does what its mean does.

::: sim
`counting.Urns` moves one ball a tick from the simulation's seeded stream (A12.18, A12.77). [Ehrenfest's urns empty one into the other](preset:EHRENFEST_URNS) relaxes 100 balls as {{ref:eq:urn-relaxation}}; [Fluctuations shrink as one over root N](preset:FLUCTUATIONS_SHRINK) gives the three spreads of the share quoted here, 1.5608, 4.8522 and 17.030 balls over ticks 10 000 to 20 000.
:::

Perrin{{index:Perrin, Jean}} stated the consequence for the law in 1909, from what a microscope shows. A grain denser than water, watched in water at rest, is seen "at certain moments [to] rise spontaneously, absorbing, necessarily, work at the expense of the heat of the surrounding medium", so one must say: "On the scale of size which interests us practically, perpetual motion of the second sort is in general so insignificant that it would be absurd to take it into account."[@perrin1910brownian, 6] The equilibrium of a fluid, he wrote, "only exists as an average and for large masses; it is a statistical equilibrium".[@perrin1910brownian, 5] He credited the point to Gouy{{index:Gouy}}, who had observed it in 1888.[@perrin1910brownian, 4–5]

### Every state returns

A stronger objection came from Ernst Zermelo{{index:Zermelo, Ernst}} in 1896. Henri Poincaré{{index:Poincaré, Henri}} had proved in 1890 that a mechanical system confined to a bounded region, whose motion keeps volume in its space of states, returns arbitrarily close to its start: "if one considers any region r₀ whatever, however small that region may be, there will be trajectories that cross it infinitely many times".[@poincare1890, 69, Théorème I] Zermelo concluded that the entropy of a gas must fall back as often as it rises, so that the second law and the kinetic theory cannot both hold literally.[@uffink2024boltzmann, §1.2] {{chronology:zermelo1896}}

The urns show both sides at once. In the long run a state is visited a share of the time equal to its share of the binomial distribution, and Mark Kac{{index:Kac, Mark}} showed that the mean wait between visits to a state is the inverse of that share. All N balls in the first urn is one assignment of 2^N, so its {{define:recurrence time}} is

τ_rec = 2^N / C(N, n) = 2^N ticks for n = N.  {#eq:recurrence}

With 10 balls the start recurs every 1024 ticks on average, and a run of 20 000 ticks found all ten back 25 times, beside the 19.5 expected; the counts of returns are themselves nearly Poisson, with a spread of about 4.4, so 25 lies 1.2 spreads above. With 100 balls the wait is 2¹⁰⁰ = 1.27 × 10³⁰ ticks. At a tick a nanosecond, that is 4 × 10¹³ years. Zermelo was right that the state returns, and Boltzmann was right that the second law holds for all but a vanishing share of the time.

::: sim
`counting.mean_recurrence` gives 2^N/C(N, n). [Every state returns](preset:EHRENFEST_RECURRENCE) runs 10 balls for 20 000 ticks and counts 25 returns of all ten to the first urn, beside 20 000/1024 = 19.5.
:::

{{ref:fig:wander}} sets the measured spreads beside {{ref:eq:urn-spread}}, and beside them a model whose exact motion runs backwards.

::: figure wander
{{svg:ch22.wandering_and_return}}
Fluctuations shrink as one over the square root of the number of balls, and a reversible model returns exactly to its start when turned round. Left: the spread of the share in the first urn over the second half of runs of 20 000 ticks, for 10, 100 and 1000 balls (blue), beside 1/(2√N) (pink). Right: Kac's ring of 2000 sites with 10 per cent of its edges marked, every ball white at the start (blue), beside Boltzmann's count −(1 − 2μ)^t with μ = 0.1 (pink, dashed); at tick 100 every ball is turned round, and at tick 200 every ball is white again.
:::

## Running a gas backwards {#sec:backwards}

Loschmidt's{{index:Loschmidt, Josef}} objection says that for every motion in which entropy rises there is the reversed motion, as lawful, in which it falls; and Boltzmann's first reply was that such starting states are improbable.[@uffink2024boltzmann, §3.3] That reply does not settle the matter. A reversed state is improbable only in the sense that the original orderly start was, so the question becomes why the world begins in such states. Boltzmann himself wrote in 1895 that his theorem and the second law "are only theorems of probability", and that "if the initial state is not specially arranged for a certain purpose, but haphazard governs freely, the probability that H decreases is always greater than that it increases".[Boltzmann (1895), as quoted in @uffink2024boltzmann, §5.3] The words "not specially arranged" hold the whole difficulty: a reversed state is specially arranged.

Kac's ring makes the logic exact. N balls sit on a ring of N sites, all white; a share μ of the edges between sites are marked. Each tick every ball moves one site on, and a ball that crosses a marked edge changes colour. Boltzmann's way of counting, the *Stosszahlansatz* or assumption of molecular chaos, treats each ball's chance of crossing a mark as μ whatever its colour and whatever marks it crossed before. Then the difference δ = (black − white)/N obeys δ_(t+1) = (1 − 2μ) δ_t, and

δ(t) = (1 − 2μ)^t δ(0),  {#eq:kac-count}

a decay to zero for ever: an H-theorem for the ring. The exact motion disagrees in the long run. After N ticks every ball has gone once round the ring and crossed every mark once; with an even number of marks every ball has changed colour an even number of times, and the ring is all white again. Turn every ball round at any tick and the next ticks undo the last, exactly.

On a ring of 2000 sites with 200 marks, μ = 0.1, the difference is −0.800 at tick 1, as {{ref:eq:kac-count}} gives, and −0.550 at tick 3 beside the count's −0.512; from tick 20 it wanders within a few hundredths of zero, where ln C(2000, n_black) reaches 1382.07 of its largest possible 1382.27. Turned round at tick 100, the ring is all white again at tick 200: δ = −1 exactly. The count failed because it forgot. After a few ticks a ball's colour depends on the marks it has crossed, and the marks it is about to cross are the marks the balls ahead of it crossed a tick before; colour and mark are correlated, and {{ref:eq:kac-count}} throws the correlations away. The exact motion keeps them, and they carry the ring back. Burbury{{index:Burbury}} and Bryan{{index:Bryan}} saw in 1894 that the same assumption in Boltzmann's gas is itself the part that is not symmetric in time.[@uffink2024boltzmann, §5.3] {{ref:fig:dispute}} maps the exchange.

::: sim
`counting.KacRing` ticks in whole numbers and `KacRing.reverse` turns every ball round (A12.78); `counting.kac_prediction` is {{ref:eq:kac-count}}. [Kac's ring: an arrow, and its return](preset:KAC_RING) reads −0.8 at tick 1, −0.55 at tick 3 and −1 at tick 2000; [Kac's ring run backwards](preset:KAC_RING_BACKWARDS) turns the ring at tick 100 and reads −1 at tick 200.
:::

::: figure dispute
{{svg:ch22.reversibility_map}}
The dispute over the second law and reversible mechanics, from Boltzmann's H-theorem of 1872 to this chapter's computation, each objection followed by its reply. The dates and the content of each step are as Uffink reports them; Poincaré's theorem is read in his memoir of 1890.
:::

A ring of whole numbers runs backwards exactly. A gas of discs is a different matter, and the computation that opened the chapter shows how. Between collisions each disc moves on a straight line; two discs meet at the moment the distance between their centres equals a diameter, a root of a quadratic in the time, and leave with velocities exchanged along their line of centres, energy and momentum kept. The computation steps from one collision to the next at its exact moment. A method with a fixed time step would not do: two discs closing at 600 m/s move 0.6 nm toward each other in a step of one picosecond, more than the 0.34 nm diameter, so a fixed step would let them pass through each other or overlap, and a step small enough to prevent it would waste millions of steps between collisions. Stepping from collision to collision makes every collision exact to rounding, so the only error the reversal can expose is the rounding itself.

Turn every velocity round at the moment t_turn, run as long again, and measure each disc's distance from its start. {{ref:fig:reversed}} gives the root-mean-square miss, in diameters, against the number of collisions each disc has had before the turn.

::: figure reversed
{{svg:ch22.gas_reversed}}
A gas of 100 hard discs turned round after a few collisions returns to its start, and after five it does not: each collision multiplies the miss by about 1081. Left: the root-mean-square distance of each disc from its start after the reversed run, in diameters, against the collisions per disc before the turn, in binary64 (blue dots); the pink line is the least-squares line through the returns that miss by less than a hundredth of a diameter; the dashed rules mark one diameter and the 36.2 diameters by which two places drawn at random in the square lie apart. Right: the share of discs whose places are still proven, in interval arithmetic, at the turn (green) and at the return (blue).
:::

The misses grow by many orders of magnitude, then stop. Turned round after 0.2 collisions per disc, the gas returns to within 1.8 × 10⁻¹⁴ diameters; after 1.06, within 1.8 × 10⁻¹¹; after 3.02, within 1.1 × 10⁻⁵; after 4.18, within 5.8 × 10⁻³. After 4.82 collisions it misses by 4.9 diameters, and after 9.46 by 32.6, near the 36.2 diameters that separate two places drawn at random in the box: the reversed gas has forgotten where it began. The least-squares line through the returns short of a hundredth of a diameter has a slope of 6.985 in the natural logarithm, a factor of e^6.985 = 1081 a collision.

::: sim
`HardDiscGas` in `physics/thermodynamics/gas.py` steps the discs from event to event (A12.3, A12.4), each meeting's moment the root t = c/(−b + √D) that keeps its digits, and `HardDiscGas.reverse` turns every velocity at the gas's present moment. [Loschmidt's gas run backwards](preset:REVERSED_GAS) reads the six reversals in proven ranges; `tools/book_figures/ch22.py`, `reversal`, builds the gas as `Scene.add_gas` does (100 discs, seed 1, A12.23), with `arithmetic="binary64"` (A12.27), and its function `growth` fits the line. The run of the figure takes some five seconds.
:::

## The horizon of proof {#sec:horizon}

The growth has a simple cause. A disc of diameter σ that strikes another after a free flight of length λ leaves in a direction that depends on where on the other disc it struck. Shift the striking disc sideways by δ and the point of contact moves by about δ, which turns the outgoing direction by an angle of order 2δ/σ; over the next free flight that angle becomes a sideways shift of 2λδ/σ. One collision multiplies a small error in a place by about

Λ₁ ≈ 2λ/σ.  {#eq:one-collision}

In a plane the mean free path is λ = 1/(2√2 n σ), n the number of discs per unit area; for 100 discs in a square 21.3 nm a side, n = 2.20 × 10¹⁷ m⁻² and λ = 4.72 nm, so Λ₁ ≈ 27.8 and ln Λ₁ = 3.32. The measured slope, 6.99, is about twice that: the gas's error grows near the square of the one-disc factor. In a gas the error, once in two discs, goes on with whichever of them meets first, at twice one disc's rate, so the leading error grows by about Λ₁² = 770 for each collision per disc, beside the measured 1081: ln 770 = 6.65 lies 1.05 standard errors below the fitted slope, 6.99 ± 0.32, an uncertainty that is statistical, from the scatter of the eight returns about the line. {{ref:eq:one-collision}} follows one disc's error through its own collisions, while each disc passes its error to every disc it meets and the largest errors in the gas grow along every chain of collisions at once. The rate at which nearby states of a gas separate is its largest Lyapunov exponent, a subject of its own; here it is measured, Λ = 1081 a collision per disc.

The rest is arithmetic. The reversal is exact in the real numbers, and the computation departs from them only by rounding, a relative error near ε = 2⁻⁵³ = 1.1 × 10⁻¹⁶ at every operation on a place of size L, the side of the box. An error made near the turn is carried back through the c collisions the return undoes and multiplied by Λ at each, so the miss is about

δ(c) ≈ ε L Λ^c.  {#eq:miss}

At c = 0 this is ε L/σ = 7.0 × 10⁻¹⁵ diameters, and the fitted line in {{ref:fig:reversed}} meets c = 0 at e^(−32.38) = 8.7 × 10⁻¹⁵ diameters. The reversal returns while δ(c) is less than a diameter, and the number of collisions it can undo is

c_h = ln(σ/(ε L)) / ln Λ.  {#eq:horizon}

With σ/(εL) = e^32.60 and ln Λ = 6.985, c_h = 4.67 collisions per disc, which the measurements bracket between 4.18 and 4.82. Call c_h the gas's {{define:horizon of proof|horizon}}: before it a computation in binary64 can follow the gas forward and back; past it, nothing in the numbers remembers the start.

Interval arithmetic makes the horizon visible directly. Carry each place as a range that holds the true place for every rounding, and widen it at each collision by the factor the collision allows. A collision whose moment the ranges cannot decide, because the two discs' ranges admit both a meeting and a miss, ends the proof of both discs' places, and a disc that meets an unproven disc is unproven in turn. Turned round after 0.58 collisions per disc, all 100 places are proven at the turn and 93 at the return, and each of the 93 holds its starting place inside its range, the widest 8.4 × 10⁻¹² m. After 1.06 collisions, 58 are proven at the return, each holding its start; after 2.34 collisions, 54 are proven at the turn and 21 at the return; by 7.0 collisions no place is proven. A range covers every value its inputs allow, so it grows faster than the error of one computed path, and the proven horizon comes sooner than the binary64 one; what it gives in exchange is a guarantee for every place it still holds.

::: sim
The same function with `arithmetic="ranges"` carries Tier 0's ranges; a disc is lost at its first undecided meeting or by meeting a lost disc (A12.5), and `HardDiscGas.proven_fraction` gives the shares of {{ref:fig:reversed}}. In a forward run the discs lost by 2.34 collisions per disc are 32 to undecided meetings and 14 to lost partners; a disc lost goes on in binary64, and the whole gas returns as a gas run wholly in binary64 does (an rms miss of 1.86 × 10⁻¹¹ diameters at 1.06 collisions, against 1.84 × 10⁻¹¹).
:::

More digits move the horizon, slowly. By {{ref:eq:horizon}}, each sixteen more decimal digits of ε buy ln(10¹⁶)/ln Λ = 36.84/6.985 = 5.3 more collisions. The gas collides once every 16 ps on average, so to run it back after one nanosecond, 62 collisions per disc, a computation would need ε below (σ/L) Λ^(−62) = 10^(−189.9), 190 decimal digits, and after a second some 1.9 × 10¹¹. A gas in a laboratory is no better placed than the computation: its molecules are disturbed by the walls, by radiation, by the gravitation of the experimenter, each disturbance a rounding error of nature's own, and each multiplied by Λ at every collision.

This is the arrow's source as the chapter understands it, with its reasons. The laws are symmetric in time. The motion from an orderly start to disorder and the reversed motion back are both lawful. The first begins from a macrostate of few arrangements and needs no special preparation; the second begins from a state chosen among the vast number of disordered states to the precision Λ^(−c), and no hand or arithmetic can choose it once c passes a few collisions. The arrow is the arrow of a special start, kept by the impossibility of reversing every molecule to every digit.

::: example horizon-digits The digits to reverse a gas
The gas of {{ref:fig:reversed}} collides once every 16.2 ps on average: 6.16 collisions per disc in its first 100 ps. The question is how many decimal digits a computation needs to carry the gas back from 100 ps, and from 1 ms.

The strategy is to set δ(c) of {{ref:eq:miss}} equal to a diameter and solve for ε. With δ = σ, ε = (σ/L) Λ^(−c), and in decimal digits, −log₁₀ ε = log₁₀(L/σ) + c log₁₀ Λ.

The box is L/σ = 62.6 diameters across, log₁₀ 62.6 = 1.80, and log₁₀ 1081 = 3.034. At 100 ps, c = 6.16, so −log₁₀ ε = 1.80 + 18.69 = 20.5 digits: binary64's 15.95 digits fall short by four and a half, as the measured miss of 14.2 diameters at 100 ps shows. At 1 ms, c = 6.2 × 10⁷, and the computation needs 1.9 × 10⁸ digits.

The result signifies that the digits a reversal needs grow in proportion to the time to be undone, so the precision of the starting state it needs grows exponentially with that time. Doubling the time nearly doubles the digits; a computer of any finite size meets the horizon after some multiple of a few collisions.
:::

{{ref:fig:ring-applet}} turns a ring round in the browser.

::: figure ring-applet
{{applet:ch22.ring}}
Kac's ring forward and turned round, beside Boltzmann's count; choose the number of sites, the share μ of marked edges, and the tick at which every ball is turned. The marks are drawn once from a fixed seed, and every tick is exact in whole numbers. Try turning at tick 20 with μ = 0.2: the colours have evened out by tick 15, and at tick 40 every ball is white. Choose "never" and the ring is all white again after N ticks if its number of marks is even, and after 2N if odd.
:::

## Maxwell's demon and the price of a bit {#sec:demon}

James Clerk Maxwell{{index:Maxwell, James Clerk}} put the statistical character of the second law into a picture. The second law, he wrote, "is undoubtedly true as long as we can deal with bodies only in mass, and have no power of perceiving or handling the separate molecules of which they are made up. But if we conceive a being whose faculties are so sharpened that he can follow every molecule in its course, such a being, whose attributes are still as essentially finite as our own, would be able to do what is at present impossible to us." Let a vessel of air be divided by a wall with a small hole, and let the being open and close the hole "so as to allow only the swifter molecules to pass from A to B, and only the slower ones to pass from B to A". He would raise the temperature of B and lower that of A "without expenditure of work", in contradiction to the second law.[@maxwell1872heat, 308–309] {{chronology:maxwell1872-demon}}

Mapped to the modern statement, Maxwell's "inequality of temperature … without the expenditure of work" is heat passing from cold to hot with no work done, Clausius's form of the second law broken; his being's "faculties" are a measurement of each molecule's velocity and an act that depends on the result. The question his picture leaves is the one the rest of this section answers: what does the measurement, or the record of it, cost?

### Szilard's engine

Leo Szilard{{index:Szilard, Leo}} reduced the demon in 1929 to one molecule and one bit.[@szilard1929; @maroney2009information, §1.2] {{chronology:szilard1929}} A single molecule in a cylinder of length L is kept at temperature T by a bath at the end walls. The demon slides a partition into the middle and looks which half the molecule is in. The partition then serves as a piston on the empty side, and the molecule pushes it out to the far end. For one molecule the mean force on the piston, by {{ref:ch:22}}'s pressure, is ⟨F⟩ = k T/x when the molecule has a length x to move in, so a slow stroke from L/2 to L yields

W = ∫_(L/2)^(L) k T/x dx = k T ln 2,  {#eq:szilard}

taken as heat from the bath at constant temperature. At 300 K that is 2.871 × 10⁻²¹ J. Turn after turn, Szilard's engine turns the heat of one bath into work, Kelvin's form of the second law broken, if the demon's look is free.

A computation of Szilard's engine, an argon atom bouncing between walls that re-emit it at the bath's temperature and a partition moving at 0.5 m/s, its work booked rebound by rebound, gives 0.994 ± 0.005 k T ln 2 a turn over 1000 turns, 1.16 standard errors from {{ref:eq:szilard}}.

::: sim
`simulation/demon.py`, `Scene.add_szilard_engine`, runs both strokes as the piston gas's, rebound by rebound (A12.73, A12.83), on the scene's clock (A12.84). [Szilard's engine and the price of a bit](preset:SZILARD_ENGINE): work 0.994 ± 0.0052, erasure 1.0129 ± 0.0048 and net −0.0189 ± 0.007 k T ln 2 over 1000 turns, with k T ln 2 = 2.87098 × 10⁻²¹ J at 300 K.
:::

### Landauer's cost of forgetting

The demon must record which side it saw before it moves the partition, and to run again it must reset the record. Rolf Landauer{{index:Landauer, Rolf}} argued in 1961 that resetting is the step that costs: an operation is logically irreversible when its output does not determine its input, and resetting a bit, which takes both 0 and 1 to 0, halves the states the memory can be in; a physical memory that halves its states must compress its own space of states and give the difference to the surroundings as heat.[@landauer1961; @maroney2009information, §1.3] {{chronology:landauer1961}} The least heat, the {{define:Landauer bound}}, follows from {{ref:eq:szilard}} run backwards. Let the memory be a second one-molecule cylinder, the molecule on the left for 0 and on the right for 1. To reset it, remove the partition and push a piston slowly from the right end to the middle against the molecule at temperature T. The work done is k T ln 2, and it leaves as heat to the bath:

Q_erase ≥ k T ln 2.  {#eq:landauer}

In entropy, the memory had two equally likely states and has one; its entropy falls by k ln 2, by {{ref:eq:boltzmann}} with W from 2 to 1, and the bath's rises by at least as much. Charles Bennett{{index:Bennett, Charles H.}} completed the account in 1982: a measurement can be made without cost, and the price of the demon is the erasure.[@bennett1982; @maroney2009information, §1.3]

The computed engine resets its memory this way each turn. The erasures cost 1.013 ± 0.005 k T ln 2, and the net work of a turn, −0.019 ± 0.007 k T ln 2, lies 2.69 standard errors from the second law's zero. {{ref:fig:demon}} books the turns at three speeds of the partition and for a demon who keeps every record.

::: figure demon
{{svg:ch22.demon_books}}
The work Szilard's engine draws from its bath (blue), the heat its memory gives in being reset (amber), and their difference (green), each in units of k T ln 2 with its standard error, over 1000 turns at 0.5 m/s, 400 at 2.5 m/s and 4000 at 25 m/s, and for a demon who never resets its memory. Slow strokes reach k T ln 2 on both sides; fast ones draw less and pay more; the demon who never forgets draws k T ln 2 a turn and pays nothing.
:::

Faster strokes move further from the bound in both directions. At 2.5 m/s the work falls to 0.884 ± 0.020 and the erasure rises to 1.026 ± 0.015 k T ln 2; at 25 m/s they are 0.602 ± 0.011 and 1.335 ± 0.012. Landauer's bound, like Carnot's, is reached in the limit of a slow process, and a net loss of 0.73 k T ln 2 a turn at 25 m/s is the second law obeyed with entropy to spare.

A demon who never resets its memory draws 0.996 ± 0.005 k T ln 2 a turn for 1000 turns from a single bath, and on the books of heat and work the second law fails. The entropy has gone into the memory. The bath lost 1000 k ln 2; the memory now holds a record of 1000 bits with 2¹⁰⁰⁰ possible contents, an entropy of 1000 k ln 2. A finite memory must eventually be reset, and the reset pays back the work. Antoine Bérut{{index:Bérut, Antoine}} and colleagues measured the heat of erasing one bit in 2012, the bit a colloidal bead in a double-well trap, and found that "the mean dissipated heat saturates at the Landauer bound in the limit of long erasure cycles".[@berut2012, 187] {{experiment:berut2012-erasure}}{{chronology:berut2012}}

::: sim
[Szilard's engine in a hurry](preset:SZILARD_IN_A_HURRY) runs the partitions at 2.5 and 25 m/s, and [A demon who never forgets](preset:DEMON_WHO_NEVER_FORGETS) keeps every record: 0.99556 ± 0.0051 k T ln 2 a turn. [A demon paid nothing](preset:DEMON_PAID_NOTHING) bends A12.83, wiping the memory with no stroke: its net 0.99397 ± 0.0053 lies 187 standard errors from the second law's zero.
:::

## Brownian motion and the count of atoms {#sec:brownian}

The fluctuations of {{ref:sec:tendency}} fall as 1/√N, which makes them small for a mole and visible for a grain. A grain of gamboge resin a micrometre across, suspended in water, is struck on all sides by water molecules; the blows do not balance at each instant, and the grain wanders. The wandering was named for the botanist Robert Brown{{index:Brown, Robert}}, "who described it in 1827" and showed that it was not due to living animalcules.[@perrin1910brownian, 2] It is {{define:Brownian motion}}.

### Einstein's prediction

Einstein{{index:Einstein, Albert}} predicted it in 1905 without knowing whether it had been seen: bodies of microscopic size suspended in a liquid "will perform movements of such magnitude that they can be easily observed in a microscope", which may be "identical with the so-called 'Brownian molecular motion'; however, the information available to me regarding the latter is so lacking in precision, that I can form no judgment in the matter".[@einstein1956investigations, 1] {{chronology:einstein1905-brownian}} If the movement were found, he went on, "an exact determination of actual atomic dimensions is then possible"; if not, "a weighty argument would be provided against the molecular-kinetic conception of heat".[@einstein1956investigations, 2]

His argument balances two currents. Put the grains in a field that pulls each with a force f, from a potential U(x), f = −dU/dx. A grain moving slowly through a liquid of viscosity η feels Stokes's drag ζ v, ζ = 6π η a for a sphere of radius a, so the field drives the grains at the speed f/ζ, a current of n f/ζ grains through each unit area per second where their density is n. Their irregular motion spreads them, a current −D dn/dx down the gradient of the density, D the diffusion constant. In equilibrium the two currents cancel:

−D dn/dx + n f/ζ = 0.  {#eq:einstein-balance}

Boltzmann's distribution fixes the equilibrium: n ∝ e^(−U/kT), so dn/dx = −(n/kT) dU/dx = n f/(kT). Put into {{ref:eq:einstein-balance}}, D n f/(kT) = n f/ζ, and the field drops out:

D = k T/ζ = k T/(6π η a).  {#eq:einstein-relation}

This is the {{define:Einstein relation}}. The spreading, set by the molecules' kicks, is fixed by the drag, set by the liquid's friction: the fluctuation and the dissipation are one quantity seen twice.

The spreading is a random walk. A grain's displacement x along an axis in a time t, summed from many independent kicks, is Gaussian with mean zero, and the density of grains started at one point obeys the diffusion equation ∂n/∂t = D ∂²n/∂x², whose solution from a point has the mean square

⟨x²⟩ = 2 D t.  {#eq:walk}

Einstein wrote the result as λ_x = √(2Dt) and, eliminating D, as

λ_x = √t · √(RT/N · 1/(3πkP)),

in his notation.[@einstein1956investigations, 17–18] The map to {{ref:eq:einstein-relation}} and {{ref:eq:walk}} is term by term: Einstein's λ_x is the root mean square displacement √⟨x²⟩; his N is the number of molecules in a gram-molecule, Avogadro's number N_A; R/N is Boltzmann's k; his k is the viscosity η and his P the grain's radius a. Squared, his formula reads ⟨x²⟩ = 2 (R T/N_A)/(6π η a) t = 2 D t. What carries over unchanged is the law; what the modern form adds is k as a constant of its own, which since 2019 is exact, so that N_A = R/k is exact too.

Einstein then put in numbers: "if N is taken equal to 6·10²³ in accordance with the kinetic theory of gases, water at 17° C. is chosen as the liquid (k = 1.35·10⁻²), and the diameter of the particles 0.001 mm", λ_x is "0.8 μ" in one second, and "the mean displacement in one minute would be, therefore, about 6 μ".[@einstein1956investigations, 18] Read backwards, {{ref:eq:walk}} counts the molecules:

N_A = R T t / (3π η a ⟨x²⟩).  {#eq:avogadro}

"It is to be hoped", Einstein closed, "that some enquirer may succeed shortly in solving the problem suggested here, which is so important in connection with the theory of Heat."[@einstein1956investigations, 18]

::: example einstein-number Einstein's 0.8 micrometre
The question is the root mean square displacement along one axis in one second of a sphere 1 μm across in water at 17 °C, with Einstein's viscosity 1.35 × 10⁻² poise, and how it changes with the modern N_A.

The strategy is to form ζ, then D by {{ref:eq:einstein-relation}}, then √(2Dt) by {{ref:eq:walk}}. In SI units η = 1.35 × 10⁻³ Pa s, a = 0.5 μm and T = 290.15 K.

The drag is ζ = 6π × 1.35 × 10⁻³ Pa s × 5 × 10⁻⁷ m = 1.272 × 10⁻⁸ kg/s, so D = 1.380649 × 10⁻²³ J/K × 290.15 K/1.272 × 10⁻⁸ kg/s = 3.148 × 10⁻¹³ m²/s, and √(2 D × 1 s) = 0.794 μm. In one minute, √60 times as far, 6.15 μm. Einstein's N = 6 × 10²³, with his R, gives 0.795 μm: his "0.8 μ" and "about 6 μ" agree with both to the figures he printed.

The result signifies how little the walk depends on the molecules' number: λ_x goes as N^(−1/2), so a 10 per cent error in N moves it by 5 per cent, and a measurement of λ_x to a few per cent fixes N to twice that. A grain moving 0.8 μm in a second is an easy object for a microscope, as Einstein said.
:::

The walk is the limit of Newton's second law for the grain, m dv/dt = −ζ v + F(t). Solved for a kicking force F whose memory is short, it gives Ornstein's ⟨x²⟩ = 2D[t − τ(1 − e^(−t/τ))] with τ = m/ζ: the grain flies straight for times short beside τ, and walks for times long beside it, departing from {{ref:eq:walk}} by at most τ/t. For Perrin's grains τ = 3.6 × 10⁻⁸ s, so at 30 s the walk holds to a part in 10⁹.

### Perrin's measurements

Perrin{{index:Perrin, Jean}} made the measurement with his students and published the first series in 1909: gamboge grains of 0.50 and 0.212 μm and mastic grains of 0.52 μm, whose 3000 displacements together gave N = 71.5 × 10²².[@perrin1910brownian, 60–63] {{chronology:perrin1909}} He prepared emulsions of gamboge and mastic whose grains were nearly of one size, found their radius from their rate of fall through water by Stokes's law,[@perrin1916atoms, 97–99] and followed single grains under the microscope with a camera lucida, marking each grain's place every 30 s. His most careful series, VII, reported in Atoms after the memoir of 1909, used grains of radius 0.367 μm obtained "after prolonged centrifuging", the radius known "to within 1 per cent".[@perrin1916atoms, 107] {{experiment:perrin1909-grains}} To avoid choosing the grains easiest to see, which are slightly larger and "would raise the value of N a little", he "followed the first grain that showed itself in the centre of the field of vision".[@perrin1916atoms, 124]

He gave the results of seven series in one table, by viscosity, grain and number of displacements:[@perrin1916atoms, 123]

| Series | Emulsion | 100 η, poise | Radius, μm | Displacements | N/10²² |
|---|---|---|---|---|---|
| I | gamboge | 1 | 0.50 | 100 | 80 |
| II | gamboge | 1 | 0.212 | 900 | 69.5 |
| III | the same in 35 per cent sugar | 4 to 5 | 0.212 | 400 | 55 |
| IV | mastic | 1 | 0.52 | 1000 | 72.5 |
| V | large mastic grains in urea | 1.2 | 5.50 | 100 | 78 |
| VI | gamboge in glycerine | 125 | 0.385 | 100 | 64 |
| VII | gamboge, very uniform | 1 | 0.367 | 1500 | 68.8 |

The masses ran over a ratio of 15 000 and the viscosities over 125, and N stayed "in the neighbourhood of 70". "This remarkable agreement", Perrin wrote, "proves the rigorous accuracy of Einstein's formula and in a striking manner confirms the molecular theory."[@perrin1916atoms, 123] He adopted N = 68.5 × 10²² from the agreement of series VII with his count of grains settled under gravity.[@perrin1916atoms, 124]

The verdict a century later is statistical. Perrin printed no uncertainty for N. Counting alone sets a floor: N goes as 1/⟨x²⟩, and a mean square of n Gaussian displacements in a plane has a relative spread 1/√n, so 1500 displacements give a standard uncertainty of at least 6.88 × 10²³/√1500 = 0.18 × 10²³. Against the SI's exact N_A = 6.02214076 × 10²³, series VII lies (6.88 − 6.022)/0.18 = 4.8 standard uncertainties away: in tension, between the 3σ within which a measurement agrees and the 5σ beyond which it disagrees. The floor is a floor; the radius, which Perrin gave to within 1 per cent, adds its own uncertainty to N, and the viscosity, inferred from the temperature of the water, adds more. The mean of the seven series, 6.97 × 10²³, with the standard error of its scatter, 0.32 × 10²³, lies 2.95 standard errors from N_A: agrees. {{ref:fig:perrin}} sets the counts beside N_A.

::: figure perrin
{{svg:ch22.perrin_counts}}
Perrin's seven counts of atoms lie 6 to 33 per cent above the SI's exact value, except one; their mean agrees with it at 2.95σ, and his best series stands in tension at 4.8σ. Hollow dots: the seven N of Atoms, 1916, p. 123, in units of 10²³. Blue bar: series VII with the counting floor 0.18 × 10²³. Amber: the mean of the seven with the standard error of their scatter. Green: a computation of 500 grains of 0.367 μm in water of exactly known viscosity, marked ten times at 30 s, 5.93 ± 0.086 × 10²³. Pink: N_A = 6.02214076 × 10²³, exact.
:::

::: example perrin-sigma Perrin's series VII with his radius's uncertainty
Perrin gave his radius of 0.367 μm "to within 1 per cent". The question is how that changes the separation of series VII from N_A, if the 1 per cent is read as one standard uncertainty.

The strategy is to propagate the radius into N, which by {{ref:eq:avogadro}} goes as 1/a, so a relative uncertainty of 1 per cent in a is 1 per cent in N, and to combine it in quadrature with the counting floor, the two being independent.

The radius contributes 0.01 × 6.88 × 10²³ = 0.069 × 10²³. Combined, √(0.18² + 0.069²) × 10²³ = 0.193 × 10²³, and the separation is (6.88 − 6.022)/0.193 = 4.45 standard uncertainties. Read as a bound with a rectangular distribution, 1 per cent gives σ = 0.58 per cent and a separation of 4.67.

The result signifies that series VII stays in tension whatever reading of Perrin's 1 per cent is taken, and that the counting floor dominates the uncertainty he could state. What could close the gap is an error he could not state: a viscosity inferred from a temperature measured beside the slide, or a radius from Stokes's law, which assumes an unbounded liquid while his grains were followed 6 μm above the bottom of the cell.[@perrin1916atoms, 124] Each enters N as a factor, and a 14 per cent error in η a would remove the whole gap.
:::

The shape of the walk tests Einstein's theory without any constant. In a plane the length r of a Gaussian displacement has the distribution of a two-axis Maxwellian speed, its mean √π/2 = 0.8862 of its root mean square. Perrin's 365 displacements of mastic grains of 1909 have a mean of 0.8939 ± 0.0071 of their root mean square, 1.08 standard errors from 0.8862,[@perrin1910brownian, 67–68] and his 500 displacements of 1916, counted in rings a quarter of their root mean square wide, give χ² = 1.54 on 7 degrees of freedom against the Gaussian law.[@perrin1916atoms, 118–119] {{ref:fig:rings}} draws them.

::: figure rings
{{svg:tier12.perrin_rings}}
Perrin's 500 displacements of 30 s (Atoms, 1916, p. 119), counted in rings a quarter of e = 7.84 µm wide, each count with its counting error √n (blue), beside the Gaussian law with his e (pink dots).
:::

Perrin's count did what the kinetic theory had not done before: it made the number of molecules a measured quantity, with an error a microscope could see. Since 2019 N_A = 6.02214076 × 10²³ per mole exactly, by the definition of the mole.[@bipm2019si]

::: sim
`physics/thermodynamics/brownian.py` holds Stokes's drag (A12.85), Einstein's relation and the count read back (A12.86), and refuses an interval whose walk departs from Newton's law for the grain by more than 10⁻³ (A12.87); `Scene.add_brownian_grains` draws each interval's Gaussian step by Box and Muller's transformation from the seeded stream (A12.18, A12.89). [Perrin's grains, marked every 30 s](preset:PERRINS_RINGS) gives the green point of {{ref:fig:perrin}}, ⟨x²⟩ = 35.63 ± 0.52 μm² beside 2Dt = 35.10 μm² and N_A = 5.934 ± 0.086 × 10²³, and its evidence rows set Perrin's series VII (4.77σ, in tension) and the mean of the seven (2.95σ, agrees) from the dataset BROWNIAN, `simulation/datasets/brownian.py`. [Chaudesaigues's grains on one axis](preset:CHAUDESAIGUES_ON_A_LINE) sets Einstein's 54.68 μm² beside Chaudesaigues's 50.2 μm² at 30 s: 0.93σ. [Grains no molecule kicks](preset:GRAINS_NO_MOLECULE_KICKS) bends A12.90: grains that keep their thermal velocity fly 12 cm an axis in 30 s, and the same reading counts 1.3 × 10¹⁵ atoms in a mole.
:::

## Canonical and grand-canonical ensembles, equipartition, and the Gibbs paradox {#sec:partition-gibbs}

Microcanonical state counting Ω(E, V, N) works cleanly for isolated systems, yet most real experiments hold a sample in contact with a large thermal bath at temperature T (and, in chemistry or quantum gases, a particle reservoir at chemical potential μ). Consider a small system S with discrete microstate energies {E_r} exchanging energy with a much larger reservoir R of total energy E_tot = E_r + E_R (E_r ≪ E_tot). Expanding the reservoir's entropy S_R(E_tot − E_r) = k ln Ω_R(E_tot − E_r) to first order in E_r using ∂S_R/∂E_R = 1/T gives

Ω_R(E_tot − E_r) = Ω_R(E_tot) exp(−β E_r),   β = 1 / (k T).

Normalizing over all microstates of S yields the *canonical Boltzmann distribution* and *canonical partition function*

p_r = e^{−β E_r} / Z,   Z(β, V, N) = ∑_r e^{−β E_r}.  {#eq:canonical-z}

Every equilibrium thermodynamic observable drops out as a derivative of the *Helmholtz free energy* F = −k T ln Z:
- Mean energy: ⟨E⟩ = (1/Z) ∑_r E_r e^{−β E_r} = −∂(ln Z)/∂β.
- Energy variance and heat capacity: differentiating ⟨E⟩ once more gives

  ⟨(E − ⟨E⟩)²⟩ = ∂²(ln Z)/∂β² = −∂⟨E⟩/∂β = k T² C_V,  {#eq:fluct-cv}

  directly linking microscopic energy fluctuations to macroscopic heat capacity C_V = (∂⟨E⟩/∂T)_V.
- Allowing both energy and particle number N_r to exchange with a reservoir at chemical potential μ adds +β μ N_r to the reservoir expansion, yielding the *grand-canonical partition function*

  Ξ(β, V, μ) = ∑_{N=0}^∞ e^{β μ N} Z(β, V, N),   ⟨N⟩ = (1/β) ∂(ln Ξ)/∂μ,   P V = k T ln Ξ.  {#eq:grand-z}

In classical continuous phase space (q₁, …, q_f, p₁, …, p_f), the canonical partition function becomes a phase-space integral Z = C ∫ exp(−β H(q, p)) d^f q d^f p, yielding the general *classical equipartition theorem* in three lines of integration by parts.

::: proof General classical equipartition theorem and virial identity
Let x_i and x_j be any two canonical phase-space coordinates (position q_a or momentum p_a) such that H(x) → +∞ at the boundaries of the integration domain. Integrate by parts in x_j:

⟨x_i ∂H/∂x_j⟩ = (1/Z) ∫ x_i (−β⁻¹ ∂/∂x_j e^{−β H}) dΓ = [−(x_i e^{−β H}) / (β Z)]_{boundary} + (1 / (β Z)) ∫ (∂x_i/∂x_j) e^{−β H} dΓ.

The boundary term vanishes because e^{−β H} → 0 at the limits, and ∂x_i/∂x_j = δ_{ij}, leaving

⟨x_i ∂H/∂x_j⟩ = δ_{ij} k T.  {#eq:general-equipartition}

In particular, for every independent quadratic term c x_i² in H (whether translational p_x²/(2 m), rotational L_z²/(2 I), or harmonic potential ½ κ q²), x_i ∂H/∂x_i = 2 c x_i², proving ⟨c x_i²⟩ = ½ k T identically—the exact foundation for the ideal-gas heat capacity of Chapter 22 and the classical Rayleigh–Jeans paradox of Chapter 32.
:::

Now evaluate Z for N non-interacting monatomic ideal-gas atoms of mass m inside a box of volume V, with phase-space cell size h^{3N} (fixed later by quantum mechanics in Chapter 32, where each state occupies volume h³). Each of the 3 N momentum integrals evaluates to ∫_{−∞}^∞ exp(−β p²/(2 m)) dp = √(2π m k T), and each of the N spatial integrals gives V. Dividing by the *thermal de Broglie wavelength* λ_th = h / √(2π m k T) yields

Z_dist = V^N / λ_th^{3N}.

Compute the entropy S = −(∂F/∂T)_V = k ln Z + (3/2) N k:

S_dist = N k [ln(V / λ_th³) + 3/2].

Test this formula against *extensivity*—the Gibbs paradox (1875). Double the system by removing a partition separating two identical boxes of the same gas at identical (T, P), so N → 2 N and V → 2 V. Physically, nothing irreversible happened (reinserting the partition restores the original state), so the entropy must simply double: S(2 N, 2 V) = 2 S(N, V). Yet S_dist jumps spuriously by ΔS_mix = 2 N k ln 2 > 0! Why? Because Z_dist treated the N identical atoms as *distinguishable* labelled balls, overcounting every physical microstate by all N! permutations of identical particles. Dividing Z by N! (Gibbs's indistinguishability factor, grounded fundamentally in quantum exchange symmetry in Chapter 35) and applying Stirling's approximation ln(N!) ≈ N ln N − N yields the exact *Sackur–Tetrode equation* (1912):

Z = (1 / N!) (V / λ_th³)^N   ⟹   S = N k [ln((V / N) (2π m k T / h²)^{3/2}) + 5/2].  {#eq:sackur-tetrode}

Because V / N is strictly intensive, S(λ N, λ V, T) = λ S(N, V, T) holds identically, ΔS_mix vanishes for identical gases (while remaining 2 N k ln 2 for two *distinct* gases like argon and neon), and precision calorimetric measurements of monatomic argon and mercury vapour agree with {{num:eq:sackur-tetrode}} to better than 0.2 per cent—giving a macroscopic thermodynamic measurement of Planck's constant h straight from vapour-pressure curves!

## What entropy establishes {#sec:conclusion}

Carnot's bound on engines needs a function of state, and Clausius named it entropy: dS = dQ/T along a reversible path, and ΔS ≥ 0 for an isolated system. Boltzmann identified it with a count, S = k ln W, and the identification is exact where the count can be made: two Einstein solids drift to the share of quanta with the most arrangements, and the temperature defined by 1/T = dS/dU is the one that becomes equal. The second law is a tendency of the count, with fluctuations of relative size 1/√N, visible for ten balls and for a grain in water, invisible for a mole. Every state of a bounded system returns, after a time that for a hundred balls and a tick a nanosecond is 4 × 10¹³ years. The laws of motion run backwards, and a model whose arithmetic is exact, Kac's ring, runs back to its start; a gas of discs runs back only while its arithmetic holds its places, a horizon of about five collisions in binary64, each collision multiplying the miss by about a thousand. Maxwell's demon is defeated by the cost of forgetting, k T ln 2 a bit. And the wandering of a grain, which the second law in Clausius's form forbids and in Boltzmann's requires, counted the molecules to within the errors of Perrin's radii and viscosities.

::: sim
[Electrons faster than light](preset:HOT_ELECTRON_GAS) draws 10 000 electrons at 10⁹ K moving in a plane: 520 move faster than light, beside 515.6 ± 22.1 expected, the fastest at 1.732 c; `tests/test_tier12_hot_electron_gas.py` asks that none do, and fails, Tier 12's trigger to leave.
:::

The chapter leaves Newton's mechanics intact. Its molecules move as Newton's laws say, at any speed the distribution of Maxwell and Boltzmann gives them; a gas of electrons at 10⁹ K holds 11.5 per cent of them faster than light, and 5.2 per cent when they move in a plane. How mechanics must change so that no body passes the speed of light, and what that does to energy, momentum and the distribution of speeds, is the question of Part VI.

## Problems

::: problem log-additive conceptual
Explain why the entropy of two systems side by side must be the logarithm of the count of their joint arrangements, up to a constant factor, and what would go wrong if S were defined as W itself.
::: shows
Independent arrangements multiply, W = W₁W₂; an additive S needs f(W₁W₂) = f(W₁) + f(W₂), whose continuous solutions are c ln W; S = W would make the entropy of two litres of gas the product of the two litres', and a temperature from dS/dU would depend on the other system.
:::

::: problem kac-correlation conceptual
In Kac's ring, the count {{ref:eq:kac-count}} gives −0.8 at tick 1 exactly, and departs from the run at tick 3. Explain why the first tick agrees exactly and why the departure appears by tick 2 or 3.
::: shows
At tick 1 every ball is white and has crossed exactly one edge, so the black share is the marked share, which equals μ by construction; at tick 2 a ball's colour depends on the edge behind it, which another ball has just crossed, so colour and mark are correlated and the assumption of independence fails.
:::

::: problem demon-memory conceptual
A demon who never resets its memory draws k T ln 2 of work a turn from one bath. Explain where the entropy the bath loses goes, and why the second law is safe for any demon with a finite memory.
::: shows
The memory's record of n bits has 2ⁿ possible contents, entropy n k ln 2, equal to the bath's loss; a finite memory fills, and resetting each bit gives at least k T ln 2 of heat by {{ref:eq:landauer}}, returning the work.
:::

::: problem urn-relaxation derivation
Derive {{ref:eq:urn-relaxation}} from the chance that a tick moves a ball out of the first urn, and show that the spread of n about N/2 in the long run is √N/2.
::: shows
⟨n⟩_(t+1) = ⟨n⟩_t − ⟨n⟩_t/N + (1 − ⟨n⟩_t/N); the fixed point N/2 and the factor (1 − 2/N) a tick; the stationary distribution C(N, n)/2^N, binomial with p = ½, variance N/4.
:::

::: problem einstein-relation derivation
Derive {{ref:eq:einstein-relation}} for grains in the Earth's pull, f = −m′g with m′ the grain's mass less the water it displaces, and show that it predicts the grains' density to fall by e over the height k T/(m′g). Find that height for grains of radius 0.367 μm whose density exceeds water's by 0.2 g/cm³, at 293 K.
::: shows
Balance −D dn/dz − n m′g/ζ = 0 with n ∝ e^(−m′gz/kT); m′ = (4/3)π a³ × 200 kg/m³ = 4.14 × 10⁻¹⁷ kg; k T/(m′g) = 9.96 μm.
:::

::: problem horizon-derive derivation
Derive {{ref:eq:one-collision}} for a disc of diameter σ striking a fixed disc of the same diameter at an impact parameter b, and show that the outgoing angle changes by about 2δ/(σ cos θ) when b changes by δ, θ the angle between the line of centres and the incoming velocity. Explain why the mean over impacts exceeds 2/σ.
::: shows
The angle of reflection about the line of centres is π − 2θ with sin θ = b/σ; dθ/db = 1/(σ cos θ), so the outgoing direction changes by 2δ/(σ cos θ); the mean of 1/cos θ over b uniform in (−σ, σ) is ½∫₋₁¹ du/√(1 − u²) = π/2, the grazing impacts weighing most, so the mean turn is π δ/σ.
:::

::: problem szilard-derive derivation
Derive {{ref:eq:szilard}} from the time a molecule of speed v takes between strikes on the partition at distance x, averaging over a Maxwellian distribution on one axis, and show that a partition inserted at a share p of the length gives on average k T [p ln(1/p) + (1 − p) ln(1/(1 − p))] a turn.
::: shows
The force 2 m v/(2x/v) = m v²/x averaged to k T/x; the work k T ln(1/p) if the molecule is found in the share p, with chance p; the mean is the binary entropy times k T, largest at p = ½.
:::

::: problem mole-fluctuation estimate
Estimate the spread of the number of molecules in a cubic micrometre of air at 1 atm and 293 K, and the relative spread. At what size of box does the relative spread reach 1 per cent?
::: shows
n = P/(kT) = 2.5 × 10²⁵ m⁻³, so 2.5 × 10⁷ molecules in 1 μm³ and a spread of √N = 5000, 2 × 10⁻⁴; 1 per cent needs N = 10⁴, a cube of side (10⁴/2.5 × 10²⁵)^(1/3) = 74 nm.
:::

::: problem perrin-viscosity estimate
Perrin's series VII at 6.88 × 10²³ lies 14 per cent above N_A. Let the viscosity of water near 20 °C fall by a share β for each kelvin the water warms. Find, in terms of β, the error in the measured temperature that would account for the whole gap through the viscosity alone, and say what a value of β of a few per cent a kelvin implies.
::: shows
N goes as 1/η, so η must be 14 per cent too low, which a reading 0.14/β kelvins too warm gives; with β of a few per cent that is several kelvins, more than a thermometer beside the slide errs, so the radius and the counting floor carry most of the gap.
:::

::: problem landauer-computer estimate
Suppose a processor at 330 K erases 10¹⁸ bits a second and dissipates 100 W. Find the least power Landauer's bound sets, and the ratio of the dissipation to it.
::: shows
k T ln 2 at 330 K is 3.16 × 10⁻²¹ J; times 10¹⁸ s⁻¹ is 3.2 mW; the processor dissipates about 3 × 10⁴ times the bound.
:::

::: problem reverse-run computational
Repeat the reversal of {{ref:fig:reversed}} with the discs half the size, 0.17 nm across, in the same box. Predict the change in Λ from {{ref:eq:one-collision}} and in the horizon from {{ref:eq:horizon}}, then measure both.
::: shows
λ doubles and σ halves, so 2λ/σ grows by four and ln Λ₁ by ln 4 = 1.39; if the gas's rate stays near twice the one-disc rate, ln Λ grows by about 2.8 to near 9.8, while ln(σ/(εL)) falls by ln 2; c_h falls to about 3.3 collisions, though each collision takes twice as long.
:::

::: problem solids-run computational
Count two solids of 30 and 20 oscillators sharing 10 quanta: list Ω_A Ω_B for every q_A, the most probable q_A and its share of all arrangements, and run random hops for 10 000 ticks to compare the share of time at each q_A with the exact shares by χ².
::: shows
The table from C(q + 29, q) C(29 − q, 10 − q), total C(59, 10); the peak at q_A = 6 with its share; the χ² over the eleven macrostates, merged where fewer than five are expected, near the number of degrees of freedom, the hops being correlated from tick to tick.
:::

## Further reading

- S. Carnot, *Réflexions sur la puissance motrice du feu* (Paris, 1824): the argument for the bound of {{ref:eq:carnot}}, in the language of caloric.
- R. Clausius, *The Mechanical Theory of Heat*, ed. T. A. Hirst (London, 1867), the Ninth Memoir: entropy named, and the two laws of the universe.
- J. Uffink, "Boltzmann's Work in Statistical Physics", *The Stanford Encyclopedia of Philosophy* (revised 2024): the H-theorem, the combinatorial argument of 1877, and the objections of Loschmidt and Zermelo, with translations.
- O. Maroney, "Information Processing and Thermodynamic Entropy", *The Stanford Encyclopedia of Philosophy* (2009): Szilard's engine, Landauer's principle and the dispute over them.
- M. Kac, *Probability and Related Topics in Physical Sciences* (1959), chapter III: the ring, and the recurrence of Ehrenfest's urns.
- A. Einstein, *Investigations on the Theory of the Brownian Movement*, ed. R. Fürth, trans. A. D. Cowper (1926; Dover, 1956): the five papers, with Fürth's notes.
- J. Perrin, *Atoms*, trans. D. Ll. Hammick (London, 1916), §§ 67–75, and *Brownian Movement and Molecular Reality*, trans. F. Soddy (London, 1910).
- D. V. Schroeder, *An Introduction to Thermal Physics* (2000), chapters 2 and 3: Einstein's solid counted, and temperature from the count.
- MIT 8.333 Statistical Mechanics I, Mehran Kardar, Lectures 1, 2 and 7: Carnot engines, Clausius's theorem, the H-theorem and its objections.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, vol. 1, chapters 41 (the Brownian movement) and 44 to 46 (the laws of thermodynamics, and ratchet and pawl).
