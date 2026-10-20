### The question

The cylinder at Re 2: what drag coefficient does the fluid put on the cylinder at Reynolds number 2, and how far is it from Lamb's unbounded value?

### The calculator's answer

Lamb's formula gives 9.60 at Re 2 (gamma from its series, to 1e-14). The channel's run gives C_D = 36.78, a ratio of 3.8 to Lamb's value. The walls of the channel dominate at this blockage of one quarter, so the formula does not judge this run.

### In the scene

The channel is one metre high, 16 places across and 32 along, with the cylinder of diameter 0.25 m (blockage 1/4), masked on the cells whose centre lies inside the disc (A13a.5.1). The viscosity follows from Re = U D / nu with U = 1 / (12 nu), the undisturbed channel's mean speed. The drag is the momentum balance on a box around the cylinder (A13a.5.2). The pressure solve is conjugate gradient to a residual of 1e-6 per second.

### Look

The steady criterion of 1e-4 m/s² is met at t = 1.129 s after 236 steps. The last reading, at t = 2.0 s, gives C_D = 36.78.

### What it shows

At Re 2 the ratio to Lamb's value falls to 3.8. Lamb's formula is still positive here (its limit is about 7.4), but the walls dominate the value, and the formula does not test this run.

### Try

Set the Reynolds number to 1 and read the same flow, then compare the two values with Lamb's curve at their Reynolds numbers.

### Build it yourself

Call scene.add_flow("name", kind="cylinder", n=16, Re=2, diameter=0.25) and read the flow's drag_coefficient() at the end of the run.
