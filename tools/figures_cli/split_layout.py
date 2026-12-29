"""The three-engine split as a script: engine/ becomes mathematics/ and physics/, the World goes to simulation/.

    python tools/figures_cli/split_layout.py              move every file, rewrite every import and path, add TIER
    python tools/figures_cli/split_layout.py --dry-run    say what would change, change nothing
    python tools/figures_cli/split_layout.py --table      print the table as Markdown rows (docs/project/plans/architecture.md)

Phase R stage 1 (docs/project/plans/architecture.md, "The layout as built"; owner item 135). A move changes no
name a caller uses beyond its path, merges no modules and computes nothing. The script is
re-runnable and idempotent: when engine/ is gone it finds nothing to move, and a branch that merges
after the move, with `from engine.X import Y` lines of its own, is rewritten by running it again
(an engine module the table does not hold is an error). Standard library only.

What it does, in order:

1. checks every file under engine/ has a row in LAYOUT (the table, data first);
2. rewrites every `from engine.X import ...` and `import engine.X as ...` line of every tracked Python
   file by `ast` (the statement is replaced; no regex runs over code bodies);
3. rewrites the paths and dotted names that name a moved file in every tracked text file (Markdown,
   HTML, JSON, Python strings and comments), and `from engine...` lines quoted in text;
4. `git mv`s each file, splitting engine/tier5_gravitation/integrators.py into the laws (physics) and
   the World (simulation), merging the tiers' package docstrings, and writing the new packages' docstrings;
5. adds `TIER = (number, "letter")`, the tier that introduced the module, to each moved module.
"""

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# fmt: off
# LAYOUT-BEGIN
LAYOUT = {
    # tier0_kinematics_scalar
    "engine/tier0_kinematics_scalar/__init__.py": "physics/kinematics/__init__.py",
    "engine/tier0_kinematics_scalar/assumptions.py": "physics/assumptions/tier0.py",
    "engine/tier0_kinematics_scalar/closed_form.py": "physics/kinematics/line_closed_form.py",
    "engine/tier0_kinematics_scalar/enforcement.py": "mathematics/core/enforcement.py",
    "engine/tier0_kinematics_scalar/particle.py": "physics/kinematics/line_particle.py",
    "engine/tier0_kinematics_scalar/quantity.py": "mathematics/core/quantity.py",
    "engine/tier0_kinematics_scalar/rate_law.py": "physics/kinematics/rate_law.py",
    "engine/tier0_kinematics_scalar/records.py": "physics/kinematics/records.py",
    "engine/tier0_kinematics_scalar/register.py": "mathematics/core/register.py",
    # tier10_analytical
    "engine/tier10_analytical/__init__.py": "physics/analytical/__init__.py",
    "engine/tier10_analytical/action.py": "physics/analytical/action.py",
    "engine/tier10_analytical/assumptions.py": "physics/assumptions/tier10.py",
    "engine/tier10_analytical/bands.py": "physics/analytical/bands.py",
    "engine/tier10_analytical/brackets.py": "physics/analytical/brackets.py",
    "engine/tier10_analytical/catalog.py": "physics/analytical/catalog.py",
    "engine/tier10_analytical/central.py": "physics/analytical/central.py",
    "engine/tier10_analytical/chaos.py": "physics/analytical/chaos.py",
    "engine/tier10_analytical/cloud.py": "physics/analytical/cloud.py",
    "engine/tier10_analytical/coordinates.py": "physics/analytical/coordinates.py",
    "engine/tier10_analytical/frames.py": "physics/analytical/frames.py",
    "engine/tier10_analytical/hamiltonian.py": "physics/analytical/hamiltonian.py",
    "engine/tier10_analytical/integrators.py": "physics/analytical/integrators.py",
    "engine/tier10_analytical/krawczyk.py": "physics/analytical/krawczyk.py",
    "engine/tier10_analytical/lagrangian.py": "physics/analytical/lagrangian.py",
    "engine/tier10_analytical/linear.py": "mathematics/linalg/linear.py",
    "engine/tier10_analytical/modes.py": "physics/analytical/modes.py",
    "engine/tier10_analytical/noether.py": "physics/analytical/noether.py",
    "engine/tier10_analytical/numbers.py": "mathematics/core/numbers.py",
    "engine/tier10_analytical/potentials.py": "physics/analytical/potentials.py",
    "engine/tier10_analytical/section.py": "physics/analytical/section.py",
    "engine/tier10_analytical/typed.py": "physics/analytical/typed.py",
    # tier11a_charge
    "engine/tier11a_charge/__init__.py": "physics/electromagnetism/charge/__init__.py",
    "engine/tier11a_charge/assumptions.py": "physics/assumptions/tier11a.py",
    "engine/tier11a_charge/charged_world.py": "physics/electromagnetism/charge/charged_world.py",
    "engine/tier11a_charge/closed_form.py": "physics/electromagnetism/charge/closed_form.py",
    "engine/tier11a_charge/coulomb.py": "physics/electromagnetism/charge/coulomb.py",
    "engine/tier11a_charge/dipole.py": "physics/electromagnetism/charge/dipole.py",
    "engine/tier11a_charge/electrostatics.py": "physics/electromagnetism/charge/electrostatics.py",
    "engine/tier11a_charge/elliptic.py": "mathematics/special/elliptic_integrals.py",
    "engine/tier11a_charge/functions.py": "mathematics/special/elementary.py",
    "engine/tier11a_charge/lagrangian.py": "physics/electromagnetism/charge/lagrangian.py",
    "engine/tier11a_charge/lorentz.py": "physics/electromagnetism/charge/lorentz.py",
    "engine/tier11a_charge/magnetic.py": "physics/electromagnetism/charge/magnetic.py",
    "engine/tier11a_charge/units.py": "physics/electromagnetism/charge/units.py",
    # tier11b_induction
    "engine/tier11b_induction/__init__.py": "physics/electromagnetism/induction/__init__.py",
    "engine/tier11b_induction/assumptions.py": "physics/assumptions/tier11b.py",
    "engine/tier11b_induction/circuit.py": "physics/electromagnetism/induction/circuit.py",
    "engine/tier11b_induction/eddy.py": "physics/electromagnetism/induction/eddy.py",
    "engine/tier11b_induction/field_energy.py": "physics/electromagnetism/induction/field_energy.py",
    "engine/tier11b_induction/flux.py": "physics/electromagnetism/induction/flux.py",
    "engine/tier11b_induction/induced_field.py": "physics/electromagnetism/induction/induced_field.py",
    "engine/tier11b_induction/magnet_and_ring.py": "physics/electromagnetism/induction/magnet_and_ring.py",
    "engine/tier11b_induction/motional.py": "physics/electromagnetism/induction/motional.py",
    "engine/tier11b_induction/network.py": "physics/electromagnetism/induction/network.py",
    "engine/tier11b_induction/quasi_static.py": "physics/electromagnetism/induction/quasi_static.py",
    "engine/tier11b_induction/ring.py": "physics/electromagnetism/induction/ring.py",
    "engine/tier11b_induction/transformer.py": "physics/electromagnetism/induction/transformer.py",
    # tier11c_fields_that_move
    "engine/tier11c_fields_that_move/__init__.py": "physics/electromagnetism/fields_that_move/__init__.py",
    "engine/tier11c_fields_that_move/assumptions.py": "physics/assumptions/tier11c.py",
    "engine/tier11c_fields_that_move/dispersion.py": "physics/electromagnetism/fields_that_move/dispersion.py",
    "engine/tier11c_fields_that_move/field_momentum.py": "physics/electromagnetism/fields_that_move/field_momentum.py",
    "engine/tier11c_fields_that_move/galilean.py": "physics/electromagnetism/fields_that_move/galilean.py",
    "engine/tier11c_fields_that_move/grid_rounding.py": "physics/electromagnetism/fields_that_move/grid_rounding.py",
    "engine/tier11c_fields_that_move/layer_reflection.py": "physics/electromagnetism/fields_that_move/layer_reflection.py",
    "engine/tier11c_fields_that_move/propagation.py": "physics/electromagnetism/fields_that_move/propagation.py",
    "engine/tier11c_fields_that_move/radiation.py": "physics/electromagnetism/fields_that_move/radiation.py",
    "engine/tier11c_fields_that_move/refinement.py": "physics/electromagnetism/fields_that_move/refinement.py",
    "engine/tier11c_fields_that_move/retarded.py": "physics/electromagnetism/fields_that_move/retarded.py",
    "engine/tier11c_fields_that_move/units.py": "physics/electromagnetism/fields_that_move/units.py",
    "engine/tier11c_fields_that_move/yee.py": "physics/electromagnetism/fields_that_move/yee.py",
    # tier11d_optics
    "engine/tier11d_optics/__init__.py": "physics/electromagnetism/optics/__init__.py",
    "engine/tier11d_optics/assumptions.py": "physics/assumptions/tier11d.py",
    "engine/tier11d_optics/complex_numbers.py": "mathematics/geometry/complex_numbers.py",
    "engine/tier11d_optics/deviation.py": "physics/electromagnetism/optics/deviation.py",
    "engine/tier11d_optics/diffraction.py": "physics/electromagnetism/optics/diffraction.py",
    "engine/tier11d_optics/fresnel.py": "physics/electromagnetism/optics/fresnel.py",
    "engine/tier11d_optics/functions.py": "mathematics/special/trigonometric.py",
    "engine/tier11d_optics/graded.py": "physics/electromagnetism/optics/graded.py",
    "engine/tier11d_optics/guides.py": "physics/electromagnetism/optics/guides.py",
    "engine/tier11d_optics/indices.py": "physics/electromagnetism/optics/indices.py",
    "engine/tier11d_optics/interference.py": "physics/electromagnetism/optics/interference.py",
    "engine/tier11d_optics/layers.py": "physics/electromagnetism/optics/layers.py",
    "engine/tier11d_optics/paraxial.py": "physics/electromagnetism/optics/paraxial.py",
    "engine/tier11d_optics/polarization.py": "physics/electromagnetism/optics/polarization.py",
    "engine/tier11d_optics/rays.py": "physics/electromagnetism/optics/rays.py",
    "engine/tier11d_optics/scattering.py": "physics/electromagnetism/optics/scattering.py",
    # tier12_thermodynamics
    "engine/tier12_thermodynamics/__init__.py": "physics/thermodynamics/__init__.py",
    "engine/tier12_thermodynamics/arithmetic.py": "mathematics/core/arithmetic.py",
    "engine/tier12_thermodynamics/assumptions.py": "physics/assumptions/tier12.py",
    "engine/tier12_thermodynamics/brownian.py": "physics/thermodynamics/brownian.py",
    "engine/tier12_thermodynamics/cells.py": "physics/thermodynamics/cells.py",
    "engine/tier12_thermodynamics/counting.py": "physics/thermodynamics/counting.py",
    "engine/tier12_thermodynamics/cycles.py": "physics/thermodynamics/cycles.py",
    "engine/tier12_thermodynamics/diagnostics.py": "physics/thermodynamics/diagnostics.py",
    "engine/tier12_thermodynamics/distributions.py": "physics/thermodynamics/distributions.py",
    "engine/tier12_thermodynamics/einstein.py": "physics/thermodynamics/einstein.py",
    "engine/tier12_thermodynamics/equations_of_state.py": "physics/thermodynamics/equations_of_state.py",
    "engine/tier12_thermodynamics/exponential.py": "mathematics/special/exponential.py",
    "engine/tier12_thermodynamics/fluctuations.py": "physics/thermodynamics/fluctuations.py",
    "engine/tier12_thermodynamics/gas.py": "physics/thermodynamics/gas.py",
    "engine/tier12_thermodynamics/heap.py": "mathematics/linalg/heap.py",
    "engine/tier12_thermodynamics/ising.py": "physics/thermodynamics/ising.py",
    "engine/tier12_thermodynamics/ising_exact.py": "physics/thermodynamics/ising_exact.py",
    "engine/tier12_thermodynamics/kinetic.py": "physics/thermodynamics/kinetic.py",
    "engine/tier12_thermodynamics/meeting.py": "physics/thermodynamics/meeting.py",
    "engine/tier12_thermodynamics/montecarlo.py": "mathematics/spectral/montecarlo.py",
    "engine/tier12_thermodynamics/moving_wall.py": "physics/thermodynamics/moving_wall.py",
    "engine/tier12_thermodynamics/piston.py": "physics/thermodynamics/piston.py",
    "engine/tier12_thermodynamics/statistical_assumptions.py": "physics/assumptions/tier12_statistical.py",
    "engine/tier12_thermodynamics/statistics.py": "mathematics/spectral/statistics.py",
    "engine/tier12_thermodynamics/transport.py": "physics/thermodynamics/transport.py",
    "engine/tier12_thermodynamics/units.py": "physics/thermodynamics/units.py",
    "engine/tier12_thermodynamics/van_der_waals.py": "physics/thermodynamics/van_der_waals.py",
    "engine/tier12_thermodynamics/walls.py": "physics/thermodynamics/walls.py",
    # tier13a_continuum
    "engine/tier13a_continuum/__init__.py": "physics/continuum/__init__.py",
    "engine/tier13a_continuum/advection.py": "physics/continuum/advection.py",
    "engine/tier13a_continuum/assumptions.py": "physics/assumptions/tier13a.py",
    "engine/tier13a_continuum/blast.py": "physics/continuum/blast.py",
    "engine/tier13a_continuum/cavity.py": "physics/continuum/cavity.py",
    "engine/tier13a_continuum/channel.py": "physics/continuum/channel.py",
    "engine/tier13a_continuum/cylinder.py": "physics/continuum/cylinder.py",
    "engine/tier13a_continuum/diffusion.py": "physics/continuum/diffusion.py",
    "engine/tier13a_continuum/projection.py": "physics/continuum/projection.py",
    # tier13b_relativity
    "engine/tier13b_relativity/__init__.py": "physics/relativity/special/__init__.py",
    "engine/tier13b_relativity/assumptions.py": "physics/assumptions/tier13b.py",
    "engine/tier13b_relativity/closed_form.py": "physics/relativity/special/closed_form.py",
    "engine/tier13b_relativity/collisions.py": "physics/relativity/special/collisions.py",
    "engine/tier13b_relativity/dynamics.py": "physics/relativity/special/dynamics.py",
    "engine/tier13b_relativity/functions.py": "mathematics/special/hyperbolic.py",
    "engine/tier13b_relativity/gravity.py": "physics/relativity/special/gravity.py",
    "engine/tier13b_relativity/light_clock.py": "physics/relativity/special/light_clock.py",
    "engine/tier13b_relativity/limits.py": "physics/relativity/special/limits.py",
    "engine/tier13b_relativity/lorentz.py": "physics/relativity/special/lorentz.py",
    "engine/tier13b_relativity/spacetime.py": "mathematics/geometry/spacetime.py",
    # tier14a_waves_of_matter
    "engine/tier14a_waves_of_matter/__init__.py": "physics/quantum/waves/__init__.py",
    "engine/tier14a_waves_of_matter/assumptions.py": "physics/assumptions/tier14a.py",
    "engine/tier14a_waves_of_matter/complex_disc.py": "mathematics/geometry/complex_disc.py",
    "engine/tier14a_waves_of_matter/complex_vector.py": "mathematics/geometry/complex_vector.py",
    "engine/tier14a_waves_of_matter/constants.py": "physics/quantum/waves/constants.py",
    "engine/tier14a_waves_of_matter/diffraction.py": "physics/quantum/waves/diffraction.py",
    "engine/tier14a_waves_of_matter/double_slit.py": "physics/quantum/waves/double_slit.py",
    "engine/tier14a_waves_of_matter/errors.py": "mathematics/analysis/grid_errors.py",
    "engine/tier14a_waves_of_matter/fft.py": "mathematics/spectral/fft.py",
    "engine/tier14a_waves_of_matter/grid.py": "physics/quantum/waves/grid.py",
    "engine/tier14a_waves_of_matter/lattice.py": "physics/quantum/waves/lattice.py",
    "engine/tier14a_waves_of_matter/observables.py": "physics/quantum/waves/observables.py",
    "engine/tier14a_waves_of_matter/operators.py": "mathematics/linalg/operators.py",
    "engine/tier14a_waves_of_matter/schrodinger.py": "physics/quantum/waves/schrodinger.py",
    "engine/tier14a_waves_of_matter/spectrum.py": "mathematics/linalg/spectrum.py",
    # tier14b_atom
    "engine/tier14b_atom/__init__.py": "physics/quantum/atom/__init__.py",
    "engine/tier14b_atom/angular.py": "physics/quantum/atom/angular.py",
    "engine/tier14b_atom/assumptions.py": "physics/assumptions/tier14b.py",
    "engine/tier14b_atom/balmer.py": "physics/quantum/atom/balmer.py",
    "engine/tier14b_atom/constants.py": "physics/quantum/atom/constants.py",
    "engine/tier14b_atom/h2plus.py": "physics/quantum/atom/h2plus.py",
    "engine/tier14b_atom/helium.py": "physics/quantum/atom/helium.py",
    "engine/tier14b_atom/orbital.py": "physics/quantum/atom/orbital.py",
    "engine/tier14b_atom/radial.py": "physics/quantum/atom/radial.py",
    "engine/tier14b_atom/radial_l.py": "physics/quantum/atom/radial_l.py",
    "engine/tier14b_atom/selection.py": "physics/quantum/atom/selection.py",
    "engine/tier14b_atom/series.py": "physics/quantum/atom/series.py",
    "engine/tier14b_atom/zeeman.py": "physics/quantum/atom/zeeman.py",
    # tier14c_spin
    "engine/tier14c_spin/__init__.py": "physics/quantum/spin/__init__.py",
    "engine/tier14c_spin/assumptions.py": "physics/assumptions/tier14c.py",
    "engine/tier14c_spin/beam.py": "physics/quantum/spin/beam.py",
    "engine/tier14c_spin/ghz.py": "physics/quantum/spin/ghz.py",
    "engine/tier14c_spin/local.py": "physics/quantum/spin/local.py",
    "engine/tier14c_spin/measurement.py": "physics/quantum/spin/measurement.py",
    "engine/tier14c_spin/pauli.py": "physics/quantum/spin/pauli.py",
    "engine/tier14c_spin/spinor.py": "physics/quantum/spin/spinor.py",
    "engine/tier14c_spin/two_spin.py": "physics/quantum/spin/two_spin.py",
    # tier14d_statistics
    "engine/tier14d_statistics/__init__.py": "physics/quantum/statistics/__init__.py",
    "engine/tier14d_statistics/assumptions.py": "physics/assumptions/tier14d.py",
    "engine/tier14d_statistics/condensation.py": "physics/quantum/statistics/condensation.py",
    "engine/tier14d_statistics/fermions.py": "physics/quantum/statistics/fermions.py",
    "engine/tier14d_statistics/lane_emden.py": "physics/quantum/statistics/lane_emden.py",
    "engine/tier14d_statistics/photons.py": "physics/quantum/statistics/photons.py",
    "engine/tier14d_statistics/saha.py": "physics/quantum/statistics/saha.py",
    "engine/tier14d_statistics/units.py": "physics/quantum/statistics/units.py",
    "engine/tier14d_statistics/zeta.py": "mathematics/special/zeta.py",
    # tier14e_nuclei
    "engine/tier14e_nuclei/__init__.py": "physics/quantum/nuclei/__init__.py",
    "engine/tier14e_nuclei/alpha.py": "physics/quantum/nuclei/alpha.py",
    "engine/tier14e_nuclei/assumptions.py": "physics/assumptions/tier14e.py",
    "engine/tier14e_nuclei/binding.py": "physics/quantum/nuclei/binding.py",
    "engine/tier14e_nuclei/chains.py": "physics/quantum/nuclei/chains.py",
    "engine/tier14e_nuclei/semf.py": "physics/quantum/nuclei/semf.py",
    "engine/tier14e_nuclei/solar.py": "physics/quantum/nuclei/solar.py",
    # tier15a_clocks_in_gravity
    "engine/tier15a_clocks_in_gravity/__init__.py": "physics/relativity/general/__init__.py",
    "engine/tier15a_clocks_in_gravity/assumptions.py": "physics/assumptions/tier15a.py",
    "engine/tier15a_clocks_in_gravity/clocks.py": "physics/relativity/general/clocks.py",
    "engine/tier15a_clocks_in_gravity/metric.py": "physics/relativity/general/metric.py",
    "engine/tier15a_clocks_in_gravity/schwarzschild.py": "physics/relativity/general/schwarzschild.py",
    # tier15b_geodesics
    "engine/tier15b_geodesics/__init__.py": "physics/relativity/general/__init__.py",
    "engine/tier15b_geodesics/assumptions.py": "physics/assumptions/tier15b.py",
    "engine/tier15b_geodesics/orbit.py": "physics/relativity/general/orbit.py",
    "engine/tier15b_geodesics/perihelion.py": "physics/relativity/general/perihelion.py",
    "engine/tier15b_geodesics/plunge.py": "physics/relativity/general/plunge.py",
    "engine/tier15b_geodesics/radii.py": "physics/relativity/general/radii.py",
    # tier15c_light
    "engine/tier15c_light/__init__.py": "physics/relativity/general/__init__.py",
    "engine/tier15c_light/assumptions.py": "physics/assumptions/tier15c.py",
    "engine/tier15c_light/deflection.py": "physics/relativity/general/deflection.py",
    "engine/tier15c_light/lens.py": "physics/relativity/general/lens.py",
    "engine/tier15c_light/shapiro.py": "physics/relativity/general/shapiro.py",
    # tier15d_waves
    "engine/tier15d_waves/__init__.py": "physics/relativity/general/__init__.py",
    "engine/tier15d_waves/assumptions.py": "physics/assumptions/tier15d.py",
    "engine/tier15d_waves/chirp.py": "physics/relativity/general/chirp.py",
    "engine/tier15d_waves/inspiral.py": "physics/relativity/general/inspiral.py",
    "engine/tier15d_waves/waveform.py": "physics/relativity/general/waveform.py",
    # tier16a_relativistic
    "engine/tier16a_relativistic/__init__.py": "physics/quantum/relativistic/__init__.py",
    "engine/tier16a_relativistic/assumptions.py": "physics/assumptions/tier16a.py",
    "engine/tier16a_relativistic/dirac.py": "physics/quantum/relativistic/dirac.py",
    "engine/tier16a_relativistic/klein.py": "physics/quantum/relativistic/klein.py",
    "engine/tier16a_relativistic/klein_gordon.py": "physics/quantum/relativistic/klein_gordon.py",
    # tier16b_fine_structure
    "engine/tier16b_fine_structure/__init__.py": "physics/quantum/fine_structure/__init__.py",
    "engine/tier16b_fine_structure/assumptions.py": "physics/assumptions/tier16b.py",
    "engine/tier16b_fine_structure/constants.py": "physics/quantum/fine_structure/constants.py",
    "engine/tier16b_fine_structure/dirac.py": "physics/quantum/fine_structure/dirac.py",
    "engine/tier16b_fine_structure/fine_structure.py": "physics/quantum/fine_structure/fine_structure.py",
    # tier16c_thomas
    "engine/tier16c_thomas/__init__.py": "physics/quantum/thomas/__init__.py",
    "engine/tier16c_thomas/assumptions.py": "physics/assumptions/tier16c.py",
    "engine/tier16c_thomas/groups.py": "physics/quantum/thomas/groups.py",
    "engine/tier16c_thomas/spin_orbit.py": "physics/quantum/thomas/spin_orbit.py",
    "engine/tier16c_thomas/thomas.py": "physics/quantum/thomas/thomas.py",
    "engine/tier16c_thomas/wigner.py": "physics/quantum/thomas/wigner.py",
    # tier17a_fields
    "engine/tier17a_fields/__init__.py": "physics/fields/__init__.py",
    "engine/tier17a_fields/assumptions.py": "physics/assumptions/tier17a.py",
    "engine/tier17a_fields/bessel.py": "mathematics/special/bessel.py",
    "engine/tier17a_fields/casimir.py": "physics/fields/casimir.py",
    "engine/tier17a_fields/massive.py": "physics/fields/massive.py",
    "engine/tier17a_fields/sphere_plate.py": "physics/fields/sphere_plate.py",
    "engine/tier17a_fields/units.py": "physics/fields/units.py",
    # tier17b_qed
    "engine/tier17b_qed/__init__.py": "physics/fields/qed/__init__.py",
    "engine/tier17b_qed/anomaly.py": "physics/fields/qed/anomaly.py",
    "engine/tier17b_qed/assumptions.py": "physics/assumptions/tier17b.py",
    "engine/tier17b_qed/bethe.py": "physics/fields/qed/bethe.py",
    "engine/tier17b_qed/constants.py": "physics/fields/qed/constants.py",
    "engine/tier17b_qed/klein_nishina.py": "physics/fields/qed/klein_nishina.py",
    "engine/tier17b_qed/running.py": "physics/fields/qed/running.py",
    "engine/tier17b_qed/scattering.py": "physics/fields/qed/scattering.py",
    # tier17c_lattice
    "engine/tier17c_lattice/__init__.py": "physics/fields/lattice/__init__.py",
    "engine/tier17c_lattice/assumptions.py": "physics/assumptions/tier17c.py",
    "engine/tier17c_lattice/bessel.py": "mathematics/special/bessel_i.py",
    "engine/tier17c_lattice/criticality.py": "physics/fields/monte_carlo/criticality.py",
    "engine/tier17c_lattice/higgs.py": "physics/fields/lattice/higgs.py",
    "engine/tier17c_lattice/phi4.py": "physics/fields/monte_carlo/phi4.py",
    "engine/tier17c_lattice/phi4_analysis.py": "physics/fields/monte_carlo/phi4_analysis.py",
    "engine/tier17c_lattice/u1_lattice.py": "physics/fields/lattice/u1_lattice.py",
    # tier17d_standard_model
    "engine/tier17d_standard_model/__init__.py": "physics/fields/standard_model/__init__.py",
    "engine/tier17d_standard_model/assumptions.py": "physics/assumptions/tier17d.py",
    "engine/tier17d_standard_model/ckm.py": "physics/fields/standard_model/ckm.py",
    "engine/tier17d_standard_model/constants.py": "physics/fields/standard_model/constants.py",
    "engine/tier17d_standard_model/fermions.py": "physics/fields/standard_model/fermions.py",
    "engine/tier17d_standard_model/octet.py": "physics/fields/standard_model/octet.py",
    "engine/tier17d_standard_model/oscillation.py": "physics/fields/standard_model/oscillation.py",
    "engine/tier17d_standard_model/running.py": "physics/fields/standard_model/running.py",
    "engine/tier17d_standard_model/widths.py": "physics/fields/standard_model/widths.py",
    "engine/tier17d_standard_model/wmass.py": "physics/fields/standard_model/wmass.py",
    # tier18a_cosmology
    "engine/tier18a_cosmology/__init__.py": "physics/cosmology/expansion/__init__.py",
    "engine/tier18a_cosmology/assumptions.py": "physics/assumptions/tier18a.py",
    "engine/tier18a_cosmology/expansion.py": "physics/cosmology/expansion/expansion.py",
    "engine/tier18a_cosmology/fit.py": "physics/cosmology/expansion/fit.py",
    "engine/tier18a_cosmology/friedmann.py": "physics/cosmology/expansion/friedmann.py",
    "engine/tier18a_cosmology/quadrature.py": "mathematics/analysis/quadrature.py",
    "engine/tier18a_cosmology/units.py": "physics/cosmology/expansion/units.py",
    # tier18b_nucleosynthesis
    "engine/tier18b_nucleosynthesis/__init__.py": "physics/cosmology/nucleosynthesis/__init__.py",
    "engine/tier18b_nucleosynthesis/assumptions.py": "physics/assumptions/tier18b.py",
    "engine/tier18b_nucleosynthesis/nucleosynthesis.py": "physics/cosmology/nucleosynthesis/nucleosynthesis.py",
    # tier18c_recombination
    "engine/tier18c_recombination/__init__.py": "physics/cosmology/recombination/__init__.py",
    "engine/tier18c_recombination/assumptions.py": "physics/assumptions/tier18c.py",
    "engine/tier18c_recombination/optical_depth.py": "physics/cosmology/recombination/optical_depth.py",
    "engine/tier18c_recombination/recombination.py": "physics/cosmology/recombination/recombination.py",
    # tier18d_growth
    "engine/tier18d_growth/__init__.py": "physics/cosmology/growth/__init__.py",
    "engine/tier18d_growth/assumptions.py": "physics/assumptions/tier18d.py",
    "engine/tier18d_growth/growth.py": "physics/cosmology/growth/growth.py",
    "engine/tier18d_growth/jeans.py": "physics/cosmology/growth/jeans.py",
    # tier19_stars
    "engine/tier19_stars/__init__.py": "physics/stars/__init__.py",
    "engine/tier19_stars/assumptions.py": "physics/assumptions/tier19.py",
    "engine/tier19_stars/eddington.py": "physics/stars/eddington.py",
    "engine/tier19_stars/main_sequence.py": "physics/stars/main_sequence.py",
    "engine/tier19_stars/saha.py": "physics/stars/saha.py",
    "engine/tier19_stars/structure.py": "physics/stars/structure.py",
    "engine/tier19_stars/units.py": "physics/stars/units.py",
    # tier1_vectors
    "engine/tier1_vectors/__init__.py": "physics/kinematics/__init__.py",
    "engine/tier1_vectors/angles.py": "mathematics/special/angles.py",
    "engine/tier1_vectors/assumptions.py": "physics/assumptions/tier1.py",
    "engine/tier1_vectors/closed_form.py": "physics/kinematics/vector_closed_form.py",
    "engine/tier1_vectors/curvilinear.py": "physics/kinematics/curvilinear.py",
    "engine/tier1_vectors/galilean.py": "physics/kinematics/galilean.py",
    "engine/tier1_vectors/handedness.py": "mathematics/geometry/handedness.py",
    "engine/tier1_vectors/helix.py": "physics/kinematics/helix.py",
    "engine/tier1_vectors/matrix.py": "mathematics/linalg/matrix.py",
    "engine/tier1_vectors/metric.py": "mathematics/geometry/metric.py",
    "engine/tier1_vectors/particle.py": "physics/kinematics/vector_particle.py",
    "engine/tier1_vectors/polygon.py": "physics/kinematics/polygon.py",
    "engine/tier1_vectors/telemetry.py": "physics/kinematics/telemetry.py",
    "engine/tier1_vectors/vector.py": "mathematics/geometry/vector.py",
    # tier2_dynamics
    "engine/tier2_dynamics/__init__.py": "physics/dynamics/__init__.py",
    "engine/tier2_dynamics/assumptions.py": "physics/assumptions/tier2.py",
    "engine/tier2_dynamics/closed_form.py": "physics/dynamics/closed_form.py",
    "engine/tier2_dynamics/frames.py": "physics/dynamics/frames.py",
    "engine/tier2_dynamics/pairs.py": "physics/dynamics/pairs.py",
    "engine/tier2_dynamics/particle.py": "physics/dynamics/particle.py",
    "engine/tier2_dynamics/units.py": "mathematics/core/units_dynamics.py",
    # tier3_energy
    "engine/tier3_energy/__init__.py": "physics/energy/__init__.py",
    "engine/tier3_energy/assumptions.py": "physics/assumptions/tier3.py",
    "engine/tier3_energy/energy.py": "physics/energy/energy.py",
    "engine/tier3_energy/heat.py": "physics/energy/heat.py",
    "engine/tier3_energy/units.py": "mathematics/core/units_energy.py",
    # tier4_momentum
    "engine/tier4_momentum/__init__.py": "physics/momentum/__init__.py",
    "engine/tier4_momentum/assumptions.py": "physics/assumptions/tier4.py",
    "engine/tier4_momentum/collisions.py": "physics/momentum/collisions.py",
    "engine/tier4_momentum/descartes.py": "physics/momentum/descartes.py",
    "engine/tier4_momentum/momentum.py": "physics/momentum/momentum.py",
    "engine/tier4_momentum/rocket.py": "physics/momentum/rocket.py",
    "engine/tier4_momentum/units.py": "mathematics/core/units_momentum.py",
    # tier5_gravitation
    "engine/tier5_gravitation/__init__.py": "physics/gravitation/__init__.py",
    "engine/tier5_gravitation/assumptions.py": "physics/assumptions/tier5.py",
    "engine/tier5_gravitation/calculus.py": "mathematics/analysis/calculus.py",
    "engine/tier5_gravitation/enclosure.py": "mathematics/core/enclosure.py",
    "engine/tier5_gravitation/fields.py": "physics/gravitation/fields.py",
    "engine/tier5_gravitation/gravity.py": "physics/gravitation/gravity.py",
    "engine/tier5_gravitation/integrators.py": "physics/gravitation/laws.py + simulation/world.py",
    "engine/tier5_gravitation/long_run.py": "physics/gravitation/long_run.py",
    "engine/tier5_gravitation/oblate.py": "physics/gravitation/oblate.py",
    "engine/tier5_gravitation/potential.py": "physics/gravitation/potential.py",
    "engine/tier5_gravitation/sensitivity.py": "mathematics/analysis/sensitivity.py",
    "engine/tier5_gravitation/slopes.py": "mathematics/analysis/slopes.py",
    "engine/tier5_gravitation/tides.py": "physics/gravitation/tides.py",
    "engine/tier5_gravitation/units.py": "physics/gravitation/units.py",
    # tier6_rotation
    "engine/tier6_rotation/__init__.py": "physics/rotation/__init__.py",
    "engine/tier6_rotation/assumptions.py": "physics/assumptions/tier6.py",
    "engine/tier6_rotation/body.py": "physics/rotation/body.py",
    "engine/tier6_rotation/closed_form.py": "physics/rotation/closed_form.py",
    "engine/tier6_rotation/closed_form_space.py": "physics/rotation/closed_form_space.py",
    "engine/tier6_rotation/frames.py": "physics/rotation/frames.py",
    "engine/tier6_rotation/nodes.py": "physics/rotation/nodes.py",
    "engine/tier6_rotation/planet_frame.py": "physics/rotation/planet_frame.py",
    "engine/tier6_rotation/shapes.py": "physics/rotation/shapes.py",
    "engine/tier6_rotation/space.py": "physics/rotation/space.py",
    "engine/tier6_rotation/turning.py": "physics/rotation/turning.py",
    "engine/tier6_rotation/units.py": "mathematics/core/units_rotation.py",
    # tier7_collision
    "engine/tier7_collision/__init__.py": "physics/collision/__init__.py",
    "engine/tier7_collision/assumptions.py": "physics/assumptions/tier7.py",
    "engine/tier7_collision/broad.py": "physics/collision/broad.py",
    "engine/tier7_collision/declared.py": "physics/collision/declared.py",
    "engine/tier7_collision/impulse.py": "physics/collision/impulse.py",
    "engine/tier7_collision/narrow.py": "physics/collision/narrow.py",
    "engine/tier7_collision/outline.py": "physics/collision/outline.py",
    "engine/tier7_collision/restitution.py": "physics/collision/restitution.py",
    "engine/tier7_collision/rounding.py": "mathematics/core/rounding.py",
    "engine/tier7_collision/solver.py": "physics/collision/solver.py",
    "engine/tier7_collision/static.py": "physics/collision/static.py",
    # tier8_constraints
    "engine/tier8_constraints/__init__.py": "physics/constraints/__init__.py",
    "engine/tier8_constraints/assumptions.py": "physics/assumptions/tier8.py",
    "engine/tier8_constraints/budget.py": "physics/constraints/budget.py",
    "engine/tier8_constraints/constraint.py": "physics/constraints/constraint.py",
    "engine/tier8_constraints/contact.py": "physics/constraints/contact.py",
    "engine/tier8_constraints/correction.py": "physics/constraints/correction.py",
    "engine/tier8_constraints/declared.py": "physics/constraints/declared.py",
    "engine/tier8_constraints/elliptic.py": "mathematics/special/elliptic.py",
    "engine/tier8_constraints/friction.py": "physics/constraints/friction.py",
    "engine/tier8_constraints/joints.py": "physics/constraints/joints.py",
    "engine/tier8_constraints/lohner.py": "mathematics/analysis/lohner.py",
    "engine/tier8_constraints/pendulum.py": "physics/constraints/pendulum.py",
    "engine/tier8_constraints/rows.py": "physics/constraints/rows.py",
    "engine/tier8_constraints/within.py": "physics/constraints/within.py",
    # tier9_oscillation
    "engine/tier9_oscillation/__init__.py": "physics/oscillation/__init__.py",
    "engine/tier9_oscillation/air_drag.py": "physics/oscillation/air_drag.py",
    "engine/tier9_oscillation/assumptions.py": "physics/assumptions/tier9.py",
    "engine/tier9_oscillation/chain.py": "physics/oscillation/chain.py",
    "engine/tier9_oscillation/closed_form.py": "physics/oscillation/closed_form.py",
    "engine/tier9_oscillation/driving.py": "physics/oscillation/driving.py",
    "engine/tier9_oscillation/elliptic.py": "mathematics/special/elliptic_period.py",
    "engine/tier9_oscillation/falling_slinky.py": "physics/oscillation/falling_slinky.py",
    "engine/tier9_oscillation/functions.py": "mathematics/special/functions.py",
    "engine/tier9_oscillation/linear.py": "physics/oscillation/linear.py",
    "engine/tier9_oscillation/rigid_limit.py": "physics/oscillation/rigid_limit.py",
    "engine/tier9_oscillation/spring.py": "physics/oscillation/spring.py",
    "engine/tier9_oscillation/stepping.py": "physics/oscillation/stepping.py",
    "engine/tier9_oscillation/string.py": "physics/oscillation/string.py",
    "engine/tier9_oscillation/system.py": "physics/oscillation/system.py",
    "engine/tier9_oscillation/units.py": "mathematics/core/units_oscillation.py",
}
# LAYOUT-END
# fmt: on

