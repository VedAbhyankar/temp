"""Pure-Python ISO C99 (+ optional OpenMP) standalone code generator for 3D/4D XPBD meshes.

Generates zero-dependency ISO C99 (`-O3 -std=c99`, OpenMP-ready when compiled with `-fopenmp`
or macOS `clang -Xpreprocessor -fopenmp ... -lomp`) using greedy graph-colored constraint batches
so every `#pragma omp parallel for` loop is 100% race-free with zero atomics and matches pure
Python `simulation/solvers/mesh_dynamics.py` to `< 1e-12`.

Zero `.c`/`.h` files and zero `ctypes` exist anywhere inside core packages (`A0.49`).
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import tempfile
import time
from typing import Any, Sequence

from simulation.solvers.mesh_dynamics import ClothMesh3D, Mesh4D, TetMesh3D


@dataclass(frozen=True)
class EmittedMeshC:
    """Standalone ISO C99 source text and run metadata for a 3D/4D XPBD mesh."""

    kind: str
    n_verts: int
    n_edges: int
    steps: int
    dt: float
    substeps: int
    iterations: int
    openmp: bool
    source_code: str


def _omp_pragma(openmp: bool) -> str:
    if not openmp:
        return ""
    return "#ifdef _OPENMP\n#pragma omp parallel for schedule(static)\n#endif\n"


def _arr_f64(name: str, values: Sequence[float]) -> str:
    if not values:
        return f"static const double {name}[1] = {{0.0}};\n"
    rows = []
    for k in range(0, len(values), 8):
        rows.append("  " + ", ".join(f"{float(v):.17g}" for v in values[k : k + 8]))
    return f"static const double {name}[{len(values)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def _arr_i32(name: str, values: Sequence[int]) -> str:
    if not values:
        return f"static const int {name}[1] = {{0}};\n"
    rows = []
    for k in range(0, len(values), 16):
        rows.append("  " + ", ".join(str(int(v)) for v in values[k : k + 16]))
    return f"static const int {name}[{len(values)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def _flatten_colors(colors: Sequence[Sequence[int]]) -> tuple[list[int], list[int]]:
    offsets = [0]
    order: list[int] = []
    for batch in colors:
        order.extend(int(i) for i in batch)
        offsets.append(len(order))
    return offsets, order


def emit_cloth_c(
    mesh: ClothMesh3D,
    steps: int,
    dt: float,
    *,
    substeps: int = 6,
    iterations: int = 3,
    openmp: bool = False,
) -> EmittedMeshC:
    """Emit standalone ISO C99 (+ optional OpenMP) XPBD cloth kernel matching `ClothMesh3D.step`."""
    n = len(mesh.pos)
    ne = len(mesh.edges)
    nb = len(mesh.bend_edges)
    pos_flat = [c for p in mesh.pos for c in p]
    vel_flat = [c for v in mesh.vel for c in v]
    e_u = [u for u, _, _ in mesh.edges]
    e_v = [v for _, v, _ in mesh.edges]
    e_r = [r for _, _, r in mesh.edges]
    ec_off, ec_ord = _flatten_colors(mesh.edge_colors)

    b_u = [u for u, _, _ in mesh.bend_edges]
    b_v = [v for _, v, _ in mesh.bend_edges]
    b_r = [r for _, _, r in mesh.bend_edges]
    bc_off, bc_ord = _flatten_colors(mesh.bend_colors)

    s_flat = [c for s in mesh.spheres for c in (s.center[0], s.center[1], s.center[2], s.radius)]
    bx_flat = [
        c
        for b in mesh.boxes
        for c in (b.bmin[0], b.bmin[1], b.bmin[2], b.bmax[0], b.bmax[1], b.bmax[2])
    ]
    t_flat = [idx for tri in mesh.triangles for idx in tri]
    nt = len(mesh.triangles)
    use_self = bool(mesh.self_collision and mesh.thickness > 0.0 and nt > 0)
    omp = _omp_pragma(openmp)
    has_floor = 1 if mesh.floor_y is not None else 0
    floor_y = float(mesh.floor_y) if mesh.floor_y is not None else 0.0
    self_decls = ""
    self_alloc = ""
    self_call = ""
    self_free = ""
    if use_self:
        self_decls = f"""
#define NT {nt}
static const double SELF_TH = {float(mesh.thickness):.17g};
static const double SELF_FRIC = {float(mesh.self_friction):.17g};
{_arr_i32("TRIS", t_flat)}

typedef struct {{
  double bmin[3];
  double bmax[3];
  int left;
  int right;
  int start;
  int count;
}} SelfBVHNode;

typedef struct {{
  int node;
  int start;
  int end;
}} BuildTask;

static double clamp_d(double v, double lo, double hi) {{
  return v < lo ? lo : (v > hi ? hi : v);
}}

static void sort_ints(int *arr, int n) {{
  for (int i = 1; i < n; ++i) {{
    int key = arr[i];
    int j = i - 1;
    while (j >= 0 && arr[j] > key) {{
      arr[j + 1] = arr[j];
      --j;
    }}
    arr[j + 1] = key;
  }}
}}

static void sort_by_axis(int *order, int start, int end, const double *ctr, int axis) {{
  /* Iterative quicksort / insertion sort by centroid axis */
  int stack[128];
  int sp = 0;
  stack[sp++] = start;
  stack[sp++] = end;
  while (sp > 0) {{
    int hi = stack[--sp];
    int lo = stack[--sp];
    if (hi - lo <= 16) {{
      for (int i = lo + 1; i < hi; ++i) {{
        int key = order[i];
        double kc = ctr[3 * key + axis];
        int j = i - 1;
        while (j >= lo && ctr[3 * order[j] + axis] > kc) {{
          order[j + 1] = order[j];
          --j;
        }}
        order[j + 1] = key;
      }}
      continue;
    }}
    int mid = lo + (hi - lo) / 2;
    double pivot = ctr[3 * order[mid] + axis];
    int i = lo, j = hi - 1;
    while (i <= j) {{
      while (ctr[3 * order[i] + axis] < pivot) ++i;
      while (ctr[3 * order[j] + axis] > pivot) --j;
      if (i <= j) {{
        int tmp = order[i]; order[i] = order[j]; order[j] = tmp;
        ++i; --j;
      }}
    }}
    if (lo < j + 1) {{ stack[sp++] = lo; stack[sp++] = j + 1; }}
    if (i < hi) {{ stack[sp++] = i; stack[sp++] = hi; }}
  }}
}}

static int build_bvh(int n_items, const double *imin, const double *imax, const double *ctr,
                     int *order, SelfBVHNode *nodes, BuildTask *bt_stack) {{
  if (n_items <= 0) return -1;
  for (int i = 0; i < n_items; ++i) order[i] = i;
  int node_cnt = 1;
  int sp = 0;
  bt_stack[sp].node = 0; bt_stack[sp].start = 0; bt_stack[sp].end = n_items; ++sp;
  while (sp > 0) {{
    BuildTask task = bt_stack[--sp];
    int ni = task.node, s = task.start, e = task.end;
    double mnx = 1e300, mny = 1e300, mnz = 1e300;
    double mxx = -1e300, mxy = -1e300, mxz = -1e300;
    for (int k = s; k < e; ++k) {{
      int id = order[k];
      int o = 3 * id;
      if (imin[o] < mnx) mnx = imin[o];
      if (imin[o + 1] < mny) mny = imin[o + 1];
      if (imin[o + 2] < mnz) mnz = imin[o + 2];
      if (imax[o] > mxx) mxx = imax[o];
      if (imax[o + 1] > mxy) mxy = imax[o + 1];
      if (imax[o + 2] > mxz) mxz = imax[o + 2];
    }}
    nodes[ni].bmin[0] = mnx; nodes[ni].bmin[1] = mny; nodes[ni].bmin[2] = mnz;
    nodes[ni].bmax[0] = mxx; nodes[ni].bmax[1] = mxy; nodes[ni].bmax[2] = mxz;
    int cnt = e - s;
    if (cnt <= 4) {{
      nodes[ni].left = -1; nodes[ni].right = -1;
      nodes[ni].start = s; nodes[ni].count = cnt;
      continue;
    }}
    double ex = mxx - mnx, ey = mxy - mny, ez = mxz - mnz;
    int axis = (ex >= ey && ex >= ez) ? 0 : (ey >= ez ? 1 : 2);
    sort_by_axis(order, s, e, ctr, axis);
    int mid = s + cnt / 2;
    int li = node_cnt++;
    int ri = node_cnt++;
    nodes[ni].left = li; nodes[ni].right = ri;
    nodes[ni].start = 0; nodes[ni].count = 0;
    bt_stack[sp].node = ri; bt_stack[sp].start = mid; bt_stack[sp].end = e; ++sp;
    bt_stack[sp].node = li; bt_stack[sp].start = s; bt_stack[sp].end = mid; ++sp;
  }}
  return node_cnt;
}}

