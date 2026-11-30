### The question

Galileo's folio 116v carries his own arithmetic. He cut each root to a whole number of punti. What do the written roots say, and how far are they from the exact roots of the numbers he had?

### The calculator's answer

The exact roots are 1306.39, 1329.06, 1460.68, 1131.37 and 1159.66 punti, and each lies in the range [n, n + 1) that Galileo's written n stands for. A rounding would write 1306, 1329, 1461, 1131 and 1160. Two of his five roots (1460 and 1159) are cuts: a rounding would have written them differently.

### In the scene

Five bodies at rest, each at the place its written root stands for: the range [n, n + 1) punti, with the punto between 0.94 mm and 0.9667 mm (the dataset's two readings). A clock steps every 0.001 s and the scene stops at 0.001 s: this is a record, and no motion is needed.

### Look

At t = 0.000 s, the root 1306 punti stands at 1.24554 ± 0.018 m, the root 1329 at 1.26746 ± 0.019 m, the root 1460 at 1.39235 ± 0.02 m, the root 1131 at 1.0787 ± 0.016 m and the root 1159 at 1.1054 ± 0.016 m.

At t = 0.001 s, the stop, nothing has moved: a root is a number, and the run only checks that each range holds its root.

### What it shows

Each written number is the range of values that cut to it, and the exact root falls inside that range, as Galileo's arithmetic requires. The cut is the register's truncation of A0.44. The observed distances of folio 116v, from the table of the record, lie 0.8 % to 3.6 % above the rule that the roots serve, which is the scatter of the drawing and not of the arithmetic.

### Try

Replace the written 1460 with the rounded 1461: the range [1461, 1462) does not contain the exact root 1460.68, while the cut 1460 does. The rounding is wrong where the cut is right.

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
