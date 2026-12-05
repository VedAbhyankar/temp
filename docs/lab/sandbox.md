# The sandbox: a manual

The sandbox's controls, and the tests that check each tier, layer by layer. The README of the repository says how to
start the sandbox.

## The controls

- The track is the line the bodies move along, drawn upright or across (View menu). Wheel to zoom, drag to pan, double-click to fit, click a body to select it. A body is a disc, with a bar for its error range when the bar is wider than a pixel. A dotted ring marks the calculator's position for it, dashed lines mark watched places, and faint dots are strobe marks (View > Strobe interval).
- The graphs plot x, v and a against time. Solid lines are the run, with error bands; dashed lines are the calculator. Shaded strips are events' proven windows, and the diamonds mark the calculator's moments. The tangent at the present moment shows v = dx/dt and a = dv/dt. Compared runs are drawn over the position plot.
- Objects adds and removes bodies. Inspector types the selected body's name, colour, position, velocity and acceleration, and schedules changes of acceleration. Watches asks when a body reaches a position or a velocity, or when two bodies meet, and picks the one the scene stops at.
- Readings shows every body's values beside the calculator's, each with its range, and whether they agree. Events shows each event's noticed time, proven window, the calculator's moment and the verdict.
- Presets loads a scene and Explainer walks through it, marking the paragraph for the moment on the clock. Compare reruns the scene at other step sizes. Assumptions lists every assumption with where it is enforced.
- The time bar has Reset, Step, Play (at a chosen speed), Run to stop, the step size and the stop. File > Export run as CSV writes the whole run. The shortcuts are Space to play or pause, Right to step, R to reset, F to fit and Ctrl+R to run to the stop.

Scenes of two and three axes (Tier 1) are drawn by the view their axes call for, swapped in whenever a scene is shown; File > New scene (or the toolbar) starts a line, a plane or space, and an empty scene can change its number of axes.

- The plane draws two axes, x along and y up, at one scale on both, over a grid in metres. The ground, y = 0, is a solid line with a tint below it; nothing stops a body there until Tier 7, so a body falling past it is drawn below it. Each body has its recorded path, an arrow for its velocity (View > Acceleration arrows adds dashed ones), and a box for its x and y ranges once zoomed in far enough for it to show; the calculator's path is dashed and its position a dotted ring. A watch on x is an upright dashed line, a watch on y a level one. Wheel to zoom, drag to pan, double-click to fit.
- The solid view draws three axes orthographically over a grid on the ground, with each path's shadow and a line dropped from each body to the ground. Drag to turn it, Shift+drag to pan; its buttons face the scene from the front, from above or from the side, and three small side views show it from all three at once.
- The Inspector types each component of a position, velocity or acceleration on its own (the others stay exactly as they are), or a velocity as a speed and its direction in degrees: one angle in a plane, an elevation and an azimuth in space. Below the fields every component is read out with its range, beside each vector's length, the body's telemetry and its agreement with the calculator. Watches asks along an axis: when does the ball reach y = 0? The graphs plot the component chosen above them. Readings shows each vector component by component with its length, and its Relative motion tab the motion of one body seen from another.

In a plane or in space a body may have a mass (Tier 2), and then forces move it, and its acceleration is the one they give.

- Objects adds a body with a mass from its name, mass (kg), position and velocity, typed below the list; the list gives each such body's mass. A line takes none.
- The Inspector of a body with a mass shows its mass in place of acceleration fields, and the acceleration its forces give, F/m, read only. The mass is chosen before a run: typed mid-run, the scene refuses it and the status bar says why. Its Forces section lists each named force, its weight m g and the net force, every component with its range, beside each one's length. Below the list a named force is set by its components (N) or as a length and its angle(s), and ended; on the body alone, or as a pair with another body with a mass, equal and opposite; now, or, with a moment typed in *At t*, scheduled for then. Click a force in the list to edit it. The scheduled changes list shows "push = (200, 0) N" or "push ends".
- The scene toolbar chooses the scene's field g before a run: none, Earth (9.8 m/s² down), Moon (1.62 m/s² down) or custom components. The Readings header shows it.
- The plane and the solid view label a body with a mass with its mass and give its disc a dark core. View > Force arrows draws its forces from it on one newton scale shared by every body, with a legend: each named force solid and named at its tip, its weight dash-dot, the net force a wide pale band beneath them.
- Readings adds each body's mass and the net force on it, with its length. The graphs plot a(t) as before, the net force over the mass; the net force has no graph of its own, since a run records x, v and a at each step and the forces are no part of the record.

