### The question

A shot at 45° over level ground lands R = v²/g away when the Earth's pull is the same everywhere. Shots to 1, 10 and 100 km: how far can that uniform field be trusted?

### The calculator's answer

For a 45° launch, v = √(Rg): 99.1, 313.4 and 991.0 m/s, in the air for √2 v/g = 14.27, 45.13 and 142.71 s. The true pull points at the Earth's centre, so over a ground distance d its direction turns by d/R⊕, R⊕ = 6371 km; the uniform field misses that by about g d/R⊕: 0.0015, 0.015 and 0.15 m/s², 0.016 %, 0.16 % and 1.6 % of g. Each shot's top, a quarter of its range up, adds the pull's weakening with height, 2g h/R⊕: 0.0008, 0.008 and 0.08 m/s².

### In the scene

Three shots leave the origin at their speeds and 45° with the Earth's surface pull, each carrying its two model errors. Watches mark the landings; the run stops when the 100 km shot lands. The step is 1 ms.

### Look

At $t = 14.27 s$, the 1 km shot lands 1000 m out. The 10 km shot is 2.16 km up, the 100 km shot 9 km up.

At $t = 45.13 s$, the 10 km shot lands 10 km out. The 100 km shot is still climbing, 21.6 km up.

At $t = 142.71 s$, the 100 km shot lands 100 km out, falling at 991 m/s. It rose to 25 km, a quarter of its range, where the air's pressure is about 2.5 kPa: above some 97 % of the atmosphere.

### What it shows

The model error of the uniform field grows in proportion to the distance: one part in 6000 of g over 1 km, 1.6 % over 100 km. The landings above are the uniform field's by construction, since each speed was chosen from it; the carried error says how far the true Earth's pull would move them, and at 100 km that is no longer small.

### Try

Ask at what range the turning reaches 10 % of g: g d/R⊕ = 0.1 g gives d = 637 km. Launch the 100 km shot's speed at 30°: it lands v² sin 60°/g = 86.6 km out, and the turning error, which goes with the ground covered, falls from 0.15 to 0.13 m/s².

### Where the model stops

The uniform field (A0.14) and no air: a 991 m/s shell in real air loses most of its range to drag; the planet's own pull, pointing at its centre, is Tier 5's.

### Sources

The turning error is g_R d / R and the height error is 2 g_R dh / R, the first omitted terms of the uniform field (`simulation/uniform_field.py`, A0.14 and A0.15). The Earth's radius and pull are the planet record's (A5.27). The ranges, 1 km, 10 km and 100 km, are choices made in the spec (`docs/project/stops/stop01_specs.md`, T1-04) and carry no measurement.
