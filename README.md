# First-Principles PLE (`first-principles-ple`)

Engineering agent harness for **Physical-Engineering's Last Exam (PLE)** built by Usman Bamidele (`@amazing200guy1-a11y`).

---

## Core Design

In the PLE scoring metric ($s = 0.4\,p + 0.6\,G\,O'$), violating a single hard constraint ($G = 0$) caps an item at $0.40$ or zeroes the task entirely (`ERR_VALIDATE`, `EXTRACTION_FAILED`, `ERR_NO_SUBMISSION`). Meanwhile, running frontier reasoning models at gateway default `xhigh`/`max` effort wastes tokens on file exploration and mental arithmetic.

`first-principles-ple` separates **LLM engineering judgment** from **deterministic extraction, physics solvers, and zero-token structural validation**:

| Stage | Module / Entry Point | Cost | Role |
|---|---|---|---|
| **1. Zero-Token Preflight** | `PREFLIGHT_PY` in `serve.py` | `0` tokens | Walks up to 160 task files, inspects IFC units/Z-datums via `ifcopenshell`, previews Excel/CSV schemas and DXF layers, and writes `/tmp/project_digest.txt` + `/tmp/preflight_manifest.json` before Turn 1. |
| **2. Bounded Planner** | `PLANNER` (`MAX_PLAN_TURNS = 3`) | `<= 3k` tok/turn | Maps deliverables, resolves revision/as-built precedence (`Rev2 > Rev0`, `2026 scan > superseded drawings`), and uses single-call `batch_read` (`batch_read_project`). |
| **3. Solver Worker** | `WORKER` (`MAX_WORK_TURNS = 30`) | Bounded (`medium` / no-think NIM) | Writes persistent Python solvers (`/tmp/build_solution.py`), calls deterministic kernels via `run_formula` (`ep_formulas.py`) or SciPy/NumPy scripts, blocks duplicate read/bash loops & length-truncated prose exits, and injects a Turn-10 deliverable milestone. |
| **4. Zero-Token Post-Flight Gate** | `POSTFLIGHT_PY` in `serve.py` | `0` tokens | Verifies required deliverable existence/size, dual-path mirroring, `py_compile`, `ifcopenshell.validate` + `ifcopenshell.geom.create_shape` tessellation, embedded IFC JSON syntax, ZIP/XLSX `#REF!` & placeholder-row checks, DXF tokens, `constraint_register` coverage, and memo citations. |
| **5. QA Verifier & Surgical Repair** | `VERIFIER` + `2 x 12` fix turns | Bounded (`2.5k` / `8k`) | Independently audits schemas, units, and calculations in Python; emits `PASS` or numbered defects for targeted fixes. |

```mermaid
flowchart LR
    IN["Task Container + MCP Tools"] --> PF["Zero-Token PREFLIGHT_PY"]
    PF --> PL["Bounded Planner (<= 3 turns)"]
    PL --> WK["Solver Worker + ep_formulas.py (<= 30 turns)"]
    WK --> PG["Zero-Token POSTFLIGHT_PY (IFC / ZIP / XLSX / DXF)"]
    PG -->|Defects Found| WK
    PG -->|Clean| QA["Independent Python QA Verifier (<= 3 turns)"]
    QA -->|Defects Found| WK
    QA -->|PASS| OUT["Verified Deliverables"]
```

---

## Deterministic Physics & Verification Libraries

* **`ep_formulas.py`** *(injected into `/tmp/ep_formulas.py` at startup and exposed via `run_formula`)*:
  * **Geotech & Structural:** `terzaghi_bearing_capacity`, `consolidation_settlement`, `equilibrium_residual`, `simply_supported_beam`, `solve_2d_truss`
  * **Thermo & Fluids:** `lmtd_heat_exchanger`, `cooling_tower_effectiveness`, `pump_power_kw`, `darcy_weisbach_loss`, `manning_open_channel`, `broad_crested_weir_flow`, `npv_lifecycle_cost`
  * **Electrical:** `three_phase_current_a`, `three_phase_voltage_drop_pct`, `solve_dc_nodal`
  * **Spatial & Units:** Exact Hanan-grid 3D orthogonal A* clash-free router (`route_orthogonal_3d`), `aabb_clearance_mm`, `convert_unit`, `check_physical_sanity`, `batch_read_project`
* **`invariants.py`**: Unit conversions, datum alignment (`check_datum_alignment`), clearance checks (`aabb_clearance_mm`), ZIP integrity (`validate_zip_deliverable`), MCP tool-name sanitization (`sanitize_mcp_tool_name`), message compaction (`compact_tool_messages`), output snipping (`snip_tool_output`), memo citation checks (`audit_memo_citations`), and deliverable path extraction (`extract_expected_deliverables`).

---

## Dev-Set Ablations & Observed Milestones

All 10 test suites in `tests/test_invariants.py` pass (`python -m unittest discover -s tests -v`).

| Configuration | Task / Scope | Outcome | Notes |
|---|---|---|---|
| `plan-verify` (Baseline) | `data-hall-mep-routing` | `0.000` (`ERR_CLASH`, `19,503` clashes) | `2,904,033` in / `44,709` out tokens; no MCP tools; mismatched building geometry |
| `first-principles-ple` v1 | `data-hall-mep-routing` | `0.000` (`ERR_VALIDATE`) | `538,434` in / `15,405` out tokens (**-81.5%** input tokens); matched real building Z-datum |
| `first-principles-ple` (`2af8313`–`2f4ecfe`) | `fire-test-validation-memo` | **`1.000`** (`ok`, `73` requirements) | `1,730,000` in / `27,800` out on `gemini-3.1-flash-lite-preview` |
| `first-principles-ple` (cross-model dev) | `eor-review-corrections`, `landscape-sheet-revision`, `frame-extension-method`, `mv-conveyance-study`, `roof-deck-design`, `lv-cable-sizing` | Improved parseability & positive scores | `eor-review` parseable `0.059 -> 1.000` (`register_precision=1.000`); `landscape` `0.052 -> 0.078`; `frame-ext` `0.240`; `mv-conveyance` `0.046`; `roof-deck` `0.057`; `lv-cable` `0.082`; `data-center-site-model` IFC geometry `7/7 no_body -> 0/7 no_body` |

*(Final 29-task dev table and competition submission switch to `google-cloud/<id>` will be updated upon completion of the remaining dev evaluations.)*

---

## Repository Layout & Local Verification

```text
serve.py                  WebSocket harness (Preflight, Planner/Worker/Verifier, Post-Flight, API guards)
ep_formulas.py            18+ engineering solvers, 3D orthogonal A* router, batch reader
invariants.py             Pure-Python engineering invariants and deliverable auditors
tests/test_invariants.py  10-suite CI unit test suite
submission.yaml           Harness container specification (`REASONING_EFFORT: medium`)
taskbridge.py             Official PLE container WebSocket/MCP bridge
```

Verify locally or via GitHub Actions (`.github/workflows/ci.yml`):

```bash
python -m py_compile serve.py taskbridge.py invariants.py ep_formulas.py
python -m unittest discover -s tests -v
```
