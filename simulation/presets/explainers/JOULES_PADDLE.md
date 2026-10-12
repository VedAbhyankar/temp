### The question

In 1849 James Prescott Joule let two leaden weights of about 29 lb each fall about 63 inches on strings wound on wooden rollers. The rollers turned a brass paddle-wheel with eight sets of arms between fixed vanes in a copper vessel of water, and the paddles' drag held the weights to a steady 2.42 inches a second. He wound them up and let them fall twenty times in each experiment, read the water's temperature before and after, and ran a trial of the same length with the weights at rest to measure what the vessel exchanged with the room. In the mean of his experiments on water the weights did 6067.114 foot-pounds of work, after he had taken away the friction of the rollers and the speed the weights still had at the floor, and 97470.2 grains of water, the vessel and paddle counted as their equivalent of water, rose 0.563209 °F (Phil. Trans. 140, 1850, pp. 64 to 70). The caloric theory held heat to be a substance, kept in every process, so that stirring could make none. Does the work of the fall reappear as the water's warmth, and by how much?

### The calculator's answer

Once the paddles hold the weights at the steady speed v, the drag balances the weight, b v = m g, and every joule the weight loses as it falls goes to the drag: the heat of one fall is m g h less the ½ m v² the weights keep at the floor, Joule's corrected work. A closed bath of heat capacity C that does no work warms by ΔT = Q/C (A3.12).

Joule's foot-pound is a pound's weight at his house in Manchester raised a foot: 0.3048 m × 0.45359237 kg × 9.81374 m/s², the normal gravity of GRS80 at 53.45° N, 1.356798 J. One fall's work is 6067.114/20 = 303.3557 ft lb = 411.593 J, and twenty falls' 8231.85 J. The water weighed 97470.2 grains in air, 6.31596 kg; Joule's own reduction to a vacuum, the ratio of his water series in air to in vacuo, 773.640/772.692 = 1.0012269, gives 6.32371 kg. Water's specific heat at 59 °F is the British thermal unit over a pound and 5/9 K, 1054.80 J/(0.45359237 kg × 5/9 K) = 4185.78 J/(kg K) (NIST SP 811), so C = 26469.7 J/K. The rise is

ΔT = 8231.85 J / 26469.7 J/K = 0.310993 K = 0.559787 °F,

against Joule's measured 0.563209 °F. He printed no uncertainty. His Table IX gives five determinations of one equivalent, from water, mercury and cast iron, whose scatter about their mean, 1.4995 ft lb about 774.1666 with four degrees of freedom, is 0.19 % of it; the same share of the rise is σ = 0.00109 °F (DATA.md, rule 2). The calculator's rise lies 3.14σ below his. Caloric predicts no rise, 516σ below.

### In the scene

A plane, the Earth's pull on (`set_planet("earth")`), 9.82022 m/s² at the weights, stepped every 0.5 ms. One body stands for the weights less the rollers' friction: the mass whose fall of 63 in, less its speed at the floor, does one fall's corrected work in the scene's pull, 411.593 J / (9.82022 m/s² × 1.6002 m − ½ (0.061468 m/s)²) = 26.1954 kg, against the 26.3 kg of two weights of about 29 lb. The paddles are a drag b = m g/v = 4185.01 kg/s (Tier 9, A9.3), which brings the weights to 2.42 in/s in a time m/b = v/g = 6.26 ms, twelve steps. The bath is the water, 26469.7 J/K (`set_heat_bath`, A3.13). A watch stops the run when the weights reach the floor.

### Look

At 0.05 s the weights fall at 0.0614531 m/s, 0.02 % short of their steady 0.061468 m/s; from 1 s on they read 0.061468 m/s, the drag's range ± 4 × 10⁻⁷ m/s. The heat grows at m g v = 15.81 W: 15.6698 J at 1 s, 205.417 J at 13 s. They reach the floor in a window 26.0392 ± 0.00025 s, after 52079 steps. The heat is then 411.602 ± 0.081 J: the calculator's 411.593 J, and 0.0030 J for the 11.6 µm the weights fall past the floor before the step that notices it; the mechanical energy left is 0.0465 J, and the ledger of heat and mechanical energy is kept. The bath has risen 0.0155499 K. Twenty falls give 0.559797 ± 0.00011 °F, 3.13σ below Joule's 0.563209 °F, and every value the run's range allows lies beyond 3.03σ: in tension, as the calculator's 0.559787 °F, 3.14σ below, is. Caloric's zero lies 516σ away: it disagrees.

