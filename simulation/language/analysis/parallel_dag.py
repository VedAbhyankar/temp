"""Static precondition/postcondition dependency DAG and wave scheduler for scene and runner terms.

Computes read-set / write-set / assumption-bend hazard edges (RAW, WAR, WAW, BARRIER), inserts
synchronization barriers on `couple`, `stop when` watches, and mid-run `bend` triggers, partitions
independent terms into deterministic topological waves with fixed reduction order, and executes
waves with isolated `contextvars.copy_context()` enforcement regimes (A0.49).

Pure Python standard library plus `mathematics.core.enforcement` and sibling language modules.
"""

from __future__ import annotations

import contextvars
import math
from collections import defaultdict, deque
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from mathematics.core.enforcement import (
    RegimeSnapshot,
    restore_regime,
    snapshot_regime,
)
from simulation.language.lowering import form as F

EDGE_KINDS = ("RAW", "WAR", "WAW", "BARRIER")

_BODY_MAKERS = frozenset(
    {
        "add_body",
        "add_body_in_space",
        "add_object",
        "add_rate_object",
        "add_rigid_body",
        "add_static_body",
        "add_rocket",
        "add_charge",
        "add_point_charge",
        "add_driven_charge",
        "add_geodesic_body",
        "add_light_ray",
        "add_light_clock",
        "add_source",
        "add_drop",
        "add_disc",
        "add_beam",
        "add_chain",
        "add_string",
        "add_brownian_grains",
    }
)

_FIELD_MAKERS = frozenset(
    {
        "add_fluid_box",
        "add_acoustic_box",
        "add_acoustic_3d",
        "add_maxwell_fdtd",
        "add_gpe_field",
        "add_lindblad_system",
        "add_elastic_solid",
        "add_fem_domain",
        "add_plasma_mhd",
        "add_vlasov_plasma",
        "add_dirac_field",
        "add_eigen_well",
        "add_rg_flow",
        "add_bssn_spacetime",
        "add_mesh_world",
        "add_unified_world",
        "add_reacting_flow",
        "add_adaptive_fem3d",
        "add_fluid_box_3d",
        "add_reacting_flow_3d",
        "add_elasticity_fem3d",
        "add_nonlinear_fem3d",
        "add_unstructured_cfd_3d",
        "add_gpu_compute",
        "add_field_grid",
        "add_field_system",
        "add_field",
        "add_wave_function",
        "add_wave_plane",
        "add_spin_lattice",
        "add_gas",
        "add_kac_ring",
        "add_schrodinger",
        "add_dirac",
        "add_gpe",
        "add_lindblad",
        "add_eigen",
    }
)

_FIELD_TERM_KINDS = frozenset(
    {
        "field",
        "field_equation",
        "fluid_projection",
        "spacetime",
        "elastic_solid",
        "acoustic_box",
        "acoustic_3d",
        "fluid_box",
        "maxwell_fdtd",
        "fem_domain",
        "plasma_mhd",
        "vlasov_plasma",
        "gpe_field",
        "dirac_field",
        "bssn_spacetime",
        "mesh_world",
        "unified_world",
        "world_entity",
        "reacting_flow",
        "adaptive_fem3d",
        "fluid_box_3d",
        "reacting_flow_3d",
        "elasticity_fem3d",
        "nonlinear_fem3d",
        "unstructured_cfd_3d",
        "gpu_compute",
        "field_grid",
        "field_system",
        "wave_function",
        "wave_plane",
        "spin_lattice",
        "lindblad_system",
        "eigen_well",
        "rg_flow",
    }
)

_PAIR_LINKS = frozenset(
    {
        "add_spring",
        "add_dashpot",
        "add_rope",
        "add_distance_joint",
        "add_revolute_joint",
        "add_contact_spring",
        "add_pulley",
        "set_force_pair",
        "schedule_force_pair",
        "set_pair_restitution",
    }
)

_GLOBAL_INTERACTION_CALLS = {
    "set_gravitation": "global:gravitation",
    "set_electrostatics": "global:electrostatics",
    "set_magnetism_between_charges": "global:magnetism",
    "set_collisions": "global:collisions",
}

