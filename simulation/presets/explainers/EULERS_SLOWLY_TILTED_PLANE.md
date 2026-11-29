### The question

Tilt a plane slowly under a resting block. At the angle α_s with tan α_s = μ_s the plane can no longer hold it. If the friction of a sliding block were the same as the friction at rest, the block would start with no net push along the plane at all: it would creep off, its speed growing from nothing. Euler wrote in 1748 ("Sur le frottement des corps solides", printed in the Berlin Memoirs for 1748, 1750) that a block never leaves a plane in that way: it breaks loose and runs. He took this as evidence that the sliding friction is smaller than the friction at rest, and proposed to measure the sliding friction from the time a block takes to run a measured length of the plane. Which world does the run show?

### The calculator's answer

Along the plane the block's weight pulls m g sin α and the plane's normal force is N = m g cos α. Sliding, friction is μ_k N up the plane, so Newton's second law along the plane gives

a = g (sin α − μ_k cos α).

At α = 37°, with the planet's pull at the plane g = 9.82022 m/s² (the normal force of BLOCK_HOLDS_ON_A_SLOPE, 8.50456 N on 1 kg at 30°, over cos 30°):

- steel sliding at μ_k = 0.57: a = 9.82022 (0.601815 − 0.57 × 0.798636) = 1.43957 m/s²;
- one coefficient, μ_k = μ_s = 0.74: a = 9.82022 (0.601815 − 0.74 × 0.798636) = 0.106301 m/s².

From rest a block runs s = a t²/2, so Euler's reading of the sliding coefficient from a time t over a length s is

μ_k = tan α − 2 s / (g t² cos α).

Each coefficient is the handbook's figure printed to two decimals, held as ± 0.005 (half a unit of the last digit): a in each lane carries ± 0.005 g cos α = ± 0.0392 m/s².

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0. Two static planes 4 m by 1 m, turned 37°, 3 m apart; on each a 1 kg steel block 0.2 m by 0.1 m at rest, its centre 0.55 m out along the plane's normal. Both pairs hold μ_s = 0.74 (mild steel on mild steel, dry); the Steel lane slides at the handbook's 0.57, the Euler's no lane at 0.74. The scene stops at 0.9 s.

The slow tilt is a stand-in: a turning static body is not a capability of the engine yet. A plane tilted slowly enough holds the block at rest until the angle of slip, so the run starts where a slow tilt leaves the block: at rest, on a plane already past it. 37° lies past atan 0.745 = 36.69°, the top of 0.74 as printed; nearer the angle of slip, the run could not decide whether the block holds.

### Look

At t = 0.9 s the Steel block moves at (−1.03472, −0.779721) m/s, ± (0.037, 0.028): 1.29561 m/s along the plane, a = 1.43957 m/s². It has run 0.582380 m from its start, ± 0.035 m.

The Euler's no block moves at (−0.0764101, −0.0575792) m/s, 0.0956742 m/s along the plane, a = 0.106305 m/s², and has run 0.0430013 m.

Euler's reading of the Steel run, s = 0.582380 m in t = 0.9 s: μ_k = 0.753554 − 2 × 0.582380 / (9.82022 × 0.81 × 0.798636) = 0.570204, ± 0.011 from the run's range on s. The same reading of the other lane gives 0.740016. The run's place lags a t²/2 by a dt t / 2 = 0.00065 m (each step moves the place with the velocity it starts with), which shifts the reading by 0.0002, well inside its range.

Turn on the forces in the plane view: at each lane's two contact points the blue arrow is the plane's normal force on the block and the red arrow its friction, up the plane. At 0.3 s both blocks are pressed with N = 7.84278 N, m g cos 37°; the Steel block's friction totals 4.47038 N, 0.57 N, and the Euler's no block's 5.80365 N, 0.74 N, against a pull down the plane of m g sin 37° = 5.91 N.

### What it shows

With one coefficient for rest and sliding, a block just past its angle of slip leaves at a crawl: at 37° it needs 0.9 s to move 4.3 cm, and at the angle of slip itself it would not move at all. Steel's 0.57 makes it run 58 cm in the same time. Euler's brisk start is the sign that μ_k < μ_s, and his descent turns a stopwatch and a ruler into μ_k.

The handbook prints no uncertainty for its 0.74 and 0.57, so the evidence row, one coefficient (0.74) beside the measured sliding 0.57, is undecided in σ. The figures Euler himself may have quoted were not read: his memoir is known here through the Euler Archive's record of it (E143), and its pages are listed in `docs/project/sources/TO_READ.md`.

### Try

Set the Euler's no lane's kinetic coefficient to 0.6 and watch its block leave faster. Tilt both planes to 40°: the steel block runs at 2.02 m/s² (BLOCK_SLIDES_DOWN_A_SLOPE). Tilt to 36° and both blocks hold.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("37", DIMENSIONLESS))
across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # each plane's outward normal
for lane, name, sliding in ((0, "Steel", "Mild steel on mild steel, dry, sliding"),
                            (3, "Euler's no", "Mild steel on mild steel, dry, static")):
    offset = Vector2(decimal(str(lane), METRE), 0.0 * METRE)
    plane = scene.add_static_body(f"{name} plane", x=offset,
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)), orientation=tilt)
    block = scene.add_rigid_body(f"{name} block", x=offset + decimal("0.55", METRE) * across,
        v=STILL, mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)), orientation=tilt)
    surface = f"steel, {name.lower()}"
    scene.set_surface(plane.id, surface)
    scene.set_surface(block.id, surface)
    scene.set_friction(surface, surface, FRICTION["Mild steel on mild steel, dry, static"],
                       FRICTION[sliding])
scene.stop_at_time(decimal("0.9", SECOND))
```

### Sources

- L. Euler, "Sur le frottement des corps solides", Mémoires de l'académie des sciences de Berlin 4 (1748, printed 1750), 122-132; Opera Omnia II.8, 54-63; Eneström 143. Read through the Euler Archive's record, [scholarlycommons.pacific.edu/euler-works/143](https://scholarlycommons.pacific.edu/euler-works/143): kinetic friction below static, the descent of a plane as its measurement, and no descent infinitely slow. The memoir's own pages were not read.
- R. L. Weber, K. V. Manning and M. W. White, College Physics, 4th ed., table of coefficients of friction, through The Physics Factbook: mild steel on mild steel, dry, 0.74 and 0.57.
