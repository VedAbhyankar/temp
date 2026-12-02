### The question

Galileo's folio 116v carries his own arithmetic: five square roots, each cut to a whole number of punti. Do the written roots hold the exact roots of the numbers he had, and did he cut or round?

### The calculator's answer

The exact roots are 1306.39, 1329.06, 1460.68, 1131.37 and 1159.66 punti. Each lies in [n, n + 1), the range Galileo's written n stands for if he cut. A rounding would have written 1306, 1329, 1461, 1131 and 1160; two of his five, 1460 and 1159, differ from that, so his rule was the cut.

### In the scene

Five bodies at rest, each at the place its written root stands for: [n, n + 1) punti, with the punto between 0.94 and 0.967 mm. The run stops after one step of 1 ms: the record needs no motion.

### Look

At t = 0.000 s, the root 1306 stands at 1.246 m, 1329 at 1.267 m, 1460 at 1.392 m, 1131 at 1.079 m and 1159 at 1.105 m, each to ±0.02 m from the punto's range and the cut.

At t = 0.001 s, the run stops with nothing moved: each range holds its exact root.

### What it shows

A written figure stands for the range of values that cut to it. Galileo's arithmetic is a truncating register, the rule of A0.44, and the exact roots fall inside every one of his ranges.

### Try

Replace the written 1460 with the rounded 1461: the range [1461, 1462) misses the exact root 1460.68, which the cut 1460 holds.

### The measurement

The dataset record CALCULATIONS_116V holds the five written roots, each with a least count of one punto. The distances observed on folio 116v lie 0.8 % to 3.6 % above the rule the roots serve: that scatter belongs to the drawing, the arithmetic being exact to its last place.

### Where the model stops

The punto's size is known to the range 0.94 to 0.967 mm only; every place in metres carries it.

### Build it yourself

```python
from simulation.datasets.galileo import PUNTO, PUNTO_166R
scene.set_step_size(decimal("0.001", SECOND))
for root in (1306, 1329, 1460, 1131, 1159):
    scene.add_object(f"Root {root} punti",
                     x=between(decimal(str(root), DIMENSIONLESS) * PUNTO,
                               decimal(str(root + 1), DIMENSIONLESS) * PUNTO_166R),
                     v=decimal("0.0", METRE_PER_SECOND), a=decimal("0.0", METRE_PER_SECOND_SQUARED))
scene.stop_at_time(decimal("0.001", SECOND))
```

### Sources

Galileo, *Notes on Motion*, folio 116v (Ms. Gal. 72, Museo Galileo; the Max Planck edition's blocks C01 to C10, read 2026-11-30, `docs/notes/tier_notes/tier0.md`); the roots are the project's arithmetic. The dataset record CALCULATIONS_116V (`simulation/datasets/galileo.py`) holds the five written roots, each as its midpoint with a least count of one punto.
