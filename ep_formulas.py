"""First-Principles Engineering Formula Library (4 PLE Disciplines).

Automatically injected into `/tmp/ep_formulas.py` inside every task container
at zero LLM token cost so the Worker and QA Verifier can import verified,
unit-safe analytical equations instead of deriving them from memory.
"""

from __future__ import annotations

import heapq
import math
import os
import re
from typing import Any, Sequence


UNIT_SCALES_TO_SI: dict[str, float] = {
    "mm": 1e-3, "cm": 1e-2, "m": 1.0, "ft": 0.3048, "in": 0.0254,
    "n": 1.0, "kn": 1e3, "lb": 4.4482216152605, "lbf": 4.4482216152605,
    "kip": 4448.2216152605, "kips": 4448.2216152605,
    "pa": 1.0, "kpa": 1e3, "mpa": 1e6, "psf": 47.88025898033584, "psi": 6894.757293168361,
    "m3/s": 1.0, "l/s": 1e-3, "gpm": 6.30901964e-5, "cfm": 4.719474432e-4,
    "w": 1.0, "kw": 1e3, "mw": 1e6, "btu/h": 0.29307107, "ton": 3516.85284,
}


def convert_unit(value: float, src: str, dst: str) -> float:
    s, d = src.strip().lower(), dst.strip().lower()
    if s not in UNIT_SCALES_TO_SI or d not in UNIT_SCALES_TO_SI:
        raise ValueError(f"Unsupported unit: {src!r} -> {dst!r}")
    return value * UNIT_SCALES_TO_SI[s] / UNIT_SCALES_TO_SI[d]


# --- Structural & Civil Engineering ---

def terzaghi_bearing_capacity(
    c: float,
    gamma: float,
    depth_df: float,
    width_b: float,
    nc: float,
    nq: float,
    ngamma: float,
    shape: str = "strip",
    fs: float = 3.0,
) -> tuple[float, float]:
    """Returns (q_ult, q_allow) using Terzaghi's bearing capacity equation."""
    q = gamma * depth_df
    sh = shape.strip().lower()
    if sh == "strip":
        sc, sg = 1.0, 0.5
    elif sh == "square":
        sc, sg = 1.3, 0.4
    elif sh == "circular":
        sc, sg = 1.3, 0.3
    else:
        raise ValueError(f"Unknown footing shape: {shape!r}")
    q_ult = sc * c * nc + q * nq + sg * gamma * width_b * ngamma
    return q_ult, q_ult / fs


def consolidation_settlement(
    h_m: float,
    e0: float,
    cc: float,
    sigma0: float,
    d_sigma: float,
    cr: float = 0.0,
    sigma_p: float | None = None,
) -> tuple[float, float]:
    """1D primary consolidation settlement (m, mm) for NC or OC clay."""
    if h_m <= 0 or sigma0 <= 0 or d_sigma < 0:
        raise ValueError("Invalid consolidation parameters.")
    sigma_f = sigma0 + d_sigma
    if sigma_p is None or sigma0 >= sigma_p:
        sc = (cc * h_m / (1.0 + e0)) * math.log10(sigma_f / sigma0)
    elif sigma_f <= sigma_p:
        sc = (cr * h_m / (1.0 + e0)) * math.log10(sigma_f / sigma0)
    else:
        sc = (
            (cr * h_m / (1.0 + e0)) * math.log10(sigma_p / sigma0)
            + (cc * h_m / (1.0 + e0)) * math.log10(sigma_f / sigma_p)
        )
    return sc, sc * 1000.0


def equilibrium_residual(
    forces: Sequence[Sequence[float]],
    moments: Sequence[Sequence[float]] = (),
    tol: float = 1e-6,
) -> tuple[bool, list[float], list[float]]:
    """Checks static force and moment equilibrium sum(F)=0, sum(M)=0."""
    sf = [sum(f[i] for f in forces) for i in range(3)]
    sm = [sum(m[i] for m in moments) for i in range(3)] if moments else [0.0, 0.0, 0.0]
    ok = all(abs(v) <= tol for v in sf + sm)
    return ok, sf, sm


