### The question

In 1977 Bailey and colleagues at CERN kept muons circling in a storage ring at γ = 29.33 and counted them as they decayed. A muon at rest lives 2.1969803 μs on average (MuLan, 2013). How long do these live, by the lab's clock?

### The calculator's answer

A body's own clock advances by dτ = dt/γ. At a steady speed, τ = t/γ, so its clock reaches one mean life τ₀ when the lab's reads γ τ₀ = 29.33 × 2.1969803 μs = 64.4374 μs. A share e^(−τ/τ₀) of the muons is left: e^(−1) = 0.367879 at that moment.

### In the scene

A relativistic scene in a plane, stepped every 0.5 μs. One muon of CODATA's rest mass moves along x with γ = 29.33, speed 0.999419 c. It stands for the stored population: its mean life at rest is set to MuLan's figure. A watch asks when its own clock reads τ₀, and the scene stops there. The ring's magnet bends the path in the experiment; the clock depends on the speed alone (A13.10), so the muon here flies straight, and Tier 11a's magnetic force will bend it.

### Look

At t = 64.5 μs s, the watch's event, validated: the calculator's moment is 64.4374 μs. The muon's clock reads 2.19911 μs, 62.30 μs behind the scene's, and the share left is 0.367522.

The Evidence panel sets γ τ₀ beside the measured mean lives: 64.419 ± 0.058 μs for positive muons, 0.3σ away, and 64.368 ± 0.029 μs for negative ones, 2.4σ away. Both agree. Newton's single clock predicts 2.197 μs: it disagrees by more than 1000σ.

### What it shows

Time dilation, the spec's acceptance scenario: a moving clock runs slow by γ, and the experiment that tests it best confirms it to 2 parts in 10³.

### Try

Load [Muons from Mount Washington reach the sea](preset:MOUNT_WASHINGTON_MUONS). Set the muon's speed to 0.6 c: the watch fires at 1.25 τ₀ = 2.74623 μs.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.5e-6", SECOND))
scene.set_relativity(True)
gamma = RELATIVITY["Lorentz factor of the stored muons"].value
muon = scene.add_body("Muon", Vector2(ZERO, ZERO), velocity_of_gamma(gamma), MUON_MASS)
scene.set_lifetime(muon.id, MUON_LIFE)
one_life = scene.watch_proper_time(muon.id, MUON_LIFE)
scene.stop_when(one_life)
```

### Sources

J. Bailey et al., Nature 268, 301 (1977); D. M. Webber et al. (MuLan), Phys. Rev. D 87, 052003 (2013); MIT 8.20, time dilation.
