**The question.** A current of 1 A runs up and down a long straight wire 100 million times a second. What leaves the wire, how fast, and how strong is it 2 m away?

**The calculator's answer.** A wave of wavelength λ = c / f = **2.998 m** leaves at c. For a line current I cos(ω t) the field along the line is E_z = (μ₀ ω I / 4) times a Hankel function of k r, whose size at k r = 2π × 2 m / 2.998 m = 4.1917 is √(J₀² + Y₀²) = √(0.37770² + 0.09069²) = 0.38843: an amplitude of μ₀ ω I / 4 × 0.38843 = **76.67 V/m** at 2 m. Far out the amplitude falls as 1/√r, the line's cylinder of energy spreading over a circumference that grows as r. A point dipole's falls as 1/r instead, its sphere's area growing as r²; a dipole of 1 nC m at this frequency radiates 17.329 W in all.

**In the scene.** A plane of 140 × 140 cells of 6 cm, 8.4 m across, holding E across it, with an absorbing layer of 12 cells on every edge. The antenna is a line of current along z through the origin, 1 A cos(ω t) at ω = 2π × 100 MHz, switched on at t = 0. The grid has 49.97 cells a wavelength; at S = 0.5 the phase speed along an axis is 0.0494% slow, exactly. A probe reads the field 2 m along x, where the **Probe charge** marks the place. dt = 100.069 ps; the scene stops at 40 ns.

**Look.**

*t = 5 ns.* The front has crossed 1.5 m; at the probe the field is still the far tail of the switch-on, E_z of order 10⁻⁵ V/m.

*t = 10 ns.* The wave has arrived (2 m / c = 6.67 ns): the probe swings through tens of volts per metre.

*t = 30 to 40 ns.* The last full period, steps 300 to 400: E_z swings between +74.41 and −72.00 V/m, an amplitude of 73.2 V/m beside the formula's 76.67 V/m, 4.5% low. c B_y swings between +92.29 and −70.98 V/m: an offset of about 10 V/m rides on it, the slow magnetic wake that a current switched on abruptly leaves in two dimensions. The gap from the formula is an estimate's business: the source is spread over a cell 6 cm wide, and the absorbing edge, 1.5 m beyond the probe, returns a little of the wave. The grid's rounding, 3 × 10⁻⁵ V/m, is far smaller.

**What it shows.** A current that changes makes fields that leave it at c and do not come back: the energy is radiated. The antenna's field 2 m away lags its current by the 6.67 ns light needs to cross the gap.

**Where the energy went.** Poynting's theorem is kept on the grid as an account (A11.44). At 40 ns the antenna's driver has given the field **5.04031 μJ** for each metre of the wire (the field did −5.04031 μJ/m of work on the current); the field in the plane holds **2.76541 μJ/m**; the absorbing edge has drunk **2.27491 μJ/m**, each ± 1.4 × 10⁻¹² J/m. The remainder, 5.04031 − 2.76541 − 2.27491, is zero within the proven bound of 1.4 × 10⁻¹² J/m from the grid's rounding. What the edge drank left the region at c: it is the energy radiated. In steady state a line current radiates μ₀ ω I² / 8 = 98.70 W for each metre (the far field's ⟨S⟩ round a circle, 2π r times μ₀ ω² I² / (16 π k r c), k c = ω); the run is still filling its plane, so the edge's share is below 98.70 W/m times the 28.4 ns since the wave first reached its inner edge, 3.48 m out (11.6 ns).

**Try.** Double the frequency: the wavelength halves and the amplitude at 2 m changes as the Hankel function says, the cells a wavelength halving to 25 and the phase error growing fourfold. Make the layer conducting: the wave comes back from the walls and a standing pattern forms, as in Hertz's room.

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