# --- Mechanical & MEP Engineering ---

def aabb_clearance_mm(
    box_a: tuple[float, float, float, float, float, float],
    box_b: tuple[float, float, float, float, float, float],
) -> float:
    """Signed separation between two 3D AABBs (<0 means clash/penetration)."""
    ax0, ay0, az0, ax1, ay1, az1 = box_a
    bx0, by0, bz0, bx1, by1, bz1 = box_b
    dx = max(0.0, bx0 - ax1, ax0 - bx1)
    dy = max(0.0, by0 - ay1, ay0 - by1)
    dz = max(0.0, bz0 - az1, az0 - bz1)
    if dx == 0.0 and dy == 0.0 and dz == 0.0:
        return -min(min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0), min(az1, bz1) - max(az0, bz0))
    return (dx * dx + dy * dy + dz * dz) ** 0.5


def darcy_weisbach_loss(
    f: float,
    length_m: float,
    diam_m: float,
    vel_ms: float,
    rho_kg_m3: float = 998.2,
    g: float = 9.80665,
) -> tuple[float, float]:
    """Returns (head_loss_m, pressure_drop_kpa)."""
    hf = f * (length_m / diam_m) * (vel_ms ** 2) / (2.0 * g)
    dp_kpa = (rho_kg_m3 * g * hf) / 1000.0
    return hf, dp_kpa


def npv_lifecycle_cost(
    capex: float,
    annual_opex: float,
    years: int,
    discount_rate: float,
    salvage: float = 0.0,
) -> float:
    """Present value of life-cycle cost over `years`."""
    pv_opex = sum(annual_opex / ((1.0 + discount_rate) ** t) for t in range(1, years + 1))
    pv_salvage = salvage / ((1.0 + discount_rate) ** years)
    return capex + pv_opex - pv_salvage


# --- Electrical Engineering ---

def three_phase_current_a(power_kw: float, v_ll: float, pf: float = 0.85, eff: float = 1.0) -> float:
    """Full-load 3-phase line current (A): I = P_W / (sqrt(3) * V_LL * pf * eff)."""
    return (power_kw * 1000.0) / (math.sqrt(3.0) * v_ll * pf * eff)


def three_phase_voltage_drop_pct(
    current_a: float,
    one_way_m: float,
    r_ohm_km: float,
    x_ohm_km: float,
    v_ll: float,
    pf: float = 0.85,
) -> float:
    """3-phase voltage drop (%) = 100 * sqrt(3) * I * L_km * (R*cos + X*sin) / V_LL."""
    sin_phi = math.sqrt(max(0.0, 1.0 - pf * pf))
    dv = math.sqrt(3.0) * current_a * (one_way_m / 1000.0) * (r_ohm_km * pf + x_ohm_km * sin_phi)
    return 100.0 * dv / v_ll


# --- General First-Principles Kernels (Thermo, Fluids, Structures, Nodal Circuits) ---

def _solve_linear_system(a_mat: list[list[float]], b_vec: list[float]) -> list[float]:
    """Pure-Python Gaussian elimination with partial pivoting."""
    n = len(b_vec)
    aug = [list(map(float, a_mat[i])) + [float(b_vec[i])] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[piv][col]) < 1e-15:
            raise ValueError("Singular matrix in engineering system solve.")
        aug[col], aug[piv] = aug[piv], aug[col]
        p = aug[col][col]
        for j in range(col, n + 1):
            aug[col][j] /= p
        for r in range(n):
            if r != col and aug[r][col] != 0.0:
                f = aug[r][col]
                for j in range(col, n + 1):
                    aug[r][j] -= f * aug[col][j]
    return [aug[i][n] for i in range(n)]


