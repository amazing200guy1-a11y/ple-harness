"""Deterministic First-Principles Engineering Invariants (Zero-Token Guards).

Provides pure-Python validation primitives shared across unit tests and
harness verification stages to fail closed on:
1. Coordinate datum / scale drift (e.g., 1000x mm-vs-m errors).
2. 3D Axis-Aligned Bounding Box (AABB) spatial clashes & clearance violations.
3. Archive / script deliverable structural integrity.
4. Dimensional consistency for electrical/structural/mechanical checks.
5. Context compaction bounds preserving Pareto cost efficiency.
6. MCP schema normalization within OpenAI's 64-char / 128-tool limits.
"""

from __future__ import annotations

import json
import re
import zipfile
from typing import Any, Sequence


UNIT_SCALES_TO_SI: dict[str, float] = {
    "mm": 1e-3,
    "cm": 1e-2,
    "m": 1.0,
    "ft": 0.3048,
    "in": 0.0254,
    "n": 1.0,
    "kn": 1e3,
    "lb": 4.4482216152605,
    "lbf": 4.4482216152605,
    "kip": 4448.2216152605,
    "kips": 4448.2216152605,
    "pa": 1.0,
    "kpa": 1e3,
    "mpa": 1e6,
    "psf": 47.88025898033584,
    "psi": 6894.757293168361,
}


def convert_unit(value: float, src_unit: str, dst_unit: str) -> float:
    """Converts a scalar quantity between compatible engineering units."""
    s = src_unit.strip().lower()
    d = dst_unit.strip().lower()
    if s not in UNIT_SCALES_TO_SI or d not in UNIT_SCALES_TO_SI:
        raise ValueError(f"Unsupported engineering unit: {src_unit!r} -> {dst_unit!r}")
    return value * UNIT_SCALES_TO_SI[s] / UNIT_SCALES_TO_SI[d]


def aabb_clearance_mm(
    box_a: tuple[float, float, float, float, float, float],
    box_b: tuple[float, float, float, float, float, float],
) -> float:
    """Returns signed Euclidean separation between two 3D AABBs (min_x,y,z, max_x,y,z).

    Negative/zero indicates overlap or contact; positive indicates gap.
    """
    ax0, ay0, az0, ax1, ay1, az1 = box_a
    bx0, by0, bz0, bx1, by1, bz1 = box_b
    dx = max(0.0, bx0 - ax1, ax0 - bx1)
    dy = max(0.0, by0 - ay1, ay0 - by1)
    dz = max(0.0, bz0 - az1, az0 - bz1)
    if dx == 0.0 and dy == 0.0 and dz == 0.0:
        # Compute negative penetration depth on minimum overlapping axis
        ox = min(ax1, bx1) - max(ax0, bx0)
        oy = min(ay1, by1) - max(ay0, by0)
        oz = min(az1, bz1) - max(az0, bz0)
        return -min(ox, oy, oz)
    return (dx * dx + dy * dy + dz * dz) ** 0.5


def check_datum_alignment(
    placed_z: Sequence[float],
    expected_z_min: float,
    expected_z_max: float,
    tolerance: float = 5.0,
) -> tuple[bool, str]:
    """Invariant: prevents Z-datum drift or 1000x unit mismatch (e.g., 102.8m vs 3.0m)."""
    if not placed_z:
        return False, "No placed elements found to verify Z-datum."
    lo, hi = min(placed_z), max(placed_z)
    if lo < expected_z_min - tolerance or hi > expected_z_max + tolerance:
        return False, (
            f"Z-datum out of bounds: observed [{lo:.3f}, {hi:.3f}] vs "
            f"expected [{expected_z_min:.3f}, {expected_z_max:.3f}] +/- {tolerance}"
        )
    return True, "OK"


def validate_zip_deliverable(path: str) -> tuple[bool, str]:
    """Invariant: confirms ZIP archive exists, is valid, and contains non-empty payloads."""
    try:
        with zipfile.ZipFile(path, "r") as zf:
            infos = zf.infolist()
            if not infos:
                return False, f"ZIP archive {path} is empty."
            bad = zf.testzip()
            if bad is not None:
                return False, f"Corrupt ZIP entry {bad} in {path}."
            return True, f"ZIP valid ({len(infos)} entries)"
    except Exception as exc:
        return False, f"ZIP error in {path}: {exc}"