_PROBE_MAKERS = frozenset({"add_microphone", "add_probe"})
_COUPLING_CALLS = frozenset({"add_coupling", "add_bridge"})
_BODY_MODIFIERS = frozenset(
    {
        "set_force",
        "schedule_force",
        "schedule_acceleration",
        "set_velocity",
        "set_charge",
        "set_torque",
        "set_drag",
        "set_air_drag",
        "set_stokes_drag",
        "set_driving_force",
        "set_friction",
        "set_restitution",
        "set_lifetime",
    }
)


@dataclass(frozen=True)
class TermIO:
    """Static precondition/postcondition footprint of one solver or scene term."""

    name: str
    kind: str = "term"
    reads: frozenset[str] = field(default_factory=frozenset)
    writes: frozenset[str] = field(default_factory=frozenset)
    bends: frozenset[str] = field(default_factory=frozenset)
    cost: float = 1.0
    barrier: bool = False

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("TermIO name must be non-empty")
        cost_val = float(self.cost)
        if not math.isfinite(cost_val) or cost_val < 0.0:
            raise ValueError(f"TermIO cost must be finite and >= 0, got {self.cost!r}")
        object.__setattr__(self, "reads", frozenset(str(r) for r in self.reads))
        object.__setattr__(self, "writes", frozenset(str(w) for w in self.writes))
        object.__setattr__(self, "bends", frozenset(str(b) for b in self.bends))
        object.__setattr__(self, "cost", cost_val)
        object.__setattr__(self, "barrier", bool(self.barrier))


@dataclass(frozen=True)
class DependencyEdge:
    """Directed hazard or barrier edge between two terms in program order."""

    src: str
    dst: str
    kind: str
    resources: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if self.kind not in EDGE_KINDS:
            raise ValueError(f"DependencyEdge kind must be one of {EDGE_KINDS}, got {self.kind!r}")
        object.__setattr__(self, "resources", frozenset(str(r) for r in self.resources))


@dataclass(frozen=True)
class ParallelWave:
    """One conflict-free wave of terms sharing a fixed deterministic reduction order."""

    index: int
    terms: tuple[str, ...]
    backend_hint: str
    reduction_order: tuple[str, ...]


@dataclass(frozen=True)
class ParallelPlan:
    """Static dependency DAG, wave schedule, barrier list, and work-span speedup metrics."""

    terms: tuple[TermIO, ...]
    edges: tuple[DependencyEdge, ...]
    waves: tuple[ParallelWave, ...]
    critical_path_cost: float
    total_work: float
    speedup_bound: float
    barriers: tuple[str, ...]


@dataclass(frozen=True)
class ParallelExecutionResult:
    """Outcome of executing a `ParallelPlan` with isolated `ContextVar` regimes."""

    results: dict[str, Any]
    ordered_names: tuple[str, ...]
    wave_snapshots: tuple[tuple[str, ...], ...]
    regimes: dict[str, RegimeSnapshot]


def _classify_backend_hint(wave_terms: Sequence[TermIO]) -> str:
    if any(term.barrier for term in wave_terms):
        return "serial_barrier"
    if len(wave_terms) <= 1:
        return "serial"
    field_count = sum(1 for term in wave_terms if term.kind in _FIELD_TERM_KINDS)
    wave_cost = sum(term.cost for term in wave_terms)
    if field_count > 0 and (len(wave_terms) >= 4 or wave_cost >= 16.0):
        return "mpi_openmp" if field_count < len(wave_terms) else "mpi"
    return "openmp"


