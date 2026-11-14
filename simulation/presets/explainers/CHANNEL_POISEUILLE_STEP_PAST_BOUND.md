### The question

The channel of CHANNEL_POISEUILLE on eight places across, with its step set to 0.01 s, a step above the bound it can carry. The explicit diffusion step of 13a.3 has a bound h² / (4 ν). What does the Scene do with a step past it?

### The calculator's answer

With h = H / 8 = 0.125 m and ν = 0.5 m²/s, the bound is h² / (4 ν) = 0.015625 / 2 = 0.0078125 s. A step of 0.01 s is 1.28 times the bound, so the explicit scheme's amplification factor exceeds one for the shortest mode (A13a.3.4).

### In the scene

The channel of 13a.3, 8 places across and 16 along, driven by G = 1 m/s² with ν = 0.5 m²/s, and the step of 0.01 s. 2D/3D: the channel is a plane flow in two dimensions; a three-dimensional channel would need a third index, which 13a does not build.

### Look

The Scene refuses the first step of the run:

    ValueError: the channel's step is stable only up to h^2 / (4 nu) = 0.0078125 s (A13a.3.4), not 0.01 s

No reading follows the refusal. The refusal is in the step's own check, on the line of A13a.3.4, so it is raised before the first update.

### What it shows

A step past the bound is refused, and the run does not start. The bound belongs to the explicit scheme: the steady state is the same parabola at any step that the scheme takes. The refusal is the breakdown of the explicit diffusion step, and the fine grid of CHANNEL_POISEUILLE_FINE is the place where the bound is tightest, since h² falls by four.

### Try

[The channel on 8 places](preset:CHANNEL_POISEUILLE); [the channel on 16 places](preset:CHANNEL_POISEUILLE_FINE); [the base case's step at C = 1](preset:DYE_IN_A_STREAM).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal

scene.add_flow("Channel, 8 places across, step past the bound", kind="channel", n=8, nu=0.5,
               dt=decimal("0.01", SECOND))  # refused: 0.01 s > 0.0078125 s (A13a.3.4)
```

### Sources

The explicit bound h² / (4 ν) is the one of the lesson's 13a.3 (A13a.3.4). Hagen (1839) and Poiseuille (1846) are not read: `docs/sources/TO_READ.md`, entries for 13a.3.
