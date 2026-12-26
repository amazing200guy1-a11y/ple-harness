# First-Principles PLE (`first-principles-ple`)

> **Deterministic Zero-Token Preflight & Closed-Loop Engineering QA Harness for Physical-Engineering's Last Exam (PLE).**

Built by Usman Bamidele (`@amazing200guy1-a11y`) for the **Google - Agent Harness on Physical-Engineering's Last Exam ($400,000)** competition.

---

## The Problem in 10 Seconds

Handing a raw LLM a 50-file engineering project folder is like sending a junior engineer onto a construction site without a tape measure. In our baseline run on `data-hall-mep-routing` using Google's own `plan-verify` starter harness, the agent burned **2,904,033 input tokens**, hallucinated a completely fabricated `27 x 21 m` data hall with MEP drops floating at `Z = 102.8 m` (`Support_1` at `Z = 153.2 m`), missed all `22` CRAH consumers, and produced **19,503 geometric clashes (`score = 0.000`, `ERR_CLASH`)**—while confidently reporting full compliance.

**`first-principles-ple`** solves this using a **Brain → Spinal Cord → Muscle** architecture:
- **Sensory Nerve (`PREFLIGHT_PY`):** Scans `.ifc`, `.xlsx`, `.pdf`, and `.docx` files in `<2s` at **$0 LLM tokens** before Turn 1.
- **The Brain (LLM Planner / Worker / QA):** Handles high-level engineering judgment only—never wasting GPU inference on manual arithmetic or directory guessing.
- **The Spinal Cord (`run_formula` Typed Dispatcher):** Translates structured LLM intent into validated, unit-checked function calls so the Brain never misfires raw syntax.
- **The Muscle (`ep_formulas.py` + `POSTFLIGHT_PY`):** Executes verified physics/CAD/Excel equations on millisecond CPU kernels and fails closed on IFC4 schema, Excel `#REF!` / `#DIV/0!`, or ZIP errors before spending a single Verifier token.

**Data-Center & Pareto Sustainability Impact:** In our logged baseline vs. v1 comparison on `data-hall-mep-routing`, offloading exploration and deterministic validation cut input tokens by **81.5%** (`2,904,033` → `538,434`) and output tokens by **65.5%** (`44,709` → `15,405`)—directly lowering Stage 2 API cost while reducing GPU electricity and data-center cooling water per solved engineering task.

---

## Architecture (Performance-Cost Pareto Design)

```mermaid
flowchart LR
    T["Task Container + MCP Servers"] --> PF["Zero-Token Preflight (PREFLIGHT_PY)\nIFC Datum/Units, Excel Schemas, File Map"]
    PF --> PL["Role 1: Principal Planner\n(Read-Only + MCP Tools)"]
    PL --> WK["Role 2: Engineering Worker\n(Python Solvers + MCP + Strict Units)"]
    WK --> PO["Zero-Token Post-Flight Gate (POSTFLIGHT_PY)\nifcopenshell.validate + py_compile + ZIP"]
    PO -->|Fail at $0 Verifier Cost| WK
    PO -->|Pass| QA["Role 3: Independent Python QA Verifier\n(AABB Clashes, Coverage, Recomputed Math)"]
    QA -->|Actionable Defects| WK
    QA -->|PASS| OUT["Verified Deliverables + Compact Telemetry"]
```

---

## 6 Testable Engineering Invariants (`invariants.py` + `tests/test_invariants.py`)

| # | Invariant | What It Prevents | Verification |
|---|---|---|---|
| **1** | **Zero-Token Ground-Truth Extraction** | Exploratory LLM turn waste (`-10..20` turns) and dimension guessing | `PREFLIGHT_PY` extracts IFC units, `IfcProduct` counts, XYZ placements & Excel schemas pre-Turn 1 |
| **2** | **Fail-Closed Schema Gate** | Silent `ERR_VALIDATE` (`IfcMeasureWithUnit` inside `IfcUnitAssignment`) | `POSTFLIGHT_PY` executes `solution.py`, `ifcopenshell.validate()`, and `zipfile` checks at `$0` |
| **3** | **Coordinate Datum & Scale Lock** | Hallucinated Z-datums (`Z = 102.8 m`) and `1000x` `mm <-> m` errors | `check_datum_alignment()` & `convert_unit()` bounded tolerance checks |
| **4** | **3D AABB Clash & Clearance Bound** | Sprinkler obstruction (`460 mm`) & tray-busway separation (`300 mm`) violations | `aabb_clearance_mm()` exact Euclidean & penetration depth checks |
| **5** | **Full MCP Protocol Integration** | Skipping spreadsheet/CAD/doc/email servers (`[WARN] mcp` in baseline) | `MCPServer` direct function binding or `mcp_find`/`mcp_call` catalog (`<= 128` tools) |
| **6** | **Compact-Context Cost Ceiling** | Token blowup (`3M+` tokens) destroying Stage 2 Pareto ranking | `compact_tool_messages()` bounds stale tool payloads cleanly at `COMPACT_AT_TOKENS` |

---

## Controlled Ablations (Logged Real Runs)

| Harness Version | Task | Outcome / Failure Mode | Notes |
|---|---|---|---|
| `plan-verify` (Starter Baseline) | `data-hall-mep-routing` | `0.000` (`ERR_CLASH`, `19,503` clashes, `2.90M` in / `44.7k` out tokens) | No MCP wiring; fabricated hall coordinates |
| `first-principles-ple` v1 (+MCP + Preflight) | `data-hall-mep-routing` | `0.000` (`ERR_VALIDATE`, `6` IFC4 EXPRESS unit errors; `0` clashes reached before schema halt) | Real building matched; exposed need for `ifcopenshell.validate` gate |
| `first-principles-ple` v2 (+Zero-Token Post-Flight Gate + Token Diet) | Full 29-task dev sweep | *In evaluation* | Adds `POSTFLIGHT_PY` + compact history + turn caps |

---

## Repository Layout

| File | Purpose |
|---|---|
| `serve.py` | Main WebSocket harness (`PREFLIGHT_PY`, `POSTFLIGHT_PY`, MCP client, Planner/Worker/QA Verifier, compaction) |
| `invariants.py` | Reusable pure-Python engineering invariant checks (`aabb_clearance_mm`, `convert_unit`, `check_datum_alignment`, ZIP/voltage-drop math) |
| `tests/test_invariants.py` | Automated `pytest` suite verifying all 6 engineering invariants |
| `.github/workflows/ci.yml` | GitHub Actions CI verifying syntax, `submission.yaml` schema, and `pytest` |
| `taskbridge.py` | Official PLE WebSocket & container bridge |
| `submission.yaml` | Model & entrypoint specification (`google-cloud/gemini-3.8-flash` for Stage 2) |

Run tests locally:
```bash
pytest -v
```
