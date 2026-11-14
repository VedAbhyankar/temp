### The question

On 29 August 1831 Faraday wound two coils of copper wire on a welded ring of soft iron six inches across, one coil to a battery and the other to a galvanometer. When he closed the battery's circuit the galvanometer swung and settled back. When he opened it the needle swung the other way, and while the battery's current was steady it did not move (the record `INDUCTION`, from the Philosophical Transactions of 1832). How does a steady current in one coil leave the other alone, while making and breaking it does not?

### The calculator's answer

The second coil's EMF is −dΦ/dt, where Φ is the flux of the first coil's field through it: Φ = M I₁, with M the two coils' mutual inductance. A steady I₁ gives a steady flux and no EMF. When the battery is connected, I₁ rises from zero to V/R₁ with the first coil's time constant L₁/R₁, and the second coil's EMF is −M dI₁/dt, a pulse one way. When it is disconnected, I₁ falls back and the pulse goes the other way. The two coils form a coupled pair, stepped together by the implicit midpoint rule (A11.28).

Each coil here is a copper ring of the ring's radius, 3 inches = 0.0762 m, of wire 1 mm in radius: R = 2.62759 × 10⁻³ Ω, L = 4.46490 × 10⁻⁷ H, L/R = 0.170 ms. The battery's EMF, 1 mV, is chosen: Faraday printed none, and the pattern of the pulses does not depend on it. With the battery connected, the steady current is V/R₁ = 0.38057 A.

### In the scene

The two coils stand 5 cm apart on one axis, in air. Faraday's iron is left out: it raised the mutual flux many times over, and the scene's rings are coils in empty space (A11.30). The battery is connected at t = 0 and disconnected at 2 ms. The step is 2 μs and the run stops at 4 ms.

### Look

The coupled pair's currents are computed in floats by the implicit midpoint rule. They are estimates and carry no proven range; the ledger's terms carry their ranges.

At 0.1 ms the battery's coil carries 0.1711 A and is still rising. The galvanometer's coil carries −0.0181 A, the pulse at make.

At 1.9 ms the battery's coil has reached 0.3806 A, its steady V/R₁, and the galvanometer's current has decayed to −1.0 × 10⁻⁵ A: nothing, while the current is steady.

At 2.1 ms, just after the break, the battery's coil is falling, at 0.2082 A, and the galvanometer's coil carries +0.0182 A, the pulse the other way.

At 3.5 ms both currents are below 10⁻⁴ A. The ledger has kept its account: the battery supplied 6.96485 × 10⁻⁷ J, and the heat in the two coils is 6.96105 × 10⁻⁷ J. The gap of 3.8 × 10⁻¹⁰ J is the midpoint rule's error in the coupled step, well inside the share the ledger allows (A11.31).

### What it shows

Only a changing current induces. The pulses at make and at break are equal in size and opposite in sign. Each lasts a few time constants and is gone long before the battery's current settles, which is why Faraday saw the needle swing back.

### Try

[A magnet through a ring](preset:MAGNET_THROUGH_A_RING); [a bar on rails](preset:BAR_ON_RAILS).

### Build it yourself

```python
radius = INDUCTION["Faraday's ring, external diameter"].value * decimal("0.5", DIMENSIONLESS)
scene.set_step_size(decimal("0.000002", SECOND))
scene.add_ring("Battery's coil", decimal("0", METRE), radius, decimal("0.001", METRE))
scene.add_ring("Galvanometer's coil", decimal("0.05", METRE), radius, decimal("0.001", METRE))
scene.drive_ring("Battery's coil", decimal("0.001", VOLT), switched_off_at=decimal("0.002", SECOND))
scene.stop_at_time(decimal("0.004", SECOND))
```

### Sources

Faraday, M., 1832, "Experimental Researches in Electricity", First Series, Philosophical Transactions of the Royal Society 122, 125–162, paragraphs 27 to 30. The ring is six inches across, a figure from the Royal Institution's account of the ring (the paragraph numbers to read). The record is `INDUCTION` in `simulation/datasets/induction.py`.
