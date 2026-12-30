### The question

On 6 May 1850 Foucault's turning mirror showed that light runs slower in water than in air (LIGHT_SLOWER_IN_WATER). On 22 September 1862 he used the same mirror "à mesurer la vitesse absolue de la lumière dans l'espace" (`LIGHT_SPEED`). Light's round trip along a line of 20 m takes 133 ns; the mirror turns a small angle meanwhile, and the displacement of the returned image gives the time. Foucault reported "en nombre rond, 298 millions" of metres a second, against the 308 million "suivant les données reçues", and wrote that its corrections "ne devront pas s'élever au delà de 500 000 mètres". How far is his figure from the speed the metre now defines?

### The calculator's answer

A speed in space is the exact c of the metre's definition, 299 792 458 m/s (CODATA 2018, decision 10 of docs/project/plans/decisions.md). A line of length L crossed out and back takes t = 2L/c: over L = 20 m, t = 40 m / 299 792 458 m/s = 133.43 ns. At Foucault's figure the same trip takes 40 m / 298 × 10⁶ m/s = 134.23 ns, 0.80 ns longer. Foucault's bound is a maximum of a = 500 000 m/s, read as a rectangular distribution, σ = a/√3 = 288 675 m/s (A0.40). The separation is (299 792 458 − 298 000 000) m/s / 288 675 m/s = 6.21σ.

### In the scene

One table in air, 44 m across. A mirror stands at x = 20 m facing back along the axis. A ray of 589.3 nm light starts at the origin and runs along x. Air slows it to c/n with n = 1.000272, so the scene's round trip takes 133.46 ns, 0.04 ns more than in space. The scene draws a straight line of 20 m; Foucault folded his line by multiple reflections, "portée de 4 à 20 mètres".

### Look

At t = 40 ns, the front stands at x = 11.988 m, on its way out.

At t = 80 ns, the front reached the mirror at 66.73 ns and stands at x = 16.023 m on its way back.

At t = 130 ns, the front stands at x = 1.038 m, 3.46 ns short of home.

At t = 150 ns, the scene stops. The ray went on past its start to the table's edge at x = −22 m: its optical length is 62.01689 m and takes 206.87 ns. The evidence row sets the exact c, 2.99792 × 10⁸ m/s, beside Foucault's 2.98 × 10⁸ ± 2.89 × 10⁵ m/s: 6.21σ, disagrees.

### What it shows

Foucault's figure lies 1 792 458 m/s, 0.598 percent, below the speed of light in space. His printed scatter is smaller than that. The twenty raw determinations of p. 502 run from 1024 to 1029 in his arbitrary length, mean 1026.47; their standard deviation is 1.23, 0.12 percent of the mean, and the mean's is 0.027 percent. He gives the extreme variations as under 1/100 and the agreement between series as 1/500, 0.2 percent or 596 000 m/s. The shortfall is 3.0 times that agreement, 5.0 times the spread of one determination and 22 times the mean's. Repeating a measurement shows only what repeating changes. A length, a rate of turning or a scale of displacement that every determination shares moves them all together and leaves no mark in their scatter. The shortfall is therefore a shared error of the apparatus or its reduction, and the pages read here do not say which. His bound of 500 000 m/s covers "les corrections", 0.17 percent of the figure, and the shortfall is 3.6 times it: the bound was too small.

Foucault's figure is still 4.6 times nearer to c than the 308 million it replaced, which lay 8.2 × 10⁶ m/s, 2.74 percent, above it. With the aberration constant 20″.45 it gave a solar parallax of 8″.86 in place of 8″.57. Beside c over n_air, 299 711 000 m/s, the separation is 5.93σ and the verdict is the same.

### Try

Move the mirror to 10 m: the round trip falls to 66.73 ns, and the same 0.598 percent shortfall is 0.40 ns. Set the table's ambient to water, as the fibre's second table does: the round trip takes 177.9 ns, longer by the factor n = 1.33335.

### Build it yourself

```python
from mathematics.geometry.vector import Vector2
from simulation.presets.tier11d import at, colours, heading

scene.set_step_size(decimal("1e-9", SECOND))
scene.stop_at_time(decimal("1.5e-7", SECOND))
scene.add_optical_table("Foucault's line", size=decimal("22", METRE))
scene.add_mirror("Foucault's line", "Far mirror", at("20", "0"),
                 Vector2(decimal("-1", DIMENSIONLESS), decimal("0", DIMENSIONLESS)),
                 decimal("0.05", METRE))
scene.add_ray("Foucault's line", "Out and back", at("0", "0"), heading("0"),
              colours("589.3e-9"))
```

### Sources

L. Foucault, *C. R. Acad. Sci.* 55, 501 (1862), pp. 501–502; and 792–796, p. 796 (`LIGHT_SPEED`). CODATA 2018 (decision 10, docs/project/plans/decisions.md). Stone and Zimmerman, NIST (D11d.9).
