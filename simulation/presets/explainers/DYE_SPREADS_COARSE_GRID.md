### The question

The same drop of fluorescein as DYE_SPREADS, put on a grid whose places are 0.5 mm apart, where DYE_SPREADS uses 20 µm. The spread at 1000 s is 0.92 mm, so a place is about a half of a spread. How far can a grid this coarse follow the Gaussian before its error is visible?

### The calculator's answer

The concentration after time t from a point release of mass M is c = M exp(-x² / 4Dt) / √(4πDt), with D = 4.25 × 10⁻¹⁰ m²/s (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002); its uncertainty is not yet recorded). The spread √(2Dt), t counted from the release 50 s before the grid starts, is 0.21 mm at the grid's start and 0.94 mm at 1000 s.

A grid of places spaced dx resolves a spread σ when dx is well below σ. At 1000 s a spread is 1.9 places, and at the grid's start it is 0.41 of a place: a place is 2.4 spreads wide. Below about four places per spread the sampled sum c dx stops being the mass, and the profile's peak is set by where the places happen to fall.

### In the scene

80 places at 0.5 mm, a 40 mm window (21 spreads at 1000 s on each side), on one axis (set_axes(1)). The grid's time step is 2.5 s, so r = D dt / dx² = 0.0043, far inside Crank–Nicolson's reach. The drop is the closed form of a 1 kg/m² point release held 50 s before the grid starts, sampled on these places. Each place marked every 250 s up to 1000 s.

The 2D/3D switch: this grid lives on one axis. On a plane the same drop would be an array of places in two indices, and in space in three; the engine holds dye grids on one axis only. A solid grid waits for a three-index field array, which tier 13a does not build.

### Look

At t = 250 s the grid's peak is 656.2 kg/m³ at x = -0.25 mm, against 790.0 kg/m³ for the closed form: 16.9 % low. The largest difference between the grid and the closed form is 42.7 kg/m³, 5.4 % of the peak. Its mass is 0.9302 kg/m², not 1.

At t = 500 s the peak is 519.4 kg/m³, against 583.5: 11.0 % low; the largest difference is 38.7 kg/m³, 6.6 % of the peak. At t = 1000 s the peak is 386.4 kg/m³, against 422.3: 8.5 % low; the largest difference is 25.1 kg/m³, 5.9 % of the peak. The mass stays 0.9302 kg/m² at every time, so the loss comes from the release and is carried along.

### What it shows

A grid at one spread per place loses both its mass and its peak. The loss is not the scheme's second-order error from DYE_SPREADS, which was 10⁻⁴ of the peak at 20 µm; it is in the first sample. Sampling the release at 0.5 mm places drops 7 % of the dye before the run begins, and the peak errors above follow from that. The breakdown is the sampling of the initial profile, and the rule to keep is that the places must be well below the spread at the release, and the end of the run has no bearing on it.

### Try

[The same drop on 20 µm places](preset:DYE_SPREADS); [the same drop at ten times D](preset:DYE_SPREADS_TEN_TIMES_D); [the same drop in a stream](preset:DYE_IN_A_STREAM).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier13a_continuum import diffusion
from simulation.presets.tier13a_diffusion import drop, GRID_STEP, INTERVAL
from simulation.grid_field import SQUARE_METRE_PER_SECOND

dx = decimal("5e-4", METRE)
scene.set_axes(1)
scene.set_step_size(INTERVAL)
scene.add_field("Fluorescein grid, 0.5 mm places", drop(0.0, cells=80, dx=dx.value), dx, GRID_STEP,
                decimal("4.25e-10", SQUARE_METRE_PER_SECOND))
scene.stop_at_time(decimal("1000", SECOND))
```

### Sources

Culbertson, Jacobson and Ramsey, *Talanta* 56, 365–373 (2002), for D. A. Fick, *Annalen der Physik und Chemie* 170, 59 (1855), for the flux law. J. Crank and P. Nicolson, *Proceedings of the Cambridge Philosophical Society* 43, 50 (1947), for the scheme. Strang and Hancock, MIT 18.085/18.303, for the sampling. The grid's readings were taken with a scratch script that calls `Scene.field_profile` at each moment, since `tools/run_preset.py` does not report dye grids.