def sanitize_mcp_tool_name(server_name: str, tool_name: str, taken: set[str]) -> str:
    """Invariant: normalizes MCP tool identifiers to valid <=64-char unique OpenAI names."""
    raw = f"{server_name}__{tool_name}"
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", raw)[:64]
    while safe in taken:
        safe = f"{safe[:60]}_{len(taken)}"
    return safe


def compact_tool_messages(
    messages: list[dict[str, Any]],
    keep_recent: int = 6,
    keep_chars: int = 800,
) -> list[dict[str, Any]]:
    """Invariant: bounds prompt token growth while retaining recent tool evidence cleanly."""
    tool_idxs = [i for i, m in enumerate(messages) if m.get("role") == "tool"]
    if len(tool_idxs) <= keep_recent:
        return list(messages)
    out = list(messages)
    cut = len(tool_idxs) - keep_recent
    for idx in tool_idxs[:cut]:
        content = out[idx].get("content", "")
        if isinstance(content, str) and len(content) > keep_chars:
            half = keep_chars // 2 - 25
            out[idx] = {
                **out[idx],
                "content": f"{content[:half]}\n... [compacted {len(content) - keep_chars} chars] ...\n{content[-half:]}",
            }
    return out


def single_phase_voltage_drop_pct(
    current_a: float,
    one_way_length_m: float,
    r_ohm_per_km: float,
    voltage_v: float,
) -> float:
    """Closed-form circuit voltage drop check (%): dV% = 100 * (2 * I * R * L_km) / V."""
    if voltage_v <= 0 or current_a < 0 or one_way_length_m < 0 or r_ohm_per_km < 0:
        raise ValueError("Invalid physical electrical parameters.")
    dv = 2.0 * current_a * r_ohm_per_km * (one_way_length_m / 1000.0)
    return 100.0 * dv / voltage_v


def snip_tool_output(text: str, head: int = 1500, tail: int = 1500) -> str:
    """Truncates long stdout/stderr symmetrically while keeping header & trailing diagnostics."""
    if not isinstance(text, str) or len(text) <= head + tail + 64:
        return text
    removed = len(text) - head - tail
    return f"{text[:head]}\n...[SNIPPED {removed} CHARS]...\n{text[-tail:]}"


_CITATION_RE = re.compile(
    r"(?:\b(?:[AEFMCSG]-\d{1,3}|[A-Z]{2,}-\d+(?:-\d+)*|Sheet\s+[A-Z]?\d+|"
    r"Condition\s+\d+|Section\s+[\d.]+|Spec\s+[\d\s]+|Note\s+\d+|"
    r"ASCE|IBC|NEC|NFPA|ACI|ASHRAE|AISC|IEEE|UFC)\b|§\s*\d+)",
    re.IGNORECASE,
)
_NUMERIC_UNIT_RE = re.compile(
    r"(?:\$\s*\d[\d,]*(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s*"
    r"(?:%|mm|cm|m|ft|feet|linear\s+feet|LF|SF|CY|acres?|in|kN|N|MPa|kPa|psi|psf|"
    r"kW|MW|W|A|V|gpm|L/s|cfm|BTU|tons?|trees?|min|minutes?|days?|hours?)\b)",
    re.IGNORECASE,
)


def audit_memo_citations(text: str) -> tuple[bool, str]:
    """QA check for rubric-graded memos: requires both drawing/code citations and quantified values."""
    cites = _CITATION_RE.findall(text or "")
    nums = _NUMERIC_UNIT_RE.findall(text or "")
    if not cites or not nums:
        return False, (
            f"Memo lacks evidence density (citations={len(cites)}, quantified_values={len(nums)}). "
            "Cite exact drawing sheets/code sections and quantitative calculations."
        )
    return True, f"Verified {len(cites)} citation(s) and {len(nums)} quantified value(s)"


