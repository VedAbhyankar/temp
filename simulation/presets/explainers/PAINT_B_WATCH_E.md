**The question.** A bump of magnetic field is painted on an empty plane, pointing out of it, and nothing else is there. What does the field do next?

**The calculator's answer.** Ampère–Maxwell's law in empty space reads ε₀ μ₀ ∂E/∂t = curl B: a B that changes across space makes E grow, curling round the bump. Faraday's law, ∂B/∂t = −curl E, then makes B from that E, outside the first ring. The pair travels at c = 1/√(μ₀ ε₀). On the grid, with S = c dt / ds = 0.5, one Ampère–Maxwell half-step moves E by S times the difference of c B across one cell: for a Gaussian bump of 1 V/m and width 3 cm, the steepest difference across a 1 cm cell is about 1 × e^(−1/2) × (1 cm / 3 cm) = 0.202 V/m, so the first ring of E peaks near **0.101 V/m**, 3 cm from the centre.

**In the scene.** A plane of 60 × 60 cells, each 1 cm, between conducting walls, holding E in the plane and B across it. A Gaussian bump of c B_z, 1 V/m at its centre (0.3, 0.3) m and 3 cm wide, is painted on it; its values on the cells' faces reach 0.972604 V/m, the centre lying on a cell's corner. A probe reads the field at (0.45, 0.3) m, where the **Probe charge** marks the place. dt = 16.6782 ps; the scene's clock steps every 50 ps and stops at 1 ns.

**Look.**

*Before the run.* Press "Faraday" in lesson mode: E is zero everywhere, so its curl is zero and B does not change. Press "Ampère–Maxwell": a ring of E appears round the bump, E_y reaching 0.0987749 V/m at (0.33, 0.295) m, three cells from the centre, on the side where c B falls fastest. Press "Faraday" again: c B at the centre falls from 0.972604 to 0.921465 V/m, and at 4 cm from it, where nothing was painted beyond the Gaussian's tail, c B reads 0.490817 V/m: the field has begun to spread.

*t = 0.2 ns.* 11 grid steps. The ring has spread 5.5 cm; at the probe, 15 cm away, E_y = 0.00303109 V/m and c B_z = 0.00256737 V/m, the Gaussian's tail moving out ahead of the ring.

*t = 0.6 ns.* 35 steps. The front, 17.5 cm out, has passed the probe: E_y = 0.0178561 V/m, c B_z = 0.00355059 V/m. The field's energy, 1.26013 × 10⁻¹⁴ J per metre of depth, is the painted 1.25173 × 10⁻¹⁴ J give or take what the staggered times of E and B shift between them: the grid keeps its discrete energy exactly (A11.39).

*t = 1 ns.* 59 steps. The ring has reached the walls, 30 cm out, and comes back. The residual of Gauss's law in the plane's inside reads 2.2 × 10⁻¹⁶ V/m: E's divergence stays zero to rounding, since on the staggered grid the divergence of a curl is zero term by term.

**What it shows.** A changing B makes E, a changing E makes B, and the two together run outward at c. Neither law alone makes a wave: without the displacement current, E has no time derivative to grow by, and without Faraday's law B never changes.

**Try.** Switch Faraday's law off and step: E grows steadily under the fixed curl of the bump and nothing spreads. Paint the bump twice as wide: the first ring is half as strong, since its curl is half as steep. Paint a swirl of E in place of the bump of B.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00000000005", SECOND))
scene.add_field_grid("plane", cells=(60, 60), cell=decimal("0.01", METRE), boundary="conducting")
scene.paint_field("plane", "B", 2, (0.3, 0.3), 0.03, decimal("1", VOLT_PER_METRE))
scene.add_probe("probe", "plane", (0.45, 0.3))
```

**Sources.** K. S. Yee, *IEEE Trans. Antennas Propag.* 14, 302 (1966); A. Taflove and S. C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), ch. 3; MIT 8.02 Spring 2002 (W. Lewin), Lecture 22 (Maxwell's equations).