SPLIT_OLD = "engine/tier5_gravitation/integrators.py"
LAWS_NEW, WORLD_NEW = "physics/gravitation/laws.py", "simulation/world.py"
WORLD_NAMES = {"World"}
# the files whose paths record the past: the plan that lists the old places, the owner's notes
KEEP_PATHS = {"docs/project/plans/architecture.md", "Physics Engine From Scratch — Tiered Build Specification.md"}
KEEP_PREFIXES = ("docs/project/plans/owner_notes_", "logs/")
TEXT_SUFFIXES = {".py", ".md", ".html", ".json", ".txt", ".yml", ".yaml", ".toml", ".sh", ".scene", ".js", ".css", ".svg", ".tsv", ".cfg"}
PACKAGE_DOCS = {
    "mathematics": "The mathematics engine: what is true of numbers, vectors and functions whatever they measure.\n\nImports the standard library's `math` and itself (docs/project/plans/architecture.md, section 2.1).",
    "physics": "The physics engine: the laws, the bodies they act on, the fields, the closed forms and the registries.\n\nImports `math`, `mathematics` and itself; every module carries `TIER`, the tier that introduced it\n(docs/project/plans/architecture.md, section 2.2).",
    "physics/electromagnetism": "Electromagnetism: charge, induction, fields that move, optics (Tiers 11a to 11d).",
    "physics/relativity": "Relativity: special (Tier 13b) and general (Tiers 15a to 15d).",
    "physics/quantum": "Quantum physics: waves, atom, spin, statistics, nuclei (Tiers 14a to 14e), relativistic, fine structure, Thomas precession (Tiers 16a to 16c).",
    "physics/cosmology": "Cosmology: expansion, nucleosynthesis, recombination, growth (Tiers 18a to 18d).",
    "physics/fields/monte_carlo": "Fields by Monte Carlo on the lattice (Tier 17c): the Ising critical point and phi^4 theory.",
    "physics/assumptions": "The assumptions registries, one module per tier; `ASSUMPTIONS` gathers every entry in the order simulation/epistemic/registry.py gives.",
}