The step decides how far past the floor the weights go before the watch stops the run, and so how much heat the run counts beyond the calculator's. At 1 ms they go 42 µm past, 0.011 J a fall, and twenty falls read 0.559816 ± 0.00012 °F, whose low edge, 2.996σ, crosses into agreement by 0.004σ: the 1 ms step would change the verdict. At 0.5 ms the overshoot is 11.6 µm and the low edge 3.03σ; at 0.25 ms the twenty falls give 0.559793 ± 0.00010 °F, the low edge 3.04σ. The preset steps at 0.5 ms, and from there down the verdict stays in tension.

The figure in the tier's notes draws the path of one fall's energy: the potential energy above the floor falling in a straight line, the heat in the water rising in its mirror image, the kinetic energy a constant 0.0495 J, and the water's rise on the right-hand scale, 15.55 mK at the floor.

### What it shows

Mechanical energy that friction takes away is not destroyed: it reappears as heat, at the rate of a fixed equivalent, and the water warms by the work over its heat capacity. The run reproduces Joule's rise to 0.6 %. The 3.1σ gap is Joule's: with his foot-pound read as the modern foot pound-force, standard gravity in place of Manchester's, the gap would be 3.48σ, the 3.5σ by which his 772.692 falls short of the modern 777.98 ft lb. His scatter measures how well his series reproduced and misses an error all five shared, most likely in his thermometers' scale, so a gap of three of his σ says his systematic error was larger than his scatter. The equivalent itself stands.

### Try

Halve the drag: the weights fall at 4.84 in/s, reach the floor in half the time, and keep four times the kinetic energy, 0.198 J, which Joule took away from the work as he did the 0.0495 J; the heat of a fall barely changes. Take the bath away (`set_heat_bath(None)`): the heat is still counted, and the rise has nothing to read. Turn the planet off and set a uniform 9.80665 m/s²: the same 26.1954 kg in a pull 0.14 % weaker makes 0.14 % less heat, and the twenty falls' rise drops to 0.55902 °F, 3.8σ below Joule's.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_planet("earth")
fall = decimal(FALL_INCHES, DIMENSIONLESS) * INCH
speed = decimal(SPEED_INCHES_PER_SECOND, DIMENSIONLESS) * INCH / decimal("1", SECOND)
# One fall's work as Joule corrected it, his foot-pound a pound's weight in Manchester
work = decimal(WORK_FOOT_POUNDS, DIMENSIONLESS) / FALLS * FOOT * POUND * manchester_gravity()
start = Vector2(0.0 * METRE, fall)
g = scene.field_at(start).magnitude()
# The weights less the rollers' friction: the mass whose fall, less its speed at the
# floor, does that work in the scene's pull
mass = work / (g * fall - 0.5 * speed * speed)
weights = scene.add_body("Weights", x=start, v=STILL, mass=mass)
scene.set_drag(weights.id, mass * g / speed)  # the paddles hold them at 2.42 in/s
water = decimal(WATER_GRAINS, DIMENSIONLESS) * GRAIN * TO_VACUUM
scene.set_heat_bath(heat.heat_capacity(water, WATER_SPECIFIC_HEAT))
scene.stop_when(scene.watch_position(weights.id, 0.0 * METRE, axis=1))

```

### Sources

J. P. Joule, "On the Mechanical Equivalent of Heat", *Philosophical Transactions of the Royal Society of London* 140, 61 to 82 (1850), pp. 64 to 66 (the apparatus, the fall, the speed, twenty falls), pp. 69 to 70 (6067.114 ft lb; 0.563209 °F in 97470.2 grains) and p. 82, Table IX (the five series); A. Thompson and B. N. Taylor, NIST SP 811 (2008), Appendix B.8, pp. 45 and 49 (the British thermal unit at 59 °F and the foot pound-force); H. Moritz, "Geodetic Reference System 1980", *Journal of Geodesy* 74, 128 to 133 (2000) (normal gravity); the international yard and pound agreement of 1959 (the pound, foot and grain, exact). Oak Field's latitude, 53.45° N, is read from a map and untraced to a printed source; 0.1° moves the rise by 10⁻⁵ of itself. MIT 8.01 Fall 1999 (Lewin), Lec. 12 (non-conservative forces, drag and terminal velocity).
