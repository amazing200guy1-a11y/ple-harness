The deliverable has been successfully created at `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`.

Here's a summary of what the technical note contains:

**1. Residual Plateau (Attempt 3):** The steady solve ran on the fine grid (dx = 0.5 m) with endTime = 2000 s, deltaT = 0.01 s, writeControl = timeStep, writeInterval = 100. It reached endTime without converging — residuals plateaued (Ux ~10⁻⁴ to 10⁻³, p ~10⁻⁷) and monitor probes oscillated. Wall clock: 6 h 41 min on 64 cores.

**Puffing frequency:** f = 1.5 × D⁻¹ᐟ² = 1.5 × (3.0)⁻¹ᐟ² = **0.87 Hz**, period T = **1.15 s**. The steady-state assumption (0.00 Hz) deviates by **100.00%** — the steady solver misses the entire dynamic signature.

**2. Steady solution:** No steady solution exists — buoyant plumes oscillate at a finite physical frequency; no time-invariant field exists for any residual tolerance to converge to.

**3. Delivered vs standards:** All 10 controlDict entries compared; 8 non-conforming (endTime, deltaT/adjustTimeStep, maxCo, maxDeltaT, writeControl, writeInterval, etc.) with required corrections specified.

**4. Authorized run:** Time-control block with endTime = 23.09 s (20 puffing periods), writeInterval = 0.0462 s (25 samples/period, largest allowed), maxDeltaT = 0.01 s (case-specific ceiling), maxCo = 0.9, adjustTimeStep = yes, writeControl = adjustableRunTime. Full entry-by-entry diff vs Mulshi's block.

**5. Mesh & verification:** Fine grid (dx = 0.5 m), D*/dx = 7.5 (within 5–10 band), Pope resolved-TKE = 84% (>80% min). Verification covers D*/dx, Pope TKE, checkMesh — does NOT cover GCI (invalid for LES). Carry-forward items listed with inlet defining settings (atmBoundaryLayerInletVelocity).

**6. Cost:** Rate from attempt 3 = 299.3 sim s/wall h. One authorized case: **4.63 min** wall clock. Full matrix (6 cases): **27.78 min**. Basis can be met on all three conditions (fixed mesh, solver stack, core count). Attempt 3 consumed **86.6×** one authorized case; nothing usable downstream except as initial condition.

**7. Reviewer & stamp block:** Prepared by Gordon Selby PE (#48213), reviewed by Marguerite Falk PE (#42798), dated 10/10/2025, with PE stamp boundary language.