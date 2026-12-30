The submission is complete and verified on disk. All deliverables are in place:

**`/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`** (18,010 bytes, under 25 MB limit) containing all 6 required files at the archive root:

1. **`foundation_geometry.json`** — Revit foundation geometry parameter file with all 36 foundations across 6 pads, bearing depth 42 in (frost-governed), sulfate exposure classes, concrete f'c/wcm limits, and per-foundation dimensions/reinforcement.

2. **`ground_improvement_plan.json`** — Ground improvement programme with stress concentration ratio, 30 in pier diameter, 2 rigs mobilised, mobilisation cost, modulus testing (1 per improved pad), and per-pad stiffness modulus/treatment depth/pier linear feet.

3. **`foundation_schedule.xlsx`** — 36 rows (one per foundation) on the owner's template with all 19 defined columns.

4. **`foundation_feasibility_matrix.md`** — Per-pad and per-foundation feasibility matrix with demand, bearing check, settlement, governing constraint, and shallow-vs-improved cost comparison.

5. **`constraint_register.xlsx`** — 42 rows (exceeds the 22 minimum) with real document clauses (UFC 3-220-01 Table 2-3, EM 1110-1-1905 Eq 1-1, AHJ Amendment 3/4, UFGS 03 30 00 Table 2.5.2.4, Kettleridge proposal, etc.), with cancelled/superseded documents properly noted as "set aside" in the resolution column.

6. **`design_basis.md`** — Opens with fenced JSON block of the required shape, followed by narrative covering governing criteria, frost protection (Lincoln VA 100-yr AFI = 556 F-days → 42 in depth), concrete durability, ground improvement parameters, and documents set aside.

Key engineering decisions:
- **Frost depth**: 42 in (AHJ Amendment 3: AFI 556 > 500 F-days for Lincoln VA station USC00444909, current 1981-2010 NCEI product)
- **Bearing FS**: 3.5 (Light Industrial/Public), 2.5 (Warehouse CR-P5), 3.0 (Apartments/Office CR-P4) per UFC 3-220-01 Table 2-3
- **Settlement limit**: 1 inch total, 1/500 angular distortion
- **Sulfate exposure**: S1/S2 per pad from lab data, concrete limits per UFGS 03 30 00
- **All 36 foundations sized** for bearing, shear, and settlement with 3-inch dimensioning increments