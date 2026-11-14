### The question

The same drop in the same stream as DYE_IN_A_STREAM, with the step halved, so the Courant number is one half. The upwind scheme of 13a.1 is exact at C = 1 and smears at any other value. How much does the smearing change the drop, and can the run tell it from the spreading in water?

### The calculator's answer

The upwind step of a current u on places dx has the modified equation c_t + u c_x = (u dx / 2)(1 − C) c_xx, so its artificial diffusion is D_num = u dx (1 − C) / 2. With u = 1 mm/s, dx = 20 µm and C = 1/2 this is 5.0 × 10⁻⁹ m²/s, which is 11.8 times fluorescein's D = 4.25 × 10⁻¹⁰ m²/s (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002)).

A Gaussian released 50 s before the start, whose variance grows at 2 (D + D_num) after that, has a peak of 1/√(2π σ²) with σ² = 2D(50 s + t) + 2 D_num t. From that, the peak is 1282.6 kg/m³ at 5 s and 880.6 kg/m³ at 15 s. These are the calculator's values; the run's readings below are compared with them.

### In the scene

The same 10 000 walkers of fluorescein as DYE_IN_A_STREAM, carried at 1 mm/s, and the same grid, with the step of 0.01 s, which gives C = u dt / dx = 0.5. 2D/3D: the grid is on one axis (set_axes(1)); in a plane or in space the same upwind step would run along each axis, and a solid grid is not built in 13a.

### Look

At 5 s the grid's peak is 1281.8 kg/m³, at x = 4.99 mm, against 1843.3 kg/m³ at C = 1 (the closed form for fluorescein's D alone is 1845.1). At 15 s the peak is 880.3 kg/m³, at x = 15.0 mm, against 1696.1 at C = 1 and 1697.2 for the closed form.

The calculator's peaks are 1282.6 at 5 s and 880.6 at 15 s, so the grid agrees with the modified equation to 0.1 % at both times. Its total mass is 1 kg/m² throughout.

### What it shows

Halving the Courant number makes the grid spread about twelve times faster than water would spread it: at 15 s the peak has fallen by half, where the base case keeps 99.9 % of its closed form. The walkers are not smeared, since they are not on the grid. So the same drop, followed as walkers and as a grid at C = 1/2, gives two different profiles: the walkers' is right, the grid's has acquired a numerical diffusion. The base case at C = 1 is the scheme's exact shift, and the lesson gives the reason.

### Try

[The base case at C = 1](preset:DYE_IN_A_STREAM); [the breakdown past C = 1](preset:DYE_IN_A_STREAM_COURANT_TWO); [the same drop in still water](preset:DYE_SPREADS).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from simulation.presets.tier13a_diffusion import _dye_in_a_stream

_dye_in_a_stream(scene, decimal("0.01", SECOND))  # C = u dt / dx = 1e-3 * 0.01 / 2e-5 = 0.5
```

### Sources

Warming and Hyett (1974), the modified equation of the upwind step (the lesson's list). Strang and Hancock, MIT 18.085/18.303, for the Courant condition. Culbertson, Jacobson and Ramsey, *Talanta* 56, 365–373 (2002), for D. The grid's readings were taken with a scratch script that calls `Scene.field_profile` at each moment, since `tools/run_preset.py` does not report dye grids.
