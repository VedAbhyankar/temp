### The question

The same cylinder at Reynolds number 1, with a diameter an eighth of the channel's height: how much do the walls' effect falls when the blockage halves?

### The calculator's answer

Lamb's formula gives 12.55 at Re 1 for an unbounded fluid. The run at blockage 1/8 gives C_D = 36.27, and at blockage 1/4 it gives 68.49 (CYLINDER_DRAG). Halving the blockage halves the drag, so the walls still dominate: the ratio to Lamb's value is 2.9.

### In the scene

The channel is one metre high, 32 places across and 32 along, cells of 1/32 m. The cylinder has diameter 0.125 m, masked on about 12 cells of its disc. Its diameter in cells is 4, as in the base case, so both runs share the staircase's grid error (A13a.5.1). The viscosity is nu = 0.1021 m²/s, and the pressure solve is conjugate gradient to 1e-6 per second.

### Look

The steady criterion is met at t = 1.014 s after 848 steps. The last reading, at t = 2.0 s, gives C_D = 36.27.

### What it shows

The walls' effect falls with the blockage, and it does not vanish at 1/8. The polynomial extrapolation of the sweep to zero blockage is an illustration of the trend (A13a.5.7), and it carries no verdict against Lamb's formula. A blockage of 1/32 or less on sixteen places per diameter is needed for that test, and it takes about an hour a run in pure Python (docs/project/plans/tier15_onward.md).

### Try

Compare the drag at blockage 1/8 with the drag at 1/4 in CYLINDER_DRAG, and say what the ratio would be if the walls did not matter.

### Build it yourself

Call scene.add_flow("name", kind="cylinder", n=32, Re=1.0, diameter=0.125) and read the flow's drag_coefficient().