static int query_bvh_sphere(const SelfBVHNode *nodes, const int *order,
                            double cx, double cy, double cz, double radius,
                            int *q_stack, int *hits) {{
  double r2 = radius * radius;
  int nh = 0;
  int sp = 0;
  q_stack[sp++] = 0;
  while (sp > 0) {{
    int ni = q_stack[--sp];
    const SelfBVHNode *nd = &nodes[ni];
    double qx = clamp_d(cx, nd->bmin[0], nd->bmax[0]);
    double qy = clamp_d(cy, nd->bmin[1], nd->bmax[1]);
    double qz = clamp_d(cz, nd->bmin[2], nd->bmax[2]);
    double dx = cx - qx, dy = cy - qy, dz = cz - qz;
    if (dx * dx + dy * dy + dz * dz > r2) continue;
    if (nd->count > 0) {{
      for (int k = 0; k < nd->count; ++k) hits[nh++] = order[nd->start + k];
    }} else {{
      if (nd->left >= 0) q_stack[sp++] = nd->left;
      if (nd->right >= 0) q_stack[sp++] = nd->right;
    }}
  }}
  return nh;
}}

static int query_bvh_aabb(const SelfBVHNode *nodes, const int *order,
                          const double *bmin, const double *bmax,
                          int *q_stack, int *hits) {{
  int nh = 0;
  int sp = 0;
  q_stack[sp++] = 0;
  while (sp > 0) {{
    int ni = q_stack[--sp];
    const SelfBVHNode *nd = &nodes[ni];
    if (nd->bmax[0] < bmin[0] || nd->bmin[0] > bmax[0] ||
        nd->bmax[1] < bmin[1] || nd->bmin[1] > bmax[1] ||
        nd->bmax[2] < bmin[2] || nd->bmin[2] > bmax[2]) continue;
    if (nd->count > 0) {{
      for (int k = 0; k < nd->count; ++k) hits[nh++] = order[nd->start + k];
    }} else {{
      if (nd->left >= 0) q_stack[sp++] = nd->left;
      if (nd->right >= 0) q_stack[sp++] = nd->right;
    }}
  }}
  return nh;
}}

static void closest_pt_tri_bary(const double *p, const double *a, const double *b, const double *c,
                                double *cp, double *bu, double *bv, double *bw) {{
  double ab0 = b[0] - a[0], ab1 = b[1] - a[1], ab2 = b[2] - a[2];
  double ac0 = c[0] - a[0], ac1 = c[1] - a[1], ac2 = c[2] - a[2];
  double ap0 = p[0] - a[0], ap1 = p[1] - a[1], ap2 = p[2] - a[2];
  double d1 = ab0 * ap0 + ab1 * ap1 + ab2 * ap2;
  double d2 = ac0 * ap0 + ac1 * ap1 + ac2 * ap2;
  if (d1 <= 0.0 && d2 <= 0.0) {{
    cp[0] = a[0]; cp[1] = a[1]; cp[2] = a[2];
    *bu = 1.0; *bv = 0.0; *bw = 0.0; return;
  }}
  double bp0 = p[0] - b[0], bp1 = p[1] - b[1], bp2 = p[2] - b[2];
  double d3 = ab0 * bp0 + ab1 * bp1 + ab2 * bp2;
  double d4 = ac0 * bp0 + ac1 * bp1 + ac2 * bp2;
  if (d3 >= 0.0 && d4 <= d3) {{
    cp[0] = b[0]; cp[1] = b[1]; cp[2] = b[2];
    *bu = 0.0; *bv = 1.0; *bw = 0.0; return;
  }}
  double vc = d1 * d4 - d3 * d2;
  if (vc <= 0.0 && d1 >= 0.0 && d3 <= 0.0) {{
    double v = fabs(d1 - d3) > 1e-18 ? d1 / (d1 - d3) : 0.0;
    cp[0] = a[0] + v * ab0; cp[1] = a[1] + v * ab1; cp[2] = a[2] + v * ab2;
    *bu = 1.0 - v; *bv = v; *bw = 0.0; return;
  }}
  double cp0 = p[0] - c[0], cp1 = p[1] - c[1], cp2 = p[2] - c[2];
  double d5 = ab0 * cp0 + ab1 * cp1 + ab2 * cp2;
  double d6 = ac0 * cp0 + ac1 * cp1 + ac2 * cp2;
  if (d6 >= 0.0 && d5 <= d6) {{
    cp[0] = c[0]; cp[1] = c[1]; cp[2] = c[2];
    *bu = 0.0; *bv = 0.0; *bw = 1.0; return;
  }}
  double vb = d5 * d2 - d1 * d6;
  if (vb <= 0.0 && d2 >= 0.0 && d6 <= 0.0) {{
    double w = fabs(d2 - d6) > 1e-18 ? d2 / (d2 - d6) : 0.0;
    cp[0] = a[0] + w * ac0; cp[1] = a[1] + w * ac1; cp[2] = a[2] + w * ac2;
    *bu = 1.0 - w; *bv = 0.0; *bw = w; return;
  }}
  double va = d3 * d6 - d5 * d4;
  if (va <= 0.0 && (d4 - d3) >= 0.0 && (d5 - d6) >= 0.0) {{
    double denom = (d4 - d3) + (d5 - d6);
    double w = fabs(denom) > 1e-18 ? (d4 - d3) / denom : 0.0;
    cp[0] = b[0] + w * (c[0] - b[0]);
    cp[1] = b[1] + w * (c[1] - b[1]);
    cp[2] = b[2] + w * (c[2] - b[2]);
    *bu = 0.0; *bv = 1.0 - w; *bw = w; return;
  }}
  double s_sum = va + vb + vc;
  double denom = 1.0 / (s_sum > 1e-18 ? s_sum : 1e-18);
  double v = vb * denom;
  double w = vc * denom;
  double u = 1.0 - v - w;
  cp[0] = a[0] + ab0 * v + ac0 * w;
  cp[1] = a[1] + ab1 * v + ac1 * w;
  cp[2] = a[2] + ab2 * v + ac2 * w;
  *bu = u; *bv = v; *bw = w;
}}

static void closest_pts_segments(const double *p1, const double *q1,
                                 const double *p2, const double *q2,
                                 double *s_out, double *t_out,
                                 double *c1, double *c2) {{
  double d10 = q1[0] - p1[0], d11 = q1[1] - p1[1], d12 = q1[2] - p1[2];
  double d20 = q2[0] - p2[0], d21 = q2[1] - p2[1], d22 = q2[2] - p2[2];
  double r0 = p1[0] - p2[0], r1 = p1[1] - p2[1], r2 = p1[2] - p2[2];
  double a = d10 * d10 + d11 * d11 + d12 * d12;
  double e = d20 * d20 + d21 * d21 + d22 * d22;
  double f = d20 * r0 + d21 * r1 + d22 * r2;
  double eps = 1e-18;
  double s = 0.0, t = 0.0;
  if (a <= eps && e <= eps) {{
    s = 0.0; t = 0.0;
  }} else if (a <= eps) {{
    s = 0.0; t = clamp_d(f / e, 0.0, 1.0);
  }} else {{
    double c = d10 * r0 + d11 * r1 + d12 * r2;
    if (e <= eps) {{
      t = 0.0; s = clamp_d(-c / a, 0.0, 1.0);
    }} else {{
      double b = d10 * d20 + d11 * d21 + d12 * d22;
      double denom = a * e - b * b;
      s = (denom != 0.0) ? clamp_d((b * f - c * e) / denom, 0.0, 1.0) : 0.0;
      t = (b * s + f) / e;
      if (t < 0.0) {{
        t = 0.0; s = clamp_d(-c / a, 0.0, 1.0);
      }} else if (t > 1.0) {{
        t = 1.0; s = clamp_d((b - c) / a, 0.0, 1.0);
      }}
    }}
  }}
  c1[0] = p1[0] + d10 * s; c1[1] = p1[1] + d11 * s; c1[2] = p1[2] + d12 * s;
  c2[0] = p2[0] + d20 * t; c2[1] = p2[1] + d21 * t; c2[2] = p2[2] + d22 * t;
  *s_out = s; *t_out = t;
}}