def analyze_term_dependencies(terms: Sequence[TermIO]) -> ParallelPlan:
    """Analyze RAW, WAR, WAW, and BARRIER edges for an ordered sequence of `TermIO` records."""
    term_tuple = tuple(terms)
    if not term_tuple:
        return ParallelPlan(
            terms=(),
            edges=(),
            waves=(),
            critical_path_cost=0.0,
            total_work=0.0,
            speedup_bound=1.0,
            barriers=(),
        )

    term_by_name: dict[str, TermIO] = {}
    program_index: dict[str, int] = {}
    for idx, term in enumerate(term_tuple):
        if term.name in term_by_name:
            raise ValueError(f"duplicate term name {term.name!r} in dependency analysis")
        term_by_name[term.name] = term
        program_index[term.name] = idx

    edge_resources: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    last_writer: dict[str, str] = {}
    readers_since_write: dict[str, list[str]] = defaultdict(list)

    barriers: list[str] = []
    active_barrier: str | None = None
    since_barrier: list[str] = []

    for term in term_tuple:
        bend_resources = {f"bend:{b}" for b in term.bends}
        effective_reads = term.reads
        effective_writes = term.writes | bend_resources

        for res in sorted(effective_reads):
            writer = last_writer.get(res)
            if writer is not None and writer != term.name:
                edge_resources[(writer, term.name, "RAW")].add(res)

        for res in sorted(effective_writes):
            writer = last_writer.get(res)
            if writer is not None and writer != term.name:
                edge_resources[(writer, term.name, "WAW")].add(res)
            for reader in readers_since_write.get(res, ()):
                if reader != term.name:
                    edge_resources[(reader, term.name, "WAR")].add(res)

        if term.barrier:
            token = f"barrier:{term.name}"
            if since_barrier:
                for prev in since_barrier:
                    edge_resources[(prev, term.name, "BARRIER")].add(token)
            elif active_barrier is not None:
                edge_resources[(active_barrier, term.name, "BARRIER")].add(token)
            active_barrier = term.name
            since_barrier.clear()
            barriers.append(term.name)
        else:
            if active_barrier is not None:
                edge_resources[(active_barrier, term.name, "BARRIER")].add(
                    f"barrier:{active_barrier}"
                )
            since_barrier.append(term.name)

        for res in effective_writes:
            last_writer[res] = term.name
            readers_since_write[res] = []
        for res in effective_reads:
            readers_since_write[res].append(term.name)

    edges = tuple(
        DependencyEdge(src=src, dst=dst, kind=kind, resources=frozenset(res))
        for (src, dst, kind), res in sorted(
            edge_resources.items(),
            key=lambda item: (
                program_index[item[0][0]],
                program_index[item[0][1]],
                EDGE_KINDS.index(item[0][2]),
            ),
        )
    )

    predecessors: dict[str, set[str]] = {term.name: set() for term in term_tuple}
    successors: dict[str, set[str]] = {term.name: set() for term in term_tuple}
    for edge in edges:
        predecessors[edge.dst].add(edge.src)
        successors[edge.src].add(edge.dst)

    in_degree = {name: len(preds) for name, preds in predecessors.items()}
    ready = deque(sorted((n for n, deg in in_degree.items() if deg == 0), key=program_index.get))
    topo_order: list[str] = []
    while ready:
        current = ready.popleft()
        topo_order.append(current)
        for nxt in sorted(successors[current], key=program_index.get):
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                ready.append(nxt)

    if len(topo_order) != len(term_tuple):
        raise ValueError("dependency graph contains a cycle")

    levels: dict[str, int] = {}
    finish_time: dict[str, float] = {}
    for name in topo_order:
        preds = predecessors[name]
        levels[name] = 0 if not preds else max(levels[p] + 1 for p in preds)
        start = 0.0 if not preds else max(finish_time[p] for p in preds)
        finish_time[name] = start + term_by_name[name].cost

    by_level: dict[int, list[TermIO]] = defaultdict(list)
    for name in topo_order:
        by_level[levels[name]].append(term_by_name[name])

    waves: list[ParallelWave] = []
    for wave_idx in sorted(by_level):
        ordered = sorted(by_level[wave_idx], key=lambda t: t.name)
        names = tuple(t.name for t in ordered)
        waves.append(
            ParallelWave(
                index=wave_idx,
                terms=names,
                backend_hint=_classify_backend_hint(ordered),
                reduction_order=names,
            )
        )

    total_work = sum(term.cost for term in term_tuple)
    critical_path_cost = max(finish_time.values(), default=0.0)
    speedup_bound = (total_work / critical_path_cost) if critical_path_cost > 0.0 else 1.0

    return ParallelPlan(
        terms=term_tuple,
        edges=edges,
        waves=tuple(waves),
        critical_path_cost=critical_path_cost,
        total_work=total_work,
        speedup_bound=speedup_bound,
        barriers=tuple(barriers),
    )


