### The question

About 1497, in the notebook now called Forster II (folio 124v), Leonardo drew a block dragged along a level plane by a string, wrote "4" over the block and "1" by the string, and noted: "for every sliding weight the quarter part of its gravity is that which gives effort to its movement". Between 1500 and 1515 he stated the quarter, or used it in a calculation, at least sixteen times (Hutchings 2016, footnote 7). He wrote two more rules beside it: "friction produces double the amount of effort if the weight be doubled", and the friction "will be of equal resistance at the beginning of the movement though the contact may be of different breadths or lengths". He recorded no reading, no material and no uncertainty. His sketches show a table with a pulley at one end and a block tied by a string over it to a hanging weight; Hutchings argues that these drawings are not of an apparatus Leonardo built, while the repeated quarter must have come from trials.

In 2014 Pitenis, Dowson and Sawyer built that table: a curly maple deck, a wooden pulley on hidden ball bearings, a nylon rope through each block's centre of mass to within 1°, and a hanger to which ebony masses from 5 g to over 500 g (each within 100 mg) were added until the block slipped. The hanging mass at slip over the block's mass is μ_s. They ran each surface many times and give the mean of the last ten readings and their standard deviation.

Is a quarter a law of friction, and for which surfaces?

### The calculator's answer

A block of mass M at rest on a level table, pulled by a string to a hanging mass m at rest, feels the tension T = m g (the hanger is in equilibrium). The table can give friction up to μ_s M g, so the block holds while m < μ_s M and slips when m > μ_s M. The block's weight and the table's push cancel; the area of contact appears nowhere. With Leonardo's quarter, M = 2.075 kg slips at m = 0.519 kg.

Sliding with μ_k = 1/4, a string of fixed length moves block and hanger together:

a = (m − μ_k M) g / (M + m).

With m = 0.60 kg: a = (0.60 − 0.51875) × 9.82022 / 2.675 = 0.2983 m/s². The scene pulls with a constant force m g instead (a string over a pulley is not a joint of the engine yet), and that gives a = (m − μ_k M) g / M = 0.38453 m/s²: the stand-in is exact while the block holds and overstates the sliding block's tension by m a. The quarter is printed as a single figure, so the scene holds it as 0.25 ± 0.005 (half a unit of its last digit): the sliding acceleration carries ± 0.005 g = ± 0.049 m/s².

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0. A static table 8 m by 1 m, its top at y = 0. Three blocks of 2.075 kg (the mass of Pitenis's sullied Bubinga block with its tackle), at rest: "Flat, 0.50 kg" (0.2 m long, 0.1 m high) at x = −2 m; "Flat, 0.60 kg" at x = 0; "On end, 0.60 kg" (0.1 m long, 0.2 m high, half the flat block's face in the plane) at x = 2 m. Each carries a named force along +x, the hanger's weight m |g| at its place: 4.910 N, 5.892 N and 5.892 N. Table and blocks are "wood", with Leonardo's quarter for both coefficients. The scene stops at 0.6 s, before the ranges of the sliding blocks grow past what the solve can settle.

### Look

At t = 0.6 s the Flat, 0.50 kg block has not moved: x = (−2, 0.05) m, v = 0 ± 1.6e-15 m/s. Its friction is 4.910 N, below the ceiling 0.25 × 20.38 N = 5.094 N.

The Flat, 0.60 kg block moves at 0.230716 ± 0.032 m/s, a = 0.38453 m/s², and has moved 0.0691 ± 0.019 m. The block on end moves at 0.230714 ± 0.039 m/s: the same to six digits, half the face or the whole of it.