Typed values are taken as the exact decimals written, in the SI unit of the field. Text the scene cannot take is refused in the status bar, and nothing changes.

## Verify Tier 0, layer by layer

```
python3 -m pytest tests/test_tier0_units_and_margins.py   # mathematics: units, error ranges
python3 -m pytest tests/test_tier0_ball_drop.py            # physics: Particle1D, the calculator
python3 -m pytest tests/test_tier0_assumptions.py          # every engine assumption enforced
python3 -m pytest tests/test_simulation_scene.py tests/test_simulation_readings.py \
                  tests/test_simulation_inputs.py tests/test_simulation_presets.py
python3 -m pytest tests/test_viz_sandbox.py                # the sandbox, offscreen
python3 -m pytest tests/test_lessons.py                    # the lessons, offscreen
python3 -m pytest tests/test_architecture.py               # layers, tiers, later concepts kept out
python3 -m pytest tests/test_tier0_thrown_ball.py -rx      # the trigger to leave: an expected failure
python3 -m pytest tests/test_tier0_ball_drop.py --log-cli-level=INFO   # the logged dt measurements
```

## Verify Tier 1

```
python3 -m pytest tests/test_tier1_vectors.py              # mathematics: vectors, sin and cos with ranges
python3 -m pytest tests/test_tier1_projectile.py           # physics: Particle, the calculator, the parabola
python3 -m pytest tests/test_tier1_assumptions.py          # every Tier 1 engine assumption enforced
python3 -m pytest tests/test_simulation_plane.py tests/test_tier1_presets.py   # scenes of 2 and 3 axes
python3 -m pytest tests/test_tier1_notes.py                # the notes keep step with the code
python3 -m pytest tests/test_tier1_pushed_cart.py -rx      # the trigger to leave: an expected failure
```

In code, the scenes the sandbox builds:

```python
from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from simulation import readings
from simulation.scene import Scene

scene = Scene(step_size=decimal("0.001", SECOND))
ball = scene.add_object("Ball", x=decimal("20", METRE), v=0.0 * METRE_PER_SECOND,
                        a=decimal("-9.8", METRE_PER_SECOND_SQUARED))
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
scene.run()
print(readings.event_rows(scene)[0])   # noticed 2.021 s; window 2.020 to 2.022 s; calculator 2.0203 s; validated
```

and in two axes, a ball launched at 20 m/s and 45 degrees:

```python
from mathematics.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND_SQUARED, SECOND, decimal
from mathematics.angles import degrees, polar
from mathematics.vector import Vector2
from simulation import readings
from simulation.scene import Scene

scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
ball = scene.add_object("Ball", x=Vector2(0.0 * METRE, 0.0 * METRE),
                        v=polar(decimal("20", METRE / SECOND), degrees(decimal("45", DIMENSIONLESS))),
                        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)))
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))   # y = 0, the landing
scene.run()
print(readings.event_rows(scene)[0])   # noticed 2.888 s; window 2.886 to 2.889 s; calculator 2.886150 s
```

## Verify Tier 2

```
python3 -m pytest tests/test_tier2_dynamics.py              # mathematics and physics: kg, N, a = F/m, the particle
python3 -m pytest tests/test_tier2_assumptions.py           # every Tier 2 engine assumption enforced
python3 -m pytest tests/test_simulation_dynamics.py tests/test_tier2_presets.py   # bodies with a mass in scenes
python3 -m pytest tests/test_tier2_notes.py                 # the notes keep step with the code
python3 -m pytest tests/test_tier2_billiards.py -rx         # the trigger to leave: an expected failure
```

