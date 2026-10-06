### The question

A universe where a demon's memory is free: it records every observation and erases nothing. Does such a demon beat the second law?

### The calculator's answer

Szilard's engine without the erasure: each turn the demon looks which half the molecule is in, lets it push the partition out, and keeps the record. Each slow stroke takes k T ln 2 = 2.871 × 10⁻²¹ J of heat from the bath at 300 K and gives it all as work. After n turns the bath has lost n k T ln 2 and the piston has gained it: heat from one bath turned wholly into work, which Kelvin's statement of the second law forbids.

### In the scene

One argon atom at 300 K in a 1 µm cylinder, its partition at 0.5 m/s; a turn is one stroke of 1 µm/2 at 0.5 m/s, 1 µs. The scene stops after 1000 turns.

### Look

At t = 20 µs s, 20 turns: mean work 0.995 ± 0.028 k T ln 2.

At t = 200 µs s, 200 turns: 0.977 ± 0.012.

At t = 1 ms s, 1000 turns: 0.996 ± 0.005 k T ln 2 a turn, 2.86 × 10⁻¹⁸ J in all, every joule taken from the single bath. The demon's memory now holds 1000 bits.

### What it shows

The demon wins only while its memory lasts. The 1000 bits are a record with 2¹⁰⁰⁰ possible contents, an entropy of 1000 k ln 2 written into the memory, exactly the entropy the bath lost, 1000 × k T ln 2 / T. The total entropy has not fallen; it has moved from the bath into the record. A finite memory fills, and wiping it returns the entropy to the bath as heat, at k T ln 2 a bit, as [Szilard's engine and the price of a bit](preset:SZILARD_ENGINE) books turn by turn. A universe with free erasure is a universe without a second law: memories, like gases, obey it.

### Try

Run the engine at 50 K: k T ln 2 falls to 4.79 × 10⁻²² J, and so does each turn's work.

### Build it yourself

```python
scene.set_step_size(decimal("1e-6", SECOND))
scene.add_szilard_engine("A demon who never forgets", decimal("300", KELVIN),
                         decimal("1e-6", METRE), decimal("0.5", METRE_PER_SECOND),
                         erase=False, seed=1)
scene.stop_at_time(decimal("1e-3", SECOND))
```

### Sources

J. C. Maxwell, letter to P. G. Tait (1867), in C. G. Knott, "Life and Scientific Work of Peter Guthrie Tait" (1911), p. 213. L. Szilard, "Zeitschrift für Physik" 53, 840 (1929). C. H. Bennett, "International Journal of Theoretical Physics" 21, 905 (1982).