def lmtd_heat_exchanger(dt1: float, dt2: float) -> float:
    """Log mean temperature difference (K or degF delta) for heat exchangers."""
    if dt1 <= 0.0 or dt2 <= 0.0:
        raise ValueError(f"Temperature cross or non-positive delta T: dt1={dt1}, dt2={dt2}")
    if abs(dt1 - dt2) < 1e-9:
        return dt1
    return (dt1 - dt2) / math.log(dt1 / dt2)


def cooling_tower_effectiveness(t_hot_in: float, t_cold_out: float, t_wet_bulb: float) -> dict[str, float]:
    """Cooling tower Range, Approach, and Thermal Effectiveness eps = R / (R + A)."""
    rng = t_hot_in - t_cold_out
    app = t_cold_out - t_wet_bulb
    if rng < 0 or app <= 0:
        raise ValueError(f"Unphysical cooling tower temps: in={t_hot_in}, out={t_cold_out}, wb={t_wet_bulb}")
    return {"range": rng, "approach": app, "effectiveness": rng / (rng + app)}


def pump_power_kw(flow_m3s: float, head_m: float, eta_pump: float = 0.75, eta_motor: float = 0.92, rho_kg_m3: float = 998.2) -> float:
    """Electrical pump input power (kW) = rho * g * Q * H / (1000 * eta_p * eta_m)."""
    if flow_m3s < 0 or head_m < 0 or not (0 < eta_pump <= 1.0) or not (0 < eta_motor <= 1.0):
        raise ValueError("Invalid pump parameters.")
    return (rho_kg_m3 * 9.80665 * flow_m3s * head_m) / (1000.0 * eta_pump * eta_motor)


def manning_open_channel(area_m2: float, wetted_perim_m: float, slope: float, n: float = 0.013) -> dict[str, float]:
    """SI Manning open-channel velocity (m/s) and discharge (m3/s)."""
    if area_m2 <= 0 or wetted_perim_m <= 0 or slope <= 0 or n <= 0:
        raise ValueError("Invalid Manning channel geometry/slope.")
    rh = area_m2 / wetted_perim_m
    vel = (1.0 / n) * (rh ** (2.0 / 3.0)) * math.sqrt(slope)
    return {"hydraulic_radius_m": rh, "velocity_ms": vel, "flow_m3s": area_m2 * vel}


def broad_crested_weir_flow(coeff_c: float, length: float, head: float) -> float:
    """Spillway/weir discharge Q = C * L * H^(3/2) (unit-consistent C, L, H)."""
    if coeff_c <= 0 or length <= 0 or head < 0:
        raise ValueError("Invalid weir discharge parameters.")
    return coeff_c * length * (head ** 1.5)


def simply_supported_beam(w_kn_m: float, span_m: float, e_gpa: float, i_mm4: float) -> dict[str, float]:
    """Uniformly loaded simply supported beam: V_max (kN), M_max (kN-m), deflection (mm)."""
    if span_m <= 0 or e_gpa <= 0 or i_mm4 <= 0:
        raise ValueError("Invalid beam stiffness or span.")
    v_max = w_kn_m * span_m / 2.0
    m_max = w_kn_m * (span_m ** 2) / 8.0
    # E (kPa) = E_GPa * 1e6, I (m^4) = I_mm4 * 1e-12 -> EI in kN*m^2 = E_GPa * I_mm4 * 1e-6
    ei_kn_m2 = e_gpa * i_mm4 * 1e-6
    defl_mm = (5.0 * w_kn_m * (span_m ** 4) / (384.0 * ei_kn_m2)) * 1000.0
    return {"shear_kn": v_max, "moment_knm": m_max, "deflection_mm": defl_mm}


