# First-Principles PLE (`first-principles-ple`)

**Deterministic physics solvers and zero-token structural verification gates for engineering agents on Physical-Engineering's Last Exam (`$400,000`).**  
Built by Usman Bamidele (`@amazing200guy1-a11y`).

---

## The Problem in 10 Seconds

Handing a 50-file engineering project to a pure LLM without verification tools produces catastrophic geometry and unit errors. In our baseline run on `data-hall-mep-routing` using Google's `plan-verify` starter, the model burned **2,904,033 input tokens**, fabricated a building at `Z = 102.8 m`, missed all `22` CRAH units, and generated **19,503 clashes (`score = 0.000`)**.

Under PLE's grading equation ($s = 0.4\,p + 0.6\,G\,O'$), breaking even **one** hard constraint sets $G = 0$, capping credit at $0.40$ or zeroing the task (`ERR_VALIDATE`, `EXTRACTION_FAILED`, `ERR_NO_SUBMISSION`). Meanwhile, leaving gateway `reasoning_effort` at `xhigh`/`max` spends $3\text{--}10\times$ more tokens without catching schema or unit defects.

**Plain-English Summary:** `first-principles-ple` stops the AI from guessing math or drowning in raw files. Before the AI sees turn 1, a Python script extracts real dimensions and file schemas at zero token cost (`PREFLIGHT_PY`); during execution, equations run deterministically in Python (`ep_formulas.py`); and before turning anything in, a zero-token validator (`POSTFLIGHT_PY`) catches broken 3D IFC files, spreadsheet errors, and missing deliverables.

---

## Before vs. After Impact Card

| Dimension | Unconstrained Pure-LLM (`plan-verify` Baseline) | `first-principles-ple` (Closed-Loop Architecture) |
|---|---|---|
| **File & CAD Ingestion** | Burns 10–20 turns browsing folders or reads raw `%PDF` binaries (`413` overflow) | **`PREFLIGHT_PY` (`$0`):** Indexes `<=160` files, IFC units/Z-datum, Excel sheets, PDF/DOCX & DXF layers before Turn 1 |
| **Engineering Math** | Mental arithmetic in prose; prone to unit mix-ups & coordinate drift | **`ep_formulas.py` (`run_formula`) + SciPy:** 18 deterministic kernels & Hanan-grid 3D A* orthogonal router |
| **Hard-Gate Protection ($G=1$)** | Submits broken IFCs, missing ZIP deliverables, or `#REF!` spreadsheets | **`POSTFLIGHT_PY` (`$0`) + QA Verifier:** Blocks empty/stub ZIPs, `ifcopenshell.geom` failures & loop exits |
| **Verified Baseline Reduction** | `2,904,033` in / `44,709` out (`0.000`, `19,503` clashes) | **`538,434` in (-81.5%) / `15,405` out (-65.5%)** on `v1`; **`1.000`** on `fire-test-validation-memo` |

---

## Architecture Diagrams

### 1. End-to-End Execution Pipeline

```mermaid
flowchart LR
    IN["Task Container + MCP Tools"] --> PF["1. Zero-Token PREFLIGHT_PY\n(IFC / XLSX / DXF / PDF / DOCX)"]
    PF --> PL["2. Bounded Planner (<= 3 turns)\nbatch_read & Revision Precedence"]
    PL --> WK["3. Solver Worker (<= 30 turns)\n/tmp/build_solution.py + ep_formulas.py"]
    WK --> PG["4. Zero-Token POSTFLIGHT_PY\nSchemas, Geometry, Stubs & JSON"]
    PG --> QA["5. Python QA Verifier (<= 3 turns)\nPASS or Defect List"]
```

### 2. Zero-Token Gate & Surgical Repair Loop

```mermaid
flowchart TD
    D["Deliverable Written on Disk"] --> E{"Expected Path & Non-Empty?"}
    E -->|No| F["Inject Fix Instruction (2x12 budget)"]
    E -->|Yes| IFC{"IFC4 Schema + Geom Tessellation + JSON Valid?"}
    IFC -->|No| F
    IFC -->|Yes| TAB{"ZIP / XLSX #REF! / DXF Keys / Register >=22 Clean?"}
    TAB -->|No| F
    TAB -->|Yes| VER["Independent QA Verifier Runs Python Audit"]
    VER -->|Defects| F
    VER -->|PASS| SUB["Final Deliverable Ready for Grader"]
    F --> D
```