def run(*command):
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout


def old_dotted(path):
    parts = path[:-3].split("/")
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def new_dotted(path):
    return old_dotted(path.split(" + ")[0])


def tier_label(path):
    found = re.match(r"engine/tier(\d+)([a-z]?)_", path)
    return found.group(1), found.group(2)


OLD2NEW = {old_dotted(old): new_dotted(new) for old, new in LAYOUT.items() if old != SPLIT_OLD}
OLD2NEW[old_dotted(SPLIT_OLD)] = new_dotted(LAWS_NEW)
SPLIT_MODULE = old_dotted(SPLIT_OLD)
# names an old package's __init__ re-exported (tier 0's), each with the old module that defines it
EXPORTS = {("engine.tier0_kinematics_scalar", "Particle1D"): "engine.tier0_kinematics_scalar.particle"}
PACKAGES = {old_dotted(old) for old in LAYOUT if old.endswith("/__init__.py")}


def statement(module, names, indent="", wrap=True):
    """`from module import names` as one statement; names are (name, alias or None)."""
    items = [n if a is None or a == n else f"{n} as {a}" for n, a in names]
    line = f"{indent}from {module} import {', '.join(items)}"
    if len(line) <= 100 or not wrap:
        return line
    body = "".join(f"{indent}    {item},\n" for item in items)
    return f"{indent}from {module} import (\n{body}{indent})"


