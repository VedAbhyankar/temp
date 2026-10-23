### The question

A drop of fluorescein is put into a stream at one point and carried downstream. Does the current move the drop without changing how it spreads, and what does a grid of concentrations do with the same two effects in one step?

### The calculator's answer

With the current u along the axis and a release at the origin, the concentration is the still-water Gaussian moved downstream: c = M exp(-(x - ut)² / 4Dt) / √(4πDt), with D = 4.25 × 10⁻¹⁰ m²/s for fluorescein in water at 25 °C (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002); its uncertainty is not yet recorded in `docs/guides/data.md`). The centre is at ut and the variance is 2Dt, so the current changes the centre and leaves the spread alone.

The speed u = 1 mm/s is illustrative. No sourced speed for a stream is recorded yet, and the explainer makes no claim about any real river.

On a grid, the upwind step carries the dye at u exactly when the Courant number C = |u| dt / dx is one, and otherwise adds a numerical diffusion u dx (1 - C) / 2 to the physical one. At dx = 20 µm and C = 1/2 that is 5.0 × 10⁻⁹ m²/s, 11.8 times fluorescein's D. The split step applies one advection step and then one diffusion step in each time step.

### In the scene

10 000 fluorescein walkers of radius 0.577 nm in water at 298.15 K, on one axis, each carried by the current u = 1 mm/s and each place marked every second for 15 s (A12.89, A13a.1.1). The walkers' own step is the still-water walk of 13a.0 with the drift added. The radius is the Stokes–Einstein radius of D, a = k T / (6π η D) with η = 0.89 mPa s.

Beside them is the grid's concentration c(x), 1000 places at 20 µm, a window of 20 mm from −2.5 mm to 17.5 mm. The span is shortened to 15 s, so that the drift of 15 mm stays inside the window; a longer span would need a longer window, and the grid's cost in pure Python grows with the number of places and steps. The drop starts at the origin, where the walkers start, as the closed form of a point release of 1 kg/m² held 50 s before the grid starts; a point cannot be held on a grid. The grid's step is 0.02 s, so that C = u dt / dx = 1 and 750 steps run in the 15 s.

### Look

The walkers' centre, from their mean place, is at 5.0000 mm at 5 s, 10.0000 mm at 10 s and 14.9998 mm at 15 s, within the walkers' sampling standard error of about 1 µm of ut. Their mean square about that centre is 4.19 × 10⁻⁹ m² at 5 s, 8.45 × 10⁻⁹ m² at 10 s and 1.269 × 10⁻⁸ m² at 15 s, against 2Dt = 4.25, 8.50 and 12.75 × 10⁻⁹ m². Each is within the sampling error of 1.4 % for 10 000 walkers.

The grid's centre is at 5.000000, 10.000000 and 15.000000 mm, and its variance grows by 4.250 × 10⁻⁹, 8.500 × 10⁻⁹ and 1.275 × 10⁻⁸ m², which is 2Dt. Its mass is 1 kg/m² to 10⁻¹² relative at every time. Against the closed form moved by ut its largest error, in units of the peak, is 9.7 × 10⁻⁵, 1.6 × 10⁻⁴ and 2.1 × 10⁻⁴ at 5, 10 and 15 s; the peak falls from 1843 to 1765 and 1696 kg/m³ as the drop spreads.

### What it shows

The current moves the walkers and the grid to ut and leaves their spread at 2Dt, as the still-water preset does. The walkers and the grid agree at each time. At C = 1 the upwind step is an exact shift by one place, so the numerical diffusion u dx (1 - C) / 2 is zero and the grid's variance grows by 2Dt alone; at C = 1/2 the same grid would spread the dye about thirteen times faster than the walkers, and all of the extra would come from the scheme.

Splitting the two effects into one advection step and one diffusion step is a first-order approximation in general, with error (dt²/2) [A, B] per step, that is (dt/2) [A, B] per unit time, where A = -u d/dx and B = D d²/dx². Here A and B commute, so that error vanishes in the continuum, and the grid's remaining error is the truncation of each sub-step. The walkers take both effects in one move and need no splitting at all.

### Try

[Still water](preset:DYE_SPREADS).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier12_thermodynamics.units import KILOGRAM_PER_CUBIC_METRE
from engine.tier13a_continuum import diffusion
from simulation.grid_field import SQUARE_METRE_PER_SECOND

D = 4.25e-10
RELEASE = 50.0
DX = decimal("2e-5", METRE)
STREAM_SPEED = decimal("1e-3", METRE_PER_SECOND)
STREAM_INTERVAL = decimal("1", SECOND)
STREAM_TICK = decimal("0.02", SECOND)
STREAM_CENTRE = 7.5e-3


def drop(window_centre):
    return [Quantity(diffusion.gaussian(window_centre + x, D, RELEASE), KILOGRAM_PER_CUBIC_METRE)
            for x in diffusion.positions(1000, DX.value)]


scene.set_axes(1)
scene.set_step_size(STREAM_INTERVAL)
scene.add_brownian_grains("Fluorescein in a stream, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                          decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                          STREAM_INTERVAL, axes=1, seed=13, drift=STREAM_SPEED)
scene.add_field("Fluorescein grid in a stream", drop(STREAM_CENTRE), DX, STREAM_TICK,
                decimal(str(D), SQUARE_METRE_PER_SECOND), speed=STREAM_SPEED,
                centre=decimal(str(STREAM_CENTRE), METRE))
scene.stop_at_time(decimal("15", SECOND))
```

### Sources

Culbertson, Jacobson and Ramsey, *Talanta* 56, 365–373 (2002), doi 10.1016/s0039-9140(01)00602-6, for D (uncertainty not yet recorded in `docs/guides/data.md`). A. Fick, *Annalen der Physik und Chemie* 170, 59 (1855), for the flux law. Strang and Hancock, MIT 18.085/18.303, for the schemes and splitting. Courant, Friedrichs and Lewy, *Mathematische Annalen* 100, 32 (1928), for the bound C ≤ 1. The current's speed is illustrative; no source is recorded for it.