---

## 10 Numbered Verifiable Engineering Invariants

Verified automatically on every commit in `tests/test_invariants.py` (`python -m unittest discover -s tests -v` — **10/10 passing**):

1. **Source Integrity:** `serve.py`, `taskbridge.py`, `invariants.py`, and `ep_formulas.py` compile cleanly with zero syntax errors.
2. **Datum Alignment (`check_datum_alignment`):** Rejects mismatched building origins or hallucinated Z-elevations against ground-truth IFC/project datums.
3. **AABB Clearance & Clash (`aabb_clearance_mm`):** Computes exact 3D bounding-box clearances across mechanical/structural obstacles in millimeters.
4. **Unit & Voltage Drop Determinism (`convert_unit`, `three_phase_voltage_drop_pct`):** Enforces exact SI/IP conversions and IEEE voltage-drop bounds.
5. **Deliverable ZIP Integrity (`validate_zip_deliverable`):** Blocks empty archives, missing inner files, and un-evaluated formula cells before submission.
6. **MCP Naming & Compaction (`sanitize_mcp_tool_name`, `compact_tool_messages`):** Prevents API tool-schema collisions and keeps conversation context within bounds.
7. **Core Engineering Formulas (`terzaghi_bearing_capacity`, `darcy_weisbach_loss`, `npv_lifecycle_cost`):** Verifies geotechnical, fluid friction, and life-cycle cost kernels against analytical values.
8. **Physical Sanity & 3D A* Routing (`check_physical_sanity`, `route_orthogonal_3d`):** Blocks non-physical outputs and verifies clash-free orthogonal routing on a 3D Hanan grid.
9. **Output Snipping & Memo Citations (`snip_tool_output`, `audit_memo_citations`, `extract_expected_deliverables`):** Enforces document citation grounding and deliverables extraction.
10. **Multi-Discipline Solver Suite (`lmtd_heat_exchanger`, `cooling_tower_effectiveness`, `pump_power_kw`, `manning_open_channel`, `broad_crested_weir_flow`, `simply_supported_beam`, `solve_2d_truss`, `solve_dc_nodal`):** Validates heat transfer, open-channel hydraulics, 2D structural truss stiffness matrices, and DC circuit nodal analysis.

---

## Dev-Set Ablations & Cross-Model Milestones

| Configuration | Task / Scope | Outcome | Measured Evidence |
|---|---|---|---|
| `plan-verify` (Baseline) | `data-hall-mep-routing` | `0.000` (`ERR_CLASH`) | `2,904,033` in / `44,709` out; `19,503` clashes |
| `first-principles-ple` v1 | `data-hall-mep-routing` | `0.000` (`ERR_VALIDATE`) | `538,434` in (**-81.5%**) / `15,405` out (**-65.5%**); Z-datum aligned |
| `first-principles-ple` (`2af8313`–`2f4ecfe`) | `fire-test-validation-memo` | **`1.000`** (`ok`) | `1,730,000` in / `27,800` out; `73` verified requirements on `gemini-3.1-flash-lite-preview` |
| `first-principles-ple` (Cross-model) | Multi-task dev set (`Gemini` + `NVIDIA Nemotron 120B`) | Verified improvements | `eor-review` parseable `0.059 -> 1.000` (`register_precision=1.000`); `landscape` `0.052 -> 0.078`; `frame-ext` `0.240`; `mv-conveyance` `0.046`; `roof-deck` `0.057`; `lv-cable` `0.082`; `data-center-site-model` `7/7 no_body -> 0/7 no_body` |

*(Final 29-task dev table and `google-cloud/<id>` submission config will be updated upon completion of all remaining dev evaluations.)*

---

## Repository Layout & Local Verification

```text
serve.py                  WebSocket harness (Preflight, Planner/Worker/Verifier, Post-Flight, loop/timeout guards)
ep_formulas.py            18+ engineering solvers, 3D orthogonal A* router, batch reader
invariants.py             Pure-Python engineering invariants and deliverable auditors
tests/test_invariants.py  10-suite CI unit test suite
submission.yaml           Harness container specification (REASONING_EFFORT: medium)
taskbridge.py             Official PLE container WebSocket/MCP bridge
```

```bash
python -m py_compile serve.py taskbridge.py invariants.py ep_formulas.py
python -m unittest discover -s tests -v
```
