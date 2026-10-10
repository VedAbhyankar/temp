### The question

In June 1710, from the top of St Paul's in London, Newton had pairs of glass globes let fall together, 220 English feet (67.056 m) to the floor. One globe of each pair was full of quicksilver, about 0.8 inch across and 750 to 980 grains; the other was full of air, about 5 inches across and 480 to 640 grains. A wooden table on iron hinges held the two; an iron wire pulled out the pin that held the table up, and the same pull let go a pendulum beating seconds. Newton printed the times in seconds and quarters (*Principia*, Book II, Prop. 40, Scholium, Exper. 13):

| pair | air globe: grains, inches | its time | quicksilver globe: grains, inches | its time |
|---|---|---|---|---|
| 1 | 510, 5.1 | 8½″ | 908, 0.8 | 4″ |
| 2 | 642, 5.2 | 8″ | 983, 0.8 | 4″ − |
| 3 | 599, 5.1 | 8″ | 866, 0.8 | 4″ |
| 4 | 515, 5.0 | 8¼″ | 747, 0.75 | 4″ + |
| 5 | 483, 5.0 | 8½″ | 808, 0.75 | 4″ |
| 6 | 641, 5.2 | 8″ | 784, 0.75 | 4″ + |

How long does each globe take to fall, and does the air resist as the square of the speed?

### Newton's reduction

Galileo's fall takes 220 ft in 3″ 42‴ (3.7 s), so the quicksilver globes came down about 18‴ (0.3 s) late. Newton took the hinged table to have turned slowly and held every globe back, and took 0.3 s off each air globe's time, giving 8″ 12‴, 7″ 42‴, 7″ 42‴, 7″ 57‴, 8″ 12‴ and 7″ 42‴. He then worked the fifth globe in full. In modern form his steps are these.

- Its weight in air is 483 grains. A globe of water 5 inches across weighs 16600 grains, and air is 1/860 of water, so the globe displaces 19.3 grains of air: its weight in vacuo, the true mass, is 502.3 grains.
- His Prop. 38 gives a globe in a continuous fluid a resistance equal to the force that would take away its whole motion while it moves 8/3 of its diameter, scaled by the fluid's density over the globe's. Written out, F = ρ_air (π d²/16) v² = ½ ρ C_d A v² with C_d = ½ and A = π d²/4.
- The terminal speed is reached when that resistance equals the weight in air, 483 grains. Newton states it as a length: the globe falling in vacuo under 483 grains of weight, with 502.3 grains of mass, would gain the terminal speed in a fall F; 2F is to 8/3 of the diameter (13⅓ inches) as 502.3 is to 19.3, so 2F = 28 ft 11 in. In today's terms, v_t² = 2 a₀ F with a₀ = (483/502.3) g, and g from his 193⅓ inches fallen in the first second (g = 386⅔ in/s², 9.821 m/s²).
- With that speed the globe in 8″ 12‴ covers v_t t = 245 ft 5⅓ in; take off 1.3863 F (20 ft ½ in) and 225 ft 5 in are left. Beside 220 ft, "the difference is insensible".

The step "take off 1.3863 F" is the large-time form of the fall's law. From m dv/dt = W − κ v² (the next section), x(t) = (v_t²/a₀) ln cosh(a₀ t/v_t), and for a₀ t/v_t ≫ 1, ln cosh s = s − ln 2 + O(e^(−2s)), so x = v_t t − 2F ln 2, and 2 ln 2 = 1.3863. Newton's table for all six: 226 ft 11 in, 230 ft 9 in, 227 ft 10 in, 224 ft 5 in, 225 ft 5 in, 230 ft 7 in. The engine's closed form with his constants (C_d = ½, air 1.16619 kg/m³ from his 16600 grains and 1/860, his g) gives 226.91, 231.01, 227.87, 224.39, 225.39 and 230.85 ft at his corrected times: his arithmetic is reproduced to a third of a foot.

### The calculator's answer