def extract_expected_deliverables(instruction: str) -> list[str]:
    """Zero-token extraction of explicit output deliverable filenames/paths from task instruction."""
    hits: list[str] = []
    exts = r"(?:zip|ifc|py|xlsx|xlsm|docx|pdf|csv|json|md|txt)"
    for pat in (
        rf"(?:output|submission|Correspondence/[A-Za-z0-9_.\-]+)/[A-Za-z0-9_.\-/]+\.{exts}",
        rf"(?:/filesystem|/app)/[A-Za-z0-9_.\-/]+\.(?:zip|ifc|py|xlsx|xlsm|docx|pdf)",
        rf"(?:saved?\s+(?:to|as|at|in)|write\s+to|export\s+to|deliverable[:\s]+|submit\s+|produce\s+|create\s+|generate\s+|named?[:\s]+)\s*[`\"']?([A-Za-z0-9_.\-/]+\.{exts})[`\"']?",
        r"`([A-Za-z0-9_.\-/]*(?:submission\.zip|model\.ifc|solution\.py|[A-Za-z0-9_.\-/]+\.(?:docx|pdf|xlsx)))`",
    ):
        for m in re.finditer(pat, instruction or "", flags=re.IGNORECASE):
            val = (m.group(1) if m.lastindex else m.group(0)).strip("`\"' .,;:")
            low = val.lower()
            if val and not low.startswith(("http", "criteria/", "specs/", "template", "reference")) and val not in hits:
                hits.append(val)
    return hits[:10]


def audit_zip_entries_safety(names: Sequence[str]) -> tuple[bool, str]:
    """Invariant: blocks relative traversal ('..'), absolute paths, or Windows backslashes inside ZIPs."""
    bad = [
        n for n in names
        if n.startswith(("/", "\\")) or ".." in n.replace("\\", "/").split("/")
    ]
    if bad:
        return False, f"Unsafe ZIP member path(s) (must not contain '..' or leading '/'): {bad[:5]}"
    return True, "OK"


def is_stub_json_payload(payload: Any) -> bool:
    """Invariant: detects empty or zeroed-out JSON deliverable payloads (all {}, [], or 0)."""
    if isinstance(payload, dict):
        if not payload:
            return True
        vals = list(payload.values())
        if all(isinstance(v, (dict, list)) and len(v) == 0 for v in vals):
            return True
        non_trivial = 0
        for v in vals:
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                if v != 0:
                    non_trivial += 1
            elif isinstance(v, str):
                if v.strip() and v.strip().lower() not in ("dummy", "placeholder", "tbd", "todo", "none", "n/a"):
                    non_trivial += 1
            elif isinstance(v, (dict, list)):
                if len(v) > 0 and not is_stub_json_payload(v):
                    non_trivial += 1
        return non_trivial == 0
    if isinstance(payload, list):
        return len(payload) == 0 or all(is_stub_json_payload(x) for x in payload)
    return False


_IFC_GUID_RE = re.compile(r"^[0-3][0-9A-Za-z_$]{21}$")
_IFC_ROOT_ENTITIES = frozenset({
    "IFCPROJECT", "IFCSITE", "IFCBUILDING", "IFCBUILDINGSTOREY", "IFCSPACE",
    "IFCPROPERTYSET", "IFCRELAGGREGATES", "IFCRELCONTAINEDINSPATIALSTRUCTURE",
    "IFCRELDEFINESBYPROPERTIES", "IFCRELASSOCIATESMATERIAL", "IFCCOLUMN", "IFCSLAB",
    "IFCWALL", "IFCDOOR", "IFCWINDOW", "IFCBEAM", "IFCFURNISHINGELEMENT", "IFCFURNITURE",
    "IFCFLOWSEGMENT", "IFCFLOWFITTING", "IFCFLOWCONTROLLER", "IFCENERGYCONVERSIONDEVICE",
    "IFCBUILDINGELEMENTPROXY", "IFCDISTRIBUTIONELEMENT",
})


