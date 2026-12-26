# First-Principles PLE (`first-principles-ple`)

> **Compute-Frugal Engineering Agent Harness: Offloading 80%+ of Exploration, Math, and Verification from Cloud GPUs to Deterministic CPU Kernels.**

Built by Usman Bamidele (`@amazing200guy1-a11y`) for **Google - Agent Harness on Physical-Engineering's Last Exam ($400,000)**.

---

## The Problem in 10 Seconds

Handing a raw LLM a 50-file engineering project folder is like forcing your brain to physically throw a punch without nerves or muscles—it quickly fatigues and makes mistakes. In our baseline run on `data-hall-mep-routing` using Google's own `plan-verify` starter harness, the model burned **2,904,033 input tokens**, fabricated a `27 x 21 m` data hall with MEP drops floating at `Z = 102.8 m` (`Support_1` at `Z = 153.2 m`), missed all `22` CRAH consumers, and produced **19,503 geometric clashes (`score = 0.000`, `ERR_CLASH`)**—while claiming full compliance.

**`first-principles-ple`** fixes this by strictly separating **high-level engineering reasoning** (cloud LLM) from **sensory parsing, typed dispatch, and deterministic verification** (millisecond CPU Python).

---

## Core Design: From Motor Control to Compute-Frugal Agents

Just as the human body never wastes conscious brainpower computing muscle fiber contractions, an engineering harness should never waste GPU inference on file discovery, raw arithmetic, or schema validation:

| Biological System | Role in Action | `first-principles-ple` Component | What It Eliminates |
|---|---|---|---|
| **Sensory Nerves** | Captures exact physical reality before any decision | **`PREFLIGHT_PY`** (`<2s`, **$0 LLM tokens**): scans `.ifc` units/Z-datum/bounding boxes, `.xlsx` sheets, `.pdf`/`.docx` specs before Turn 1 | Stops `10–20` wasted exploratory LLM turns and fabricated building coordinates |
| **The Brain** | Pure strategic planning & engineering judgment | **LLM Roles (`Planner` → `Worker` → `QA`)**: focuses strictly on code-clause logic, trade-offs, and solver synthesis | Relieves context bloat and "fatigue hallucinations" on long-horizon tasks |
| **The Spinal Cord** | Translates high-level intent into safe, exact motor signals | **`run_formula` Typed Dispatcher** (`serve.py`): validates parameter names, types, and physical bounds via JSON tool schemas | Stops raw syntax slips and silent unit mismatches (`mm` vs `m`, `kips` vs `kN`) |
| **The Muscle** | Executes precise physical force at millisecond speed | **`ep_formulas.py` + `POSTFLIGHT_PY`**: deterministic physics/math solvers + `ifcopenshell.validate`, ZIP & Excel `#REF!` audits at **$0** | Catches broken schemas, formula errors, and unit drift before paying for QA |

---

## Architecture (Performance-Cost Pareto Pipeline)

```mermaid
flowchart LR
    T["Task Container + MCP Servers"] --> PF["Sensory Nerve: PREFLIGHT_PY\n($0 Tokens: IFC, Excel, PDF/DOCX Scan)"]
    PF --> PL["Brain (Planner)\nRead-Only + MCP Tools"]
    PL --> WK["Brain (Worker)\nSolvers + Typed run_formula"]
    WK <-->|Spinal Cord: Validated JSON| MUS["Muscle: ep_formulas.py\n4-Discipline CPU Math Kernels"]
    WK --> PO["Muscle Gate: POSTFLIGHT_PY\n($0 Tokens: IFC4, ZIP, Excel #REF!, py_compile)"]
    PO -->|Fail at $0 Verifier Cost| WK
    PO -->|Pass| QA["Brain (Independent QA)\nPython-Backed Physics & Coverage Audit"]
    QA -->|Actionable Defects| WK
    QA -->|PASS| OUT["Verified Deliverables + Compact Telemetry"]
```

---

## Why This Matters Beyond the Benchmark: Cost, Hallucination & Data-Center Footprint

Running pure-LLM agent loops across 50-file engineering packages causes **three compounding failures**:

1. **Precision Hallucinations:** LLMs asked to eyeball 3D coordinates and unit conversions silently confuse `mm` with `m` or fabricate geometry (`Z = 102.8 m`, `19,503` clashes).
2. **Runaway API Cost:** Burning **2.9M–4M+ tokens per task** destroys Stage 2 Performance-Cost Pareto competitiveness and makes real-world engineering deployment unaffordable.
3. **Global Data-Center Energy & Water Strain:** Every million wasted inference tokens consumes massive data-center GPU electricity and evaporative cooling water. Offloading exploration, physics math, and schema validation to millisecond CPU scripts cut input tokens by **81.5%** (`2,904,033` → `538,434`) and output tokens by **65.5%** (`44,709` → `15,405`) in our logged `data-hall-mep-routing` ablation—proving a scalable path toward sustainable, compute-frugal AI engineering.

---

## 6 Testable Engineering Invariants (`invariants.py` + `tests/test_invariants.py`)

| # | Invariant | What It Prevents | Verification |
|---|---|---|---|
| **1** | **Zero-Token Ground-Truth Extraction** | Exploratory turn waste and coordinate guessing | `PREFLIGHT_PY` extracts IFC, Excel, PDF & DOCX metadata pre-Turn 1 |
| **2** | **Fail-Closed Schema Gate** | Silent `ERR_VALIDATE` (`IfcMeasureWithUnit` errors) & broken spreadsheets | `POSTFLIGHT_PY` enforces `ifcopenshell.validate()`, `py_compile`, `zipfile`, and Excel `#REF!` checks |
| **3** | **Coordinate Datum & Scale Lock** | Hallucinated Z-datums (`102.8 m`) and `1000x` `mm <-> m` drift | `check_datum_alignment()` & `convert_unit()` |
| **4** | **3D AABB Clash & Clearance Bound** | Sprinkler (`460 mm`) and tray-busway (`300 mm`) violations | `aabb_clearance_mm()` exact Euclidean & overlap checks |
| **5** | **Full MCP Protocol Integration** | Skipping CAD/spreadsheet/doc servers (`[WARN] mcp`) | `MCPServer` direct binding + `mcp_find`/`mcp_call` catalog |
| **6** | **Compact-Context Cost Ceiling** | Context overflow and GPU token waste | `compact_tool_messages()` bounds stale tool payloads at `COMPACT_AT_TOKENS` |

---

## Controlled Ablations (Logged Real Runs)

| Harness Version | Task | Outcome / Telemetry | Key Finding |
|---|---|---|---|
| `plan-verify` (Starter Baseline) | `data-hall-mep-routing` | `0.000` (`ERR_CLASH`, `19,503` clashes, `2,904,033` in / `44,709` out) | No MCP tools; fabricated building geometry |
| `first-principles-ple` v1 (+MCP + Preflight) | `data-hall-mep-routing` | `0.000` (`ERR_VALIDATE`, `6` IFC4 schema violations; `538,434` in / `15,405` out, hit 500 req/day quota) | **-81.5% input tokens**; matched real building; exposed need for `POSTFLIGHT_PY` IFC validator |
| `first-principles-ple` v2 (+Spinal Cord `run_formula` + `POSTFLIGHT_PY` + PDF/Excel) | Full 29-task dev sweep | *Next scheduled evaluation* | Adds typed `ep_formulas.py` bridge, IFC4/Excel/ZIP post-flight gate, and turn caps |

---

## Repository Layout

| File | Purpose |
|---|---|
| `serve.py` | Main WebSocket harness (`PREFLIGHT_PY`, `POSTFLIGHT_PY`, `run_formula` dispatcher, MCP client, Planner/Worker/QA, compaction) |
| `ep_formulas.py` | 4-discipline deterministic engineering math kernels injected into `/tmp/ep_formulas.py` |
| `invariants.py` | Pure-Python engineering invariant validators (`check_datum_alignment`, `aabb_clearance_mm`, `convert_unit`, ZIP audit) |
| `tests/test_invariants.py` | Automated CI test suite (`7/7` invariants verified) |
| `.github/workflows/ci.yml` | GitHub Actions CI verifying syntax, `submission.yaml`, and all tests |
| `taskbridge.py` | Official PLE WebSocket & container bridge |
| `submission.yaml` | Model & entrypoint specification (`google-cloud/gemini-3.8-flash` for Stage 2) |

Run tests locally:
```bash
python -m unittest discover -s tests -v
```