def rewrite_from(module, names, indent="", wrap=True):
    """The statements that replace `from module import names`, and the aliases of the split module
    whose `World` attribute must move: ([statement], {alias})."""
    if module == "engine":
        raise SystemExit("from engine import ...: a bare engine import has no new home")
    out, aliases = [], set()
    if module in PACKAGES:  # names are submodules of an old package
        groups = {}
        for name, alias in names:
            sub = f"{module}.{name}"
            if sub not in OLD2NEW and (module, name) in EXPORTS:  # a name the old package's __init__ re-exported
                home = EXPORTS[(module, name)]
                groups.setdefault(OLD2NEW[home], []).append((name, alias))
                continue
            if sub not in OLD2NEW:
                raise SystemExit(f"from {module} import {name}: {name} is not a module of the layout")
            new = OLD2NEW[sub]
            parent, _, last = new.rpartition(".")
            shown = alias if alias else (name if name != last else None)
            groups.setdefault(parent, []).append((last, shown))
            if sub == SPLIT_MODULE:
                aliases.add(alias or name)
        return [statement(parent, items, indent, wrap) for parent, items in groups.items()], aliases
    if module == SPLIT_MODULE:
        world = [(n, a) for n, a in names if n in WORLD_NAMES]
        rest = [(n, a) for n, a in names if n not in WORLD_NAMES]
        out = []
        if rest:
            out.append(statement(OLD2NEW[module], rest, indent, wrap))
        if world:
            out.append(statement(new_dotted(WORLD_NEW), world, indent, wrap))
        return out, aliases
    if module not in OLD2NEW:
        raise SystemExit(f"from {module} import ...: {module} is not in the layout")
    return [statement(OLD2NEW[module], names, indent)], aliases