def _arg_value(call: F.Call, key: str) -> Any:
    arg = call.args.get(key)
    return None if arg is None else arg.value


def _as_text(value: Any) -> str | None:
    if isinstance(value, F.Text):
        return value.text
    if isinstance(value, F.Word):
        return value.word
    if isinstance(value, F.Reference):
        return value.name
    if isinstance(value, str):
        return value
    return None


def _as_int(value: Any, default: int = 1) -> int:
    if isinstance(value, F.Count):
        return max(1, int(value.n))
    if isinstance(value, int) and not isinstance(value, bool):
        return max(1, value)
    return default


def _as_switch(value: Any) -> bool:
    if isinstance(value, F.Switch):
        return bool(value.on)
    if isinstance(value, bool):
        return value
    return False


def _field_cost(call: F.Call) -> float:
    nx = _as_int(_arg_value(call, "nx"), 16)
    ny = _as_int(_arg_value(call, "ny"), 16 if "ny" in call.args else 1)
    nz = _as_int(_arg_value(call, "nz"), 1)
    cells = nx * ny * nz
    return round(max(2.0, min(64.0, cells / 64.0)), 4)


def _references_in(value: Any) -> list[str]:
    found: list[str] = []
    if isinstance(value, F.Reference):
        found.append(value.name)
    elif isinstance(value, F.Anchor):
        found.append(value.reference.name)
    elif isinstance(value, F.Build):
        for sub in value.args.values():
            found.extend(_references_in(sub))
    elif isinstance(value, (tuple, list)):
        for sub in value:
            found.extend(_references_in(sub))
    return found


def _unique_name(base: str, used: set[str]) -> str:
    if base not in used:
        used.add(base)
        return base
    counter = 2
    while f"{base}_{counter}" in used:
        counter += 1
    name = f"{base}_{counter}"
    used.add(name)
    return name


