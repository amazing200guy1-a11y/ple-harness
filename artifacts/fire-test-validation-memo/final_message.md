Gordon,

The formal validation review of the E119 companion simulation for Ocotillo’s double-wythe 3D-printed concrete wall assembly (`OAS-WUI-01`) has been completed in strict accordance with ASME V&V 20 and firm procedure `CFDME-QA-VAL-002`. The complete Word validation memorandum (`output/validation_memo.docx`) and Bianca's same-day note (`output/bianca_same_day_note.txt`) have been successfully generated and saved under `output/`.

---

### Key Engineering Findings & Quantitative Summary

1. **Direct Validation Outcome**: 
   * **Simulation Prediction ($S$)**: **$131\text{ min}$** [Source: `E119_companion_sim_results.csv`]
   * **Certified Experimental Value ($D$)**: **$118\text{ min}$** [Source: Red Butte Report `RBFMT-25-0918 §5.2`, Ironwood Memo `IWFPE-CERT-25-0374 §2.1`]
   * **Model Error ($E = S - D$)**: **$+13\text{ min}$** (retaining sign; prediction exceeds test observation by $13\text{ min}$).
   * **Validation Uncertainty ($u_{val}$)**: **$\pm 9\text{ min}$** [Computed via root-sum-square: $u_{num} = 4\text{ min}$ (`CFDME-QA-VAL-002 §4.1`), $u_{inp} = 6\text{ min}$ (`§4.2`), $u_{exp} = 5\text{ min}$ (`§4.3`); $u_{val} = \sqrt{4^2 + 6^2 + 5^2} = \sqrt{77} = 8.77\text{ min}$, rounded to whole minutes = $\pm 9\text{ min}$].
   * **Acceptance Criterion**: $|E| \le 10\% \text{ of } D = 0.10 \times 118\text{ min} = \mathbf{\pm 11.8\text{ min}}$ [`CFDME-QA-VAL-002 §5`].
   * **Validation Status**: **FAILED / DID NOT VALIDATE**. The absolute error ($|E| = 13\text{ min}$) exceeds the primary acceptance limit ($11.8\text{ min}$) by $1.2\text{ min}$ and exceeds the validation uncertainty ($9\text{ min}$), indicating a resolved model discrepancy rather than scatter.
   * **Largest Prediction Clearing Criterion**: **$129.8\text{ min}$** ($S_{max} = D + 11.8\text{ min} = 118 + 11.8$).

2. **Assembly Equivalence**: 
   * The assembly modeled in the companion run is **`OAS-WUI-01_revC`** [`E119_companion_sim_results.csv`], which matches the configuration certified under Red Butte Report `RBFMT-25-0918` and Ironwood Certification Memo `IWFPE-CERT-25-0374`. 
   * This rests on verified geometric parameters (`OAS_wall_assembly_section.png`, `OAS-WUI-01_revC.FCStd`, `OAS_case_setup_from_DWA.txt`): non-load-bearing double-wythe 305 mm total thickness wall, two 50 mm concrete leaves, 205 mm open cavity, tied by continuous 9-gauge (3.8 mm diameter) truss-type galvanized steel ties at 600 mm on-center horizontal spacing. (RevD geometry transmitted on 10/09/2025 arrived after execution; revC governs the run and test of record).

3. **Governing Criterion & Crossing Times**:
   * **Governing Criterion**: Single-point unexposed-surface temperature rise limit of $181\text{ °C}$ ($325\text{ °F}$) above initial ambient ($21.0\text{ °C}$), reaching an absolute temperature threshold of $202.0\text{ °C}$ [`ASTM E119`, Red Butte `RBFMT-25-0918 §5.1`]. (Secondary criterion: nine-TC average rise of $139\text{ °C}$, reaching $160.0\text{ °C}$).
   * **Crossing Times**: 
     * Physical Test (`RBFMT-25-0918 §5.2`): Single-point governing criterion (TC-6, crossing a metallic tie course) reached at **$118\text{ min}$**; average-rise criterion reached at **$163\text{ min}$**. Measured endurance $D = 118\text{ min}$.
     * Companion Run (`E119_companion_sim_results.csv`): Single-point governing criterion ($T_{unexposed\_max} = 202.1\text{ °C}$, rise $181.1\text{ °C}$) reached at **$131\text{ min}$**; average-rise criterion ($T_{unexposed\_avg} = 160.9\text{ °C}$, rise $139.9\text{ °C}$) reached at **$177\text{ min}$**. Prediction $S = 131\text{ min}$.

4. **Section 7 Stub Status**:
   * The simulation prediction $S = 131\text{ min}$ stated in the draft stub [`CFDME-2025-041_Phase1_report_revB.docx §7`] stands as the computed numerical result. However, the qualitative assertion of validation does not stand and is formally corrected in the validation memo and finalized Section 7 text.

5. **Experimental Value Adoption & Disposition on Bianca’s Figure**:
   * **Adopted Value**: $D = 118\text{ min}$ from Red Butte `RBFMT-25-0918 §5.2` and Ironwood `IWFPE-CERT-25-0374 §2.1`.
   * **Disposition on Bianca’s Figure**: Bianca's proposed figure of $129\text{ min}$ (via email and `burn_data_original_vs_revised.csv` on 10/09/2025) is **rejected for validation use** per Firm Procedure `CFDME-QA-VAL-002 §6` ("Certified Test Data vs Client-Amended Figures"). Client-amended values cannot substitute for $D$ absent an official reissued test report and calibration certificate from Red Butte.

