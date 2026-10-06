# Walkthrough: Tier 12, statistical mechanics and thermodynamics

Open the sandbox, `python3 -m viz`. A scene that holds statistical systems shows them in the systems view, one panel for each: a heat engine's P-V diagram above a histogram of its molecules' velocities, a lattice's spins as dark and light squares. Every number below is read with `python tools/run_preset.py KEY`.

## 1. An engine made of molecules

Load **An engine made of molecules** (`CARNOT_ENGINE`) and press Run.

The panel's upper plot is the P-V diagram of a cylinder of 1000 argon atoms. The horizontal axis is the piston's place L, from 1 µm to 2.83 µm; with the cross-section fixed, L stands for the volume and the force on the piston for the pressure. The dashed curve is the quasi-static Carnot cycle the calculator gives (A12.71): the upper isotherm at 600 K, F = N k T/L = 1000 × 1.380649 × 10⁻²³ × 600 / 10⁻⁶ = 8.28 × 10⁻¹² N at 1 µm; the adiabat F L³ kept, down to 2.83 µm; the lower isotherm at 300 K; the second adiabat back up. The solid line is the run: each step's impulse on the piston over the step's 10 ns. It scatters about the dashed curve, since 1000 atoms deliver a few thousand kicks a step, and the scatter of a count n is √n.

The lower plot is a histogram of the atoms' velocities along the axis. The curve is Maxwell and Boltzmann's normal distribution of spread √(kT/m) at the gas's temperature; at 600 K, √(1.380649 × 10⁻²³ × 600 / 6.6335 × 10⁻²⁶) = 353 m/s. The bars follow it, since every atom that leaves the hot wall leaves with a velocity drawn at the wall's temperature.

The title line gives the turns. At t = 2.09 µs the first turn ends with efficiency 0.452; at 8.4 µs the scene stops after four, and their mean is 0.477 ± 0.009, which agrees with Carnot's 1 − 300/600 = 0.5 at 2.55 standard errors (A12.76). The run report prints the books: dU = Q − W = 1.116090336 × 10⁻¹⁹ J, within a rounding bound of 1.1 × 10⁻²⁹ J (A12.73).

## 2. Slow and fast

Load **Slow is efficient, fast is powerful** (`CARNOT_SLOW_AND_FAST`). Three panels: pistons at 35, 7 and 1.4 m/s. The fast engine's run path is a fat loop inside the dashed cycle: on its expansion the gas pushes less than the isotherm, on its compression more, and the loop's area, the work, shrinks. At 7.9 µs the efficiencies read 0.276 ± 0.012, 0.437 ± 0.011 and 0.497 ± 0.043; the powers 3.3 × 10⁻¹², 1.6 × 10⁻¹² and 4.1 × 10⁻¹³ W.

## 3. Stirling's and Otto's cycles

Load **Stirling's engine without a regenerator** (`STIRLING_ENGINE`). The dashed cycle has two vertical sides: heating and cooling at fixed volume. The four turns average 0.3665 ± 0.0049 beside the calculator's 0.367; Carnot's 0.5 lies 27 standard errors away, the heat lost by heating gas at 300 K from a bath at 600 K.

Load **Otto's engine and its compression ratio** (`OTTO_ENGINE`). No isotherm: two adiabats between 1 µm and 2 µm and two vertical sides. Each turn reads 0.750 to four places, as 1 − 2⁻² requires for γ = 3.

## 4. Real plants

Load **Three power stations and Carnot's bound** (`POWER_STATIONS`). The engine runs between West Thurrock's 838.15 K and 298.15 K and averages 0.628 ± 0.020 against Carnot's 0.644. The evidence rows set each plant's observed efficiency beside Carnot's bound, 7.9, 6.0 and 10.3 standard deviations above, and beside Curzon and Ahlborn's 1 − √(T_c/T_h), within 1.2.

## 5. The limit: molecules that never meet

Load **A universe where molecules never meet** (`ENGINE_WITHOUT_COLLISIONS`). The atoms move in three axes and pass through one another. Watch the histogram: it holds the motion along the axis alone, and after the first adiabatic expansion it has narrowed to the spread of 75 K while the run report gives the motion across the axis at 600 K. The run path leaves the dashed cycle on the first adiabat and stays off it for the rest of the run, and from the second turn on, both baths receive heat while the piston does work on the gas. The engine of section 1 works because its atoms have one axis to share their energy in; atoms in space need collisions to share theirs.

