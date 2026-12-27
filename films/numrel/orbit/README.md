# orbit

Run of `worlds/numrel/orbit.py` by `tools/numrel_orbit.py`: two holes of bare mass 1/2, 6 apart, Bowen-York momenta
0.133 tangent to the separation, on moving boxes (`boxes.Forest`, levels at spacings 2 to 1/32, the finest two
following each hole; m/h = 16 per hole), mirror plane z = 0, in 3D through the C kernels.

- The holes plunge: the coordinate separation falls from 6 to 2.5 by t = 39 and the punctures meet (separation below
  0.25) at t = 49, after about half an orbit (`tracks.svg`, `separation.svg`). The momentum is close to the
  quasi-circular value at this separation, which is inside the last stable orbit; a plunge is what it gives.
- The (2,2) wave at r = 12 and 16 has the same shape in retarded time through the merger (`psi4_22.svg`), peak
  |r psi4_22| about 0.016 at r = 16.
- After the merger the evolution turns noisy and goes to NaN at t = 94 (t = 84 before the finest boxes were widened
  around the final hole); the ringdown is not measured. The record ends at t = 93.
- At m/h = 8 (one level fewer) the holes did not merge: their separation grew from 5.2 to 17, the punctures being
  under-resolved. Every figure here is a labelled estimate from one resolution.
