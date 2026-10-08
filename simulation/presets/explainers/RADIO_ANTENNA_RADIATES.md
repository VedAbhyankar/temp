**The question.** A current of 1 A runs up and down a long straight wire 100 million times a second. What leaves the wire, how fast, and how strong is it 2 m away?

**The calculator's answer.** A wave of wavelength λ = c / f = **2.998 m** leaves at c. For a line current I cos(ω t) the field along the line is E_z = (μ₀ ω I / 4) times a Hankel function of k r, whose size at k r = 2π × 2 m / 2.998 m = 4.1917 is √(J₀² + Y₀²) = √(0.37770² + 0.09069²) = 0.38843: an amplitude of μ₀ ω I / 4 × 0.38843 = **76.67 V/m** at 2 m. Far out the amplitude falls as 1/√r, the line's cylinder of energy spreading over a circumference that grows as r. A point dipole's falls as 1/r instead, its sphere's area growing as r²; a dipole of 1 nC m at this frequency radiates 17.329 W in all.

**In the scene.** A plane of 140 × 140 cells of 6 cm, 8.4 m across, holding E across it, with an absorbing layer of 12 cells on every edge, E and c B damped alike so that its impedance is free space's. The antenna is a line of current along z through the origin, 1 A cos(ω t) at ω = 2π × 100 MHz, switched on at t = 0. The grid has 49.97 cells a wavelength; at S = 0.5 the phase speed along an axis is 0.0494% slow, exactly. A probe reads the field 2 m along x, where the **Probe charge** marks the place. dt = 100.069 ps; the scene stops at 40 ns.

**Look.**

*t = 5 ns.* The front has crossed 1.5 m; at the probe the field is still the far tail of the switch-on, E_z = −6.1 × 10⁻⁴ V/m.

*t = 10 ns.* The wave has arrived (2 m / c = 6.67 ns): the probe swings through tens of volts per metre.

*t = 30 to 40 ns.* The last full period, steps 300 to 400: E_z swings between +79.67 and −77.94 V/m, an amplitude of 78.81 V/m beside the formula's 76.67 V/m, 2.8% high. c B_y swings between +82.83 and −84.24 V/m. The gap from the formula is an estimate's business, and runs beside this one weigh its parts. The wave is not yet steady: on a grid of 260 × 260 cells, whose layer's return cannot reach the probe before 40.5 ns, the same period reads 81.76 V/m, 6.6% high, and the period before 85.94 V/m; the switch-on's slow wake in two dimensions is still dying away. On this grid, run on, the amplitude reads 76.48 V/m over 40 to 50 ns and 74.24 V/m over 50 to 60 ns. The absorbing edge, 1.5 m beyond the probe, returns 0.76% of the energy of a pulse 7.952 cells wide, the wavelength over 2π (`readings.layer_reflection`, A11.41; on a plane an estimate): a share of the amplitude near √0.0076 = 8.7% at the edge, and here it lowers the reading by 2.95 V/m, 3.6%, against the grid that has no return yet. A layer twice as deep, 24 cells on a grid of 164, reads 78.34 V/m: depth does not remove the return, and which part of the wave comes back, by angle or by frequency, is not found here, nor the part of the source spread over a cell 6 cm wide. The grid's rounding, 5.4 × 10⁻⁵ V/m, is far smaller.

**What it shows.** A current that changes makes fields that leave it at c and do not come back: the energy is radiated. The antenna's field 2 m away lags its current by the 6.67 ns light needs to cross the gap.

**Where the energy went.** Poynting's theorem is kept on the grid as an account (A11.44). At 40 ns the antenna's driver has given the field **4.57644 μJ** for each metre of the wire (the field did −4.57644 μJ/m of work on the current, ± 1.4 × 10⁻¹² J/m); the field in the plane holds **1.73320 μJ/m** (± 4 × 10⁻¹⁴ J/m); the absorbing edge has drunk **2.84324 μJ/m** (± 3 × 10⁻¹¹ J/m), a sum the layer keeps itself, α (F′ + F)² at each of its places and half-steps. The remainder, 4.57644 − 1.73320 − 2.84324, is 5 × 10⁻²¹ J/m, within the proven bound of 3.2 × 10⁻¹¹ J/m from the grid's rounding: the account closes on both sides. What the edge drank left the region at c: it is the energy radiated. In steady state a line current radiates μ₀ ω I² / 8 = 98.70 W for each metre (the far field's ⟨S⟩ round a circle, 2π r times μ₀ ω² I² / (16 π k r c), k c = ω); over the 28.4 ns since the wave first reached the layer's inner edge, 3.48 m out (11.6 ns), that is 2.80 μJ/m, and the edge drank 1.4% more: the steady formula leaves out the burst that the current's jump to 1 A at t = 0 sends ahead of the wave.

**The layer before.** With the electric loss alone (`matched_layer=False`) the layer's impedance falls below free space's for the slow part of a wave, and the edge returns 32.71% of the same 7.952-cell pulse's energy (an estimate, as on any plane). The probe's amplitude then reads 73.2 V/m, 4.5% low, c B_y carries an offset of about 10 V/m, and the driver gives 5.04031 μJ/m, the returned wave pushing back on the antenna.

**Try.** Double the frequency: the wavelength halves and the amplitude at 2 m changes as the Hankel function says, the cells a wavelength halving to 25 and the phase error growing fourfold. Make the layer conducting: the wave comes back from the walls and a standing pattern forms, as in Hertz's room. Pass `matched_layer=False` to `add_field_grid`: the edge reflects a third of the wave's slow part, and `readings.layer_reflection` shows it failing its 1% target.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0000000005", SECOND))
scene.add_field_grid(
    "plane",
    cells=(140, 140),
    cell=decimal("0.06", METRE),
    polarization="across",
    boundary="absorbing",
    origin=(decimal("-4.2", METRE), decimal("-4.2", METRE)),
)
scene.add_field_source(
    "antenna", "plane", "oscillating", (0.0, 0.0), 2, decimal("1", AMPERE),
    angular_frequency=decimal("628318530.7179586", SECOND**-1), phase=1.5707963267948966,
)
scene.add_probe("2 m away", "plane", (2.0, 0.0))
```

**Sources.** J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), ch. 9 (radiating systems); H. Hertz, *Sitzungsber. Preuss. Akad. Wiss.*, 10 February 1888, pp. 197–210; MIT 8.03 Fall 2004 (W. Lewin), Lecture 14 (accelerated charges and the Poynting vector).
