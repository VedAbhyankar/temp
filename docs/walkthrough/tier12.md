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

Load **A demon paid nothing** (`DEMON_PAID_NOTHING`), a universe that bends A12.83: the lower plot stays at zero, every erasure free, and the turns come every 1 µs. After 1000 turns the work is 0.994 ± 0.005 k T ln 2 a turn and so is the net: 0.994/0.005 = 187 standard errors from zero. The second law fails, and only where Landauer's price was removed.

## 11. Brownian grains

Load **Perrin's grains, marked every 30 s** (`PERRINS_RINGS`). Each step is one interval of 30 s. The panel's upper plot is the mean square distance from the start, in µm², with the dashed line at 4 D t; the lower, N_A read from every displacement so far, in units of 10²³. By hand: ζ = 6π × 1.0 × 10⁻³ × 0.367 × 10⁻⁶ = 6.918 × 10⁻⁹ kg/s; D = 1.380649 × 10⁻²³ × 293.15 / 6.918 × 10⁻⁹ = 5.851 × 10⁻¹³ m²/s; 4 D t = 70.21 µm² at 30 s. The run report prints the axis mean square: 37.76 ± 1.7 µm² at 30 s (500 displacements), 35.63 ± 0.52 at 300 s (5000), against 2 D t = 35.10. The rings, each e/4 = 2.09 µm wide, hold 310, 808, 1048, 1006, 765, 509, 290, 152 and 112 displacements at 300 s against 302.9, 803.1, 1045.1, 1009.5, 791.3, 521.1, 293.1, 142.3 and 91.6: χ² = 6.62 on 8 degrees. The evidence rows: Gauss's √π/2 = 0.8862 beside Perrin's 0.8939 ± 0.0071 (agrees, 1.08 σ); the SI's N_A beside Perrin's series VII, 6.88 ± 0.18 × 10²³, the sigma a counting floor estimated from his 1500 displacements (in tension, 4.77 σ), and beside his seven series' mean, 6.97 ± 0.32 × 10²³ (agrees, 2.95 σ).

Load **Chaudesaigues's grains on one axis** (`CHAUDESAIGUES_ON_A_LINE`): a line of 2000 grains. The upper plot rises straight through 54.7, 109.4, 164.0 and 218.7 µm² at 30, 60, 90 and 120 s; the run reaches 208.8 µm² at 120 s. The evidence row sets Einstein's k T t/(3π η a) = 54.68 µm² beside Chaudesaigues's 50.2 ± 4.8 µm²: 0.93 σ, agrees.

Load **Brownian grains in three axes** (`BROWNIAN_GRAINS_IN_SPACE`): the sandbox draws the grains' projection on the plane of x and y. At 300 s each axis's mean square is 35.20 ± 0.29 µm² and N_A = 6.007 ± 0.049 × 10²³.

Load **Grains no molecule kicks** (`GRAINS_NO_MOLECULE_KICKS`), a universe that bends A12.90. The upper plot leaves its axes at once: 3.15 × 10¹⁰ µm² at 30 s, nine times that at 90 s. By hand: m = 4/3 π (0.367 × 10⁻⁶)³ × 1200 = 2.485 × 10⁻¹⁶ kg, √(kT/m) = 4.04 mm/s, 12.1 cm an axis in 30 s; the run reads 12.6 cm.

## 12. Heat across a gas

Load **Heat across a gas, at two densities** (`FOURIERS_LAW`): two long boxes of argon discs, each between a wall at 450 K on the left and one at 150 K on the right. Run to 12 ns (240 steps). The discs are coloured by speed: the left of each box is lighter, faster. The run report gives ten slabs per gas; in the denser gas, 394.6, 374.4, 362.3, 338.4, 319.0, 291.0, 265.3, 247.7, 226.8 and 191.7 K. The first two and the last two lie within two free paths, 18.9 nm, of a wall and are left out. The heat per second per metre of wall is 0.01702 ± 0.0012 W/m. Θ = ⅔ T^(3/2) falls by 2.686 × 10¹⁰ K^(3/2)/m, so c = 0.01702 / 2.686 × 10¹⁰ = 6.34 × 10⁻¹³ W/K^(3/2), and κ = c √300 = 1.098 × 10⁻¹¹ W/K, beside Chapman and Enskog's 1.145 ± 0.10. The thinner gas gives 0.93 ± 0.12. The evidence rows: Maxwell's air changed its viscosity by −0.012 ± 0.008 from 0.54 to 29.3 inches of mercury; kinetic theory's zero agrees (1.50 σ), and a viscosity in proportion to the density, 53.6, disagrees.

## 13. Fluctuations

