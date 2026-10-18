### The question

Lenz's law says the induced current opposes the change that drives it. In the law of induction it appears as the minus sign: the EMF is −dΦ/dt. What would a world with the opposite sign look like?

### The calculator's answer

Reverse the sign, so the EMF is +dΦ/dt (A11.21 bent). A ring's own current makes a flux L I through it, so the ring's equation, L dI/dt + R I = EMF, becomes L dI/dt − R I = (the external drive) once the ring's self-induced part changes sign. The free solution is no longer a decay e^(−t/τ) but a growth e^(+t/τ), with the same τ = L/R = 0.155 ms. Any current at all, however small, grows by a factor of e every 0.155 ms, by 10⁸ in 3 ms. The current heats the ring and fills its field with energy, and nothing pays for either.

### In the scene

The scene is [a magnet through a ring](preset:MAGNET_THROUGH_A_RING), the same magnet, ring and step, with `set_lenz_sign(-1)`. The reading carries the flag "Lenz's law reversed (A11.21)" throughout: it is a what if, flagged as one in every reading. The run stops at 3 ms, while the magnet is still 15 cm away.

### Look

Every figure below is read from the run.

At 1 ms the magnet has moved only 1 mm, and its EMF in the ring is 7.3 μV. Yet the ring carries −2.68 A, and the ledger already reads BROKEN: heat 9.6 × 10⁻⁷ J and field energy 9.6 × 10⁻⁷ J, against −2.8 × 10⁻⁹ J of work by the pushes.

At 2 ms the current is −1733 A and the field holds 0.40 J.

At 3 ms the current is −1.1 × 10⁶ A and the field holds 1.7 × 10⁵ J. The heat is as large. The gap in the account is −3.3 × 10⁵ J: the world has made energy from nothing.

### What it shows

The minus sign of Faraday's law is what keeps induction from running away. With it, every induced current decays and costs the source its energy. Without it, the smallest current feeds itself without limit. Energy conservation in our world fixes the sign: an induced current must oppose its cause.

### Try

[A magnet through a ring](preset:MAGNET_THROUGH_A_RING); [a bar on rails](preset:BAR_ON_RAILS).

### Build it yourself

```python
scene.set_step_size(decimal("0.00002", SECOND))
magnet = scene.add_object("Magnet", decimal("0.15", METRE), decimal("-1", METRE_PER_SECOND),
                          0.0 * METRE_PER_SECOND_SQUARED)
scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
scene.carry_magnet("Magnet's moment", decimal("1", AMPERE_METRE_SQUARED), magnet.id)
scene.set_lenz_sign(-1)
scene.stop_at_time(decimal("0.003", SECOND))
```

### Sources

Lenz, H. F. E., 1834, "Ueber die Bestimmung der Richtung der durch elektrodynamische Vertheilung erregten galvanischen Ströme", Annalen der Physik 107, 483–494. The bent world is A11.21's what if, `simulation/induction.py`'s `set_lenz_sign`.