# ---- step 2: the AST rewrite of the import statements ---------------------------------------------


def rewrite_python(path, source):
    """The source with every engine import statement replaced; unchanged text if there is none."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source
    lines = source.splitlines(keepends=True)
    edits, split_aliases = [], set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            if node.module.split(".")[0] != "engine":
                continue
            names = [(a.name, a.asname) for a in node.names]
            if names == [("*", None)]:
                raise SystemExit(f"{path}:{node.lineno}: a star import of {node.module}")
            fresh, aliases = rewrite_from(node.module, names, " " * node.col_offset)
            split_aliases |= aliases
        elif isinstance(node, ast.Import):
            if not any(a.name.split(".")[0] == "engine" for a in node.names):
                continue
            fresh = []
            for a in node.names:
                if a.name not in OLD2NEW or not a.asname:
                    raise SystemExit(f"{path}:{node.lineno}: `import {a.name}` without a module of the layout and an alias")
                fresh.append(f"{' ' * node.col_offset}import {OLD2NEW[a.name]} as {a.asname}")
        else:
            continue
        last = lines[node.end_lineno - 1]
        comment = ""
        tail = last[node.end_col_offset :].strip()
        if tail.startswith("#"):
            comment = "  " + tail
        edits.append((node.lineno, node.end_lineno, "\n".join(fresh) + comment + "\n"))
    attribute_edits = []
    if split_aliases:
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id in split_aliases
                and node.attr in WORLD_NAMES
            ):
                attribute_edits.append(node)
    if not edits:
        return source
    out = list(lines)
    for node in sorted(attribute_edits, key=lambda n: (n.lineno, n.col_offset), reverse=True):
        row = out[node.lineno - 1]
        out[node.lineno - 1] = row[: node.col_offset] + f"world_module.{node.attr}" + row[node.end_col_offset :]
    for first, last, text in sorted(edits, reverse=True):
        out[first - 1 : last] = [text]
    if attribute_edits:
        # the module-level import of the World's module goes after the last statement that is an import
        text = "".join(out)
        marker = "from simulation import world as world_module\n"
        if marker not in text:
            tree = ast.parse(text)
            top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
            at = top[-1].end_lineno if top else 0
            rows = text.splitlines(keepends=True)
            rows.insert(at, marker)
            text = "".join(rows)
        return text
    return "".join(out)


# ---- step 3: paths and dotted names in text -------------------------------------------------------

PATH_FILES = {old: new for old, new in LAYOUT.items() if old != SPLIT_OLD}
PATH_RE = re.compile(r"(?<![\w/.])engine/tier\d+[a-z]?_\w+/(?:\w+\.py|__init__\.py)(?!\w)")
SPLIT_PATH_RE = re.compile(re.escape(SPLIT_OLD) + r"(::World|:World|\.World)?")
DIR_RE = re.compile(r"(?<![\w/.])engine/(tier\d+[a-z]?_\w+)(/?)")
DOT_RE = re.compile(r"(?<![\w.])engine\.(tier\d+[a-z]?_\w+)(?:\.(\w+))?")
IMPORT_LINE_RE = re.compile(
    r"(?<![\w.])from (?P<module>engine(?:\.\w+)+) import "
    r"(?P<names>\w+(?: as \w+)?(?:, *\w+(?: as \w+)?)*)"
)  # a quoted import statement, on its own line or after a prompt (">>> ", "&gt;&gt;&gt; ")
DIR_NEW = {}
for _old, _new in LAYOUT.items():
    if _old.endswith("/__init__.py"):
        DIR_NEW[_old.split("/")[1]] = _new.rsplit("/", 1)[0] + "/"


def rewrite_text(text):
    def import_line(found):
        names = [tuple(part.strip().split(" as ")) if " as " in part else (part.strip(), None) for part in found["names"].split(",")]
        prefix = text[text.rfind("\n", 0, found.start()) + 1 : found.start()]  # the indent, or a prompt
        try:
            fresh, _ = rewrite_from(found["module"], names, "", wrap=False)
        except SystemExit:
            return found.group(0)
        return ("\n" + prefix).join(fresh)

    text = IMPORT_LINE_RE.sub(import_line, text)

    def split_path(found):
        return WORLD_NEW + found.group(1) if found.group(1) else LAWS_NEW

    text = SPLIT_PATH_RE.sub(split_path, text)
    text = PATH_RE.sub(lambda f: PATH_FILES.get(f.group(0), f.group(0)).split(" + ")[0], text)

    def dotted(found):
        package, module = found.group(1), found.group(2)
        base = f"engine.{package}"
        if module is None:
            return OLD2NEW.get(base, found.group(0))
        full = f"{base}.{module}"
        if full == SPLIT_MODULE:
            return found.group(0)  # handled below
        return OLD2NEW.get(full, found.group(0))

    text = re.sub(r"(?<![\w.])engine\.tier5_gravitation\.integrators\.World\b", "simulation.world.World", text)
    text = re.sub(r"(?<![\w.])engine\.tier5_gravitation\.integrators\b", LAWS_NEW[:-3].replace("/", "."), text)
    text = DOT_RE.sub(dotted, text)
    text = DIR_RE.sub(lambda f: DIR_NEW.get(f.group(1), f.group(0)) if f.group(2) else DIR_NEW.get(f.group(1), f.group(0)).rstrip("/"), text)
    return text


def tracked():
    return [p for p in run("git", "ls-files", "-z").split("\0") if p]


def is_text(name):
    return Path(name).suffix in TEXT_SUFFIXES


# ---- step 4 and 5: the move, the split, the packages, TIER ----------------------------------------


def docstring_of(path):
    return ast.get_docstring(ast.parse((ROOT / path).read_text())) or ""


def add_tier(path, label):
    """TIER = (number, "letter") after the docstring and any __future__ import; nothing if present."""
    file = ROOT / path
    text = file.read_text()
    tree = ast.parse(text)
    if any(isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "TIER" for t in n.targets) for n in tree.body):
        return
    at = 0
    body = tree.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
        at = body[0].end_lineno
    for node in body:
        if isinstance(node, ast.ImportFrom) and node.module == "__future__":
            at = max(at, node.end_lineno)
    rows = text.splitlines(keepends=True)
    number, letter = label
    constant = f'\nTIER = ({int(number)}, "{letter}")  # the tier that introduced this module\n'
    if at < len(rows) and rows[at].strip():
        constant += "\n"
    rows.insert(at, constant)
    file.write_text("".join(rows))


def split_integrators(source):
    """The laws (everything but class World) and the World, each with the imports it uses."""
    tree = ast.parse(source)
    rows = source.splitlines(keepends=True)
    world = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "World")
    start = world.lineno - 1 - len(world.decorator_list)
    end = world.end_lineno
    # the comment block directly above the class belongs to it
    while start > 0 and rows[start - 1].lstrip().startswith("#"):
        start -= 1
    world_rows, law_rows = rows[start:end], rows[:start] + rows[end:]
    return "".join(law_rows), "".join(world_rows), tree


def used_names(text):
    tree = ast.parse(text)
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.value.id for n in ast.walk(tree) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}


def rewrite_names(text, names, module):
    """`NAME` as `module.NAME` at every Name node that loads or stores it (by `ast` positions)."""
    tree = ast.parse(text)
    rows = text.splitlines(keepends=True)
    nodes = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id in names]
    for node in sorted(nodes, key=lambda n: (n.lineno, n.col_offset), reverse=True):
        row = rows[node.lineno - 1]
        rows[node.lineno - 1] = row[: node.col_offset] + f"{module}.{node.id}" + row[node.end_col_offset :]
    return "".join(rows)


def write_world(source, laws_module):
    """simulation/world.py: the World class under the imports it uses, the laws' names imported from laws."""
    laws_text, world_text, tree = split_integrators(source)
    laws_tree = ast.parse(laws_text)
    top_level = {}  # name -> kind, in the laws part
    for n in laws_tree.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            top_level[n.name] = n.name
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    top_level[t.id] = t.id
    needed = used_names(world_text)
    header = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            kept = [a for a in node.names if (a.asname or a.name.split(".")[0]) in needed]
            if not kept:
                continue
            if isinstance(node, ast.ImportFrom):
                header.append(statement(node.module, [(a.name, a.asname) for a in kept]))
            else:
                header.extend(f"import {a.name}" + (f" as {a.asname}" if a.asname else "") for a in kept)
    constants = {n for n in top_level if n.isupper() and n != "__all__"}
    own = sorted(n for n in needed if n in top_level and n != "__all__" and n not in constants)
    if own:
        header.append(statement(laws_module, [(n, None) for n in own]))
    used = sorted(needed & constants)
    if used:
        # a constant is read through its module at each use, as it was in the one module: a test or a
        # preset that sets laws.TURN_LIMIT changes what the World reads (tests/test_tier5_world_error.py)
        header.append(statement(laws_module.rpartition(".")[0], [(laws_module.rpartition(".")[2], "laws_module")]))
        world_text = rewrite_names(world_text, used, "laws_module")
    docstring = (
        '"""The World: bodies whose forces depend on where they all are, stepped together (A5.5, A5.6).\n\n'
        "Moved from the Tier 5 integrators module by Phase R stage 1 (docs/project/plans/architecture.md,\n"
        "decision 7); the law it steps under, Law and its makers, stay in "
        f"{laws_module.replace('.', '/')}.py.\n"
        'Derivation: docs/notes/tier_notes/tier5.md, "Three integrators" and "The World\'s error, derived".\n"""\n\n'
    )
    return docstring + "\n".join(header) + "\n\n\n" + world_text.rstrip("\n") + '\n\n\n__all__ = ["World"]\n'


