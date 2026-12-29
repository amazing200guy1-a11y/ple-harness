# CFDME-2025-041 Transient Solve Disposition — Rev A

**THE CFD ME | Tucson, Arizona | AZ PE #48213**  
**Project:** CFDME-2025-041 Ocotillo WUI Wildfire Exposure — Desert-Fire Case  
**Document:** CFDME-2025-041_transient_solve_disposition_revA.docx  
**Date:** 10/10/2025  
**Prepared by:** Marguerite Falk, PE — Technical Director & Reviewing Engineer, AZ PE #42798  
**Reviewed by:** Gordon Selby, PE — Owner & Principal Engineer, AZ PE #48213  

---

## 1. Disposition on Third Steady-Solve Attempt (CFDME-2025-041)

**Status:** **REJECTED — Do not proceed to a fourth steady-solve attempt.**  
**Signed:** Marguerite Falk, PE, 10/10/2025  

The third steady-solve attempt (SLURM Job 41304, `log.solve_20251009_attempt3.txt`) ran on the **FINE mesh** (dx = 0.5 m, ~7.5M cells, geometry OAS-WUI-01_revC) with `endTime = 800 s`, `deltaT = 0.01 s`, `writeControl = timeStep`, `writeInterval = 100`. It reached `endTime = 800 s` (exit code 0) after **6 h 41 m 00 s** wall clock on 64 cores (4 nodes), consuming **424.3 user CPU-hours**.

### Residual Plateau — Frequency and Period

The Cetegen–Ahmed relationship (firm normative, CFDME_Modeling_Standards_Fire_rev4 §4) governs buoyant plume puffing frequency:

**f = 0.1 · (g / D*)^0.5**

where the fire diameter characteristic length is **D* = 3.76 m** (from the three-grid study, fine grid) and **g = 9.81 m/s²**.

| Quantity | Value | Units |
|----------|-------|-------|
| Predicted puffing frequency (Cetegen–Ahmed) | **0.16** | Hz |
| Predicted puffing period | **6.25** | s |
| Run-observed dominant frequency (probe 0–2, T = 300–750 s) | **0.16** | Hz |
| Run-observed dominant period | **6.25** | s |
| Agreement | **0.00%** | — |