def solve_2d_truss(
    nodes: Sequence[Sequence[float]],
    elements: Sequence[Sequence[Any]],
    loads: dict[str, float],
    fixed_dofs: Sequence[int],
) -> dict[str, Any]:
    """Direct Stiffness Method 2D truss solver returning displacements and axial member forces.

    nodes: [(x, y), ...]; elements: [(i, j, E_A), ...]; loads: {"dof_idx_str": force};
    fixed_dofs: [dof_idx, ...] where DOFs for node k are (2*k, 2*k+1).
    """
    ndof = 2 * len(nodes)
    k_glob = [[0.0] * ndof for _ in range(ndof)]
    f_vec = [0.0] * ndof
    for k_str, val in loads.items():
        f_vec[int(k_str)] = float(val)

    elem_data: list[tuple[int, int, float, float, float, float]] = []
    for i, j, ea in elements:
        x1, y1 = float(nodes[i][0]), float(nodes[i][1])
        x2, y2 = float(nodes[j][0]), float(nodes[j][1])
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length <= 0 or float(ea) <= 0:
            raise ValueError(f"Degenerate truss element {(i, j)}")
        c, s = dx / length, dy / length
        ke = float(ea) / length
        dofs = (2 * i, 2 * i + 1, 2 * j, 2 * j + 1)
        vec = (-c, -s, c, s)
        for a in range(4):
            for b in range(4):
                k_glob[dofs[a]][dofs[b]] += ke * vec[a] * vec[b]
        elem_data.append((i, j, length, c, s, float(ea)))

    fixed_set = set(int(d) for d in fixed_dofs)
    free = [d for d in range(ndof) if d not in fixed_set]
    u = [0.0] * ndof
    if free:
        k_ff = [[k_glob[r][c] for c in free] for r in free]
        f_f = [f_vec[r] for r in free]
        u_f = _solve_linear_system(k_ff, f_f)
        for idx, d in enumerate(free):
            u[d] = u_f[idx]

    axial_forces: list[float] = []
    for i, j, length, c, s, ea in elem_data:
        du = (u[2 * j] - u[2 * i]) * c + (u[2 * j + 1] - u[2 * i + 1]) * s
        axial_forces.append((ea / length) * du)
    return {"displacements": u, "axial_forces": axial_forces}


def solve_dc_nodal(
    n_nodes: int,
    resistors: Sequence[Sequence[float]],
    current_injections: dict[str, float],
    ground_node: int = 0,
) -> dict[str, float]:
    """DC circuit nodal voltage solver (G*V = I) from resistors [(n1, n2, R_ohm), ...]."""
    g_mat = [[0.0] * n_nodes for _ in range(n_nodes)]
    i_vec = [0.0] * n_nodes
    for k_str, val in current_injections.items():
        i_vec[int(k_str)] = float(val)
    for n1, n2, r_ohm in resistors:
        a, b, r = int(n1), int(n2), float(r_ohm)
        if r <= 0:
            raise ValueError(f"Non-positive resistance {r}")
        g = 1.0 / r
        g_mat[a][a] += g
        g_mat[b][b] += g
        g_mat[a][b] -= g
        g_mat[b][a] -= g
    unknowns = [n for n in range(n_nodes) if n != ground_node]
    g_red = [[g_mat[r][c] for c in unknowns] for r in unknowns]
    i_red = [i_vec[r] for r in unknowns]
    v_red = _solve_linear_system(g_red, i_red)
    voltages = {str(ground_node): 0.0}
    for idx, node in enumerate(unknowns):
        voltages[str(node)] = v_red[idx]
    return voltages


# --- Spinal Cord: Physical Sanity Reflex & Deterministic 3D Routing ---