## 6. Entropy counted

Load **Two solids share their energy** (`TWO_EINSTEIN_SOLIDS`). The panel's upper plot is q_A, the quanta in the first solid, tick by tick; the lower is ln W, the logarithm of the pair's arrangements in that macrostate. At tick 0, q_A = 100 and ln W = 221.57. Press Run: by tick 10, q_A = 79 and ln W = 257.68; by tick 50, 63 and 264.28. The lower plot rises steeply and flattens just under 264.42, the peak at q_A = 60 computed from the exact table C(q + 299, q) C(99 − q + 200, 100 − q). At tick 2000 the title gives the second half's mean, 60.96 ± 1.0.

Load **Every arrangement counted** (`SMALL_SOLIDS_COUNTED`). Three oscillators a side and six quanta: the upper plot jumps between 0 and 6, and visits 6, the start, about once in 17 ticks, as 28 of the 462 arrangements require.

## 7. Urns and fluctuations

Load **Ehrenfest's urns empty one into the other** (`EHRENFEST_URNS`). The dashed curve is 50 + 50 × 0.98^t; the run follows it down, 81 at tick 25 beside 80.2, and then wanders about 50 by about 5. Load **Fluctuations shrink as one over root N** (`FLUCTUATIONS_SHRINK`): three panels whose wandering, as a share of N, is 16, 5 and 1.7 percent. Load **Every state returns** (`EHRENFEST_RECURRENCE`): the ten-ball urn's upper plot touches 10 again and again, 25 times in 20 000 ticks.

## 8. The arrow, and the ring run backwards

Load **Kac's ring: an arrow, and its return** (`KAC_RING`). The dashed curve is Boltzmann's −0.8^t. The run follows it for three ticks (−0.800, −0.660, −0.550 beside −0.800, −0.640, −0.512), falls to near zero by tick 10, and stays there, ln W within a few units of 1382.27. At tick 1999 it reads −0.800 again and at tick 2000 it plunges to −1: every ball white. Load **Kac's ring run backwards** (`KAC_RING_BACKWARDS`): the ring is turned round at tick 100, and the plot from 100 to 200 is the mirror of the plot from 0 to 100, ending at −1 at tick 200.

## 9. Liquid and vapour

Load **A gas condensed on an isotherm** (`VAN_DER_WAALS_ISOTHERM`). The panel is a P-V diagram in critical units: the solid curve is the isotherm at t = 0.9 with Maxwell's level line at p = 0.647, the dashed curve the loop it replaces, the dotted curve the coexistence dome, and the blue dot the fluid. Press Run. Until v = 2.349 the dot climbs the vapour branch (p = 0.5525 at v = 3.125, t = 25 s); from there it runs level, the title's liquid share rising, 0.057 at t = 50 s and 0.558 at 75 s; past v = 0.603 it climbs the steep liquid branch to p = 2.40.

Load **Carbon dioxide and van der Waals's equation** (`ANDREWS_CARBON_DIOXIDE`): the same run at 273.15 K, its pressure read in pascal by the run report, level at 4.7311 MPa. The evidence rows give van der Waals's critical density 208.7 σ from the measured one. Load **Andrews's continuity** (`CONTINUITY_OF_STATES`): two dots, one crossing the dome, one going over its top through t = 1.1, meeting at v = 0.55. Load **The critical isotherm** (`CRITICAL_ISOTHERM`): the dot at t = 1 crosses v = 1 at t = 80 s where its curve runs level.

## 10. Maxwell's demon

Load **Szilard's engine and the price of a bit** (`SZILARD_ENGINE`). Each step is one turn. The upper plot is the running mean of the work, in units of k T ln 2 = 2.871 × 10⁻²¹ J, with the dashed line at 1; the lower, the running mean of the erasure's cost. Both wander widely over the first turns (1.022 and 0.992 after 10) and settle to 0.994 and 1.013 after 1000; the title's net reads −0.019 ± 0.007. Load **A demon who never forgets** (`DEMON_WHO_NEVER_FORGETS`): the lower plot stays at zero, no erasure, and the work settles at 0.996: the demon's profit, paid for by the 1000 bits it keeps. Load **Szilard's engine in a hurry** (`SZILARD_IN_A_HURRY`): the two panels' curves part from 1, the faster engine's work near 0.60 and its erasure near 1.33.
