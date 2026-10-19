### The question

Did Saha's equilibrium get recombination right? Planck 2018 measures the redshift of recombination, z_* = 1089.92 ± 0.25 (Table 2, column TT,TE,EE+lowE+lensing; read in the arXiv text of 1807.06209 on 2026-10-19). Saha's equilibrium, the previous preset's law, puts half the hydrogen ionised at z = 1369.06, and the optical depth to Thomson scattering reaches one at z = 1291.06 (a labelled estimate of last scattering). Both are set against Planck's z_*.

### The calculator's answer

Saha's half-ionisation: z = 1369.06, range [1367.14, 1370.96]. Saha's last scattering, τ = 1: z = 1291.06, range [1289.39, 1292.76], the range covering the three inputs' 3 σ boxes and Richardson's quadrature error (3.4 × 10⁻⁶ in τ). Planck's z_*: 1089.92 ± 0.25.

The separations, in standard uncertainties (A0.40): Saha's half-ionisation lies 1116.5 σ above z_* (the least separation the range allows is 1108.9 σ), so it disagrees. Saha's last scattering lies 804.6 σ above (least 797.8 σ), so it disagrees too.

### In the scene

The flow of two galaxies at 1 and 10 Mpc, run to Planck's epoch: the cosmic time at z_* = 1089.92, 372 kyr after the big bang.

At t = 0 s the galaxies sit at their places, moving at their Hubble velocities; at t = 372 kyr the far galaxy has moved by H₀ t times its 10 Mpc, about 2.4 × 10⁻⁴ Mpc. The run is 119 kyr longer than the base case's, the time between Saha's half-ionisation (253 kyr) and Planck's (372 kyr).

### Look

The two epochs differ by 119 kyr. Saha's equilibrium reaches the neutral state about a third of the way earlier than Planck's measured recombination.

### What it shows

This is a breakdown of the model. The gap of 279 in redshift is the model's failure: Saha's equilibrium has no term for the Lyman-α photons that re-excite the atoms, and so it ionises the hydrogen too early (A18.4). The statistical verdict, "disagrees", is the comparison of a model with a measurement. The gap is the breakdown itself, so no model error is added to Saha's prediction to close it. Peebles's three-level atom, the next slice, supplies the Lyman-α term and is the test of this explanation.

### Try

Move the Saha epoch by the 3 σ box of its inputs: the least separation stays above 790 σ at the box's corners, so no input's uncertainty closes the gap.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from simulation.datasets.cosmology import PLANCK_H0

H0 = PLANCK_H0.value.value
STOP = 11742296323539.787
STEPS = 400
scene.set_axes(2)
scene.set_step_size(Quantity(STOP / STEPS, SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(False)
for name, x_mpc in (("Near host", 1.0), ("Far host", 10.0)):
    x0 = x_mpc * MEGAPARSEC_M
    scene.add_body(name, x=Vector2(Quantity(x0, METRE), Quantity(0.0, METRE)),
                   v=Vector2(Quantity(H0 * x0, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
                   mass=Quantity(1.0, KILOGRAM))
scene.stop_at_time(Quantity(STOP, SECOND))
```

### Sources

- Aghanim et al., Planck 2018 results VI, A&A 641, A6 (2020), DOI 10.1051/0004-6361/201833910, arXiv:1807.06209, Table 2 (z_*).
- Saha, Phil. Mag. 40, 472 (1920); Saha, Proc. R. Soc. A 99, 135 (1921).
- Peebles, ApJ 153, 1 (1968) (the three-level atom, the next slice).
