**The question.** Faraday's law carries a minus sign: the EMF opposes the change of flux that drives it. What if the sign were the other way?

**The calculator's answer.** With the sign flipped, a ring's own changing current drives itself: L dI/dt = +R I in place of −R I, so any current grows as e^(t/τ), τ = L/R = 0.15457 ms for the trigger's ring, and doubles every τ ln 2 = 0.107 ms. Each joule of heat R I² and each joule of field energy ½ L I² comes from nowhere: the ring needs no magnet once its current has begun (A11.21).

**In the scene.** Space, no planet. A 7.5 g magnet of 1 A m² on the axis of the trigger's copper ring, 10 cm above it, moving toward it at 1 m/s; the scene steps every 10 μs with Lenz's law reversed, a bend of A11.21 that the Laws table names as it withdraws energy (A0.43), flagged in every reading (A11.32). The run stops at 2 ms.

**Look.**

*t = 0.0005 s.* The ring carries −0.383 A, already 25 times the 15 mA our universe gives at this place. The ledger reads heat 18.2 nJ and field 19.6 nJ against −1.35 nJ of work by the push: gap −36.4 nJ, BROKEN.

*t = 0.001 s.* I = −10.12 A. From 0.0005 s to 0.001 s the current grew 26.4 times, e^(0.5 ms/τ) = 25.4 times by the calculator, with the magnet's EMF still adding its 27.8 μV.

*t = 0.0015 s.* I = −257.6 A, heat 8.84 mJ and field 8.84 mJ.

*t = 0.002 s.* I = −6543 ± 58 A; heat 5.704 J and the field's 5.704 J, from 27.9 μJ of work by the magnet's carrier. The ledger's gap is −11.41 J. The magnet has slowed to 0.996278 m/s, pushed by a current whose sign its own start set.

**What it shows.** The minus sign in Faraday's law is energy conservation. With the plus sign a ring is an amplifier with no supply: a current of microamperes becomes kiloamperes in two milliseconds, and the heat it makes is paid by nothing. Our universe's ring opposes every change, and that is why a magnet slows when it falls past copper.

**Try.** Unbend A11.21, its sign back to +1: the ledger is kept and the ring carries 15.6 mA. Ignore the ring's inductance as well (a second what if): the ring's own runaway stops, its current is +EMF/R, and the push I Φ′ points along the magnet's motion, so the magnet gains kinetic energy from nothing.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.00001", SECOND))
zero = 0.0 * METRE
magnet = scene.add_body(
    "Magnet",
    Vector3(zero, zero, decimal("0.1", METRE)),
    Vector3(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND, decimal("-1", METRE_PER_SECOND)),
    decimal("0.0075", KILOGRAM),
)
scene.add_ring(
    "Ring",
    Vector3(zero, zero, zero),
    decimal("0.05", METRE),
    decimal("0.001", METRE),
    axis=Vector3(zero, zero, decimal("1", METRE)),
)
moment = decimal("1", AMPERE_METRE_SQUARED)
scene.carry_magnet("Magnet", Vector3(0.0 * moment, 0.0 * moment, moment), magnet.id)
scene.bend("A11.21", -1)  # A0.43: Lenz's law reversed
scene.stop_at_time(decimal("0.002", SECOND))
```

**Sources.** H. F. E. Lenz, Ann. Phys. Chem. 31, 483 (1834) (to read); MIT 8.02 Spring 2002 (W. Lewin), Lecture 16; Griffiths, Introduction to Electrodynamics, §7.1.