In code, a 1 kg block pushed by 5 N:

```python
from mathematics.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM, NEWTON
from simulation import readings
from simulation.scene import Scene

scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
block = scene.add_body("Block", x=Vector2(0.0 * METRE, 0.0 * METRE),
                       v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                       mass=decimal("1", KILOGRAM))
scene.set_force(block.id, "push", Vector2(decimal("5", NEWTON), 0.0 * NEWTON))
scene.stop_when(scene.watch_velocity(block.id, decimal("10", METRE_PER_SECOND), axis=0))
scene.run()
print(readings.event_rows(scene)[0])   # noticed 2.00 s; window 1.99 to 2.01 s; calculator 2 s; validated
```

## Verify Tier 3

```
python3 -m pytest tests/test_tier3_energy.py                # mathematics and physics: work, energy, power, the drift
python3 -m pytest tests/test_tier3_assumptions.py           # every Tier 3 engine assumption enforced
python3 -m pytest tests/test_simulation_energy.py tests/test_tier3_presets.py   # energy read from scenes
python3 -m pytest tests/test_viz_energy.py                  # the sandbox's energy views, offscreen
python3 -m pytest tests/test_tier3_notes.py                 # the notes keep step with the code
python3 -m pytest tests/test_tier3_energy_drift.py -rx      # the trigger to leave: an expected failure
```

## Verify Tiers 4 to 6

```
python3 -m pytest tests/test_tier4_momentum.py tests/test_simulation_collisions.py      # momentum, collisions
python3 -m pytest tests/test_tier5_gravitation.py tests/test_simulation_gravitation.py  # gravitation, integrators
python3 -m pytest tests/test_tier6_rotation.py tests/test_simulation_rotation.py        # rigid bodies, torque
python3 -m pytest tests/test_viz_momentum_and_gravitation.py tests/test_viz_handling.py # the sandbox, offscreen
python3 -m pytest tests/test_tier4_spinning_disc.py tests/test_tier5_tumbling_asteroid.py tests/test_tier6_spinning_boxes.py -rx   # the triggers
python3 -m pytest tests/test_tier5_fields.py tests/test_tier5_calculus.py tests/test_simulation_environment.py  # the environment
python3 -m pytest tests/test_tier5_planet.py tests/test_tier5_surface.py tests/test_tier5_world_error.py  # the Earth's pull, the World's error
python3 -m viz --preset MERCURY_ELLIPSE    # or STOP_SHOT, SATELLITE_EULER, ONE_TORQUE_THREE_SHAPES
```

## Verify Tier 7

```
python3 -m pytest tests/test_tier7_contacts.py              # mathematics and physics: outlines, the separating axis, impulses
python3 -m pytest tests/test_simulation_contacts.py tests/test_tier7_presets.py   # contacts in scenes, every preset
python3 -m pytest tests/test_viz_contacts.py                # the sandbox's contacts, offscreen
python3 -m pytest tests/test_tier7_notes.py                 # the notes keep step with the code
python3 -m pytest tests/test_tier7_stacking.py -rx          # the trigger to leave: an expected failure
python3 tools/run_preset.py BOX_LANDS_ON_A_CORNER --contacts   # each contact as it is logged
```

## Verify Tier 8

```
python3 -m pytest tests/test_tier8_constraints.py           # friction that grips and lets go, joints that hold, a pendulum's period
python3 -m pytest tests/test_tier8_lohner.py tests/test_tier8_turn_within.py   # the ranges joints and contacts carry
python3 -m pytest tests/test_tier8_pulley.py tests/test_tier8_rolling.py tests/test_tier8_repose_scene.py
python3 -m pytest tests/test_tier8_presets.py tests/test_tier8_assumptions.py  # every preset; every Tier 8 assumption enforced
python3 -m pytest tests/test_tier8_hung_from_a_spring.py -rx   # the trigger to leave: an expected failure
python3 tools/run_preset.py BLOCK_HOLDS_ON_A_SLOPE         # a block held by friction on a slope
```

