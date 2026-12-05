### The question

Maxwell (1867) imagined a being who watches the molecules at a door and lets only the fast ones through: one side heats, the other cools, and no work is spent. Leo Szilard (1929) cut the demon down to one molecule and one bit of knowledge. If the demon knows which half of a cylinder the molecule is in, how much work can it draw from a single bath, and what does knowing cost?

### The calculator's answer

One molecule at temperature T in a cylinder of length L. The demon slides a partition into the middle and looks: the molecule is on the left or the right, one bit. The partition becomes a piston on the empty side, and the molecule, kept at T by the end wall, pushes it out to the full length. For one molecule P L = k T on average, so on a slow stroke

    W = ∫ k T dL/L from L/2 to L = k T ln 2 = 1.380649 × 10⁻²³ × 300 × 0.693147 = 2.871 × 10⁻²¹ J,

all of it taken as heat from the bath. Each turn turns heat from one bath into work: Kelvin's second law broken, unless something pays. Landauer (1961) found the payment. To look again the demon must reset its memory, one bit, to a standard state. Store the bit as a molecule in one half of a second cylinder; to erase it, lift that partition and squeeze the molecule back into the left half against the bath. That costs at least k T ln 2 of work, given to the bath as heat. Net work per turn: zero at best.

### In the scene

One argon atom at 300 K in a cylinder 1 µm long; the partition moves at 0.5 m/s, 0.2 percent of the atom's speed √(kT/m) = 250 m/s, so each stroke takes 1 µs and a turn with its erasure 2 µs (A12.83). The scene steps a turn every 2 µs and stops after 1000 turns (A12.84). The upper plot is the running mean of the work in units of k T ln 2; the lower, the running mean of the erasure's cost.

### Look

At t = 20 µs, ten turns: work 1.022 ± 0.043 k T ln 2, erasure 0.992 ± 0.029. A single turn's work scatters widely: one molecule's pushes are few and random.

At t = 200 µs, 100 turns: work 0.982 ± 0.017, erasure 0.998 ± 0.015.

At t = 2 ms, 1000 turns: work 0.987 ± 0.006 k T ln 2, 2.30 standard errors from 1, agrees; erasure 1.020 ± 0.005, 4.26 from 1, in tension; net −0.032 ± 0.007, 4.60 from zero, in tension. The seed's draw moved with the dalton of CODATA 2022 (docs/notes/rigor/archive/tier12_audit.md).

### What it shows

Information is physical. A demon that sorts molecules must record what it sees, and a record in a finite memory must be erased before the memory can be used again. The erasure gives at least k T ln 2 of heat to the surroundings per bit, as much as the bit let the engine draw: the second law survives, through the cost of forgetting. Bérut and colleagues (2012) measured the heat of erasing one bit stored in a colloidal bead in a double-well trap and found it approach k T ln 2 as the erasure was made slower.

### Try

[A demon who never forgets](preset:DEMON_WHO_NEVER_FORGETS) skips the erasure; [Szilard's engine in a hurry](preset:SZILARD_IN_A_HURRY) moves the partitions faster.

### Build it yourself

```python
scene.set_step_size(decimal("2e-6", SECOND))
scene.add_szilard_engine("Szilard's engine", decimal("300", KELVIN), decimal("1e-6", METRE),
                         decimal("0.5", METRE_PER_SECOND), erase=True, seed=1)
scene.stop_at_time(decimal("2e-3", SECOND))
```

### Sources

L. Szilard, *Zeitschrift für Physik* 53, 840 (1929). R. Landauer, *IBM Journal of Research and Development* 5, 183 (1961). C. H. Bennett, *International Journal of Theoretical Physics* 21, 905 (1982). A. Bérut et al., *Nature* 483, 187 (2012). Stanford Statistical Mechanics (Susskind), Lec. 1 (information is conserved).
