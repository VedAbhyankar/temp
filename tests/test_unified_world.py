"""Tests for `simulation.solvers.unified_world` blind contact and two-way coupling."""

from __future__ import annotations

import math

from simulation.solvers.acoustics import AcousticWave2D, AcousticWave3D
from simulation.solvers.cad_author import BoxPart, CADDocument, CylinderPart, SpherePart
from simulation.solvers.mesh_dynamics import ClothMesh3D, TetMesh3D
from simulation.solvers.mesh_sculpt import MeshSculptor
from simulation.solvers.unified_world import (
    CADSolidEntity,
    ClothEntity,
    ContinuumAcousticEntity,
    DiscreteContinuumCoupler,
    DiscreteLatticeEntity,
    TetEntity,
    UnifiedWorld,
    WorldSpatialIndex,
)


def _make_blind_cloth(name: str = "blind_cloth", y: float = 2.6) -> ClothEntity:
    mesh = ClothMesh3D.grid(
        nx=7,
        ny=7,
        width=1.6,
        height=1.6,
        y=y,
        center_xz=(0.0, 0.0),
        pin_corners=False,
        mass_per_vertex=0.18,
        stiffness=2800.0,
        bend_stiffness=220.0,
        damping=0.15,
        gravity=(0.0, -9.81, 0.0),
        floor_y=None,
        contact_radius=0.04,
        self_collision=True,
        thickness=0.025,
    )
    assert not mesh.spheres
    assert not mesh.boxes
    assert not mesh._tri_obstacles
    return ClothEntity(name, mesh, self_collision=True)


def _make_clamped_tet_beam(name: str = "tet_beam", center_y: float = 0.75) -> TetEntity:
    nx, ny, nz = 6, 1, 2
    size = (3.0, 0.28, 1.0)
    base = TetMesh3D.box(
        nx=nx,
        ny=ny,
        nz=nz,
        size=size,
        center=(0.0, center_y, 0.0),
        mass_per_vertex=0.25,
        stiffness=4200.0,
        volume_stiffness=18000.0,
        damping=0.12,
        gravity=(0.0, 0.0, 0.0),
        floor_y=None,
        contact_radius=0.03,
    )
    # Clamp both ends (x min and x max) so any deflection comes purely from external impact.
    xs = [p[0] for p in base.pos]
    xmin, xmax = min(xs), max(xs)
    pinned = [i for i, p in enumerate(base.pos) if abs(p[0] - xmin) < 1e-6 or abs(p[0] - xmax) < 1e-6]
    inv_m = 1.0 / 0.25
    for i in range(len(base.pos)):
        if i in pinned:
            base.inv_m[i] = 0.0
            base.mass[i] = 0.0
        else:
            base.inv_m[i] = inv_m
            base.mass[i] = 0.25
    return TetEntity(name, base)


def test_blind_obstacle_swap_discovers_different_targets() -> None:
    """Exact same blind cloth discovers distinct contact targets, times, and points."""
    # World A: sculpted dome + CAD flange over a deformable tet beam.
    cloth_a = _make_blind_cloth("cloth_a", y=2.55)
    sculpt = MeshSculptor.icosphere(subdivisions=1, radius=0.42, center=(0.0, 1.65, 0.0))
    sculpt.apply_brush("inflate", (0.0, 2.05, 0.0), radius=0.4, strength=0.18)
    sculpt_ent = CADSolidEntity.from_sculptor("sculpted_dome_a", sculpt, static=True, contact_radius=0.02)

    flange_doc = CADDocument()
    flange_doc.add_part(BoxPart("flange_plate", size=(2.2, 0.16, 1.6), center=(0.0, 1.12, 0.0)))
    flange_ent = CADSolidEntity.from_cad("cad_flange_a", flange_doc, surface_resolution=8, static=True)
    beam_a = _make_clamped_tet_beam("tet_beam_a", center_y=0.55)

    world_a = UnifiedWorld()
    world_a.add_entity(cloth_a)
    world_a.add_entity(sculpt_ent)
    world_a.add_entity(flange_ent)
    world_a.add_entity(beam_a)

    # World B: completely different unknown CAD obstacle at a different height and x-position.
    cloth_b = _make_blind_cloth("cloth_b", y=2.55)
    alt_doc = CADDocument()
    alt_doc.add_part(
        CylinderPart("anvil_b", radius=0.32, height=0.36, center=(0.55, 2.05, 0.35), axis="y")
    )
    alt_ent = CADSolidEntity.from_cad("cad_anvil_b", alt_doc, surface_resolution=8, static=True)

    world_b = UnifiedWorld()
    world_b.add_entity(cloth_b)
    world_b.add_entity(alt_ent)

    # Global BVH indexes all registered entities' triangles simultaneously.
    world_a.spatial_index.rebuild(list(world_a.entities.values()))
    assert world_a.spatial_index.triangle_count > len(cloth_a.live_triangles())
    assert set(world_a.spatial_index.entity_aabbs.keys()) == {
        "cloth_a",
        "sculpted_dome_a",
        "cad_flange_a",
        "tet_beam_a",
    }

    dt = 1.0 / 60.0
    for _ in range(40):
        world_a.step(dt, substeps=2, iterations=3)
        world_b.step(dt, substeps=2, iterations=3)

    # Blindness invariant: zero obstacle lists ever attached to ClothMesh3D.
    assert not cloth_a.mesh.spheres and not cloth_a.mesh.boxes and not cloth_a.mesh._tri_obstacles
    assert not cloth_b.mesh.spheres and not cloth_b.mesh.boxes and not cloth_b.mesh._tri_obstacles

    assert world_a.first_contact_target == "sculpted_dome_a"
    assert world_b.first_contact_target == "cad_anvil_b"
    assert world_a.first_contact_target != world_b.first_contact_target
    assert world_a.first_contact_time_s is not None and world_b.first_contact_time_s is not None
    assert abs(world_a.first_contact_time_s - world_b.first_contact_time_s) > 1e-4
    assert world_a.first_contact_point is not None and world_b.first_contact_point is not None
    dist = math.dist(world_a.first_contact_point, world_b.first_contact_point)
    assert dist > 0.2
    assert world_a.discovered_contacts_by_target.get("sculpted_dome_a", 0) > 0
    assert world_b.discovered_contacts_by_target.get("cad_anvil_b", 0) > 0


