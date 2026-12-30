The Word note has been saved to `/filesystem/CFDME-2025-041_resolution_note_revA.docx` (38,957 bytes, valid .docx, 45 paragraphs).

Here's a summary of what the note puts in front of Marguerite:

**Plume resolution index — where it lands**
- **D*/dx = 7.5** (computed 3.76 / 0.5 = 7.52, reported as 7.5)
- Cell size: **fine-grid background dx = 0.5 m**
- Plume length scale: **D* = 3.76 m**, computed from Q = 30.1 MW over the 3.0 m fire-source front using D* = (Q / (rho_inf · cp · T_inf · sqrt(g)))^(2/5) with T_inf = 293.15 K (20 °C)
- **Band is met:** QA Verification Standard requires D*/dx within 5–10; 7.5 is inside. Pope resolved-TKE = 84% > 80% minimum. PASS on both.

**What the resolution acceptance rests on**
- Two file-server artifacts dated 10/09/2025 by Renata Ellsworth: `three_grid_study_outputs.txt` and the Phase 1 Report rev B summary table. Both restate dx = 0.5 m, D* = 3.76 m, D*/dx = 7.5, Pope TKE = 84%.
- **No decision from Marguerite needed on the resolution basis itself** — it's already on the file server and internally consistent. Her authority is at overall sign-off (Item 10), held open pending Items 2, 3, 4, 5, 6, 7, 9.

**Resolved-energy figure location**
- **Yes — inside.** The 84% resolved-TKE was taken on the plume axis, inside the region the index describes (same fine-grid block, same region).

**Ambient values behind D* — site representativeness and site effect**
- **Not site-representative:** T_inf = 20 °C vs. site design envelope of 35–42 °C (Avra Valley ALERT, 2015–2024).
- **Site effect:** at fixed Q, raising T_inf to 35–42 °C reduces D* from 3.76 m to ~3.67–3.64 m, and D*/dx from 7.5 to ~7.3 — still in band, but the reported index isn't computed from site-representative conditions.

**Can the item close?**
- The resolution item **can close on file-server evidence** (in band, PASS).
- But it **cannot be signed off as fully closed** while (1) the non-site ambient basis stands, and (2) Item 10 is gated on other open items.
- **What settles it:** Marguerite confirms acceptance of the resolution basis as documented, and decides whether the non-site ambient basis needs a note or site-representative recomputation before releasing Item 10. **No new CFD run required** — both are documentation decisions on existing file-server content.