A body moving at v through still air feels F = −½ ρ C_d A |v| v (A9.27): a scalar, −κ |v| with κ = ½ ρ C_d A, times the velocity vector. Falling from rest under the steady pull W (the weight less the air's lift) with mass m, Newton's second law along the fall is m dv/dt = W − κ v², whose right side vanishes at v_t = √(W/κ). Separating the variables, dv/(v_t² − v²) = (a₀/v_t²) dt with a₀ = W/m, and integrating from rest gives artanh(v/v_t) = a₀ t/v_t, so v = v_t tanh(a₀ t/v_t); integrating once more, x = (v_t²/a₀) ln cosh(a₀ t/v_t). The time to fall h inverts this, t = (v_t/a₀) arccosh(e^u) with u = κ h/m, written arccosh(e^u) = u + ln(1 + √(1 − e^(−2u))) so that its range stays narrow. The time grows with κ and with m and shrinks with W (a larger κ lowers dv/dt at every speed, so the speed stays below the other's at every moment), so the time over the ranges of ρ and C_d lies between its values at the two corners.

C_d is an integral over the globe's surface of the air's pressure and shear: a model of the air as a continuum. The mean free path of air's molecules, about 68 nm, is 2 × 10⁶ times smaller than the globe, so the continuum's error lies far below every figure here. For a smooth sphere at these Reynolds numbers C_d comes from measurement. The scene reads it from Morrison's correlation of Schlichting's data (simulation/presets/bounce_drag.py) at each globe's Reynolds number, Re = ρ v d/μ: the fifth air globe reaches 9.81 m/s, Re = 8.2 × 10⁴, C_d = 0.419; over the Reynolds numbers it passes above 10⁴ the correlation runs from 0.392 to 0.419, and the theory carries that span. London's air in June 1710 is not recorded: dry air of 1.2929 kg/m³ at 0 °C and 760 mm of mercury (CRC, dataset SOUND), taken by the gas law to 15 to 25 °C and 990 to 1030 hPa, gives 1.158 to 1.246 kg/m³, a chosen span. The air's lift, ρ V g, is a named force on each globe, and each globe's mass is its weight in air plus the air it displaces, Newton's weight in vacuo.

### In the scene

A flat scene in the Earth's pull, stepped every 0.01 s. Twelve bodies stand at 67.056 m, each pair 0.3 m apart and the pairs 1 m apart, let go together. Each has its quadratic drag (`set_air_drag`) with Morrison's C_d, the run's air of 1.2016 kg/m³, and the air's lift as a named force. A watch on each asks when it reaches the floor. The arrows show each globe's velocity and its drag, a scalar times the velocity and opposite to it, growing as the square of the speed until it meets the weight.

### Look

The quicksilver globes reach the floor at 3.75 to 3.76 s (each within ±0.015 s, the step's window), 0.06 s after the 3.70 s of a fall without drag: at the floor a quicksilver globe moves at about 35 m/s and its terminal speed is about 80 m/s, so its drag is (35/80)² ≈ 0.19 of its weight. The air globes land at 7.515, 6.99, 7.065, 7.37, 7.555 and 6.99 s. The fifth air globe's speed after 9 s reads 9.87735 m/s; the closed form v_t tanh(a₀ t/v_t) gives 9.87729 ± 0.00013 m/s, and the terminal speed √(W/κ) in the pull at the floor is 9.8774 m/s. At dt = 0.005 s every arrival lies in the same window: the step's error does not reach the comparison.

In the first 0.012 s each globe's Reynolds number is below 10³, outside the span in which a sphere's C_d is near constant: the run flags the span (`air_drag_flags`, A9.28) and goes on. There the drag is (v/v_t)² ≈ 2 × 10⁻⁴ of the weight, so its law does not reach the times.

### What it shows

The table's delay is the same for both globes of a pair only as far as the table held both alike, so the scene compares the measured lag of each air globe behind its quicksilver partner, t_air − t_quicksilver, with each theory's. Its σ is the two readings' added in quadrature: each time read to a quarter second, taken as within an eighth either way (σ = 0.072 s), and "4 −" or "4 +" as within a quarter (σ = 0.144 s). Newton printed no uncertainty; this σ comes from his stated timing and is used with caution, for the reasons below.

| pair | measured lag | Newton's theory | quadratic drag, Morrison's C_d | no drag, the lift alone |
|---|---|---|---|---|
| 1 | 4.50 ± 0.10 s | 4.21 s: 2.9σ, agrees | 3.66 ± 0.22 s: at least 6.1σ, disagrees | 0.08 s: 43σ, disagrees |
| 2 | 4.00 ± 0.16 s | 3.61 s: 2.4σ, agrees | 3.14 ± 0.21 s: at least 4.1σ, in tension | 0.06 s: 24σ, disagrees |
| 3 | 4.00 ± 0.10 s | 3.69 s: 3.0001σ, in tension | 3.21 ± 0.21 s: at least 5.7σ, disagrees | 0.06 s: 39σ, disagrees |
| 4 | 4.25 ± 0.16 s | 4.04 s: 1.3σ, agrees | 3.51 ± 0.22 s: at least 3.3σ, in tension | 0.07 s: 26σ, disagrees |
| 5 | 4.50 ± 0.10 s | 4.26 s: 2.4σ, agrees | 3.70 ± 0.22 s: at least 5.7σ, disagrees | 0.08 s: 43σ, disagrees |
| 6 | 4.00 ± 0.16 s | 3.61 s: 2.4σ, agrees | 3.13 ± 0.21 s: at least 4.1σ, in tension | 0.06 s: 24σ, disagrees |

The run's own lags, each air globe's arrival less its partner's, are 3.76, 3.24, 3.305, 3.61, 3.80 and 3.235 s, inside the quadratic theory's ranges. A fall without drag disagrees by 24 to 43σ: the air's resistance is the whole of the lag. Newton's C_d = ½ in his lighter air (1.166 kg/m³) agrees in five pairs and is in tension in the third, at 3.0001σ. That figure is the closed form's, with no step in it, and its range is 5 × 10⁻¹⁴ s wide, so neither the step nor the rounding decides the verdict; it lies 10⁻⁴σ past the line of agreement, and a σ taken 0.004% larger, or Newton's g taken 6 parts in a million lower, would make it agree. The third pair sits on the boundary, and the σ chosen for a quarter-second reading decides its verdict. The smooth sphere's C_d of Morrison's correlation, 0.39 to 0.42, gives lags 0.7 s short, in tension or disagreeing in every pair. The C_d that gives each measured lag, in air of 1.2016 kg/m³, is 0.53, 0.55, 0.54, 0.52, 0.52 and 0.55.

The verdicts are read with caution. Newton writes that the larger globes "lay longer upon the revolving table than the others": a table that held an air globe 0.5 to 0.8 s longer than its partner would close the gap, and no figure bounds that delay. Blown glass globes need not be smooth spheres. Morrison states no scatter for his fit, and measured C_d of spheres near Re = 10⁵ differ from one experiment to another by about a tenth (docs/sources/TO_READ.md). What the run establishes is the law's form: a resistance that grows as v² gives these globes terminal speeds of 9 to 10 m/s and lags of 3 to 4.5 s, where no drag gives 0.1 s.

### Try

On the Springs page, set the fifth air globe's C_d to 0.52 (density 1.2, diameter 0.127): it lands at about 8.26 s, 4.50 s after its partner. Set the air's density to 0, and it falls as its partner does. Set C_d to 0.11, a sphere's past the drag crisis (Re above 3 × 10⁵): its terminal speed rises to 19.2 m/s and it lands at about 4.89 s.

### Build it yourself

    from simulation.presets.tier9_drag import AIR_VISCOSITY, DOME, GROUND_PULL, RUN_AIR, Globe
    globe = Globe("483", "5.0")
    body = scene.add_body("Air globe 5", Vector2(0 * METRE, DOME), Vector2(0 * MS, 0 * MS),
                          globe.mass(RUN_AIR))
    c_d, _ = globe.morrison(RUN_AIR, GROUND_PULL, DOME)
    scene.set_air_drag(body.id, c_d, globe.area, globe.diameter, RUN_AIR, AIR_VISCOSITY)
    scene.set_force(body.id, "The air's lift",
                    Vector2(0 * NEWTON, RUN_AIR * globe.volume * GROUND_PULL))
    scene.watch_arrival(body.id, -1.0 * DOME, axis=1)

### Sources

I. Newton, *The Mathematical Principles of Natural Philosophy*, tr. A. Motte (1729), Book II, Prop. XL, Scholium, Exper. 13, read in N. W. Chittenden's reprint (New York, 1846), pp. 351 to 353 (archive.org, newtonspmathema00newtrich), and in the Wikisource transcription; dataset `ST_PAULS`. Morrison's correlation: F. A. Morrison, "Data Correlation for Drag Coefficient for Sphere" (2013), dataset `BALL_LIMITS`. The air's density: CRC Handbook, 61st ed., dataset `SOUND`.
