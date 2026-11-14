### The question

If the same drop spread ten times faster, would its profile be the same shape at a tenth of the time? For D the grid alone is enough, so no walkers are needed: the walkers' radius is fixed by fluorescein's D, so this preset carries the grid alone.

### The calculator's answer

The concentration after time t from a point release of mass M is c = M exp(-x² / 4Dt) / √(4πDt). For D = 4.25 × 10⁻⁹ m²/s, ten times fluorescein's D (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002)), the drop released 50 s before the start has a spread of √(2 D · 50 s) = 0.65 mm at the grid's start and √(2 D · 150 s) = 1.13 mm at 100 s.

The shape depends on the product D t. The grid's time since release, 150 s, times ten gives D t of fluorescein at 1500 s. So at 100 s the profile is fluorescein's at 1500 s.

### In the scene

The grid of 1000 places at 20 µm, the window of 20 mm, the drop released 50 s before the start, the step of 2.5 s (r = D dt / dx² = 26.6, which Crank–Nicolson takes at any size; A13a.0.4). The marks fall every 25 s up to 100 s. Only the grid is in the scene: the walkers would need a radius for a diffusion constant ten times fluorescein's, and the radius is fixed by the Stokes–Einstein relation.

The 2D/3D switch: one axis, as in DYE_SPREADS. A plane or a solid grid would hold the same drop in two or three indices; tier 13a holds one axis of dye grid only.

### Look

At 25 s (grid time since start, 75 s after release) the peak is 499.60 kg/m³, the closed form 499.66: a difference of 0.016 kg/m³, 0.003 % of the peak. At 50 s the peak is 432.68 kg/m³, against 432.71. At 100 s it is 353.29 kg/m³, against 353.31, the largest difference 0.0031 kg/m³ (0.0009 % of the peak). The mass is 1 kg/m² at every mark.

### What it shows

Ten times D brings the same drop to its spreading in a tenth of the time, and the grid follows it. Read against fluorescein's run, the profile at 100 s is the one at 1500 s: a sweep in D is a sweep in D t, and the grid's time is the only place where the difference shows. The breakdown in step size is not reached here: r = 26.6 is far past the explicit bound (r = 1/2), so the implicit scheme carries it.

### Try

[The same drop on a grid of 0.5 mm places](preset:DYE_SPREADS_COARSE_GRID); [fluorescein's own drop](preset:DYE_SPREADS); [the same drop in a stream](preset:DYE_IN_A_STREAM).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from simulation.presets.tier13a_diffusion import drop, DX, GRID_STEP
from simulation.grid_field import SQUARE_METRE_PER_SECOND

scene.set_axes(1)
scene.set_step_size(decimal("25", SECOND))
scene.add_field("Fluorescein grid at ten times D", drop(0.0, diffusivity=4.25e-9), DX, GRID_STEP,
                decimal("4.25e-9", SQUARE_METRE_PER_SECOND))
scene.stop_at_time(decimal("100", SECOND))
```

### Sources

Culbertson, Jacobson and Ramsey, *Talanta* 56, 365–373 (2002), for fluorescein's D; the ten-fold D is a sweep point that no dye in the record has. A. Fick, *Annalen der Physik und Chemie* 170, 59 (1855), for the flux law. J. Crank and P. Nicolson, *Proceedings of the Cambridge Philosophical Society* 43, 50 (1947), for the implicit scheme. The grid's readings were taken with a scratch script that calls `Scene.field_profile` at each moment.
