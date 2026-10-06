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
