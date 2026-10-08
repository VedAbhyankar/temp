**The question.** Wind ten turns and a hundred turns of the trigger's ring 1 cm apart, drive the ten with 1 V at 100 000 rad/s, and close the hundred through 100 Ω. Does the voltage rise tenfold?

**The calculator's answer.** Bunched turns give L₁ = 10² L = 26.650 μH, L₂ = 100² L = 2.6650 mH and M = 10 × 100 × 0.107693 μH = 107.69 μH; their coupling k = M/√(L₁L₂) = 0.4041 (A11.23). Kirchhoff's law in the steady state gives the load's voltage over the source's, R_L ω M/|(R₂ + R_L + jωL₂)(R₁ + jωL₁) + ω²M²| = 1.6523. The ideal transformer's ratio is √(L₂/L₁) = N₂/N₁ = 10; the ring reaches k × 10 only with no load to draw on it and no resistance, and with k = 0.404 in air it gives 1.65 into 100 Ω, at an efficiency of 89.1%.

**In the scene.** A line along the common axis: the primary of 10 turns at 0 and the secondary of 100 turns at 0.01 m, stepped together by the implicit midpoint rule every 0.5 μs, 125 steps a period (A11.28). The run stops at 2 ms.

**Look.**

*t = 0.002 s.* Over the last period the secondary's current peaks at 16.595 mA: 1.6595 V across the load, 0.4% above the steady 1.6523 V. The gap is the primary's own transient, which dies with L₁/R₁ = 1.55 ms. The ledger is kept.

**What it shows.** A transformer is two rings sharing a flux. The turns ratio sets the ideal; the share of flux the coils share, k, and the load set what a real pair gives. Iron makes k close to 1, which is why every transformer has an iron core.

**Try.** Move the secondary closer: M and k rise. Raise the load to 10 kΩ: the ratio climbs toward k × 10 = 4.04.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.0000005", SECOND))
scene.add_ring(
    "Primary", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE), turns=10
)
scene.add_ring(
    "Secondary",
    decimal("0.01", METRE),
    decimal("0.05", METRE),
    decimal("0.001", METRE),
    turns=100,
    load=decimal("100", OHM),
)
scene.drive_ring_alternating(
    "Primary", decimal("1", VOLT), decimal("100000", RADIAN_PER_SECOND)
)
scene.stop_at_time(decimal("0.002", SECOND))
```

**Sources.** MIT 8.02 Spring 2002 (W. Lewin), Lecture 24; Purcell and Morin, ch. 8.
