### The question

A magnet is carried at a steady 1 m/s along the axis of a copper ring 5 cm in radius, from 15 cm on one side to 15 cm on the other. What current runs round the ring, and when?

### The calculator's answer

The ring's EMF is −dΦ/dt, the rate of change of the magnetic flux through it (Faraday's law, A11.20). A point magnet of moment m on the axis at distance x sends through a ring of radius a the flux Φ = μ₀ m a² / (2 (a² + x²)^(3/2)). Carried at speed v, the flux changes at v dΦ/dx, and |dΦ/dx| is largest at x = a/2, where the EMF reaches 3 μ₀ m v (a/2) a² / (2 (a² + a²/4)^(5/2)) = 2.15802 × 10⁻⁴ V for m = 1 A m² and v = 1 m/s. The flux itself peaks at x = 0, at μ₀ m / (2a) = 1.25664 × 10⁻⁵ Wb, where its rate of change, and with it the EMF, passes through zero.

The ring is copper wire 1 mm in radius: its resistance is R = ρ 2πa / (π r²) = 1.72414 × 10⁻³ Ω and its inductance L = μ₀ a (ln(8a/r) − 7/4) = 2.66499 × 10⁻⁷ H, so its current follows EMF/R a time constant L/R = 0.155 ms behind (A11.22). At the peak, EMF/R is 0.12516 A. The current's sign is the one that opposes the change of flux (Lenz's law, A11.21): as the magnet comes the current pushes it away, and as it goes the current pulls it back.

### In the scene

A massless body carries the magnet at 1 m/s from x = 0.15 m to x = −0.15 m, and the copper ring stands at x = 0 on the same line. The step is 20 μs, an eighth of the ring's time constant. Each step the Scene computes the flux at the step's two ends, the EMF, and the ring's current by Tier 11b's exact step for a ring alone (A11.28). The run stops at 0.3 s.

### Look

Every figure below is read from the run, with the range it carries.

At t = 0.1 s the magnet is 5 cm from the ring and coming: the EMF is −1.33286 × 10⁻⁴ V and the current −0.076925 A, its size a little below EMF/R = 0.07731 A because the current lags its EMF.

At t = 0.125 s, the magnet at a/2 = 2.5 cm, the EMF has its largest size, −2.15802 × 10⁻⁴ V, as the closed form gives, and the current is −0.125157 A against EMF/R = 0.12516 A.

At t = 0.15 s the magnet is in the ring's plane. The flux is at its largest, 1.25664 × 10⁻⁵ Wb, the EMF is zero to the run's range, and the current is passing through zero.

At t = 0.175 s the magnet is 2.5 cm beyond: the EMF is +2.15802 × 10⁻⁴ V and the current +0.125157 A, the same size the other way.

At t = 0.3 s the current has fallen to 0.00416 A. The pushes did −2.02 × 10⁻⁶ J of work on the magnet's carrier. The heat's range, |x| ≤ 4 × 10⁻⁵ J, is twenty times wider than that work, so the ledger is kept only to its range, and this run cannot test it more finely. The bar on rails tests it to 10⁻¹³ J. The quasi-static ratio l/(cT) is 6.7 × 10⁻⁹, so the field has time to settle at every step (A11.26).

### What it shows

The current flows only while the flux changes. It runs one way as the magnet approaches and the other way as it leaves, with the largest current at a/2 on each side. In the ring's plane the flux is largest and the current is zero. Each half of the passage takes energy from the magnet's motion and turns it into heat.

### Try

[Faraday's ring](preset:FARADAYS_RING_1831); [a world with Lenz's law reversed](preset:LENZ_REVERSED); [a magnet in a copper pipe](preset:COPPER_PIPE_BRAKE).

### Build it yourself

```python
scene.set_step_size(decimal("0.00002", SECOND))
magnet = scene.add_object("Magnet", decimal("0.15", METRE), decimal("-1", METRE_PER_SECOND),
                          0.0 * METRE_PER_SECOND_SQUARED)
scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
scene.carry_magnet("Magnet's moment", decimal("1", AMPERE_METRE_SQUARED), magnet.id)
scene.stop_at_time(decimal("0.3", SECOND))
```

### Sources

Faraday, M., 1832, Philosophical Transactions of the Royal Society 122, 125, the law of induction. Lenz, H. F. E., 1834, Annalen der Physik 107, 483, the direction of the induced current. The ring's inductance is the thin-wire formula of Kirchhoff and Maxwell, as `physics/electromagnetism/induction/ring.py` gives it.
