### The question

In December 1992 the asteroid 4179 Toutatis passed close to the Earth, and R. S. Hudson and S. J. Ostro turned its radar echoes into a shape and a motion: a body about 4.60 by 2.40 by 1.92 km that turns about its long axis once in 5.41 days while that long axis circles the angular momentum once in 7.35 days on average. Nothing in the space between the planets pushes it. Can a free rigid body tumble like that?

### The calculator's answer

Take Toutatis as a uniform solid ellipsoid of its three sides, semi-axes 2.30, 1.20 and 0.96 km (A6.15). Its moments stand as 2.3616 : 6.2116 : 6.73, the long axis least. A free body keeps L and E (A6.16). When L²/(2E) lies between I₁ and I₂, the polhode loops round the long axis: the long axis circles L, and the body rolls about the long axis once in each period of the polhode, T = 4 K(k)/p (A6.20). The two periods fix the state. Their ratio, 7.35/5.41, fixes L²/(2E), found by bisection on float runs of one polhode period (`toutatis_spin` in the preset); then 5.41 days fixes |L|. The mass, 5 × 10¹³ kg (chosen), scales L and E together and leaves both periods alone.

The state found: ω = (2.13468 × 10⁻⁵, 0, 5.82992 × 10⁻⁶) rad/s along the long, middle and short axes. The calculator gives the polhode's period from it, 467424 ± 0.0019 s, 5.41000 days.

### In the scene

One body in space stepped every hour, sampled every hour, for 40 days, checked after every step to keep its L and its energy (A6.21).

At t = 0 s, L = (5.04126945, 0, 3.92353695) × 10¹⁴ kg m²/s: the long axis stands 37.89° from L.

At t = 40 days, the run's polhode period, from the sign changes of the middle spin, is 467424.018 ± 1100 s. The long axis's azimuth round L, over whole periods of the polhode, gives 635038.7 ± 7200 s, 7.34998 days. L reads (5.04127016, −2.1 × 10⁻⁷, 3.92353569) × 10¹⁴ kg m²/s.

### What it shows

A tumble is free motion: a body whose spin lies off its principal axes keeps L fixed and lets its axes wander round it. Both periods are inputs read back here, so the Evidence panel's rows are undecided by construction as well as for want of the radar's uncertainties, which the abstract does not print. The test of the physics is the agreement of the run with Jacobi's period and the kept L and E. A real rock flexes as it turns and loses energy, which carries it in time to a spin about its greatest axis; the rigid body loses none.

### Try

Change the ratio of the two periods: below about 1.4, the long-axis loops need L²/(2E) nearer I₁, and the long axis stands closer to L.

### Build it yourself

```python
def toutatis_tumbles(scene):
    scene.set_step_size(decimal("3600", SECOND))
    sides = [DATA[f"Toutatis's {s} side"].value for s in ("long", "middle", "short")]
    shape = Ellipsoid(*(side * 0.5 for side in sides))
    roll = DATA["Toutatis's period about its long axis"].value
    circling = DATA["Toutatis's long axis round L, the average period"].value
    w = toutatis_spin(circling.value / roll.value, roll.value / 86400.0)
    scene.add_body_in_space(
        "Toutatis", decimal("5e13", KILOGRAM), None, _spin(*(Quantity(x) for x in w)),
        decimal("3600", SECOND), shape=shape, watch="tumble")
    scene.stop_at_time(DAY * 40.0)
```

### Sources

R. S. Hudson and S. J. Ostro, *Science* 270, 84-86 (1995), the abstract (`simulation/datasets/rotation_in_space.py`). Landau and Lifshitz, *Mechanics*, 3rd ed., §37.
