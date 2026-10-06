**The question.** In 1662 Robert Boyle shut a column of air in the short leg of a J-shaped glass tube with mercury and poured more mercury into the long leg. As the air shrank from 48 equal spaces of the tube to 24 and then to 12, the mercury it bore rose from 29 2/16 inches, the atmosphere's alone, to 58 13/16 and to 117 9/16. Half the space, twice the push. Does a gas of hard discs, pushed only by its own kicks on the walls, do the same, and how closely do Boyle's own readings follow it?

**The calculator's answer.** A gas of N discs at temperature T in a box of volume V presses on its walls with P = Z N k T / V, Z the compressibility factor (A12.2). At fixed N and T the product P V stays N k T Z, constant wherever Z is near 1. Here each tube holds 200 argon-like discs at 288.15 K, its height 3.8 nm a space, chosen, and its width 50 nm. The centres reach the tube less a radius on each side (A12.33), so at 48 spaces they cover η = 0.0020 of it and at 12 spaces 0.0081; Henderson's Z rises from 1.0040 to 1.0164, and the pressure at 12 spaces is 4.0225 × 1.0164/1.0040 = 4.072 times that at 48 (the first factor is the ratio of the centres' areas).

Boyle printed no uncertainty. His table of 25 readings is read here with a sigma from its own scatter about his hypothesis, D A constant (docs/DATA.md, rule 3): 0.36% of each reading, 0.104 inch at 48 spaces and 0.420 inch at 12, between one and two sixteenths of an inch where he read in sixteenths. That sigma cannot test the hypothesis it was read about. It can set a different model beside the table: hard discs, D = K Z(η_A)/A with η_A = 0.0020 × 48/A, its one constant K fitted to the 25 rows.

**In the scene.** A plane with five tubes side by side, **48 spaces** to **12 spaces**, each 200 discs of 6.6335 × 10⁻²⁶ kg and 0.34 nm drawn from seed 5 at 288.15 K exactly (A12.23), with specular walls, so each keeps its energy and its temperature is proven. Boyle's room was not recorded; 288.15 K is chosen. The pressures are averaged from 0.5 ns on.

**Look.**

*t = 2 ns.* Each tube's Z = P V/(N k T): 1.007 ± 0.036, 1.006 ± 0.035, 1.009 ± 0.029, 1.010 ± 0.023 and 1.017 ± 0.023, from 48 spaces down to 12. P V is the same within each error.

*t = 5 ns.* The end, 8374 to 21426 events a tube. The pressures, in N/m: 8.862 × 10⁻⁵ ± 0.015 × 10⁻⁵ at 48 spaces, 1.1787 × 10⁻⁴ at 36, 1.7788 × 10⁻⁴ at 24, 2.6817 × 10⁻⁴ at 16 and 3.5963 × 10⁻⁴ ± 0.033 × 10⁻⁴ at 12. The ratio of the last to the first, 4.058 ± 0.08, agrees with the calculator's 4.072. Z reads 1.0070 ± 0.0172, 1.0039 ± 0.0156, 1.0087 ± 0.0128, 1.0119 ± 0.0095 and 1.0159 ± 0.0093: each **agrees** with Henderson's and with the ideal 1, for at these packings the two differ by less than one error. The meetings' virial gives 1.0040, 1.0051, 1.0078, 1.0120 and 1.0160.

The evidence rows set Boyle's column D beside the hard-disc model with its constant fitted: at 48 spaces 29.125 inches against 29.205, 0.77σ; at 36, 39.3125 against 38.993, 2.28σ; at 24, 58.8125 against 58.647, 0.79σ; at 16, 87.875 against 88.326, 1.44σ; at 12, 117.5625 against 118.246, 1.63σ. Each **agrees**.

**What it shows.** Halving the room a gas has doubles the kicks each wall receives per second: each disc crosses half the distance between hits, and the count of discs is the same. Boyle's law is that statement, read at one temperature. Boyle's rows scatter by one or two sixteenths of an inch, and they follow both his hypothesis and the slightly stiffer hard discs within that scatter: the two models differ by 1.2% between 48 and 12 spaces, spread over 25 rows each read to 0.36%.

**Try.** Add a tube of 6 spaces: η = 0.016 and Henderson's Z = 1.033, so with an error near 0.009 the ideal 1 lies some three and a half errors away. Run to 20 ns: each error halves.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("50e-12", SECOND))
width = decimal("50e-9", METRE)
for k, spaces in enumerate((48, 36, 24, 16, 12)):
    height = decimal(f"{spaces * 3.8}e-9", METRE)
    scene.add_gas(
        f"{spaces} spaces", 200, Vector(width, height), decimal("288.15", KELVIN),
        decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=5,
        low=Vector(decimal(f"{60 * k}e-9", METRE), 0.0 * METRE),
        settle=decimal("0.5e-9", SECOND),
    )
scene.stop_at_time(decimal("5e-9", SECOND))
```

**Sources.** R. Boyle, *A Defence of the Doctrine Touching the Spring and Weight of the Air* (London, 1662), "A Table of the Condensation of the Air", as transcribed by C. Giunta, Le Moyne College, *Classic Chemistry*; J. B. West, "The original presentation of Boyle's law", *J. Appl. Physiol.* 87, 1543 (1999); D. Henderson, *Mol. Phys.* 30, 971 (1975); M. Kardar, MIT 8.333, lecture 7.