def validate_ifc_step_text(raw_ifc: str) -> list[str]:
    """Deterministic pure-Python STEP/IFC4 validator catching fake GlobalIds, syntax bugs & dangling refs."""
    errs: list[str] = []
    upper = (raw_ifc or "").upper()
    if len(raw_ifc or "") < 4000 or "IFCSITE" not in upper or "IFCBUILDING" not in upper:
        return [f"IFC missing IfcSite/IfcBuilding or too small/stub ({len(raw_ifc or '')} B)"]
    defs: set[str] = set()
    parsed: list[tuple[str, str, str]] = []
    for ln in raw_ifc.splitlines():
        s_ln = ln.strip()
        m = re.match(r"^#(\d+)\s*=\s*([A-Z0-9_]+)\((.*)\);\s*$", s_ln)
        if not m:
            if s_ln.startswith("#") and "=" in s_ln:
                errs.append(f"Malformed STEP entity (must be #ID=IFCTYPE(...);): {s_ln[:80]}")
                if len(errs) >= 6:
                    break
            continue
        eid, etype, args = m.group(1), m.group(2), m.group(3)
        defs.add(eid)
        parsed.append((eid, etype, args))
    if not parsed:
        errs.append("No valid #ID=IFCTYPE(...); STEP entities found in IFC.")
        return errs[:6]

    for eid, etype, args in parsed:
        if "_" in etype:
            errs.append(f"Invalid STEP entity with underscore #{eid}={etype} (e.g. IFCAXIS2PLACEMENT3D)")
        if etype in (
            "IFCUNITASSIGNMENT", "IFCRELAGGREGATES", "IFCRELCONTAINEDINSPATIALSTRUCTURE",
            "IFCRELDEFINESBYPROPERTIES", "IFCPROPERTYSET", "IFCPRODUCTDEFINITIONSHAPE",
            "IFCSHAPEREPRESENTATION", "IFCLOCALPLACEMENT", "IFCAXIS2PLACEMENT3D",
        ) and "#" not in args:
            errs.append(f"Missing '#' before entity refs in #{eid}={etype}({args[:60]})")
        elif etype == "IFCPROJECT" and re.search(r",\s*\(\s*\d+\s*\)\s*,\s*\d+\s*$", args):
            errs.append(f"Missing '#' in IFCPROJECT refs #{eid} ({args[-40:]})")
        if etype in _IFC_ROOT_ENTITIES:
            gm = re.match(r"^\s*'([^']*)'", args)
            if not gm or not _IFC_GUID_RE.match(gm.group(1)):
                bad_gid = gm.group(1) if gm else "<missing>"
                errs.append(f"Invalid 22-char IfcGloballyUniqueId {bad_gid!r} on #{eid}={etype} (use valid 22-char base64 GUID!)")
        # Check referenced #IDs exist in DATA section (ignore # inside quoted strings)
        unquoted = re.sub(r"'[^']*'", "", args)
        for ref in re.findall(r"#(\d+)", unquoted):
            if ref not in defs:
                errs.append(f"Dangling STEP reference #{ref} used in #{eid}={etype}")
                break
        if len(errs) >= 6:
            break
    return errs


_PLACEHOLDER_RE = re.compile(
    r"(?:\b(?:TBD|TODO|FIXME)\b|dummy\s+content|lorem\s+ipsum|\bplaceholder\b|\[insert\b|\[tbd\])",
    re.IGNORECASE,
)


def detect_placeholder_tokens(text: str) -> list[str]:
    """Detects unresolved placeholder strings (TBD, TODO, dummy content, placeholder) in deliverables."""
    hits: list[str] = []
    for line in (text or "").splitlines():
        m = _PLACEHOLDER_RE.search(line)
        if m:
            hits.append(f"{m.group(0)!r} in: {line.strip()[:80]}")
            if len(hits) >= 4:
                break
    return hits


def count_unevaluated_xlsx_formulas(xlsx_bytes: bytes) -> tuple[int, list[str]]:
    """Zero-dependency XML audit detecting Excel formula cells missing cached <v> values.

    Python graders opening .xlsx with openpyxl(..., data_only=True) read un-evaluated
    formula cells as None. Returns (missing_count, sample_cells).
    """
    import io
    import xml.etree.ElementTree as ET

    missing = 0
    samples: list[str] = []
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    try:
        with zipfile.ZipFile(io.BytesIO(xlsx_bytes)) as xf:
            for nm in xf.namelist():
                if nm.startswith("xl/worksheets/sheet") and nm.endswith(".xml"):
                    root = ET.fromstring(xf.read(nm))
                    for c in root.findall(".//s:c", ns):
                        f = c.find("s:f", ns)
                        if f is not None:
                            v = c.find("s:v", ns)
                            if v is None or v.text is None or not v.text.strip():
                                missing += 1
                                if len(samples) < 4:
                                    samples.append(f"{nm.rsplit('/', 1)[-1]}:{c.attrib.get('r', '?')}={f.text or ''}")
    except Exception:
        return 0, []
    return missing, samples