def check_physical_sanity(
    values: dict[str, float] | None = None,
    efficiencies: dict[str, float] | None = None,
    positive_dims: dict[str, float] | None = None,
    safety_factors: dict[str, float] | None = None,
    voltage_drop_pct: float | None = None,
    max_vdrop_pct: float = 3.0,
) -> tuple[bool, list[str]]:
    """Deterministic physical sanity reflex (<2ms) catching NaN/Inf, negative dims, and bound violations."""
    errors: list[str] = []
    for k, v in (values or {}).items():
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(float(v)):
            errors.append(f"Non-finite value for {k}: {v!r}")
    for k, v in (positive_dims or {}).items():
        if not math.isfinite(float(v)) or float(v) <= 0.0:
            errors.append(f"Non-positive physical dimension/mass {k}: {v!r}")
    for k, eta in (efficiencies or {}).items():
        if not math.isfinite(float(eta)) or not (0.0 <= float(eta) <= 1.0):
            errors.append(f"Efficiency {k}={eta!r} outside [0.0, 1.0]")
    for k, sf in (safety_factors or {}).items():
        if not math.isfinite(float(sf)) or float(sf) < 1.0:
            errors.append(f"Safety factor {k}={sf!r} < 1.0")
    if voltage_drop_pct is not None:
        if not math.isfinite(float(voltage_drop_pct)) or float(voltage_drop_pct) < 0.0 or float(voltage_drop_pct) > max_vdrop_pct:
            errors.append(f"Voltage drop {voltage_drop_pct:.3f}% exceeds limit {max_vdrop_pct:.3f}%")
    return (len(errors) == 0), errors


def _segment_clears_obstacles(
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    obstacles: Sequence[Sequence[float]],
    pad: float,
) -> bool:
    """True if axis-aligned segment p0->p1 inflated by `pad` clears all obstacle AABBs."""
    sx0, sy0, sz0 = min(p0[0], p1[0]) - pad, min(p0[1], p1[1]) - pad, min(p0[2], p1[2]) - pad
    sx1, sy1, sz1 = max(p0[0], p1[0]) + pad, max(p0[1], p1[1]) + pad, max(p0[2], p1[2]) + pad
    for ox0, oy0, oz0, ox1, oy1, oz1 in obstacles:
        if sx1 > ox0 and sx0 < ox1 and sy1 > oy0 and sy0 < oy1 and sz1 > oz0 and sz0 < oz1:
            return False
    return True


def _merge_collinear(pts: list[tuple[float, float, float]]) -> list[list[list[float]]]:
    """Collapses collinear intermediate nodes into minimal straight axis-aligned segments."""
    if len(pts) < 2:
        return []
    cleaned = [pts[0]]
    for p in pts[1:]:
        if p == cleaned[-1]:
            continue
        if len(cleaned) >= 2:
            a, b = cleaned[-2], cleaned[-1]
            same_x = abs(a[0] - b[0]) < 1e-6 and abs(b[0] - p[0]) < 1e-6
            same_y = abs(a[1] - b[1]) < 1e-6 and abs(b[1] - p[1]) < 1e-6
            same_z = abs(a[2] - b[2]) < 1e-6 and abs(b[2] - p[2]) < 1e-6
            if (same_x and same_y) or (same_x and same_z) or (same_y and same_z):
                cleaned[-1] = p
                continue
        cleaned.append(p)
    return [[list(cleaned[i]), list(cleaned[i + 1])] for i in range(len(cleaned) - 1)]