Turn on the forces in the plane view: the blue arrows (the table's push) on each block add up to its weight, 20.38 N, and the red arrows (friction) point back along −x, 4.91 N on the held block and 5.09 N on each sliding one.

### What it shows

The evidence rows set Leonardo's 0.25 beside each of Pitenis's seven coefficients:

| Surfaces (Pitenis and others, 2014) | μ_s | Leonardo's 0.25 |
|---|---|---|
| Padauk, sanded and cleaned, flat | 0.72 ± 0.04 | 11.75σ, disagrees |
| Padauk, sanded and cleaned, on end | 0.68 ± 0.04 | 10.75σ, disagrees |
| Padauk, clean, as machined | 0.43 ± 0.03 | 6.00σ, disagrees |
| Padauk, sanded, olive sawdust between | 0.35 ± 0.03 | 3.33σ, in tension |
| Bubinga, rough and sullied by hand, on end | 0.25 ± 0.03 | 0.00σ, agrees |
| Bubinga, sullied, flat, load doubled (slope) | 0.28 ± 0.01 | 3.00σ, agrees (at the edge) |
| Bubinga, sullied, on end, load doubled (slope) | 0.26 ± 0.01 | 1.00σ, agrees |
| Maple on steel, pork tallow (Sathre and Gorman, through Hutchings) | 0.21, span 0.18 to 0.24 | 2.31σ, agrees |

The first five ± are the standard deviation of the last ten readings, the spread of one reading; the standard error of each mean is smaller by √10, which would push the disagreements further. The two slopes' ± are printed without their kind (a fit's standard error, most likely): the flat sullied block's (0.28 − 0.25)/0.01 is 3 exactly, on the edge of agreement. The verdict does not hang on rounding or on the step: the prediction is the exact quarter and both figures are the dataset's, so no run enters, and the outward-rounded ratio spans 3, so some value it allows lies within 3σ and A0.40 reads agreement. It does hang on how that ± was found: as a fit's standard error it holds; were the true σ any smaller, the row would move into tension. The span of the greased maple is read as a bound, σ = 0.03/√3.

The quarter is no law for wood: clean wood rubs at 0.4 to 0.7. It agrees with wood rough and smeared by hands and with wood greased with tallow, the state of the wooden axles and bearings Leonardo studied beside his blocks. Hutchings concludes from this that Leonardo's surfaces were most likely greased, as Amontons's were in 1699 when he found about a third. Leonardo's other two rules stand in every row Pitenis measured: the doubled load doubled the hanging mass, and the flat and on-end blocks of Padauk, 420 and 150 cm², gave 0.72 and 0.68 ± 0.04, 0.7σ apart.

### Try

Raise the held block's hanger from 0.50 kg to 0.52 kg: 0.52/2.075 = 0.2506 lies within the quarter's printed ± 0.005, and the run cannot decide whether the block holds. Stack a second block on the flat one: its ceiling doubles. Change the pair's coefficients to the sanded Padauk's 0.72 and all three blocks hold.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
table = scene.add_static_body("Table", x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
                              shape=shapes.Box(decimal("8", METRE), decimal("1", METRE)))
scene.set_surface(table.id, "wood")
quarter = FRICTION["Leonardo c. 1497-1515, sliding friction over weight"]
scene.set_friction("wood", "wood", quarter, quarter)
for name, x, wide, high, hanging in (("Flat, 0.50 kg", "-2", "0.2", "0.1", "0.50"),
                                     ("Flat, 0.60 kg", "0", "0.2", "0.1", "0.60"),
                                     ("On end, 0.60 kg", "2", "0.1", "0.2", "0.60")):
    place = Vector2(decimal(x, METRE), decimal(high, METRE) * decimal("0.5", DIMENSIONLESS))
    block = scene.add_rigid_body(name, x=place, v=STILL, mass=decimal("2.075", KILOGRAM),
                                 shape=shapes.Box(decimal(wide, METRE), decimal(high, METRE)))
    scene.set_surface(block.id, "wood")
    pull = decimal(hanging, KILOGRAM) * scene.field_at(place).magnitude()
    scene.set_force(block.id, "the hanger's weight", pull * ALONG)
scene.stop_at_time(decimal("0.6", SECOND))
```

### Sources

- I. M. Hutchings, "Leonardo da Vinci's studies of friction", Wear 360-361, 51-66 (2016), [author's manuscript](https://www.ifm.eng.cam.ac.uk/uploads/Hutchings_Leonardo_Friction_2016_v2.pdf): Forster II 124v and its quarter (section 4, Fig. 4), the sixteen later uses (footnote 7), the coefficients of wood and the lubricated reading (section 6). The codices themselves were not read.
- A. A. Pitenis, D. Dowson and W. G. Sawyer, "Leonardo da Vinci's friction experiments: an old story acknowledged and repeated", Tribology Letters 56(3), 509-515 (2014), [doi:10.1007/s11249-014-0428-7](https://doi.org/10.1007/s11249-014-0428-7), accepted manuscript (White Rose eprint 112962): the apparatus (2.1), the surfaces (2.2), the procedure (2.3), the results (3.1 to 3.3).
- R. Sathre and T. Gorman, maple bearings on steel, through Hutchings (2016), section 6; the paper itself not read.
