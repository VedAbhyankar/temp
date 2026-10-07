# Walkthrough: Tier 11b, induction and circuits

Open the sandbox, `python3 -m viz`. Tier 11b adds two things to it. The drawer's Readings gains a **Circuits** page, offered whenever the scene holds a ring or a coil: a row for each circuit with its current and every term of its loop law, the EMF, R I, L dI/dt + M dI′/dt and q/C, its flux and its field's energy, and above the table the energy account, the what ifs and the quasi-static ratio. The Show menu gains **Induced E: loops round a changing B**, drawn on the plane wherever a ramped solenoid sits. Every number below is read with `python tools/run_preset.py KEY --at …`, the same readings the sandbox shows.

## 1. A magnet carried into a ring

Load **A magnet carried into a copper ring** (`MAGNET_INTO_A_RING`). The view is a line along the ring's axis: the magnet at 0.2 m, moving toward the ring at 0 at 1 m/s. Open Readings, then Circuits. At t = 0 the ring reads 0 A: nothing has changed yet.

Press Play and pause near t = 0.1 s, with the magnet at 0.1 m. The Circuits row reads I = −15.5687 mA and EMF = −26.9753 μV. Work the EMF by hand. The flux through a ring of radius a = 0.05 m from a dipole p = 1 A m² at z = 0.1 m is Φ = μ₀ p a²/(2 (a² + z²)^(3/2)) = 1.12397 μWb, and its slope is |Φ′| = (3/2) μ₀ p a² z/(a² + z²)^(5/2) = 26.9753 μV per m/s; at 1 m/s that is the EMF. The ring's resistance is 1.72414 mΩ, so ℰ/R = 15.646 mA. The current trails that by 0.077 mA, which is τ = L/R = 0.15457 ms times the current's own rate of change: the coil's lag. The column R I reads −26.84 μV and L dI/dt + M dI′/dt the rest of the EMF, −0.13 μV.

Run on to the stop at 0.175 s, the magnet at z = a/2 = 2.5 cm, where the EMF peaks at −215.802 μV. The current reads −125.157 ± 0.0011 mA beside ℰ/R = 125.165 mA. The heading reads the account: heat 647.6 nJ against −649.5 nJ of work by the push on the magnet, the field holding 2.087 nJ, kept. The quasi-static ratio reads 6.67 × 10⁻⁹.

## 2. Lenz reversed

Load **Lenz's law reversed** (`LENZ_REVERSED`). The heading names the what if: Lenz's law reversed (A11.21). Step to 0.5 ms: the ring carries −0.383 A, 25 times what our universe gives at this place, and the account reads BROKEN, gap −36.4 nJ. Step on to 2 ms: −6543 ± 58 A, 5.704 J of heat from 27.9 μJ of work. The current grows as e^(t/τ), doubling every 0.107 ms. The Environment's Laws read energy withheld, "Lenz's law reversed (A11.21): the induction makes or loses energy".

## 3. Faraday's ring

Load **Faraday's ring, in air** (`FARADAYS_RING`). Two rows in Circuits: the battery's coil and the galvanometer's coil, 5 cm apart. The battery is joined at t = 0 and broken at 2 ms.

| Pause at | Battery's coil | Galvanometer's coil |
|---|---|---|
| 0.1 ms | 0.277 A | −18.28 mA |
| 0.5 ms | 0.5568 A | −6.82 mA |
| 1.9 ms | 0.579996 A | −3.4 μA |
| 2.1 ms | 0.3006 A | +18.34 mA |

Check the steady current by hand: 1 mV over 1.72414 mΩ is 0.58000 A. Check the pulse's charge: M ΔI₁/R = 24.704 nH × 0.58 A/1.72414 mΩ = 8.31 μC, the same at make and at break. At the stop the account reads the battery's 1.07035 μJ against 1.06977 μJ of heat.

## 4. The transformer

Load **A transformer of two coils in air** (`TRANSFORMER`). Ten turns at 0, a hundred turns at 0.01 m into 100 Ω, driven by 1 V at 100 000 rad/s. Run to 2 ms. The secondary's current peaks at 16.595 mA over the last period, 1.6595 V across the load. The steady value is 1.6523 V: the coupling in air is k = 0.4041, so the ideal ratio of 10 is far off.

