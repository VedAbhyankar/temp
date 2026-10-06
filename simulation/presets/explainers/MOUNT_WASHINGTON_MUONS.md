### The question

In 1963 David Frisch and James Smith counted 563 muons an hour at 0.9952 c on Mount Washington, 1907 m above their sea-level station. A muon lives 2.197 μs on average. How many reach the sea?

### The calculator's answer

The fall takes 1907 m / 0.9952 c = 6.39176 μs of the ground's time. With one clock for every body, a share e^(−6.39176/2.19698) = 0.0545 survives: 30.7 an hour. The muon's own clock advances by t/γ, γ = 10.2185, so it ages 0.62551 μs, and e^(−0.62551/2.19698) = 0.75222 survive: 423.5 an hour. In the muon's frame the mountain moves and is contracted to 1907 m/γ = 186.62 m.

### In the scene

A relativistic scene in a plane, stepped every 10 ns. A muon starts at the summit's height, 1907 m, moving down at 0.9952 c, its mean life at rest MuLan's. A watch asks when it reaches y = 0, and the scene stops there.

### Look

At t = 6.40 μs s, the watch's event, validated against the calculator's 6.39176 μs. At the step's end the muon's clock reads 0.626316 μs, and the share surviving reads 0.751954.

The Evidence panel sets the dilation factor γ = 10.2185 beside the factor Frisch and Smith measured, 8.8 ± 0.8: 1.8σ apart, agreement. Their own calculation for the slowing of muons in the air gave an effective 8.4 ± 2. Newton's factor of 1 disagrees by 9.7σ. The sea-level count is printed as 408 an hour by one source and 412 by another; it enters the dataset once read from the paper.

### What it shows

The same events read in two frames: the ground says the muon's clock runs slow; the muon says the mountain is short. Both give 0.626 μs of the muon's life.

### Try

Set the speed to 0.99 c: γ = 7.0888 and 0.662 of the muons survive. Load [Muons at γ = 29.33](preset:MUONS_AT_GAMMA_29).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-8", SECOND))
scene.set_relativity(True)
height = RELATIVITY["height of the summit station above the sea-level one"].value
down = Vector2(0.0 * METRE_PER_SECOND, decimal("-0.9952", DIMENSIONLESS) * C)
muon = scene.add_body("Muon", Vector2(ZERO, height), down, MUON_MASS)
scene.set_lifetime(muon.id, MUON_LIFE)
sea = scene.watch_position(muon.id, 0.0 * METRE, axis=1)
scene.stop_when(sea)
```

### Sources

D. H. Frisch and J. H. Smith, Am. J. Phys. 31, 342 (1963), and the film Time Dilation: An Experiment with Mu-Mesons (1962); B. Rossi and D. B. Hall, Phys. Rev. 59, 223 (1941); MIT 8.20, length contraction.