def route_orthogonal_3d(
    start: Sequence[float],
    goal: Sequence[float],
    obstacles: Sequence[Sequence[float]],
    half_width_mm: float = 100.0,
    clearance_mm: float = 10.0,
    bounds_mm: Sequence[float] | None = None,
) -> list[list[list[float]]]:
    """Exact Hanan-grid 3D orthogonal A* router returning clash-free straight segments.

    Raises RuntimeError if no clash-free route exists within bounds.
    """
    s = (float(start[0]), float(start[1]), float(start[2]))
    g = (float(goal[0]), float(goal[1]), float(goal[2]))
    pad = float(half_width_mm) + float(clearance_mm)
    obs = [tuple(float(v) for v in o) for o in obstacles]

    xs = {s[0], g[0]}
    ys = {s[1], g[1]}
    zs = {s[2], g[2]}
    for ox0, oy0, oz0, ox1, oy1, oz1 in obs:
        xs.update((ox0 - pad - 1.0, ox1 + pad + 1.0))
        ys.update((oy0 - pad - 1.0, oy1 + pad + 1.0))
        zs.update((oz0 - pad - 1.0, oz1 + pad + 1.0))

    if bounds_mm is not None:
        bx0, by0, bz0, bx1, by1, bz1 = [float(v) for v in bounds_mm]
        xs = {x for x in xs if bx0 + pad <= x <= bx1 - pad} | {s[0], g[0]}
        ys = {y for y in ys if by0 + pad <= y <= by1 - pad} | {s[1], g[1]}
        zs = {z for z in zs if bz0 + pad <= z <= bz1 - pad} | {s[2], g[2]}

    xv, yv, zv = sorted(xs), sorted(ys), sorted(zs)
    si = (xv.index(s[0]), yv.index(s[1]), zs_idx := zv.index(s[2]))
    gi = (xv.index(g[0]), yv.index(g[1]), zv.index(g[2]))
    _ = zs_idx

    def coord(idx: tuple[int, int, int]) -> tuple[float, float, float]:
        return (xv[idx[0]], yv[idx[1]], zv[idx[2]])

    def h(idx: tuple[int, int, int]) -> float:
        p = coord(idx)
        return abs(p[0] - g[0]) + abs(p[1] - g[1]) + abs(p[2] - g[2])

    pq: list[tuple[float, float, tuple[int, int, int]]] = [(h(si), 0.0, si)]
    best_g: dict[tuple[int, int, int], float] = {si: 0.0}
    parent: dict[tuple[int, int, int], tuple[int, int, int] | None] = {si: None}
    dims = (len(xv), len(yv), len(zv))

    while pq:
        _, g_cost, cur = heapq.heappop(pq)
        if cur == gi:
            path: list[tuple[float, float, float]] = []
            node: tuple[int, int, int] | None = cur
            while node is not None:
                path.append(coord(node))
                node = parent[node]
            path.reverse()
            return _merge_collinear(path)
        if g_cost > best_g.get(cur, math.inf):
            continue
        p0 = coord(cur)
        for axis, limit in enumerate(dims):
            for step in (-1, 1):
                nxt_val = cur[axis] + step
                if not (0 <= nxt_val < limit):
                    continue
                nxt = list(cur)
                nxt[axis] = nxt_val
                nxt_t = (nxt[0], nxt[1], nxt[2])
                p1 = coord(nxt_t)
                if not _segment_clears_obstacles(p0, p1, obs, pad):
                    continue
                ng = g_cost + abs(p1[axis] - p0[axis])
                if ng < best_g.get(nxt_t, math.inf):
                    best_g[nxt_t] = ng
                    parent[nxt_t] = cur
                    heapq.heappush(pq, (ng + h(nxt_t), ng, nxt_t))

    raise RuntimeError(f"No clash-free orthogonal route found from {s} to {g} with pad={pad}mm")


_KEY_PDF_RE = re.compile(
    r"(?:general\s+note|schedule|addend|revision|\brev\.?\s*\d|criteri|rfi|"
    r"table\s*\d|tolerance|factor\s+of\s+safety|datum|elevation|surcharge|"
    r"summary|disposition|spillway|settlement|seismic|wind|conveyance)",
    re.IGNORECASE,
)


