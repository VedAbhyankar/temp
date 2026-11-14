### The question

The cylinder at Re 0.5: what drag coefficient does the fluid put on the cylinder at Reynolds number 0.5, and how far is it from Lamb's unbounded value?

### The calculator's answer

Lamb's formula gives 18.65 at Re 0.5 (gamma from its series, to 1e-14). The channel's run gives C_D = 132.23, a ratio of 7.1 to Lamb's value. The walls of the channel dominate at this blockage of one quarter, so the formula does not judge this run.

### In the scene

The channel is one metre high, 16 places across and 32 along, with the cylinder of diameter 0.25 m (blockage 1/4), masked on the cells whose centre lies inside the disc (A13a.5.1). The viscosity follows from Re = U D / nu with U = 1 / (12 nu), the undisturbed channel's mean speed. The drag is the momentum balance on a box around the cylinder (A13a.5.2). The pressure solve is conjugate gradient to a residual of 1e-6 per second.

### Look

The steady criterion of 1e-4 m/s² is met at t = 0.514 s after 215 steps. The last reading, at t = 2.0 s, gives C_D = 132.23.

### What it shows

The drag rises as Re falls, as the Stokes-type formula also predicts. Its ratio to Lamb's value is 7.1. The walls set this value; the unbounded fluid plays no part. The grid's error is not measured (A13a.5.6).

### Try

Set the Reynolds number to 1 and read the same flow, then compare the two values with Lamb's curve at their Reynolds numbers.

### Build it yourself

Call scene.add_flow("name", kind="cylinder", n=16, Re=0.5, diameter=0.25) and read the flow's drag_coefficient() at the end of the run.
