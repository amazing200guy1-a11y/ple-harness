# First-Principles PLE (`first-principles-ple`)

**Deterministic physics solvers (`ep_formulas.py`) and zero-token structural verification gates (`PREFLIGHT_PY` / `POSTFLIGHT_PY`) for engineering agents on Physical-Engineering's Last Exam (`$400,000`).**  
Built by Usman Bamidele (`@amazing200guy1-a11y`) · Stage 2 Target: `google-cloud/gemini-4-neon` (`REASONING_EFFORT: medium`, `MAX_OUTPUT_TOKENS: 32000`).

---

## The Problem in 10 Seconds

Handing a 50-file licensed-engineering brief to an unconstrained LLM leads straight to PLE's **binary hard-constraint cliff (`G = 0`)** in $s = 0.4\,p + 0.6\,G\,O'$. In our initial baseline on `data-hall-mep-routing` (`plan-verify`), the pure LLM burned **2,904,033 input tokens**, hallucinated a building at `Z = 102.8 m`, and generated **19,503 clashes (`score = 0.000`)**. Across later dev trajectories, we caught agents silently writing **393/393 un-evaluated `openpyxl` Excel formulas** (read as `None` by `data_only=True` graders), extruding 3D IFC racks at $Z = H/2$, and busting prompt caches every turn via per-turn compaction.

**Plain-English Fix ("Brain + Spinal Cord"):** `first-principles-ple` gives the LLM brain full reasoning headroom (`140` turns, `16,384` max turn tokens, `REASONING_EFFORT: medium`) while offloading mechanical perception, math, and hard-gate validation to zero-token Python reflexes (`$0` `PREFLIGHT_PY`, `ep_formulas.py`, `$0` `POSTFLIGHT_PY`, and a `6`-turn deliverable-first QA Verifier).

---

## Before vs. After Impact Card

| Dimension | Unconstrained / Pre-Audit Baseline | `first-principles-ple` (Final Hardened Harness) |
|---|---|---|
| **File & CAD Ingestion** | Burns 10–20 turns browsing folders or overflows on raw PDFs | **`PREFLIGHT_PY` (`$0`):** Indexes `<=800` files, IFC units/elements, Excel headers, DXF layers & PDF/DOCX previews before Turn 1 (`-81.5%` input on v1 `mep-routing`) |
| **Engineering Math & Routing** | Mental arithmetic in prose; coordinate & unit drift | **`ep_formulas.py` (18 kernels):** Verified thermo, fluids, structural/FEM, circuits, sanity bounds & Hanan-grid 3D A* router (**18/18** passing CI tests) |
| **Hard-Gate Shield ($G=1$)** | Un-evaluated `openpyxl` formulas (`393/393 None`), IFC `H/2` Z-offsets, shifted XLSX cols, ZIP-inner mismatches | **`POSTFLIGHT_PY` (`$0`) + 6-Turn Deliverable-First Verifier:** Zero-dependency XML formula-cache check, `ifcopenshell.geom` `H/2` Z-check, STEP GUIDs, ZIP-inner parity, `60×` unit check |
| **Prefix Cache & Cost Control** | Per-turn compaction broke prefix cache (`2.6%–54.4%` hits) & shredded working memory; timeout popped effort to `xhigh` | **Batched `110k`/`48k` Checkpoints + `"low"` Timeout Lock:** Controlled A/B jumps across `#31–#33`: `emergency-spillway` **`32.1%→73.9%`** cached (`0.3514→0.4595`), `mv-conveyance` **`54.4%→89.0%`** (`0.0462→0.0594`), `seismic-diaphragm` **`0.0000→0.1176`** (`88.9%` cached), `roof-deck` **`0.0571→0.1000`** (`88.1%` cached), `foundation-strategy` **`0.0625→0.1625`** (`+160%`), plus `74.2%–77.7%` Google Gemini vision cache (`#32`) |

---

## Architecture Pipeline

```mermaid
flowchart LR
    IN["Task Container + MCP"] --> PF["1. Zero-Token PREFLIGHT_PY\n(<=800 files, IFC/XLSX/DXF/PDF/DOCX)"]
    PF --> PL["2. Bounded Planner (<=3 turns)\nbatch_read & Revision Precedence"]
    PL --> WK["3. Solver Worker (<=140 turns)\nTurn-2 MCP Sweep + Turn-22 Guard\n/tmp/build_solution.py + ep_formulas.py"]
    WK --> PG["4. Zero-Token POSTFLIGHT_PY\nZIP-Inner Parity, IFC H/2, XLSX XML <v>"]
    PG --> QA["5. Deliverable-First QA Verifier (<=6 turns)\nPASS or Defect List (<=3x20 Repair)"]
```

---

## 18 Verifiable Engineering Invariants (`tests/test_invariants.py` — 18/18 Passing)