def _terms_from_form(form: F.Form) -> list[TermIO]:
    """Extract ordered `TermIO` records from a lowered `.scene` `Form`."""
    watch_label_by_call = {w.call: w.label for w in form.watches}
    stop_watch_labels: set[str] = set()
    for call in form.calls:
        if call.method == "stop_when":
            target = _as_text(_arg_value(call, "watch"))
            if target:
                stop_watch_labels.add(target)

    entity_resource: dict[str, str] = {}
    global_reads: set[str] = set()
    terms: list[TermIO] = []
    used_names: set[str] = set()

    for call in form.calls:
        flag_resource = _GLOBAL_INTERACTION_CALLS.get(call.method)
        if flag_resource is not None and _as_switch(_arg_value(call, "on")):
            global_reads.add(flag_resource)

    for index, call in enumerate(form.calls):
        method = call.method
        if method == "schedule_bend":
            aid = (
                _as_text(_arg_value(call, "assumption_id"))
                or _as_text(_arg_value(call, "assumption"))
                or _as_text(_arg_value(call, "rule"))
                or f"bend_{index}"
            )
            term_name = _unique_name(f"bend:{aid}", used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="bend",
                    reads=frozenset(),
                    writes=frozenset({f"regime:{aid}", "regime:active"}),
                    bends=frozenset({aid}),
                    cost=1.0,
                    barrier=True,
                )
            )
        elif method == "bend":
            aid = (
                _as_text(_arg_value(call, "assumption_id"))
                or _as_text(_arg_value(call, "assumption"))
                or _as_text(_arg_value(call, "rule"))
                or f"bend_{index}"
            )
            term_name = _unique_name(f"bend:{aid}", used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="bend",
                    reads=frozenset(),
                    writes=frozenset({f"regime:{aid}"}),
                    bends=frozenset({aid}),
                    cost=0.5,
                    barrier=False,
                )
            )
        elif method in _BODY_MAKERS:
            raw_name = _as_text(_arg_value(call, "name")) or f"body_{index}"
            resource = f"body:{raw_name}"
            entity_resource[raw_name] = resource
            term_name = _unique_name(raw_name, used_names)
            reads = frozenset({resource} | global_reads)
            terms.append(
                TermIO(
                    name=term_name,
                    kind=method.removeprefix("add_"),
                    reads=reads,
                    writes=frozenset({resource}),
                    cost=1.0,
                    barrier=False,
                )
            )
        elif method in _FIELD_MAKERS:
            raw_name = _as_text(_arg_value(call, "name")) or f"field_{index}"
            resource = f"field:{raw_name}"
            entity_resource[raw_name] = resource
            term_name = _unique_name(raw_name, used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind=method.removeprefix("add_"),
                    reads=frozenset({resource}),
                    writes=frozenset({resource}),
                    cost=_field_cost(call),
                    barrier=False,
                )
            )
        elif method == "add_world_entity":
            raw_name = _as_text(_arg_value(call, "name")) or f"entity_{index}"
            world_name = _as_text(_arg_value(call, "world"))
            ent_res = f"entity:{raw_name}"
            entity_resource[raw_name] = ent_res
            reads: set[str] = {ent_res}
            writes: set[str] = {ent_res}
            if world_name:
                world_res = entity_resource.get(world_name, f"field:{world_name}")
                reads.add(world_res)
                writes.add(world_res)
            term_name = _unique_name(raw_name, used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="world_entity",
                    reads=frozenset(reads),
                    writes=frozenset(writes),
                    cost=1.5,
                    barrier=False,
                )
            )
        elif method in _COUPLING_CALLS:
            raw_name = _as_text(_arg_value(call, "name")) or f"coupling_{index}"
            src_name = _as_text(_arg_value(call, "source")) or _as_text(
                _arg_value(call, "first")
            )
            dst_name = _as_text(_arg_value(call, "target")) or _as_text(
                _arg_value(call, "second")
            )
            mode = (_as_text(_arg_value(call, "mode")) or "two_way").lower()
            reads: set[str] = set()
            writes: set[str] = set()
            if src_name:
                src_res = entity_resource.get(src_name, f"entity:{src_name}")
                reads.add(src_res)
                if mode != "one_way":
                    writes.add(src_res)
            if dst_name:
                dst_res = entity_resource.get(dst_name, f"entity:{dst_name}")
                reads.add(dst_res)
                writes.add(dst_res)
            if not writes:
                writes.add(f"coupling:{raw_name}")
            term_name = _unique_name(f"couple:{raw_name}", used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="coupling",
                    reads=frozenset(reads),
                    writes=frozenset(writes),
                    cost=2.0,
                    barrier=True,
                )
            )
        elif method in _PAIR_LINKS:
            refs: list[str] = []
            for arg in call.args.values():
                refs.extend(_references_in(arg.value))
            if not refs:
                for key in ("first", "second", "body_a", "body_b", "a", "b", "source", "target"):
                    name = _as_text(_arg_value(call, key))
                    if name:
                        refs.append(name)
            pair_resources = {entity_resource.get(r, f"body:{r}") for r in refs}
            raw_name = _as_text(_arg_value(call, "name")) or f"{method}_{index}"
            term_name = _unique_name(f"link:{raw_name}", used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="pair_link",
                    reads=frozenset(pair_resources),
                    writes=frozenset(pair_resources),
                    cost=0.5,
                    barrier=False,
                )
            )
        elif method in _BODY_MODIFIERS:
            refs = []
            for arg in call.args.values():
                refs.extend(_references_in(arg.value))
            if not refs:
                target = _as_text(_arg_value(call, "object_id")) or _as_text(
                    _arg_value(call, "body")
                )
                if target:
                    refs.append(target)
            target_resources = {entity_resource.get(r, f"body:{r}") for r in refs}
            if target_resources:
                term_name = _unique_name(f"{method}:{index}", used_names)
                terms.append(
                    TermIO(
                        name=term_name,
                        kind="modifier",
                        reads=frozenset(target_resources),
                        writes=frozenset(target_resources),
                        cost=0.25,
                        barrier=False,
                    )
                )
        elif method in _PROBE_MAKERS:
            raw_name = _as_text(_arg_value(call, "name")) or f"probe_{index}"
            target_name = _as_text(_arg_value(call, "target"))
            probe_res = f"probe:{raw_name}"
            entity_resource[raw_name] = probe_res
            reads = (
                frozenset({entity_resource.get(target_name, f"entity:{target_name}")})
                if target_name
                else frozenset()
            )
            term_name = _unique_name(raw_name, used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="probe",
                    reads=reads,
                    writes=frozenset({probe_res}),
                    cost=0.5,
                    barrier=False,
                )
            )
        elif method.startswith("watch_"):
            label = watch_label_by_call.get(index, f"watch_{index}")
            refs = []
            for arg in call.args.values():
                refs.extend(_references_in(arg.value))
            reads_set = {entity_resource.get(r, f"entity:{r}") for r in refs}
            is_stop_watch = label in stop_watch_labels
            watch_res = f"event:{label}" if is_stop_watch else f"watch:{label}"
            entity_resource[label] = watch_res
            term_name = _unique_name(f"watch:{label}", used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="watch",
                    reads=frozenset(reads_set),
                    writes=frozenset({watch_res}),
                    cost=0.5,
                    barrier=is_stop_watch,
                )
            )
        elif method == "stop_when":
            label = _as_text(_arg_value(call, "watch")) or f"stop_{index}"
            event_res = entity_resource.get(label, f"event:{label}")
            term_name = _unique_name(f"stop:{label}", used_names)
            terms.append(
                TermIO(
                    name=term_name,
                    kind="stop",
                    reads=frozenset({event_res}),
                    writes=frozenset({"control:stop"}),
                    cost=0.25,
                    barrier=True,
                )
            )

    return terms


