### The question

Two balls are kicked at 20 m/s and 45° up, one straight ahead and one turned 30° to the side. Where does each land?

### The calculator's answer

`spherical(speed, elevation, azimuth)` gives (v cos e cos φ, v sin e, v cos e sin φ), y up and the azimuth φ turning from x toward z. Straight: (14.14, 14.14, 0) m/s; turned 30°: (12.25, 14.14, 7.07) m/s. Both rise at 14.14 m/s, so both land at 2 × 14.14 / 9.820 = 2.880 s. The straight kick lands at (40.73, 0, 0) m; the turned one at (40.73 cos 30°, 0, 40.73 sin 30°) = (35.28, 0, 20.37) m, as far from the kicker, since its speed along the ground is still 14.14 m/s.

### In the scene

Three axes: x along, y up, z across. The Straight kick and the Kick turned 30 degrees leave the origin with the Earth's surface pull. Watches mark the landings. The step is 1 ms.

### Look

At $t = 0 s$, both leave the origin, the turned kick moving 7.07 m/s across.

At $t = 2.88 s$, both are a hair above the ground at the same height: the straight kick at (40.73, 0, 0) m, the turned one at (35.27, 0, 20.36) m.

At $t = 2.8815 s$, both land in the same step, the straight kick at 40.75 m and the turned one at (35.29, 0, 20.38) m, and the run stops; the exact landing, 2v sin 45°/g = 2.880 s, lies in the watch's bracket, 2.880 to 2.883 s.

### What it shows

A third axis is one more independent motion. The vertical motion is the same in both kicks; turning the kick turns its horizontal motion and leaves its length: |(35.29, 0, 20.38)| m = 40.75 m, the straight kick's range.

### Try

Turn the kick 90°: it lands at (0, 0, 40.75) m, in the same step, 2.8815 s.

### Where the model stops

No air (A0.14), and no spin: a kicked ball's spin curves it sideways (Tier 9's lift).

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3 (vectors in three dimensions, by components); Shiffman, *The Nature of Code*, ch. 1 (vectors).
