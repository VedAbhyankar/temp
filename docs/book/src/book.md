# Motion, Measured

From a stone let fall to the quanta, every number with its range.

### Preface

This book teaches physics as it was found, from measurements. It opens in June 1710, with two glass globes dropped together from the top of St Paul's in London and timed against a pendulum that beat seconds, and it asks what the numbers in Newton's record of that trial mean: what it is for a height to be 220 feet, how far a reading of 4 seconds can be from the time the globes took, and what a theory must do to predict that time. From there it follows the questions that measurements put to physics, in about the order they were put: how bodies move, and why; force and mass, energy and momentum; one law of gravitation for the apple and the Moon, and what it takes to follow an orbit for centuries; bodies that turn, collide and rest on one another; the spring and the wave; the principle of least action; charges, currents and light; temperature, entropy and the direction of time; a speed of light that is the same for every observer, and gravitation as the geometry of spacetime; matter as a continuum; and the quanta.

Each idea arrives as the answer its discoverers gave to a question in front of them. The experiment behind it is told in full before the modern form: the apparatus drawn, the figures as they were recorded, in the units and words of their time, the reduction, and the uncertainty. Galileo's distances on folio 107v are in punti and Newton's heights in English feet, and you will see each converted, with the error of the conversion, before it is used.

Every number in the book carries its range. A measured figure comes with the least count of the instrument that gave it and the uncertainty its observer stated, or one reconstructed from the record, with the reconstruction shown. A computed figure comes as an interval that the true value is proven to lie inside, and the error of the computer's own arithmetic is counted in that interval with the rest; the Prologue and Interlude A show how this is done. A formula that holds only approximately, such as a pull taken as the same at every height near the ground, carries the size of the first thing it leaves out. Where a prediction meets a measurement, the two are compared in units of their combined standard uncertainty: within three of those units they agree, beyond five they disagree, and in between the evidence does not yet decide.

The book assumes school algebra, geometry and trigonometry, and the patience to follow an argument one step at a time. The rest of the mathematics is built where the physics first needs it, with its proofs: proportion in the Prologue, coordinates and vectors in Chapter 6, the derivative and the integral in Chapter 11, and later the complex numbers, linear algebra, Fourier analysis and the geometry of curved spaces. The interludes treat the mathematics and the numerical methods of the chapters around them, and the appendices gather the proofs, the methods and the data for reference. Each chapter ends with problems, graded from one star (★) to three (★★★).

Every figure is computed from the numbers it shows as the page is made; none is drawn by hand. Where moving a parameter teaches more than a page, the figure runs in your browser on the same arithmetic, and its controls can be dragged. Where a whole scene teaches more than a figure, a card beside the text names a preset: a world you open in the sandbox, a program that runs on your own computer, where you can play the world, pause it, step it, drag its bodies and change its settings. From the folder that holds the book's sources, the ball dropped from 20 m opens with

```
python tools/world.py open worlds/tier0/BALL_DROP.scene
```

and each card prints the line for its own world, with the shorter `python -m viz --preset KEY` that opens the same preset by its name. The file the line names is a short program in plain words: the scene, its bodies, their masses, places and velocities, and when the run stops. Change a number in it and open it again, and the world runs with the change. Add `--run` to run the world to its stop as it opens, or `--screenshot PICTURE.png` to save the window as a picture. A preset whose world has not yet been written out as a file opens by its name alone, and its card gives that line.

The blocks titled "In the simulation", closed until you open them, say how a passage is computed: the function that does it, the assumptions it checks as it runs, the preset that shows it, and the numbers a run gives. They are there for the reader who wants to see the machinery or check a figure. A reader who never opens one reads a complete physics book.

## Prologue. Number and measure

Number as the scribes and the geometers knew it, ratio without a common measure, a number caught between proven bounds, and what a measurement can and cannot say.

- Prologue 1. Number and ratio
- Prologue 2. Measure and its error

## Part I. Mathematical nature

The heavens put into geometry, and then the motions on the Earth: the wandering stars from Ptolemy's circles to Kepler's ellipse and Galileo's telescope, falling bodies timed on an inclined plane and from towers, the path of a thrown body as a curve in coordinates, and what a collision keeps.

- Chapter 3. The heavens before the telescope
- Chapter 4. Kepler's orbits and Galileo's telescope
- Chapter 5. Falling
- Interlude A. Numbers in a machine
- Chapter 6. Space and projectiles
- Chapter 7. Collisions and the quantity of motion
- Chapter 8. Circular motion and the pendulum
- Chapter 9. Newton's laws
- Chapter 10. Universal gravitation

## Part II. Mechanics becomes analytical

The calculus of Newton, Leibniz and the Bernoullis, and the equation of motion Euler wrote with it for any body in three dimensions, stepped by his own rule.

- Chapter 11. The calculus
- Chapter 12. The equation of motion
- Interlude B. Stepping a law

## From the earlier edition, being rewritten

The pages from here on are the earlier edition. They are rewritten in the order of the outline, and each one rewritten takes its place above this line.

## Part IV. Bodies with extent

Bodies that turn, touch and rest on one another.

- Interlude C. Solving many contacts at once

## Part V. Vibration and waves

The spring, and a push that travels at a finite speed.

- Chapter 13. Oscillators
- Chapter 14. Waves, and the speed of a push

## Part VI. The principle of least action

Mechanics rewritten from one principle, and what it says about the long run.

- Chapter 15. Lagrange
- Chapter 16. Hamilton, phase space and chaos
- Interlude D. Geometry of numerical integration

## Part VII. Fields

Charges, currents and light, and the end of action at a distance.

- Chapter 17. Charges at rest and in motion
- Chapter 18. Induction
- Chapter 19. Maxwell's equations and light
- Chapter 20. Optics
- Interlude E. Fields on a grid

## Part VIII. Many bodies

Temperature, pressure and the arrow of time from bodies too many to follow one by one.

- Chapter 21. Temperature and pressure
- Chapter 22. Entropy and time's arrow

## Part IX. Relativity

One speed for every observer, and mechanics rebuilt on it.

- Chapter 23. The same speed for everyone
- Chapter 24. Spacetime dynamics

## Part X. Gravitation as geometry

Clocks that run at different rates at different heights, orbits that turn, light that bends and is delayed, and waves that carry gravity at the speed of light.

- Chapter 25. Clocks in gravity
- Chapter 26. Orbits in curved spacetime
- Chapter 27. Light past the Sun
- Chapter 28. Gravitational waves
- Interlude F. Curvature

## Part XI. Continua

Matter as a field: a dye that spreads and is carried, and a fluid that moves itself.

- Chapter 29. Diffusion
- Chapter 30. Flow

## Part XII. The quanta

Light that comes in quanta, matter that comes as waves, and the atom, the spin and the nucleus they explain.

- Chapter 31. The black body
- Chapter 32. Waves of matter
- Chapter 33. The hydrogen atom
- Chapter 34. Spin and entanglement
- Chapter 35. The nucleus

## Epilogue

- Epilogue. What lies beyond

## Appendices

- Appendix A. The engine's arithmetic, proved
- Appendix B. Numerical methods, a compendium
- Appendix C. Data and its uncertainty
- Appendix D. The tier reference notes
- Appendix E. The sandbox and the presets, chapter by chapter