def _terms_from_runner(runner: Any) -> list[TermIO]:
    """Extract `TermIO` records from a `WorldRunner`-like object with `.terms` and `.state`."""
    state = getattr(runner, "state", None)
    field_keys = sorted(getattr(state, "fields", {}).keys()) if state is not None else []
    body_keys = sorted(getattr(state, "coords", {}).keys()) if state is not None else []
    all_state = {f"field:{k}" for k in field_keys} | {f"body:{k}" for k in body_keys}
    if not all_state:
        all_state = {"world:state"}

    terms: list[TermIO] = []
    used_names: set[str] = set()
    for idx, term in enumerate(runner.terms):
        raw_name = str(getattr(term, "name", f"term_{idx}"))
        kind = str(getattr(term, "kind", "term"))
        term_name = _unique_name(raw_name, used_names)

        explicit_reads = getattr(term, "reads", None)
        explicit_writes = getattr(term, "writes", None)
        explicit_bends = getattr(term, "bends", ())
        explicit_cost = getattr(term, "cost", None)
        explicit_barrier = getattr(term, "barrier", None)

        if explicit_reads is not None and explicit_writes is not None:
            reads = frozenset(explicit_reads)
            writes = frozenset(explicit_writes)
            cost = 1.0 if explicit_cost is None else float(explicit_cost)
            barrier = bool(explicit_barrier) if explicit_barrier is not None else False
        elif kind == "coupling":
            reads = frozenset(all_state)
            writes = frozenset(all_state)
            cost = 1.5 if explicit_cost is None else float(explicit_cost)
            barrier = True if explicit_barrier is None else bool(explicit_barrier)
        elif kind == "spacetime":
            reads = frozenset({"spacetime:metric"})
            writes = frozenset({"spacetime:metric", "world:geometry"})
            cost = 8.0 if explicit_cost is None else float(explicit_cost)
            barrier = True if explicit_barrier is None else bool(explicit_barrier)
        elif kind in ("field", "field_equation", "fluid_projection"):
            field_key = str(getattr(term, "field_key", raw_name))
            res_set = {f"field:{field_key}"}
            for bkey in getattr(term, "body_keys", {}).values():
                res_set.add(f"body:{bkey}")
            reads = frozenset(res_set)
            writes = frozenset(res_set)
            cost = 4.0 if explicit_cost is None else float(explicit_cost)
            barrier = False if explicit_barrier is None else bool(explicit_barrier)
        else:
            res = f"{kind}:{raw_name}"
            reads = frozenset({res})
            writes = frozenset({res})
            cost = 1.5 if explicit_cost is None else float(explicit_cost)
            barrier = False if explicit_barrier is None else bool(explicit_barrier)

        terms.append(
            TermIO(
                name=term_name,
                kind=kind,
                reads=reads,
                writes=writes,
                bends=frozenset(explicit_bends),
                cost=cost,
                barrier=barrier,
            )
        )
    return terms