Load **Molecules in half a box** (`COUNTS_IN_HALF_A_BOX`): two boxes of 400 discs, a large one and a crowded one. The run report counts the discs in each left half: the means sit at 199.93 and 202.13. The variances, 92.2 ± 19 and 52.5 ± 8.3, stand beside 100 S(0): by hand at the crowded box's packing of 0.15, d(ηZ)/dη = (1 + 3 × 0.0225/8)/0.7225 + 2 × 0.15 × (1 + 0.0028)/0.614125 = 1.3958 + 0.4899 = 1.8857, S(0) = 0.5303, and at the reachable box's 0.1568, 0.5144; the prediction spans 51.4 to 53.0, plus 3 percent. Load **Molecules in half a box, in space** (`COUNTS_IN_SPACE`): 56.1 ± 4.3 against 64.66 ± 4.7.

## 14. Spins

Load **Spins below, at and above t_c** (`ISING_ORDER_AND_DISORDER`). Three lattices of 32 × 32 spins, dark for up and light for down. The cold one stays dark; the critical one is a froth of patches of every size; the hot one is a salt and pepper. Each panel's plots are the energy and the magnetization per spin. At 1.5 ns the energies read −1.8598 ± 0.0020, −1.423 ± 0.032 and −0.7440 ± 0.0026 J a spin beside Kaufman's −1.859304, −1.434001 and −0.745148.

Load **Metropolis against every state counted** (`ISING_EVERY_STATE_COUNTED`): the 4 × 4 square at kT/J = 2.5 reads an energy −1.3697 ± 0.0089 beside the count's −1.379116, and a heat capacity, from the energy's wandering, 0.815 ± 0.010 beside 0.812515.

Load **Yang's magnetization, and beta = 1/8** (`ISING_SPONTANEOUS_MAGNETIZATION`). By hand at kT/J = 2: sinh(1) = 1.175201, its fourth power 1.907413, 1 − 1/1.907413 = 0.475735, and its eighth root 0.911319. The run reads 0.9112 ± 0.0035.

Load **A magnet remembers its field** (`ISING_HYSTERESIS`). Watch the cold lattice: it stays dark while the field turns negative, and turns light at once when the field is strong; on the way back it stays light at h = +0.43, while the hot lattice has already turned.

Load **Domains coarsen after a quench** (`ISING_QUENCH`): patches of dark and light form within ten sweeps and grow. The energy's excess over −1.99716 is 0.364 at 10 sweeps, 0.182 at 50 and 0.085 at 200; domains of about 4/0.364 = 11, 22 and 47 sites.

Load **Single flips slow down at t_c** (`ISING_CRITICAL_SLOWING_DOWN`): the Metropolis lattice's magnetization plot creeps; the Wolff lattice's jumps between + and −. Their energy errors after 3800 samples are 0.0099 and 0.0016.

Load **A chain of spins never orders** (`ISING_CHAIN_NEVER_ORDERS`): a ring of 256 spins, drawn as a row, breaks into domains about 13 sites long. Its energy −0.8496 ± 0.0018 beside −tanh(1.25) = −0.848284.

Load **Binder's cumulant at Onsager's t_c** (`ISING_ONSAGERS_TEMPERATURE`): three lattices at 2.269185, each a froth of every size. At 15 ns the run report gives U = 0.6129 ± 0.0010, 0.6096 ± 0.0013 and 0.6110 ± 0.0007: the same at every size, where the heat capacities grow, 1.143, 1.550 and 1.848.

Load **Spins in three axes** (`ISING_IN_SPACE`): the sandbox draws one plane of each 16³ cube. At 0.5 ns the cold cube is dark with specks, ⟨|m|⟩ = 0.750; the critical one shows clusters of every size, susceptibility 16.4 ± 1.0; the hot one is noise. The evidence row sets Weiss's K_c = 1/6 beside 0.221654626: disagrees.

Load **Spins in four axes** (`ISING_FOUR_AXES`): the sandbox draws one plane of each 8⁴ lattice. At kT/J = 6.68 the plane shows clusters of every size, Binder's cumulant 0.372 ± 0.019; at Weiss's 8 it is noise.

## 15. A gas whose molecules never meet

Load **A gas whose molecules never meet** (`MOLECULES_NEVER_MEET`), a universe that bends A12.3: 400 discs at 337.2 m/s, all one colour, keep that colour, since a disc's colour is its speed and nothing changes a speed. Load **One speed becomes a spread of speeds** (`MAXWELL_BOLTZMANN_FROM_ONE_SPEED`) beside it: the colours spread within 0.1 ns.

## 16. The trigger: electrons faster than light

Load **Electrons faster than light** (`HOT_ELECTRON_GAS`). The run report reads 520 of 10 000 electrons faster than c, beside e^(−m c²/2kT) × 10 000 = 515.6 ± 22.1, the fastest at 1.732 c. By hand: m c²/k = 9.1093837 × 10⁻³¹ × 8.987552 × 10¹⁶ / 1.380649 × 10⁻²³ = 5.9299 × 10⁹ K, half of it over 10⁹ K is 2.96495, and e^(−2.96495) = 0.05157. Tier 13b begins here.