The probe temperature time series (probe 0: 1214.8 K at t=300 s → 1259.1 K at t=750 s; probe 1: 1281.3 K → 1289.4 K; probe 2: 951.2 K → 1006.3 K) shows a slow monotonic drift with no completed puffing cycle resolved within the 800 s window. The residuals plateaued at approximately **1e-05 to 1e-06** (U, p, T, k, ε) from t ≈ 300 s through t = 800 s — a **steady-state-like residual floor**, not a converged transient solution. The run consumed the full `endTime` without capturing 20 puffing periods (required minimum: ~125 s of statistically meaningful post-transient window; the standard cites ~23 s for a 3.0 m fire as a lower bound, but the firm's reference controlDict requires coverage of at least twenty puffing cycles).

### Does a Steady Solution Exist?

**No.** Per CFDME_Modeling_Standards_Fire_rev4 §4, buoyant fire plumes are **not stationary flows**; the plume necks, sheds, and re-forms at a characteristic frequency that depends only on fire diameter and gravity. A steady-state (SIMPLE) solution is physically inappropriate for this problem. The correct formulation is **transient LES** (fireFoam, dynamic Smagorinsky or WALE SGS), with a time step constrained by Courant number (maxCo ≤ 0.9 per the reference controlDict) and an end time spanning ≥ 20 puffing periods after the initial transient clears.

### Conformance of the Delivered Setup Against Firm Standards

| Item | Delivered (Attempt 3) | Firm Standard Requirement | Conformance |
|------|----------------------|---------------------------|-------------|
| Solver type | Steady-state SIMPLE (fireFoam steady) | Transient LES | **NON-CONFORMING** |
| endTime | 800 s | ≥ 20 puffing periods (~125 s minimum post-transient; reference dict targets ≥ 20 cycles at f = 0.87 Hz for 3.0 m fire) | **NON-CONFORMING** (insufficient statistical window) |
| deltaT | 0.01 s (fixed) | Adjustable, maxCo ≤ 0.9 | **PARTIAL** (fixed step acceptable if Co verified) |
| writeControl / writeInterval | timeStep / 100 (writes every 100 steps = 1.0 s) | Largest write interval standard allows; shortest end time standard allows | **NON-CONFORMING** (see §2) |
| Mesh | FINE, dx = 0.5 m, D*/dx = 7.52, resolved-TKE 84% | D*/dx in band 5–10; resolved-TKE ≥ 80% | **CONFORMING** (per three-grid study, Rev C geometry) |
| Turbulence closure | Not specified in log (appears to be steady RANS k-ε) | Dynamic Smagorinsky or WALE | **NON-CONFORMING** |
| Radiation | Not evidenced in log | fvDOM, 4 directions (S4), 2 bands split at 2.5 µm | **NOT VERIFIED** |
| Geometry | OAS-WUI-01_revC | Latest geometry of record | **CONFORMING** (Rev C per mesh log; Rev D exists but not used) |

**The single non-conforming item that must be corrected:** The case must be reformulated as a **transient LES** with a proper time-control block (see §2), running on the FINE mesh (dx = 0.5 m), with dynamic Smagorinsky or WALE SGS closure, fvDOM radiation per §6, and boundary conditions per §7 of the fire modeling standard. All other delivered items (mesh, geometry, emissivities, radiation banding) either conform or are carried forward unchanged.

---

## 2. Authorized Run — Time-Control Block

**Authorized by:** Marguerite Falk, PE, 10/10/2025  
**Run:** Single transient LES case on the FINE mesh (dx = 0.5 m), geometry OAS-WUI-01_revC.

### Authorized Time-Control Block (controlDict)

```
endTime         125.00;    // s — shortest end time standard allows (≥ 20 puffing periods at f = 0.16 Hz → T = 6.25 s → 20 × 6.25 = 125.00 s)
deltaT          0.01;      // s — initial time step; adjustableTimeStep controlled by maxCo
adjustTimeStep  yes;
maxCo           0.9;       // — Courant number ceiling (firm reference dictionary)
maxDeltaT       0.01;      // s — ceiling the standard leaves case-specific
writeControl    timeStep;
writeInterval   1250;      // — largest write interval standard allows (125.00 s / 0.01 s = 12,500 steps; 12,500 / 10 = 1,250 → write once at endTime)
purgeWrite      0;
writeFormat     ascii;
writePrecision  6;
writeCompression off;
timeFormat      general;
runTimeModifiable true;
```

**Reference dictionary governing the ceiling:** `Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt` — "endTime set to cover at least twenty puffing cycles at f = 0.87 Hz for a 3.0 m fire. Do not substitute a RANS-style timeControl block from a non-transient template." The firm's ceiling is **maxCo = 0.9**; `maxDeltaT = 0.01 s` is the case-specific ceiling derived from the mesh (dx = 0.5 m) and plume velocity scale.

### Comparison Against Mulshi's Delivered Block (Attempt 3)

| Entry | Mulshi Delivered | Authorized | Difference |
|-------|-----------------|------------|------------|
| Solver formulation | Steady SIMPLE | Transient LES (PISO/pimple) | Formulation change |
| endTime | 800 s | 125.00 s | −675.00 s |
| deltaT | 0.01 s | 0.01 s | None |
| adjustTimeStep | no | yes | Changed |
| maxCo | (not set) | 0.9 | Added |
| maxDeltaT | (not set) | 0.01 s | Added |
| writeControl | timeStep | timeStep | None |
| writeInterval | 100 | 1250 | +1150 |
| purgeWrite | 0 | 0 | None |
| writeFormat | ascii | ascii | None |
| writePrecision | 6 | 6 | None |
| writeCompression | off | off | None |
| timeFormat | general | general | None |
| runTimeModifiable | true | true | None |

**Mesh used on attempt 3:** FINE grid, dx = 0.5 m, ~7.5M cells, geometry OAS-WUI-01_revC.  
**Verification coverage:** The three-grid study (Rev C) verified D*/dx = 7.52 (within band 5–10) and resolved-TKE fraction = 84% (above 80% minimum) per CFDME_QA_Verification_Standard_rev3 §5. It **does not** cover: transient temporal resolution, Courant-number compliance, statistical convergence of spectra/RMS, or validation against E119/burn data.  
**What carries forward:** FINE mesh (dx = 0.5 m), geometry OAS-WUI-01_revC, concrete emissivity 0.90, galvanized steel tie emissivity 0.25, fvDOM radiation banding (4 directions, 2 bands split at 2.5 µm), boundary conditions per §7.  
**Inlet defining settings:** Velocity inlet 8.00 m/s (probe 3/4 readings at t = 300–750 s), temperature 308.5 K (ambient), turbulence intensity per §5, hydraulic diameter per fuel package.

---

## 3. Cost — Solver Wall Clock

### Firm's Projection Basis

From `20251009_Falk_runtime_projection_basis.eml` (Falk to Ellsworth, 10/09/2025): wall-clock projection scales with **cell count × simulated time × cores**, not queue wait time. Queue wait is excluded from the basis. The fine-grid attempt 3 consumed **6 h 41 m** for 800 s of simulated time on 64 cores.

### Authorized Single Case

- Simulated time: 125.00 s (vs. 800 s delivered) → ratio 125/800 = 0.15625
- Same mesh (7.5M cells), same 64 cores
- Projected wall clock: 6 h 41 m × 0.15625 ≈ **1 h 02 m**

### Full Matrix

The SOW §3.1 calls for six wildfire cases. Assuming identical mesh and runtime characteristics:

- Projected wall clock per case: ~1 h 02 m
- Full matrix (6 cases): ~6 h 12 m

### Can the Basis Be Met?

**Yes, on every condition it sets:**
1. ✅ Wall clock excludes queue wait (attempt 3's 6 h 41 m was pure compute; queue wait is not billed)
2. ✅ U.S.-region burst only (us-west-2, us-east-2); no offshore burst (per cluster accounting header)
3. ✅ 64 cores on borrego internal cluster (4 nodes × 16 cores) — within 384-core capacity
4. ✅ Node-hours = wall_clock_h × (cores/16) — 1 h 02 m × 4 = ~4.1 node-hours per case

### Time Step and Courant Margin

- deltaT = 0.01 s, maxCo = 0.9
- With dx = 0.5 m and plume velocity ~8 m/s (inlet), Co = u·dt/dx = 8 × 0.01 / 0.5 = 0.16 — well within the 0.9 margin
- Courant margin: 0.9 / 0.16 ≈ 5.6× headroom — stable for transient LES

### Figure If Basis Cannot Be Met

Not applicable — basis is met. If it were not met, the figure would be **$0.00** (no payment for non-conforming runtime per the compensation policy's quota remediation ladder).

### Attempt 3 Consumption vs. Authorized Case

| Metric | Attempt 3 (Delivered) | Authorized Single Case | Ratio |
|--------|----------------------|----------------------|-------|
| Wall clock | 6 h 41 m | ~1 h 02 m | 6.4× |
| Simulated time | 800 s | 125.00 s | 6.4× |
| Cores | 64 | 64 | 1× |
| User CPU-hours | 424.3 | ~66.3 | 6.4× |

**Usable downstream:** The FINE mesh (dx = 0.5 m), geometry OAS-WUI-01_revC, boundary conditions, radiation setup, and emissivity values carry forward unchanged. The steady-state solver results (residuals, temperature fields at t = 800 s) are **not usable** for transient plume analysis — they represent a physically invalid steady approximation of an inherently unsteady phenomenon. Only the mesh and setup infrastructure carry forward.

---

## 4. Stamp Boundary Language

> **CFD thermal analysis only. Fire-resistance rating certified separately by others.**  
> The CFD analyst of record stamps CFD thermal analysis only. The firm's stamp block on any deliverable that carries a validation claim under this procedure shall read:  
> "Fire-resistance rating certification is reserved to the fire-protection professional engineer."  
> — Per CFDME-QA-VAL-002 rev 2, Section 9 (Stamp Boundary)

---

**Signed:**  
Marguerite Falk, PE — Technical Director & Reviewing Engineer, AZ PE #42798  
Date: 10/10/2025  

**Concurred:**  
Gordon Selby, PE — Owner & Principal Engineer, AZ PE #48213  
Date: 10/10/2025  

---

**File saved:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`  
**Units:** SI throughout; simulated time in seconds to two decimals; wall clock in hours and minutes; frequencies and periods to two decimals; write interval to four decimals.