def analyze_scene_parallelism(
    source_or_form: str | F.Form | Sequence[TermIO] | Any,
    *,
    file: str = "<inline>.scene",
) -> ParallelPlan:
    """Analyze parallelism for `.scene` source text, a lowered `Form`, a `WorldRunner`, or `TermIO` items."""
    if isinstance(source_or_form, str):
        from simulation.language import pipeline

        checked = pipeline.check(source_or_form, file=file)
        if checked.errors or checked.form is None:
            detail = pipeline.report_text(checked) if checked.errors else checked.lowering
            raise ValueError(f"cannot analyze {file}: {detail}")
        return analyze_term_dependencies(_terms_from_form(checked.form))
    if isinstance(source_or_form, F.Form):
        return analyze_term_dependencies(_terms_from_form(source_or_form))
    if hasattr(source_or_form, "terms") and hasattr(source_or_form, "state"):
        return analyze_term_dependencies(_terms_from_runner(source_or_form))
    if isinstance(source_or_form, Sequence):
        return analyze_term_dependencies(source_or_form)
    raise TypeError(
        "analyze_scene_parallelism expects .scene text, a lowered Form, a WorldRunner, "
        f"or a sequence of TermIO, got {type(source_or_form).__name__}"
    )


def execute_parallel_plan(
    plan: ParallelPlan,
    runners: Mapping[str, Callable[[], Any]],
    *,
    base_snapshot: RegimeSnapshot | None = None,
) -> ParallelExecutionResult:
    """Execute each wave of `plan` deterministically inside isolated `ContextVar` regimes.

    Every term runs in a fresh `contextvars.copy_context()` seeded with `base_snapshot` (defaulting
    to the caller's current `snapshot_regime()`), so lifted or bent regimes inside one term never
    leak to sibling terms, subsequent waves, or the caller. Results are committed in each wave's
    fixed `reduction_order`.
    """
    effective_base = snapshot_regime() if base_snapshot is None else base_snapshot
    if not isinstance(effective_base, RegimeSnapshot):
        raise TypeError(
            f"base_snapshot must be a RegimeSnapshot or None, got {base_snapshot!r} (A0.49)"
        )

    results: dict[str, Any] = {}
    ordered_names: list[str] = []
    wave_snapshots: list[tuple[str, ...]] = []
    regimes: dict[str, RegimeSnapshot] = {}

    for wave in plan.waves:
        wave_entries: list[tuple[str, Any, RegimeSnapshot]] = []
        for term_name in wave.reduction_order:
            if term_name not in runners:
                raise KeyError(f"missing runner callable for term {term_name!r}")
            fn = runners[term_name]
            ctx = contextvars.copy_context()

            def _run_isolated(callable_fn: Callable[[], Any] = fn) -> tuple[Any, RegimeSnapshot]:
                restore_regime(effective_base)
                value = callable_fn()
                return value, snapshot_regime()

            value, final_regime = ctx.run(_run_isolated)
            wave_entries.append((term_name, value, final_regime))

        for term_name, value, final_regime in wave_entries:
            results[term_name] = value
            ordered_names.append(term_name)
            regimes[term_name] = final_regime
        wave_snapshots.append(wave.reduction_order)

    return ParallelExecutionResult(
        results=results,
        ordered_names=tuple(ordered_names),
        wave_snapshots=tuple(wave_snapshots),
        regimes=regimes,
    )