def test_two_way_cloth_tet_lattice_acoustic_coupling() -> None:
    """Cloth deflects clamped tet beam and couples two-way with lattice + continuum acoustics."""
    cloth = _make_blind_cloth("cloth", y=1.45)
    beam = _make_clamped_tet_beam("beam", center_y=0.80)
    lattice = DiscreteLatticeEntity(
        "micro_lattice",
        nx=14,
        spacing=0.22,
        origin=(-1.43, 0.35, 0.0),
        axis=(1.0, 0.0, 0.0),
        polarization=(0.0, 1.0, 0.0),
        site_mass=0.05,
        spring_k=90.0,
        damping=0.04,
        initial_mode=2,
        initial_amplitude=0.05,
    )
    ac_solver = AcousticWave2D(
        nx=24,
        ny=18,
        lx=5.0,
        ly=3.6,
        sound_speed=14.0,
        density=1.225,
        boundary="absorbing",
        damping=0.15,
    )
    ac_ent = ContinuumAcousticEntity(
        "chamber_acoustics",
        ac_solver,
        origin=(-2.5, -0.2, 0.0),
        plane="xy",
        mic_pos=(1.6, 1.2, 0.0),
        mic_name="mic",
    )
    coupler = DiscreteContinuumCoupler(
        kernel_sigma=0.35,
        impulse_to_pressure=180.0,
        velocity_to_pressure=80.0,
        pressure_to_force=8.0e-4,
    )

    world = UnifiedWorld(coupler=coupler)
    world.add_entity(cloth)
    world.add_entity(beam)
    world.add_entity(lattice)
    world.add_entity(ac_ent)

    initial_lat_energy = lattice.energy()
    dt = 1.0 / 60.0
    for _ in range(42):
        world.step(dt, substeps=2, iterations=3)

    assert world.first_contact_target == "beam"
    assert world.peak_tet_deflection_m > 0.01
    assert world.peak_acoustic_pressure_Pa > 0.0
    assert math.isfinite(world.discrete_continuum_l2)
    assert world.discrete_continuum_l2 > 0.0
    assert len(world.coupler.l2_history) > 10
    assert all(math.isfinite(v) for _t, v in world.coupler.l2_history)

    ts, ps = ac_ent.probe_history("mic")
    assert len(ts) == len(ps) and len(ps) > 20
    assert max(abs(p) for p in ps) > 1e-4
    # Pressure trace evolves non-trivially over time.
    assert max(ps) - min(ps) > 1e-4
    assert math.isfinite(lattice.energy()) and initial_lat_energy > 0.0


def test_cad_movable_solid_and_3d_acoustic_support() -> None:
    """Movable rigid CAD sphere falls under gravity and drives a 3D acoustic field."""
    doc = CADDocument()
    doc.add_part(SpherePart("ball", radius=0.25, center=(0.0, 0.0, 0.0)))
    ball = CADSolidEntity.from_cad(
        "moving_ball",
        doc,
        surface_resolution=8,
        translation=(0.0, 1.5, 0.0),
        static=False,
        mass=2.0,
        floor_y=None,
    )
    floor_doc = CADDocument()
    floor_doc.add_part(BoxPart("floor", size=(2.0, 0.2, 2.0), center=(0.0, 0.1, 0.0)))
    floor_ent = CADSolidEntity.from_cad("floor_pad", floor_doc, surface_resolution=6, static=True)

    ac3 = AcousticWave3D(8, 8, 8, 2.4, 2.4, 2.4, sound_speed=12.0, boundary="absorbing")
    ac3_ent = ContinuumAcousticEntity(
        "ac3d",
        ac3,
        origin=(-1.2, 0.0, -1.2),
        mic_pos=(0.6, 0.9, 0.4),
    )

    world = UnifiedWorld()
    world.add_entity(ball)
    world.add_entity(floor_ent)
    world.add_entity(ac3_ent)
    assert isinstance(world.spatial_index, WorldSpatialIndex)

    for _ in range(30):
        world.step(1.0 / 60.0, substeps=2, iterations=2)

    assert ball.translation[1] < 1.5
    assert world.first_contact_target == "floor_pad"
    assert world.peak_acoustic_pressure_Pa > 0.0
    assert math.isfinite(world.discrete_continuum_l2)
    summary = world.summary()
    assert summary["steps"] == 30
    assert summary["bvh_triangles"] > 0