static int resolve_self_collisions(double *pos, double *prev, double *vel, double h,
                                   double *imin, double *imax, double *ctr,
                                   int *order, SelfBVHNode *nodes,
                                   BuildTask *bt_stack, int *q_stack, int *hits) {{
  int contacts = 0;
  const double th = SELF_TH;
  const double q_pad = th * 2.0;
  const double mu = SELF_FRIC;

  /* Dynamic BVH over triangles */
  for (int t = 0; t < NT; ++t) {{
    int a = TRIS[3 * t], b = TRIS[3 * t + 1], c = TRIS[3 * t + 2];
    const double *pa = &pos[3 * a], *pb = &pos[3 * b], *pc = &pos[3 * c];
    int o = 3 * t;
    for (int k = 0; k < 3; ++k) {{
      double mn = pa[k] < pb[k] ? pa[k] : pb[k];
      if (pc[k] < mn) mn = pc[k];
      double mx = pa[k] > pb[k] ? pa[k] : pb[k];
      if (pc[k] > mx) mx = pc[k];
      imin[o + k] = mn; imax[o + k] = mx; ctr[o + k] = (mn + mx) * 0.5;
    }}
  }}
  build_bvh(NT, imin, imax, ctr, order, nodes, bt_stack);

  for (int i = 0; i < NV; ++i) {{
    double wp = INV_M[i];
    double *pi = &pos[3 * i];
    int nh = query_bvh_sphere(nodes, order, pi[0], pi[1], pi[2], q_pad, q_stack, hits);
    sort_ints(hits, nh);
    for (int hi = 0; hi < nh; ++hi) {{
      int ti = hits[hi];
      int a = TRIS[3 * ti], b = TRIS[3 * ti + 1], c = TRIS[3 * ti + 2];
      if (i == a || i == b || i == c) continue;
      double wa = INV_M[a], wb = INV_M[b], wc = INV_M[c];
      if (wp == 0.0 && wa == 0.0 && wb == 0.0 && wc == 0.0) continue;
      double *pa = &pos[3 * a], *pb = &pos[3 * b], *pc = &pos[3 * c];
      double cp[3], u, vb_c, wb_c;
      closest_pt_tri_bary(pi, pa, pb, pc, cp, &u, &vb_c, &wb_c);
      double dx = pi[0] - cp[0], dy = pi[1] - cp[1], dz = pi[2] - cp[2];
      double dist = sqrt(dx * dx + dy * dy + dz * dz);
      if (dist >= th) continue;
      double nx, ny, nz;
      if (dist > 1e-12) {{
        double inv_d = 1.0 / dist;
        nx = dx * inv_d; ny = dy * inv_d; nz = dz * inv_d;
      }} else {{
        double e10 = pb[0] - pa[0], e11 = pb[1] - pa[1], e12 = pb[2] - pa[2];
        double e20 = pc[0] - pa[0], e21 = pc[1] - pa[1], e22 = pc[2] - pa[2];
        double f0 = e11 * e22 - e12 * e21;
        double f1 = e12 * e20 - e10 * e22;
        double f2 = e10 * e21 - e11 * e20;
        double fl = sqrt(f0 * f0 + f1 * f1 + f2 * f2);
        if (fl > 1e-12) {{ nx = f0 / fl; ny = f1 / fl; nz = f2 / fl; }}
        else {{ nx = 0.0; ny = 1.0; nz = 0.0; }}
      }}
      double denom = wp + wa * u * u + wb * vb_c * vb_c + wc * wb_c * wb_c;
      if (denom <= 1e-18) continue;
      double pen = th - dist;
      double s_corr = pen / denom;
      if (wp > 0.0) {{
        pi[0] += wp * s_corr * nx; pi[1] += wp * s_corr * ny; pi[2] += wp * s_corr * nz;
      }}
      if (wa > 0.0) {{
        pa[0] -= wa * u * s_corr * nx; pa[1] -= wa * u * s_corr * ny; pa[2] -= wa * u * s_corr * nz;
      }}
      if (wb > 0.0) {{
        pb[0] -= wb * vb_c * s_corr * nx; pb[1] -= wb * vb_c * s_corr * ny; pb[2] -= wb * vb_c * s_corr * nz;
      }}
      if (wc > 0.0) {{
        pc[0] -= wc * wb_c * s_corr * nx; pc[1] -= wc * wb_c * s_corr * ny; pc[2] -= wc * wb_c * s_corr * nz;
      }}
      double *va = &vel[3 * a], *vb = &vel[3 * b], *vc = &vel[3 * c], *vi = &vel[3 * i];
      double vrx = vi[0] - (u * va[0] + vb_c * vb[0] + wb_c * vc[0]);
      double vry = vi[1] - (u * va[1] + vb_c * vb[1] + wb_c * vc[1]);
      double vrz = vi[2] - (u * va[2] + vb_c * vb[2] + wb_c * vc[2]);
      double vn = vrx * nx + vry * ny + vrz * nz;
      if (vn < 0.0) {{
        double vtx = vrx - vn * nx, vty = vry - vn * ny, vtz = vrz - vn * nz;
        double vt_len = sqrt(vtx * vtx + vty * vty + vtz * vtz);
        double jn = (-vn) / denom;
        double dvx = jn * nx, dvy = jn * ny, dvz = jn * nz;
        if (vt_len > 1e-12 && mu > 0.0) {{
          double jt_max = mu * jn;
          double jt_req = vt_len / denom;
          double jt = jt_max < jt_req ? jt_max : jt_req;
          double inv_vt = 1.0 / vt_len;
          dvx -= jt * vtx * inv_vt;
          dvy -= jt * vty * inv_vt;
          dvz -= jt * vtz * inv_vt;
        }}
        if (wp > 0.0) {{
          vi[0] += wp * dvx; vi[1] += wp * dvy; vi[2] += wp * dvz;
          prev[3 * i] = pi[0] - vi[0] * h;
          prev[3 * i + 1] = pi[1] - vi[1] * h;
          prev[3 * i + 2] = pi[2] - vi[2] * h;
        }}
        if (wa > 0.0) {{
          va[0] -= wa * u * dvx; va[1] -= wa * u * dvy; va[2] -= wa * u * dvz;
          prev[3 * a] = pa[0] - va[0] * h;
          prev[3 * a + 1] = pa[1] - va[1] * h;
          prev[3 * a + 2] = pa[2] - va[2] * h;
        }}
        if (wb > 0.0) {{
          vb[0] -= wb * vb_c * dvx; vb[1] -= wb * vb_c * dvy; vb[2] -= wb * vb_c * dvz;
          prev[3 * b] = pb[0] - vb[0] * h;
          prev[3 * b + 1] = pb[1] - vb[1] * h;
          prev[3 * b + 2] = pb[2] - vb[2] * h;
        }}
        if (wc > 0.0) {{
          vc[0] -= wc * wb_c * dvx; vc[1] -= wc * wb_c * dvy; vc[2] -= wc * wb_c * dvz;
          prev[3 * c] = pc[0] - vc[0] * h;
          prev[3 * c + 1] = pc[1] - vc[1] * h;
          prev[3 * c + 2] = pc[2] - vc[2] * h;
        }}
      }}
      ++contacts;
    }}
  }}

  /* Dynamic BVH over edges */
  for (int e = 0; e < NE; ++e) {{
    int u_i = E_U[e], v_i = E_V[e];
    const double *pu = &pos[3 * u_i], *pv = &pos[3 * v_i];
    int o = 3 * e;
    for (int k = 0; k < 3; ++k) {{
      double mn = pu[k] < pv[k] ? pu[k] : pv[k];
      double mx = pu[k] > pv[k] ? pu[k] : pv[k];
      imin[o + k] = mn; imax[o + k] = mx; ctr[o + k] = (mn + mx) * 0.5;
    }}
  }}
  build_bvh(NE, imin, imax, ctr, order, nodes, bt_stack);

  for (int e1 = 0; e1 < NE; ++e1) {{
    int i0 = E_U[e1], i1 = E_V[e1];
    double *p0 = &pos[3 * i0], *p1 = &pos[3 * i1];
    double qbmin[3], qbmax[3];
    for (int k = 0; k < 3; ++k) {{
      qbmin[k] = (p0[k] < p1[k] ? p0[k] : p1[k]) - q_pad;
      qbmax[k] = (p0[k] > p1[k] ? p0[k] : p1[k]) + q_pad;
    }}
    int nh = query_bvh_aabb(nodes, order, qbmin, qbmax, q_stack, hits);
    sort_ints(hits, nh);
    double w0 = INV_M[i0], w1 = INV_M[i1];
    for (int hi = 0; hi < nh; ++hi) {{
      int e2 = hits[hi];
      if (e2 <= e1) continue;
      int j0 = E_U[e2], j1 = E_V[e2];
      if (i0 == j0 || i0 == j1 || i1 == j0 || i1 == j1) continue;
      double w2 = INV_M[j0], w3 = INV_M[j1];
      if (w0 == 0.0 && w1 == 0.0 && w2 == 0.0 && w3 == 0.0) continue;
      double *q0 = &pos[3 * j0], *q1 = &pos[3 * j1];
      double s_p, t_p, c1[3], c2[3];
      closest_pts_segments(p0, p1, q0, q1, &s_p, &t_p, c1, c2);
      double dx = c1[0] - c2[0], dy = c1[1] - c2[1], dz = c1[2] - c2[2];
      double dist = sqrt(dx * dx + dy * dy + dz * dz);
      if (dist >= th) continue;
      double nx, ny, nz;
      if (dist > 1e-12) {{
        double inv_d = 1.0 / dist;
        nx = dx * inv_d; ny = dy * inv_d; nz = dz * inv_d;
      }} else {{
        double a0 = p1[0] - p0[0], a1 = p1[1] - p0[1], a2 = p1[2] - p0[2];
        double b0 = q1[0] - q0[0], b1 = q1[1] - q0[1], b2 = q1[2] - q0[2];
        double cr0 = a1 * b2 - a2 * b1;
        double cr1 = a2 * b0 - a0 * b2;
        double cr2 = a0 * b1 - a1 * b0;
        double cl = sqrt(cr0 * cr0 + cr1 * cr1 + cr2 * cr2);
        if (cl > 1e-12) {{ nx = cr0 / cl; ny = cr1 / cl; nz = cr2 / cl; }}
        else {{ nx = 0.0; ny = 1.0; nz = 0.0; }}
      }}
      double ms0 = 1.0 - s_p, mt0 = 1.0 - t_p;
      double denom = w0 * ms0 * ms0 + w1 * s_p * s_p + w2 * mt0 * mt0 + w3 * t_p * t_p;
      if (denom <= 1e-18) continue;
      double pen = th - dist;
      double s_corr = pen / denom;
      if (w0 > 0.0) {{
        p0[0] += w0 * ms0 * s_corr * nx; p0[1] += w0 * ms0 * s_corr * ny; p0[2] += w0 * ms0 * s_corr * nz;
      }}
      if (w1 > 0.0) {{
        p1[0] += w1 * s_p * s_corr * nx; p1[1] += w1 * s_p * s_corr * ny; p1[2] += w1 * s_p * s_corr * nz;
      }}
      if (w2 > 0.0) {{
        q0[0] -= w2 * mt0 * s_corr * nx; q0[1] -= w2 * mt0 * s_corr * ny; q0[2] -= w2 * mt0 * s_corr * nz;
      }}
      if (w3 > 0.0) {{
        q1[0] -= w3 * t_p * s_corr * nx; q1[1] -= w3 * t_p * s_corr * ny; q1[2] -= w3 * t_p * s_corr * nz;
      }}
      double *v0 = &vel[3 * i0], *v1 = &vel[3 * i1], *v2 = &vel[3 * j0], *v3 = &vel[3 * j1];
      double vrx = (ms0 * v0[0] + s_p * v1[0]) - (mt0 * v2[0] + t_p * v3[0]);
      double vry = (ms0 * v0[1] + s_p * v1[1]) - (mt0 * v2[1] + t_p * v3[1]);
      double vrz = (ms0 * v0[2] + s_p * v1[2]) - (mt0 * v2[2] + t_p * v3[2]);
      double vn = vrx * nx + vry * ny + vrz * nz;
      if (vn < 0.0) {{
        double vtx = vrx - vn * nx, vty = vry - vn * ny, vtz = vrz - vn * nz;
        double vt_len = sqrt(vtx * vtx + vty * vty + vtz * vtz);
        double jn = (-vn) / denom;
        double dvx = jn * nx, dvy = jn * ny, dvz = jn * nz;
        if (vt_len > 1e-12 && mu > 0.0) {{
          double jt_max = mu * jn;
          double jt_req = vt_len / denom;
          double jt = jt_max < jt_req ? jt_max : jt_req;
          double inv_vt = 1.0 / vt_len;
          dvx -= jt * vtx * inv_vt;
          dvy -= jt * vty * inv_vt;
          dvz -= jt * vtz * inv_vt;
        }}
        if (w0 > 0.0) {{
          v0[0] += w0 * ms0 * dvx; v0[1] += w0 * ms0 * dvy; v0[2] += w0 * ms0 * dvz;
          prev[3 * i0] = p0[0] - v0[0] * h;
          prev[3 * i0 + 1] = p0[1] - v0[1] * h;
          prev[3 * i0 + 2] = p0[2] - v0[2] * h;
        }}
        if (w1 > 0.0) {{
          v1[0] += w1 * s_p * dvx; v1[1] += w1 * s_p * dvy; v1[2] += w1 * s_p * dvz;
          prev[3 * i1] = p1[0] - v1[0] * h;
          prev[3 * i1 + 1] = p1[1] - v1[1] * h;
          prev[3 * i1 + 2] = p1[2] - v1[2] * h;
        }}
        if (w2 > 0.0) {{
          v2[0] -= w2 * mt0 * dvx; v2[1] -= w2 * mt0 * dvy; v2[2] -= w2 * mt0 * dvz;
          prev[3 * j0] = q0[0] - v2[0] * h;
          prev[3 * j0 + 1] = q0[1] - v2[1] * h;
          prev[3 * j0 + 2] = q0[2] - v2[2] * h;
        }}
        if (w3 > 0.0) {{
          v3[0] -= w3 * t_p * dvx; v3[1] -= w3 * t_p * dvy; v3[2] -= w3 * t_p * dvz;
          prev[3 * j1] = q1[0] - v3[0] * h;
          prev[3 * j1 + 1] = q1[1] - v3[1] * h;
          prev[3 * j1 + 2] = q1[2] - v3[2] * h;
        }}
      }}
      ++contacts;
    }}
  }}
  return contacts;
}}
"""
        max_items = max(nt, ne, 1)
        self_alloc = f"""  double *sc_imin = (double *)malloc((size_t)(3 * {max_items}) * sizeof(double));
  double *sc_imax = (double *)malloc((size_t)(3 * {max_items}) * sizeof(double));
  double *sc_ctr = (double *)malloc((size_t)(3 * {max_items}) * sizeof(double));
  int *sc_order = (int *)malloc((size_t){max_items} * sizeof(int));
  SelfBVHNode *sc_nodes = (SelfBVHNode *)malloc((size_t)(2 * {max_items} + 4) * sizeof(SelfBVHNode));
  BuildTask *sc_bt = (BuildTask *)malloc((size_t)(2 * {max_items} + 4) * sizeof(BuildTask));
  int *sc_qs = (int *)malloc((size_t)(2 * {max_items} + 4) * sizeof(int));
  int *sc_hits = (int *)malloc((size_t){max_items} * sizeof(int));
  int sc_last = 0;"""
        self_call = (
            "      sc_last = resolve_self_collisions(pos, prev, vel, h, "
            "sc_imin, sc_imax, sc_ctr, sc_order, sc_nodes, sc_bt, sc_qs, sc_hits);"
        )
        self_free = (
            "  free(sc_imin); free(sc_imax); free(sc_ctr); free(sc_order); "
            "free(sc_nodes); free(sc_bt); free(sc_qs); free(sc_hits);"
        )
        self_print = '  printf("SELF_CONTACTS %d\\n", sc_last);\n'
    else:
        self_print = ""

    code = f"""/* Standalone ISO C99 XPBD ClothMesh3D kernel ({n} verts, {ne} edges, {nb} bend edges) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#define NV {n}
#define NE {ne}
#define NB {nb}
#define NEC {len(mesh.edge_colors)}
#define NBC {len(mesh.bend_colors)}
#define NSPHERES {len(mesh.spheres)}
#define NBOXES {len(mesh.boxes)}
#define STEPS {int(steps)}
#define SUBSTEPS {int(substeps)}
#define ITERS {int(iterations)}
#define HAS_FLOOR {has_floor}

static const double DT = {float(dt):.17g};
static const double STIFF = {float(mesh.stiffness):.17g};
static const double BSTIFF = {float(mesh.bend_stiffness):.17g};
static const double DAMP = {float(mesh.damping):.17g};
static const double GX = {float(mesh.gravity[0]):.17g};
static const double GY = {float(mesh.gravity[1]):.17g};
static const double GZ = {float(mesh.gravity[2]):.17g};
static const double RESTIT = {float(mesh.restitution):.17g};
static const double FRIC = {float(mesh.friction):.17g};
static const double FLOOR_Y = {floor_y:.17g};
static const double CRAD = {float(mesh.contact_radius):.17g};

{_arr_f64("INIT_POS", pos_flat)}
{_arr_f64("INIT_VEL", vel_flat)}
{_arr_f64("INV_M", mesh.inv_m)}
{_arr_i32("E_U", e_u)}
{_arr_i32("E_V", e_v)}
{_arr_f64("E_R", e_r)}
{_arr_i32("EC_OFF", ec_off)}
{_arr_i32("EC_ORD", ec_ord)}
{_arr_i32("B_U", b_u)}
{_arr_i32("B_V", b_v)}
{_arr_f64("B_R", b_r)}
{_arr_i32("BC_OFF", bc_off)}
{_arr_i32("BC_ORD", bc_ord)}
{_arr_f64("SPHERES", s_flat)}
{_arr_f64("BOXES", bx_flat)}
{self_decls}
static void apply_contact(int i, double *pos, double *prev, double *vel,
                          double nx, double ny, double nz, double depth, double h) {{
  if (depth <= 0.0 || INV_M[i] == 0.0) return;
  int o = 3 * i;
  pos[o] += nx * depth; pos[o + 1] += ny * depth; pos[o + 2] += nz * depth;
  double vx = vel[o], vy = vel[o + 1], vz = vel[o + 2];
  double vn = vx * nx + vy * ny + vz * nz;
  if (vn < 0.0) {{
    double vtx = vx - vn * nx, vty = vy - vn * ny, vtz = vz - vn * nz;
    double vt_len = sqrt(vtx * vtx + vty * vty + vtz * vtz);
    double new_vn = -RESTIT * vn;
    double jn = (1.0 + RESTIT) * (-vn);
    double max_ft = FRIC * jn;
    double scale = (vt_len <= max_ft || vt_len < 1e-12) ? 0.0 : (vt_len - max_ft) / vt_len;
    vx = new_vn * nx + vtx * scale;
    vy = new_vn * ny + vty * scale;
    vz = new_vn * nz + vtz * scale;
    vel[o] = vx; vel[o + 1] = vy; vel[o + 2] = vz;
    prev[o] = pos[o] - vx * h;
    prev[o + 1] = pos[o + 1] - vy * h;
    prev[o + 2] = pos[o + 2] - vz * h;
  }}
}}

static void solve_dist_batch(int start, int end, const int *ord, const int *eu, const int *ev,
                             const double *er, double *lamb, double alpha, double *pos) {{
  {omp}for (int k = start; k < end; ++k) {{
    int e = ord[k];
    int u = eu[e], v = ev[e];
    double wu = INV_M[u], wv = INV_M[v];
    double wsum = wu + wv;
    if (wsum == 0.0) continue;
    int ou = 3 * u, ov = 3 * v;
    double dx = pos[ov] - pos[ou];
    double dy = pos[ov + 1] - pos[ou + 1];
    double dz = pos[ov + 2] - pos[ou + 2];
    double ln = sqrt(dx * dx + dy * dy + dz * dz);
    if (ln < 1e-12) continue;
    double c = ln - er[e];
    double dl = -(c + alpha * lamb[e]) / (wsum + alpha);
    lamb[e] += dl;
    double inv_ln = dl / ln;
    double sx = dx * inv_ln, sy = dy * inv_ln, sz = dz * inv_ln;
    pos[ou] -= wu * sx; pos[ou + 1] -= wu * sy; pos[ou + 2] -= wu * sz;
    pos[ov] += wv * sx; pos[ov + 1] += wv * sy; pos[ov + 2] += wv * sz;
  }}
}}

int main(int argc, char **argv) {{
  const char *dump_path = NULL;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--dump") == 0 && a + 1 < argc) dump_path = argv[++a];
  }}
  double *pos = (double *)malloc((size_t)(3 * NV) * sizeof(double));
  double *prev = (double *)malloc((size_t)(3 * NV) * sizeof(double));
  double *vel = (double *)malloc((size_t)(3 * NV) * sizeof(double));
  double *lamb_s = (double *)malloc((size_t)(NE > 0 ? NE : 1) * sizeof(double));
  double *lamb_b = (double *)malloc((size_t)(NB > 0 ? NB : 1) * sizeof(double));
{self_alloc}
  memcpy(pos, INIT_POS, (size_t)(3 * NV) * sizeof(double));
  memcpy(prev, INIT_POS, (size_t)(3 * NV) * sizeof(double));
  memcpy(vel, INIT_VEL, (size_t)(3 * NV) * sizeof(double));

  const double h = DT / (double)SUBSTEPS;
  const double alpha_s = 1.0 / (STIFF * h * h);
  const double alpha_b = 1.0 / (BSTIFF * h * h);
  double damp = 1.0 - DAMP * h;
  if (damp < 0.0) damp = 0.0;

  struct timespec t_start, t_end;
  clock_gettime(CLOCK_MONOTONIC, &t_start);

  for (int st = 0; st < STEPS; ++st) {{
    for (int sub = 0; sub < SUBSTEPS; ++sub) {{
      {omp}for (int i = 0; i < NV; ++i) {{
        if (INV_M[i] == 0.0) continue;
        int o = 3 * i;
        prev[o] = pos[o]; prev[o + 1] = pos[o + 1]; prev[o + 2] = pos[o + 2];
        vel[o] = (vel[o] + GX * h) * damp;
        vel[o + 1] = (vel[o + 1] + GY * h) * damp;
        vel[o + 2] = (vel[o + 2] + GZ * h) * damp;
        pos[o] += vel[o] * h;
        pos[o + 1] += vel[o + 1] * h;
        pos[o + 2] += vel[o + 2] * h;
      }}
      if (NE > 0) memset(lamb_s, 0, (size_t)NE * sizeof(double));
      if (NB > 0) memset(lamb_b, 0, (size_t)NB * sizeof(double));
      for (int it = 0; it < ITERS; ++it) {{
        for (int c = 0; c < NEC; ++c) {{
          solve_dist_batch(EC_OFF[c], EC_OFF[c + 1], EC_ORD, E_U, E_V, E_R, lamb_s, alpha_s, pos);
        }}
        for (int c = 0; c < NBC; ++c) {{
          solve_dist_batch(BC_OFF[c], BC_OFF[c + 1], BC_ORD, B_U, B_V, B_R, lamb_b, alpha_b, pos);
        }}
      }}
      {omp}for (int i = 0; i < NV; ++i) {{
        if (INV_M[i] == 0.0) continue;
        int o = 3 * i;
        vel[o] = (pos[o] - prev[o]) / h;
        vel[o + 1] = (pos[o + 1] - prev[o + 1]) / h;
        vel[o + 2] = (pos[o + 2] - prev[o + 2]) / h;
      }}
      {omp}for (int i = 0; i < NV; ++i) {{
        if (INV_M[i] == 0.0) continue;
        int o = 3 * i;
        if (HAS_FLOOR && pos[o + 1] < FLOOR_Y + CRAD) {{
          apply_contact(i, pos, prev, vel, 0.0, 1.0, 0.0, (FLOOR_Y + CRAD) - pos[o + 1], h);
        }}
        for (int s = 0; s < NSPHERES; ++s) {{
          double sx = SPHERES[4 * s], sy = SPHERES[4 * s + 1], sz = SPHERES[4 * s + 2], sr = SPHERES[4 * s + 3];
          double dx = pos[o] - sx, dy = pos[o + 1] - sy, dz = pos[o + 2] - sz;
          double d = sqrt(dx * dx + dy * dy + dz * dz);
          double reff = sr + CRAD;
          if (d < reff) {{
            double nx = (d > 1e-12) ? dx / d : 0.0;
            double ny = (d > 1e-12) ? dy / d : 1.0;
            double nz = (d > 1e-12) ? dz / d : 0.0;
            apply_contact(i, pos, prev, vel, nx, ny, nz, reff - d, h);
          }}
        }}
        for (int b = 0; b < NBOXES; ++b) {{
          double x0 = BOXES[6 * b] - CRAD, y0 = BOXES[6 * b + 1] - CRAD, z0 = BOXES[6 * b + 2] - CRAD;
          double x1 = BOXES[6 * b + 3] + CRAD, y1 = BOXES[6 * b + 4] + CRAD, z1 = BOXES[6 * b + 5] + CRAD;
          if (pos[o] >= x0 && pos[o] <= x1 && pos[o + 1] >= y0 && pos[o + 1] <= y1 && pos[o + 2] >= z0 && pos[o + 2] <= z1) {{
            double best = pos[o] - x0, nx = -1.0, ny = 0.0, nz = 0.0;
            double d = x1 - pos[o]; if (d < best) {{ best = d; nx = 1.0; ny = 0.0; nz = 0.0; }}
            d = pos[o + 1] - y0; if (d < best) {{ best = d; nx = 0.0; ny = -1.0; nz = 0.0; }}
            d = y1 - pos[o + 1]; if (d < best) {{ best = d; nx = 0.0; ny = 1.0; nz = 0.0; }}
            d = pos[o + 2] - z0; if (d < best) {{ best = d; nx = 0.0; ny = 0.0; nz = -1.0; }}
            d = z1 - pos[o + 2]; if (d < best) {{ best = d; nx = 0.0; ny = 0.0; nz = 1.0; }}
            apply_contact(i, pos, prev, vel, nx, ny, nz, best, h);
          }}
        }}
      }}
{self_call}
    }}
  }}

  clock_gettime(CLOCK_MONOTONIC, &t_end);
  double kernel_s = (t_end.tv_sec - t_start.tv_sec) + (t_end.tv_nsec - t_start.tv_nsec) * 1e-9;

  if (dump_path) {{
    FILE *f = fopen(dump_path, "wb");
    if (f) {{
      fwrite(pos, sizeof(double), (size_t)(3 * NV), f);
      fwrite(vel, sizeof(double), (size_t)(3 * NV), f);
      fclose(f);
    }}
  }}
  double psum = 0.0;
  for (int i = 0; i < 3 * NV; ++i) psum += pos[i];
  printf("MESH_C99 kind=cloth3d nv=%d ne=%d steps=%d kernel_s=%.9f checksum=%.15g\\n", NV, NE, STEPS, kernel_s, psum);
{self_print}  free(pos); free(prev); free(vel); free(lamb_s); free(lamb_b);
{self_free}
  return 0;
}}
"""
    return EmittedMeshC("cloth3d", n, ne, int(steps), float(dt), int(substeps), int(iterations), openmp, code)


def emit_tet_c(
    mesh: TetMesh3D,
    steps: int,
    dt: float,
    *,
    substeps: int = 8,
    iterations: int = 3,
    openmp: bool = False,
) -> EmittedMeshC:
    """Emit standalone ISO C99 (+ optional OpenMP) XPBD tetrahedral soft-body kernel."""
    n = len(mesh.pos)
    ne = len(mesh.edges)
    nt = len(mesh.tets)
    pos_flat = [c for p in mesh.pos for c in p]
    vel_flat = [c for v in mesh.vel for c in v]
    e_u = [u for u, _, _ in mesh.edges]
    e_v = [v for _, v, _ in mesh.edges]
    e_r = [r for _, _, r in mesh.edges]
    ec_off, ec_ord = _flatten_colors(mesh.edge_colors)

    t_flat = [idx for t in mesh.tets for idx in t]
    tc_off, tc_ord = _flatten_colors(mesh.tet_colors)
    omp = _omp_pragma(openmp)
    has_floor = 1 if mesh.floor_y is not None else 0
    floor_y = float(mesh.floor_y) if mesh.floor_y is not None else 0.0

    code = f"""/* Standalone ISO C99 XPBD TetMesh3D kernel ({n} verts, {ne} edges, {nt} tets) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#define NV {n}
#define NE {ne}
#define NT {nt}
#define NEC {len(mesh.edge_colors)}
#define NTC {len(mesh.tet_colors)}
#define STEPS {int(steps)}
#define SUBSTEPS {int(substeps)}
#define ITERS {int(iterations)}
#define HAS_FLOOR {has_floor}

static const double DT = {float(dt):.17g};
static const double STIFF = {float(mesh.stiffness):.17g};
static const double VSTIFF = {float(mesh.volume_stiffness):.17g};
static const double DAMP = {float(mesh.damping):.17g};
static const double GX = {float(mesh.gravity[0]):.17g};
static const double GY = {float(mesh.gravity[1]):.17g};
static const double GZ = {float(mesh.gravity[2]):.17g};
static const double RESTIT = {float(mesh.restitution):.17g};
static const double FRIC = {float(mesh.friction):.17g};
static const double FLOOR_Y = {floor_y:.17g};
static const double CRAD = {float(mesh.contact_radius):.17g};

{_arr_f64("INIT_POS", pos_flat)}
{_arr_f64("INIT_VEL", vel_flat)}
{_arr_f64("INV_M", mesh.inv_m)}
{_arr_i32("E_U", e_u)}
{_arr_i32("E_V", e_v)}
{_arr_f64("E_R", e_r)}
{_arr_i32("EC_OFF", ec_off)}
{_arr_i32("EC_ORD", ec_ord)}
{_arr_i32("TETS", t_flat)}
{_arr_f64("T_VOL", mesh.rest_volumes)}
{_arr_i32("TC_OFF", tc_off)}
{_arr_i32("TC_ORD", tc_ord)}

int main(int argc, char **argv) {{
  const char *dump_path = NULL;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--dump") == 0 && a + 1 < argc) dump_path = argv[++a];
  }}
  double *pos = (double *)malloc((size_t)(3 * NV) * sizeof(double));
  double *prev = (double *)malloc((size_t)(3 * NV) * sizeof(double));
  double *vel = (double *)malloc((size_t)(3 * NV) * sizeof(double));
  double *lamb_e = (double *)malloc((size_t)(NE > 0 ? NE : 1) * sizeof(double));
  double *lamb_v = (double *)malloc((size_t)(NT > 0 ? NT : 1) * sizeof(double));
  memcpy(pos, INIT_POS, (size_t)(3 * NV) * sizeof(double));
  memcpy(prev, INIT_POS, (size_t)(3 * NV) * sizeof(double));
  memcpy(vel, INIT_VEL, (size_t)(3 * NV) * sizeof(double));

  const double h = DT / (double)SUBSTEPS;
  const double alpha_e = 1.0 / (STIFF * h * h);
  const double alpha_v = 1.0 / (VSTIFF * h * h);
  double damp = 1.0 - DAMP * h;
  if (damp < 0.0) damp = 0.0;
  const double inv6 = 1.0 / 6.0;
  struct timespec t_start, t_end;
  clock_gettime(CLOCK_MONOTONIC, &t_start);

  for (int st = 0; st < STEPS; ++st) {{
    for (int sub = 0; sub < SUBSTEPS; ++sub) {{
      {omp}for (int i = 0; i < NV; ++i) {{
        if (INV_M[i] == 0.0) continue;
        int o = 3 * i;
        prev[o] = pos[o]; prev[o + 1] = pos[o + 1]; prev[o + 2] = pos[o + 2];
        vel[o] = (vel[o] + GX * h) * damp;
        vel[o + 1] = (vel[o + 1] + GY * h) * damp;
        vel[o + 2] = (vel[o + 2] + GZ * h) * damp;
        pos[o] += vel[o] * h; pos[o + 1] += vel[o + 1] * h; pos[o + 2] += vel[o + 2] * h;
      }}
      if (NE > 0) memset(lamb_e, 0, (size_t)NE * sizeof(double));
      if (NT > 0) memset(lamb_v, 0, (size_t)NT * sizeof(double));
      for (int it = 0; it < ITERS; ++it) {{
        for (int c = 0; c < NEC; ++c) {{
          int s = EC_OFF[c], e_end = EC_OFF[c + 1];
          {omp}for (int k = s; k < e_end; ++k) {{
            int e = EC_ORD[k];
            int u = E_U[e], v = E_V[e];
            double wu = INV_M[u], wv = INV_M[v];
            if (wu + wv == 0.0) continue;
            int ou = 3 * u, ov = 3 * v;
            double dx = pos[ov] - pos[ou], dy = pos[ov + 1] - pos[ou + 1], dz = pos[ov + 2] - pos[ou + 2];
            double ln = sqrt(dx * dx + dy * dy + dz * dz);
            if (ln < 1e-12) continue;
            double dl = -((ln - E_R[e]) + alpha_e * lamb_e[e]) / (wu + wv + alpha_e);
            lamb_e[e] += dl;
            double inv_ln = dl / ln;
            pos[ou] -= wu * dx * inv_ln; pos[ou + 1] -= wu * dy * inv_ln; pos[ou + 2] -= wu * dz * inv_ln;
            pos[ov] += wv * dx * inv_ln; pos[ov + 1] += wv * dy * inv_ln; pos[ov + 2] += wv * dz * inv_ln;
          }}
        }}
        for (int c = 0; c < NTC; ++c) {{
          int s = TC_OFF[c], t_end = TC_OFF[c + 1];
          {omp}for (int k = s; k < t_end; ++k) {{
            int t = TC_ORD[k];
            int a = TETS[4 * t], b = TETS[4 * t + 1], ci = TETS[4 * t + 2], d = TETS[4 * t + 3];
            double w0 = INV_M[a], w1 = INV_M[b], w2 = INV_M[ci], w3 = INV_M[d];
            if (w0 + w1 + w2 + w3 == 0.0) continue;
            int o0 = 3 * a, o1 = 3 * b, o2 = 3 * ci, o3 = 3 * d;
            double e1x = pos[o1] - pos[o0], e1y = pos[o1 + 1] - pos[o0 + 1], e1z = pos[o1 + 2] - pos[o0 + 2];
            double e2x = pos[o2] - pos[o0], e2y = pos[o2 + 1] - pos[o0 + 1], e2z = pos[o2 + 2] - pos[o0 + 2];
            double e3x = pos[o3] - pos[o0], e3y = pos[o3 + 1] - pos[o0 + 1], e3z = pos[o3 + 2] - pos[o0 + 2];
            double c23x = e2y * e3z - e2z * e3y, c23y = e2z * e3x - e2x * e3z, c23z = e2x * e3y - e2y * e3x;
            double c31x = e3y * e1z - e3z * e1y, c31y = e3z * e1x - e3x * e1z, c31z = e3x * e1y - e3y * e1x;
            double c12x = e1y * e2z - e1z * e2y, c12y = e1z * e2x - e1x * e2z, c12z = e1x * e2y - e1y * e2x;
            double vol6 = e1x * c23x + e1y * c23y + e1z * c23z;
            double cv = vol6 * inv6 - T_VOL[t];
            double g1x = c23x * inv6, g1y = c23y * inv6, g1z = c23z * inv6;
            double g2x = c31x * inv6, g2y = c31y * inv6, g2z = c31z * inv6;
            double g3x = c12x * inv6, g3y = c12y * inv6, g3z = c12z * inv6;
            double g0x = -(g1x + g2x + g3x), g0y = -(g1y + g2y + g3y), g0z = -(g1z + g2z + g3z);
            double denom = w0 * (g0x * g0x + g0y * g0y + g0z * g0z)
                         + w1 * (g1x * g1x + g1y * g1y + g1z * g1z)
                         + w2 * (g2x * g2x + g2y * g2y + g2z * g2z)
                         + w3 * (g3x * g3x + g3y * g3y + g3z * g3z) + alpha_v;
            if (denom < 1e-18) continue;
            double dl = -(cv + alpha_v * lamb_v[t]) / denom;
            lamb_v[t] += dl;
            pos[o0] += w0 * dl * g0x; pos[o0 + 1] += w0 * dl * g0y; pos[o0 + 2] += w0 * dl * g0z;
            pos[o1] += w1 * dl * g1x; pos[o1 + 1] += w1 * dl * g1y; pos[o1 + 2] += w1 * dl * g1z;
            pos[o2] += w2 * dl * g2x; pos[o2 + 1] += w2 * dl * g2y; pos[o2 + 2] += w2 * dl * g2z;
            pos[o3] += w3 * dl * g3x; pos[o3 + 1] += w3 * dl * g3y; pos[o3 + 2] += w3 * dl * g3z;
          }}
        }}
      }}
      {omp}for (int i = 0; i < NV; ++i) {{
        if (INV_M[i] == 0.0) continue;
        int o = 3 * i;
        vel[o] = (pos[o] - prev[o]) / h;
        vel[o + 1] = (pos[o + 1] - prev[o + 1]) / h;
        vel[o + 2] = (pos[o + 2] - prev[o + 2]) / h;
        if (HAS_FLOOR && pos[o + 1] < FLOOR_Y + CRAD) {{
          pos[o + 1] = FLOOR_Y + CRAD;
          if (vel[o + 1] < 0.0) {{
            double vtx = vel[o], vtz = vel[o + 2];
            double vt_len = sqrt(vtx * vtx + vtz * vtz);
            double new_vn = -RESTIT * vel[o + 1];
            double max_ft = FRIC * (1.0 + RESTIT) * (-vel[o + 1]);
            double scale = (vt_len <= max_ft || vt_len < 1e-12) ? 0.0 : (vt_len - max_ft) / vt_len;
            vel[o] = vtx * scale; vel[o + 1] = new_vn; vel[o + 2] = vtz * scale;
            prev[o] = pos[o] - vel[o] * h;
            prev[o + 1] = pos[o + 1] - vel[o + 1] * h;
            prev[o + 2] = pos[o + 2] - vel[o + 2] * h;
          }}
        }}
      }}
    }}
  }}

  clock_gettime(CLOCK_MONOTONIC, &t_end);
  double kernel_s = (t_end.tv_sec - t_start.tv_sec) + (t_end.tv_nsec - t_start.tv_nsec) * 1e-9;

  if (dump_path) {{
    FILE *f = fopen(dump_path, "wb");
    if (f) {{
      fwrite(pos, sizeof(double), (size_t)(3 * NV), f);
      fwrite(vel, sizeof(double), (size_t)(3 * NV), f);
      fclose(f);
    }}
  }}
  double psum = 0.0;
  for (int i = 0; i < 3 * NV; ++i) psum += pos[i];
  printf("MESH_C99 kind=tet3d nv=%d ne=%d nt=%d steps=%d kernel_s=%.9f checksum=%.15g\\n", NV, NE, NT, STEPS, kernel_s, psum);
  free(pos); free(prev); free(vel); free(lamb_e); free(lamb_v);
  return 0;
}}
"""
    return EmittedMeshC("tet3d", n, ne, int(steps), float(dt), int(substeps), int(iterations), openmp, code)


def emit_mesh4d_c(
    mesh: Mesh4D,
    steps: int,
    dt: float,
    *,
    substeps: int = 6,
    iterations: int = 3,
    openmp: bool = False,
) -> EmittedMeshC:
    """Emit standalone ISO C99 (+ optional OpenMP) 4D XPBD hypercube/simplex kernel."""
    n = len(mesh.pos)
    ne = len(mesh.edges)
    ns = len(mesh.simplices)
    pos_flat = [c for p in mesh.pos for c in p]
    vel_flat = [c for v in mesh.vel for c in v]
    e_u = [u for u, _, _ in mesh.edges]
    e_v = [v for _, v, _ in mesh.edges]
    e_r = [r for _, _, r in mesh.edges]
    ec_off, ec_ord = _flatten_colors(mesh.edge_colors)
    s_flat = [idx for s in mesh.simplices for idx in s]
    omp = _omp_pragma(openmp)
    has_box = 1 if mesh.hyperbox is not None else 0
    bmin = list(mesh.hyperbox[0]) if mesh.hyperbox is not None else [0.0, 0.0, 0.0, 0.0]
    bmax = list(mesh.hyperbox[1]) if mesh.hyperbox is not None else [0.0, 0.0, 0.0, 0.0]

    code = f"""/* Standalone ISO C99 4D XPBD Mesh4D kernel ({n} verts, {ne} edges, {ns} 4-simplices) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#define NV {n}
#define NE {ne}
#define NS {ns}
#define NEC {len(mesh.edge_colors)}
#define STEPS {int(steps)}
#define SUBSTEPS {int(substeps)}
#define ITERS {int(iterations)}
#define HAS_BOX {has_box}

static const double DT = {float(dt):.17g};
static const double STIFF = {float(mesh.stiffness):.17g};
static const double VSTIFF = {float(mesh.volume_stiffness):.17g};
static const double DAMP = {float(mesh.damping):.17g};
static const double OMEGA_XW = {float(mesh.omega_xw):.17g};
static const double OMEGA_YZ = {float(mesh.omega_yz):.17g};
static const double RESTIT = {float(mesh.restitution):.17g};
static const double FRIC = {float(mesh.friction):.17g};

{_arr_f64("GRAV", mesh.gravity)}
{_arr_f64("BMIN", bmin)}
{_arr_f64("BMAX", bmax)}
{_arr_f64("INIT_POS", pos_flat)}
{_arr_f64("INIT_VEL", vel_flat)}
{_arr_f64("INV_M", mesh.inv_m)}
{_arr_i32("E_U", e_u)}
{_arr_i32("E_V", e_v)}
{_arr_f64("E_R", e_r)}
{_arr_i32("EC_OFF", ec_off)}
{_arr_i32("EC_ORD", ec_ord)}
{_arr_i32("SIMP", s_flat)}
{_arr_f64("S_VOL", mesh.rest_volumes)}

static void hodge4(const double *a, const double *b, const double *c, double *d) {{
  d[0] = a[1] * (b[2] * c[3] - b[3] * c[2]) - a[2] * (b[1] * c[3] - b[3] * c[1]) + a[3] * (b[1] * c[2] - b[2] * c[1]);
  d[1] = -(a[0] * (b[2] * c[3] - b[3] * c[2]) - a[2] * (b[0] * c[3] - b[3] * c[0]) + a[3] * (b[0] * c[2] - b[2] * c[0]));
  d[2] = a[0] * (b[1] * c[3] - b[3] * c[1]) - a[1] * (b[0] * c[3] - b[3] * c[0]) + a[3] * (b[0] * c[1] - b[1] * c[0]);
  d[3] = -(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]));
}}

int main(int argc, char **argv) {{
  const char *dump_path = NULL;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--dump") == 0 && a + 1 < argc) dump_path = argv[++a];
  }}
  double *pos = (double *)malloc((size_t)(4 * NV) * sizeof(double));
  double *prev = (double *)malloc((size_t)(4 * NV) * sizeof(double));
  double *vel = (double *)malloc((size_t)(4 * NV) * sizeof(double));
  double *lamb_e = (double *)malloc((size_t)(NE > 0 ? NE : 1) * sizeof(double));
  double *lamb_v = (double *)malloc((size_t)(NS > 0 ? NS : 1) * sizeof(double));
  memcpy(pos, INIT_POS, (size_t)(4 * NV) * sizeof(double));
  memcpy(prev, INIT_POS, (size_t)(4 * NV) * sizeof(double));
  memcpy(vel, INIT_VEL, (size_t)(4 * NV) * sizeof(double));

  const double h = DT / (double)SUBSTEPS;
  const double alpha_e = 1.0 / (STIFF * h * h);
  const double alpha_v = 1.0 / (VSTIFF * h * h);
  double damp = 1.0 - DAMP * h;
  if (damp < 0.0) damp = 0.0;
  const double cxw = cos(OMEGA_XW * h), sxw = sin(OMEGA_XW * h);
  const double cyz = cos(OMEGA_YZ * h), syz = sin(OMEGA_YZ * h);
  const double inv24 = 1.0 / 24.0;
  struct timespec t_start, t_end;
  clock_gettime(CLOCK_MONOTONIC, &t_start);

  for (int st = 0; st < STEPS; ++st) {{
    for (int sub = 0; sub < SUBSTEPS; ++sub) {{
      if (fabs(OMEGA_XW) > 0.0 || fabs(OMEGA_YZ) > 0.0) {{
        double cx = 0.0, cy = 0.0, cz = 0.0, cw = 0.0;
        for (int i = 0; i < NV; ++i) {{
          cx += pos[4 * i]; cy += pos[4 * i + 1]; cz += pos[4 * i + 2]; cw += pos[4 * i + 3];
        }}
        cx /= (double)NV; cy /= (double)NV; cz /= (double)NV; cw /= (double)NV;
        for (int i = 0; i < NV; ++i) {{
          int o = 4 * i;
          double dx = pos[o] - cx, dy = pos[o + 1] - cy, dz = pos[o + 2] - cz, dw = pos[o + 3] - cw;
          pos[o] = cx + (cxw * dx - sxw * dw);
          pos[o + 3] = cw + (sxw * dx + cxw * dw);
          pos[o + 1] = cy + (cyz * dy - syz * dz);
          pos[o + 2] = cz + (syz * dy + cyz * dz);
          double vx = vel[o], vy = vel[o + 1], vz = vel[o + 2], vw = vel[o + 3];
          vel[o] = cxw * vx - sxw * vw;
          vel[o + 3] = sxw * vx + cxw * vw;
          vel[o + 1] = cyz * vy - syz * vz;
          vel[o + 2] = syz * vy + cyz * vz;
        }}
      }}
      {omp}for (int i = 0; i < NV; ++i) {{
        int o = 4 * i;
        for (int a = 0; a < 4; ++a) {{
          prev[o + a] = pos[o + a];
          vel[o + a] = (vel[o + a] + GRAV[a] * h) * damp;
          pos[o + a] += vel[o + a] * h;
        }}
      }}
      if (NE > 0) memset(lamb_e, 0, (size_t)NE * sizeof(double));
      if (NS > 0) memset(lamb_v, 0, (size_t)NS * sizeof(double));
      for (int it = 0; it < ITERS; ++it) {{
        for (int c = 0; c < NEC; ++c) {{
          int s = EC_OFF[c], e_end = EC_OFF[c + 1];
          {omp}for (int k = s; k < e_end; ++k) {{
            int e = EC_ORD[k];
            int u = E_U[e], v = E_V[e];
            double wu = INV_M[u], wv = INV_M[v];
            int ou = 4 * u, ov = 4 * v;
            double d0 = pos[ov] - pos[ou], d1 = pos[ov + 1] - pos[ou + 1];
            double d2 = pos[ov + 2] - pos[ou + 2], d3 = pos[ov + 3] - pos[ou + 3];
            double ln = sqrt(d0 * d0 + d1 * d1 + d2 * d2 + d3 * d3);
            if (ln < 1e-12) continue;
            double dl = -((ln - E_R[e]) + alpha_e * lamb_e[e]) / (wu + wv + alpha_e);
            lamb_e[e] += dl;
            double inv_ln = dl / ln;
            pos[ou] -= wu * d0 * inv_ln; pos[ou + 1] -= wu * d1 * inv_ln;
            pos[ou + 2] -= wu * d2 * inv_ln; pos[ou + 3] -= wu * d3 * inv_ln;
            pos[ov] += wv * d0 * inv_ln; pos[ov + 1] += wv * d1 * inv_ln;
            pos[ov + 2] += wv * d2 * inv_ln; pos[ov + 3] += wv * d3 * inv_ln;
          }}
        }}
        for (int s = 0; s < NS; ++s) {{
          int idx[5];
          for (int k = 0; k < 5; ++k) idx[k] = SIMP[5 * s + k];
          int o0 = 4 * idx[0];
          double e1[4], e2[4], e3[4], e4[4];
          for (int k = 0; k < 4; ++k) {{
            e1[k] = pos[4 * idx[1] + k] - pos[o0 + k];
            e2[k] = pos[4 * idx[2] + k] - pos[o0 + k];
            e3[k] = pos[4 * idx[3] + k] - pos[o0 + k];
            e4[k] = pos[4 * idx[4] + k] - pos[o0 + k];
          }}
          double h1[4], h2[4], h3[4], h4[4];
          hodge4(e2, e3, e4, h1);
          hodge4(e3, e4, e1, h2);
          hodge4(e4, e1, e2, h3);
          hodge4(e1, e2, e3, h4);
          double vol = (e1[0] * h1[0] + e1[1] * h1[1] + e1[2] * h1[2] + e1[3] * h1[3]) * inv24;
          double cv = vol - S_VOL[s];
          double g[5][4];
          for (int k = 0; k < 4; ++k) {{
            g[1][k] = h1[k] * inv24;
            g[2][k] = -h2[k] * inv24;
            g[3][k] = h3[k] * inv24;
            g[4][k] = -h4[k] * inv24;
            g[0][k] = -(g[1][k] + g[2][k] + g[3][k] + g[4][k]);
          }}
          double denom = alpha_v;
          for (int m = 0; m < 5; ++m) {{
            double n2 = g[m][0] * g[m][0] + g[m][1] * g[m][1] + g[m][2] * g[m][2] + g[m][3] * g[m][3];
            denom += INV_M[idx[m]] * n2;
          }}
          if (denom < 1e-18) continue;
          double dl = -(cv + alpha_v * lamb_v[s]) / denom;
          lamb_v[s] += dl;
          for (int m = 0; m < 5; ++m) {{
            int om = 4 * idx[m];
            double w = INV_M[idx[m]];
            for (int k = 0; k < 4; ++k) pos[om + k] += w * dl * g[m][k];
          }}
        }}
      }}
      for (int i = 0; i < NV; ++i) {{
        int o = 4 * i;
        for (int a = 0; a < 4; ++a) vel[o + a] = (pos[o + a] - prev[o + a]) / h;
        if (HAS_BOX) {{
          for (int axis = 0; axis < 4; ++axis) {{
            double depth = 0.0, sgn = 0.0;
            if (pos[o + axis] < BMIN[axis]) {{ depth = BMIN[axis] - pos[o + axis]; sgn = 1.0; }}
            else if (pos[o + axis] > BMAX[axis]) {{ depth = pos[o + axis] - BMAX[axis]; sgn = -1.0; }}
            if (depth > 0.0) {{
              pos[o + axis] += sgn * depth;
              double vn = vel[o + axis] * sgn;
              if (vn < 0.0) {{
                double vt[4], vt2 = 0.0;
                for (int k = 0; k < 4; ++k) {{
                  vt[k] = vel[o + k] - (k == axis ? vn * sgn : 0.0);
                  vt2 += vt[k] * vt[k];
                }}
                double vt_len = sqrt(vt2);
                double new_vn = -RESTIT * vn;
                double max_ft = FRIC * (1.0 + RESTIT) * (-vn);
                double scale = (vt_len <= max_ft || vt_len < 1e-12) ? 0.0 : (vt_len - max_ft) / vt_len;
                for (int k = 0; k < 4; ++k) {{
                  vel[o + k] = (k == axis ? new_vn * sgn : 0.0) + vt[k] * scale;
                  prev[o + k] = pos[o + k] - vel[o + k] * h;
                }}
              }}
            }}
          }}
        }}
      }}
    }}
  }}

  clock_gettime(CLOCK_MONOTONIC, &t_end);
  double kernel_s = (t_end.tv_sec - t_start.tv_sec) + (t_end.tv_nsec - t_start.tv_nsec) * 1e-9;

  if (dump_path) {{
    FILE *f = fopen(dump_path, "wb");
    if (f) {{
      fwrite(pos, sizeof(double), (size_t)(4 * NV), f);
      fwrite(vel, sizeof(double), (size_t)(4 * NV), f);
      fclose(f);
    }}
  }}
  double psum = 0.0;
  for (int i = 0; i < 4 * NV; ++i) psum += pos[i];
  printf("MESH_C99 kind=tesseract4d nv=%d ne=%d steps=%d kernel_s=%.9f checksum=%.15g\\n", NV, NE, STEPS, kernel_s, psum);
  free(pos); free(prev); free(vel); free(lamb_e); free(lamb_v);
  return 0;
}}
"""
    return EmittedMeshC("tesseract4d", n, ne, int(steps), float(dt), int(substeps), int(iterations), openmp, code)


def detect_openmp_flags(compiler: str = "clang") -> list[str] | None:
    """Return compiler flags enabling OpenMP on this machine, or None if unavailable."""
    # Check Homebrew libomp on macOS
    for prefix in ("/opt/homebrew/opt/libomp", "/usr/local/opt/libomp"):
        inc = Path(prefix) / "include" / "omp.h"
        lib = Path(prefix) / "lib"
        if inc.is_file() and lib.is_dir():
            return [
                "-Xpreprocessor",
                "-fopenmp",
                f"-I{inc.parent}",
                f"-L{lib}",
                "-lomp",
            ]
    # Test standard GCC/Clang -fopenmp
    with tempfile.TemporaryDirectory(prefix="pe_omp_chk_") as td:
        src = Path(td) / "t.c"
        exe = Path(td) / "t"
        src.write_text("#include <omp.h>\nint main(void){return omp_get_max_threads()<1;}\n", encoding="utf-8")
        proc = subprocess.run([compiler, "-fopenmp", str(src), "-o", str(exe)], capture_output=True)
        if proc.returncode == 0:
            return ["-fopenmp"]
    return None


def compile_and_run_mesh_c(
    emitted: EmittedMeshC,
    *,
    compiler: str = "clang",
    openmp: bool = False,
    omp_threads: int | None = None,
) -> dict[str, Any]:
    """Compile `emitted.source_code` in a temporary directory, execute it, and return pos/vel + timing."""
    import struct

    with tempfile.TemporaryDirectory(prefix="pe_mesh_c_") as td:
        src = Path(td) / "mesh_kernel.c"
        exe = Path(td) / "mesh_kernel"
        dump = Path(td) / "state.bin"
        src.write_text(emitted.source_code, encoding="utf-8")
        cmd = [compiler, "-O3", "-std=c99", "-ffp-contract=off"]
        used_omp = False
        if openmp:
            omp_flags = detect_openmp_flags(compiler)
            if omp_flags is not None:
                cmd.extend(omp_flags)
                used_omp = True
        cmd.extend([str(src), "-lm", "-o", str(exe)])
        comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if comp.returncode != 0:
            raise RuntimeError(f"C99 compile failed ({' '.join(cmd)}): {comp.stderr}")
        env = dict(os.environ)
        if used_omp and omp_threads is not None:
            env["OMP_NUM_THREADS"] = str(int(omp_threads))
        t0 = time.perf_counter()
        run = subprocess.run([str(exe), "--dump", str(dump)], capture_output=True, text=True, env=env, check=False)
        elapsed_s = time.perf_counter() - t0
        if run.returncode != 0:
            raise RuntimeError(f"C99 execution failed: {run.stderr}")
        raw = dump.read_bytes()
        dim = 4 if emitted.kind == "tesseract4d" else 3
        count = emitted.n_verts * dim
        vals = struct.unpack(f"<{2 * count}d", raw)
        pos = [list(vals[i * dim : (i + 1) * dim]) for i in range(emitted.n_verts)]
        vel = [list(vals[count + i * dim : count + (i + 1) * dim]) for i in range(emitted.n_verts)]
        stdout_txt = run.stdout.strip()
        kernel_s = elapsed_s
        for tok in stdout_txt.split():
            if tok.startswith("kernel_s="):
                try:
                    kernel_s = float(tok.split("=", 1)[1])
                except ValueError:
                    pass
        return {
            "pos": pos,
            "vel": vel,
            "elapsed_s": elapsed_s,
            "kernel_s": kernel_s,
            "stdout": stdout_txt,
            "openmp_used": used_omp,
        }