## Verify Tier 9

```
python3 -m pytest tests/test_tier9_mathematics.py           # exp and log, the arithmetic-geometric mean, the closed forms
python3 -m pytest tests/test_tier9_springs.py tests/test_tier9_linear.py tests/test_tier9_chain.py tests/test_tier9_string.py
python3 -m pytest tests/test_tier9_rigid_limit.py           # the rigid body as a limit, its error proven for a bar
python3 -m pytest tests/test_tier9_scene.py tests/test_tier9_presets.py   # springs in the Scene, every preset
python3 -m pytest tests/test_tier9_assumptions.py           # every Tier 9 assumption enforced
python3 -m pytest tests/test_tier9_double_pendulum.py -rx   # the trigger to leave: an expected failure
python3 tools/run_preset.py SPRING_AND_MASS                # a block on a spring beside its closed form
```

## Verify Tier 10

```
python3 -m pytest tests/test_tier10_lagrangian.py           # Tier 9's double pendulum from L = T − U
python3 -m pytest tests/test_tier10_hamiltonian.py tests/test_tier10_implicit.py tests/test_tier10_cloud.py
python3 -m pytest tests/test_tier10_noether.py tests/test_tier10_modes.py tests/test_tier10_central.py tests/test_tier10_twins.py
python3 -m pytest tests/test_tier10_presets.py tests/test_tier10_assumptions.py   # every preset; every assumption enforced
python3 -m pytest tests/test_tier10_charged_pith_balls.py -rx   # the trigger to leave
python3 tools/run_preset.py DOUBLE_PENDULUM_TWINS          # two double pendulums that part
```

## Verify Tier 11a

```
python3 -m pytest tests/test_tier11a_coulomb.py            # Coulomb's law, gravitation's twin, the shell's null test
python3 -m pytest tests/test_tier11a_magnetic.py tests/test_tier11a_lorentz.py tests/test_tier11a_lagrangian.py
python3 -m pytest tests/test_tier11a_presets.py tests/test_tier11a_history_presets.py tests/test_tier11a_current_presets.py
python3 -m pytest tests/test_tier11a_assumptions.py tests/test_tier11a_triggers.py
python3 tools/run_preset.py LIKE_AND_UNLIKE                # two like charges repel, two unlike attract
```

## Verify Tier 11b

```
python3 -m pytest tests/test_tier11b_magnet_into_a_ring.py tests/test_tier11b_motional.py tests/test_tier11b_induced_field.py
python3 -m pytest tests/test_tier11b_circuits.py tests/test_tier11b_brakes_and_machines.py tests/test_tier11b_data.py
python3 -m pytest tests/test_tier11b_scene.py tests/test_tier11b_assumptions.py
```

## Verify Tier 11c

```
python3 -m pytest tests/test_tier11c_fields_that_move.py   # the Yee grid of one, two and three axes; the sheets
python3 -m pytest tests/test_tier11c_dispersion.py tests/test_tier11c_poynting.py tests/test_tier11c_layer.py
python3 -m pytest tests/test_tier11c_retarded.py tests/test_tier11c_third_law.py tests/test_tier11c_look_back.py
python3 -m pytest tests/test_tier11c_data.py tests/test_tier11c_presets.py tests/test_tier11c_assumptions.py
python3 tools/run_preset.py SHEETS_IN_ONE_DIMENSION        # two sheets of current, the far one reached after 1 m / c
```

## Verify Tier 11d

```
python3 -m pytest tests/test_tier11d_light_at_a_boundary.py   # Snell's law and Fresnel's coefficients, N-BK7's 4%
python3 -m pytest tests/test_tier11d_rays.py tests/test_tier11d_waves_that_add.py tests/test_tier11d_polarized_and_guided.py
python3 -m pytest tests/test_tier11d_data.py tests/test_tier11d_scene.py tests/test_tier11d_presets.py
python3 -m pytest tests/test_tier11d_assumptions.py         # every Tier 11d assumption enforced
python3 tools/run_preset.py NEWTONS_PRISM                  # white light dispersed into a spectrum
```