1. **Source Compilation:** `serve.py`, `taskbridge.py`, `invariants.py`, `ep_formulas.py` compile cleanly.
2. **Z-Datum Alignment:** Rejects hallucinated elevations / `1000×` mm-vs-m drift.
3. **3D AABB Clearance & Clash:** Exact signed millimeter separation between 3D bounding boxes.
4. **Unit & Voltage Drop Determinism:** Exact SI/IP conversions and IEEE voltage-drop bounds.
5. **ZIP Deliverable Integrity:** Blocks empty or corrupt archives.
6. **MCP Naming & Compaction Ceiling:** Enforces `<=64`-char OpenAI tool identifiers and safe compaction bounds.
7. **Core Discipline Kernels:** Verifies Terzaghi bearing, consolidation settlement, equilibrium, Darcy-Weisbach, NPV, and 3-phase current/voltage drop.
8. **Physical Sanity & 3D Hanan-Grid A* Router:** Blocks `NaN`/unphysical efficiencies/FS `<1` and verifies clash-free orthogonal 3D routes.
9. **Output Snipping, Memo Citations & `batch_read`:** Enforces citation + quantified-unit density and folder digestion.
10. **Thermo/Fluid/FEM/Circuit Solvers:** Validates LMTD, cooling tower effectiveness, pump kW, Manning channel, weir flow, beam deflection, 2D truss stiffness, and DC nodal voltages.
11. **Deliverable Extraction, ZIP Path Safety & JSON Stubs:** Blocks `'../'`/`'/'` ZIP paths and zeroed stub JSON payloads.
12. **Prompt Templates & Embedded Scripts:** AST-verifies `PREFLIGHT_PY`, `POSTFLIGHT_PY`, and formatted `PLANNER`/`WORKER`/`VERIFIER`.
13. **Pure-Python STEP IFC & Placeholder Guards:** Validates 22-char `IfcGloballyUniqueId`, dangling `#ID` refs, STEP syntax, and stub tokens.
14. **Late-Page PDF Triage & JSON Ingestion:** Surfaces late-page General Notes, schedules, and revisions.
15. **Stage-2 Pareto Bounds & Doc Audits:** Enforces `140`-turn / `16,384`-token Worker headroom, Turn-2 MCP sweep, Turn-22 PDF-loop cutoff, and `_audit_doc_text`.
16. **IFC `H/2` Z-Check, Excel/UFGS/Model Resilience:** Guards `H/2` Z-offset, empty sheets, column shifts, `60×` water-balance units, UFGS guide specs, `_NIM_FALLBACKS`, `"low"` timeout lock, and `429` vision preservation.
17. **ZIP-Inner Parity, 6-Turn Deliverable-First Verifier & Cache-Safe Compaction:** Checks deliverables inside `.zip`, enforces Turn-1 deliverable audit, protects UFGS English, and bans per-turn prefix mutation.
18. **Un-Evaluated Excel Formula XML Audit, Unblocked Edit→Rerun & CAD Image Auto-Scaling:** Catches missing `<v>` formula caches (`count_unevaluated_xlsx_formulas`), clears `bash` dedup on `write_file`, and scales `>1.5 MB` CAD PNGs to `<=2048px`.

---

## Final Dev-Set Verified Results (`24 / 29` Completed, Free Proxy Models)

- **Exact `1.0000` Passes (`4` tasks):** `shoring-design-verification`, `fire-test-validation-memo`, `fire-solve-convergence`, `fill-compaction-acceptance`.
- **Strong Partial Passes (`0.20–0.99`, `4` tasks):** `footing-settlement-verification` (**`0.4677`**), `emergency-spillway-check` (**`0.4595`**, up from `0.3514` in `#31`), `frame-extension-method` (`0.2400`), `les-mesh-resolution` (`0.2195`).
- **Additional Nonzero Passes (`11` tasks):** `foundation-strategy` (**`0.1625`**, `+160%` in `#31`), `seismic-diaphragm-shear` (**`0.1176`**, up from `0.0000` in `#33`, `88.9%` cached), `roof-deck-design` (**`0.1000`**, `+75%` in `#33`, `88.1%` cached), `engineers-estimate-check` (`0.0870`), `landscape-sheet-revision` (`0.0779`), `division-26-specifications` (`0.0682`), `cooling-water-flush-plan` (`0.0667`), `mv-conveyance-study` (**`0.0594`**, `+28%` in `#31`, `89.0%` cached), `lv-cable-sizing` (`0.0364`), `eor-review-corrections` (`0.0275`), `wind-diaphragm-shear` (`0.0222`).
- **Totals (`24` completed, `19` nonzero — `79.2%` nonzero rate):** **Sum = `6.2120`** · **Mean over 29 = `0.2142`** · **Prefix Cache Hit Rate = `73.7%` overall** (`38.90M / 52.78M` input tokens, peaking at **`89.0%`** on `mv-conveyance-study`, **`88.9%`** on `seismic-diaphragm-shear`, **`88.1%`** on `roof-deck-design`, and **`74.2%–77.7%`** on Google Gemini `#32`).
- **Transparent Host Ceiling (`5` tasks):** The 5 multi-service electrical/solar workspace tasks (3,051-file OpenProject + Nextcloud + Roundcube + Wiki Docker stacks) hit Harbor's startup `HealthcheckError` / `exit 143` on free 4-vCPU / 16-GB GitHub runners before `serve.py` launched.

---

## Local Verification

```bash
python -m py_compile serve.py taskbridge.py invariants.py ep_formulas.py
python -m unittest discover -s tests -v
```