## 5. The bar on rails

Load **The eddy brake: a bar on rails** (`BAR_ON_RAILS_BRAKES`). The plane shows the bar at the origin moving at 2 m/s. Run to 0.1 s: v = 0.736127 m/s beside 2/e = 0.735759 m/s. Open the Environment's Laws: energy reads kept, "counting the rings' field energy and Joule heat, less the sources' work". The kinetic energy is 0.0270941 J and the Joule heat 0.173047 J; the two fall short of 0.2 J by 1.41 × 10⁻⁴ J, the one step between an EMF and its push (A11.31). Momentum reads changing, as the environment allows: the rails push from outside. Run on to 0.5 s: x = 0.198854 m of the 0.2 m the bar will coast.

## 6. A magnet falling down a copper pipe

Load **A magnet falling down a copper pipe** (`MAGNET_DOWN_A_COPPER_PIPE`). The magnet starts at rest on the Earth. At 5 ms it falls at 3.469 cm/s; at 0.1 s at 6.532 cm/s, its terminal speed. The Evidence page sets the time this speed gives for Levin's 1.7 m pipe, 26.0 s, beside their 22.9 s, undecided: their time has no stated uncertainty, and the magnet's moment is chosen. In the Environment switch induction off and run again: the magnet falls 4.9 cm in 0.1 s.

## 7. The generator

Load **A ring spun in a field: the generator** (`SPINNING_RING_GENERATOR`). Pause at 25 ms, with the EMF at its peak of 24.674 mV: the Circuits row reads 14.275 ± 0.005 A, below the amplitude 14.294 A by the factor cos 2.78°, the lag atan(ωL/R). At the stop, 40 ms, two turns, the heat is 7.0456 mJ: a mean of 0.17614 W.

## 8. The circuit as Tier 9's oscillator

Load **Energy sloshing between a coil and a capacitor** (`LC_SLOSH`). The Circuits row reads (lumped), with a charge of 1 μC and q/C = 1 V. Step 100 times to 50 μs, a quarter period of 198.692 μs: I = −31.6211 mA, q/C = −0.0103 V, and the column L dI/dt + M dI′/dt reads +0.0103 V, cancelling it, as the loop law requires with no EMF and no resistance. The field's energy reads 0.499947 μJ of the 0.5 μJ the capacitor began with. Step on to 199 μs: q = 0.999954 μC, back where it began, and the account reads kept with no heat.

Load **A circuit driven at its resonance** (`RLC_RESONANCE`) and run to 2 ms: I = 40.19 mA with the drive at 402.0 mV, and R I equal to the EMF, the coil's and the capacitor's columns cancelling: at resonance the reactances ωL and 1/(ωC) are both 31.623 Ω.

## 9. The betatron, and a field with no source

Load **The betatron** (`BETATRON`). Switch on Show, Induced E. The plane shows two dashed circles, the core at 5 cm rising at 225 T/s and the guide field at 0.2 m rising at 100 T/s, and arrows all running clockwise round the axis. The arrows close on themselves: no charge sits at either end of any line. The key at the bottom left reads the deepest |E|.

Read one arrow by hand. At the proton's place, 7.5 cm from the axis, the guide field gives (r/2) Ḃ_g = 3.75 V/m and the core, from outside it, R₀² Ḃ_c/(2r) = 3.75 V/m: 7.5 V/m in all. Press Play. At 0.05 ms the proton is 0.0750022 m from the axis at 35 920.1 m/s, the calculator's (e/m) Ḃ_g r t = 35 920.6 m/s. At 0.2 ms it is at 143 647 m/s, 107.71 eV, after 30.49 turns, still 7.5 cm out. The Laws read energy withheld: the induced field's work is paid by whatever ramps the solenoids (A11.17).

## 10. The limit

Every field in these scenes is the field of the sources' present state. The Circuits heading prints the ratio that bounds it, ℓ/(c T): 6.67 × 10⁻⁹ for the magnet and the ring. A circuit 30 cm long at 100 MHz would read 0.6, and every reading here would be wrong: the current would differ from one end of a wire to the other. Tier 11c's trigger shows the failure at its plainest: a charge 1 m from a ring switched on at t = 0 feels the ring's field in the first nanosecond, before light could reach it.
