### The question

Szilard's demon draws k T ln 2 of work a turn from one bath, and Landauer's erasure of its one-bit memory hands k T ln 2 of heat back. What if forgetting were free: a universe where a record is reset to a standard state at no cost?

### The calculator's answer

The stroke is unchanged: one argon atom at 300 K pushes a partition from the middle of a 1 µm cylinder to its end, slowly, and gives on average

    W = k T ln 2 = 1.380649 × 10⁻²³ × 300 × 0.693147 = 2.871 × 10⁻²¹ J

a turn, all of it taken from the bath as heat. In our universe the erasure is a second stroke that costs as much (A12.83). Bent, the memory is reset with no stroke, no work and no heat, so each turn is one stroke of 1 µs and the net work is W itself. A thousand turns convert 2.871 × 10⁻¹⁸ J of one bath's heat into work, with nothing else changed: exactly what Kelvin's statement of the second law forbids.

### In the scene

Szilard's engine as in [the paid version](preset:SZILARD_ENGINE), its partition at 0.5 m/s, in a universe where a bit is erased for nothing (A12.83 bent); a turn every 1 µs for 1 ms. The upper plot is the running mean of the work in units of k T ln 2; the lower, the erasure's cost, zero throughout.

### Look

At t = 10 µs, ten turns: work 1.025 ± 0.041 k T ln 2, erasure exactly 0.

At t = 100 µs, 100 turns: work 0.968 ± 0.016.

At t = 1 ms, 1000 turns: work 0.994 ± 0.005 k T ln 2, 1.14 standard errors from Szilard's 1, agrees; net 0.994 ± 0.005, 187 standard errors from the second law's zero, disagrees.

### What it shows

Every stroke still keeps energy: the work the partition receives is heat the end wall gave the atom. What fails is the second law, and it fails exactly where Landauer placed its guard. The bath loses k ln 2 of entropy each turn, and in our universe the erasure returns it; with free erasure it goes nowhere, and entropy falls. A universe with costless forgetting has perpetual motion of the second kind. Ours has a second law because a finite memory must forget, at a price measured by Bérut and colleagues in 2012 in a colloidal bead.

### Try

[Szilard's engine, paid](preset:SZILARD_ENGINE); [a demon who never forgets](preset:DEMON_WHO_NEVER_FORGETS), whose entropy goes into an ever-longer record.

### Build it yourself

```python
scene.bend("A12.83", False)
scene.set_step_size(decimal("1e-6", SECOND))
scene.add_szilard_engine("A demon paid nothing", decimal("300", KELVIN),
                         decimal("1e-6", METRE), decimal("0.5", METRE_PER_SECOND),
                         erase=True, seed=1)
scene.stop_at_time(decimal("1e-3", SECOND))
```

### Sources

L. Szilard, *Zeitschrift für Physik* 53, 840 (1929). R. Landauer, *IBM Journal of Research and Development* 5, 183 (1961). C. H. Bennett, *International Journal of Theoretical Physics* 21, 905 (1982). A. Bérut et al., *Nature* 483, 187 (2012). Stanford Statistical Mechanics (Susskind), Lec. 1.
