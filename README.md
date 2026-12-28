# First-Principles PLE (`first-principles-ple`)

> **Human-Inspired Engineering Agent Harness: Sensory Nerves · Brain · Spinal Cord · Muscle**

Built by Usman Bamidele (`@amazing200guy1-a11y`) for **Google - Agent Harness on Physical-Engineering's Last Exam ($400,000)**.

---

## The Problem in 10 Seconds

Asking a pure LLM to solve a 50-file engineering project is like asking your brain to throw a punch without nerves or muscles—it gets overloaded and hallucinates. In our baseline run on `data-hall-mep-routing` using Google's `plan-verify` starter, the AI burned **2,904,033 input tokens**, invented a `27 x 21 m` data hall with pipes floating at `Z = 102.8 m`, missed all `22` CRAH units, and produced **19,503 clashes (`score = 0.000`)**.

Instead of throwing bigger prompts at the problem, **`first-principles-ple`** mirrors **human motor control**—splitting high-level reasoning (cloud LLM) from deterministic sensing, typed translation, and fast CPU verification.

---

## Core Design: Human Anatomy Applied to AI Agents

Think of how the human body acts without burning conscious thought on raw physics:

| Human Anatomy | Natural Role | `first-principles-ple` Component | What It Actually Does |
|---|---|---|---|
| **Sensory Nerves** | Measures physical reality before any decision | **`PREFLIGHT_PY`** (`$0` tokens) | Reads real `.ifc` units/Z-datum, `.xlsx` sheets, and `.pdf`/`.docx` specs in `<2s` before Turn 1 |
| **The Brain** | High-level judgment & strategy | **LLM Roles (`Planner → Worker → QA`)** | Focuses purely on engineering decisions and building code logic—never manual arithmetic |
| **The Spinal Cord** | Translates brain intent into exact motor signals | **`run_formula` Typed Bridge** | Validates parameter names/units in JSON so a "slap" never misfires as a "fist" |
| **The Muscle** | Executes raw physical work at millisecond speed | **`ep_formulas.py` + `POSTFLIGHT_PY`** | Runs 18+ deterministic formulas, Hanan-grid 3D orthogonal A* routing, + `$0` IFC4/ZIP/DXF/Excel `#REF!` & `constraint_register` gates |

```mermaid
flowchart LR
    IN["Project Folder + MCP Tools"] --> SN["Sensory Nerves: PREFLIGHT_PY ($0 Tokens)"]
    SN --> BR["The Brain: LLM Planner & Worker"]
    BR <-->|Spinal Cord: Validated JSON| MUS["The Muscle: ep_formulas.py CPU Math"]
    BR --> PG["Muscle Check: POSTFLIGHT_PY ($0 Tokens)"]
    PG -->|Schema / Unit Error| BR
    PG -->|Clean| QA["Independent QA Verifier"]
    QA -->|PASS| OUT["Verified Engineering Deliverable"]
```

---

## Three Global Failures → How Our Solution Solves Each One

| Global Pure-LLM Failure | How `first-principles-ple` Solves It | Verified Proof |
|---|---|---|
| **1. Precision Hallucinations** *(invented coordinates, `mm` vs `m` mixups)* | **Sensory Nerves + Muscle Gate:** `PREFLIGHT_PY` locks real CAD datums before Turn 1; `POSTFLIGHT_PY` blocks broken IFC4 schemas & Excel `#REF!` errors before QA runs | Real building Z-datum matched; `ERR_VALIDATE` caught deterministically |
| **2. Runaway API Cost** *(3M–4M+ tokens wasted exploring & retrying)* | **Zero-Token Pre/Post-Flight + Typed Bridge:** Replaces `10–20` blind `ls`/probe turns with one `<2s` scan and millisecond CPU calls via `run_formula` | Input tokens cut **81.5%** (`2,904,033 → 538,434`); output cut **65.5%** (`44,709 → 15,405`) |
| **3. Data-Center Energy & Water Strain** *(megawatts & cooling water per million tokens)* | **GPU-to-CPU Offloading:** Moves arithmetic, bounding-box clash math, and file parsing off power-hungry GPU clusters onto lightweight local CPU kernels | **~5.4× fewer GPU tokens** required per engineering run |

---

## Logged Ablations & Testable Invariants

All 10 deterministic engineering invariant suites (`check_datum_alignment`, `aabb_clearance_mm`, `convert_unit`, `validate_zip_deliverable`, `sanitize_mcp_tool_name`, `compact_tool_messages`, 4-discipline formulas, `check_physical_sanity`, `route_orthogonal_3d`, `audit_memo_citations`, plus thermo/fluid/beam/truss/DC-nodal kernels) are verified in CI (`python -m unittest discover -s tests -v` — **10/10 passing**).

| Version | Task | Score & Status | Tokens (`In / Out`) | Takeaway |
|---|---|---|---|---|
| `plan-verify` (Baseline) | `data-hall-mep-routing` | `0.000` (`ERR_CLASH`, `19,503` clashes) | `2,904,033 / 44,709` | No MCP tools; hallucinated hall geometry |
| `first-principles-ple` v1 | `data-hall-mep-routing` | `0.000` (`ERR_VALIDATE`, hit RPD cap) | **`538,434 / 15,405`** | **-81.5% input cost**; real building matched; motivated `POSTFLIGHT_PY` |
| `first-principles-ple` v2+ | `fire-test-validation-memo` | **`1.000`** (`ok`, `73` verified reqs) | `1,730,000 / 27,800` | Zero-token PDF/DOCX extraction + memo citation audit |
| `first-principles-ple` v2+ | Cross-model dev sweep | `eor-review` parse `0.059 → 1.000`, `frame-ext` `0.240`, `mv-conveyance` `0.046`, `roof-deck` `0.057`, `lv-cable` `0.082` | Gemini Flash / Flash-Lite + NVIDIA Nemotron 120B (`enable_thinking=False`) | Verified `240s` cap, `REASONING_EFFORT: medium`, duplicate-call loop block, `2×12` surgical repair *(final 29-task table updated on completion)* |

---

## Repository Files

- `serve.py` — Full harness (`PREFLIGHT_PY`, `POSTFLIGHT_PY`, `run_formula` dispatcher, MCP client, Planner/Worker/QA, compaction)
- `ep_formulas.py` — 4-discipline deterministic engineering formulas injected into `/tmp/ep_formulas.py`
- `invariants.py` & `tests/test_invariants.py` — Pure-Python engineering invariants + CI test suite (`10/10` passing)
- `submission.yaml` & `taskbridge.py` — Official container contract & WebSocket relay
