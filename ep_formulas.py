"""First-Principles Engineering Formula Library (4 PLE Disciplines).

Automatically injected into `/tmp/ep_formulas.py` inside every task container
at zero LLM token cost so the Worker and QA Verifier can import verified,
unit-safe analytical equations instead of deriving them from memory.
"""

from __future__ import annotations

import math
from typing import Sequence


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