## Verify Tier 12

```
python3 -m pytest tests/test_tier12_gas.py                  # hard discs stepped from collision to collision
python3 -m pytest tests/test_tier12_counting.py tests/test_tier12_cycles.py tests/test_tier12_ising.py
python3 -m pytest tests/test_tier12_data.py tests/test_tier12_scene_gas.py tests/test_tier12_gas_presets.py
python3 -m pytest tests/test_tier12_assumptions.py          # every Tier 12 assumption enforced
python3 -m pytest tests/test_tier12_hot_electron_gas.py -rx # the trigger to leave
python3 tools/run_preset.py REVERSED_GAS                    # Loschmidt's gas run backwards
```

## Verify Tier 13a

```
python3 -m pytest tests/test_tier13a_diffusion.py           # 13a.0: a drop of dye spreading, FTCS and Crank–Nicolson
python3 -m pytest tests/test_tier13a_advection.py tests/test_tier13a_stream.py   # 13a.1: a dye in a stream
python3 -m pytest tests/test_tier13a_projection.py tests/test_tier13a_cavity.py  # 13a.2 and 13a.2.2
python3 -m pytest tests/test_tier13a_field.py tests/test_tier13a_presets.py      # the grid as a Scene system, the presets
python3 -m pytest tests/test_tier13a_flow_scene.py tests/test_tier13a_flow_presets.py tests/test_viz_flow.py  # the flows
python3 tools/run_preset.py DYE_IN_A_STREAM                # a dye carried by a current
```

## Verify Tier 13b

```
python3 -m pytest tests/test_tier13b_spacetime.py           # events, the interval, the Lorentz transformation
python3 -m pytest tests/test_tier13b_dynamics.py tests/test_tier13b_light_clock.py tests/test_tier13b_twins.py
python3 -m pytest tests/test_tier13b_data.py tests/test_tier13b_scene.py tests/test_tier13b_presets.py
python3 -m pytest tests/test_tier13b_assumptions.py tests/test_tier13b_finite_propagation.py
python3 -m pytest tests/test_tier13b_gps_clock.py -rx       # the trigger to leave
python3 tools/run_preset.py ELECTRONS_AT_THE_ULTIMATE_SPEED  # Bertozzi's electrons never pass c
```

## Verify Tier 14a

```
python3 -m pytest tests/test_tier14a_davisson_germer.py     # the trigger: Davisson and Germer's 54 eV beam at 50 degrees
python3 -m pytest tests/test_tier14a_grid.py tests/test_tier14a_schrodinger.py tests/test_tier14a_presets.py
python3 -m pytest tests/test_tier14a_diffraction.py tests/test_tier14a_tunnelling.py tests/test_tier14a_double_slit.py
python3 -m pytest tests/test_tier14a_assumptions.py tests/test_tier11c_classical_atom.py -rx   # 14b's trigger, red
```

## Verify Tier 14b

```
python3 -m pytest tests/test_tier14b_atom.py              # the trigger: the ground state at -1/2 hartree, <r> = 1.5 a0
python3 -m pytest tests/test_tier14b_balmer.py tests/test_tier14b_assumptions.py   # the Balmer lines against NIST
```

## Verify Tier 14c

```
python3 -m pytest tests/test_tier14c_stern_gerlach.py       # the trigger: the beam lands in two spots
python3 -m pytest tests/test_tier14c_three_filters.py tests/test_tier14c_singlet.py tests/test_tier14c_local_model.py
python3 -m pytest tests/test_tier14c_scene.py tests/test_tier14c_presets.py tests/test_tier14c_data.py tests/test_tier14c_controls.py
python3 tools/run_preset.py BELL_CHSH                         # the singlet against the local model, beside Hensen's S
```

## Verify Tier 14d

```
python3 -m pytest tests/test_tier14d_statistics.py         # the trigger: Rayleigh-Jeans against Planck
python3 -m pytest tests/test_tier14d_fermions.py tests/test_tier14d_presets.py   # white dwarfs; FIRAS and Sirius B
```

