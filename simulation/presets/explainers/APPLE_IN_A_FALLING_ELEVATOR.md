### The question

An elevator's cable snaps 100 m above the ground, and an apple lets go 1.5 m above the elevator's floor at the same moment. Both fall in the Earth's real pull. A passenger watches the apple. It hangs in the air before her eyes, with its weight, 1.96 N, pulling on it. Is Newton's first law broken in the elevator?

### The calculator's answer

The scene steps in its own frame, fixed to the ground, where both bodies fall: at 100 m the Earth pulls with $g = GM/r² = 9.81993 m/s²$, and after 1 s each moves at 9.82 m/s and has dropped 4.9 m. The passenger reads the scene from the elevator. Her coordinates are $x' = x − X$, with $X$ the elevator's place. Differentiating twice gives $a' = a − A$: the apple's acceleration less the elevator's. Multiply by $m$ and use $a = F/m$:

$$
m a' = F − m A
$$

In her frame the second law holds once one force more is counted, the frame force $−m A$. For the apple it is $0.2 kg × 9.82 m/s² = 1.964 N$ upward, and it cancels the weight. She sees a' = 0 and a body with no net force on it: the first law holds there again.

Almost. The apple is 1.5 m higher, farther from the Earth's centre, where the pull is weaker. $g(r) = GM/r²$ falls by $2gΔh/R$ over a height $Δh$, so the apple's own acceleration is smaller than the elevator's:

$$
\frac{2 g Δh}{R} = \frac{2 × 9.81993 m/s² × 1.5 m}{6.371 × 10⁶ m} = 4.624 × 10⁻⁶ m/s²
$$ In the elevator the apple accelerates upward at that rate, away from the floor. It is the tide: the frame force −m A is the same on every body, and the Earth's pull is not.

### In the scene

A flat scene, x across and y up, on the Earth (`set_planet("earth")`), stepped every 1 ms by Störmer–Verlet on the action, whose position and velocity carry rounding ranges near $10^{-8} m$. The Elevator, 1000 kg, starts at rest at (0, 100) m and the Apple, 0.2 kg, at rest at (0, 101.5) m. One call reads the scene from a frame riding the elevator (`set_frame`, A2.20): its origin at the elevator's centre, its axes parallel to the scene's. After every step the scene checks the first law's verdict in that frame: each body's acceleration there, less the forces counted there over its mass, must hold zero within its ranges, or the step fails (A2.20). The scene stops at 1 s.

### Look

The Frame tab lists every body as the elevator reads it.

At t = 0.5 s, in the scene's frame the elevator is at (0, 98.7725 ± 1 × 10⁻⁸) m, moving at 4.90996 m/s downward. In the elevator's frame the apple is at (0, 1.5000006 ± 2 × 10⁻⁸) m, 0.578 µm above where it began. Its real force reads (0, −1.96398) N, its weight; the frame's force reads (0, 1.96398) N. Its acceleration there reads (0, 4.62396 × 10⁻⁶) m/s²: the tide, by hand $4.624 × 10⁻⁶ m/s²$. Its velocity there is (0, 2.31198 × 10⁻⁶ ± 8 × 10⁻⁸) m/s, the tide's acceleration times 0.5 s. What the forces leave unexplained holds zero within its range: the laws hold.

At t = 1 s, both bodies move at 9.81992 m/s downward and have fallen 4.91 m. In the elevator the apple is at (0, 1.5000023 ± 8 × 10⁻⁸) m, risen $½ a t² = 2.312 µm$ away from the floor, and moves at (0, 4.62396 × 10⁻⁶ ± 1.6 × 10⁻⁷) m/s, the tide's acceleration times 1 s. The rise lies well outside its range, 0.08 µm, so the run resolves it. The elevator reads itself at rest at its own origin, its weight 9819.93 N and its frame force cancelling.

### What it shows

A frame that accelerates breaks Newton's first two laws until the frame force −m A is counted on every body. That force is proportional to the mass, as weight is, so in free fall the two cancel for every body at once: the falling passenger feels no weight. Einstein called this his happiest thought (1907): no experiment inside a small, freely falling box tells its fall from floating in empty space. The tide is the exception that sets "small": over 1.5 m it is 4.6 µm/s², a part in two million of g.

### Try

Untick "count the frame's forces" in the Frame tab. The laws fail at once, for both bodies: the unexplained acceleration reads (0, 9.81993) m/s², the elevator's −A, since a weight now acts on an apple that does not fall. Tick it again and the verdict returns. Then put the elevator on a cable: give it a force (0, 11780) N, 1.2 times its weight, so that it rises at about 1.96 m/s². The apple, free of the cable, falls toward the floor in the elevator's frame at about 11.8 m/s², its weight and a frame force both pointing down.

### Sources

A. Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen", Jahrbuch der Radioaktivität und Elektronik 4, 411 (1907), section 17, the equivalence of a uniformly accelerated frame and a uniform field; D. Kleppner and R. Kolenkow, An Introduction to Mechanics (2nd ed., 2014), chapter 9, "Noninertial Systems and Fictitious Forces"; MIT 8.01 Fall 1999 (Lewin), Lecture 7, "Weight, Perceived Gravity and Weightlessness".
