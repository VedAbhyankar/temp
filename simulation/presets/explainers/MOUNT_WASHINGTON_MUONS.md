### The question

In 1962 David Frisch and James Smith of MIT carried a scintillator to the top of Mount Washington, New Hampshire. Under 2½ ft of iron it stopped muons that had arrived with 0.9950 to 0.9954 c, and timed each decay: 563 ± 10 an hour over six one-hour runs. They carried it down to Cambridge, 6255 ft = 1907 m lower, with less iron above it so that the air made up the difference, and counted 408 ± 9 an hour over five runs. A muon at rest lives 2.197 μs on average. How many of the summit's muons should reach the sea?

### The calculator's answer

The fall at 0.9952 c takes 1907 m / 0.9952 c = 6.39176 μs of the ground's time. With one clock for every body, a share e^(−6.39176/2.19698) = 0.0545 survives: 30.7 an hour of 563. Frisch and Smith read their own decay chart at 6.4 μs and expected "about 27" of the 568 in one run. The muon's own clock advances by t/γ, γ = 10.2185, so it ages 0.62551 μs, and e^(−0.62551/2.19698) = 0.75222 survive: 423.5 an hour. In the muon's frame the mountain moves and is contracted to 1907 m/γ = 186.62 m.

Frisch and Smith made their own prediction in 1963 with the mean life then known, τ = 2.211 ± 0.003 μs, and an effective γ of 8.4 ± 2 that allows for the muons slowing in the air, from 10.2 to 6.8 rest energies, and for muons arriving at a slant. Their share is exp(−1907 m/(γ c τ)): 0.710 at γ = 8.4, from 0.638 at γ = 6.4 to 0.758 at γ = 10.4. They call the ± 2 "essentially only guessed at".

### In the scene

A relativistic scene in a plane, stepped every 10 ns. A muon starts at the summit's height, 1907 m, moving down at 0.9952 c, its mean life at rest MuLan's. A watch asks when it reaches y = 0, and the scene stops there.

### Look

At t = 6.40 μs. The watch's event, validated against the calculator's 6.39176 μs. At the step's end the muon's clock reads 0.626316 μs, and the share surviving reads 0.751954.

The Evidence panel sets each prediction of the share beside the measured one. Frisch and Smith subtracted the accidental coincidences, 13 ± 2 an hour at the summit and 11 ± 2 at sea level: (408 − 11)/(563 − 13) = 397/550 = 0.722 ± 0.021. Einstein's share from the muon's own clock, 0.751954, agrees at 1.43σ. Frisch and Smith's own 1963 prediction, 0.638 to 0.758, agrees at 0.57σ from its centre. Newton's one clock, 0.0545, disagrees by 31.8σ. The dilation factor reads the same way: γ = 10.2185 beside their measured 8.8 ± 0.8 agrees at 1.77σ, and Newton's factor of 1 disagrees by 9.75σ. The authors warn that the error of their 8.8 "is probably somewhat greater than the 0.8 quoted", which counts only the statistics.

### What it shows

The same events read in two frames: the ground says the muon's clock runs slow; the muon says the mountain is short. Both give 0.626 μs of the muon's life, and three in four of the muons arrive where one clock would leave one in eighteen. The measured share lies a little below the constant-speed 0.752 because the real muons slowed in the air, and their γ fell with them.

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

D. H. Frisch and J. H. Smith, Am. J. Phys. 31, 342 (1963): Table I and p. 348, the counts and the path; p. 355, the ratio and the factors; and the film Time Dilation: An Experiment with Mu-Mesons (1962); B. Rossi and D. B. Hall, Phys. Rev. 59, 223 (1941); MIT 8.20, length contraction.