## Verify Tier 14e

```
python3 -m pytest tests/test_tier14e_trigger.py            # the trigger: nuclei weigh less than their parts
python3 -m pytest tests/test_tier14e_semf.py tests/test_tier14e_alpha.py tests/test_tier14e_presets.py
```

## Verify Tier 15a

```
python3 -m pytest tests/test_tier15a_trigger.py            # the trigger: Pound and Rebka against Tier 13b's clocks
python3 -m pytest tests/test_tier15a_metric.py tests/test_tier15a_clocks.py tests/test_tier15a_presets.py
python3 -m pytest tests/test_tier15a_relaxation.py tests/test_tier15a_assumptions.py   # A13.16 re-opened
```

## Verify Tier 15b

```
python3 -m pytest tests/test_tier15b_trigger.py            # the trigger: Mercury's residual after the planets
python3 -m pytest tests/test_tier15b_orbit.py tests/test_tier15b_radii.py tests/test_tier15b_plunge.py tests/test_tier15b_assumptions.py
```

## Verify Tier 15c

```
python3 -m pytest tests/test_tier15c_trigger.py            # the trigger: Soldner's half against 1919
python3 -m pytest tests/test_tier15c_shapiro.py tests/test_tier15c_shapiro_preset.py tests/test_tier15c_assumptions.py
```

## Verify Tier 15d

```
python3 -m pytest tests/test_tier15d_inspiral.py           # the trigger: the Hulse-Taylor pulsar's decay
python3 -m pytest tests/test_tier15d_chirp.py tests/test_tier15d_gw150914.py tests/test_tier15d_presets.py tests/test_tier15d_assumptions.py
```

## Verify Tier 16a

```
python3 -m pytest tests/test_tier16a_trigger.py -rx        # the trigger: 1.978 c from E = p^2/2m
python3 -m pytest tests/test_tier16a_klein_gordon.py tests/test_tier16a_dirac.py tests/test_tier16a_klein.py
```

## Verify Tier 16b

```
python3 -m pytest tests/test_tier16b_fine_structure.py -rx # the trigger: Schrodinger's zero against NIST's doublet
python3 -m pytest tests/test_tier16b_levels.py tests/test_tier16b_presets.py tests/test_tier16b_assumptions.py
```

## Verify Tier 17a

```
python3 -m pytest tests/test_tier17a_fields.py             # the trigger: the chain's vacuum energy and the Casimir term
python3 -m pytest tests/test_tier17a_presets.py
```

## Verify Tier 17b

```
python3 -m pytest tests/test_tier17b_data.py               # the trigger: a_e = 0 against Fan et al. 2023
python3 -m pytest tests/test_tier17b_anomaly.py tests/test_tier17b_klein_nishina.py
```

## Verify Tier 17c

```
python3 -m pytest tests/test_tier17c_criticality.py        # the crossing against Onsager, beta/nu against Yang (slow)
```

## Verify Tier 17d

```
python3 -m pytest tests/test_tier17d_neutrinos.py          # the trigger: how many kinds of light neutrino
python3 -m pytest tests/test_tier17d_widths.py tests/test_tier17d_wmass.py tests/test_tier17d_presets.py
python3 tools/run_preset.py COUNTING_NEUTRINOS
```

## Verify Tier 18a

```
python3 -m pytest tests/test_tier18a_cosmology.py          # the trigger: the supernovae against Einstein-de Sitter
python3 -m pytest tests/test_tier18a_data.py tests/test_tier18a_expansion.py tests/test_tier18a_supernovae.py tests/test_tier18a_presets.py
python3 tools/run_preset.py AGE_OF_THE_UNIVERSE
```

## Verify Tier 19

```
python3 -m pytest tests/test_tier19_stars.py               # the trigger: what holds the Sun up
python3 -m pytest tests/test_tier19_eddington.py tests/test_tier19_saha.py tests/test_tier19_presets.py tests/test_tier19_assumptions.py
```
