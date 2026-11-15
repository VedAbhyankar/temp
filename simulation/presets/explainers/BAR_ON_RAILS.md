### The question

A conducting bar of 0.1 kg slides at 2 m/s along two rails 20 cm apart, through a field of 0.5 T at right angles to them. The rails are joined at one end, so the bar and the rails make one circuit of 0.01 Ω. How fast does the bar slow, and where does its kinetic energy go?

### The calculator's answer

The bar sweeps area at the rate l v, so the flux through the circuit changes at B l v, and the motional EMF is B l v (A11.20). The current B l v / R in the bar feels the force B l I = (B l)² v / R, opposed to the motion by Lenz's law. Newton's second law gives m dv/dt = −(B l)² v / R, so v = v₀ e^(−t/τ) with τ = m R / (B l)² = 0.1 s. The heat R I² at each moment is (B l)² v² / R, the rate at which the kinetic energy falls, so after any time the heat equals the kinetic energy lost.

### In the scene

A plane scene with no planet holds a 0.1 kg body at 2 m/s along x. The bar on rails (`add_bar_on_rails`) brakes it with −(B l)² v / R along the rails (A11.30), and the ledger books the heat (A11.31). The step is 0.1 ms, a thousandth of τ, and the run stops at 0.2 s.

### Look

Every figure below is read from the run.

At 0.02 s the bar moves at 1.63894 m/s against v₀ e^(−0.2) = 1.63746 m/s, and the circuit has turned 0.0659958 J into heat.

At 0.1 s, one time constant, the bar moves at 0.736127 m/s against 2/e = 0.735759 m/s. The run is 0.05 % fast, the order of h/τ = 0.001.

At 0.2 s the bar moves at 0.270671 m/s and has gone 0.1731 m. The heat is 0.196442 ± 4.2 × 10⁻⁷ J. The kinetic energy lost is ½ (0.1 kg)(4 − 0.270671²) m²/s² = 0.196337 J, which is 1.0 × 10⁻⁴ J below the heat, the step's error of order h/τ. The pushes' work, −0.196442 J, matches the heat to 1.8 × 10⁻¹³ J, the ledger's own account.

### What it shows

Motion through a field drives a current, and the current's push takes the motion's energy and gives it to the circuit as heat. The speed decays with one time constant, set by the mass, the resistance and B l. Eddy-current brakes work this way, and so does the copper pipe.

### Try

[A magnet in a copper pipe](preset:COPPER_PIPE_BRAKE); [Faraday's ring](preset:FARADAYS_RING_1831).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
bar = scene.add_body("Bar", Vector2(0.0 * METRE, 0.0 * METRE),
                     Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                     decimal("0.1", KILOGRAM))
scene.add_bar_on_rails("Rails", bar.id, decimal("0.2", METRE), decimal("0.5", TESLA),
                       decimal("0.01", OHM))
scene.stop_at_time(decimal("0.2", SECOND))
```

### Sources

The motional EMF is Faraday's law applied to a moving circuit (Faraday 1832, Philosophical Transactions 122, 125). The closed form v₀ e^(−t/τ) is `physics/electromagnetism/induction/motional.py`'s `BarOnRails`. The bar, the rails and the field are chosen and are no historical figures.
