# First-Principles PLE (`first-principles-ple`)

**Deterministic physics solvers (`ep_formulas.py`) and zero-token structural verification gates (`PREFLIGHT_PY` / `POSTFLIGHT_PY`) for engineering agents on Physical-Engineering's Last Exam (`$400,000`).**  
Built by Usman Bamidele (`@amazing200guy1-a11y`) · Stage 2 Model: `google-cloud/gemini-4-neon` (`REASONING_EFFORT: medium`, `MAX_OUTPUT_TOKENS: 32000`).

---

## Architecture Overview ("Brain + Spinal Cord")

Under PLE's scoring metric ($s = 0.4\,p + 0.6\,G\,O'$), a single broken hard constraint sets $G = 0$, capping item credit at $0.40$ or zeroing the task. **First-Principles PLE** pairs full LLM reasoning headroom (`140` worker turns, `16,384` token cap, `REASONING_EFFORT: medium`) with zero-token Python automation (`$0` preflight/post-flight + deterministic engineering kernels):

```mermaid
flowchart LR
    IN["Task Container + MCP"] --> PF["1. Zero-Token PREFLIGHT_PY\n(<=800 files, IFC/XLSX/DXF/PDF/DOCX)"]
    PF --> PL["2. Bounded Planner (<=3 turns)\nbatch_read & Revision Precedence"]
    PL --> WK["3. Solver Worker (<=140 turns)\nTurn-2 MCP Sweep + Turn-22 Guard\n/tmp/build_solution.py + ep_formulas.py"]
    WK --> PG["4. Zero-Token POSTFLIGHT_PY\nIFC Geom/H2-Z, XLSX Units, JSON, ZIP"]
    PG --> QA["5. Python QA Verifier (<=3 turns)\nPASS or Defect List (<=3x20 Repair)"]
```

| Layer | Role | Measured Impact |
|---|---|---|
| **`PREFLIGHT_PY` (`$0`)** | Inventories files, IFC units/elements, Excel headers, DXF layers, PDF/DOCX previews & builds `/tmp/project_digest.txt` | Cuts blind exploration; `plan-verify` baseline -> `v1` on `mep-routing` dropped `2.90M -> 538k` input tokens (`-81.5%`) |
| **`ep_formulas.py` (18 kernels)** | Deterministic thermo, fluids, structural/FEM, circuits, unit conversion, sanity bounds & Hanan-grid 3D orthogonal A* router | Eliminates mental-math & clash bugs; `16/16` unit tests in `tests/test_invariants.py` |
| **`POSTFLIGHT_PY` (`$0`)** | Audits deliverable presence, `ifcopenshell.validate` + `geom` + `H/2` Z-offset, STEP GUIDs, Excel `#REF!`/empty-sheet/col-shift/`60x` water-balance units, UFGS guide specs, template JSON parity, & register `>=22` rows | Catches `G=0` hard-gate defects at `$0` before QA Verifier; lifted `division-26`, `foundation-strategy`, `wind-diaphragm-shear` |
| **Stage-2 Pareto Controls** | `REASONING_EFFORT: medium`, timeout keeps `"low"` (never pops to `xhigh`), transient `429` preserves images, `20k` history compaction + prefix caching | **`60.4%` overall cache hit** across `24` saved trajectories (`20.26M / 33.56M` input tokens, up to **`83.3%`**) |

---

## Dev-Set Progress (Pre-`#29` / `#30` Cloud Snapshot)

- **Completed Dev Tasks:** `24 / 29` (`4` at **`1.0000`**, `18` nonzero, Sum = `5.8303`, Mean over 29 = `0.2010`)
- **Exact `1.0000` Passes:**
  - `shoring-design-verification` (`1.0000`, `152` steps)
  - `fire-test-validation-memo` (`1.0000`, `75` steps)
  - `fire-solve-convergence` (`1.0000`, `175` steps)
  - `fill-compaction-acceptance` (`1.0000`, `46` steps)
- **Top Partial Passes:** `footing-settlement-verification` (`0.4677`), `emergency-spillway-check` (`0.3514`), `frame-extension-method` (`0.2400`), `les-mesh-resolution` (`0.2195`).
- **Remaining 5 Heavy Electrical/Solar Tasks (`#30`):** Previously hit runner OOM (`exit 143` under `3 GB` zram); `.github/workflows/run_heavy.yml` now provisions `4 GB zram + 12 GB /mnt/swapfile` (`32 GB` total virtual memory).

---

## Repository Layout & Local Verification

```text
serve.py                  WebSocket harness (Preflight, Planner/Worker/Verifier, Post-Flight, loop/timeout guards)
ep_formulas.py            18 engineering solvers, Hanan-grid 3D orthogonal A* router, batch reader
invariants.py             Pure-Python engineering invariants and deliverable/STEP/placeholder auditors
tests/test_invariants.py  16-suite unit test suite (all passing)
submission.yaml           Harness container specification (google-cloud/gemini-4-neon, medium effort)
taskbridge.py             Official PLE container WebSocket/MCP bridge
.github/workflows/        CI invariant checks + heavy task matrix runner (32 GB zram+swap)
```

```bash
python -m py_compile serve.py taskbridge.py invariants.py ep_formulas.py
python -m unittest discover -s tests -v
```
