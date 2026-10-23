### The question

A drop of fluorescein is put into still water at one point. Its concentration spreads out as a Gaussian. Can the spread be followed by tracking the dye's molecules as walkers, or does the profile need a field on a grid, and which of the two reaches one percent?

### The calculator's answer

The concentration after time t from a point release of mass M is c = M exp(-x² / 4Dt) / √(4πDt), with D = 4.25 × 10⁻¹⁰ m²/s for fluorescein in water at 25 °C (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002); its uncertainty is not yet recorded). Its variance is 2Dt. At 1000 s the spread is 0.92 mm and the peak is 432.7 m⁻¹ for unit mass.

A walker's place is Gaussian with the same variance. Read as a histogram of N walkers, a bin holding the fraction p of them has relative noise about 1 / √(Np), so the profile cannot be better than that in its worst bin. A grid of concentrations has no such noise: its error is the scheme's truncation error, which is second order in the spacing.

### In the scene

10 000 fluorescein walkers of radius 0.577 nm in water at 298.15 K, on one axis, each place marked every 250 s up to 1000 s (A12.89). The radius is the Stokes–Einstein radius of D, a = k T / (6π η D) with η = 0.89 mPa s.

Beside them is the grid's concentration c(x): 1000 places at 20 µm, a window of 20 mm centred on the release, which is 7.5 spreads at 1000 s on each side (A13a.0.1 asks for six). The grid starts from the closed form of a point release of 1 kg/m² held 50 s before the grid starts, since a point cannot be held on a grid; so at the grid's time t it is the closed form at t + 50 s. Its step is 2.5 s, so r = D dt / dx² = 2.66, which Crank–Nicolson takes at any size (A13a.0.4).

### Look

At t = 250 s the walkers' mean square distance is 2.16 × 10⁻⁷ m², and at t = 1000 s it is 8.47 × 10⁻⁷ m². At 500 s the walkers' mean square is 4.30 × 10⁻⁷ m², against 2Dt = 4.25 × 10⁻⁷ m²; at 250 s 2Dt is 2.12 × 10⁻⁷ m², at 1000 s 8.50 × 10⁻⁷ m². The walkers' profile, binned into quarter spreads over four spreads each side, has its worst bin (of those holding a tenth of the peak) off by 17.8 %, 11.5 % and 9.7 % at 250, 500 and 1000 s. The test of tier 13a uses a different sample (seed 1, 10⁴ walkers, read at 1000 s) and its worst bin is 12.1 %.

The grid's largest error against the closed form, in units of its peak, is 1.5 × 10⁻⁴, 9.4 × 10⁻⁵ and 5.3 × 10⁻⁵ at 250, 500 and 1000 s. Its peaks are 789.99, 583.46 and 422.28 kg/m³, against 789.87, 583.41 and 422.26 for the closed form; its mass is 1 kg/m² to 10⁻¹⁴ at every time.

### What it shows

The walkers and the grid describe the same spreading law, and the mean square of each agrees with 2Dt within its sampling noise. With ten thousand walkers the worst bin stays near ten percent, so the walkers cannot give the profile to one percent; the grid's error at 1000 s is about 190 times below one percent. Following molecules is the wrong abstraction for a profile: the profile is the field, and the field is what the grid holds.

### Try

[Perrin's grains in the plane](preset:PERRINS_RINGS); [on a line](preset:CHAUDESAIGUES_ON_A_LINE); [the same drop in a stream](preset:DYE_IN_A_STREAM).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier12_thermodynamics.units import KILOGRAM_PER_CUBIC_METRE
from engine.tier13a_continuum import diffusion
from simulation.grid_field import SQUARE_METRE_PER_SECOND

D = 4.25e-10
RELEASE = 50.0
DX = decimal("2e-5", METRE)
INTERVAL = decimal("250", SECOND)
GRID_STEP = decimal("2.5", SECOND)


def drop(window_centre):
    return [Quantity(diffusion.gaussian(window_centre + x, D, RELEASE), KILOGRAM_PER_CUBIC_METRE)
            for x in diffusion.positions(1000, DX.value)]


scene.set_axes(1)
scene.set_step_size(INTERVAL)
scene.add_brownian_grains("Fluorescein, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                          decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                          INTERVAL, axes=1, seed=13)
scene.add_field("Fluorescein grid", drop(0.0), DX, GRID_STEP,
                decimal(str(D), SQUARE_METRE_PER_SECOND))
scene.stop_at_time(decimal("1000", SECOND))
```

### Sources

Culbertson, Jacobson and Ramsey, *Talanta* 56, 365–373 (2002), doi 10.1016/s0039-9140(01)00602-6, for D (uncertainty not yet recorded in `docs/guides/data.md`). A. Fick, *Annalen der Physik und Chemie* 170, 59 (1855), for the flux law. Strang and Hancock, MIT 18.085/18.303, for the schemes. J. Crank and P. Nicolson, *Proceedings of the Cambridge Philosophical Society* 43, 50 (1947), for the implicit scheme.
