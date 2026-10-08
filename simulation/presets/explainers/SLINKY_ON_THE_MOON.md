### The question

Cross and Wheatland filmed a plastic slinky of 48.7 g dropped from its top, and its bottom hung still for 0.27 ± 0.01 s before it fell. Take the same slinky to the Moon, where the pull is a sixth of the Earth's, hang it, and let go. It hangs shorter. Does its bottom wait a sixth as long, six times as long, or the same?

### The calculator's answer

Cross and Wheatland measured the slinky's mass, M = 48.7 g, and the period of its lowest swing hanging from its top, T₀ = 1.77 s. For an ideal slinky, of zero rest length, that swing is a quarter wave down the slinky, ω₀ = (π/2) √(k/M), so T₀ = 4 √(M/k) and

k = 16 M / T₀² = 16 × 0.0487 kg / (1.77 s)² = 0.248715 N/m.

The time the collapse front takes to reach the bottom is t_c = √(M/(3k)) (FALLING_SLINKY derives it from the lump's momentum, M g t). In terms of what was measured,

t_c = √(M T₀² / (48 M)) = T₀ / √48 = 1.77 s / 6.9282 = 0.255477 s.

The pull g has left the answer. It stretches the slinky in proportion to g, and it drives the lump at the front in proportion to g, and the two cancel: the front crosses the slinky's mass at a rate set by k and M alone. On the Moon the slinky hangs M g / (2k) = 0.159 m long, against 0.960 m on the Earth, and its bottom waits the same 0.2555 s. A rigid body's bottom falls ½ g t_c² in that time: 5.30 cm on the Moon, 32.0 cm on the Earth.

Measured on the Earth, 0.27 ± 0.01 s; predicted for every planet, 0.2555 s. They differ by 1.45 standard uncertainties and agree. The real slinky has a little mass in its end turns and a rest length, which the ideal model leaves out.

### In the scene

A flat scene standing on the Moon, stepped every 0.5 ms by velocity Verlet. The slinky is 20 bodies of 2.435 g, its mass and stiffness read from the PENDULUMS dataset (Cross and Wheatland's Table I and Table III), hung from (0, 1) m and placed in balance in the Moon's pull: the top body hangs at y = 0.984098 m and the bottom at y = 0.833033 m. The top spring is taken away at t = 0, which lets it go. Beside it a single body, "Rigid bottom", starts at the bottom's height and falls freely. A watch asks when the bottom has moved 0.1 mm.

### Look

At t = 0 s. The slinky hangs 0.166967 m below its top: the 20 bodies' (N + 1)/(2N) M g/k, a twentieth longer than the continuum's 0.159 m.

At t = 0.1 s. The top has fallen to 0.923164 m and moves down at 0.632 m/s. The bottom is at 0.833033 m, its velocity zero within 10⁻⁸ m/s. The rigid bottom has fallen 8.1 mm.

At t = 0.25 s. The top is at 0.83534 m, 2.3 mm above the bottom. The bottom moves at 4.2 × 10⁻⁷ m/s: the first trace of the front, since each spring pushes on its neighbour within the step. The rigid bottom has fallen 5.08 cm, which gives the Moon's pull here as 2 × 0.050757 m / (0.25 s)² = 1.624 m/s².

At t = 0.25525 ± 0.00025 s. The watch fires: the bottom has moved 0.1 mm. The window holds T₀/√48 = 0.255477 s.

At t = 0.3 s. The slinky is one lump at y = 0.812816 m, moving down at 0.487265 m/s, the rigid bottom's speed: the lump's momentum is the whole weight's impulse, M g t. The meetings of its turns have made 0.00383 J of heat, and the energy account balances.

The Evidence panel sets T₀/√48 = 0.255477 s beside the filmed collapse, 0.27 ± 0.01 s: 1.45 σ, agrees.

### What it shows

The time a push takes to cross a body is set by the body, its stiffness and its mass, and the pull that loads it does not enter. On a planet with twice the Earth's pull the slinky would hang twice as long and its bottom would wait the same quarter of a second. The same holds for the steel bar of STEEL_ROD_PUSHED: its crossing time L/c depends on its elastic modulus and its density, whatever pushes it.

### Try

Set the planet to the Earth and run again: the bottom hangs about 1.01 m below the top and waits the same 0.255 s. Set the count to 10 bodies: the wait changes by under a hundredth of a second. Read Slinky A, the metal one, from the dataset: 9.5 of its 86 turns lie collapsed while it hangs, which the ideal model leaves out, and its filmed time is also 0.27 s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("moon")
rows = find("PENDULUMS").measurements
mass = rows["Slinky B's mass"].value
period = rows["Slinky B's observed fundamental period"].value
ids = scene.add_slinky(
    "Slinky",
    mass,
    mass * 16.0 / (period * period),
    20,
    Vector2(0.0 * METRE, decimal("1", METRE)),
)
scene.remove_spring("Slinky top")
scene.add_body(
    "Rigid bottom",
    x=Vector2(decimal("0.1", METRE), scene.reading(ids[-1]).x[1]),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=mass * (1.0 / 20),
)
scene.watch_arrival(ids[-1], decimal("-0.0001", METRE), axis=1)
scene.stop_at_time(decimal("0.3", SECOND))
```

### Sources

R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", American Journal of Physics 80, 1051 (2012), arXiv 1208.4629: Table I (the mass), Table III (the period), section IV C (the collapse time and its uncertainty, one frame of 0.01 s). M. G. Calkin, "Motion of a falling spring", American Journal of Physics 61, 261 (1993). MIT 8.03 (Walter Lewin, Fall 2004): waves on a spring.
