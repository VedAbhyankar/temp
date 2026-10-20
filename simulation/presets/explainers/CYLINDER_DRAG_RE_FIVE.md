### The question

The cylinder at Re 5: what drag coefficient does the fluid put on the cylinder at Reynolds number 5, and how far is it from Lamb's unbounded value?

### The calculator's answer

Lamb's formula gives 12.80 at Re 5 (gamma from its series, to 1e-14), but Re 5 is outside its range: the formula is the leading term in epsilon = 1 / (1/2 - gamma - ln(Re / 8)), which is 2.55 at Re 5, above one (A13a.5.3). The channel's run gives C_D = 18.04, a ratio of 1.4 to Lamb's value. The walls of the channel dominate at this blockage of one quarter, so the formula does not judge this run.

### In the scene

The channel is one metre high, 16 places across and 32 along, with the cylinder of diameter 0.25 m (blockage 1/4), masked on the cells whose centre lies inside the disc (A13a.5.1). The viscosity follows from Re = U D / nu with U = 1 / (12 nu), the undisturbed channel's mean speed. The drag is the momentum balance on a box around the cylinder (A13a.5.2). The pressure solve is conjugate gradient to a residual of 1e-6 per second.

### Look

The steady criterion of 1e-4 m/s² is met at t = 1.543 s after 204 steps. The last reading, at t = 2.0 s, gives C_D = 18.04.

### What it shows

At Re 5 the ratio to Lamb's value is 1.4, the closest the sweep comes to the formula. This is a coincidence of the two effects: the formula's value at Re 5 is nearer the walls' value than at lower Re, and the wall effect at Re 5 is still present. The two numbers are not a test of Lamb's formula.

### Try

Set the Reynolds number to 1 and read the same flow, then compare the two values with Lamb's curve at their Reynolds numbers.

### Build it yourself

Call scene.add_flow("name", kind="cylinder", n=16, Re=5, diameter=0.25) and read the flow's drag_coefficient() at the end of the run.