def laws_with_all(laws_text):
    tree = ast.parse(laws_text)
    out = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
            names = [e.value for e in node.value.elts if e.value not in WORLD_NAMES]
            replacement = "__all__ = [\n" + "".join(f'    "{n}",\n' for n in names) + "]\n"
            rows = laws_text.splitlines(keepends=True)
            rows[node.lineno - 1 : node.end_lineno] = [replacement]
            return "".join(rows)
    return laws_text


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--table", action="store_true")
    arguments = parser.parse_args(argv)
    if arguments.table:
        for old, new in sorted(LAYOUT.items()):
            print(f"| `{old}` | `{new}` |")
        return 0
    files = tracked()
    engine = [f for f in files if f.startswith("engine/") and f.endswith(".py")]
    unmapped = [f for f in engine if f not in LAYOUT and f != "engine/__init__.py"]
    if unmapped:
        raise SystemExit("no row in LAYOUT for: " + ", ".join(unmapped))
    changed = []
    # steps 2 and 3, over every tracked text file
    for name in files:
        if not is_text(name) or not (ROOT / name).exists():
            continue
        text = (ROOT / name).read_text(encoding="utf-8", errors="surrogateescape")
        new = text
        if name.endswith(".py"):
            new = rewrite_python(name, new)
        if name not in KEEP_PATHS and not name.startswith(KEEP_PREFIXES) and name != "tools/figures_cli/split_layout.py":
            new = rewrite_text(new)
        if new != text:
            changed.append(name)
            if not arguments.dry_run:
                (ROOT / name).write_text(new, encoding="utf-8", errors="surrogateescape")
    print(f"rewrote {len(changed)} files")
    if arguments.dry_run:
        print(f"would move {len(engine)} engine files")
        return 0
    # step 4: the move
    docs = {}  # new package init -> [docstrings in tier order]
    splitting = None
    movable = [f for f in engine if f != "engine/__init__.py"]
    for old in sorted(movable, key=lambda f: (tier_label(f)[0].zfill(3), tier_label(f)[1], f)):
        new = LAYOUT[old].split(" + ")[0]
        if old == SPLIT_OLD:
            splitting = old
            continue
        if old.endswith("/__init__.py"):
            docs.setdefault(new, []).append(docstring_of(old))
            run("git", "rm", "-q", "-f", old)
            continue
        (ROOT / new).parent.mkdir(parents=True, exist_ok=True)
        run("git", "mv", old, new)
        if new.startswith(("mathematics/", "physics/")):
            add_tier(new, tier_label(old))
    if splitting:
        source = (ROOT / splitting).read_text()
        laws_text, world_text, _ = split_integrators(source)
        (ROOT / LAWS_NEW).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / WORLD_NEW).write_text(write_world(source, new_dotted(LAWS_NEW)))
        run("git", "mv", splitting, LAWS_NEW)
        (ROOT / LAWS_NEW).write_text(laws_with_all(laws_text))
        add_tier(LAWS_NEW, tier_label(splitting))
        run("git", "add", WORLD_NEW)
    # the packages
    for init, strings in docs.items():
        if init in docs and (ROOT / init).parent.exists() or True:
            (ROOT / init).parent.mkdir(parents=True, exist_ok=True)
            body = "\n\n".join(s for s in strings if s)
            (ROOT / init).write_text(f'"""{body}\n"""\n')
            run("git", "add", init)
    for package, text in PACKAGE_DOCS.items():
        init = ROOT / package / "__init__.py"
        if not init.exists():
            init.parent.mkdir(parents=True, exist_ok=True)
            init.write_text(f'"""{text}\n"""\n')
            run("git", "add", str(init.relative_to(ROOT)))
    for new in sorted({v.split(" + ")[0] for v in LAYOUT.values()}):  # every directory of the tree is a package
        folder = (ROOT / new).parent
        while folder != ROOT:
            init = folder / "__init__.py"
            if not init.exists():
                init.write_text(f'"""{folder.name}: a package of the layout."""\n')
                run("git", "add", str(init.relative_to(ROOT)))
            folder = folder.parent
    leftovers = [p for p in (ROOT / "engine").rglob("*") if p.is_file() and p.suffix != ".pyc"] if (ROOT / "engine").exists() else []
    if leftovers:
        print("left in engine/:", *[str(p.relative_to(ROOT)) for p in leftovers])
    else:
        run("git", "rm", "-q", "-rf", "--ignore-unmatch", "engine")
        import shutil

        shutil.rmtree(ROOT / "engine", ignore_errors=True)
    print(f"moved {len(engine)} engine files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