def summarize_pdf_pages(page_texts: Sequence[str], max_chars: int = 1600) -> str:
    """Keeps leading pages (1-4) plus keyword-matched engineering notes/schedules from later pages."""
    if not page_texts:
        return ""
    lead_budget = int(max_chars * 0.62)
    parts: list[str] = []
    used = 0
    for idx, txt in enumerate(page_texts[:4], 1):
        clean = " ".join((txt or "").split())
        if not clean:
            continue
        piece = f"[P{idx}] {clean}"
        if used + len(piece) > lead_budget:
            rem = max(0, lead_budget - used - 8)
            if rem > 40:
                parts.append(piece[:rem] + "...")
                used += rem
            break
        parts.append(piece)
        used += len(piece) + 1

    if len(page_texts) > 4:
        late_hits: list[str] = []
        for idx in range(4, len(page_texts)):
            raw = page_texts[idx] or ""
            clean = " ".join(raw.split())
            if not clean:
                continue
            if _KEY_PDF_RE.search(raw):
                late_hits.append(f"[P{idx + 1}] {clean[:340]}")
        if late_hits:
            for hit in late_hits:
                if used + len(hit) + 1 > max_chars:
                    break
                parts.append(hit)
                used += len(hit) + 1
        elif len(page_texts) > 4:
            tail = " ".join((page_texts[-1] or "").split())
            if tail and used + 120 < max_chars:
                parts.append(f"[P{len(page_texts)}] {tail[:max_chars - used - 16]}")
    return "\n".join(parts)[:max_chars]


def batch_read_project(root_dir: str, max_chars: int = 14000, per_file_chars: int = 1600) -> str:
    """Zero-token single-call digest of governing project PDFs, DOCXs, XLSXs, JSONs, YAMLs, and CSVs."""
    sections: list[str] = []
    total = 0
    exts = (".pdf", ".docx", ".xlsx", ".xlsm", ".csv", ".txt", ".md", ".xml", ".json", ".yaml", ".yml")
    for dp, dns, fns in os.walk(root_dir):
        dns[:] = sorted(d for d in dns if d not in (".git", "__pycache__", "node_modules", ".venv", "output", "submission"))
        for fn in sorted(fns):
            fp = os.path.join(dp, fn)
            low = fn.lower()
            if low in ("task.md", "readme.md", "package-lock.json") or not low.endswith(exts):
                continue
            rel = os.path.relpath(fp, root_dir)
            body = ""
            try:
                if low.endswith(".pdf"):
                    pages: list[str] = []
                    try:
                        import pymupdf
                        doc = pymupdf.open(fp)
                        pages = [p.get_text("text") for p in doc]
                    except ImportError:
                        import pypdf
                        rd = pypdf.PdfReader(fp)
                        pages = [(p.extract_text() or "") for p in rd.pages]
                    body = summarize_pdf_pages(pages, max_chars=per_file_chars)
                elif low.endswith(".docx"):
                    import docx
                    d = docx.Document(fp)
                    lines = [p.text.strip() for p in d.paragraphs[:60] if p.text.strip()]
                    for t in d.tables[:6]:
                        lines.extend(" | ".join(c.text.strip()[:40] for c in r.cells) for r in t.rows[:14])
                    body = "\n".join(lines)
                elif low.endswith((".xlsx", ".xlsm")):
                    import openpyxl
                    wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
                    lines = []
                    for sn in wb.sheetnames[:6]:
                        lines.append(f"[{sn}]")
                        for idx, row in enumerate(wb[sn].iter_rows(values_only=True)):
                            if idx >= 18:
                                break
                            if any(row):
                                lines.append(str([c for c in row[:12]]))
                    body = "\n".join(lines)
                else:
                    if os.path.getsize(fp) <= 200_000:
                        with open(fp, encoding="utf-8", errors="replace") as f:
                            body = f.read(per_file_chars)
            except Exception as exc:
                body = f"[read error: {exc}]"
            chunk = f"=== {rel} ===\n{body.strip()[:per_file_chars]}\n"
            if total + len(chunk) > max_chars:
                sections.append(f"...[truncated at {max_chars} chars; read remaining files directly]")
                return "\n".join(sections)
            sections.append(chunk)
            total += len(chunk)
    return "\n".join(sections)