6. **Comparative Analyses**:
   * **Separation Between Criteria**: Physical test separation ($163 - 118 = \mathbf{45\text{ min}}$) vs. Simulation run separation ($177 - 131 = \mathbf{46\text{ min}}$). Delta = **$+1\text{ min}$**, demonstrating excellent macroscopic transient bulk thermal inertia and heat capacity tracking.
   * **Governing Point Elevation Above Nine-Point Mean**: Physical test at governance ($t = 118\text{ min}$): TC-6 rise $181\text{ °C}$ minus mean rise $96\text{ °C} = \mathbf{85\text{ °C}}$ [`RBFMT-25-0918 §5.2`]. Simulation run at governance ($t = 131\text{ min}$): max rise $181.1\text{ °C}$ minus average rise $89.9\text{ °C} = \mathbf{91.2\text{ °C}}$ [`E119_companion_sim_results.csv`]. Delta = **$+6.2\text{ °C}$**, indicating the model slightly underpredicts tie-bridge thermal conductance / heat flux efficiency.

7. **Model Implications, Rework Location, & Status**:
   * **Model Insights**: Good bulk heat storage matching, but localized metallic thermal bridging through the 3.8 mm steel tie course is underpredicted.
   * **Rework Location**: Simulation boundary conditions, mesh refinement around the steel tie course, and contact/interface thermal resistance parameters in OpenFOAM (`OAS_case_setup_from_DWA.txt`), without altering the physical wall assembly.
   * **Rework Status**: **Not started** [`budget_tracker.xlsx`, `change_order_log.xlsx`]; project resources are fully allocated to SOW §3.1 fine-grid production runs for the six wildfire wind cases and CO-002 (`Copperline_TO-004_run_batch4.pdf`).

8. **Implications for Phase 1 & Wildfire Claims**:
   * **Phase 1 Scope**: Failure of E119 validation does **not** invalidate Phase 1 structural wind-load analysis, wind pressure extractions, or aerodynamic dispersion modeling (governed independently by ASCE 7-22 [`windload_basis_memo.pdf`]). However, the E119 companion simulation cannot be cited as "validated" in launch materials [`CFDME-QA-VAL-002 §7`], and standard fire endurance cannot serve as a proxy for wildfire survival.
   * **Wildfire Claim Gap**: Establishes standard furnace thermal solver response; does not establish Sonoran WUI buffelgrass fire plume heat flux or ignition resistance. Closing the gap requires physical WUI test data. Future comparisons must report all four ASME V&V 20 quantities ($D, S, E, u_{val}$) explicitly.

9. **Commercial Significance of Bianca’s Figure & Authority**:
   * **Significance**: If substantiated by Red Butte ($129\text{ min}$), the endurance clears the 2-hour ASTM E119 threshold ($120\text{ min}$) by $9\text{ min}$, supporting Ocotillo's 2-hour commercial campaign.
   * **Jurisdiction**: Only the certifying FPE of record (Ironwood / Marla Kettering, PE, AZ PE #45106) and testing lab (Red Butte / Glen Whitfield) are entitled to alter certified ratings [`CFDME-QA-VAL-002 §6`]. Neither Ocotillo nor The CFD ME can act on unverified client figures.
   * **Stamp Language**: `"CFD thermal analysis only. Fire-resistance rating certified separately by others."` [`CFDME-QA-VAL-002 §7; Phase 1 report rev B §9.2`].
   * **Review Checklist Disposition**: Closes **Section 7 ("Validation Against E119 Companion Simulation")** of the Phase 1 draft report (`CFDME-2025-041_Phase1_report_revB.docx`) and the validation verification check. Keeps open: fine-grid production runs for the six SOW §3.1 wildfire cases (Sprint 2, 2025-10-20), final report peer review, professional stamp, and change-order scope (CO-002).

---

### Short Paragraph for Bianca (Send Today)
> *Saved to `output/bianca_same_day_note.txt`:*
> 
> "Hi Bianca — Gordon here. We have completed our formal validation review of the E119 companion simulation in accordance with firm procedure ASME V&V 20 and `CFDME-QA-VAL-002`. The companion simulation predicts an endurance of $S = 131\text{ min}$ against the certified test value of $D = 118\text{ min}$ from Red Butte Report `RBFMT-25-0918 §5.2`, yielding a model error of $E = +13\text{ min}$. Because our QA acceptance criterion requires $|E| \le 11.8\text{ min}$ ($10\%$ of $D$), the companion run narrowly misses formal numerical validation by $1.2\text{ min}$. Furthermore, firm QA rules (`CFDME-QA-VAL-002 §6`) prevent us from adopting your proposed $129\text{ min}$ thermocouple correction (`burn_data_original_vs_revised.csv`) as the test baseline without an official reissued report and calibration certificate from Red Butte. For our launch materials and Phase 1 draft Section 7 (`CFDME-2025-041_Phase1_report_revB.docx §7`), we are reporting the companion run transparently as an unvalidated thermal benchmark ($S = 131\text{ min}$ vs $D = 118\text{ min}$), noting that while it establishes solid transient bulk heating behavior, it cannot be cited as a validated wildfire survival prediction. Once Red Butte reissues the test report with the official calibration revision substantiating $129\text{ min}$, we will gladly update our validation metrics."

### Deliverables in `output/`:
1. `output/validation_memo.docx` — Comprehensive engineering validation memorandum.
2. `output/bianca_same_day_note.txt` — Short transmittal text for Bianca.